import json
import sys
from copy import deepcopy

import pytest

from docs.helpers import xray_restart_sections as check
from xgw.config import load
from xgw.paths import Paths


def _runtime(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    paths.xray_config_dir.mkdir(parents=True)
    paths.config_file.write_text("", encoding="utf-8")
    monkeypatch.setattr(check.engine, "containers_tun", lambda _cfg: False)
    return paths


def test_projection_reports_only_fixed_changes_and_observatory_field_names(
        tmp_path, monkeypatch, capsys):
    paths = _runtime(tmp_path, monkeypatch)
    applied = check._project(paths, load(paths.config_file)[0])
    applied["burstObservatory"]["pingConfig"]["destination"] = "https://private.example/probe"
    applied["policy"]["levels"]["0"]["connIdle"] += 1
    applied["dns"]["hosts"]["private.example"] = ["192.0.2.42"]
    applied["outbounds"].append({"tag": "private-custom-chain", "protocol": "freedom"})
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    before = paths.xray_config_file.read_bytes()
    monkeypatch.setattr(sys, "argv", ["xray_restart_sections", "--root", str(tmp_path)])
    assert check.main() == 0
    output = capsys.readouterr().out
    assert json.loads(output) == {
        "restart_reasons": ["секция policy", "секция burstObservatory"],
        "observatory_fields": ["destination"],
    }
    assert "private" not in output and paths.xray_config_file.read_bytes() == before


def test_projection_matches_unchanged_sections(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    paths.xray_config_file.write_text(json.dumps(projected), encoding="utf-8")
    assert check.compare(paths) == {"restart_reasons": [], "observatory_fields": []}


def test_projection_stops_if_applied_configuration_changes(tmp_path, monkeypatch, capsys):
    paths = _runtime(tmp_path, monkeypatch)
    project = check._project
    cfg, _warnings = load(paths.config_file)
    paths.xray_config_file.write_text(json.dumps(project(paths, cfg)), encoding="utf-8")

    def replace_applied(paths, cfg):
        paths.xray_config_file.write_text("{}", encoding="utf-8")
        return project(paths, cfg)

    monkeypatch.setattr(check, "_project", replace_applied)
    monkeypatch.setattr(sys, "argv", ["xray_restart_sections", "--root", str(tmp_path)])
    assert check.main() == 2
    result = capsys.readouterr()
    assert not result.out and result.err.strip() == "INPUTS_CHANGED"


def _legacy(projected):
    applied = deepcopy(projected)
    applied["metrics"]["listen"] = "127.0.0.1:10086"
    applied["inbounds"] = [row for row in applied["inbounds"]
                           if row["tag"] != check.metrics.INBOUND_TAG]
    applied["routing"]["rules"].remove(check.METRICS_RULE)
    return applied


def test_reconcile_stages_metrics_and_existing_builtin_without_moving_bridges(
        tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy(projected)
    direct = next(row for row in applied["outbounds"] if row["tag"] == "direct")
    direct["settings"]["domainStrategy"] = "UseIP" if (
        direct["settings"]["domainStrategy"] == "UseIPv4") else "UseIPv4"
    bridge = {"tag": "proxy-existing", "protocol": "socks",
              "settings": {"servers": [{"address": "127.0.0.1", "port": 22001}]}}
    applied["outbounds"].insert(0, bridge)
    applied["routing"]["rules"].append({"type": "field", "outboundTag": bridge["tag"]})
    before = deepcopy(applied)

    staged = check.staged_config(applied, projected, paths.xray_metrics_socket)
    assert applied == before
    assert staged["outbounds"][0] == bridge
    assert staged["routing"]["rules"][1:] == before["routing"]["rules"]
    assert check.capture_inbounds(staged) == check.capture_inbounds(before)
    assert check.reconcile(applied, projected, paths.xray_metrics_socket) == {
        "state": "staged", "metrics_before": "tcp", "metrics_after": "unix",
        "capture_change_required": False, "remaining_restart_reasons": [],
        "restart_reasons": ["секция metrics", "основные inbounds", "основные outbounds"],
    }


def test_reconcile_detects_remaining_capture_drift_and_preserves_its_inbound(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy(projected)
    applied["inbounds"].append({"tag": "extra-capture", "protocol": "tun"})
    staged = check.staged_config(applied, projected, paths.xray_metrics_socket)
    assert check.capture_inbounds(staged) == check.capture_inbounds(applied)
    plan = check.reconcile(applied, projected, paths.xray_metrics_socket)
    assert plan["state"] == "blocked" and plan["capture_change_required"]
    assert plan["remaining_restart_reasons"] == ["основные inbounds"]


def test_reconcile_rejects_a_custom_rule_using_the_metrics_listener(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy(projected)
    applied["routing"]["rules"].insert(0, {**check.METRICS_RULE, "outboundTag": "direct"})
    with pytest.raises(check.ProjectionError, match="CUSTOM_METRICS_RULE"):
        check.staged_config(applied, projected, paths.xray_metrics_socket)


def test_reconcile_cli_reports_unchanged_unix_layout_without_publishing_config(
        tmp_path, monkeypatch, capsys):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    paths.xray_config_file.write_text(json.dumps(projected), encoding="utf-8")
    before = paths.xray_config_file.read_bytes()
    monkeypatch.setattr(sys, "argv",
                        ["xray_restart_sections", "--root", str(tmp_path), "--reconcile"])
    assert check.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["reconcile"] == {
        "state": "unchanged", "metrics_before": "unix", "metrics_after": "unix",
        "capture_change_required": False, "restart_reasons": [], "remaining_restart_reasons": [],
    }
    assert set(result) == {"restart_reasons", "observatory_fields", "reconcile"}
    assert paths.xray_config_file.read_bytes() == before
