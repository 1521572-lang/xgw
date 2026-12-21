"""Contracts for the isolated installed-panel acceptance runner."""

import hashlib
import shutil
import subprocess
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from docs.helpers import release_archive_panel as release


def _archive(root, altered=None):
    archive = root / "payload.tar.gz"
    with tarfile.open(archive, "w:gz") as payload:
        for name in release.MODULES:
            source = release.ROOT / "src/xgw" / name
            if name == altered:
                source = root / "old.py"
                source.write_text("# stale module")
            payload.add(source, arcname=f"xgw/src/xgw/{name}")
    return archive, hashlib.sha256(archive.read_bytes()).hexdigest()


def _stage(source, prefix, env):
    assert env["XGW_ROOT"] == str(prefix)
    shutil.copytree(source / "src/xgw", prefix / release.PACKAGE)


def _junit(path, fault=None):
    root = ET.Element("testsuite")
    for module, names in release.CASES.items():
        for name in names:
            ET.SubElement(root, "testcase", classname=module, name=name)
    if fault == "missing":
        root.remove(root[0])
    elif fault == "duplicate":
        root.append(root[0])
    elif fault == "wrong_module":
        root[0].set("classname", "test_other")
    elif fault:
        ET.SubElement(root[0], fault, message="test fault")
    ET.ElementTree(root).write(path)


def test_packed_suite_isolated_and_cleaned(monkeypatch, tmp_path, capsys):
    archive, digest = _archive(tmp_path)
    output = tmp_path / "logs"
    monkeypatch.setattr(release, "stage", _stage)

    def launch(cmd, *, cwd, env, check, timeout, **kwargs):
        assert cmd[1:5] == ["-I", "-B", "-c", release.DRIVER]
        lib, tests, junit = map(Path, cmd[5:8])
        assert cwd == tests and not (tests.parent / "src").exists()
        assert "PYTHONPATH" not in env and env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] == "1"
        assert lib == Path(env["XGW_ROOT"]) / "opt/xgw/lib"
        assert (lib / "xgw/watch/panel_netcheck.py").is_file()
        assert {p.name for p in tests.iterdir()} == {
            "test_panel.py", "test_netcheck.py", "conftest.py", "test_ops.py",
            "fakexray.py", "fakenet.py", "fakesys.py", "links.py",
        }
        assert len(set(cmd[8:])) == len(cmd[8:]) == 18
        concurrent = "test_panel.py::test_state_keeps_one_snapshot_while_writer_commits"
        for journal in ("delete", "wal"):
            assert f"{concurrent}[{journal}]" in cmd
        assert check and 0 < timeout <= 600
        _junit(junit)

    monkeypatch.setattr(release.subprocess, "run", launch)
    release.rehearse(archive, digest, output)
    assert "PACKED_PANEL=PASS CASES=18" in capsys.readouterr().out
    assert {p.name for p in output.iterdir()} == {"PACKED_PANEL.log", "PACKED_PANEL.xml"}


@pytest.mark.parametrize("module", ["watch/panel.py", "watch/panel_netcheck.py"])
@pytest.mark.parametrize("location", ["archive", "installed", "after"])
def test_changed_panel_code_rejected(monkeypatch, tmp_path, module, location):
    archive, digest = _archive(tmp_path, module if location == "archive" else None)
    output = tmp_path / "logs"

    def stage(source, prefix, env):
        assert location != "archive"
        _stage(source, prefix, env)
        if location == "installed":
            (prefix / release.PACKAGE / module).write_text("# replaced")

    def launch(cmd, **kwargs):
        assert location == "after"
        (Path(cmd[5]) / "xgw" / module).write_text("# replaced")
        _junit(Path(cmd[7]))

    monkeypatch.setattr(release, "stage", stage)
    monkeypatch.setattr(release.subprocess, "run", launch)
    with pytest.raises(ValueError, match="differs from pinned source"):
        release.rehearse(archive, digest, output)
    assert not list(output.glob("stage-*"))


def test_bad_archive_hash_never_staged(monkeypatch, tmp_path):
    archive, _ = _archive(tmp_path)
    monkeypatch.setattr(release, "stage", lambda *_: pytest.fail("unexpected installation"))
    with pytest.raises(ValueError, match="SHA-256"):
        release.rehearse(archive, "0" * 64, tmp_path / "logs")


@pytest.mark.parametrize("fault", ["wrong_module", "duplicate", "missing", "skipped", "failure",
                                   "error"])
def test_junit_requires_exact_passing_cases(tmp_path, fault):
    path = tmp_path / "result.xml"
    _junit(path, fault)
    with pytest.raises(ValueError):
        release.check_junit(path, tmp_path)


def test_runner_failure_cleans_prefix_and_keeps_log(monkeypatch, tmp_path):
    archive, digest = _archive(tmp_path)
    output = tmp_path / "logs"

    def fail(cmd, **kwargs):
        raise subprocess.TimeoutExpired(cmd, 600)

    monkeypatch.setattr(release, "stage", _stage)
    monkeypatch.setattr(release.subprocess, "run", fail)
    with pytest.raises(subprocess.TimeoutExpired):
        release.rehearse(archive, digest, output)
    assert list(output.iterdir()) == [output / "PACKED_PANEL.log"]


@pytest.mark.parametrize("reason", ["root", "network", "host"])
def test_runner_refuses_nonisolated_execution(monkeypatch, tmp_path, reason):
    interfaces = [(1, "lo")]
    if reason == "network":
        interfaces.append((2, "eth0"))

    def reject_host(cmd, **kwargs):
        assert reason == "host" and cmd == ["systemd-detect-virt", "--vm", "--quiet"]
        raise subprocess.CalledProcessError(1, cmd)

    monkeypatch.setattr(release.os, "geteuid", lambda: 0 if reason == "root" else 1000)
    monkeypatch.setattr(release.socket, "if_nameindex", lambda: interfaces)
    monkeypatch.setattr(release.sys, "argv", [
        "panel", "--archive", __file__, "--sha256", "0" * 64, "--output", str(tmp_path / "logs"),
    ])
    monkeypatch.setattr(release.subprocess, "run", reject_host)
    monkeypatch.setattr(release, "rehearse", lambda *_: pytest.fail("unexpected staging"))
    if reason == "host":
        assert release.main() == 1
    else:
        with pytest.raises(SystemExit) as exc:
            release.main()
        assert exc.value.code == 2
