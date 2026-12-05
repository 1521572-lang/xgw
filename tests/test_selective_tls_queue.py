import json
import sys

import pytest

from docs.helpers.selective_route_status_watch import status_row
from docs.helpers.selective_tls_queue import (
    main,
    summarize,
    summarize_continuity,
    summarize_drain,
    summarize_presence,
    summarize_profile_path,
    summarize_release,
    summarize_route_observations,
)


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


def rapid(at, state, *, peer=7, sequence=0, depth=0, drops=0):
    return {
        "queue_start_unix": at, "queue_end_unix": at + 0.001,
        "queue_read_state": state,
        "queue": {"peer": peer, "backlog": depth, "sequence": sequence,
                  "kernel_drops": drops, "socket_drops": 0},
    }


def test_fast_kernel_reads_retain_short_listener_and_do_not_bridge_release():
    rows = [rapid(9.99, "listener", sequence=80), rapid(10.01, "no_listener"),
            rapid(10.06, "listener", sequence=1), rapid(10.11, "listener", sequence=4),
            rapid(10.16, "no_listener"), rapid(10.21, "listener", peer=8, sequence=11)]
    result = summarize_presence(rows, 10, 10.326)
    assert result == {
        "result": "LISTENER_OBSERVED", "samples": 5,
        "states": {"no_listener": 2, "listener": 3}, "first_sample_ms": 10,
        "last_sample_ms": 211, "counter_intervals": 1, "packet_ids": 3,
        "kernel_drops": 0, "socket_drops": 0,
    }


def test_denial_and_successful_empty_reads_are_distinct():
    denied = summarize_presence([rapid(10.05, "denied")], 10, 10.1)
    empty = summarize_presence([rapid(10.05, "no_listener")], 10, 10.1)
    assert denied["result"] == "READ_INCOMPLETE"
    assert empty["result"] == "NO_LISTENER_SAMPLED"
    assert denied["counter_intervals"] == empty["counter_intervals"] == 0
    assert "packet_ids" not in denied and "packet_ids" not in empty


def test_long_series_keeps_initial_listener_counters_after_fallback():
    rows = [rapid(t, "listener", sequence=3 * t) for t in range(9, 200)]
    rows.extend([rapid(200, "no_listener"), rapid(201, "listener", peer=99, sequence=1000)])
    result = summarize_continuity(rows, 10, 283)
    assert result == {
        "result": "LISTENER_LOST", "samples": 191, "last_listener_ms": 189001,
        "interruption_ms": 190001, "packet_ids": 570, "kernel_drops": 0, "socket_drops": 0,
    }


def test_long_series_requires_bracketing_without_gaps_or_listener_changes():
    rows = [rapid(t, "listener", sequence=t) for t in range(9, 284)]
    assert summarize_continuity(rows, 10, 283)["result"] == "CONTINUOUS"
    assert summarize_continuity(rows[1:], 10, 283)["result"] == "START_UNOBSERVED"
    assert summarize_continuity(rows[:-1], 10, 283)["result"] == "END_UNOBSERVED"
    assert summarize_continuity(rows[:100] + rows[102:], 10, 283)["result"] == "READ_GAP"
    rows[100]["queue"]["peer"] = 9
    assert summarize_continuity(rows, 10, 283)["result"] == "LISTENER_CHANGED"


def test_continuity_command_can_use_collection_epoch(tmp_path, monkeypatch, capsys):
    journal, series = tmp_path / "queue.jsonl", tmp_path / "series.json"
    rows = [rapid(9, "listener", sequence=80), rapid(10, "listener", sequence=91),
            rapid(11, "no_listener")]
    journal.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    series.write_text('{"started_unix": 10, "ended_unix": 12}', encoding="utf-8")
    monkeypatch.setattr(
        sys, "argv", ["selective_tls_queue", str(journal), "--continuity", "--series", str(series)]
    )
    assert main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["result"] == "LISTENER_LOST"
    assert result["interruption_ms"] == 1001
    assert result["packet_ids"] == 11


def test_profile_path_uses_private_bracketing_snapshots_without_exporting_identity():
    rows = [
        snapshot(t, n, state="active", outgoing={"handle": 3, "packets": n, "bytes": n * 100})
        for t, n in [(5, 6), (8, 6), (9, 6), (284, 31)]
    ]
    result = summarize_profile_path(rows, 10, 283)
    assert result == {
        "result": "COUNTERS_OBSERVED",
        "background": {
            "rule_packets": 0, "packet_ids": 0, "kernel_drops": 0,
            "socket_drops": 0, "rule_bytes": 0,
        },
        "series": {
            "rule_packets": 25, "packet_ids": 25, "kernel_drops": 0,
            "socket_drops": 0, "rule_bytes": 2500,
        },
    }
    assert "private" not in json.dumps(result)
    assert summarize_profile_path(rows[:3], 10, 283)["result"] == "SNAPSHOT_INCOMPLETE"
    assert summarize_profile_path(rows, 10, 285)["result"] == "TIMING_UNCONFIRMED"
    rows[-1]["worker_invocation"] = "changed"
    assert summarize_profile_path(rows, 10, 283)["result"] == "IDENTITY_CHANGED"


