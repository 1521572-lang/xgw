"""Ровно путь G1: без VM-сети и запуска процессов, с настоящим API-планировщиком."""

import copy
import json
import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from xgw import cli, zapret2
from xgw.apply import singbox_generation as g
from xgw.apply import singbox_probe as probe
from xgw.apply import singbox_process as p
from xgw.apply.applier import Applier
from xgw.apply.singbox import SingboxCore
from xgw.config import DEFAULT_PROBE_SIZE, Config
from xgw.daemon import SINGBOX_RETRY, Daemon
from xgw.generator import singbox as sb
from xgw.paths import Paths, atomic_write_json
from xgw.watch.checks import DownloadResult
from xgw.watch.standalone import _return_to_vpn, _stop_bridges
from xgw.xraycore.api import ApiError
from xgw.xraycore.service import XrayServiceError

NL = chr(10)
REAL_BRIDGE_CHECK = g.bridge_check
REAL_START = p.start
REAL_STOPPED = p.stopped


@pytest.fixture
def gateway(tmp_path, monkeypatch):
    paths, cfg = Paths(tmp_path), Config()
    paths.singbox_config_dir.mkdir(parents=True)
    if os.geteuid() != 0:
        # Тесты от владельца без sudo (ТЗ на машине, отчёт bridge-order): chown файла
        # поколения на root запрещён — владелец файлов здесь не проверяется.
        monkeypatch.setattr(os, "chown", lambda *args, **kwargs: None)
    alive = {p.LEGACY}

    class Service:
        def __init__(self, unit):
            self.unit = unit

        def is_active(self):
            return self.unit in alive

        def stop(self):
            alive.discard(self.unit)

        def restart(self):
            if self.unit == p.LEGACY:
                assert p.read(paths)["active"] == "legacy"  # ExecCondition
                assert not p.marker_path(paths).exists()
            alive.add(self.unit)

    old = {
        "inbounds": [{"tag": "sb-in-aabb1122-d", "type": "mixed", "listen": sb.LOCAL,
                      "listen_port": 22001, "users": [{"username": "xgw-d", "password": "fake"}]}],
        "outbounds": [], "route": {},
        "experimental": {"clash_api": {"external_controller": "127.0.0.1:10087", "secret": "fake"}},
    }
    bridge = sb.bridge_outbound(22001, "d", "fake")
    bridge["tag"] = "proxy-test-aabb1122"
    xray = {"outbounds": [bridge], "inbounds": [], "routing": {},
            "burstObservatory": {"subjectSelector": ["proxy-"]}}
    atomic_write_json(paths.singbox_config_file, old)
    atomic_write_json(paths.xray_config_file, xray)

    class API:
        def __init__(self):
            self.items = {bridge["tag"]: copy.deepcopy(bridge)}
            self.calls = []
            self.fail_adds = 0

        def remove_outbound(self, tag):
            self.calls.append("remove")
            self.items.pop(tag, None)

        def add_outbounds(self, items):
            self.calls.append("add")
            if self.fail_adds:
                self.fail_adds -= 1
                raise ApiError("fake API failure")
            self.items.update({i["tag"]: copy.deepcopy(i) for i in items})

    api = API()
    core = SingboxCore(cfg, paths, Service(p.LEGACY), validator=lambda config: (True, ""))
    monkeypatch.setattr(core, "_wait_ready", lambda config: None)
    monkeypatch.setattr(core, "sync_generation", lambda: setattr(
        core, "service", Service(p.unit(p.read(paths)["active"]))))
    monkeypatch.setattr(g, "SystemdXrayService", Service)
    monkeypatch.setattr(p, "start", lambda core, slot, config: alive.add(p.unit(slot)))
    monkeypatch.setattr(p, "stop", lambda slot: alive.discard(p.unit(slot)))
    monkeypatch.setattr(p, "stopped", lambda slot: p.unit(slot) not in alive)
    monkeypatch.setattr(g, "bridge_check", lambda *args: True)
    monkeypatch.setattr(p, "identity", lambda core, slot: "")
    monkeypatch.setattr(p, "generation_run",
                        lambda slot: (4242, "777") if p.unit(slot) in alive else None)
    applier = Applier(cfg, paths, api, Service("xray-never-restart"),
                      validator=lambda config: (True, ""))
    monkeypatch.setattr(applier, "_restart", lambda *args, **kwargs: pytest.fail("Xray restart"))
    return SimpleNamespace(core=core, applier=applier, old=old, xray=xray, api=api,
                           paths=paths, alive=alive, service=Service)


def test_preview_cli_plans_a_rotation_without_writing(gateway, monkeypatch, capsys):
    w = gateway
    original = w.paths.xray_config_file.read_bytes()
    monkeypatch.setattr(cli.desktop, "is_root", lambda: True)
    monkeypatch.setattr(cli.engine, "make_singbox", lambda *_: w.core)
    monkeypatch.setattr(p, "reap", lambda *_: pytest.fail("preview called reap"))
    monkeypatch.setattr(g, "prepare", lambda *_: pytest.fail("preview called prepare"))
    status = cli._cmd_singbox(SimpleNamespace(operation="preview"), w.core.cfg, w.paths, Mock())
    assert status == 0
    output = json.loads(capsys.readouterr().out)
    assert output == {"active": "legacy", "candidate": "blue", "ready": True, "reason": None,
                      "bridge_ports": 1, "configured_bridge_ports": 1, "runtime_checked": True}
    assert not w.api.calls and w.alive == {p.LEGACY}
    assert w.paths.xray_config_file.read_bytes() == original
    assert not w.paths.lock_file.exists() and not p.state_path(w.paths).exists()


def test_dns_projection_prepare_rejects_resolver_drift_before_start(gateway, monkeypatch):
    w = gateway
    w.xray["dns"] = {"servers": ["192.0.2.1"], "queryStrategy": "UseIPv4"}
    atomic_write_json(w.paths.xray_config_file, w.xray)
    original = w.paths.xray_config_file.read_bytes()
    proposed = copy.deepcopy(w.xray)
    proposed["dns"]["servers"] = [
        {"address": "https://192.0.2.1/dns-query", "tag": "xgw-dns-proxy"}
    ]
    monkeypatch.setattr(p, "start", lambda *_args: pytest.fail("unexpected candidate start"))
    with pytest.raises(ValueError) as failure:
        g.prepare(w.core, w.old, proposed)
    assert str(failure.value) == "смена поколения потребовала бы перезапуска Xray: секция dns"
    assert w.paths.xray_config_file.read_bytes() == original
    assert w.core.read() == w.old and not p.read(w.paths)["pending"] and not w.api.calls
    assert w.alive == {p.LEGACY}


def test_prepare_reports_restart_sections_before_starting_candidate(gateway, monkeypatch):
    w = gateway
    proposed = copy.deepcopy(w.xray)
    proposed["policy"] = {"levels": {"0": {"connIdle": 80}}}
    proposed["burstObservatory"]["pingConfig"] = {"destination": "https://private.example/"}
    started = []
    monkeypatch.setattr(p, "start", lambda *_args: started.append(True))
    with pytest.raises(ValueError) as failure:
        g.prepare(w.core, w.old, proposed)
    assert not started and not p.read(w.paths)["pending"] and not w.api.calls
    assert str(failure.value) == (
        "смена поколения потребовала бы перезапуска Xray: секция policy, секция burstObservatory"
    )


@pytest.mark.parametrize("reason", ["standalone", "api_dirty", "xray_restart_pending",
                                     "generation_busy",
                                     "no_active_bridge", "bridge_config_mismatch",
                                     "wireguard", "active_config_mismatch",
                                     "active_process_unconfirmed", "candidate_slot_unconfirmed"])
def test_preview_reports_blockers_without_reaping(gateway, monkeypatch, reason):
    w = gateway
    if reason == "standalone":
        w.core.cfg.zapret2.mode = "standalone"
    elif reason == "api_dirty":
        w.paths.run.mkdir(parents=True)
        w.paths.api_dirty_file.touch()
    elif reason == "xray_restart_pending":
        atomic_write_json(w.paths.pending_config_file, w.xray)
    elif reason == "generation_busy":
        p.write(w.paths, {"active": "blue", "pending": None,
                          "draining": {"slot": "green", "until": 0}})
    elif reason == "no_active_bridge":
        xray = copy.deepcopy(w.xray)
        xray["outbounds"][0]["tag"] = "spare-only"
        atomic_write_json(w.paths.xray_config_file, xray)
        monkeypatch.setattr(p, "generation_run", lambda *_: pytest.fail("runtime was checked"))
    elif reason == "bridge_config_mismatch":
        xray = copy.deepcopy(w.xray)
        xray["outbounds"][0]["settings"]["servers"][0]["port"] = 22002
        atomic_write_json(w.paths.xray_config_file, xray)
    elif reason == "wireguard":
        atomic_write_json(w.paths.singbox_config_file, w.old | {"endpoints": [{"tag": "wg"}]})
    elif reason == "active_config_mismatch":
        p.write(w.paths, {"active": "green", "pending": None, "draining": None})
        atomic_write_json(p.config_path(w.paths, "green"), {})
    elif reason == "active_process_unconfirmed":
        w.alive.clear()
    elif reason == "candidate_slot_unconfirmed":
        w.alive.add(p.unit("blue"))
    monkeypatch.setattr(p, "reap", lambda *_: pytest.fail("preview called reap"))
    result = g.preview(w.core)
    assert not result["ready"] and result["reason"] == reason
    assert not result["runtime_checked"]
    if reason == "no_active_bridge":
        assert result["configured_bridge_ports"] == result["bridge_ports"] == 1
    assert not w.api.calls


