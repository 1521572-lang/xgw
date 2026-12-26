"""Check the Linux archive's input contract without requiring a native C toolchain."""

import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event, current_thread

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_release", ROOT / "packaging/build_release.py")
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)
BUNDLE_FILES = ("nfqws2", "lua/zapret-lib.lua", "lua/zapret-antidpi.lua", "LICENSE.txt")


@pytest.fixture
def checkout(tmp_path):
    repo = tmp_path / "checkout"
    repo.mkdir()
    for name in ("src", "vpn_ui", "packaging", "third_party"):
        shutil.copytree(ROOT / name, repo / name, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("README.md", "pyproject.toml", "config.example.toml"):
        shutil.copyfile(ROOT / name, repo / name)
    return repo


@pytest.fixture
def release_builder(checkout, monkeypatch):
    def compile_fixture(tree, workspace):
        target = tree / release.bundle.RELATIVE
        files = {}
        for name in BUNDLE_FILES:
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            content = f"fixture: {name}".encode()
            path.write_bytes(content)
            files[name] = hashlib.sha256(content).hexdigest()
        manifest = {"version": release.bundle.VERSION, "commit": release.bundle.COMMIT,
                    "machine": release.platform.machine(), "system": "Linux", "files": files}
        (target / "bundle.json").write_text(json.dumps(manifest), encoding="utf-8")

    monkeypatch.setattr(release, "ROOT", checkout)
    monkeypatch.setattr(release.platform, "system", lambda: "Linux")
    monkeypatch.setattr(release, "compile_bundle", compile_fixture)
    return release.build


@pytest.mark.parametrize("with_git", [False, True])
def test_release_archive_contains_only_declared_sources(checkout, tmp_path, release_builder,
                                                        with_git):
    if with_git:
        subprocess.run(["git", "init", "--quiet", checkout], check=True)
        subprocess.run(["git", "-C", checkout, "add", "."], check=True)
    for name in ("private.txt", "vpn_ui/assets/private.svg", "src/xgw/local.txt",
                 "third_party/zapret2/nfq2/untracked.c"):
        (checkout / name).write_text("untracked")

    archive = release_builder(tmp_path / "dist")
    expected = set((checkout / release.SOURCE_MANIFEST).read_text().splitlines())
    gui = (checkout / release.GUI_MANIFEST).read_text().splitlines()
    expected.update(f"vpn_ui/{name}" for name in gui)
    upstream = json.loads((checkout / release.UPSTREAM_MANIFEST).read_text())
    expected.update(f"third_party/zapret2/{name}" for name in upstream["files"])
    expected.update((release.bundle.RELATIVE / name).as_posix()
                    for name in (*BUNDLE_FILES, "bundle.json"))
    with tarfile.open(archive) as tar:
        actual = [member.name for member in tar if member.isfile()]
    assert sorted(actual) == sorted("xgw/" + name for name in expected)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert Path(str(archive) + ".sha256").read_text() == f"{digest}  {archive.name}\n"


@pytest.mark.parametrize("change", [None, "tag", "epoch", "local", "local_and_hash"])
def test_vendor_sources_are_verified_against_pinned_git_objects(tmp_path, monkeypatch, change):
    upstream = tmp_path / "publisher"
    upstream.mkdir()
    git = ["git", "-C", str(upstream), "-c", "user.name=Publisher",
           "-c", "user.email=publisher@example.invalid", "-c", "commit.gpgSign=false"]
    subprocess.run([*git, "init", "--quiet"], check=True)
    name = "lua/reviewed.lua"
    original = b"return 42\n"
    (upstream / name).parent.mkdir()
    (upstream / name).write_bytes(original)
    subprocess.run([*git, "add", name], check=True)
    subprocess.run([*git, "commit", "--quiet", "-m", "reviewed"], check=True)
    version = release.bundle.VERSION
    subprocess.run([*git, "tag", f"v{version}"], check=True)
    pin = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    epoch = int(subprocess.check_output([*git, "show", "-s", "--format=%ct", pin]))
    monkeypatch.setattr(release.bundle, "COMMIT", pin)

    root = tmp_path / "candidate"
    local = root / "third_party/zapret2" / name
    local.parent.mkdir(parents=True)
    local.write_bytes(original)
    manifest = {
        "repository": release.UPSTREAM_REMOTE, "version": version, "commit": pin,
        "source_date_epoch": epoch, "files": {name: hashlib.sha256(original).hexdigest()},
    }
    if change == "tag":
        subprocess.run([*git, "commit", "--allow-empty", "--quiet", "-m", "other"], check=True)
        subprocess.run([*git, "tag", "--force", f"v{version}"], check=True)
    if change == "epoch":
        manifest["source_date_epoch"] += 1
    if change in ("local", "local_and_hash"):
        local.write_bytes(b"modified")
        if change == "local_and_hash":
            manifest["files"][name] = hashlib.sha256(local.read_bytes()).hexdigest()
    (root / release.UPSTREAM_MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")

    errors = {"tag": "указывает на", "epoch": "Время коммита",
              "local": "Локальные байты", "local_and_hash": "SHA-256 Git-объекта"}
    if change is None:
        assert release.verify_upstream_sources(root, upstream / ".git") == 1
    else:
        with pytest.raises(ValueError, match=errors[change]):
            release.verify_upstream_sources(root, upstream / ".git")


def test_missing_gui_resource_stops_staging(checkout, tmp_path):
    (checkout / "vpn_ui/assets/NOTICE.md").unlink()
    with pytest.raises(ValueError, match=r"NOTICE\.md"):
        release.stage_sources(checkout, tmp_path / "stage")


@pytest.mark.parametrize("required_path", [
    "packaging/xgw-panel-read.socket",
    "packaging/xgw-core-recover@.service",
    "src/xgw/apply/singbox_probe.py",
    "src/xgw/freepool/selection.py",
    "src/xgw/desync/schema.py",
    "src/xgw/ui/index.html",
    "src/xgw/ui/app.js",
    "src/xgw/ui/zapret2.NOTICE.txt",
    "src/xgw/watch/panel_netcheck.py",
    "src/xgw/watch/panel_pool.py",
    "src/xgw/watch/panel_server_requests.py",
    "src/xgw/watch/panel_traffic.py",
])
def test_release_manifest_requires_runtime_files(checkout, tmp_path, required_path):
    manifest = checkout / release.SOURCE_MANIFEST
    names = manifest.read_text(encoding="utf-8").splitlines()
    names.remove(required_path)
    manifest.write_text("\n".join(names) + "\n", encoding="utf-8")
    stage = tmp_path / "stage"

    assert (checkout / required_path).is_file()
    with pytest.raises(ValueError, match=re.escape(required_path)):
        release.stage_sources(checkout, stage)
    assert not stage.exists()


def test_new_python_source_must_be_declared_in_release(checkout, tmp_path):
    source = "src/xgw/watch/new_worker.py"
    (checkout / source).write_text("# runtime code\n", encoding="utf-8")
    stage = tmp_path / "stage"
    with pytest.raises(ValueError, match=re.escape(source)):
        release.stage_sources(checkout, stage)
    assert not stage.exists()


@pytest.mark.parametrize(("path", "replacement", "error"), [
    ("src/xgw/daemon.py", None, "No module named 'xgw.daemon'"),
    ("vpn_ui/assets/world-map.svg", None, "world-map.svg"),
    ("src/xgw/ui/index.html", None, "index.html"),
    ("src/xgw/ui/app.js", b"", "app.js"),
    (release.bundle.RELATIVE / "bundle.json", None, "bundle.json"),
    (release.bundle.RELATIVE / "nfqws2", b"changed", "контрольная сумма не совпала"),
])
def test_invalid_archive_preserves_previous_release(checkout, tmp_path, monkeypatch, capfd,
                                                    release_builder, path, replacement, error):
    output = tmp_path / "dist"
    archive = release_builder(output)
    checksum = archive.with_name(archive.name + ".sha256")
    previous = archive.read_bytes(), checksum.read_bytes()
    write_archive = release.write_archive

    def write_corrupted_archive(tree, staged):
        member = tree / path
        if replacement is None:
            member.unlink()
        else:
            member.write_bytes(replacement)
        write_archive(tree, staged)

    monkeypatch.setenv("PYTHONPATH", str(checkout / "src"))
    monkeypatch.setattr(release, "write_archive", write_corrupted_archive)
    with pytest.raises(subprocess.CalledProcessError):
        release_builder(output)
    assert error in capfd.readouterr().err
    assert (archive.read_bytes(), checksum.read_bytes()) == previous
    assert set(output.iterdir()) == {archive, checksum}


def test_compile_bundle_uses_pinned_epoch_and_clean_tool_environment(tmp_path, monkeypatch):
    manifest = ROOT / release.UPSTREAM_MANIFEST
    epoch = json.loads(manifest.read_text(encoding="utf-8"))["source_date_epoch"]
    workspace = tmp_path / "different root $test"
    tree = workspace / "xgw"
    (tree / release.UPSTREAM_MANIFEST).parent.mkdir(parents=True)
    shutil.copyfile(manifest, tree / release.UPSTREAM_MANIFEST)
    (tree / "third_party/zapret2/nfq2").mkdir()
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "0")
    monkeypatch.setenv("CFLAGS", "-fsyntax-only")
    monkeypatch.setenv("MAKEFLAGS", "--dry-run")

    class CapturedMake(Exception):
        pass

    def make(argv, *, check, env):
        build_dir = workspace / "build"
        assert argv[:3] == ["make", "-C", str(build_dir)] and check
        assert {k: v for k, v in env.items() if k != "CFLAGS"} == {
            "PATH": "/usr/bin:/bin", "LC_ALL": "C", "TZ": "UTC",
            "SOURCE_DATE_EPOCH": str(epoch),
        }
        assert shlex.split(env["CFLAGS"].replace("$$", "$")) == [
            f"-ffile-prefix-map={build_dir.resolve()}=."]
        raise CapturedMake

    monkeypatch.setattr(release.subprocess, "run", make)
    with pytest.raises(CapturedMake):
        release.compile_bundle(tree, workspace)


def test_archive_bytes_and_modes_are_independent_of_staging(tmp_path):
    binary = (release.bundle.RELATIVE / "nfqws2").as_posix()
    names = ("packaging/install.sh", binary, "README.md")
    archives = []
    for index, mask in enumerate((0o077, 0o022)):
        tree = tmp_path / f"workspace-{index}"
        previous = os.umask(mask)
        try:
            tree.mkdir()
            for name in (names if index == 0 else reversed(names)):
                target = tree / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(name.encode())
                target.chmod(0o600 if index == 0 else 0o755)
        finally:
            os.umask(previous)
        for path in (tree, *tree.rglob("*")):
            os.utime(path, (1600000000 + index, 1600000000 + index))
        archive = tmp_path / f"release-{index}.tar.gz"
        release.write_archive(tree, archive)
        archives.append(archive.read_bytes())
        with tarfile.open(archive) as tar:
            for member in tar:
                assert (member.uid, member.gid, member.mtime) == (0, 0, 0)
                assert (member.uname, member.gname) == ("root", "root")
                executable = member.name in {"xgw/packaging/install.sh", f"xgw/{binary}"}
                assert member.mode == (0o755 if member.isdir() or executable else 0o644)
    assert archives[0] == archives[1]


def test_symlinked_input_directory_is_rejected(tmp_path):
    target = tmp_path / "outside"
    target.mkdir()
    (target / "fake.py").touch()
    (tmp_path / "src").symlink_to(target, target_is_directory=True)
    with pytest.raises(ValueError, match=r"fake\.py"):
        release.source_file(tmp_path, "src/fake.py")


def test_publication_preserves_previous_pair_on_archive_failure(tmp_path, monkeypatch):
    tree = tmp_path / "tree"
    tree.mkdir()
    source = tree / "file"
    source.write_text("first", encoding="ascii")
    archive = tmp_path / "release.tar.gz"
    checksum = tmp_path / "release.tar.gz.sha256"
    release.publish_archive(tree, archive)
    previous = archive.read_bytes(), checksum.read_bytes()
    source.write_text("second", encoding="ascii")

    def partial_write(_tree, destination):
        destination.write_bytes(b"partial")
        raise OSError("archive interrupted")

    with monkeypatch.context() as patches:
        patches.setattr(release, "write_archive", partial_write)
        with pytest.raises(OSError, match="archive interrupted"):
            release.publish_archive(tree, archive)
    assert (archive.read_bytes(), checksum.read_bytes()) == previous
    assert not list(tmp_path.glob(".xgw-release-*"))

    release.publish_archive(tree, archive)
    assert archive.read_bytes() != previous[0]
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert checksum.read_text(encoding="ascii").split()[0] == digest


def test_publication_failure_leaves_no_stale_checksum(tmp_path, monkeypatch):
    tree = tmp_path / "tree"
    tree.mkdir()
    archive = tmp_path / "release.tar.gz"
    checksum = tmp_path / "release.tar.gz.sha256"
    release.publish_archive(tree, archive)
    (tree / "new").write_text("content", encoding="ascii")
    old = archive.read_bytes()
    replace = Path.replace

    def fail_checksum_replace(source, target):
        if target == checksum:
            raise OSError("checksum replacement failed")
        return replace(source, target)

    with monkeypatch.context() as patches:
        patches.setattr(Path, "replace", fail_checksum_replace)
        with pytest.raises(OSError, match="checksum replacement failed"):
            release.publish_archive(tree, archive)
    assert archive.read_bytes() != old
    assert not checksum.exists()
    assert not list(tmp_path.glob(".xgw-release-*"))

    release.publish_archive(tree, archive)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert checksum.read_text(encoding="ascii").split()[0] == digest


def test_publication_serializes_distinct_archives(tmp_path, monkeypatch):
    import fcntl

    first = tmp_path / "first"
    second = tmp_path / "second"
    for tree in (first, second):
        tree.mkdir()
        (tree / "content").write_text(tree.name, encoding="ascii")

    dest = tmp_path / "dist"
    dest.mkdir()
    archive = dest / "test.tar.gz"
    checksum = dest / "test.tar.gz.sha256"
    first_ready = Event()
    allow_first = Event()
    second_checked_lock = Event()
    replace = Path.replace
    flock = fcntl.flock

    def pause_first_checksum(source, target):
        if target == checksum and current_thread().name.startswith("first"):
            first_ready.set()
            assert allow_first.wait(15)
        return replace(source, target)

    def check_second_lock(fd, operation):
        if operation == fcntl.LOCK_EX and current_thread().name.startswith("second"):
            try:
                with pytest.raises(BlockingIOError):
                    flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            finally:
                second_checked_lock.set()
        return flock(fd, operation)

    monkeypatch.setattr(Path, "replace", pause_first_checksum)
    monkeypatch.setattr(fcntl, "flock", check_second_lock)
    with (ThreadPoolExecutor(1, thread_name_prefix="first") as pool_a,
          ThreadPoolExecutor(1, thread_name_prefix="second") as pool_b):
        a = pool_a.submit(release.publish_archive, first, archive)
        try:
            assert first_ready.wait(15)
            assert archive.is_file() and not checksum.exists()
            b = pool_b.submit(release.publish_archive, second, archive)
            assert second_checked_lock.wait(15)
        finally:
            allow_first.set()
        a.result(timeout=15)
        b.result(timeout=15)

    with tarfile.open(archive) as tar:
        assert tar.extractfile("xgw/content").read() == b"second"
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert checksum.read_text(encoding="ascii") == f"{digest}  {archive.name}\n"
    assert sorted(dest.iterdir()) == [archive, checksum]


@pytest.mark.parametrize("fault", [None, "size", "sha", "upstream", "existing", "binary"])
def test_rehearsal_bundle_uses_only_pinned_inputs(tmp_path, checkout, release_builder,
                                                 monkeypatch, fault):
    from docs.helpers import release_repack as repack

    archive = release_builder(tmp_path / "dist")
    original = archive.read_bytes()
    monkeypatch.setattr(repack, "BASE_BYTES", len(original))
    monkeypatch.setattr(repack, "BASE_SHA256", hashlib.sha256(original).hexdigest())
    tree = tmp_path / "tree"
    release.stage_sources(checkout, tree)
    dest = tree / release.bundle.RELATIVE
    if fault == "size":
        archive.write_bytes(original + b"extra")
    elif fault == "sha":
        archive.write_bytes(b"X" + original[1:])
    elif fault == "upstream":
        (tree / release.UPSTREAM_MANIFEST).write_bytes(b"changed")
    elif fault == "existing":
        dest.mkdir(parents=True)
    elif fault == "binary":
        # A pinned test archive with an inconsistent inner manifest still fails validation.
        bad = tmp_path / "bad"
        with tarfile.open(archive) as payload:
            payload.extractall(bad, filter="data")
        (bad / "xgw" / release.bundle.RELATIVE / "nfqws2").write_bytes(b"different")
        release.write_archive(bad / "xgw", archive)
        monkeypatch.setattr(repack, "BASE_BYTES", archive.stat().st_size)
        monkeypatch.setattr(repack, "BASE_SHA256", hashlib.sha256(archive.read_bytes()).hexdigest())
    if fault:
        with pytest.raises(ValueError):
            repack.stage_bundle(archive, tree, release)
        if fault in ("size", "sha", "upstream"):
            assert not dest.exists()
        return
    repack.stage_bundle(archive, tree, release)
    assert os.access(dest / "nfqws2", os.X_OK)
    rebuilt = tmp_path / "repacked.tar.gz"
    release.write_archive(tree, rebuilt)
    assert rebuilt.read_bytes() == original
