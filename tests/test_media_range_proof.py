"""Offline checks for the range evidence used before media playback."""

import json
import sys
from types import SimpleNamespace

import pytest

from docs.helpers import headless_playback as playback
from docs.helpers import selective_vpn_range as vpn
from docs.helpers import standalone_cdn_compare as cdn

URL = "https://media.invalid/video?sig=private-fixture"
SIZE = 65536
EXACT = "bytes 0-65535/65536"
GOOD = {"status": 206, "bytes": SIZE, "remote_ip": "1.1.1.1"}


def _cli(monkeypatch, capsys, action, responses):
    calls = []

    def curl(command, **kwargs):
        assert URL not in command and URL in kwargs["input"]
        assert command[command.index("--range") + 1] == "0-65535"
        calls.append("--resolve" in command)
        data, header = responses[len(calls) - 1]
        return SimpleNamespace(returncode=0, stdout=json.dumps(data) + "\n" + header, stderr="")

    monkeypatch.setattr(playback.shutil, "which", lambda name: name)
    monkeypatch.setattr(playback, "read_format", lambda source: (URL, 300, None))
    monkeypatch.setattr(playback.subprocess, "run", curl)
    monkeypatch.setattr(sys, "argv", ["playback", "fixture", action])
    rc = playback.main()
    output = capsys.readouterr()
    assert "private-fixture" not in output.out + output.err
    return rc, json.loads(output.out), calls


@pytest.mark.parametrize(("changes", "header"), [
    ({"status": 200}, EXACT), ({"bytes": SIZE - 1}, EXACT),
    ({}, ""), ({}, "bytes 1-65536/99999"), ({}, "bytes 0-65535/65535"),
], ids=["http200", "short", "missing", "shifted", "total"])
def test_probe_rejects_unproven(monkeypatch, capsys, changes, header):
    rc, result, calls = _cli(monkeypatch, capsys, "probe", [(GOOD | changes, header)])
    assert calls == [False]
    assert rc == 2 and result["ok"] is False


@pytest.mark.parametrize("second", [False, True], ids=["first", "repeat"])
@pytest.mark.parametrize("change", ["absent", "null", "false", "curl"])
def test_pair_rejects_unproven(monkeypatch, second, change):
    # A caller or an older adapter can supply a stale ok flag.
    good = dict(GOOD, ok=True, curl_rc=0, content_range_ok=True)
    bad = good.copy()
    if change == "absent":
        del bad["content_range_ok"]
    elif change == "curl":
        bad["curl_rc"] = 18
    else:
        bad["content_range_ok"] = None if change == "null" else False
    calls = []

    def read(url, size, *, peer=None):
        calls.append(peer)
        return bad if (peer is not None) == second else good

    monkeypatch.setattr(playback, "probe", read)
    result = playback.probe_pair(URL)
    assert result["ok"] is False
    assert result["state"] == ("pinned_range_unconfirmed" if second else "initial_range_failed")
    assert len(calls) == 1 + int(second)


@pytest.mark.parametrize("change", [
    {}, {"content_range_ok": None}, {"content_range_ok": 1},
    {"content_range_ok": True, "curl_rc": 28},
], ids=["absent", "null", "integer", "timeout"])
def test_cdn_rejects_unproven(change):
    row = dict(GOOD, ok=True, curl_rc=0) | change
    assert cdn.outcome(row) != "range_complete"


@pytest.mark.parametrize("change", [{"curl_rc": False}, {"bytes": 65536.0}, {"status": 206.0}],
                         ids=["boolean", "size-float", "status-float"])
def test_saved_sample_rejects_unproven(change):
    row = dict(GOOD, outcome="range_complete", curl_rc=0, content_range_ok=True,
               peer=GOOD["remote_ip"], actual_peer=GOOD["remote_ip"])
    assert cdn.range_verified(row)
    assert not cdn.range_verified(row | change)


@pytest.mark.parametrize("total", [0, 131071])
def test_seek_rejects_unproven(total):
    raw = f"206\t65536\t0.1\t0.2\t1.1\tbytes 65536-131071/{total}\n"
    row = vpn.parse_metrics(raw, 0, 65536, 131071)
    assert row["content_range_ok"] is False and row["ok"] is False


def test_profile_rejects_unproven():
    last = vpn.PROFILE_BYTES - 1
    raw = f"206\t65536\t0.1\t23.0\t1.1\tbytes 0-{last}/{last}\n"
    row = vpn.parse_metrics(raw, 28, 0, last)
    profile = vpn.summarize_profile(row, {0: SIZE}, 23, 800000)
    assert profile["state"] == "partial" and profile["first_5s_Bps"] is None


@pytest.mark.parametrize(("first", "second", "state"), [
    (EXACT, "BYTES 0-65535/*", "pass"),
    ("bytes 0-65534/65536", EXACT, "initial_range_failed"),
    (EXACT, "bytes 1-65536/99999", "pinned_range_unconfirmed"),
])
def test_pair_checks_both_curl_outputs(monkeypatch, capsys, first, second, state):
    rc, result, calls = _cli(monkeypatch, capsys, "probe-pair", [(GOOD, first), (GOOD, second)])
    assert calls == ([False] if state == "initial_range_failed" else [False, True])
    assert result["state"] == state and result["ok"] is (state == "pass")
    assert rc == (0 if state == "pass" else 2)


@pytest.mark.parametrize(("header", "expected"), [
    ("bytes 65536-131071/131072", True),
    ("BYTES 65536-131071/*", True),
    ("bytes 65536-131071/18446744073709551615", True),
    ("bytes 65536-131071/184467440737095516150", False),
    ("bytes 65536-131071/999999, bytes 0-65535/999999", False),
    ("bytes 65536-131071/+131072", False),
    ("bytes 0-65535/131072", False),
])
def test_seek_header_bounds(header, expected):
    raw = f"206\t65536\t0.1\t0.2\t1.1\t{header}\n"
    row = vpn.parse_metrics(raw, 0, 65536, 131071)
    assert row["content_range_ok"] is expected and row["ok"] is expected