def test_preview_cli_reports_only_inventory_counts_when_no_bridge_is_routed(
    gateway, monkeypatch, capsys,
):
    w = gateway
    assert cli.engine.singbox_admission(w.core.cfg, w.paths, w.xray, w.old) == {
        "core_mode": "auto", "subscription_inventory": None, "bridge_admission": None,
    }
    w.core.cfg.managed.disabled = ["hidden"]
    w.core.cfg.managed.core = {"pinned": "xray"}
    inventory = [
        {"core": "xray", "fingerprint": "one", "name": "private"},
        {"core": "dual", "fingerprint": "both"},
        {"core": "singbox", "fingerprint": "two"},
        {"core": "singbox", "fingerprint": "hidden"},
        {"core": "dual", "fingerprint": "pinned"},
        {"core": "dual", "fingerprint": "filtered", "skip": "filter"},
    ]
    atomic_write_json(cli.engine.inventory_file(w.paths), {"servers": inventory})
    atomic_write_json(w.paths.xray_config_file, w.xray | {"outbounds": []})
    monkeypatch.setattr(cli.desktop, "is_root", lambda: True)
    monkeypatch.setattr(cli.engine, "make_singbox", lambda *_: w.core)
    assert cli._cmd_singbox(SimpleNamespace(operation="preview"), w.core.cfg, w.paths, Mock()) == 1
    output = json.loads(capsys.readouterr().out)
    assert output["reason"] == "no_active_bridge" and not output["runtime_checked"]
    assert output["bridge_ports"] == 0 and output["configured_bridge_ports"] == 1
    assert output["subscription_inventory"] == dict(xray=1, dual=1, singbox=1, disabled=1,
                                                   pinned_xray=1, filtered=1)
    assert output["bridge_admission"] == dict(total=0, unresolved=0, eligible_dual=0, prepared=0)


@pytest.mark.parametrize("mode,eligible,prepared", [("auto", 2, 1), ("xray", 0, 0)])
def test_preview_matches_members_to_direct_bridges_without_exposing_inventory(
    gateway, monkeypatch, capsys, mode, eligible, prepared,
):
    w = gateway
    cfg = w.core.cfg
    cfg.core.mode = mode
    cfg.managed.disabled = ["11110003"]
    cfg.managed.removed = ["11110004"]
    cfg.managed.core = {"11110005": "xray"}
    rows = [
        {"core": "dual", "fingerprint": f"1111000{i}", "name": "private"}
        for i in range(1, 8)
    ]
    rows[5]["skip"] = "filter"
    rows[6]["core"] = "xray"
    rows += [
        {"core": "dual", "fingerprint": "abcd1111"},
        {"core": "xray", "fingerprint": "abcd2222"},
        {"core": "dual", "fingerprint": "33333333"},
    ]
    atomic_write_json(cli.engine.inventory_file(w.paths), {"servers": rows})
    tags = ["proxy-nl-" + row["fingerprint"] for row in rows[:7]]
    tags += ["proxy-de-abcd", "proxy-us-99999999", "spare-nl-33333333"]
    atomic_write_json(w.paths.xray_config_file, w.xray | {
        "outbounds": [{"tag": tag, "protocol": "vless"} for tag in tags],
    })
    inbounds = [
        w.old["inbounds"][0] | {"tag": f"sb-in-{key}", "listen_port": 22001 + i}
        for i, key in enumerate(("11110001-d", "11110002-f", "11110003-d", "11110004-d",
                                 "11110005-d", "11110006-d", "11110007-d", "abcd1111-d",
                                 "33333333-d"))
    ]
    atomic_write_json(w.paths.singbox_config_file, w.old | {"inbounds": inbounds})
    monkeypatch.setattr(cli.desktop, "is_root", lambda: True)
    monkeypatch.setattr(cli.engine, "make_singbox", lambda *_: w.core)
    monkeypatch.setattr(p, "generation_run", lambda *_: pytest.fail("runtime was checked"))

    assert cli._cmd_singbox(SimpleNamespace(operation="preview"), cfg, w.paths, Mock()) == 1
    raw = capsys.readouterr().out
    output = json.loads(raw)
    assert output["reason"] == "no_active_bridge" and not output["runtime_checked"]
    assert output["bridge_admission"] == dict(total=9, unresolved=2, eligible_dual=eligible,
                                              prepared=prepared)
    secrets = ("private", "11110001", "22001", "proxy-nl-", "fake")
    assert all(secret not in raw for secret in secrets)


@pytest.mark.parametrize(("other_name", "resolved"), [
    pytest.param("🇩🇪 alternative", True, id="unique-tag-country"),
    pytest.param("NL alternative", False, id="same-country"),
    pytest.param("alternative", False, id="unknown-country"),
])
def test_preview_and_direct_bridge_use_member_tag_country(
        gateway, monkeypatch, capsys, other_name, resolved):
    w = gateway
    cfg = w.core.cfg
    # A retired tag with the same prefix must not make the live member ambiguous.
    xray = w.xray | {"outbounds": [
        {"tag": "proxy-nl-aabb", "protocol": "vless"},
        {"tag": "proxy-de-aabb", "protocol": "blackhole", "settings": {}},
    ]}
    atomic_write_json(w.paths.xray_config_file, xray)
    atomic_write_json(cli.engine.inventory_file(w.paths), {"servers": [
        {"fingerprint": "aabb1122", "core": "dual", "name": "NL private member"},
        {"fingerprint": "aabb3344", "core": "dual", "name": other_name},
    ]})
    monkeypatch.setattr(cli.desktop, "is_root", lambda: True)
    monkeypatch.setattr(cli.engine, "make_singbox", lambda *_: w.core)

    assert cli._cmd_singbox(SimpleNamespace(operation="preview"), cfg, w.paths, Mock()) == 1
    raw = capsys.readouterr().out
    output = json.loads(raw)
    assert output["reason"] == "no_active_bridge"
    assert output["bridge_admission"] == {
        "total": 1, "unresolved": int(not resolved),
        "eligible_dual": int(resolved), "prepared": int(resolved),
    }
    assert "bridge_unresolved_reasons" not in output
    assert cli.engine.singbox_direct_candidates(cfg, w.paths, xray, w.old) == (
        ["aabb1122"] if resolved else []
    )
    assert all(value not in raw for value in ("private", "aabb1122", "aabb3344", "22001"))
    assert not w.api.calls


def test_manual_rotate_refuses_missing_active_bridge_before_reaping(gateway, monkeypatch):
    w = gateway
    atomic_write_json(w.paths.xray_config_file, w.xray | {"outbounds": []})
    monkeypatch.setattr(cli.desktop, "is_root", lambda: True)
    monkeypatch.setattr(cli.engine, "make_singbox", lambda *_: w.core)
    monkeypatch.setattr(cli.engine, "make_applier", lambda *_: w.applier)
    monkeypatch.setattr(cli, "_require_xray", lambda *_: Path("xray"))
    monkeypatch.setattr(p, "reap", lambda *_: pytest.fail("blocked rotation called reap"))
    assert cli._cmd_singbox(SimpleNamespace(operation="rotate"), w.core.cfg, w.paths, Mock()) == 1
    assert not w.api.calls and not p.state_path(w.paths).exists() and w.alive == {p.LEGACY}


@pytest.fixture
def probe_gateway(gateway):
    w = gateway
    w.xray["outbounds"] = [{"tag": "proxy-nl-aabb1122", "protocol": "vless"}]
    w.old["route"]["rules"] = [
        {"inbound": ["sb-in-aabb1122-d"], "action": "route", "outbound": "sb-out-aabb1122-d"},
        {"action": "reject"},
    ]
    p.write(w.paths, {"active": "green", "pending": None, "draining": None})
    atomic_write_json(w.paths.xray_config_file, w.xray)
    atomic_write_json(w.paths.singbox_config_file, w.old)
    atomic_write_json(p.config_path(w.paths, "green"), w.old)
    atomic_write_json(cli.engine.inventory_file(w.paths), {
        "servers": [{"core": "dual", "fingerprint": "aabb1122", "name": "private"}],
    })
    w.alive.add(p.unit("green"))
    return w


