"""Evidence from only the new marked socket owned by the sampled Xray process."""

import errno
import os
import shutil
import socket
import sys
from contextlib import contextmanager
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from docs.helpers import cdn_tcp_observation as tcp
from docs.helpers import freepool_r50_phase_sample as freepool
from xgw.config import Config
from xgw.freepool.models import Access, Backend, Variant
from xgw.freepool.probe import Outcome
from xgw.net.cmd import CommandError
from xgw.paths import Paths
from xgw.watch.checks import TLSWait

PEER = "198.51.100.2"
PID = 42


def listing(*rows):
    return {"state": "read", "sockets": rows}


def socket_row(**extra):
    return {"socket": "private-cookie", "peer_ip": PEER, "owner_pids": [PID], "state": "ESTAB",
            "bytes_sent": 517, "bytes_acked": 1, "bytes_received": 0, "bytes_retrans": 0,
            "data_segs_in": 0, "retrans_total": 0, **extra}


@pytest.mark.parametrize(("updates", "expected"), [
    ({"bytes_retrans": 1034, "retrans_total": 2}, "retransmit_without_payload_ack"),
    ({"bytes_acked": 518}, "ack_without_tcp_data"),
    ({"bytes_acked": 518, "bytes_received": 48, "data_segs_in": 1}, "tcp_data_received"),
    ({"bytes_sent": 0}, "send_unobserved"),
    ({}, "ack_inconclusive"),
])
def test_last_established_sample_distinguishes_ack_retransmit_and_data(updates, expected):
    baseline = listing(socket_row(socket="existing"))
    observations = [
        (at, listing(socket_row(**updates), socket_row(socket="existing"),
                     socket_row(socket="other-process", owner_pids=[7]),
                     socket_row(socket="other-peer", peer_ip="198.51.100.3")))
        for at in (2, 5, 9.7)
    ]
    result = tcp.summarize(baseline, observations, peer=PEER, pid=PID, finished=10,
                           tls_timeout=True)
    assert result["state"] == expected
    assert result["samples"] == 3 and result["last_sample_before_end_ms"] == 300
    assert all(secret not in repr(result) for secret in ("cookie", PEER, "owner_pids"))


@pytest.mark.parametrize(("observations", "expected"), [
    ([(9.8, listing(socket_row(bytes_acked=518)))], "insufficient_coverage"),
    ([(2, listing(socket_row())), (3, listing(socket_row())), (4, listing(socket_row()))],
     "insufficient_coverage"),
    ([(9.7, listing(socket_row(owner_pids=[])))], "owner_unconfirmed"),
    ([(9.7, listing(socket_row(owner_pids=[7, PID])))], "owner_unconfirmed"),
    ([(9.6, listing(socket_row())), (9.8, listing(socket_row(socket="replacement")))],
     "ambiguous"),
    ([(9.8, listing(socket_row(bytes_acked=None)))], "tcp_info_unobserved"),
    ([(9.8, {"state": "unavailable", "sockets": []})], "socket_stats_unavailable"),
    ([(9.8, listing(socket_row(owner_pids=[7])))], "socket_unobserved"),
])
def test_tcp_observation_requires_owner_unique_socket_and_late_coverage(observations, expected):
    result = tcp.summarize(listing(), observations, peer=PEER, pid=PID, finished=10,
                           tls_timeout=True)
    assert result["state"] == expected


def test_tcp_timing_only_uses_samples_taken_in_the_transfer_window():
    observations = [
        (9.9, listing(socket_row(bytes_acked=518))),
        (10.2, listing(socket_row(bytes_sent=0))),
        (10.5, listing(socket_row())),
        (11.1, listing(socket_row(bytes_retrans=517))),
        (11.4, listing(socket_row(bytes_retrans=517, bytes_acked=518))),
        (11.6, listing(socket_row(bytes_retrans=517, bytes_acked=518,
                                  bytes_received=32, data_segs_in=1))),
        (12.1, listing(socket_row(bytes_received=64, data_segs_in=2))),
    ]
    result = tcp.summarize(listing(), observations, peer=PEER, pid=PID,
                           started=10, finished=12, tls_timeout=False)
    assert result["state"] == "tcp_data_received" and result["samples"] == 5
    assert {key: result[key] for key in tcp.TIMING_FIELDS} == {
        "first_sample_ms": 200, "largest_sample_gap_ms": 600, "first_send_ms": 500,
        "first_payload_ack_ms": 1400, "first_receive_ms": 1600, "first_retransmit_ms": 1100,
    }


