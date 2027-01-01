"""Synthetic simultaneous media and ordinary HTTPS records. No external traffic."""

import io
import json
import sys
from types import SimpleNamespace

import pytest
from test_playback_seek_flow import BOOT, _snapshot, _trace
from test_playback_seek_replay import _write

from docs.helpers import selective_flow_evidence as flows
from docs.helpers.selective_media_evidence import MIN_MEDIA_BYTES

CONTROL_CASES = {
    "pool": "subscription_unconfirmed", "direct": "subscription_unconfirmed",
    "same": "subscription_unconfirmed", "unknown": "subscription_unconfirmed",
    "partial": "https_unconfirmed", "cutoff": "https_unconfirmed",
    "failed": "https_unconfirmed", "duplicate": "subscription_unconfirmed",
    "wrong_socket": "subscription_unconfirmed", "wrong_inbound": "subscription_unconfirmed",
    "wrong_host": "subscription_unconfirmed", "wrong_pid": "subscription_unconfirmed",
    "wrong_boot": "subscription_unconfirmed", "out_of_time": "subscription_unconfirmed",
    "limit": "subscription_unconfirmed", "outside": "media_overlap_unconfirmed",
    "thin_overlap": "media_overlap_unconfirmed",
    "short_control": "media_overlap_unconfirmed",
    "fast_single": "media_overlap_unconfirmed",
    "fast_gap": "media_overlap_unconfirmed",
    "late_start": "media_overlap_unconfirmed",
    "early_end": "media_overlap_unconfirmed",
    "idle_tag": "subscription_counters_unconfirmed",
    "no_tag_stats": "subscription_counters_unconfirmed",
    "idle_media": "selective_counters_unconfirmed",
}


@pytest.fixture
def split():
    from docs.helpers import selective_split_evidence

    return selective_split_evidence


