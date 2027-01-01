"""Synthetic socket, route and playback records only. No mpv, Xray or network."""

import io
import json
import sys
from types import SimpleNamespace

import pytest
from test_playback_seek_replay import _record, _write

from docs.helpers import headless_playback
from docs.helpers import selective_flow_evidence as flow
from docs.helpers.selective_media_evidence import MIN_MEDIA_BYTES, read_intervals

BOOT = "01234567-abcd-0123-abcd-0123456789ab"
TAGS = {"proxy-private": "xray", "proxy-bridge": "sing-box", "xgw-zapret2": "zapret2"}


def _snapshot(at, rule):
    return {
        "unix": at, "monotonic_ns": (at - 91) * 10**9, "xray_epoch": f"{BOOT}:42:1",
        "client_zapret2_rule": rule, "config_sha256": "a" * 64,
        "tags": {tag: {"group": group, "uplink": at, "downlink": at * 10000}
                 for tag, group in TAGS.items()},
    }


def _trace(tags=("proxy-private",), *, rule=False, window=300):
    summary, log = _record(window)
    events = []
    for row in log:
        at = row["mono"] + 91
        row["unix"] = at
        if at < 281:  # The real player stops collecting sockets after 180 s.
            row.update(capture_started_unix=100.75, socket_start_unix=at + 0.01,
                       socket_unix=at + 0.1, sockets=[])
    for index, tag in enumerate(tags):
        local = f"192.0.2.1:{43120 + index}"
        peer = f"198.51.100.{index + 2}"
        # This connection opened before landing. Only the last increment qualifies.
        for row, count in zip(log[2:5], (0, 90000, 90000 + MIN_MEDIA_BYTES), strict=True):
            row["sockets"].append({"socket": f"cookie-{index}", "peer_ip": peer,
                                   "local_endpoint": local, "bytes_received": count})
        events.append({
            "_SYSTEMD_UNIT": "xgw-xray.service", "_BOOT_ID": BOOT.replace("-", ""), "_PID": "42",
            "__REALTIME_TIMESTAMP": "102900000",
            "MESSAGE": f"from tcp:{local} accepted tcp:{peer}:443 [tun-in -> {tag}]",
        })
    return summary, log, events, _snapshot(100, rule), _snapshot(250, rule)


@pytest.mark.parametrize("case", [
    "missing_left", "missing_right", "backwards_first", "backwards_last", "overlap",
    "duplicate_first", "duplicate_last", "phase_gap", "bool_time", "nonfinite_time",
])
def test_reject_invalid_interval(case):
    _, log, journal, before, after = _trace()
    first, last = log[3:5]
    if case == "missing_left":
        del first["socket_unix"]
    elif case == "missing_right":
        del last["socket_start_unix"]
    elif case == "backwards_first":
        first["socket_unix"] = 104
    elif case == "backwards_last":
        last["socket_start_unix"] = 105.2
    elif case == "overlap":
        first["socket_unix"] = 105.05
    elif case == "duplicate_first":
        first["sockets"] *= 2
    elif case == "duplicate_last":
        last["sockets"][0]["bytes_received"] -= MIN_MEDIA_BYTES // 2
        last["sockets"] *= 2
    elif case == "phase_gap":
        log.insert(4, {"eligible_phase": False})
    elif case == "bool_time":
        first["socket_unix"] = True
    else:
        last["socket_start_unix"] = float("nan")
    result = flow.analyze(log, journal, before, after)
    assert result["qualified_flows"] == 0
    assert result["state"] == "inconclusive"


@pytest.mark.parametrize("case", ["valid", "missing", "overlap", "duplicate", "owner"])
def test_marked_reader_requires_unique_owned_pair(case):
    _, log, *_ = _trace()
    pair = log[3:5]
    for row in pair:
        del row["eligible_phase"]
        row["state"] = "read"
        row["sockets"][0]["owner_pids"] = [42]
    if case == "missing":
        del pair[0]["socket_unix"]
    elif case == "overlap":
        pair[1]["socket_start_unix"] = 104.05
    elif case == "duplicate":
        pair[1]["sockets"] *= 2
    elif case == "owner":
        pair[1]["sockets"][0]["owner_pids"] = [43]
    intervals = read_intervals(pair, 100, 250, owner=42)
    assert bool(intervals) is (case == "valid")


def _run(tmp_path, monkeypatch, capsys, trace, flags=("--expect-route", "vpn"), *,
         summary=True, public=None):
    previous, player, journal, before, after = trace
    saved, samples = _write(tmp_path, previous, player)
    paths = [tmp_path / name for name in ("before", "after")]
    for path, data in zip(paths, (before, after), strict=True):
        path.write_text(json.dumps(data))
        path.chmod(0o600)
    if public is not None:
        [saved, samples, *paths][public].chmod(0o644)
    argv = ["flow", "--player", str(samples), "--before", str(paths[0]), "--after", str(paths[1])]
    if summary:
        argv.extend(("--seek-summary", str(saved)))
    monkeypatch.setattr(sys, "argv", [*argv, *flags])
    raw = "\n".join(map(json.dumps, journal)).encode()
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw)))
    code = flow.main()
    out, err = capsys.readouterr()
    assert not err
    assert all(value not in out for value in ("192.0.", "198.51.", "cookie-", "proxy-",
                                              "private", "43120", BOOT, str(tmp_path)))
    return code, json.loads(out)


