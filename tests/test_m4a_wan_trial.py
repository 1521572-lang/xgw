import json
import subprocess
from unittest.mock import Mock, call

import pytest

from docs.helpers import m4a_wan_trial as trial

DEVICE = "wan0"
SOURCE = "192.0.2.10"
PEER = "192.0.2.20"


@pytest.mark.parametrize("peer", ["localhost", "127.0.0.1", "224.1.1.1", "0.0.0.0"])
def test_accepts_only_numeric_unicast_peer(peer):
    with pytest.raises(ValueError):
        trial.ipv4_peer(peer)


@pytest.mark.parametrize(("dev", "kind", "status"), [
    (DEVICE, "fq_codel", None),
    ("other", "fq_codel", "wrong_route"),
    (DEVICE, "cake", "unexpected_root"),
])
def test_preflight_observes_route_and_queue(monkeypatch, dev, kind, status):
    link = trial.Link(3, 3, "up", True)
    monkeypatch.setattr(trial, "read_link", lambda *_: link)
    read = Mock(side_effect=[
        json.dumps([{"dev": dev, "prefsrc": SOURCE, "gateway": "192.0.2.1"}]),
        json.dumps([{"kind": kind, "root": True, "handle": "0:", "options": {}}]),
    ])
    monkeypatch.setattr(trial, "executable", read)
    if status:
        with pytest.raises(trial.TrialError, match=status):
            trial.read_settings(DEVICE, PEER, "fq_codel")
    else:
        expected = trial.Settings(link, SOURCE, "192.0.2.1", None, "0:", {})
        assert trial.read_settings(DEVICE, PEER, "fq_codel") == expected
        assert read.call_args_list == [
            call("ip", "-j", "-4", "route", "get", PEER),
            call("tc", "-j", "-d", "qdisc", "show", "dev", DEVICE),
        ]


@pytest.mark.parametrize("changed", [False, True])
def test_measurement_emits_analyzer_data_only_for_unchanged_route(monkeypatch, changed):
    link = trial.Link(3, 3, "up", True)
    before = trial.Settings(link, SOURCE, "192.0.2.1", None, "0:", {})
    after = trial.Settings(link, SOURCE, "192.0.2.2", None, "0:", {}) if changed else before
    monkeypatch.setattr(trial, "read_settings", Mock(side_effect=[before, after]))
    rtt = {"sent": 20, "received": 20, "p95_ms": 4.0}
    load = Mock(return_value=(13.2, rtt))
    monkeypatch.setattr(trial, "measure_load", load)

    if changed:
        with pytest.raises(trial.TrialError, match="interface_or_queue_changed"):
            trial.measure(DEVICE, PEER, 5201, "fq_codel", 2, 20)
    else:
        assert trial.measure(DEVICE, PEER, 5201, "fq_codel", 2, 20) == {
            "pair": 2, "discipline": "fq_codel", "receive_mbps": 13.2, "loaded_rtt": rtt,
            "qdisc": [{"kind": "fq_codel", "root": True}],
        }
    load.assert_called_once_with(SOURCE, PEER, 5201, 20)


def test_control_socket_alone_does_not_start_ping(monkeypatch):
    process = Mock(pid=321)
    process.poll.return_value = None
    ticks = iter([0, 0.1, 0.2])
    monkeypatch.setattr(trial.time, "monotonic", lambda: next(ticks))
    sleep = Mock()
    monkeypatch.setattr(trial.time, "sleep", sleep)
    query = Mock(side_effect=[
        'connection users:(("iperf3",pid=321,fd=3))\n',
        'control users:(("iperf3",pid=321,fd=3))\ndata users:(("iperf3",pid=321,fd=4))\n',
    ])
    monkeypatch.setattr(trial, "executable", query)
    trial.wait_for_stream(PEER, 5201, process)
    assert query.call_count == 2
    sleep.assert_called_once_with(0.1)


@pytest.mark.parametrize("ended", [False, True])
def test_single_bounded_tcp_stream_and_loaded_ping(monkeypatch, ended):
    process = Mock()
    process.__enter__ = Mock(return_value=process)
    process.__exit__ = Mock(return_value=False)
    process.poll.return_value = 0 if ended else None
    process.returncode = 0
    payload = {
        "start": {"connected": [{"remote_host": PEER, "local_host": SOURCE}]},
        "end": {"sum_received": {"bits_per_second": 13_250_000}},
    }
    process.communicate.return_value = (json.dumps(payload), "")
    popen = Mock(return_value=process)
    monkeypatch.setattr(trial.subprocess, "Popen", popen)
    ready = Mock()
    monkeypatch.setattr(trial, "wait_for_stream", ready)
    reply = "\n".join(f"reply time={seq}.0 ms" for seq in range(1, 21))
    ping = Mock(return_value=subprocess.CompletedProcess(
        [], 0, stdout=reply + "\n20 packets transmitted, 20 received\n",
    ))
    monkeypatch.setattr(trial.subprocess, "run", ping)
    cleanup = Mock()
    monkeypatch.setattr(trial, "stop", cleanup)

    if ended:
        with pytest.raises(trial.TrialError, match="upload_ended_during_ping"):
            trial.measure_load(SOURCE, PEER, 5201, 20)
    else:
        mbps, metrics = trial.measure_load(SOURCE, PEER, 5201, 20)
        assert mbps == 13.25 and metrics["p95_ms"] == 19.0
    command = popen.call_args.args[0]
    assert "-R" not in command and "-u" not in command
    assert command[command.index("-P") + 1] == "1"
    assert command[command.index("-b") + 1] == "20M"
    ready.assert_called_once_with(PEER, 5201, process)
    cleanup.assert_called_once_with(process)