def _case(case):
    media = "proxy-private" if case == "media_vpn" else "xgw-zapret2"
    summary, player, journal, before, after = _trace([media], rule=True)
    first, last = _snapshot(103, True), _snapshot(107, True)
    record = {"source": ["127.0.0.1", 45000], "host": "example.org", "http": 200,
              "bytes": 1024, "complete": True, "start_us": 104010000, "end_us": 105100000}
    for snap in (before, first, last, after):
        for extra in ("pool-de-abcd", "spare-de-abcd", "proxy-other"):
            snap["tags"][extra] = snap["tags"]["proxy-private"].copy()
    tag = {"bridge": "proxy-bridge", "spare": "spare-de-abcd", "pool": "pool-de-abcd",
           "direct": "direct", "same": "xgw-zapret2", "unknown": "proxy-unknown"}.get(
        case, "proxy-private",
    )
    event = {**journal[0], "__REALTIME_TIMESTAMP": "104300000",
             "MESSAGE": f"from 127.0.0.1:45000 accepted //example.org:443 [http-in -> {tag}]"}
    journal.append(event)
    if case == "partial":
        record["http"] = 206
    elif case == "cutoff":
        record["bytes"] = 128 * 1024
    elif case == "failed":
        record["complete"] = False
    elif case == "duplicate":
        journal.append(event)
    elif case == "wrong_socket":
        record["source"][1] += 1
    elif case == "wrong_inbound":
        event["MESSAGE"] = event["MESSAGE"].replace("http-in", "probe-private")
    elif case == "wrong_host":
        event["MESSAGE"] = event["MESSAGE"].replace("example.org", "example.org.invalid")
    elif case == "wrong_pid":
        event["_PID"] = "43"
    elif case == "wrong_boot":
        event["_BOOT_ID"] = "0" * 32
    elif case == "out_of_time":
        event["__REALTIME_TIMESTAMP"] = str(record["end_us"] + 1)
    elif case in ("limit", "background"):
        when = "104400000" if case == "limit" else "150000000"
        journal.extend([dict(event, MESSAGE="background", __REALTIME_TIMESTAMP=when)] * 511)
    elif case == "outside":
        record.update(start_us=105200000, end_us=105900000)
        event["__REALTIME_TIMESTAMP"] = "105300000"
    elif case == "short_control":
        record.update(start_us=104200000, end_us=104900000)
    elif case in ("fast_peers", "fast_single", "fast_gap"):
        record.update(start_us=104200000, end_us=104900000)
        player[3]["socket_reads"] = [
            {"socket_start_unix": 104.25, "socket_unix": 104.26, "sockets": player[3]["sockets"]},
            {"socket_start_unix": 104.75, "socket_unix": 104.76, "sockets": player[4]["sockets"]},
        ]
        if case == "fast_single":
            player[3]["socket_reads"].pop()
        elif case == "fast_gap":
            player[3]["socket_reads"].insert(
                1, {"socket_start_unix": 104.5, "socket_unix": 104.51, "sockets": []},
            )
    elif case == "late_start":
        record["start_us"] += 1
    elif case == "early_end":
        record["end_us"] -= 1
    elif case == "two_intervals":
        record["end_us"] = 106100000
        player[5]["sockets"].append(player[4]["sockets"][0].copy())
        player[4]["sockets"][0]["bytes_received"] -= MIN_MEDIA_BYTES // 2
    elif case == "thin_overlap":
        player[5]["sockets"].append(player[4]["sockets"][0].copy())
        player[4]["sockets"][0]["bytes_received"] = player[3]["sockets"][0]["bytes_received"] + 1
    elif case in ("idle_tag", "idle_media"):
        key = "xgw-zapret2" if case == "idle_media" else tag
        last["tags"][key]["downlink"] = first["tags"][key]["downlink"]
    elif case == "no_tag_stats":
        last["tags"][tag]["uplink"] = None
    elif case == "untrusted_host":
        record["host"] = "example.org.invalid"
    elif case == "port":
        record["source"][1] = True
    elif case == "address":
        record["source"][0] = "192.0.2.1"
    elif case == "clock":
        last["unix"] += 2
    elif case == "epoch":
        first["xray_epoch"] = f"{BOOT}:47:1"
    elif case == "revision":
        last["config_sha256"] = "b" * 64
    elif case == "rule":
        first["client_zapret2_rule"] = 1
    elif case == "order":
        first, last = last, first
    elif case == "wide":
        last = _snapshot(140, True)
        for tag_name in first["tags"]:
            last["tags"].setdefault(tag_name, first["tags"][tag_name].copy())
    elif case == "long_control":
        record["end_us"] += 10_000_000
    elif case == "stopped":
        summary["outcome"] = "stopped"
    elif case == "no_seek":
        player[3]["seek"] = {}
    elif case == "reset":
        last["tags"][tag]["downlink"] = 0
    elif case == "journal_limit":
        journal.extend([dict(event, MESSAGE="background")] * 4998)
    return summary, player, journal, before, first, last, after, record


@pytest.mark.parametrize("case", CONTROL_CASES)
def test_media_alone_does_not_check_ordinary_https(tmp_path, case):
    summary, player, journal, before, _, _, after, _ = _case(case)
    saved, samples = _write(tmp_path, summary, player)
    result = flows.seek_flow(saved, samples, journal, before, after, "selective")
    assert result["ok"] and result["flow_seek"] == "SELECTIVE_CONFIRMED"
    assert "control_route" not in result


def _verify(tmp_path, case, monkeypatch, capsys, split):
    summary, player, journal, before, first, last, after, control = _case(case)
    saved, samples = _write(tmp_path, summary, player)
    argv = ["split", "verify", "--summary", str(saved), "--player", str(samples)]
    for name, row in (("before", before), ("control-before", first), ("control-after", last),
                      ("after", after), ("control", control)):
        path = tmp_path / name
        raw = json.dumps(row)
        if name == "control" and case == "large":
            raw += " " * 4096
        path.write_text(raw)
        path.chmod(0o644 if case == f"public-{name}" else 0o600)
        argv.extend(("--" + name, str(path)))

    def no_network(*args, **kwargs):
        pytest.fail("verify must use the recorded request")

    monkeypatch.setattr(split.checks, "http_get_via_proxy", no_network)
    monkeypatch.setattr(sys, "argv", argv)
    data = "\n".join(map(json.dumps, journal)).encode()
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(buffer=io.BytesIO(data)))
    code = split.main()
    raw, errors = capsys.readouterr()
    assert not errors
    assert all(value not in raw for value in ("127.0.", "192.0.", "198.51.", "cookie-", "proxy-",
                                              "45000", "example.org", "pool-de", "spare-de",
                                              BOOT, str(tmp_path)))
    result = json.loads(raw)
    assert code == (0 if result["ok"] else 2)
    return result