@pytest.mark.parametrize(("tags", "mode", "verdict"), [
    (["proxy-private"], "vpn", "VPN_CONFIRMED"),
    (["proxy-bridge"], "vpn", "VPN_CONFIRMED"),
    (["proxy-private", "proxy-bridge"], "vpn", "VPN_CONFIRMED"),
    (["xgw-zapret2"], "selective", "SELECTIVE_CONFIRMED"),
])
def test_route_and_playback_share_one_read(tmp_path, monkeypatch, capsys, tags, mode, verdict):
    reads = []
    original = headless_playback.read_log

    def once(path):
        reads.append(path)
        rows = original(path)
        path.unlink()
        return rows

    monkeypatch.setattr(headless_playback, "read_log", once)
    trace = _trace(tags, rule=mode == "selective")
    code, result = _run(tmp_path, monkeypatch, capsys, trace, ("--expect-route", mode))
    assert len(reads) == 1 and code == 0 and result["ok"] is True
    assert result["seek_evidence"] == "verified" and result["playback_verified"] is True
    assert result["flow_seek"] == verdict and result["qualified_flows"] == len(tags)
    assert result["groups"] == {TAGS[tag]: 1 for tag in tags} and not result["unmatched"]


@pytest.mark.parametrize(("case", "verdict"), [
    ("mixed", "UNEXPECTED_ROUTE"), ("direct", "UNEXPECTED_ROUTE"),
    ("partial", "PARTIAL"), ("rule", "RULE_MISMATCH"), ("fallback", "UNEXPECTED_ROUTE"),
    ("ambiguous", "INCONCLUSIVE"), ("wrong_epoch", "INCONCLUSIVE"),
    ("rotation", "INCONCLUSIVE"), ("empty", "INCONCLUSIVE"),
    ("wrong_port", "INCONCLUSIVE"), ("too_late", "INCONCLUSIVE"),
    ("limit", "INCONCLUSIVE"), ("too_little", "INCONCLUSIVE"),
    ("before_only", "INCONCLUSIVE"), ("after_only", "INCONCLUSIVE"),
    ("missing_seek", "INCONCLUSIVE"), ("stopped", "VPN_CONFIRMED"),
])
def test_route_verdict_is_independent(tmp_path, monkeypatch, capsys, case, verdict):
    tags = ["proxy-private"]
    if case == "mixed":
        tags.append("xgw-zapret2")
    elif case == "direct":
        tags = ["direct"]
    elif case == "partial":
        tags.append("proxy-bridge")
    mode = "selective" if case == "fallback" else "vpn"
    trace = _trace(tags, rule=case in ("rule", "fallback"))
    summary, log, events, _, after = trace
    if case == "partial":
        events.pop()
    elif case == "ambiguous":
        events *= 2
    elif case == "wrong_epoch":
        after["xray_epoch"] = f"{BOOT}:43:1"
    elif case == "rotation":
        after["config_sha256"] = "b" * 64
    elif case == "empty":
        events.clear()
    elif case == "wrong_port":
        events[0]["MESSAGE"] = events[0]["MESSAGE"].replace("43120", "43121")
    elif case == "too_late":
        events[0]["__REALTIME_TIMESTAMP"] = "107000000"
    elif case == "limit":
        events.extend([{}] * (flow.MAX_LOG_ROWS - 1))
    elif case == "too_little":
        log[4]["sockets"][0]["bytes_received"] -= 1
    elif case == "before_only":
        log[4]["sockets"].clear()
    elif case == "after_only":
        after.update(_snapshot(105, False))
    elif case == "missing_seek":
        log[3]["seek"] = {}
    elif case == "stopped":
        summary["outcome"] = "stopped"
    code, result = _run(tmp_path, monkeypatch, capsys, trace, ("--expect-route", mode))
    assert code == 2 and result["ok"] is False
    assert result["flow_seek"] == verdict
    assert result["playback_verified"] is (case != "stopped")
    if case == "partial":
        assert result["unmatched"] == {"no_access_record": 1}
    if case == "missing_seek":
        assert result["reason"] == "seek_unconfirmed"


