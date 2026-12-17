#!/usr/bin/env python3
"""Собрать Linux-дистрибутив XGW с nfqws2 из закреплённых исходников. Без скачиваний."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import platform
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from xgw import zapret2_bundle as bundle  # noqa: E402
from xgw.gui.bundle import REQUIRED_FILES as REQUIRED_GUI_FILES  # noqa: E402

SOURCE_MANIFEST = "packaging/release-files.txt"
GUI_MANIFEST = "src/xgw/gui/proton-files.txt"
UPSTREAM_MANIFEST = "third_party/zapret2/UPSTREAM.json"
UPSTREAM_REMOTE = "https://github.com/bol-van/zapret2"
EXECUTABLE_MEMBERS = {"xgw/packaging/install.sh", f"xgw/{bundle.RELATIVE.as_posix()}/nfqws2"}


def run(args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()


def source_file(root: Path, name: str) -> Path:
    relative = PurePosixPath(name)
    if (not relative.parts or relative.is_absolute() or ".." in relative.parts
            or "\\" in name or name != relative.as_posix()):
        raise ValueError(f"Недопустимый путь в манифесте: {name!r}")
    source = root / relative
    if source.resolve() != source or not source.is_file():
        raise ValueError(f"Отсутствует обычный файл поставки: {source}")
    return source


def read_upstream(root: Path) -> dict:
    upstream = json.loads(source_file(root, UPSTREAM_MANIFEST).read_text(encoding="utf-8"))
    if (upstream["commit"] != bundle.COMMIT or upstream["version"] != bundle.VERSION
            or upstream.get("repository") != UPSTREAM_REMOTE):
        raise ValueError("Неожиданная ревизия или репозиторий zapret2")
    return upstream


def verify_upstream_sources(root: Path, git_dir: Path) -> int:
    """Compare the vendored files with raw objects from the pinned upstream tag."""
    upstream = read_upstream(root)
    pin = upstream["commit"]
    tag = f"refs/tags/v{bundle.VERSION}"
    git = ["git", "--no-replace-objects", "--git-dir", str(git_dir)]

    def read_git(*args: str) -> bytes:
        return subprocess.check_output([*git, *args], timeout=20)

    resolved = read_git("rev-parse", "--verify", tag + "^{commit}").strip().decode("ascii")
    if resolved != pin:
        raise ValueError(f"Тег zapret2 v{bundle.VERSION} указывает на {resolved}, ожидается {pin}")
    epoch = int(read_git("show", "-s", "--no-show-signature", "--format=%ct", pin).strip())
    if type(upstream.get("source_date_epoch")) is not int or upstream["source_date_epoch"] != epoch:
        raise ValueError("Время коммита zapret2 не совпадает с манифестом")

    entries = {}
    for record in read_git("ls-tree", "-r", "-z", pin).split(b"\0"):
        if record:
            header, name = record.split(b"\t", 1)
            mode, kind, oid = header.split(b" ")
            if kind == b"blob" and mode in (b"100644", b"100755"):
                entries[name] = oid.decode("ascii")

    files = upstream.get("files")
    if not isinstance(files, dict) or not files:
        raise ValueError("Пустой или ошибочный список исходников zapret2")
    for name, expected in files.items():
        local = source_file(root, f"third_party/zapret2/{name}")
        oid = entries.get(name.encode("utf-8"))
        if oid is None:
            raise ValueError(f"В закреплённом Git-дереве нет обычного файла: {name}")
        official = read_git("cat-file", "blob", oid)
        if hashlib.sha256(official).hexdigest() != expected:
            raise ValueError(f"SHA-256 Git-объекта не совпадает с манифестом: {name}")
        if local.read_bytes() != official:
            raise ValueError(f"Локальные байты не совпадают с Git-объектом: {name}")
    return len(files)


def stage_sources(root: Path, tree: Path) -> None:
    """Скопировать заявленные исходники и проверить именно те байты, которые будут собраны."""
    from xgw.install import UNIT_FILES
    from xgw.watch.panel import PANEL_UI_FILES

    names = source_file(root, SOURCE_MANIFEST).read_text(encoding="utf-8").splitlines()
    gui = source_file(root, GUI_MANIFEST).read_text(encoding="utf-8").splitlines()
    upstream = read_upstream(root)
    required = {SOURCE_MANIFEST, GUI_MANIFEST, UPSTREAM_MANIFEST, "packaging/build_release.py",
                "packaging/verify_release.py", "packaging/install.sh", "config.example.toml",
                "pyproject.toml",
                "src/xgw/apply/singbox_probe.py", "src/xgw/freepool/selection.py"}
    required.update(f"packaging/{unit}" for unit in UNIT_FILES)
    required.update(f"src/xgw/ui/{name}" for name in PANEL_UI_FILES)
    required.update(path.relative_to(root).as_posix()
                    for path in (root / "src/xgw").rglob("*.py") if path.is_file())
    missing = required.difference(names)
    if missing:
        raise ValueError("В манифесте отсутствуют обязательные файлы поставки: "
                         + ", ".join(sorted(missing)))
    if not REQUIRED_GUI_FILES.issubset(gui):
        raise ValueError("Неполный манифест Proton GUI")

    names.extend(f"vpn_ui/{name}" for name in gui)
    names.extend(f"third_party/zapret2/{name}" for name in upstream["files"])
    if len(set(names)) != len(names):
        raise ValueError("Повтор пути в манифесте поставки")
    for name in sorted(names):
        source = source_file(root, name)
        destination = tree / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    for name, digest in upstream["files"].items():
        if hashlib.sha256((tree / "third_party/zapret2" / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Исходник upstream изменён: " + name)


def compile_bundle(tree: Path, workspace: Path) -> None:
    upstream = tree / "third_party/zapret2"
    epoch = json.loads((tree / UPSTREAM_MANIFEST).read_text(encoding="utf-8")).get(
        "source_date_epoch")
    if type(epoch) is not int or epoch < 0:
        raise ValueError("Недопустимое время коммита в манифесте upstream")
    build_dir = workspace / "build"
    shutil.copytree(upstream / "nfq2", build_dir)
    # CFLAGS is expanded first by make, then by the shell.
    prefix_map = shlex.quote(f"-ffile-prefix-map={build_dir.resolve()}=.").replace("$", "$$")
    env = {
        "PATH": "/usr/bin:/bin",
        "LC_ALL": "C",
        "TZ": "UTC",
        "SOURCE_DATE_EPOCH": str(epoch),
    }
    subprocess.run(["make", "-C", str(build_dir), "LUA_JIT=0", "LUA_VER=5.4",
                    "LUA_PKG=lua5.4"], check=True, env={**env, "CFLAGS": prefix_map})
    dest = tree / bundle.RELATIVE
    (dest / "lua").mkdir(parents=True)
    shutil.copyfile(build_dir / "nfqws2", dest / "nfqws2")
    (dest / "nfqws2").chmod(0o755)
    lua_files = ("zapret-lib.lua", "zapret-antidpi.lua")
    for name in lua_files:
        shutil.copyfile(upstream / "lua" / name, dest / "lua" / name)
    shutil.copyfile(upstream / "docs/LICENSE.txt", dest / "LICENSE.txt")
    licenses = dest / "licenses"
    licenses.mkdir()
    packages = {}
    for package in (*bundle.RUNTIME_PACKAGES, "libc6"):
        packages[package] = run(["dpkg-query", "-W", "-f=${Version}", package], env=env)
        shutil.copyfile(Path("/usr/share/doc") / package / "copyright",
                        licenses / (package + ".copyright"))
    for name in ("GPL-2", "LGPL-2.1", "GPL-3", "LGPL-3"):
        shutil.copyfile(Path("/usr/share/common-licenses") / name, licenses / name)
    version = run([str(dest / "nfqws2"), "--version"], env=env)
    # nfqws2 checks Lua after dropping privileges. Expose only the two shipped scripts,
    # even when the caller uses a private TMPDIR or umask 077.
    with tempfile.TemporaryDirectory(prefix="xgw-release-lua-", dir="/tmp") as temp:
        probe = Path(temp)
        args = [str(dest / "nfqws2"), "--dry-run", "--intercept=0"]
        for name in lua_files:
            copy = probe / name
            shutil.copyfile(dest / "lua" / name, copy)
            copy.chmod(0o644)
            args.append("--lua-init=@" + str(copy))
        probe.chmod(0o711)
        subprocess.run(args, check=True, env=env)
    data = {"version": bundle.VERSION, "commit": bundle.COMMIT,
            "source_date_epoch": epoch,
            "machine": platform.machine(), "system": "Linux", "packages": packages,
            "compiler": run(["cc", "--version"], env=env).splitlines()[0],
            "build_system": platform.freedesktop_os_release(), "binary_version": version,
            "files": {p.relative_to(dest).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in sorted(dest.rglob("*")) if p.is_file()}}
    (dest / "bundle.json").write_text(json.dumps(data, indent=2) + "\n")
    bundle.validate(dest)


def archive_metadata(member: tarfile.TarInfo) -> tarfile.TarInfo:
    member.mode = 0o755 if member.isdir() or member.name in EXECUTABLE_MEMBERS else 0o644
    member.uid = member.gid = member.mtime = 0
    member.uname = member.gname = "root"
    return member


def write_archive(tree: Path, archive: Path) -> None:
    with (
        archive.open("wb") as raw,
        gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as gz,
        tarfile.open(mode="w", fileobj=gz, format=tarfile.PAX_FORMAT) as tar,
    ):
        tar.add(tree, arcname="xgw", filter=archive_metadata)


def check_archive_runtime(archive: Path, unpacked: Path) -> None:
    """Проверить CLI, интерфейсы и комплект zapret2 после распаковки архива."""
    with tarfile.open(archive, mode="r:gz") as payload:
        payload.extractall(unpacked, filter="data")
    subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c",
         """\
