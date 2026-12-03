import json

from docs.helpers.selective_tls_egress import correlate

PEER = "192.0.2.1"
OTHER = "192.0.2.2"


def sock(key, *, peer=PEER, pid=42, received=0):
    return {
        "socket": key, "peer_ip": peer, "owner_pids": [pid], "state": "ESTAB",
        "bytes_sent": 517, "bytes_acked": 518, "bytes_received": received,
        "bytes_retrans": 0, "data_segs_in": int(bool(received)), "retrans_total": 0,
    }


def poll(at, *sockets, state="read"):
    return {
        "socket_start_unix": at - 0.01, "socket_unix": at,
        "sockets": list(sockets), "state": state,
    }


def classify(rows, peers=(PEER,)):
    return correlate(rows, peers=peers, pid=42, started=10, finished=20, tls_timeout=True)


def test_new_marked_socket_adds_only_in_window_tcp_evidence():
    rows = [poll(9, sock("existing")), poll(9.9), poll(10.0, sock("boundary")),
            poll(11, sock("existing"), sock("private-socket")),
            poll(15, sock("private-socket")), poll(19.8, sock("private-socket")),
            poll(21, sock("private-socket", received=800))]
    result = classify(rows)
    assert result["state"] == "ack_without_tcp_data"
    assert result["samples"] == 3
    assert result["bytes_received"] == 0
    assert not any(token in json.dumps(result) for token in ("192.0.2", "private-socket"))


def test_multiple_candidates_across_page_addresses_are_ambiguous():
    rows = [poll(9.9), poll(11, sock("one"), sock("two", peer=OTHER))]
    assert classify(rows, (PEER, OTHER)) == {"state": "ambiguous"}


def test_missing_baseline_and_denied_reads_are_distinct():
    assert classify([poll(11, sock("one"))]) == {"state": "baseline_unobserved"}
    assert classify([poll(9.9), poll(11, state="unavailable")]) == {
        "state": "socket_stats_unavailable",
    }
    assert classify([poll(9.9), poll(11, sock("one", pid=43))]) == {
        "state": "socket_unobserved",
    }