def test_duplicate_rows_in_one_poll_do_not_supply_multiple_tcp_observations():
    row = socket_row(bytes_acked=518)
    result = tcp.summarize(listing(), [(9.8, listing(row, row, row))], peer=PEER, pid=PID,
                           started=0, finished=10, tls_timeout=True)
    assert result["state"] == "insufficient_coverage" and result["samples"] == 1
    assert result["largest_sample_gap_ms"] is None
    assert result["first_receive_ms"] is None and result["first_retransmit_ms"] is None
    assert result["established_polls"] == 1


def test_tcp_coverage_distinguishes_syn_sent_from_established_without_tcp_info():
    incomplete = socket_row(bytes_acked=None)
    result = tcp.summarize(
        listing(), [(8, listing(socket_row(state="SYN-SENT"))),
                    (9, listing(incomplete, incomplete))],
        peer=PEER, pid=PID, finished=10, tls_timeout=True,
    )
    assert result == {"state": "tcp_info_unobserved", "established_polls": 1,
                      "syn_sent_only_polls": 1, "established_polls_without_tcp_info": 1}


@pytest.mark.parametrize(("times", "tls_timeout", "expected"), [
    ((2, 5, 9.7), True, "syn_sent_without_established"),
    ((2, 5, 8.5), True, "insufficient_coverage"),
    ((5, 9.7), True, "insufficient_coverage"),
    ((2, 5, 9.7), False, "insufficient_coverage"),
])
def test_syn_sent_verdict_requires_a_terminal_timeout_and_late_coverage(
    times, tls_timeout, expected,
):
    socket = socket_row(state="SYN-SENT", retrans_total=3)
    result = tcp.summarize(
        listing(), [(at, listing(socket, socket)) for at in times],
        peer=PEER, pid=PID, finished=10, tls_timeout=tls_timeout,
    )
    assert result["state"] == expected
    assert result["syn_sent_only_polls"] == len(times) and result["established_polls"] == 0
    assert result["syn_sent_retrans_total"] == 3
    assert result["last_syn_sent_before_end_ms"] == round((10 - times[-1]) * 1000)


def test_tcp_sampler_uses_only_one_marked_peer_and_keeps_transfer_when_unavailable(monkeypatch):
    def run(argv, *, timeout):
        assert argv[:4] == ["sudo", "-n", "--", "ss"]
        assert argv[-7:] == ["fwmark", "=", "0x10000000", "and", "dst", "=", f"{PEER}:443"]
        assert timeout == 1
        raise CommandError("unavailable")

    monkeypatch.setattr(tcp.cmd, "run", run)
    answer = {"curl_rc": 28, "tcp": 0.01, "tls": 0}
    assert tcp.watch_transfer(PEER, PID, lambda: answer) == (
        answer, {"state": "socket_stats_unavailable"},
    )


def test_freepool_egress_reads_only_the_selected_peer_and_port(monkeypatch):
    def run(argv, *, timeout):
        assert argv == ["ss", "-HtaOeinp", "state", "big", "dst", "=", f"{PEER}:8443"]
        assert timeout == 1
        return (f'ESTAB 0 0 192.0.2.12:45678 {PEER}:8443 users:(("xray",pid=42,fd=3)) '
                "sk:abc rto:200 bytes_acked:518 bytes_sent:517")

    monkeypatch.setattr(freepool.cmd, "run", run)
    [row] = freepool.read_egress(PEER, 8443)["sockets"]
    assert (row["peer_ip"], row["owner_pids"], row["bytes_acked"]) == (PEER, [PID], 518)


@pytest.mark.skipif(sys.platform != "linux" or not shutil.which("ss"), reason="нужен Linux ss")
def test_freepool_egress_reads_a_real_loopback_socket():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        peer, port = listener.getsockname()
        with (
            socket.create_connection((peer, port), timeout=2) as client,
            listener.accept()[0] as accepted,
        ):
            accepted.settimeout(2)
            client.sendall(b"test")
            assert accepted.recv(4) == b"test"
            evidence = freepool.read_egress(peer, port)
    assert evidence["state"] == "read"
    [outgoing] = evidence["sockets"]
    assert outgoing["state"] == "ESTAB" and outgoing["owner_pids"] == [os.getpid()]
    assert outgoing["bytes_sent"] == 4