def test_probe_bridge_cli_returns_sanitized_https_proof(probe_gateway, monkeypatch, capsys):
    w = probe_gateway
    monkeypatch.setattr(cli.desktop, "is_root", lambda: True)
    get = Mock(return_value=DownloadResult(True, downloaded=DEFAULT_PROBE_SIZE, status=200))
    monkeypatch.setattr(probe.checks, "http_get_via_proxy", get)
    assert cli._cmd_singbox(
        SimpleNamespace(operation="probe-bridge"), w.core.cfg, w.paths, Mock()
    ) == 0
    output = capsys.readouterr().out
    assert json.loads(output) == dict(ok=True, attempted=True, reason=None, http_status=200,
                                      bytes=DEFAULT_PROBE_SIZE)
    get.assert_called_once_with(sb.LOCAL, 22001, w.core.cfg.probe.url, proxy_user="xgw-d",
                                proxy_pass="fake", user_agent=w.core.cfg.probe.user_agent,
                                max_total=probe.MAX_SECONDS, max_bytes=probe.BODY_LIMIT,
                                min_body=DEFAULT_PROBE_SIZE)
    assert not w.api.calls and not w.paths.lock_file.exists()


@pytest.mark.parametrize("reason", ["active_config_mismatch", "listener_unconfirmed",
                                     "no_candidate", "unsupported_probe_url", "generation_busy"])
def test_probe_bridge_does_not_connect_when_preconditions_fail(probe_gateway, monkeypatch, reason):
    w = probe_gateway
    slot = p.config_path(w.paths, "green")
    if reason == "active_config_mismatch":
        atomic_write_json(slot, {})
    elif reason == "listener_unconfirmed":
        w.old["route"]["rules"].insert(0, {"action": "reject"})
        atomic_write_json(slot, w.old)
        atomic_write_json(w.paths.singbox_config_file, w.old)
    elif reason == "no_candidate":
        w.core.cfg.managed.disabled = ["aabb1122"]
    elif reason == "unsupported_probe_url":
        w.core.cfg.probe.url = "http://example.test/"
    elif reason == "generation_busy":
        p.write(w.paths, {"active": "green", "pending": {"slot": "blue"}, "draining": None})
    get = Mock(side_effect=AssertionError("HTTPS attempted"))
    monkeypatch.setattr(probe.checks, "http_get_via_proxy", get)
    assert probe.probe(w.core.cfg, w.paths) == dict(ok=False, attempted=False, reason=reason,
                                                   http_status=0, bytes=0)
    get.assert_not_called()


def test_probe_bridge_discards_success_after_process_restart(probe_gateway, monkeypatch):
    w = probe_gateway
    monkeypatch.setattr(p, "generation_run", Mock(side_effect=[(4242, "1"), (4242, "1"),
                                                              (4242, "2")]))
    get = Mock(return_value=DownloadResult(True, downloaded=DEFAULT_PROBE_SIZE, status=200))
    monkeypatch.setattr(probe.checks, "http_get_via_proxy", get)
    assert probe.probe(w.core.cfg, w.paths) == dict(
        ok=False, attempted=True, reason="state_changed", http_status=0, bytes=0,
    )
    get.assert_called_once()


@pytest.fixture
def xray_probe_gateway(probe_gateway, monkeypatch):
    w = probe_gateway
    w.xray["outbounds"] = [sb.bridge_outbound(22001, "d", "fake") | {"tag": "proxy-nl-aabb1122"}]
    w.xray["inbounds"] = [{
        "tag": "probe-nl-aabb1122", "protocol": "http", "listen": sb.LOCAL, "port": 22002,
        "settings": {"accounts": [{"user": "xgw", "pass": "probe-password"}]},
    }]
    w.xray["routing"]["rules"] = [
        {"type": "field", "inboundTag": ["probe-nl-aabb1122"], "outboundTag": "proxy-nl-aabb1122"},
    ]
    atomic_write_json(w.paths.xray_config_file, w.xray)
    monkeypatch.setattr(probe.validate, "find_xray", lambda *_: Path("xray"))
    api = Mock()
    api.socks_bridge_matches.return_value = True
    monkeypatch.setattr(probe.engine, "make_api", lambda *_: api)
    service = Mock()
    service.runtime_generation.return_value = "unchanged-xray"
    monkeypatch.setattr(probe.engine, "make_service", lambda *_: service)
    get = Mock(return_value=DownloadResult(True, downloaded=DEFAULT_PROBE_SIZE, status=200))
    monkeypatch.setattr(probe.checks, "http_get_via_proxy", get)
    return w, api, get, service


def test_probe_bridge_via_xray_checks_live_handler_and_selected_downlink(
    xray_probe_gateway, monkeypatch, capsys,
):
    w, api, get, _service = xray_probe_gateway
    monkeypatch.setattr(cli.desktop, "is_root", lambda: True)
    monkeypatch.setattr(probe, "_downlink", Mock(side_effect=[100, 100 + DEFAULT_PROBE_SIZE]))
    args = SimpleNamespace(operation="probe-bridge", via_xray=True)
    assert cli._cmd_singbox(args, w.core.cfg, w.paths, Mock()) == 0
    raw = capsys.readouterr().out
    assert json.loads(raw) == dict(ok=True, attempted=True, reason=None, http_status=200,
                                  bytes=DEFAULT_PROBE_SIZE, xray_downlink_delta=DEFAULT_PROBE_SIZE)
    bridge_call = call("proxy-nl-aabb1122", 22001, "xgw-d", "fake")
    assert api.socks_bridge_matches.call_args_list == [bridge_call, bridge_call]
    assert get.call_args.args[:2] == (sb.LOCAL, 22002)
    assert get.call_args.kwargs["proxy_pass"] == "probe-password"
    assert all(value not in raw for value in ("probe-password", "fake", "22001", "aabb1122"))


@pytest.mark.parametrize("scenario,reason,attempted", [
    ("route", "xray_probe_route_unconfirmed", False),
    ("handler", "xray_bridge_unconfirmed", False),
    ("missing_counter", "xray_counters_unavailable", False),
    ("counter", "xray_traffic_unconfirmed", True),
    ("handler_changed", "xray_bridge_changed", True),
    ("api_lost", "xray_api_unavailable", True),
    ("restart", "state_changed", True),
])
def test_probe_bridge_via_xray_requires_route_handler_counters_and_stable_process(
    xray_probe_gateway, monkeypatch, scenario, reason, attempted,
):
    w, api, get, service = xray_probe_gateway
    samples = [100, 100 + DEFAULT_PROBE_SIZE]
    if scenario == "route":
        w.xray["routing"]["rules"].insert(0, {"type": "field", "network": "tcp",
                                              "outboundTag": "direct"})
        atomic_write_json(w.paths.xray_config_file, w.xray)
    elif scenario == "handler":
        api.socks_bridge_matches.return_value = False
    elif scenario == "missing_counter":
        samples = [None]
    elif scenario == "counter":
        samples = [100, 101]
    elif scenario == "handler_changed":
        api.socks_bridge_matches.side_effect = [True, False]
    elif scenario == "api_lost":
        api.socks_bridge_matches.side_effect = [True, ApiError("no response")]
    elif scenario == "restart":
        service.runtime_generation.side_effect = ["old", "old", "new"]
    monkeypatch.setattr(probe, "_downlink", Mock(side_effect=samples))
    proof = probe.probe(w.core.cfg, w.paths, via_xray=True)
    assert (proof["ok"], proof["attempted"], proof["reason"]) == (False, attempted, reason)
    assert get.call_count == int(attempted)
    if scenario in ("handler_changed", "api_lost"):
        assert (proof["http_status"], proof["bytes"], proof["xray_downlink_delta"]) == (
            200, DEFAULT_PROBE_SIZE, DEFAULT_PROBE_SIZE,
        )


@pytest.mark.parametrize("changed", ["xray", "sing-box"])
def test_manual_rotate_rejects_a_stale_config_snapshot(gateway, changed):
    w = gateway
    if changed == "xray":
        atomic_write_json(w.paths.xray_config_file, w.xray | {"log": {"loglevel": "warning"}})
    else:
        atomic_write_json(w.paths.singbox_config_file, w.old | {"log": {"level": "error"}})
    with pytest.raises(ValueError, match="изменился до ручной смены поколения"):
        g.prepare(w.core, w.old, w.xray, require_active_bridge=True)
    assert not w.api.calls and not p.state_path(w.paths).exists() and w.alive == {p.LEGACY}