import sys
from pathlib import Path

root = Path(sys.argv[1])
sys.path.insert(0, str(root / "src"))

import xgw.daemon
from xgw import zapret2_bundle
from xgw.cli import main
from xgw.gui.bundle import source_files
from xgw.watch.panel import PANEL_UI_FILES, UI_DIR

source_files(root / "vpn_ui")
zapret2_bundle.validate(root / zapret2_bundle.RELATIVE)
for name in PANEL_UI_FILES:
    asset = UI_DIR / name
    if asset.resolve() != asset or not asset.is_file() or not asset.stat().st_size:
        raise ValueError(f"Отсутствует обычный непустой файл веб-панели: {asset}")
raise SystemExit(main(["--help"]))
""",
         str(unpacked.resolve() / "xgw")],
        cwd=unpacked, check=True, stdout=subprocess.DEVNULL, timeout=30,
    )


def publish_archive(tree: Path, archive: Path, *, check_runtime: bool = False) -> None:
    import fcntl

    checksum = archive.with_name(archive.name + ".sha256")
    with tempfile.TemporaryDirectory(prefix=".xgw-release-", dir=archive.parent) as temp:
        staged_archive = Path(temp) / archive.name
        staged_checksum = Path(temp) / checksum.name
        write_archive(tree, staged_archive)
        if check_runtime:
            check_archive_runtime(staged_archive, Path(temp) / "unpacked")
        with staged_archive.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        staged_checksum.write_text(f"{digest}  {archive.name}\n", encoding="ascii")

        directory = os.open(archive.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(directory, fcntl.LOCK_EX)
            # Between the replacements, leave no checksum for a different archive.
            checksum.unlink(missing_ok=True)
            staged_archive.replace(archive)
            staged_checksum.replace(checksum)
        finally:
            os.close(directory)


def build(output: Path) -> Path:
    if platform.system() != "Linux":
        raise SystemExit("Сборка требует Linux и системные библиотеки; см. packaging/README.md")
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="xgw-release-") as temp:
        workspace = Path(temp)
        tree = workspace / "xgw"
        stage_sources(ROOT, tree)
        compile_bundle(tree, workspace)
        version = tomllib.loads((tree / "pyproject.toml").read_text())["project"]["version"]
        archive = output / f"xgw-{version}-linux-{platform.machine()}-zapret2.tar.gz"
        publish_archive(tree, archive, check_runtime=True)
        return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--output", type=Path, default=ROOT / "dist")
    mode.add_argument("--check-upstream", type=Path, metavar="GIT_DIR",
                      help="сверить исходники zapret2 с Git-объектами, доступными локально")
    args = parser.parse_args()
    if args.check_upstream is None:
        print(build(args.output.resolve()))
    else:
        try:
            count = verify_upstream_sources(ROOT, args.check_upstream.resolve())
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            sys.exit(f"UPSTREAM_SOURCE=FAIL: {exc}")
        print(f"UPSTREAM_SOURCE=PASS tag=v{bundle.VERSION} commit={bundle.COMMIT} files={count}")
