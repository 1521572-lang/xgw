import hashlib
import json
import platform
import shutil
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_install import Box

from docs.helpers import zapret2_bundle_evidence as evidence
from docs.helpers.install_code_readiness import release_bundle_status
from xgw import zapret2_bundle as bundle
from xgw.config import load
from xgw.desync import preflight


def make_bundle(root):
    root.mkdir(parents=True)
    for name in ("nfqws2", "lua/zapret-lib.lua", "lua/zapret-antidpi.lua", "LICENSE.txt"):
        path = root / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("fixture " + name)
    manifest = {"version": bundle.VERSION, "commit": bundle.COMMIT,
                "machine": platform.machine(), "system": "Linux",
                "files": {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in root.rglob("*") if p.is_file()}}
    (root / "bundle.json").write_text(json.dumps(manifest))
    return root


@pytest.mark.parametrize("target_state", ["ABSENT", "MATCH", "BLOCKED"])
def test_release_bundle_status_matches_installer_without_writing(tmp_path, target_state):
    candidate, root = tmp_path / "candidate", tmp_path / "root"
    source = make_bundle(candidate / bundle.RELATIVE)
    opt = root / "opt/xgw"
    # A previous version in the same prefix must not count as a conflict.
    previous = opt / "zapret2/1.0.8/nfqws2"
    previous.parent.mkdir(parents=True)
    previous.write_bytes(b"previous")
    target = opt / bundle.RELATIVE
    if target_state != "ABSENT":
        shutil.copytree(source, target)
        if target_state == "BLOCKED":
            (target / "nfqws2").write_bytes(b"changed")
    before = {path: path.read_bytes() for path in opt.rglob("*") if path.is_file()}

    assert release_bundle_status(candidate, root) == {
        "version": bundle.VERSION, "source": "VALID", "target": target_state,
    }
    assert {path: path.read_bytes() for path in opt.rglob("*") if path.is_file()} == before
    assert target.exists() == (target_state != "ABSENT")


def test_release_bundle_status_skips_target_for_invalid_source(tmp_path, monkeypatch):
    candidate = tmp_path / "candidate"
    source = make_bundle(candidate / bundle.RELATIVE)
    (source / "bundle.json").unlink()
    monkeypatch.setattr(bundle, "check_install_target", lambda *_: pytest.fail("target checked"))

    assert release_bundle_status(candidate, tmp_path / "root") == {
        "version": bundle.VERSION, "source": "INVALID", "target": "NOT_CHECKED",
    }


def test_managed_lua_pins_match_the_build_inputs():
    root = Path(__file__).resolve().parents[1]
    upstream = json.loads((root / "third_party/zapret2/UPSTREAM.json").read_text())
    commit, lua = preflight.MANAGED_RELEASES[bundle.VERSION]
    assert (upstream["version"], upstream["commit"]) == (bundle.VERSION, commit)
    for name in ("zapret-antidpi.lua", "zapret-lib.lua"):
        assert lua[name] == upstream["files"][f"lua/{name}"]
    config, _ = load(root / "config.example.toml")
    assert config.zapret2.binary == f"/opt/xgw/{bundle.RELATIVE}/nfqws2"
    assert config.zapret2.lua_dir == f"/opt/xgw/{bundle.RELATIVE}/lua"


def test_install_keeps_the_previous_version_at_its_original_path(tmp_path):
    opt = tmp_path / "opt"
    old = make_bundle(opt / "zapret2/1.0.8")
    manifest = json.loads((old / "bundle.json").read_text())
    manifest["version"] = "1.0.8"
    manifest["commit"] = "93fbe9af8110107f44b70dba1ee956a0902f65b6"
    (old / "bundle.json").write_text(json.dumps(manifest))
    before = {path: path.read_bytes() for path in old.rglob("*") if path.is_file()}

    source = make_bundle(tmp_path / "source")
    installed = bundle.install(source, opt)

    assert installed == opt / bundle.RELATIVE and installed != old
    assert bundle.validate(installed)["version"] == bundle.VERSION
    assert {path: path.read_bytes() for path in old.rglob("*") if path.is_file()} == before


