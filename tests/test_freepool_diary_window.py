import json
from datetime import datetime, timedelta, timezone

import pytest

from xgw.freepool import diary_window, stats

FIRST = datetime(2026, 11, 28, 23, 50, tzinfo=timezone(timedelta(hours=3)))


def sample(elapsed, today, *, state="ready", previous=None, shift=0):
    local = FIRST + timedelta(seconds=elapsed)
    days = []
    if previous is not None:
        days.append({"day": (local.date() - timedelta(days=1)).isoformat(),
                     **dict.fromkeys(stats.TRAFFIC_FIELDS, 0), **previous})
    days.append({"day": local.date().isoformat(), **dict.fromkeys(stats.TRAFFIC_FIELDS, 0),
                 **today})
    return {"elapsed_s": elapsed, "routing": {"state": state},
            "snapshot": {"schema": 1, "observed_at_unix": local.timestamp() + shift,
                         "days": days}}


def test_complete_window_sums_local_days_and_excludes_unknown_fields():
    first = {"pool_down": 10**16, "active_s": 10, "speed_s": 70, "speed_dt": 10}
    closed = {"pool_down": 10**16 + 3, "active_s": 610, "closed_s": 5,
              "speed_s": 70, "speed_dt": 10, "switch_dead": 1}
    rows = [sample(0, first)]
    for elapsed in range(900, 86_401, 900):
        live = elapsed - 600
        rows.append(sample(elapsed, {"pool_down": live, "active_s": live, "speed_s": 8 * live,
                                     "speed_dt": live, "private_tag": "secret"},
                           previous=closed))
    report = diary_window.summarize(rows)
    assert report["coverage"] == "complete"
    assert report["samples"] == 97 and report["max_gap_s"] == 900
    assert report["diary"]["totals"]["pool_down"] == 85_803
    assert report["diary"]["totals"]["active_s"] == 86_400
    assert report["diary"]["totals"]["switch_dead"] == 1
    assert report["diary"]["average_lead_mbps"] == 8
    assert [row["closed_s"] for row in report["diary"]["days"] if "closed_s" in row] == [5]
    assert "private" not in json.dumps(report) and "secret" not in json.dumps(report)


def test_cli_sums_large_traffic_integers_across_midnight(tmp_path, capsys):
    opening = 2**63 + 12
    rows = [sample(0, {"pool_down": opening}), sample(300, {"pool_down": opening + 3})]
    for elapsed in range(900, 86_401, 900):
        rows.append(
            sample(elapsed, {"pool_down": opening + 1}, previous={"pool_down": opening + 5})
        )
    path = tmp_path / "samples.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")

    assert diary_window.main([str(path)]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["coverage"] == "complete" and report["issues"] == []
    assert [row["pool_down"] for row in report["diary"]["days"]] == [5, opening + 1]
    total = report["diary"]["totals"]["pool_down"]
    assert type(total) is int and total == 2**63 + 18


@pytest.mark.parametrize("counters", [
    {"pool_down": True}, {"pool_down": -1}, {"pool_down": 1.5},
    {"active_s": 2**63}, {"speed_dt": float("inf")},
])
def test_window_still_rejects_invalid_counters(counters):
    with pytest.raises(ValueError, match="invalid_counters"):
        diary_window.summarize([sample(0, counters)])


@pytest.mark.parametrize(("initial_speed", "partial_speed"), [
    ({}, {"speed_dt": 20}),
    ({"speed_s": 70, "speed_dt": 10}, {"speed_dt": 20}),
    ({"speed_s": 70, "speed_dt": 10}, {"speed_s": 140}),
    ({}, {"speed_s": 140, "speed_dt": 0}),
], ids=["no-baseline", "missing-weighted-sum", "missing-duration", "zero-duration"])
def test_window_keeps_traffic_and_time_when_speed_is_incomplete(initial_speed, partial_speed):
    rows = [
        sample(0, {"pool_down": 100, "active_s": 10, **initial_speed}),
        sample(300, {"pool_down": 110, "active_s": 15, **partial_speed}),
        sample(500, {"pool_down": 120, "active_s": 20, "speed_s": 210, "speed_dt": 30}),
    ]
    report = diary_window.summarize(rows)
    assert report["issues"] == ["short_window"]
    diary = report["diary"]
    assert diary["totals"] == {
        **dict.fromkeys(stats.TRAFFIC_FIELDS, 0), "pool_down": 20, "active_s": 10,
    }
    assert diary["average_lead_mbps"] is None


@pytest.mark.parametrize(("speed_s", "speed_dt", "expected"), [(0, 10, 0), (10**18, 1e-310, None)],
                         ids=["measured-zero", "unrepresentable-average"])
def test_window_checks_the_speed_average(speed_s, speed_dt, expected):
    rows = [sample(0, {}), sample(300, {"speed_s": speed_s, "speed_dt": speed_dt, "pool_down": 5})]
    report = diary_window.summarize(rows)
    assert report["diary"]["totals"]["pool_down"] == 5
    assert report["diary"]["average_lead_mbps"] == expected
    assert json.dumps(report, allow_nan=False)


def test_intermediate_counter_reset_is_detected_even_if_final_exceeds_start():
    rows = [sample(0, {"pool_down": 500}), sample(300, {"pool_down": 40}),
            sample(500, {"pool_down": 800})]
    summary = diary_window.summarize(rows)
    assert summary["coverage"] == "incomplete"
    assert summary["diary"] is None and "counter_decreased" in summary["issues"]


def test_reports_missing_stale_and_time_gaps_independently():
    rows = [sample(0, {}),
            {"elapsed_s": 900, "routing": {"state": "status_stale"}, "snapshot": None},
            sample(2100, {}, previous={})]
    report = diary_window.summarize(rows)
    assert report["max_gap_s"] == 1200 and report["missing_snapshots"] == 1
    assert set(report["issues"]) == {
        "short_window", "sample_gap", "missing_snapshot", "routing_status_unavailable",
    }
    assert report["diary"] is not None


def test_route_transition_requires_adjacent_fresh_samples():
    rows = [
        sample(0, {}), sample(900, {}, previous={}, state="status_stale"),
        sample(1800, {}, previous={}, state="not_ready"), sample(2900, {}, previous={}),
    ]
    report = diary_window.summarize(rows)
    assert report["routing_reasons"] == {"unspecified": 4}
    assert report["routing_transitions"] == {"ready_to_not_ready": 0, "not_ready_to_ready": 0}


@pytest.mark.parametrize(("second", "issue"), [
    (sample(900, {}, previous={}, shift=120), "clock_changed"),
    (sample(900, {}), "days_unaligned"),
])
def test_does_not_combine_incomparable_snapshots(second, issue):
    report = diary_window.summarize([sample(0, {}), second])
    assert report["diary"] is None and issue in report["issues"]


def test_cli_returns_partial_or_invalid_without_emitting_input(tmp_path, capsys):
    path = tmp_path / "samples.jsonl"
    path.write_text(json.dumps(sample(0, {})) + "\n", encoding="utf-8")
    assert diary_window.main([str(path)]) == 1
    assert json.loads(capsys.readouterr().out)["issues"] == [
        "short_window", "too_few_snapshots",
    ]
    path.write_text("private_raw_data\n", encoding="utf-8")
    assert diary_window.main([str(path)]) == 2
    assert json.loads(capsys.readouterr().out) == {
        "schema": 1, "coverage": "invalid", "issues": ["invalid_input"],
    }