def test_preview_does_not_accept_a_changed_snapshot(gateway, monkeypatch):
    w = gateway

    def change_config(slot):
        atomic_write_json(w.paths.xray_config_file, w.xray | {"log": {"loglevel": "warning"}})
        return True

    monkeypatch.setattr(p, "stopped", change_config)
    result = g.preview(w.core)
    assert result["ready"] is False and result["reason"] == "state_changed"


def test_prepare_api_switch_drain_and_next_generation(gateway, monkeypatch):
    w = gateway
    prepared = g.prepare(w.core, w.old, w.xray)
    assert w.api.calls == [] and w.core.read() == w.old
    assert not p.ports(prepared.config).intersection(p.ports(w.old))
    assert len(w.alive) == 2
    outcome = g.finish(w.core, w.applier, prepared)
    assert outcome.mode == "api"
    assert w.api.items == {i["tag"]: i for i in prepared.xray["outbounds"]}
    assert prepared.xray["burstObservatory"] == w.xray["burstObservatory"]
    assert p.xray_ports(prepared.xray).isdisjoint(p.ports(w.old))
    assert w.core.read() == prepared.config and p.LEGACY in w.alive
    assert p.marker_path(w.paths).is_file()
    with pytest.raises(ValueError):
        g.prepare(w.core, prepared.config, prepared.xray)
    state = p.read(w.paths)
    with monkeypatch.context() as patch:
        patch.setattr(p.time, "monotonic", lambda: state["draining"]["until"] + 1)
        p.reap(w.core)
    assert w.alive == {p.unit(prepared.slot)}
    second = g.prepare(w.core, prepared.config, prepared.xray)
    assert second.slot != prepared.slot and len(w.alive) == 2
    g.abort(w.core, second)


def test_spare_only_automatic_prepare_validates_remapped_bridge(gateway, monkeypatch):
    w = gateway
    spare = w.xray["outbounds"][0] | {"tag": "spare-test-aabb1122"}
    w.xray["outbounds"] = [spare]
    atomic_write_json(w.paths.xray_config_file, w.xray)
    w.api.items = {spare["tag"]: copy.deepcopy(spare)}
    checked_ports = []

    def reply(_host, port, _url, **kwargs):
        checked_ports.append(port)
        return DownloadResult(ok=True)

    monkeypatch.setattr(g, "bridge_check", REAL_BRIDGE_CHECK)
    monkeypatch.setattr(g.checks, "http_get_via_proxy", reply)
    with pytest.raises(ValueError, match="нет активного моста"):
        g.prepare(w.core, w.old, w.xray, require_active_bridge=True)
    assert not checked_ports and not w.api.calls

    prepared = g.prepare(w.core, w.old, w.xray)
    new_ports = p.xray_ports(prepared.xray)
    assert set(checked_ports) == new_ports
    assert len(checked_ports) == 1 and new_ports.isdisjoint(p.ports(w.old))
    assert not w.api.calls
    assert g.finish(w.core, w.applier, prepared).mode == "api"
    assert w.api.items[spare["tag"]] == prepared.xray["outbounds"][0]


def test_failed_bridge_leaves_old_without_api(gateway, monkeypatch):
    w = gateway
    monkeypatch.setattr(g, "bridge_check", lambda *args: False)
    with pytest.raises(ValueError, match="настоящий запрос"):
        g.prepare(w.core, w.old, w.xray)
    assert w.alive == {p.LEGACY} and w.api.calls == []
    assert w.core.read() == w.old and p.read(w.paths)["pending"] is None


@pytest.mark.parametrize("slot", p.SLOTS)
def test_recovery_clears_only_obsolete_resume_flag_for_a_managed_slot(gateway, slot):
    w = gateway
    w.alive.clear()
    w.alive.add(p.unit(slot))
    state = {"active": slot, "pending": None, "draining": None,
             "identity": {"slot": slot}, "resume_managed": True}
    p.write(w.paths, state)
    p.marker_path(w.paths).write_text("managed\n", encoding="utf-8")
    assert not g.resume_needed(w.core) and not p.summary(w.paths)["resume_managed"]
    g.recover(w.core)
    expected = state.copy()
    del expected["resume_managed"]
    assert p.read(w.paths) == expected
    assert w.alive == {p.unit(slot)} and w.api.calls == []
    assert p.marker_path(w.paths).is_file()


def test_recovery_preserves_legacy_resume_request(gateway):
    w = gateway
    state = {"active": "legacy", "pending": None, "draining": None, "resume_managed": True}
    p.write(w.paths, state)
    g.recover(w.core)
    assert p.read(w.paths) == state
    assert g.resume_needed(w.core) and p.summary(w.paths)["resume_managed"]
    assert w.alive == {p.LEGACY} and w.api.calls == []


def test_standalone_return_keeps_legacy_until_managed_bridge_is_verified(
    gateway, monkeypatch, caplog,
):
    w = gateway
    caplog.set_level("INFO", logger=w.core.log.name)
    first = g.prepare(w.core, w.old, w.xray)
    assert g.finish(w.core, w.applier, first).mode == "api"
    assert p.read(w.paths)["active"] == first.slot
    atomic_write_json(w.paths.xray_config_file, {"outbounds": [{"tag": zapret2.DIRECT}]})
    standalone = SimpleNamespace(paths=w.paths, singbox=w.core)
    assert not _stop_bridges(standalone)
    assert _stop_bridges(standalone) and _stop_bridges(standalone)
    assert not w.alive and w.core.read() is None and not p.marker_path(w.paths).exists()
    assert p.summary(w.paths)["resume_managed"] is True

    # Restore the base service first, then use the ordinary checked generation handoff.
    w.alive.add(p.LEGACY)
    atomic_write_json(w.paths.singbox_config_file, w.old)
    atomic_write_json(w.paths.xray_config_file, w.xray)
    w.api.items = {row["tag"]: row for row in w.xray["outbounds"]}
    w.api.calls.clear()
    assert not g.needed(w.core, w.old) and g.needed(w.core, w.old, resume=True)

    monkeypatch.setattr(w.core, "alive", lambda: True)
    daemon = SimpleNamespace(singbox=w.core, stopping=False, _singbox_failed=False,
                             _singbox_resume_at=0, inventory=object(), _build=None,
                             _build_next=None, _build_applied=False,
                             _note_singbox_resume=Mock(), _rebuild=Mock(return_value=False))
    assert not Daemon._singbox_step(daemon, 1)
    daemon._rebuild.assert_called_once_with(
        None, urgent=True, reason="Возврат к поколениям sing-box", resume_singbox=True,
    )
    assert not Daemon._singbox_step(daemon, 2) and daemon._rebuild.call_count == 1
    assert daemon._singbox_resume_at == 1 + SINGBOX_RETRY

    with monkeypatch.context() as patch:
        patch.setattr(g, "bridge_check", lambda *args: False)
        with pytest.raises(ValueError, match="настоящий запрос"):
            g.prepare(w.core, w.old, w.xray)
    assert w.alive == {p.LEGACY} and not w.api.calls and g.resume_needed(w.core)
    assert not any("sing-box resume committed:" in line for line in caplog.messages)

    resumed = g.prepare(w.core, w.old, w.xray)
    assert g.finish(w.core, w.applier, resumed).mode == "api"
    state = p.read(w.paths)
    assert state["active"] == resumed.slot and state["draining"]["slot"] == "legacy"
    assert not p.summary(w.paths)["resume_managed"] and p.marker_path(w.paths).is_file()
    assert f"sing-box resume committed: slot={resumed.slot} mode=api" in caplog.messages