def test_install_is_idempotent_and_wont_replace_different_bundle(tmp_path):
    source = make_bundle(tmp_path / "source")
    target = bundle.install(source, tmp_path / "opt")
    assert (target / "nfqws2").stat().st_mode & 0o777 == 0o755
    assert (target / "lua/zapret-lib.lua").stat().st_mode & 0o777 == 0o644
    assert bundle.install(source, tmp_path / "opt") == target
    original = (target / "nfqws2").read_bytes()
    (source / "nfqws2").write_text("replacement")
    manifest = json.loads((source / "bundle.json").read_text())
    manifest["files"]["nfqws2"] = hashlib.sha256(b"replacement").hexdigest()
    (source / "bundle.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="другой комплект"):
        bundle.install(source, tmp_path / "opt")
    assert (target / "nfqws2").read_bytes() == original


@pytest.mark.parametrize("failure", ["hash", "extra", "architecture", "symlink", "missing"])
def test_bad_bundle_does_not_create_target(tmp_path, failure):
    source = make_bundle(tmp_path / "source")
    if failure == "hash":
        (source / "nfqws2").write_text("changed")
    elif failure == "extra":
        (source / "extra").write_text("unexpected")
    elif failure == "architecture":
        manifest = json.loads((source / "bundle.json").read_text())
        manifest["machine"] = "wrong"
        (source / "bundle.json").write_text(json.dumps(manifest))
    elif failure == "symlink":
        (source / "extra").symlink_to(source / "nfqws2")
    else:
        (source / "lua/zapret-lib.lua").unlink()
    with pytest.raises(ValueError):
        bundle.install(source, tmp_path / "opt")
    assert not (tmp_path / "opt").exists()


def test_external_parent_is_never_used(tmp_path):
    source = make_bundle(tmp_path / "source")
    (tmp_path / "opt").mkdir()
    external = tmp_path / "external"
    external.mkdir()
    (tmp_path / "opt/zapret2").symlink_to(external, target_is_directory=True)
    with pytest.raises(ValueError, match="ссылкой"):
        bundle.install(source, tmp_path / "opt")
    assert not list(external.iterdir())


def test_read_only_evidence_accepts_legacy_directory_for_comparison(tmp_path):
    source = make_bundle(tmp_path / "source")
    legacy = tmp_path / "legacy"
    shutil.copytree(source, legacy)
    (legacy / "bundle.json").unlink()
    publisher = b"publisher fixture"
    (legacy / "nfqws2").write_bytes(publisher)
    installed = tmp_path / "installed"
    installed.symlink_to(legacy, target_is_directory=True)

    result = evidence.compare(installed, source, hashlib.sha256(publisher).hexdigest())

    assert result == {
        "layout": "LINKED", "installed": "AVAILABLE", "manifest": "ABSENT",
        "xgw_archive": {
            "nfqws2": "DIFFERENT", "lua/zapret-lib.lua": "MATCH", "lua/zapret-antidpi.lua": "MATCH",
        },
        "publisher_binary": "MATCH",
    }
    assert not (legacy / "bundle.json").exists()
    assert (legacy / "nfqws2").read_bytes() == publisher
    with pytest.raises(ValueError, match="ссылка"):
        bundle.validate(installed)


def test_read_only_evidence_refuses_linked_files_and_invalid_reference(tmp_path):
    source = make_bundle(tmp_path / "source")
    installed = tmp_path / "installed"
    installed.mkdir()
    (installed / "nfqws2").symlink_to(source / "nfqws2")
    publisher = hashlib.sha256((source / "nfqws2").read_bytes()).hexdigest()

    result = evidence.compare(installed, source, publisher)

    assert result["xgw_archive"]["nfqws2"] == "LINKED"
    assert result["xgw_archive"]["lua/zapret-lib.lua"] == "MISSING"
    assert result["publisher_binary"] == "UNAVAILABLE"
    (source / "nfqws2").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="контрольная сумма"):
        evidence.compare(installed, source, publisher)


@pytest.mark.parametrize(("replace", "expected"), [(False, "MATCH"), (True, "DIFFERENT")])
def test_read_only_evidence_distinguishes_reference_build_from_unknown(tmp_path, replace, expected):
    source = make_bundle(tmp_path / "source")
    installed = tmp_path / "installed"
    shutil.copytree(source, installed)
    if replace:
        (installed / "nfqws2").write_bytes(b"unknown build")
    publisher = hashlib.sha256(b"publisher fixture").hexdigest()

    result = evidence.compare(installed, source, publisher)

    assert result["layout"] == "DIRECT"
    assert result["manifest"] == "PRESENT"
    assert result["xgw_archive"]["nfqws2"] == expected
    assert result["publisher_binary"] == "DIFFERENT"


def test_installer_checks_bundle_before_any_system_changes_even_force(tmp_path):
    box = Box(tmp_path / "machine")
    installer = box.installer()
    installer.source_root = tmp_path / "release"
    source = make_bundle(installer.source_root / bundle.RELATIVE)
    (source / "nfqws2").write_text("corrupt")
    assert installer.run(assume_yes=True, force=True) == 1
    assert not box.paths.journal_file.exists()
    assert "повреждён комплект" in box.text()