@pytest.mark.parametrize("case", CONTROL_CASES)
def test_control_rejects_false_split(tmp_path, case, monkeypatch, capsys, split):
    result = _verify(tmp_path, case, monkeypatch, capsys, split)
    assert result["ok"] is False and result["reason"] == CONTROL_CASES[case]
    assert result["playback"]["flow_seek"] == "SELECTIVE_CONFIRMED"
    if case == "pool":
        assert result["control_route"]["outbound_role"] == "pool"
    if case == "limit":
        assert result["control_route"]["state"] == "journal_limit"


@pytest.mark.parametrize("case", ["native", "bridge", "spare", "background", "two_intervals",
                                  "fast_peers"])
def test_split_requires_media_and_one_subscription(tmp_path, case, monkeypatch, capsys, split):
    result = _verify(tmp_path, case, monkeypatch, capsys, split)
    assert result["ok"] and result["https_complete"] and result["media_overlap"]
    assert result["playback"]["flow_seek"] == "SELECTIVE_CONFIRMED"
    assert result["control_route"]["outbound_role"] == "subscription"
    assert result["control_route"]["counters_increased"] is True
    assert result["control_route"]["group"] == ("sing-box" if case == "bridge" else "xray")


@pytest.mark.parametrize("case", [
    "untrusted_host", "port", "address", "clock", "epoch", "revision", "rule", "order", "wide",
    "long_control", "stopped", "no_seek", "media_vpn", "reset", "journal_limit", "large",
    "public-before", "public-control-before", "public-control-after", "public-after",
    "public-control",
])
def test_bad_windows_or_files_cannot_pass(tmp_path, case, monkeypatch, capsys, split):
    result = _verify(tmp_path, case, monkeypatch, capsys, split)
    assert result["ok"] is False and result["reason"]
    if case in ("no_seek", "stopped", "media_vpn", "journal_limit"):
        assert result["reason"] == "playback_or_route_unconfirmed"


@pytest.mark.parametrize("case", ["valid", "failed", "empty", "limit", "redirect", "two", "none"])
def test_sample_is_bounded_and_private(tmp_path, case, monkeypatch, capsys, split):
    output = tmp_path / "receipt"
    calls = []

    def fake(host, port, url, **options):
        calls.append((host, port, url))
        assert options["max_total"] == 8 and options["max_bytes"] == 128 * 1024
        assert options.get("keep_body", 0) == 0
        for _ in range({"two": 2, "none": 0}.get(case, 1)):
            options["on_connect"](("127.0.0.1", 45000))
        return SimpleNamespace(status=302 if case == "redirect" else 200, ok=case != "failed",
                               downloaded={"empty": 0, "limit": 128 * 1024}.get(case, 1024),
                               body=b"private content")

    monkeypatch.setattr(split.checks, "http_get_via_proxy", fake)
    monkeypatch.setattr(sys, "argv", [
        "split", "sample", "--live", "--port", "18001", "--output", str(output),
    ])
    assert split.main() == (0 if case == "valid" else 2)
    assert calls == [("127.0.0.1", 18001, "https://example.org/")]
    assert output.stat().st_mode & 0o077 == 0
    assert "private content" not in output.read_text()
    raw = capsys.readouterr().out
    assert "45000" not in raw and "127.0." not in raw
    assert json.loads(raw)["ok"] is (case == "valid")


@pytest.mark.parametrize("case", ["opt-in", "port", "existing", "link"])
def test_sample_guards_run_before_request(tmp_path, case, monkeypatch, split):
    def forbidden(*args, **kwargs):
        pytest.fail("no request allowed")

    monkeypatch.setattr(split.checks, "http_get_via_proxy", forbidden)
    path = tmp_path / "output"
    target = tmp_path / "existing"
    target.write_text("unchanged")
    if case == "existing":
        path = target
    elif case == "link":
        path.symlink_to(target)
    argv = ["split", "sample", "--port", "0" if case == "port" else "18001", "--output", str(path)]
    if case != "opt-in":
        argv.append("--live")
    monkeypatch.setattr(sys, "argv", argv)
    if case == "opt-in":
        with pytest.raises(SystemExit) as exc:
            split.main()
        assert exc.value.code == 2
    else:
        assert split.main() == 2
    assert target.read_text() == "unchanged"
