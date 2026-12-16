"""Read-only preflight for a version change across Xray outbound formats."""

import json
import os
import shutil

import pytest
from test_xray_outbound_layout import ACCOUNTS, MARKER, nested

from xgw import cli, cores
from xgw.parsers import convert
from xgw.paths import Paths, atomic_write_json
from xgw.xraycore import update


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    paths = Paths(root=tmp_path / "gateway")
    monkeypatch.setenv("XGW_ROOT", str(paths.root))
    paths.xray_bin.parent.mkdir(parents=True)
    paths.xray_bin.write_bytes(b"fixture")
    candidate = tmp_path / "candidate"
    candidate.write_bytes(MARKER)
    applied = {"outbounds": [nested("socks")],
               "inbounds": [{"protocol": "tun"}, {"protocol": "http"}],
               "log": {"access": "/private/fixture.log"}}
    atomic_write_json(paths.xray_config_file, applied)
    monkeypatch.setattr(update, "check_new", lambda _binary, _applied: "")
    return paths, candidate, applied


def test_preflight_cli_checks_all_configs_without_writing_them(checkout, monkeypatch, capsys):
    paths, candidate, applied = checkout
    for path in (paths.last_good_file, paths.pending_config_file):
        atomic_write_json(path, applied)
    files = (paths.xray_config_file, paths.last_good_file, paths.pending_config_file)
    before = [path.read_bytes() for path in files]
    seen = []

    def native(config, kernel):
        assert config["inbounds"] == [{"protocol": "http"}]
        assert config["log"] == {"loglevel": "none"}
        seen.append((kernel, config["outbounds"][0]["settings"]))
        return True, ""

    monkeypatch.setattr(update.validate, "validate_config", native)
    assert cli.main(["cores", "preflight-xray", str(candidate)]) == 0
    report = json.loads(capsys.readouterr().out)
    expected = {"state": "pass", "converted": 1, "current": "pass", "candidate": "pass"}
    assert report == {"ready": True, "reason": "", "files": {
        "applied": expected | {"original": "pass"}, "last_good": expected, "pending": expected,
    }}
    projected = convert.xray_flat_outbound(applied["outbounds"][0])["settings"]
    assert seen.count((paths.xray_bin, projected)) == seen.count((candidate, projected)) == 3
    assert seen.count((paths.xray_bin, applied["outbounds"][0]["settings"])) == 1
    assert [path.read_bytes() for path in files] == before
    assert not paths.config_file.exists() and not paths.cores_state_file.exists()


def test_preflight_stops_if_rollback_kernel_cannot_read_shared_form(checkout, monkeypatch, capsys):
    paths, candidate, _ = checkout

    def native(config, kernel):
        target = config["outbounds"][0]["settings"]
        return kernel == candidate or "servers" in target, "private-fixture-password"

    monkeypatch.setattr(update.validate, "validate_config", native)
    assert cli.main(["cores", "preflight-xray", str(candidate)]) == 1
    output = capsys.readouterr().out
    report = json.loads(output)
    assert report["reason"] == "config_incompatible"
    assert report["files"]["applied"] == {
        "state": "blocked", "converted": 1, "current": "rejected",
        "candidate": "pass", "original": "pass",
    }
    assert report["files"]["last_good"] == report["files"]["pending"] == {"state": "absent"}
    assert "private-fixture-password" not in output
    assert "servers" in json.loads(paths.xray_config_file.read_bytes())["outbounds"][0]["settings"]


def test_preflight_rejects_configuration_changed_during_check(checkout, monkeypatch):
    paths, candidate, applied = checkout
    before = paths.xray_config_file.read_bytes()

    def native(_config, _kernel):
        assert paths.xray_config_file.exists()
        if paths.xray_config_file.read_bytes() == before:
            atomic_write_json(paths.xray_config_file, applied | {"routing": {"rules": []}})
        return True, ""

    monkeypatch.setattr(update.validate, "validate_config", native)
    report = update.preflight_transition(paths, candidate)
    assert report["ready"] is False
    assert report["reason"] == "state_changed"


@pytest.mark.parametrize(("which", "reason"), [
    ("api", "api_dirty"), ("core", "core_update_pending"),
])
def test_preflight_stops_while_a_transition_is_unsettled(checkout, monkeypatch, which, reason):
    paths, candidate, _ = checkout
    if which == "api":
        path = paths.api_dirty_file
    else:
        path = cores._pending_update(paths, "xray")
    atomic_write_json(path, {})
    monkeypatch.setattr(update.validate, "validate_config", lambda *args: pytest.fail("validated"))
    assert update.preflight_transition(paths, candidate) == {
        "ready": False, "reason": reason, "files": {},
    }


def test_preflight_requires_a_valid_applied_configuration(checkout, monkeypatch):
    paths, candidate, _ = checkout
    monkeypatch.setattr(update.validate, "validate_config", lambda *args: pytest.fail("validated"))
    paths.xray_config_file.unlink()
    assert update.preflight_transition(paths, candidate)["files"]["applied"] == {"state": "missing"}
    paths.xray_config_file.write_text("{", encoding="utf-8")
    report = update.preflight_transition(paths, candidate)
    assert report["files"]["applied"] == {"state": "unreadable"}
    atomic_write_json(paths.xray_config_file, {"outbounds": [None]})
    assert update.preflight_transition(paths, candidate)["files"]["applied"] == {"state": "invalid"}


@pytest.mark.parametrize("direction", ["forward", "return"])
def test_real_xray_preflight_in_both_directions(tmp_path, monkeypatch, capsys, direction):
    stable = os.environ.get("XGW_LAYOUT_STABLE_XRAY")
    flat = os.environ.get("XGW_LAYOUT_FLAT_XRAY")
    if not stable or not flat:
        pytest.skip("нужны два закреплённых бинарника Xray")
    paths = Paths(root=tmp_path)
    monkeypatch.setenv("XGW_ROOT", str(paths.root))
    active, candidate = (stable, flat) if direction == "forward" else (flat, stable)
    paths.xray_bin.parent.mkdir(parents=True)
    shutil.copy2(active, paths.xray_bin)
    outbounds = [nested(protocol) for protocol in ACCOUNTS]
    if direction == "return":
        outbounds = [convert.xray_flat_outbound(item) for item in outbounds]
    atomic_write_json(paths.xray_config_file, {"outbounds": outbounds})
    before = paths.xray_config_file.read_bytes()
    assert cli.main(["cores", "preflight-xray", candidate]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["ready"] is True
    assert report["files"]["applied"] == {
        "state": "pass", "converted": 6 if direction == "forward" else 0,
        "current": "pass", "candidate": "pass", "original": "pass",
    }
    assert paths.xray_config_file.read_bytes() == before