def test_freepool_egress_keeps_only_the_child_socket(monkeypatch, tmp_path):
    worker = SimpleNamespace(cfg=object(), resolve=object(), paths=SimpleNamespace(run=tmp_path))
    variant = SimpleNamespace(port=8443)
    child = Mock(pid=PID)
    child.poll.return_value = None
    answer = Outcome("TIMEOUT", stage="download", probe_phase="tls",
                     tls_wait=TLSWait("handshake", 50, 15000, 15000))
    monkeypatch.setattr(freepool.probe, "server_hosts", lambda *args, **kwargs: ({}, ""))
    monkeypatch.setattr(freepool.subprocess, "Popen", Mock(return_value=child))
    baseline = listing(socket_row(socket="existing"))
    active = listing(socket_row(bytes_acked=518), socket_row(socket="existing"),
                     socket_row(socket="foreign", owner_pids=[7], bytes_received=128,
                                data_segs_in=1))
    read_peer = Mock(side_effect=[baseline, active, active, active, active])
    monkeypatch.setattr(freepool, "read_egress", read_peer)
    monkeypatch.setattr(freepool, "time", SimpleNamespace(monotonic=Mock(side_effect=(0, 3))))

    samples = []
    sampler = None

    @contextmanager
    def collect(read, **kwargs):
        nonlocal sampler
        sampler = read
        yield samples
        assert read() == {"state": "read", "sockets": []}

    def check(checked_variant, cfg, binary, run_dir, *, spawn, hosts):
        assert checked_variant is variant and cfg is worker.cfg and hosts == {}
        assert (binary, run_dir) == ("xray", tmp_path / "freepool")
        assert spawn([binary]) is child
        for at in (1, 2, 2.8):
            samples.append((at, sampler()))
        child.poll.return_value = 0
        return answer

    monkeypatch.setattr(freepool, "sample_sockets", collect)
    monkeypatch.setattr(freepool.probe, "check_xray", check)
    outcome, evidence = freepool.probe_egress(worker, variant, PEER, 1, "xray")
    assert outcome is answer
    assert evidence["state"] == "ack_without_tcp_data" and evidence["samples"] == 3
    assert evidence["bytes_received"] == 0 and evidence["bytes_acked"] == 518
    assert PEER not in repr(evidence) and "cookie" not in repr(evidence)


@pytest.mark.parametrize(("failure", "expected"), [
    (None, "connected"),
    (TimeoutError(), "timeout"),
    (OSError(errno.ECONNREFUSED, "private"), "refused"),
    (OSError(errno.ENETUNREACH, "private"), "unreachable"),
    (PermissionError(errno.EPERM, "private"), "local_error"),
    (freepool.marknet.MarkUnavailable(), "unavailable"),
])
def test_freepool_direct_tcp_preserves_the_cause_without_addresses(monkeypatch, failure, expected):
    connection = Mock()
    connection.__enter__ = Mock()
    connection.__exit__ = Mock(return_value=False)
    connect = Mock(return_value=connection, side_effect=failure)
    monkeypatch.setattr(freepool.marknet, "connect_marked", connect)

    result = freepool.direct_tcp(PEER, 8443, 17)
    assert result["state"] == expected and result["elapsed_ms"] >= 0
    connect.assert_called_once_with(PEER, 8443, mark=17, timeout=4.0)
    assert connection.__exit__.call_count == int(failure is None)
    assert PEER not in repr(result) and "private" not in repr(result)


def test_freepool_paired_tcp_uses_the_same_host_and_port_in_order(monkeypatch):
    events = []
    worker = object()
    variant = SimpleNamespace(port=8443)
    address = object()
    verdict, egress = Outcome("TIMEOUT"), {"state": "syn_sent_without_established"}

    def direct(peer, port, mark):
        assert (peer, port, mark) == (str(address), 8443, 17)
        events.append("direct")
        return {"state": "timeout"}

    def xray(*args):
        assert args == (worker, variant, address, 17, "xray")
        events.append("xray")
        return verdict, egress

    monkeypatch.setattr(freepool, "direct_tcp", direct)
    monkeypatch.setattr(freepool, "probe_egress", xray)
    result, observation, pair = freepool.paired_probe(worker, variant, address, 17, "xray")
    assert result is verdict and observation is egress
    assert events == ["direct", "xray", "direct"]
    assert pair == {"before": {"state": "timeout"}, "after": {"state": "timeout"}}