@pytest.mark.parametrize(("index", "changes", "reason"), [
    (3, {"state": "pending", "outgoing": None}, "outgoing_unavailable"),
    (3, {"state": "pending", "queue": None}, "queue_unavailable"),
    (3, {"state": "pending", "gate": {"marked": False}}, "gate_unmarked"),
    (3, {"outgoing": {"handle": 3, "packets": 31}}, "invalid_rule_bytes"),
    (2, {"state": "pending"}, "expected_active"),
])
def test_profile_path_reports_failed_snapshot_without_host_details(index, changes, reason):
    rows = [
        snapshot(t, n, state="active", outgoing={"handle": 3, "packets": n, "bytes": n * 100})
        for t, n in [(5, 6), (8, 6), (9, 6), (284, 31), (289, 31)]
    ]
    rows[index].update(changes)
    assert summarize_profile_path(rows, 10, 283) == {
        "result": "SNAPSHOT_UNCONFIRMED", "snapshot": index + 1, "reason": reason,
    }


@pytest.mark.parametrize(("changes", "result", "exit_code"), [
    ({}, {"result": "READY"}, 0),
    ({"state": "pending"}, {
        "result": "SNAPSHOT_UNCONFIRMED", "snapshot": 3, "reason": "expected_active",
    }, 1),
    ({"queue_start_unix": 7, "queue_end_unix": 7.125}, {"result": "TIMING_UNCONFIRMED"}, 1),
    ({"worker_invocation": "other"}, {"result": "IDENTITY_CHANGED"}, 1),
])
def test_before_series_cli_checks_the_three_active_snapshots(
    tmp_path, monkeypatch, capsys, changes, result, exit_code,
):
    rows = [snapshot(t, 6, state="active") for t in (5, 8, 9)]
    rows[-1].update(changes)
    journal = tmp_path / "path.jsonl"
    journal.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["selective_tls_queue", str(journal), "--before-series"])
    assert main() == exit_code
    assert json.loads(capsys.readouterr().out) == result


def test_profile_path_keeps_series_counters_when_post_series_route_is_reconciling():
    rows = [
        snapshot(t, n, state="active", outgoing={"handle": 3, "packets": n, "bytes": n * 100})
        for t, n in [(5, 6), (8, 6), (9, 6), (284, 31), (289, 31)]
    ]
    rows[3].update(state="pending", reason="route_reconcile")
    queue = [rapid(t, "listener", sequence=42) for t in range(9, 291)]
    result = summarize_profile_path(rows[:4], 10, 283, queue_rows=queue)
    assert result["result"] == "END_STATE_UNCONFIRMED"
    assert result["series"]["packet_ids"] == 25
    recovered = summarize_profile_path(rows, 10, 283, queue_rows=queue)
    assert recovered["result"] == "COUNTERS_OBSERVED"
    assert recovered["route_reconciled_ms"] == 5000
    assert recovered["series"] == result["series"]

    queue[-2] = rapid(289, "no_listener")
    assert summarize_profile_path(rows, 10, 283, queue_rows=queue) == result
    rows[4]["worker_invocation"] = "new"
    assert summarize_profile_path(rows, 10, 283, queue_rows=queue) == result
    rows[4]["worker_invocation"] = rows[3]["worker_invocation"]
    rows[4]["outgoing"]["packets"] += 1
    assert summarize_profile_path(rows, 10, 283)["result"] == "COUNTERS_CHANGED_AFTER_SERIES"


@pytest.mark.parametrize(("final_read", "expected"), [
    ("listener", "COUNTERS_OBSERVED"),
    ("no_listener", "END_STATE_UNCONFIRMED"),
])
def test_profile_path_cli_reads_followup_and_queue_files(
    tmp_path, monkeypatch, capsys, final_read, expected
):
    profile, queue, series = (
        tmp_path / name for name in ("path.jsonl", "queue.jsonl", "series.json")
    )
    rows = [
        snapshot(t, n, state="active", outgoing={"handle": 3, "packets": n, "bytes": n * 100})
        for t, n in [(5, 6), (8, 6), (9, 6), (284, 31), (289, 31)]
    ]
    rows[3].update(state="pending", reason="route_reconcile")
    readings = [rapid(t, "listener", sequence=42) for t in range(9, 290)]
    readings.append(rapid(290, final_read, sequence=42))
    profile.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    queue.write_text("\n".join(map(json.dumps, readings)), encoding="utf-8")
    series.write_text('{"started_unix": 10, "ended_unix": 283}', encoding="utf-8")
    monkeypatch.setattr(sys, "argv", [
        "selective_tls_queue", str(profile), "--profile-path",
        "--series", str(series), "--queue-journal", str(queue),
    ])
    assert main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["result"] == expected
    assert result["series"]["packet_ids"] == 25
    assert ("route_reconciled_ms" in result) == (expected == "COUNTERS_OBSERVED")


