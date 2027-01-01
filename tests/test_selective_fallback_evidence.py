"""Join panel cards, applied rules and independent post-failure flows without a gateway."""

import io
import json
import sys
from types import SimpleNamespace

import pytest
import test_zapret2_panel as panel
from test_playback_seek_flow import BOOT, _snapshot
from test_playback_seek_replay import _write
from test_selective_split_evidence import _case

from docs.helpers import selective_flow_evidence as flows
from docs.helpers import selective_split_evidence as split
from xgw.desync import schema

# Each of these leaves a genuinely successful subscription playback intact.
INVALID = {
    "manual_off": ("fallback-status.mode", "off"),
    "manual_standalone": ("fallback-status.mode", "standalone"),
    "blocked": ("fallback-status.state", "blocked"),
    "other_failure": ("fallback-status.reason", "youtube_cdn_probe_failed"),
    "different_policy": ("fallback-status.config_key", "b" * 64),
    "stale_policy": ("active-status.policy_matched", False),
    "stale_status": ("fallback-status.fresh", False),
    "old_engine": ("fallback-status.engine_mode", "auto"),
    "restoring": ("fallback-status.gateway_route", "vpn_restoring"),
    "without_vpn": ("active-status.without_vpn", True),
    "custom_scope": ("active-status.youtube_scope", False),
    "no_range": ("active-status.evidence.transport_probes.cdn.range_verified", False),
    "old_active": ("active-status.observed_at", 1),
    "late_probe": ("active-status.evidence.last_transport_ok_at", 95),
    "failed_control": ("fallback-status.evidence.vpn_control", "fail"),
    "old_control": ("fallback-status.evidence.vpn_control_at", 90),
    "wrong_attempt": ("fallback-status.evidence.vpn_control_attempts", []),
    "retry": ("fallback-status.evidence.vpn_control_retry_pending", True),
    "wrong_target": ("fallback-status.evidence.vpn_control_target", "cdn"),
    "late_fallback": ("fallback-status.observed_at", 101),
    "missing_rule": ("active-route.client_zapret2_rule", False),
    "ambiguous_rule": ("active-route.client_zapret2_rule", 1),
    "same_config": ("active-route.config_sha256", "a" * 64),
    "same_routing": ("active-route.config_sections_sha256.routing", "c" * 64),
    "new_boot": ("active-route.xray_epoch", "0" * 32 + ":42:1"),
    "clock_step": ("active-route.monotonic_ns", 1),
    "wrong_order": ("active-route.unix", 97),
    "wrong_source": ("fallback-status.source", "engine"),
}


def _transition(case):
    cfg, snap = panel.fixture(mode="selective", engine="off", reason="youtube_transport_ok",
                              valid_until=140)
    cfg.zapret2.youtube_transport_probe = True
    cfg.zapret2.domains = list(schema.YOUTUBE_DOMAINS)
    cfg.zapret2.probe_urls = ["https://www.youtube.com/t/terms",
                             "https://r1.googlevideo.com/videoplayback"]
    cfg.desync = schema.migrate(vars(cfg.zapret2))
    snap.update(updated=94, zapret2_policy_key=schema.fingerprint(cfg.desync))
    snap["zapret2"].update(last_transport_ok_at=93, transport_probes={
        "page": {"ok": True, "phase": "body", "http": 200, "started_at": 91},
        "cdn": {"ok": True, "phase": "body", "http": 206, "bytes": 65536,
                "range_verified": True, "started_at": 92},
    })
    active = panel.card(cfg, snap, {"mode": "on"}, True, now=94)
    snap["updated"] = 99
    snap["zapret2"] = {
        "state": "fallback", "reason": "queue_stalled" if case == "queue" else "worker_down",
        "gate_closed": case != "gate_open", "vpn_control": "pass", "vpn_control_reason": "ok",
        "vpn_control_target": "page", "vpn_control_at": 97,
        "vpn_control_attempts": [{"verdict": "pass", "reason": "ok", "at": 97, "http": 200}],
    }
    fallback = panel.card(cfg, snap, {"mode": "on"}, True, now=99)
    applied = _snapshot(95, True)
    applied.update(config_sha256="b" * 64, config_sections_sha256={"routing": "d" * 64})
    if case == "restarted":
        applied["xray_epoch"] = f"{BOOT}:41:1"
    return active, applied, fallback


def _records(case):
    summary, player, journal, before, first, last, after, control = _case(case)
    active, applied, fallback = _transition(case)
    for snap in (before, first, last, after):
        snap.update(client_zapret2_rule=False, config_sections_sha256={"routing": "c" * 64})
    media = {"bridge": "proxy-bridge", "spare": "spare-de-abcd", "media_pool": "pool-de-abcd",
             "media_direct": "direct", "still_selective": "xgw-zapret2",
             "media_quiet": "proxy-bridge"}.get(case, "proxy-private")
    journal[0]["MESSAGE"] = journal[0]["MESSAGE"].replace("xgw-zapret2", media)
    if case == "media_quiet":
        last["tags"][media]["uplink"] = first["tags"][media]["uplink"]
    elif case == "rule_returns":
        last["client_zapret2_rule"] = True
    elif case == "early_media":
        journal[0]["__REALTIME_TIMESTAMP"] = "99000000"
    elif case == "late_control":
        control["end_us"] = 108000000
    elif case == "same_semantics":
        applied["config_semantic_sha256"] = before["config_semantic_sha256"] = "e" * 64
    files = {"before": before, "control-before": first, "control-after": last, "after": after,
             "control": control, "active-status": active, "active-route": applied,
             "fallback-status": fallback}
    if case in INVALID:
        path, value = INVALID[case]
        *keys, field = path.split(".")
        row = files
        for key in keys:
            row = row[key]
        row[field] = value
    return summary, player, journal, files