@pytest.mark.parametrize("case", [
    "wide", "clock", "player_clock", "capture", "offset", "reset", "duplicate",
    "overlap", "peer", "bad_list", "first_rule", "last_rule",
])
def test_incoherent_evidence_fails_closed(tmp_path, monkeypatch, capsys, case):
    trace = _trace()
    _, log, _, before, after = trace
    if case == "wide":
        after.update(_snapshot(281, False))
    elif case == "clock":
        after["monotonic_ns"] += 4 * 10**9
    elif case == "player_clock":
        log[3]["unix"] -= 5
    elif case == "capture":
        log[1]["capture_started_unix"] += 1
    elif case == "offset":
        for row in log:
            row["mono"] += 10
    elif case == "reset":
        log[2]["sockets"][0]["bytes_received"] = 91000
    elif case == "duplicate":
        log[4]["sockets"] *= 2
    elif case == "overlap":
        log[4]["socket_start_unix"] = 104
    elif case == "peer":
        log[2]["sockets"][0]["peer_ip"] = "198.51.100.3"
    elif case == "bad_list":
        log[1]["sockets"] = {}
    elif case == "first_rule":
        before["client_zapret2_rule"] = 0
    else:
        after["client_zapret2_rule"] = 0
    code, result = _run(tmp_path, monkeypatch, capsys, trace)
    assert code == 2 and result["flow_seek"] == "INCONCLUSIVE"
    assert result["reason"] == ("invalid_rule" if case.endswith("rule") else "capture_window")


@pytest.mark.parametrize("case", ["wrong_phase", "bad_list", "too_many", "overlap", "rewind",
                                  "different_peer", "duplicate", "next_tick"])
def test_fast_peers_reject_incoherent_reads(tmp_path, monkeypatch, capsys, case):
    trace = _trace()
    _, log, *_ = trace
    sample = log[3]["sockets"][0].copy()
    read = {"socket_start_unix": 104.25, "socket_unix": 104.26, "sockets": [sample]}
    log[3]["socket_reads"] = [read]
    if case == "wrong_phase":
        log[2]["socket_reads"] = [read]
    elif case == "bad_list":
        log[3]["socket_reads"] = {}
    elif case == "too_many":
        log[3]["socket_reads"] *= 10
    elif case == "overlap":
        read["socket_start_unix"] = 104.09
    elif case == "rewind":
        sample["bytes_received"] -= 1
    elif case == "different_peer":
        sample["peer_ip"] = "198.51.100.3"
    elif case == "duplicate":
        read["sockets"] *= 2
    elif case == "next_tick":
        read["socket_unix"] = 105.01
    code, result = _run(tmp_path, monkeypatch, capsys, trace)
    assert code == 2 and result["reason"] == "capture_window"
    assert result["playback_verified"] and result["flow_seek"] == "INCONCLUSIVE"


@pytest.mark.parametrize(("case", "verdict", "qualified"), [
    ("fast_only", "VPN_CONFIRMED", 1),
    ("second_route", "UNEXPECTED_ROUTE", 2),
    ("below_threshold", "INCONCLUSIVE", 0),
    ("missing_tick", "INCONCLUSIVE", 0),
])
def test_route_counts_each_socket_once_across_sampling_rates(
        tmp_path, monkeypatch, capsys, case, verdict, qualified):
    tags = ["proxy-private", "direct"] if case == "second_route" else ["proxy-private"]
    trace = _trace(tags)
    _, log, *_ = trace
    first, last = log[3], log[4]
    fast_first = first["sockets"][-1].copy()
    fast_last = last["sockets"][-1].copy()
    first["socket_reads"] = [
        {"socket_start_unix": 104.25, "socket_unix": 104.26, "sockets": [fast_first]},
        {"socket_start_unix": 104.75, "socket_unix": 104.76, "sockets": [fast_last]},
    ]
    if case in ("fast_only", "second_route"):
        first["sockets"].pop()
        last["sockets"].pop()
    elif case == "below_threshold":
        fast_last["bytes_received"] -= 1
        last["sockets"][0]["bytes_received"] -= 1
    else:
        first["socket_reads"].clear()
        log[5]["sockets"] = last["sockets"]
        last["sockets"] = []

    code, result = _run(tmp_path, monkeypatch, capsys, trace)
    assert code == (0 if verdict == "VPN_CONFIRMED" else 2)
    assert result["playback_verified"] and result["flow_seek"] == verdict
    assert result["qualified_flows"] == qualified


@pytest.mark.parametrize("public", [0, 1, 2, 3, None])
def test_private_files_and_required_duration(tmp_path, monkeypatch, capsys, public):
    trace = _trace(window=120 if public is None else 300)
    code, result = _run(tmp_path, monkeypatch, capsys, trace, public=public)
    assert code == 2 and result == {"state": "inconclusive", "reason": "invalid_evidence"}


@pytest.mark.parametrize(("summary", "flags"), [
    (True, ()), (False, ("--expect-route", "vpn")),
    (True, ("--expect-route", "vpn", "--observe-applied-change")),
])
def test_invalid_cli_combinations(tmp_path, monkeypatch, capsys, summary, flags):
    with pytest.raises(SystemExit) as exc:
        _run(tmp_path, monkeypatch, capsys, _trace(), flags, summary=summary)
    assert exc.value.code == 2


def test_legacy_cli_remains_diagnostic(tmp_path, monkeypatch, capsys):
    trace = _trace()
    trace[2].clear()
    code, result = _run(tmp_path, monkeypatch, capsys, trace, (), summary=False)
    assert code == 0 and result["state"] == "inconclusive" and "flow_seek" not in result