def test_freepool_sample_limits_pairs_and_uses_a_distinct_control(monkeypatch, tmp_path, capsys):
    def row(ip, stamp=0):
        return (Variant("mahdibland", Backend.XRAY, "vless", "", ip, 8443, "tcp", "", ""),
                {}, stamp)

    first, second, third = map(row, ("1.1.1.1", "8.8.8.8", "9.9.9.9"))
    cfg = Config()
    cfg.free_pool.mode = "observe"
    monkeypatch.setattr(freepool.engine, "bypass_mark", Mock(return_value=17))
    monkeypatch.setattr(freepool.validate, "find_xray", Mock(return_value="xray"))
    monkeypatch.setattr(freepool, "recent_records", Mock(return_value=[first, third]))
    have = []

    def measure(worker, variant, address, mark, xray):
        have.append(str(address))
        assert (variant.address, mark, xray) == (str(address), 17, "xray")
        return Outcome("TIMEOUT"), {"state": "unobserved"}, {}

    monkeypatch.setattr(freepool, "paired_probe", measure)
    store = Mock()
    store.background_paused.return_value = False
    freepool.sample(cfg, Paths(tmp_path), store, [first, first, second, third], tmp_path,
                    egress_tcp=True, paired_tcp=True)
    assert have == ["1.1.1.1", "8.8.8.8", "9.9.9.9"]
    output = capsys.readouterr().out
    assert output.count('"group": "timeout"') == 2 and output.count('"group": "control"') == 1
    assert all(address not in output for address in have)


def test_matrix_summary_counts_missed_successes_and_includes_tcp_overhead():
    def pair(before, after, full_result, full_ms):
        return {
            "direct_tcp": {
                "before": {"state": before, "elapsed_ms": 4000 if before == "timeout" else 25},
                "after": {"state": after, "elapsed_ms": 25},
            },
            "result": full_result, "full_sample_ms": full_ms,
        }

    rows = [
        pair("timeout", "connected", "SLOW", 11000),
        pair("timeout", "timeout", "TIMEOUT", 15000),
        pair("connected", "connected", "TIMEOUT", 15000),
        pair("connected", "connected", "OK", 500),
        pair("local_error", "connected", "OK", 500),
        pair("connected", "connected", "UNTESTED", 100),
    ]
    assert freepool.matrix_summary(rows) == {
        "pairs": 6, "tcp_timeout_full_success": 1, "tcp_timeout_full_failure": 1,
        "no_tcp_timeout_full_success": 1, "no_tcp_timeout_full_failure": 1,
        "inconclusive": 2, "direct_changed": 2, "observed_full_ms": 41500,
        "modeled_total_ms": 23550, "modeled_saving_ms": 17950,
    }
    assert freepool.matrix_summary(rows[2:4])["modeled_saving_ms"] == -50


def test_matrix_samples_recent_records_across_protocols():
    vless1, vless2, ss = (
        (SimpleNamespace(protocol=protocol), {}, stamp)
        for protocol, stamp in (("vless", 5), ("vless", 4), ("shadowsocks", 3))
    )
    assert list(freepool.by_protocol(iter([vless1, vless2, ss]))) == [vless1, ss, vless2]


def test_catalog_matrix_selects_fresh_unique_endpoints_independent_of_results(monkeypatch):
    cfg = Config()
    cfg.free_pool.providers = ["mahdibland", "igareck"]
    now = 100
    seed = "01" * 16
    base = Variant("mahdibland", Backend.XRAY, "vless", "", "1.1.1.1", 443, "tcp", "", "")
    same = replace(base, provider="igareck", protocol="vmess")
    rows = [
        (base, True), (same, True), (replace(base, port=8443), True),
        (replace(base, address="8.8.8.8"), True),
        (replace(base, address="9.9.9.9", credential_expires_at=now), True),
        (replace(base, address="10.1.1.1"), True),
        (replace(base, address="4.2.2.2", access=Access.PAID), True),
        (replace(base, address="4.2.2.1", backend=Backend.SINGBOX), True),
        (replace(base, address="4.2.2.3", transport="udp"), True),
        (replace(base, address="4.2.2.4"), False),
        (replace(base, address="4.2.2.5", port=0), True),
    ]
    store = Mock()
    store.catalog.side_effect = lambda source, _: [
        entry for entry in rows if entry[0].provider == source
    ]
    store.candidates.return_value = {base.variant_id: {"verdict": "TIMEOUT"}}
    first = freepool.catalog_matrix_rows(cfg, store, now, seed)
    assert {(variant.address, variant.port) for variant, _, _ in first} == {
        ("1.1.1.1", 443), ("1.1.1.1", 8443), ("8.8.8.8", 443),
    }
    assert len(first) == 3

    rows.reverse()
    cfg.free_pool.providers.reverse()
    store.candidates.return_value = {same.variant_id: {"verdict": "OK"}}
    again = freepool.catalog_matrix_rows(cfg, store, now, seed)
    assert [item[0] for item in again] == [item[0] for item in first]
    monkeypatch.setattr(freepool, "CATALOG_MATRIX_LIMIT", 2)
    limited = freepool.catalog_matrix_rows(cfg, store, now, seed)
    assert limited == again[:2]
