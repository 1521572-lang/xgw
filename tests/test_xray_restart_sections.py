import hashlib
import json
import os
import stat
import subprocess
import sys
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from docs.helpers import xray_restart_sections as check
from xgw.config import load
from xgw.fetch import FetchError
from xgw.generator import singbox, validate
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


def _dns_inputs(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    applied = check._project(paths, load(paths.config_file)[0])
    return paths, applied


def test_dns_input_status_uses_metadata_only_and_hides_paths(tmp_path, monkeypatch, capsys):
    paths = _runtime(tmp_path, monkeypatch)
    paths.xray_config_file.write_text("private", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["check", "--root", str(tmp_path), "--dns-input-status"])
    monkeypatch.setattr(Path, "open", lambda *a, **kw: pytest.fail("unexpected file read"))
    assert check.main() == 0
    output = capsys.readouterr()
    assert not output.err and "private" not in output.out and str(tmp_path) not in output.out
    assert json.loads(output.out) == {
        "inputs": {"settings": "readable", "xray": "readable",
                   "panel": "missing", "probe_fallback": "missing"},
        "eligible": True,
    }


def test_dns_input_status_blocks_missing_required_files(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    paths.config_file.unlink()
    result = check.dns_input_status(paths)
    assert result["inputs"]["xray"] == result["inputs"]["settings"] == "missing"
    assert result["eligible"] is False


def test_dns_input_status_blocks_denied_optional_file(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    paths.xray_config_file.touch()
    panel = check.managed.path_for(paths.config_file)
    panel.touch()
    monkeypatch.setattr(os, "access", lambda path, mode: path != panel and mode == os.R_OK)
    result = check.dns_input_status(paths)
    assert result["inputs"]["panel"] == "denied" and result["eligible"] is False


def test_dns_input_status_distinguishes_denied_metadata_and_unknown(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    original = Path.stat

    def fake_stat(path, *args, **kwargs):
        if path == paths.config_file:
            raise PermissionError("private")
        if path == paths.xray_config_file:
            raise OSError("private")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", fake_stat)
    result = check.dns_input_status(paths)
    assert result["inputs"]["settings"] == "denied" and result["inputs"]["xray"] == "unknown"
    assert result["eligible"] is False


def test_dns_input_status_blocks_nonregular_inputs(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    paths.xray_config_file.mkdir()
    result = check.dns_input_status(paths)
    assert result["inputs"]["xray"] == "not_regular" and result["eligible"] is False


def test_dns_input_status_rejects_mixed_actions(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["check", "--dns-input-status", "--dns-projection"])
    with pytest.raises(SystemExit) as exc:
        check.main()
    assert exc.value.code == 2 and not capsys.readouterr().out


def test_dns_input_projection_reports_settings_denied_without_details(
    tmp_path, monkeypatch, capsys
):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    original = Path.read_text

    def denied(path, *args, **kwargs):
        if path == paths.config_file:
            raise PermissionError("private")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", denied)
    monkeypatch.setattr(sys, "argv", ["check", "--root", str(tmp_path), "--dns-projection"])
    assert check.main() == 2
    output = capsys.readouterr()
    assert not output.out and output.err.strip() == "XRAY_SETTINGS_UNREADABLE"


def test_dns_input_projection_reports_invalid_settings_without_details(
    tmp_path, monkeypatch, capsys
):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    paths.config_file.write_text("private = [", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["check", "--root", str(tmp_path), "--dns-projection"])
    assert check.main() == 2
    output = capsys.readouterr()
    assert not output.out and output.err.strip() == "XRAY_SETTINGS_LOAD_FAILED"


def test_dns_input_projection_reports_build_failure_without_details(tmp_path, monkeypatch, capsys):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")

    def fail(*args, **kwargs):
        raise check.builder.BuildError("private")

    monkeypatch.setattr(check, "_project", fail)
    monkeypatch.setattr(sys, "argv", ["check", "--root", str(tmp_path), "--dns-projection"])
    assert check.main() == 2
    output = capsys.readouterr()
    assert not output.out and output.err.strip() == "XRAY_DNS_BUILD_FAILED"


def test_dns_projection_reports_unchanged_policy(tmp_path, monkeypatch):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    result = check.dns_projection(paths)
    assert result["fields"] == [] and result["restart_required"] is False
    assert result["hosts_deferred"] is False and result["servers"]["change"] == "unchanged"
    assert result["encrypted_servers"] == {"applied": True, "projected": True}


def test_dns_projection_separates_deferred_hosts(tmp_path, monkeypatch):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    applied["dns"]["hosts"]["private.example"] = ["192.0.2.42"]
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    result = check.dns_projection(paths)
    assert result["fields"] == [] and result["restart_required"] is False
    assert result["hosts_deferred"] is True and "private" not in json.dumps(result)


def test_dns_projection_classifies_strategy_and_unknown_fields(tmp_path, monkeypatch):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    applied["dns"].update(queryStrategy="private", private_key="private")
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    result = check.dns_projection(paths)
    assert result["restart_required"] is True and result["fields"] == ["queryStrategy", "other"]
    assert "private" not in json.dumps(result)


def test_dns_projection_reports_resolver_count(tmp_path, monkeypatch):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    servers = applied["dns"]["servers"]
    servers.append("192.0.2.42")
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    result = check.dns_projection(paths)
    assert result["restart_required"] is True and result["fields"] == ["servers"]
    assert result["servers"] == {
        "before_count": len(servers), "after_count": len(servers) - 1,
        "change": "count", "fields": [],
    }
    assert result["encrypted_servers"] == {"applied": False, "projected": True}


def test_dns_projection_distinguishes_order_and_duplicate_resolvers():
    first, last = {"address": "private", "tag": "a"}, {"address": "private", "tag": "b"}
    old = [first, last, first]
    assert check._dns_server_changes(old, [last, first, first])["change"] == "order"
    changed = check._dns_server_changes(old, [last, first, last])
    assert changed["change"] == "content" and changed["fields"] == ["tag"]


def test_dns_projection_reports_only_allowed_fields_without_writes(tmp_path, monkeypatch, capsys):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    applied["dns"]["servers"][0].update(address="private.example", tag="private",
                                        domains=["private"], private_key="private")
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    before = {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()}
    monkeypatch.setattr(sys, "argv", ["check", "--root", str(tmp_path), "--dns-projection"])
    assert check.main() == 0
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert not output.err and "private" not in output.out
    assert result["servers"]["fields"] == ["address", "domains", "other", "tag"]
    assert result["restart_required"] is True
    assert {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()} == before


def test_dns_projection_rejects_invalid_resolver_shapes(tmp_path, monkeypatch, capsys):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    applied["dns"]["servers"] = [None]
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["check", "--root", str(tmp_path), "--dns-projection"])
    assert check.main() == 2
    output = capsys.readouterr()
    assert not output.out and output.err.strip() == "XRAY_DNS_UNREADABLE"


def test_dns_projection_discards_changed_inputs(tmp_path, monkeypatch):
    paths, applied = _dns_inputs(tmp_path, monkeypatch)
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    project = check._project

    def replace_panel(paths, cfg):
        result = project(paths, cfg)
        check.managed.path_for(paths.config_file).write_text("{}", encoding="utf-8")
        return result

    monkeypatch.setattr(check, "_project", replace_panel)
    with pytest.raises(check.ProjectionError, match="INPUTS_CHANGED"):
        check.dns_projection(paths)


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


def _legacy_sniffing(projected):
    applied = _legacy(projected)
    for row in applied["inbounds"]:
        if row.get("tag") in check.CAPTURE_TAGS:
            row["sniffing"].pop("routeOnly", None)
            row["sniffing"].pop("domainsExcluded", None)
    return applied


def test_capture_sniffing_only_reconciles_old_flags_without_touching_listeners(
        tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy_sniffing(projected)
    before = deepcopy(applied)
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    plan = check.compare(paths, include_capture_sniffing=True)["reconcile"]
    assert plan["state"] == "staged"
    assert not plan["capture_change_required"] and not plan["remaining_restart_reasons"]
    details = plan["capture"]
    assert details["state"] == "sniffing_staged"
    assert details["changed"]["tproxy-in"] == ["sniffing"]
    assert details["sniffing_fields"]["tproxy-in"] == ["routeOnly", "domainsExcluded"]
    staged = check.staged_config(applied, projected, paths.xray_metrics_socket)
    expected_routing = deepcopy(staged["routing"])
    check._stage_capture_sniffing(staged, projected)
    assert check.capture_inbounds(staged) == check.capture_inbounds(projected)
    assert staged["routing"] == expected_routing and applied == before


def test_capture_listener_drift_blocks_even_with_sniffing_changes(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy_sniffing(projected)
    inbound = next(row for row in applied["inbounds"] if row["tag"] == "tproxy-in")
    inbound["port"] += 1
    plan = check.reconcile(applied, projected, paths.xray_metrics_socket,
                           include_capture_sniffing=True)
    assert plan["state"] == "blocked"
    assert plan["capture_change_required"]
    assert plan["capture"]["changed"]["tproxy-in"] == ["port", "sniffing"]
    assert plan["capture"]["state"] == "blocked"


def test_capture_details_never_expose_custom_inbound_tags(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy_sniffing(projected)
    applied["inbounds"].append({"tag": "private-unmanaged", "protocol": "tun"})
    plan = check.reconcile(applied, projected, paths.xray_metrics_socket,
                           include_capture_sniffing=True)
    assert plan["capture"]["unmanaged_or_duplicate"] and plan["capture"]["state"] == "blocked"
    assert "private-unmanaged" not in json.dumps(plan)


@pytest.fixture
def rotation_configs(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy_sniffing(projected)
    bridge = singbox.bridge_outbound(22001, "d", "private-password")
    applied["outbounds"].append(bridge | {"tag": "proxy-private-node"})
    active = {
        "inbounds": [{"tag": "sb-in-aabb1122-d", "listen_port": 22001}],
        "experimental": {
            "clash_api": {"external_controller": "127.0.0.1:10087", "secret": "private-key"},
        },
    }
    return paths, applied, active


def _write_rotation_configs(paths, applied, active):
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    paths.singbox_config_dir.mkdir(exist_ok=True)
    paths.singbox_config_file.write_text(json.dumps(active), encoding="utf-8")


def test_rotation_preflight_compares_plans_without_writes(rotation_configs, monkeypatch, capsys):
    paths, applied, active = rotation_configs
    _write_rotation_configs(paths, applied, active)
    before = {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()}
    monkeypatch.setattr(sys, "argv",
                        ["xray_restart_sections", "--root", str(paths.root),
                         "--rotation-preflight"])

    assert check.main() == 0
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert result["reconcile"]["state"] == "staged"
    assert result["rotation"] == {
        "reason": None,
        "bridge_ports": 1,
        "configured_bridge_ports": 1,
        "baseline_restart_reasons": ["секция metrics", "основные inbounds"],
        "reconciled_restart_reasons": [],
        "candidate_bridge_ports": 1,
        "candidate_ports_disjoint": True,
        "api_outbound_replacements": 1,
    }
    assert "private" not in output.out and "22001" not in output.out and not output.err
    assert {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()} == before


@pytest.mark.parametrize("reason", [
    "reconciliation_blocked", "wireguard", "no_active_bridge", "bridge_config_mismatch",
    "xray_restart_required",
])
def test_rotation_preflight_reports_blockers(rotation_configs, reason):
    paths, applied, active = rotation_configs
    if reason == "reconciliation_blocked":
        applied["policy"]["levels"]["0"]["connIdle"] += 1
    elif reason == "wireguard":
        active["endpoints"] = [{"type": "wireguard"}]
    elif reason == "no_active_bridge":
        applied["outbounds"][-1]["tag"] = "spare-private-node"
    elif reason == "bridge_config_mismatch":
        active["inbounds"][0]["listen_port"] += 1
    else:
        applied["outbounds"][-1]["tag"] = "private-unmanaged-bridge"
    _write_rotation_configs(paths, applied, active)

    result = check.rotation_preflight(paths)
    assert result["rotation"]["reason"] == reason
    if reason == "xray_restart_required":
        assert result["rotation"]["reconciled_restart_reasons"] == ["основные outbounds"]
        assert result["rotation"]["api_outbound_replacements"] is None


def test_rotation_preflight_rejects_changed_singbox_snapshot(rotation_configs, monkeypatch):
    paths, applied, active = rotation_configs
    _write_rotation_configs(paths, applied, active)
    project = check._project

    def replace_singbox(paths, cfg):
        paths.singbox_config_file.write_text("{}", encoding="utf-8")
        return project(paths, cfg)

    monkeypatch.setattr(check, "_project", replace_singbox)
    with pytest.raises(check.ProjectionError, match="INPUTS_CHANGED"):
        check.rotation_preflight(paths)


@pytest.mark.parametrize("flag", ["--rotation-preflight", "--automatic-rotation-preflight"])
@pytest.mark.parametrize("changed", ["xray", "settings", "panel", "probe-fallback"])
def test_rotation_preflight_rejects_late_projection_input_changes(
        rotation_configs, monkeypatch, capsys, flag, changed):
    paths, applied, active = rotation_configs
    _write_rotation_configs(paths, applied, active)
    path, data = {
        "xray": (paths.xray_config_file, "{}"),
        "settings": (paths.config_file, "# updated settings"),
        "panel": (check.managed.path_for(paths.config_file), "{}"),
        "probe-fallback": (check.target._fallback_file(paths), "{}"),
    }[changed]
    path.parent.mkdir(parents=True, exist_ok=True)
    project_rotation = check.rotation_projection

    def change_after_projection(*args, **kwargs):
        result = project_rotation(*args, **kwargs)
        path.write_text(data, encoding="utf-8")
        return result

    monkeypatch.setattr(check, "rotation_projection", change_after_projection)
    monkeypatch.setattr(sys, "argv", ["xray_restart_sections", "--root", str(paths.root), flag])
    assert check.main() == 2
    output = capsys.readouterr()
    assert not output.out and output.err.strip() == "INPUTS_CHANGED"


def test_automatic_preflight_with_only_spare_bridges(rotation_configs, monkeypatch, capsys):
    paths, applied, active = rotation_configs
    spare = applied["outbounds"][-1] | {"tag": "spare-nl-aabb1122"}
    member = {"tag": "proxy-nl-ddee4455", "protocol": "vless"}
    applied["outbounds"] = [row for row in applied["outbounds"]
                            if not row["tag"].startswith("proxy-")]
    applied["outbounds"].extend([spare, member])
    active["inbounds"].append({"tag": "sb-in-ddee4455-d", "listen_port": 22002})
    _write_rotation_configs(paths, applied, active)
    inventory = check.engine.inventory_file(paths)
    inventory.parent.mkdir(parents=True)
    inventory.write_text(json.dumps({
        "servers": [{"fingerprint": "ddee4455", "core": "dual", "name": "private-member"}],
    }), encoding="utf-8")
    monkeypatch.setattr(sys, "argv",
                        ["xray_restart_sections", "--root", str(paths.root),
                         "--automatic-rotation-preflight"])

    assert check.main() == 0
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert result["rotation"]["reason"] == "no_active_bridge"
    assert result["automatic_rotation"] == {
        "reason": None,
        "bridge_ports": 1,
        "configured_bridge_ports": 2,
        "baseline_restart_reasons": ["секция metrics", "основные inbounds"],
        "reconciled_restart_reasons": [],
        "candidate_bridge_ports": 1,
        "candidate_ports_disjoint": True,
        "api_outbound_replacements": 1,
    }
    assert result["admission"]["bridge_admission"] == {
        "total": 1, "unresolved": 0, "eligible_dual": 1, "prepared": 1,
    }
    assert not output.err
    assert all(value not in output.out for value in ("private-", "ddee4455", "aabb1122", "22001"))


def test_automatic_rotation_preflight_reports_unresolved_member_counts(
        rotation_configs, monkeypatch, capsys):
    paths, applied, active = rotation_configs
    applied["outbounds"].extend(
        {"tag": tag, "protocol": "vless"} for tag in (
            "proxy-nl-aaaa", "proxy-de-aaaa", "proxy-fr-bbbb", "proxy-us-cccc", "spare-nl-eeee",
        )
    )
    _write_rotation_configs(paths, applied, active)
    inventory = check.engine.inventory_file(paths)
    inventory.parent.mkdir(parents=True)
    inventory.write_text(json.dumps({"servers": [
        {"fingerprint": key, "core": "dual", "name": "private name"}
        for key in ("aaaa1111", "cccc1111", "cccc2222")
    ]}), encoding="utf-8")
    monkeypatch.setattr(sys, "argv",
                        ["xray_restart_sections", "--root", str(paths.root),
                         "--automatic-rotation-preflight"])

    assert check.main() == 0
    output = capsys.readouterr()
    admission = json.loads(output.out)["admission"]
    reasons = admission["bridge_unresolved_reasons"]
    assert reasons == {
        "duplicate_applied_prefix": 2, "missing_inventory_match": 2,
        "ambiguous_inventory_prefix": 1,
    }
    assert admission["bridge_admission"] == {
        "total": 5, "unresolved": sum(reasons.values()), "eligible_dual": 0, "prepared": 0,
    }
    assert all(value not in output.out for value in ("private", "aaaa1111", "proxy-nl", "22001"))
    assert not output.err


@pytest.mark.parametrize(("competing_name", "resolved"), [
    pytest.param("🇩🇪 private challenger", True, id="unique-tag-country"),
    pytest.param("NL private challenger", False, id="same-country"),
    pytest.param("private challenger", False, id="unknown-country"),
    pytest.param(None, False, id="missing-name"),
])
def test_automatic_rotation_preflight_uses_tag_country_for_prefix_collisions(
        rotation_configs, competing_name, resolved):
    paths, applied, active = rotation_configs
    bridge = applied["outbounds"][-1] | {"tag": "proxy-nl-aabb"}
    applied["outbounds"] = [row for row in applied["outbounds"]
                            if not row["tag"].startswith("proxy-")]
    applied["outbounds"].append(bridge)
    _write_rotation_configs(paths, applied, active)
    inventory = check.engine.inventory_file(paths)
    inventory.parent.mkdir(parents=True)
    inventory.write_text(json.dumps({"servers": [
        {"fingerprint": "aabb1122", "core": "dual", "name": "NL private member",
         "endpoint_country": "DE"},
        {"fingerprint": "aabb3344", "core": "dual", "name": competing_name,
         "endpoint_country": "NL"},
    ]}), encoding="utf-8")

    result = check.rotation_preflight(paths, include_automatic=True)
    admission = result["admission"]
    assert admission["bridge_admission"] == {
        "total": 1, "unresolved": int(not resolved),
        "eligible_dual": int(resolved), "prepared": int(resolved),
    }
    assert admission["bridge_unresolved_reasons"]["ambiguous_inventory_prefix"] == int(not resolved)
    cfg, _ = load(paths.config_file)
    assert check.engine.singbox_direct_candidates(cfg, paths, applied, active) == (
        ["aabb1122"] if resolved else []
    )
    summary = json.dumps(result)
    assert all(value not in summary for value in ("private", "aabb1122", "aabb3344", "22001"))


def test_automatic_rotation_preflight_rejects_spare_port_missing_from_singbox(rotation_configs):
    paths, applied, active = rotation_configs
    applied["outbounds"][-1]["tag"] = "spare-private-node"
    active["inbounds"][0]["listen_port"] += 1
    _write_rotation_configs(paths, applied, active)

    result = check.rotation_preflight(paths, include_automatic=True)
    assert result["rotation"]["reason"] == "no_active_bridge"
    assert result["automatic_rotation"]["reason"] == "bridge_config_mismatch"
    assert result["admission"]["bridge_admission"] is None
    assert result["admission"]["bridge_unresolved_reasons"] is None


def test_automatic_rotation_preflight_rejects_changed_inventory(rotation_configs, monkeypatch):
    paths, applied, active = rotation_configs
    _write_rotation_configs(paths, applied, active)
    inventory = check.engine.inventory_file(paths)
    inventory.parent.mkdir(parents=True)
    admission = check.engine.singbox_admission

    def replace_inventory(cfg, paths, xray, singbox_config, **kwargs):
        counts = admission(cfg, paths, xray, singbox_config, **kwargs)
        inventory.write_text('{"servers":[]}', encoding="utf-8")
        return counts

    monkeypatch.setattr(check.engine, "singbox_admission", replace_inventory)
    with pytest.raises(check.ProjectionError, match="INPUTS_CHANGED"):
        check.rotation_preflight(paths, include_automatic=True)


def test_xray_check_accepts_staged_capture_sniffing(monkeypatch):
    binary = os.environ.get("XGW_XRAY_BIN")
    if not binary:
        pytest.skip("XGW_XRAY_BIN is required for the isolated syntax rehearsal")
    with TemporaryDirectory(prefix="xgw-cap-", dir="/tmp") as work:
        paths = _runtime(Path(work), monkeypatch)
        projected = check._project(paths, load(paths.config_file)[0])
        applied = _legacy_sniffing(projected)
        for outbound in applied["outbounds"]:
            if outbound["tag"].startswith("proxy-"):
                # The synthetic participant must also be valid to the real parser.
                tag = outbound["tag"]
                outbound.clear()
                outbound.update(tag=tag, protocol="blackhole")
        staged = check.staged_config(applied, projected, paths.xray_metrics_socket)
        assert check._stage_capture_sniffing(staged, projected)["state"] == "sniffing_staged"
        ok, detail = validate.validate_config(staged, Path(binary))
        assert ok is True, detail


def test_export_rehearsal_keeps_exact_rollback_and_private_modes(tmp_path, monkeypatch, capsys):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy_sniffing(projected)
    applied["outbounds"].append({"tag": "proxy-private", "protocol": "blackhole"})
    original = (json.dumps(applied, indent=1) + "\r\n").encode()
    paths.xray_config_file.write_bytes(original)
    private = tmp_path / "private"
    private.mkdir(mode=0o700)
    output = private / "pair"
    monkeypatch.setattr(sys, "argv",
                        ["xray_restart_sections", "--root", str(tmp_path),
                         "--export-rehearsal", str(output)])

    assert check.main() == 0
    result = capsys.readouterr()
    assert "private" not in result.out and not result.err
    assert json.loads(result.out)["state"] == "staged"
    assert (output / "baseline.json").read_bytes() == original
    assert paths.xray_config_file.read_bytes() == original
    staged = json.loads((output / "candidate.json").read_bytes())
    assert staged["outbounds"][-1] == applied["outbounds"][-1]
    assert check.metrics.applied_endpoint(staged, paths.xray_metrics_socket) == (
        paths.xray_metrics_socket)
    assert stat.S_IMODE(output.stat().st_mode) == 0o700
    for line in (output / "configs.sha256").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        path = output / name
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    assert stat.S_IMODE((output / "configs.sha256").stat().st_mode) == 0o600
    assert check.main() == 2
    assert capsys.readouterr().err.strip() == "OUTPUT_EXISTS"
    assert (output / "baseline.json").read_bytes() == original


def test_export_leaves_no_files_for_public_parent_or_blocked_plan(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy_sniffing(projected)
    inbound = next(row for row in applied["inbounds"] if row["tag"] == "tproxy-in")
    inbound["port"] += 1
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    parent = tmp_path / "pair-parent"
    parent.mkdir()
    parent.chmod(0o755)
    output = parent / "pair"
    with pytest.raises(check.ProjectionError, match="OUTPUT_PARENT_NOT_PRIVATE"):
        check.export_rehearsal(paths, output)
    parent.chmod(0o700)
    with pytest.raises(check.ProjectionError, match="REHEARSAL_BLOCKED"):
        check.export_rehearsal(paths, output)
    assert list(parent.iterdir()) == []


@pytest.fixture
def rehearsal_pair(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    applied = _legacy_sniffing(projected)
    paths.xray_config_file.write_bytes((json.dumps(applied) + "\r\n").encode())
    parent = tmp_path / "pair-parent"
    parent.mkdir(mode=0o700)
    pair = parent / "pair"
    check.export_rehearsal(paths, pair)
    return paths, pair


def test_verify_rehearsal_uses_fresh_inputs_without_writes(rehearsal_pair, monkeypatch, capsys):
    paths, pair = rehearsal_pair
    before = {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()}
    monkeypatch.setattr(sys, "argv",
                        ["xray_restart_sections", "--root", str(paths.root),
                         "--verify-rehearsal", str(pair)])
    assert check.main() == 0
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert result["state"] == "verified"
    assert result["reconcile"]["state"] == "staged"
    assert result["reconcile"]["remaining_restart_reasons"] == []
    assert "sha256" not in output.out and not output.err
    assert {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()} == before


@pytest.mark.parametrize("action", ("--verify-rehearsal", "--verify-window-result"))
def test_window_verification_binds_to_pair(rehearsal_pair, monkeypatch, capsys, action):
    paths, pair = rehearsal_pair
    pin = hashlib.sha256((pair / "configs.sha256").read_bytes()).hexdigest()
    monkeypatch.setattr(sys, "argv", ["check", "--root", str(paths.root), action, str(pair),
                                     "--pair-sha256", pin])
    assert check.main() == 0
    capsys.readouterr()

    candidate = pair / "candidate.json"
    candidate.write_bytes(candidate.read_bytes() + b"\n")
    configs = {name: (pair / name).read_bytes() for name in ("baseline.json", "candidate.json")}
    (pair / "configs.sha256").write_bytes(check._rehearsal_manifest(configs))
    assert check.main() == 2
    output = capsys.readouterr()
    assert output.err.strip() == "PAIR_MANIFEST_PIN_MISMATCH"
    assert not output.out


@pytest.mark.parametrize(("candidate", "exit_code"), [
    ("accepted", 0), ("rejected", 3), ("timeout", 3),
])
def test_validate_rehearsal_checks_exact_bytes(
    rehearsal_pair, tmp_path, monkeypatch, capsys, candidate, exit_code,
):
    _, pair = rehearsal_pair
    expected = check._read_rehearsal(pair)
    pin = hashlib.sha256((pair / "configs.sha256").read_bytes()).hexdigest()
    xray = tmp_path / "xray"
    xray.touch()
    assets = tmp_path / "private-assets"
    assets.mkdir()
    checked = []

    def run(command, **options):
        assert command[:4] == [str(xray), "run", "-test", "-c"]
        path = Path(command[4])
        assert path.parent != pair
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert path.read_bytes() == expected[path.name]
        assert options["env"]["XRAY_LOCATION_ASSET"] == str(assets)
        assert options["stdout"] == options["stderr"] == subprocess.DEVNULL
        checked.append(path.name)
        if path.stem == "candidate" and candidate == "timeout":
            raise subprocess.TimeoutExpired(command, options["timeout"])
        return subprocess.CompletedProcess(command, int(path.stem == "candidate"
                                                        and candidate == "rejected"))

    monkeypatch.setattr(check.subprocess, "run", run)
    monkeypatch.setattr(sys, "argv",
                        ["check", "--validate-rehearsal", str(pair), "--pair-sha256", pin,
                         "--xray-bin", str(xray), "--xray-assets", str(assets)])
    assert check.main() == exit_code
    output = capsys.readouterr()
    assert "private" not in output.out and not output.err
    assert json.loads(output.out) == {
        "state": "verified" if exit_code == 0 else "failed",
        "configs": {"baseline": "accepted", "candidate": candidate},
    }
    assert checked == ["baseline.json", "candidate.json"]
    assert check._read_rehearsal(pair) == expected


@pytest.mark.parametrize("when", ("before", "during"))
def test_validate_rehearsal_rejects_replaced_pair_even_with_new_manifest(
    rehearsal_pair, tmp_path, monkeypatch, when,
):
    _, pair = rehearsal_pair
    pin = hashlib.sha256((pair / "configs.sha256").read_bytes()).hexdigest()
    xray = tmp_path / "xray"
    xray.touch()

    def replace_pair():
        candidate = pair / "candidate.json"
        candidate.write_bytes(candidate.read_bytes() + b"\n")
        configs = {name: (pair / name).read_bytes() for name in ("baseline.json", "candidate.json")}
        (pair / "configs.sha256").write_bytes(check._rehearsal_manifest(configs))

    def run(command, **options):
        if when == "before":
            pytest.fail("the validator must reject changed inputs before invoking Xray")
        replace_pair()
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(check.subprocess, "run", run)
    if when == "before":
        replace_pair()
    reason = "PAIR_MANIFEST_PIN_MISMATCH" if when == "before" else "PAIR_CHANGED_DURING_VALIDATION"
    with pytest.raises(check.ProjectionError, match=reason):
        check.validate_rehearsal(pair, pin, xray, tmp_path)


def test_verify_rehearsal_detects_new_baseline_even_when_json_is_equal(rehearsal_pair):
    paths, pair = rehearsal_pair
    paths.xray_config_file.write_bytes(paths.xray_config_file.read_bytes().replace(b"\r\n", b"\n"))
    with pytest.raises(check.ProjectionError, match="BASELINE_CHANGED"):
        check.verify_rehearsal(paths, pair)


@pytest.mark.parametrize(
    ("state", "metrics_transport"), [("baseline", "tcp"), ("candidate", "unix")],
)
def test_verify_window_result_reports_exact_config_without_service_calls(
        rehearsal_pair, monkeypatch, capsys, state, metrics_transport):
    paths, pair = rehearsal_pair
    expected = (pair / f"{state}.json").read_bytes()
    paths.xray_config_file.write_bytes(expected)

    def forbidden(*args, **kwargs):
        pytest.fail("the read-only result check touched systemd")

    monkeypatch.setattr(check, "SystemdXrayService", forbidden)
    monkeypatch.setattr(check.metrics, "fetch_metrics", forbidden)
    monkeypatch.setattr(sys, "argv", [
        "xray_restart_sections", "--root", str(paths.root), "--verify-window-result", str(pair),
    ])
    before = {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()}
    assert check.main() == 0
    output = capsys.readouterr()
    assert json.loads(output.out) == {"state": state, "metrics_transport": metrics_transport}
    assert not output.err
    assert {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()} == before


@pytest.mark.parametrize(
    ("state", "metrics_transport"), [("baseline", "tcp"), ("candidate", "unix")],
)
def test_verify_window_metrics_confirms_only_the_configured_endpoint(
        rehearsal_pair, monkeypatch, capsys, state, metrics_transport):
    paths, pair = rehearsal_pair
    expected = (pair / f"{state}.json").read_bytes()
    paths.xray_config_file.write_bytes(expected)
    endpoint = check.metrics.applied_endpoint(json.loads(expected), paths.xray_metrics_socket)
    calls = []

    def fetch_metrics(address, *, timeout):
        calls.append((address, timeout))
        return {"stats": {"private-label": 123}, "other": "private-value"}

    monkeypatch.setattr(check.metrics, "fetch_metrics", fetch_metrics)
    monkeypatch.setattr(sys, "argv", [
        "xray_restart_sections", "--root", str(paths.root), "--verify-window-result", str(pair),
        "--expect-window-state", state, "--verify-window-metrics",
    ])
    before = {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()}
    assert check.main() == 0
    output = capsys.readouterr()
    assert not output.err
    assert json.loads(output.out) == {
        "state": state, "metrics_transport": metrics_transport, "metrics": "confirmed",
    }
    assert calls == [(endpoint, 5.0)]
    assert {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()} == before


def test_verify_window_metrics_rejects_unexpected_file_before_probing(
        rehearsal_pair, monkeypatch, capsys):
    paths, pair = rehearsal_pair

    def forbidden(*args, **kwargs):
        pytest.fail("the expected file was not installed")

    monkeypatch.setattr(check.metrics, "fetch_metrics", forbidden)
    monkeypatch.setattr(sys, "argv", [
        "xray_restart_sections", "--root", str(paths.root), "--verify-window-result", str(pair),
        "--expect-window-state", "candidate", "--verify-window-metrics",
    ])
    assert check.main() == 2
    output = capsys.readouterr()
    assert not output.out
    assert output.err.strip() == "WINDOW_RESULT_UNEXPECTED_STATE"


@pytest.mark.parametrize("response", [
    {}, {"stats": []}, OSError("private endpoint"), FetchError("private endpoint"),
])
def test_verify_window_metrics_rejects_unconfirmed_metrics(
        rehearsal_pair, monkeypatch, capsys, response):
    paths, pair = rehearsal_pair

    def fetch_metrics(address, *, timeout):
        if isinstance(response, Exception):
            raise response
        return response

    monkeypatch.setattr(check.metrics, "fetch_metrics", fetch_metrics)
    monkeypatch.setattr(sys, "argv", [
        "xray_restart_sections", "--root", str(paths.root), "--verify-window-result", str(pair),
        "--verify-window-metrics",
    ])
    assert check.main() == 2
    output = capsys.readouterr()
    assert not output.out
    assert output.err.strip() == "WINDOW_METRICS_UNCONFIRMED"


@pytest.mark.parametrize("fetch_succeeds", [True, False])
def test_verify_window_metrics_rechecks_inputs_after_the_probe(
        rehearsal_pair, monkeypatch, fetch_succeeds):
    paths, pair = rehearsal_pair

    def fetch_metrics(address, *, timeout):
        paths.xray_config_file.write_bytes((pair / "candidate.json").read_bytes())
        if not fetch_succeeds:
            raise OSError("endpoint disappeared")
        return {"stats": {}}

    monkeypatch.setattr(check.metrics, "fetch_metrics", fetch_metrics)
    with pytest.raises(check.ProjectionError, match="INPUTS_CHANGED"):
        check.verify_window_result(paths, pair, expected_state="baseline", require_metrics=True)


@pytest.mark.parametrize("flags", [
    ("--verify-window-metrics",), ("--expect-window-state", "baseline"),
])
def test_verify_window_metrics_flags_require_result_action(monkeypatch, capsys, flags):
    monkeypatch.setattr(sys, "argv", ["xray_restart_sections", "--probe-window", *flags])
    with pytest.raises(SystemExit) as exc:
        check.main()
    assert exc.value.code == 2
    assert "require --verify-window-result" in capsys.readouterr().err


@pytest.mark.parametrize("filename", ["baseline.json", "candidate.json"])
def test_verify_window_result_rejects_reformatted_config(rehearsal_pair, filename):
    paths, pair = rehearsal_pair
    staged = json.loads((pair / filename).read_bytes())
    paths.xray_config_file.write_bytes((json.dumps(staged, separators=(",", ":")) + "\n").encode())
    with pytest.raises(check.ProjectionError, match="WINDOW_RESULT_CONFIG_MISMATCH"):
        check.verify_window_result(paths, pair)


@pytest.mark.parametrize(("marker", "reason"), [
    ("api_dirty_file", "XRAY_API_DIRTY"), ("pending_config_file", "XRAY_RESTART_PENDING"),
])
def test_verify_window_result_rejects_pending_changes(rehearsal_pair, marker, reason):
    paths, pair = rehearsal_pair
    pending = getattr(paths, marker)
    pending.parent.mkdir(parents=True, exist_ok=True)
    pending.touch()
    with pytest.raises(check.ProjectionError, match=reason):
        check.verify_window_result(paths, pair)


def test_verify_window_result_detects_config_replaced_during_read(rehearsal_pair, monkeypatch):
    paths, pair = rehearsal_pair
    read_pair = check._read_rehearsal

    def change_config(pair, *, manifest_sha256=None):
        files = read_pair(pair, manifest_sha256=manifest_sha256)
        paths.xray_config_file.write_bytes(files["candidate.json"])
        return files

    monkeypatch.setattr(check, "_read_rehearsal", change_config)
    with pytest.raises(check.ProjectionError, match="INPUTS_CHANGED"):
        check.verify_window_result(paths, pair)


@pytest.mark.parametrize("rehash", [False, True])
def test_verify_rehearsal_rejects_modified_candidate(rehearsal_pair, rehash):
    paths, pair = rehearsal_pair
    candidate = pair / "candidate.json"
    candidate.write_bytes(candidate.read_bytes() + b"\n")
    if rehash:
        contents = "".join(
            f"{hashlib.sha256((pair / name).read_bytes()).hexdigest()}  {name}\n"
            for name in ("baseline.json", "candidate.json")
        )
        (pair / "configs.sha256").write_text(contents, encoding="ascii")
    reason = "CANDIDATE_CHANGED" if rehash else "PAIR_CHECKSUM_MISMATCH"
    with pytest.raises(check.ProjectionError, match=reason):
        check.verify_rehearsal(paths, pair)


@pytest.mark.parametrize("reason", ["PAIR_NOT_PRIVATE", "PAIR_UNREADABLE"])
def test_verify_rehearsal_rejects_public_or_linked_files(rehearsal_pair, reason):
    paths, pair = rehearsal_pair
    candidate = pair / "candidate.json"
    if reason == "PAIR_NOT_PRIVATE":
        candidate.chmod(0o644)
    else:
        target = candidate.rename(pair / "moved.json")
        candidate.symlink_to(target)
    with pytest.raises(check.ProjectionError, match=reason):
        check.verify_rehearsal(paths, pair)


@pytest.mark.parametrize("reason", [
    "XRAY_API_DIRTY", "XRAY_RESTART_PENDING", "GENERATION_BUSY", "GENERATION_STATE_UNREADABLE",
])
def test_verify_rehearsal_reports_pending_work(rehearsal_pair, reason):
    paths, pair = rehearsal_pair
    paths.run.mkdir(parents=True)
    if reason == "XRAY_API_DIRTY":
        paths.api_dirty_file.touch()
    elif reason == "XRAY_RESTART_PENDING":
        paths.pending_config_file.touch()
    else:
        data = {"active": "legacy", "pending": {"slot": "blue"}}
        state = paths.run / "singbox-generations.json"
        state.write_text(json.dumps(data if reason == "GENERATION_BUSY" else {}), encoding="utf-8")
    with pytest.raises(check.ProjectionError, match=reason):
        check.verify_rehearsal(paths, pair)


def test_verify_rehearsal_rejects_marker_created_during_projection(rehearsal_pair, monkeypatch):
    paths, pair = rehearsal_pair
    project = check._project

    def mark_dirty(paths, cfg):
        paths.run.mkdir(parents=True)
        paths.api_dirty_file.touch()
        return project(paths, cfg)

    monkeypatch.setattr(check, "_project", mark_dirty)
    with pytest.raises(check.ProjectionError, match="INPUTS_CHANGED"):
        check.verify_rehearsal(paths, pair)


def test_apply_window_requires_confirmation_before_service_queries(monkeypatch, capsys):
    def forbidden(*args, **kwargs):
        pytest.fail("the command queried systemd before window confirmation")

    monkeypatch.setattr(check, "SystemdXrayService", forbidden)
    monkeypatch.setattr(sys, "argv", ["xray_restart_sections", "--apply-window", "/private/pair",
                                     "--pair-sha256", "a" * 64])
    assert check.main() == 2
    assert capsys.readouterr().err.strip() == "WINDOW_CONFIRMATION_REQUIRED"


def test_apply_window_rejects_a_shadow_root(tmp_path, monkeypatch, capsys):
    def forbidden(*args, **kwargs):
        pytest.fail("the command queried production systemd for a shadow root")

    monkeypatch.setattr(check, "SystemdXrayService", forbidden)
    monkeypatch.setattr(sys, "argv", [
        "xray_restart_sections", "--root", str(tmp_path),
        "--apply-window", str(tmp_path / "pair"), "--confirm-window",
    ])
    assert check.main() == 2
    assert capsys.readouterr().err.strip() == "WINDOW_REQUIRES_ROOT_ON_GATEWAY"


@pytest.mark.parametrize(("daemon_state", "pending", "reason"), [
    ("active", (), "XGW_DAEMON_ACTIVE"),
    ("inactive", ("xray",), "XRAY_CORE_UPDATE_PENDING"),
    ("inactive", (), "XRAY_RUNTIME_UNCONFIRMED"),
])
def test_apply_window_checks_service_state_before_writing(
    monkeypatch, daemon_state, pending, reason,
):
    class Service:
        def __init__(self, unit="xgw-xray.service"):
            self.unit = unit

        def _systemctl(self, *args):
            assert self.unit == "xgw.service"
            assert args == ("show", "-p", "ActiveState", "--value")
            return daemon_state

        def measurement_runtime(self):
            assert self.unit == "xgw-xray.service"
            return None

    monkeypatch.setattr(check, "SystemdXrayService", Service)
    monkeypatch.setattr(check.cores, "pending_updates", lambda _paths: pending)
    monkeypatch.setattr(os, "geteuid", lambda: 0)
    with pytest.raises(check.ProjectionError, match=reason):
        check.apply_window(Paths(Path("/")), Path("/private/pair"), confirmed=True)


@pytest.mark.parametrize("reason", [
    "XRAY_HTTPS_PROBE_URL_INVALID", "XRAY_HTTP_INBOUND_UNAVAILABLE",
])
def test_window_probe_rejects_invalid_route_without_connecting(tmp_path, monkeypatch, reason):
    paths = _runtime(tmp_path, monkeypatch)
    cfg, _warnings = load(paths.config_file)
    if reason == "XRAY_HTTPS_PROBE_URL_INVALID":
        cfg.probe.trace_url = "http://example.test/trace"
    else:
        applied = {"inbounds": [
            {"tag": "http-in", "protocol": "http", "listen": "0.0.0.0", "port": cfg.xray.http_port},
        ]}
        paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")

    def forbidden(*args, **kwargs):
        pytest.fail("the command tried to open a connection through an invalid route")

    monkeypatch.setattr(check.checks, "http_get_via_proxy", forbidden)
    with pytest.raises(check.ProjectionError, match=reason):
        check.window_https(paths, cfg)