@pytest.mark.parametrize("stop_started", [False, True])
def test_off_during_standalone_start_preserves_or_finishes_bridge_shutdown(
    gateway, monkeypatch, stop_started,
):
    w = gateway
    first = g.prepare(w.core, w.old, w.xray)
    assert g.finish(w.core, w.applier, first).mode == "api"
    w.alive.discard(p.LEGACY)
    atomic_write_json(w.paths.xray_config_file, {"outbounds": [{"tag": zapret2.DIRECT}]})
    daemon = SimpleNamespace(
        paths=w.paths, singbox=w.core, cfg=w.core.cfg, stopping=False,
        _zapret2=SimpleNamespace(close=Mock(), view={}), _standalone_exiting=False,
        _finish_build=Mock(return_value=False), _build=None, _build_next=None,
        _fetch=None, inventory=SimpleNamespace(nodes=[object()]), _rebuild=Mock(),
        machine=SimpleNamespace(), _write_status=Mock(),
    )

    def stop(slot):
        assert slot == first.slot
        assert p.read(w.paths)["standalone_stopping"] is True

    stop_request = Mock(side_effect=stop)
    monkeypatch.setattr(p, "stop", stop_request)
    if stop_started:
        assert not _stop_bridges(daemon)
        _return_to_vpn(daemon, 1)
        daemon._rebuild.assert_not_called()
        assert not daemon._standalone_exiting and w.core.read() == first.config
        w.alive.discard(p.unit(first.slot))

    _return_to_vpn(daemon, 2)
    daemon._rebuild.assert_called_once_with(None, urgent=True, reason="Возврат к VPN")
    state = p.read(w.paths)
    assert "standalone_stopping" not in state
    if stop_started:
        assert state["active"] == "legacy" and state["resume_managed"] is True
        assert w.core.read() is None and not p.marker_path(w.paths).exists()
        assert not w.alive
    else:
        assert state["active"] == first.slot and w.core.read() == first.config
        assert w.alive == {p.unit(first.slot)}
        stop_request.assert_not_called()


@pytest.mark.parametrize("suffix", ["", "a" * 24], ids=["subscription", "freepool"])
def test_new_server_composition_gets_disjoint_bridges(gateway, suffix):
    w = gateway
    fingerprint = "aabb1122" + suffix
    w.old["inbounds"][0]["tag"] = sb.tag_in(fingerprint, "d")
    atomic_write_json(w.paths.singbox_config_file, w.old)
    assert g.served(w.old) == {fingerprint: {"d"}}
    config, xray = copy.deepcopy(w.old), copy.deepcopy(w.xray)
    inbound = copy.deepcopy(config["inbounds"][0])
    inbound.update(tag="sb-in-bbcc2233-d", listen_port=22002)
    config["inbounds"].append(inbound)
    outbound = sb.bridge_outbound(22002, "d", "fake")
    outbound["tag"] = "spare-test-bbcc2233"
    xray["outbounds"].append(outbound)
    prepared = g.prepare(w.core, config, xray)
    assert g.finish(w.core, w.applier, prepared).mode == "api"
    assert len(w.api.items) == 2 and len(w.alive) == 2
    assert p.xray_ports(prepared.xray) == p.ports(prepared.config)
    assert p.xray_ports(prepared.xray).isdisjoint(p.ports(w.old))


def test_changed_inputs_discard_prepared_without_api(gateway):
    w = gateway
    prepared = g.prepare(w.core, w.old, w.xray)
    changed = copy.deepcopy(w.old)
    changed["route"]["changed"] = True
    atomic_write_json(w.paths.singbox_config_file, changed)
    assert g.finish(w.core, w.applier, prepared).mode == "rejected"
    assert w.alive == {p.LEGACY} and not w.api.calls


@pytest.mark.parametrize("failures,expected", [(1, "rejected"), (2, "failed")])
def test_api_failure_restores_old_or_keeps_both_when_uncertain(gateway, failures, expected):
    w = gateway
    prepared = g.prepare(w.core, w.old, w.xray)
    w.api.fail_adds = failures
    assert g.finish(w.core, w.applier, prepared).mode == expected
    assert w.core.read() == w.old
    if expected == "rejected":
        assert not w.paths.api_dirty_file.exists()
        assert w.alive == {p.LEGACY}
        assert list(w.api.items.values()) == w.xray["outbounds"]
    else:
        assert w.paths.api_dirty_file.exists() and len(w.alive) == 2
        assert p.read(w.paths)["pending"]["phase"] == "uncertain"
        with pytest.raises(ValueError):
            g.prepare(w.core, w.old, w.xray)
        w.applier._restart_and_wait = lambda: w.paths.api_dirty_file.unlink()
        g.legacy(w.core, w.applier)
        assert w.alive == {p.LEGACY} and not p.state_path(w.paths).exists()


@pytest.mark.parametrize(("replacement", "problem"), [
    ((4242, "777"), ""), ((4243, "778"), ""), ((4242, "778"), ""), (None, ""),
    ((4242, "777"), "identity mismatch"),
])
def test_crash_after_api_commit_is_finished_on_next_step(
    gateway, monkeypatch, replacement, problem,
):
    w = gateway
    prepared = g.prepare(w.core, w.old, w.xray)
    with monkeypatch.context() as patch:
        patch.setattr(g, "_promote", lambda *args: (_ for _ in ()).throw(OSError()))
        with pytest.raises(OSError):
            g.finish(w.core, w.applier, prepared)
    assert not w.paths.api_dirty_file.exists()
    monkeypatch.setattr(p, "generation_run", lambda slot: replacement)
    monkeypatch.setattr(p, "identity", lambda core, slot: problem)
    g.recover(w.core)
    state = p.read(w.paths)
    assert len(w.alive) == 2
    if replacement != prepared.run or problem:
        assert state["active"] == "legacy" and state["pending"]["phase"] == "uncertain"
        assert state["pending"]["checked_run"] == list(prepared.run)
        assert w.core.read() == w.old
        return
    assert w.core.read() == prepared.config
    assert state["active"] == prepared.slot and state["pending"] is None
    assert p.summary(w.paths)["identity_ok"] is True


@pytest.mark.parametrize("removal", ["removed", "present", "unreadable"])
def test_api_rollback_checks_extra_outbound_after_remove_error(gateway, monkeypatch, removal):
    w = gateway
    extra = copy.deepcopy(w.xray["outbounds"][0])
    extra["tag"] = "proxy-extra"
    routed = dict(w.xray, outbounds=[*w.xray["outbounds"], extra],
                  routing={"rules": [
                      {"type": "field", "port": "443", "outboundTag": extra["tag"]}
                  ]})
    prepared = g.prepare(w.core, w.old, routed)
    remove = w.api.remove_outbound

    def remove_with_failure(tag):
        if tag == extra["tag"]:
            if removal == "removed":
                remove(tag)
            raise ApiError("no remove acknowledgement")
        return remove(tag)

    def handler_tags(kind):
        assert kind == "outbound"
        if removal == "unreadable":
            raise ApiError("unreadable handler list")
        return set(w.api.items)

    routing = Mock(side_effect=[ApiError("no routing acknowledgement"), None])
    monkeypatch.setattr(w.api, "replace_routing", routing, raising=False)
    monkeypatch.setattr(w.api, "remove_outbound", remove_with_failure)
    monkeypatch.setattr(w.api, "handler_tags", handler_tags, raising=False)
    outcome = g.finish(w.core, w.applier, prepared)
    assert [call.args[0] for call in routing.call_args_list] == [
        routed["routing"], w.xray["routing"],
    ]
    assert w.api.items[w.xray["outbounds"][0]["tag"]] == w.xray["outbounds"][0]
    assert w.core.read() == w.old
    state = p.read(w.paths)
    if removal == "removed":
        assert outcome.mode == "rejected" and not w.paths.api_dirty_file.exists()
        assert state["pending"] is None and w.alive == {p.LEGACY}
        assert extra["tag"] not in w.api.items
    else:
        assert outcome.mode == "failed" and w.paths.api_dirty_file.exists()
        assert state["pending"]["phase"] == "uncertain" and len(w.alive) == 2
        assert extra["tag"] in w.api.items


def test_candidate_cannot_require_xray_restart(gateway):
    w = gateway
    changed = copy.deepcopy(w.xray)
    changed["burstObservatory"] = {"subjectSelector": ["other-"]}
    with pytest.raises(ValueError, match="перезапуска Xray"):
        g.prepare(w.core, w.old, changed)
    assert w.alive == {p.LEGACY} and not w.api.calls


@pytest.mark.parametrize("side", ["old", "new"])
def test_identity_bound_endpoint_is_refused_before_launch(gateway, side):
    w = gateway
    config = copy.deepcopy(w.old)
    if side == "old":
        w.old["endpoints"] = [{"type": "wireguard", "private_key": "fake"}]
        atomic_write_json(w.paths.singbox_config_file, w.old)
    else:
        config["endpoints"] = [{"type": "wireguard", "private_key": "fake"}]
    with pytest.raises(ValueError, match="WireGuard"):
        g.prepare(w.core, config, w.xray)
    assert w.alive == {p.LEGACY} and not w.api.calls
    assert p.read(w.paths)["pending"] is None


def test_ready_process_dies_before_api_old_remains(gateway):
    w = gateway
    prepared = g.prepare(w.core, w.old, w.xray)
    w.alive.discard(p.unit(prepared.slot))
    assert g.finish(w.core, w.applier, prepared).mode == "rejected"
    assert w.alive == {p.LEGACY} and not w.api.calls


