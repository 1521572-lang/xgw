import json

import pytest

from docs.helpers.selective_tls_queue import summarize


def snapshot(at, count, **overrides):
    return {
        "revision": "private-policy", "worker_invocation": "private-invocation",
        "generation": 5, "gate": {"marked": True},
        "outgoing": {"handle": 3, "packets": count},
        "queue": {"peer": 7, "sequence": count + 11, "kernel_drops": 0, "socket_drops": 0},
        "queue_start_unix": at, "queue_end_unix": at + 0.125,
        **overrides,
    }


def test_counts_only_in_range_without_bridging_missing_samples():
    rows = [snapshot(9, 0), snapshot(10, 4), snapshot(11, 6), {},
            snapshot(13, 30), snapshot(14, 35), snapshot(16, 99)]
    rows[5]["queue"]["socket_drops"] = 1
    result = summarize(rows, 10, 15)
    assert result == {
        "result": "OBSERVED", "intervals": 2, "first_sample_ms": 125,
        "last_sample_ms": 4125, "covered_ms": 2000, "rule_packets": 7,
        "packet_ids": 7, "kernel_drops": 0, "socket_drops": 1,
    }
    assert "private" not in json.dumps(result)


@pytest.mark.parametrize("later", [
    snapshot(11, 16, generation=6),
    snapshot(11, 16, worker_invocation="different"),
    snapshot(11, 0),
    snapshot(10, 30),
])
def test_changed_generation_reset_or_clock_order_is_uncomparable(later):
    assert summarize([snapshot(10, 4), {}, later], 10, 12) == {"result": "UNCOMPARABLE"}


def test_timeout_release_or_slow_samples_leave_no_comparable_interval():
    assert summarize([snapshot(10, 4), snapshot(11, 7, gate={"marked": False})], 10, 12) == {
        "result": "NOT_OBSERVED",
    }
    assert summarize([snapshot(10, 4), snapshot(13, 7)], 10, 14) == {
        "result": "NOT_OBSERVED",
    }