def test_release_bounds_are_relative_to_marker_and_require_repeated_read():
    rows = [rapid(9.95, "listener"), rapid(10, "listener"),
            rapid(10.05, "no_listener"), rapid(10.10, "no_listener")]
    assert summarize_release(rows, 9.75, 12, 10.02) == {
        "release": "OBSERVED", "last_listener_ms": -19,
        "first_empty_ms": 31, "confirmation_ms": 81,
    }


def test_route_observations_separate_in_series_withdrawal_from_post_series_change():
    rows = [
        {"event": "active_with_rule", "observed_unix": 99, "client_rule": True},
        {"event": "route_reconcile", "observed_unix": 110, "client_rule": False},
        {"event": "active_with_rule", "observed_unix": 112, "client_rule": True},
        {"event": "end", "observed_unix": 120, "counts": {}},
    ]
    assert summarize_route_observations(rows, 100, 115) == {
        "result": "ROUTE_RULE_ABSENT_AT_SAMPLE", "samples": 3, "observed_ms": 10000,
    }
    assert summarize_route_observations(rows, 100, 109) == {
        "result": "ROUTE_PRESENT_AT_SAMPLES", "samples": 1,
    }
    assert summarize_route_observations(rows[1:], 100, 115)["result"] == "ROUTE_READ_INCOMPLETE"
    rows[-1]["counts"]["unreadable"] = 1
    assert summarize_route_observations(rows, 100, 115)["result"] == "ROUTE_READ_INCOMPLETE"


def test_route_observations_link_fresh_fallback_to_its_failed_service_probe():
    status = {
        "zapret2": {
            "state": "fallback", "reason": "youtube_cdn_probe_failed",
            "transport_probes": {"cdn": {
                "ok": False, "started_at": 105, "elapsed_ms": 4000, "phase": "tls",
                "kind": "timeout", "error": "private transport details",
            }},
        },
    }
    rows = [
        {"observed_unix": 99, "client_rule": True},
        {"observed_unix": 109, **status_row({}, status, False)},
        {"observed_unix": 111, **status_row({}, status, True)},
        {"event": "end", "observed_unix": 120, "counts": {}},
    ]
    assert "fallback" not in summarize_route_observations(rows, 100, 110)
    assert summarize_route_observations(rows, 100, 115) == {
        "result": "ROUTE_RULE_ABSENT_AT_SAMPLE", "samples": 3, "observed_ms": 9000,
        "fallback": {
            "observed_ms": 11000, "reason": "youtube_cdn_probe_failed",
            "probe_phase": "tls", "probe_kind": "timeout",
            "probe_start_ms": 5000, "probe_end_ms": 9000,
        },
    }


@pytest.mark.parametrize("middle", [
    rapid(10.05, "denied"), rapid(10.05, "listener"), rapid(10.25, "no_listener"),
])
def test_release_does_not_infer_disappearance_across_error_or_gap(middle):
    rows = [rapid(10, "listener"), middle, rapid(10.30, "no_listener")]
    assert summarize_release(rows, 9.75, 12, 10.02) == {"release": "NOT_OBSERVED"}


def test_release_ignores_absence_before_marker():
    rows = [rapid(10, "listener"), rapid(10.05, "no_listener"),
            rapid(10.10, "no_listener"), rapid(10.15, "no_listener")]
    assert summarize_release(rows, 9.75, 12, 10.12) == {"release": "NOT_OBSERVED"}


def test_drain_reports_only_observed_positive_to_zero_transition():
    rows = [rapid(9.98, "listener", depth=9), rapid(10, "listener"),
            rapid(10.05, "listener", depth=4), rapid(10.11, "listener")]
    assert summarize_drain(rows, 10, 10.3) == {
        "drain": "OBSERVED", "samples": 3, "comparable_pairs": 2, "peak_sampled_depth": 4,
        "observed_drains": 1, "max_drain_sample_gap_ms": 60,
    }


@pytest.mark.parametrize("after", [
    rapid(10.05, "no_listener"), rapid(10.05, "denied"),
    rapid(10.05, "listener", peer=8), rapid(10.05, "listener", drops=1),
    rapid(10.25, "listener"),
])
def test_drain_does_not_cross_missing_read_owner_loss_or_gap(after):
    rows = [rapid(10, "listener", depth=4), after]
    assert summarize_drain(rows, 10, 10.4)["drain"] == "NOT_OBSERVED"


def test_idle_queue_is_not_an_observed_drain():
    rows = [rapid(10, "listener"), rapid(10.05, "listener")]
    assert summarize_drain(rows, 10, 10.1) == {
        "drain": "NO_POSITIVE_DEPTH", "samples": 2, "comparable_pairs": 1, "peak_sampled_depth": 0,
    }