@pytest.mark.parametrize("pid,state,expected", [(42, "deactivating", False), (0, "inactive", True)])
def test_deactivating_process_keeps_its_slot(monkeypatch, pid, state, expected):
    monkeypatch.setattr(p.cmd, "run", lambda *a, **kw:
                        f"LoadState=loaded\nMainPID={pid}\nActiveState={state}\n")
    assert REAL_STOPPED("blue") is expected


def test_body_check_uses_only_new_routed_bridge(gateway, monkeypatch):
    w = gateway
    captured = []
    monkeypatch.setattr(g.checks, "http_get_via_proxy", lambda *a, **kw: (
        captured.append((a, kw)) or DownloadResult(ok=True, downloaded=200000)))
    assert REAL_BRIDGE_CHECK(w.core, w.old, w.xray)
    assert captured[0][0][1] == 22001 and captured[0][1]["proxy_user"] == "xgw-d"
    assert captured[0][1]["min_body"] > 0


def _three_bridges(w):
    config, xray = copy.deepcopy(w.old), copy.deepcopy(w.xray)
    for fp, port in (("bbcc2233", 22002), ("ccdd3344", 22003)):
        inbound = copy.deepcopy(config["inbounds"][0])
        inbound.update(tag=f"sb-in-{fp}-d", listen_port=port)
        config["inbounds"].append(inbound)
        outbound = sb.bridge_outbound(port, "d", "fake")
        outbound["tag"] = f"spare-test-{fp}"
        xray["outbounds"].append(outbound)
    return config, xray