def _run(tmp_path, monkeypatch, capsys, case):
    summary, player, journal, files = _records(case)
    saved, samples = _write(tmp_path, summary, player)
    argv = ["split", "fallback", "--summary", str(saved), "--player", str(samples)]
    for name, row in files.items():
        path = tmp_path / name
        raw = json.dumps(row)
        if name == "fallback-status" and case == "large":
            raw += " " * (1024 * 1024)
        if name == "active-status" and case == "broken":
            raw = "private content"
        path.write_text(raw)
        path.chmod(0o644 if case == f"public-{name}" else 0o600)
        if name == "active-route" and case == "symlink":
            path.rename(tmp_path / "source")
            path.symlink_to(tmp_path / "source")
        argv.extend(("--" + name, str(path)))

    def no_network(*args, **kwargs):
        pytest.fail("offline replay may not send a request")

    monkeypatch.setattr(split.checks, "http_get_via_proxy", no_network)
    monkeypatch.setattr(sys, "argv", argv)
    data = "\n".join(map(json.dumps, journal)).encode()
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(buffer=io.BytesIO(data)))
    code = split.main()
    raw, errors = capsys.readouterr()
    assert not errors
    assert all(value not in raw for value in ("127.0.", "192.0.", "198.51.", "cookie-", "proxy-",
                                              "45000", "example.org", "pool-de", "spare-de",
                                              BOOT, str(tmp_path), "private", "googlevideo",
                                              files["active-status"]["config_key"], "a" * 64))
    result = json.loads(raw)
    assert code == (0 if result["ok"] else 2)
    return result


@pytest.mark.parametrize("case", INVALID)
def test_subscription_alone_confirms_only_playback(tmp_path, case):
    summary, player, journal, files = _records(case)
    result = flows.seek_flow(*_write(tmp_path, summary, player), journal,
                             files["before"], files["after"], "subscription")
    assert result["ok"] and result["subscription_verified"]
    assert "worker_fallback_verified" not in result


@pytest.mark.parametrize("case", INVALID)
def test_reject_unproven_transition(tmp_path, monkeypatch, capsys, case):
    assert _run(tmp_path, monkeypatch, capsys, case) == {
        "ok": False, "reason": "worker_return_unconfirmed",
    }


@pytest.mark.parametrize("case", ["native", "bridge", "spare", "queue", "restarted",
                                  "two_intervals", "fast_peers"])
def test_worker_return(tmp_path, monkeypatch, capsys, case):
    result = _run(tmp_path, monkeypatch, capsys, case)
    assert result["ok"] and result["worker_fallback_verified"] and result["media_overlap"]
    expected = {"two_intervals": 9.1, "fast_peers": 7.76}
    assert result["vpn_control_to_media_overlap_s"] == expected.get(case, 8.1)
    assert result["playback"]["subscription_verified"] and result["playback"]["playback_verified"]
    group = "sing-box" if case == "bridge" else "xray"
    assert result["playback"]["groups"] == {group: 1}
    assert result["control_route"]["outbound_role"] == "subscription"
    assert result["control_route"]["group"] == group


@pytest.mark.parametrize("case", [
    "gate_open", "same_semantics", "media_pool", "media_direct", "still_selective", "media_quiet",
    "early_media", "late_control", "rule_returns", "pool", "failed", "idle_tag", "outside",
    "thin_overlap", "duplicate", "limit", "clock", "epoch", "revision", "order", "reset",
    "short_control", "late_start", "early_end", "fast_gap",
    "journal_limit", "no_seek", "stopped",
])
def test_bad_post_failure_evidence(tmp_path, monkeypatch, capsys, case):
    result = _run(tmp_path, monkeypatch, capsys, case)
    assert not result["ok"] and "worker_fallback_verified" not in result
    if case == "media_quiet":
        assert result["playback"]["subscription_verified"]
        assert result["reason"] == "media_counters_unconfirmed"
    elif case == "pool":
        assert result["reason"] == "subscription_unconfirmed"
    elif case == "gate_open":
        assert result["reason"] == "worker_return_unconfirmed"
    elif case in ("short_control", "late_start", "early_end", "fast_gap"):
        assert result["playback"]["subscription_verified"]
        assert result["playback"]["playback_verified"]
        assert result["control_route"]["outbound_role"] == "subscription"
        assert result["reason"] == "media_overlap_unconfirmed"


@pytest.mark.parametrize("case", [
    "public-active-status", "public-active-route", "public-fallback-status",
    "symlink", "large", "broken",
])
def test_private_transition_files(tmp_path, monkeypatch, capsys, case):
    result = _run(tmp_path, monkeypatch, capsys, case)
    assert not result["ok"] and result["reason"] in {
        "snapshots_incomparable", "invalid_or_missing_evidence",
    }