@pytest.mark.parametrize("name", ["bundle.json", "nfqws2", "extra"])
def test_install_rejects_nonregular_entries_before_system_changes(tmp_path, monkeypatch, name):
    box = Box(tmp_path / "machine")
    installer = box.installer()
    installer.source_root = tmp_path / "release"
    source = make_bundle(installer.source_root / bundle.RELATIVE)
    entry = source / name
    if name == "extra":
        entry.write_text("fixture")

    lstat = Path.lstat

    def entry_lstat(path):
        if path == entry:
            return SimpleNamespace(st_mode=stat.S_IFSOCK)
        return lstat(path)

    monkeypatch.setattr(Path, "lstat", entry_lstat)
    monkeypatch.setattr(installer, "facts", lambda: pytest.fail("installer read system facts"))

    assert installer.run(assume_yes=True, force=True) == 1
    assert "повреждён комплект zapret2" in box.text()
    assert not box.paths.journal_file.exists()


@pytest.mark.parametrize("kind", ["legacy_link", "different_bundle", "parent_file"])
def test_installer_rejects_bundle_conflict_before_system_changes(tmp_path, monkeypatch, kind):
    box = Box(tmp_path / "machine")
    installer = box.installer()
    installer.source_root = tmp_path / "release"
    make_bundle(installer.source_root / bundle.RELATIVE)
    target = box.paths.opt / bundle.RELATIVE
    target.parent.mkdir(parents=True)
    if kind == "legacy_link":
        legacy = tmp_path / "legacy"
        legacy.mkdir()
        (legacy / "nfqws2").write_bytes(b"publisher bytes")
        target.symlink_to(legacy, target_is_directory=True)
    elif kind == "different_bundle":
        make_bundle(target)
        path = target / "bundle.json"
        manifest = json.loads(path.read_text())
        manifest["compiler"] = "previous build"
        path.write_text(json.dumps(manifest))
    else:
        target.parent.rmdir()
        target.parent.write_bytes(b"file")
    before = box.paths.config_file.read_bytes()
    monkeypatch.setattr(installer, "facts", lambda: pytest.fail("installer read system facts"))

    assert installer.run(assume_yes=True, force=True) == 1

    assert "конфликт установленного комплекта zapret2" in box.text()
    assert not box.paths.journal_file.exists()
    assert box.paths.config_file.read_bytes() == before
    if kind == "legacy_link":
        assert target.is_symlink()
        assert (legacy / "nfqws2").read_bytes() == b"publisher bytes"
    elif kind == "different_bundle":
        assert bundle.validate(target)["compiler"] == "previous build"
    else:
        assert target.parent.read_bytes() == b"file"


def test_installer_copies_bundle_and_preserves_config(tmp_path):
    from xgw.gui.bundle import copy_to_stage

    box = Box(tmp_path / "machine")
    installer = box.installer()
    installer.source_root = tmp_path / "release"
    make_bundle(installer.source_root / bundle.RELATIVE)
    copy_to_stage(Path(__file__).resolve().parents[1] / "vpn_ui", installer.source_root / "vpn_ui")
    before = box.paths.config_file.read_bytes()
    facts = installer.facts()
    assert set(bundle.RUNTIME_PACKAGES) <= set(facts.packages)
    # Проверяем системную часть, без запуска сети/служб nfqws2.
    box.paths.singbox_config_dir.mkdir(parents=True, exist_ok=True)
    installer._system(facts)
    bundle.validate(box.paths.opt / bundle.RELATIVE)
    assert box.paths.config_file.read_bytes() == before
    assert not box.system.commands("systemctl", "start", "xgw-zapret2.service")


@pytest.mark.parametrize("legacy_version", ["1.0.7", "1.0.8"])
def test_explicit_external_paths_survive_config_loading(tmp_path, legacy_version):
    path = tmp_path / "config.toml"
    path.write_text('[zapret2]\nbinary="/opt/zapret2/nfqws2"\nlua_dir="/opt/zapret2/lua"\n')
    cfg, _ = load(path)
    assert cfg.zapret2.binary == "/opt/zapret2/nfqws2"
    assert cfg.zapret2.lua_dir == "/opt/zapret2/lua"
    path.write_text("")
    cfg, _ = load(path)
    assert cfg.zapret2.binary == f"/opt/xgw/zapret2/{bundle.VERSION}/nfqws2"
    prefix = f"/opt/xgw/zapret2/{legacy_version}"
    path.write_text(f'[zapret2]\nbinary="{prefix}/nfqws2"\nlua_dir="{prefix}/lua"\n')
    cfg, _ = load(path)
    assert cfg.zapret2.binary == f"{prefix}/nfqws2"
    assert cfg.zapret2.lua_dir == f"{prefix}/lua"