def test_daemon_ranks_members_first_then_by_failures(tmp_path, monkeypatch):
    from test_daemon import Harness, _started

    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    daemon = Harness(cfg, paths)
    try:
        _started(daemon)
        rank = daemon._bridge_rank()
        members = [fp for fp, place in rank.items() if place < 0]
        assert members and all(rank[fp] < g.UNKNOWN_RANK for fp in members)
        hour = str(int(daemon.wall() // 3600))
        daemon._healths()["ffff0000"] = {hour: [1, 3]}  # 3 сбоя из 4 — после неизвестных
        assert daemon._bridge_rank()["ffff0000"] == 0.75
    finally:
        daemon.store.close()


def test_bridges_of_working_servers_are_checked_first(gateway, monkeypatch):
    """Отчёт sub-remove: мёртвые первые мосты съедали срок, поколение не менялось. Порядок —
    по rank (участники, затем доля сбоев), на мост не больше BRIDGE_EACH."""
    w = gateway
    config, xray = _three_bridges(w)
    captured = []

    def reply(*args, **kwargs):
        captured.append((args[1], kwargs["max_total"]))
        return DownloadResult(ok=args[1] == 22003, kind="" if args[1] == 22003 else "stall")

    monkeypatch.setattr(g.checks, "http_get_via_proxy", reply)
    checked = REAL_BRIDGE_CHECK(w.core, config, xray, {"ccdd3344": -2.0, "aabb1122": 0.9})
    assert checked and [port for port, _cap in captured] == [22003]
    assert all(cap <= g.BRIDGE_EACH for _port, cap in captured)
    captured.clear()
    # Без порядка — как в конфиге; неизвестный (0.5) раньше частых сбоев (0.9).
    REAL_BRIDGE_CHECK(w.core, config, xray, {"aabb1122": 0.9})
    assert [port for port, _cap in captured] == [22002, 22003]


def test_no_bridge_in_use_is_not_a_refusal(gateway, monkeypatch):
    """Отчёт bridge-order: все серверы на Xray, sing-box держит заготовленные варианты —
    «мостов проверено 0 из 0» отклоняло всю сборку. Теперь поколение меняется."""
    w = gateway
    config, _xray = _three_bridges(w)
    xray = copy.deepcopy(w.xray)
    xray["outbounds"] = [{"protocol": "freedom", "tag": "direct"}]
    atomic_write_json(w.paths.xray_config_file, xray)  # и действующий Xray без мостов
    monkeypatch.setattr(g, "bridge_check", REAL_BRIDGE_CHECK)
    monkeypatch.setattr(g.checks, "http_get_via_proxy",
                        lambda *a, **kw: pytest.fail("мостов в работе нет — запросов нет"))
    checked = REAL_BRIDGE_CHECK(w.core, config, xray, {})
    assert checked and checked.summary == "мостов в работе нет"
    prepared = g.prepare(w.core, config, xray, rank={})
    assert g.finish(w.core, w.applier, prepared).mode in ("api", "unchanged")


def _spare_bridges_and_free_server(w):
    """Все мосты Xray запасные, в sing-box есть ещё безлимитный сервер вне работы Xray."""
    config, xray = _three_bridges(w)
    for outbound in xray["outbounds"]:
        if sb.bridge_variant(outbound):
            outbound["tag"] = "spare-test-" + str(outbound["settings"]["servers"][0]["port"])
    for letter, port in (("d", 22004), ("f", 22005)):
        inbound = copy.deepcopy(config["inbounds"][0])
        inbound.update(tag=f"sb-in-ddee4455-{letter}", listen_port=port)
        config["inbounds"].append(inbound)
    return config, xray


def test_silent_spares_do_not_stop_a_generation_when_a_usable_server_answers(gateway, monkeypatch):
    """Отчёт bridges-cause: 5 молчащих запасных hysteria2 остановили все сборки (п. 351)."""
    w = gateway
    config, xray = _spare_bridges_and_free_server(w)
    tried = []

    def reply(*args, **kwargs):
        tried.append(args[1])
        return DownloadResult(ok=args[1] == 22004, kind="" if args[1] == 22004 else "tls")

    monkeypatch.setattr(g.checks, "http_get_via_proxy", reply)
    checked = REAL_BRIDGE_CHECK(w.core, config, xray, {"ddee4455": -2.0}, {"ddee4455": 0.0})
    assert checked and tried == [22004] and "не из работающих" in checked.summary
    tried.clear()
    # Живой сервер не первый — запасные пробуются раньше него; вариант f не проверяется.
    checked = REAL_BRIDGE_CHECK(w.core, config, xray, {"ddee4455": 0.9}, {"ddee4455": 0.0})
    assert checked and tried == [22001, 22002, 22003, 22004]
    tried.clear()
    # Лимитный (надбавка 1.0) — после запасных, хотя по доле сбоев был бы первым (п. 352).
    checked = REAL_BRIDGE_CHECK(w.core, config, xray, {"ddee4455": 0.0}, {"ddee4455": 1.0})
    assert checked and tried == [22001, 22002, 22003, 22004]


def test_server_outside_the_usable_list_is_not_asked(gateway, monkeypatch):
    """Сервера нет в списке пригодных — запроса через него нет."""
    w = gateway
    config, xray = _spare_bridges_and_free_server(w)
    tried = []

    def reply(*args, **kwargs):
        tried.append(args[1])
        return DownloadResult(ok=False, kind="tls")

    monkeypatch.setattr(g.checks, "http_get_via_proxy", reply)
    checked = REAL_BRIDGE_CHECK(w.core, config, xray, {}, {})
    assert not checked and sorted(tried) == [22001, 22002, 22003]
    assert "мостов проверено 3 из 3: tls 3" in checked.summary


def test_bridge_that_carries_traffic_is_not_replaced_by_another_server(gateway, monkeypatch):
    """Мост участника молчит — поколение отклоняется, как раньше: другой сервер не довод."""
    w = gateway
    config, xray = _spare_bridges_and_free_server(w)
    first = next(item for item in xray["outbounds"] if sb.bridge_variant(item))
    first["tag"] = "proxy-test-aabb1122"
    tried = []

    def reply(*args, **kwargs):
        tried.append(args[1])
        return DownloadResult(ok=False, kind="tls")

    monkeypatch.setattr(g.checks, "http_get_via_proxy", reply)
    checked = REAL_BRIDGE_CHECK(w.core, config, xray, {"ddee4455": -2.0}, {"ddee4455": 0.0})
    assert not checked and 22004 not in tried


def test_daemon_offers_unlimited_and_limited_servers_with_normal_speed(tmp_path, monkeypatch):
    from test_daemon import Harness, _started

    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    cfg = Config()
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    daemon = Harness(cfg, paths)
    try:
        _started(daemon)
        nodes = [node.fingerprint for node in daemon.inventory.nodes]
        monkeypatch.setattr(daemon, "_mbps", lambda info: None)
        monkeypatch.setattr(daemon, "_prices", lambda: {})
        assert daemon._bridge_usable() == {}  # стоимость неизвестна, замера нет
        monkeypatch.setattr(daemon, "_prices", lambda: dict.fromkeys(nodes, 0.0))
        free = daemon._bridge_usable()
        assert free and set(free) <= set(nodes) and set(free.values()) == {0.0}
        monkeypatch.setattr(daemon, "_prices", lambda: dict.fromkeys(nodes, 2.0))
        assert daemon._bridge_usable() == {}  # лимитный без замера
        monkeypatch.setattr(daemon, "_mbps", lambda info: cfg.speed.min_mbps - 0.5)
        assert daemon._bridge_usable() == {}  # медленный лимитный
        monkeypatch.setattr(daemon, "_mbps", lambda info: float(cfg.speed.min_mbps))
        limited = daemon._bridge_usable()
        assert set(limited) == set(free) and set(limited.values()) == {1.0}
    finally:
        daemon.store.close()


def test_failed_bridges_are_counted_in_the_refusal(gateway, monkeypatch):
    w = gateway
    config, xray = _three_bridges(w)
    monkeypatch.setattr(g, "bridge_check", REAL_BRIDGE_CHECK)
    monkeypatch.setattr(g.checks, "http_get_via_proxy",
                        lambda *a, **kw: DownloadResult(ok=False, kind="stall"))
    with pytest.raises(ValueError, match=r"мостов проверено 3 из 3: stall 3"):
        g.prepare(w.core, config, xray, rank={})
    assert w.alive == {p.LEGACY} and p.read(w.paths)["pending"] is None


@pytest.mark.parametrize("with_recovery_unit", [False, True])
def test_transient_unit_keeps_installed_sandbox(gateway, monkeypatch, with_recovery_unit):
    w = gateway
    # Restore actual start, whose only external operation is captured cmd.run.
    source = Path(__file__).resolve().parents[1] / "packaging/xgw-singbox.service"
    w.paths.systemd_dir.mkdir(parents=True)
    (w.paths.systemd_dir / p.LEGACY).write_bytes(source.read_bytes())
    if with_recovery_unit:
        (w.paths.systemd_dir / "xgw-core-recover@.service").touch()
    captured = []
    monkeypatch.setattr(p.sb, "find_binary", lambda *args: w.paths.singbox_bin)
    monkeypatch.setattr(p.cmd, "run", lambda argv, **kw: captured.extend(argv))
    REAL_START(w.core, "blue", w.old)
    assert "User=xgw-singbox" in captured and "Group=xgw-singbox" in captured
    assert "CapabilityBoundingSet=" in captured and "AmbientCapabilities=" in captured
    assert "NoNewPrivileges=true" in captured and "ReadOnlyPaths=/run" in captured
    assert "ProtectSystem=strict" in captured and "Type=exec" in captured
    assert not any("SIGHUP" in part for part in captured)
    for key in ("Requires", "After"):
        assert (f"{key}=xgw-core-recover@sing-box.service" in captured) == with_recovery_unit


def test_new_generation_waits_for_pending_update(gateway):
    directory = gateway.paths.opt
    directory.mkdir(parents=True)
    (directory / "sing-box.pending.json").touch()
    with pytest.raises(XrayServiceError, match="обновление sing-box требует восстановления"):
        REAL_START(gateway.core, "blue", gateway.old)


def test_boot_condition_is_checked_by_pid1_without_cli_config_access():
    text = (Path(__file__).resolve().parents[1] / "packaging/xgw-singbox.service").read_text()
    unit, service = text.split("[Service]", 1)
    assert "ConditionPathExists=!/run/xgw/singbox-managed" in unit
    assert "ExecCondition=" not in service
    assert "User=xgw-singbox" in service and "CapabilityBoundingSet=\n" in service
    assert "AmbientCapabilities=\n" in service and "NoNewPrivileges=true" in service


def test_unused_marker_is_cleared_after_legacy_recovery(gateway):
    w = gateway
    w.paths.run.mkdir(parents=True)
    p.marker_path(w.paths).write_text("managed\n")
    p.reap(w.core)
    assert not p.marker_path(w.paths).exists()


def test_remap_flat_xray_bridge_preserves_credentials_and_disjoint_port(gateway):
    w = gateway
    settings = {"address": sb.LOCAL, "port": 22001, "user": "xgw-d", "pass": "fake"}
    w.xray["outbounds"][0]["settings"] = settings
    original = copy.deepcopy(w.xray)
    candidate, routed = g.remap(w.core.cfg, w.old, w.xray, w.old)

    port, = p.ports(candidate)
    assert port != 22001
    assert routed["outbounds"][0]["settings"] == settings | {"port": port}
    assert p.xray_ports(routed) == {port}
    assert w.xray == original


@pytest.mark.parametrize("layout", ["nested", "flat"])
def test_reap_keeps_previous_service_until_drain_prerequisites_are_confirmed(
    gateway, monkeypatch, layout,
):
    w = gateway
    if layout == "flat":
        settings = {"address": sb.LOCAL, "port": 22001, "user": "xgw-d", "pass": "fake"}
        w.xray["outbounds"][0]["settings"] = settings
        atomic_write_json(w.paths.xray_config_file, w.xray)
    w.alive.add(p.unit("blue"))
    old = {"slot": "legacy", "until": 20, "ports": [22001]}
    state = {"active": "blue", "draining": old, "pending": None}
    p.write(w.paths, state)

    def check(now, expected):
        assert p.drain_phase(w.paths, old, now=now) == expected
        with monkeypatch.context() as patch:
            patch.setattr(p.time, "monotonic", lambda: now)
            assert p.reap(w.core)["draining"] == old
        assert p.LEGACY in w.alive

    check(19, "grace_period")
    w.paths.api_dirty_file.touch()
    check(20, "api_dirty")
    w.paths.api_dirty_file.unlink()
    check(20, "old_bridge_referenced")
    if layout == "flat":
        settings.pop("port")
        atomic_write_json(w.paths.xray_config_file, w.xray)
        check(20, "config_unavailable")
    for config in (None, {}, {"outbounds": [None]}):
        atomic_write_json(w.paths.xray_config_file, config)
        check(20, "config_unavailable")
    atomic_write_json(w.paths.xray_config_file, {"outbounds": []})
    assert p.drain_phase(w.paths, old, now=20) == "awaiting_cleanup"
    with monkeypatch.context() as patch:
        patch.setattr(p.time, "monotonic", lambda: 20)
        with patch.context() as delayed:
            delayed.setattr(p, "stop", lambda slot: None)
            assert p.reap(w.core)["draining"] == old
        assert p.reap(w.core)["draining"] is None
    assert w.alive == {p.unit("blue")}


def test_drain_summary_preserves_countdown_and_exposes_blocker(gateway, monkeypatch):
    w = gateway
    old = {"slot": "legacy", "until": 20, "ports": [22001]}
    state = {"active": "blue", "draining": old, "pending": None}
    p.write(w.paths, state)
    monkeypatch.setattr(p.time, "monotonic", lambda: 10)
    assert p.summary(w.paths)["drain_left_s"] == 10
    assert p.summary(w.paths)["drain_phase"] == "grace_period"
    monkeypatch.setattr(p.time, "monotonic", lambda: 19.75)
    last_second = p.summary(w.paths)
    assert last_second["drain_left_s"] == 1 and last_second["drain_phase"] == "grace_period"
    monkeypatch.setattr(p.time, "monotonic", lambda: 20)
    blocked = p.summary(w.paths)
    assert blocked["draining"] == "legacy" and blocked["drain_left_s"] == 0
    assert blocked["drain_phase"] == "old_bridge_referenced"
    p.write(w.paths, state | {"draining": old | {"until": "invalid"}})
    assert p.summary(w.paths)["drain_phase"] == "deadline_unknown"


def test_marker_precedes_canonical_config_during_promotion(gateway, monkeypatch):
    w = gateway
    prepared = g.prepare(w.core, w.old, w.xray)
    original = g.atomic_write_json
    observed = []

    def write(path, value, **kwargs):
        if path == w.paths.singbox_config_file:
            observed.append(p.marker_path(w.paths).exists())
        return original(path, value, **kwargs)

    monkeypatch.setattr(g, "atomic_write_json", write)
    assert g.finish(w.core, w.applier, prepared).mode == "api"
    assert observed == [True]
    g.legacy(w.core, w.applier)
    assert not p.marker_path(w.paths).exists()


def _fake_proc(tmp_path, *, uid=990, gid=991, caps="0000000000000000", nnp="1",
               argv0="/opt/xgw/sing-box/sing-box", born=("777", "777")):
    base = tmp_path / "proc" / "4242"
    base.mkdir(parents=True)
    stat = "4242 (sing-box) S " + " ".join(["0"] * 18)
    reads = iter(born)
    status = NL.join(["Name:\tsing-box", f"Uid:\t{uid}\t{uid}\t{uid}\t{uid}",
                      f"Gid:\t{gid}\t{gid}\t{gid}\t{gid}",
                      *[f"{key}:\t{caps}" for key in p._CAPS], f"NoNewPrivs:\t{nnp}"])
    (base / "status").write_text(status)
    (base / "cmdline").write_bytes(argv0.encode() + bytes(1) + b"run" + bytes(1))
    return base, stat, reads


@pytest.mark.parametrize(("change", "reason"), [
    ({}, ""),
    ({"uid": 0}, "не от xgw-singbox"),
    ({"caps": "0000000000003000"}, "capabilities"),
    ({"nnp": "0"}, "NoNewPrivileges"),
    ({"argv0": "/usr/bin/other"}, "не бинарник"),
    ({"born": ("777", "778")}, "сменился"),
])
def test_new_generation_identity_is_checked_before_switch(tmp_path, monkeypatch, change, reason):
    """G1: UID/GID, capabilities, NoNewPrivileges и образ работающего процесса поколения;
    время рождения до и после чтения — тот же процесс."""
    base, stat, reads = _fake_proc(tmp_path, **change)
    real_read = Path.read_text

    def read_text(path, *args, **kwargs):
        if path == base / "stat":
            return stat + " " + next(reads)
        return real_read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read_text)
    monkeypatch.setattr(p, "main_pid", lambda slot: 4242)
    monkeypatch.setattr(p.pwd, "getpwnam", lambda name: SimpleNamespace(pw_uid=990))
    monkeypatch.setattr(p.grp, "getgrnam", lambda name: SimpleNamespace(gr_gid=991))
    monkeypatch.setattr(p.sb, "find_binary", lambda cfg, paths: Path("/opt/xgw/sing-box/sing-box"))
    core = SimpleNamespace(paths=None)
    problem = p.identity(core, "blue", proc=tmp_path / "proc")
    assert (reason in problem) if reason else problem == ""


def test_failed_identity_aborts_candidate_and_marks_checked_generation(gateway, monkeypatch):
    w = gateway
    monkeypatch.setattr(p, "identity", lambda core, slot: "работает не от xgw-singbox")
    with pytest.raises(ValueError, match="не от xgw-singbox"):
        g.prepare(w.core, w.old, w.xray)
    assert w.alive == {p.LEGACY} and w.api.calls == [] and p.read(w.paths)["pending"] is None
    monkeypatch.setattr(p, "identity", lambda core, slot: "")
    prepared = g.prepare(w.core, w.old, w.xray)
    assert g.finish(w.core, w.applier, prepared).mode == "api"
    assert p.summary(w.paths)["identity_ok"] is True
    # The slot and PID are unchanged, but the PID now belongs to a different launch.
    monkeypatch.setattr(p, "generation_run", lambda slot: (prepared.run[0], "999"))
    assert p.summary(w.paths)["identity_ok"] is None


def test_old_identity_record_cannot_confirm_the_current_process(gateway, monkeypatch):
    w = gateway
    p.write(w.paths, {"active": "blue", "draining": None, "pending": None,
                      "identity": {"slot": "blue", "ts": 1}})
    generation_run = Mock()
    monkeypatch.setattr(p, "generation_run", generation_run)
    assert p.summary(w.paths)["identity_ok"] is None
    generation_run.assert_not_called()


def test_changed_generation_during_bridge_check_is_rejected(gateway, monkeypatch):
    w = gateway
    runs = iter([(4242, "777"), (4243, "778")])
    monkeypatch.setattr(p, "generation_run", lambda slot: next(runs))
    with pytest.raises(ValueError, match="сменился во время проверки моста"):
        g.prepare(w.core, w.old, w.xray)
    assert w.alive == {p.LEGACY} and not w.api.calls
    assert p.read(w.paths)["pending"] is None


@pytest.mark.parametrize("replacement", [(4243, "778"), (4242, "778"), None])
def test_ready_generation_is_rejected_if_its_checked_run_was_lost(
    gateway, monkeypatch, replacement,
):
    w = gateway
    prepared = g.prepare(w.core, w.old, w.xray)
    monkeypatch.setattr(p, "generation_run", lambda slot: replacement)
    outcome = g.finish(w.core, w.applier, prepared)
    assert outcome.mode == "rejected" and "сменился после проверки моста" in outcome.detail
    assert not w.api.calls and w.alive == {p.LEGACY}
    assert p.read(w.paths)["pending"] is None
    assert json.loads(w.paths.xray_config_file.read_bytes()) == w.xray
    assert w.core.read() == w.old


def test_generation_switch_reasons_are_counted():
    """«Карусель» из отчёта g1-c06: что изменилось в конфиге sing-box, ради чего новое
    поколение, — в состоянии поколений и в `xgw singbox status` за сутки."""
    old = {"inbounds": [{"tag": "a"}], "outbounds": [{"tag": "o", "server": "x"}],
           "dns": {"servers": [1]}, "route": {"rules": [1]}}
    assert g.changed_parts(old, copy.deepcopy(old)) == ()
    dns = copy.deepcopy(old)
    dns["dns"] = {"servers": [2]}
    assert g.changed_parts(old, dns) == ("dns_hosts",)
    settings = copy.deepcopy(old)
    settings["outbounds"][0]["server"] = "y"
    assert g.changed_parts(old, settings) == ("server_settings",)
    more = copy.deepcopy(old)
    more["inbounds"].append({"tag": "b"})
    assert g.changed_parts(old, more) == ("servers",)


def test_switch_history_in_summary(gateway):
    w = gateway
    changed = copy.deepcopy(w.old)
    changed["dns"] = {"servers": [{"type": "hosts", "predefined": {"h": ["192.0.2.9"]}}]}
    prepared = g.prepare(w.core, changed, w.xray)
    assert prepared.parts == ("dns_hosts",)
    assert g.finish(w.core, w.applier, prepared).mode == "api"
    summary = p.summary(w.paths)
    assert summary["switches_24h"] == 1
    assert summary["switch_reasons_24h"] == {"dns_hosts": 1}
    assert summary["last_switch_parts"] == ["dns_hosts"]
    assert summary["switch_fields_24h"] == {} and summary["last_switch_fields"] == []


def test_changed_server_fields_are_named_without_values():
    old = {"outbounds": [
        {"tag": "a", "server": "x", "tls": {"reality": {"short_id": "11"}, "sni": "s"}},
        {"tag": "b", "server": "y", "transport": {"path": "/p"}},
        {"tag": "c", "server": "z"}]}
    new = copy.deepcopy(old)
    new["outbounds"][0]["tls"]["reality"]["short_id"] = "22"
    new["outbounds"][1]["transport"]["path"] = "/q"
    new["outbounds"][1]["server_port"] = 8443
    fields = g.changed_fields(old, new)
    assert fields == ("server_port", "tls.reality.short_id", "transport.path", "servers=2")
    assert "22" not in repr(fields) and "/q" not in repr(fields)
    assert g.changed_fields(old, copy.deepcopy(old)) == ()


def test_composition_tells_where_servers_came_from_and_went():
    """Отчёт reality-pin-r3: смены состава (servers, route) — по строке журнала видно, откуда
    добавленные и куда делись убранные серверы sing-box; только числа."""
    def config(*tags):
        return {"inbounds": [{"tag": f"sb-in-{fp * 8}-{letter}"} for fp, letter in tags]}

    old = config(("a", "d"), ("b", "d"), ("c", "d"), ("c", "f"), ("f", "d"), ("1", "d"))
    new = config(("a", "d"), ("c", "d"), ("d", "d"), ("e", "d"), ("2", "d"))
    counts = g.composition(
        old, new, inventory={"a" * 8, "b" * 8, "c" * 8, "d" * 8, "e" * 8},
        before={"a" * 8, "b" * 8, "c" * 8, "e" * 8}, pool={"1" * 8, "2" * 8})
    assert counts == {"new": 1, "back": 0, "again": 1, "gone": 1, "dropped": 1, "pool_in": 1,
                      "pool_out": 1, "variants": 1}
    line = g.describe_composition(counts)
    assert line.startswith("состав sing-box: +3 −3 (подписка: новые +1, вернулись +0, снова "
                           "отобраны +1")
    back = g.composition(
        old, new, inventory={"a" * 8, "c" * 8, "d" * 8, "e" * 8},
        before={"a" * 8, "b" * 8, "c" * 8, "e" * 8}, pool={"1" * 8, "2" * 8},
        history={"d" * 8})
    assert (back["new"], back["back"], back["gone"]) == (0, 1, 2)
    first = g.composition(old, new, inventory=set(), before=None, pool=set())
    assert (first["new"], first["again"], first["gone"]) == (3, 0, 3)
    assert not any(g.composition(old, old, inventory=set(), before=None, pool=set()).values())
