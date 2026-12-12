"""Summarize saved M3 diary snapshots and check observation coverage."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import date
from itertools import pairwise
from pathlib import Path

from .stats import DIARY_FIELDS, ROUTE_REASONS, TRAFFIC_FIELDS, average_speed

MAX_BYTES = 1024 * 1024
DAY_SECONDS = 86_400
MAX_GAP = 960
MAX_CLOCK_DRIFT = 30  # A snapshot completes after the collector records its elapsed time.
ROUTING_STATES = ("ready", "not_ready", "status_stale", "status_unavailable")
SPEED_FIELDS = frozenset(("speed_s", "speed_dt"))


def _number(value):
    return type(value) in (int, float) and 0 <= value <= 2**63 - 1


def _snapshot(value: dict) -> tuple[float, dict[str, dict]]:
    when = value.get("observed_at_unix")
    if (type(value.get("schema")) is not int or value["schema"] != 1
            or not _number(when) or when <= 0):
        raise ValueError("invalid_snapshot")
    rows = value["days"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 30:
        raise ValueError("invalid_dates")
    days = {}
    previous = None
    for row in rows:
        day = date.fromisoformat(row["day"])
        if day.isoformat() != row["day"] or (previous and (day - previous).days != 1):
            raise ValueError("invalid_dates")
        if any(type(row.get(key)) is not int or row[key] < 0 for key in TRAFFIC_FIELDS):
            raise ValueError("invalid_counters")
        counts = {key: row[key] for key in DIARY_FIELDS if key in row}
        if not all(_number(value) for value in counts.values()):
            raise ValueError("invalid_counters")
        counts.update((key, row[key]) for key in TRAFFIC_FIELDS)
        days[day.isoformat()] = counts
        previous = day
    return when, days


def _has_complete_speed(row: dict) -> bool:
    weighted_sum = row.get("speed_s")
    elapsed = row.get("speed_dt")
    if weighted_sum is None or elapsed is None:
        return weighted_sum is None and elapsed is None
    return elapsed > 0 or weighted_sum == 0


def _accumulate(previous: dict, current: dict, first_day: str, totals: dict) -> bool:
    """Accumulate deltas and report whether every speed pair was complete."""
    before_day, after_day = next(reversed(previous)), next(reversed(current))
    if after_day < before_day or first_day not in current:
        raise ValueError("days_unaligned")
    speed_complete = True
    for day, row in current.items():
        if day < first_day:
            continue
        if day not in previous and day <= before_day:
            raise ValueError("days_unaligned")
        old = previous.get(day, {})
        counter = totals.setdefault(day, Counter())
        fields = old.keys() | row.keys()
        if not (_has_complete_speed(old) and _has_complete_speed(row)):
            speed_complete = False
            fields -= SPEED_FIELDS
        for key in fields:
            change = row.get(key, 0) - old.get(key, 0)
            if change < 0:
                raise ValueError("counter_decreased")
            counter[key] += change
    return speed_complete


def summarize(rows: list[dict]) -> dict:
    elapsed, routing, totals = [], Counter(), {}
    reasons, last_state = Counter(), None
    transitions = {"ready_to_not_ready": 0, "not_ready_to_ready": 0}
    good, last = 0, None
    first_day = ""
    diary_issue = None
    speed_complete = True
    for row in rows:
        seconds, route = row["elapsed_s"], row["routing"]
        state = route["state"]
        if not _number(seconds) or (elapsed and seconds <= elapsed[-1]):
            raise ValueError("sample_order")
        if state not in ROUTING_STATES:
            raise ValueError("invalid_routing_state")
        transition = f"{last_state}_to_{state}"
        if elapsed and seconds - elapsed[-1] <= MAX_GAP and transition in transitions:
            transitions[transition] += 1
        last_state = state
        elapsed.append(seconds)
        routing[state] += 1
        reason = route.get("reason")
        reasons[reason if reason in ROUTE_REASONS else "unspecified"] += 1
        if row["snapshot"] is None:
            continue
        observed, days = _snapshot(row["snapshot"])
        good += 1
        if last is None:
            first_day = next(reversed(days))
        elif diary_issue is None:
            old_seconds, old_observed, old_days = last
            drift = (observed - old_observed) - (seconds - old_seconds)
            if observed <= old_observed or abs(drift) > MAX_CLOCK_DRIFT:
                diary_issue = "clock_changed"
            else:
                try:
                    if not _accumulate(old_days, days, first_day, totals):
                        speed_complete = False
                except ValueError as exc:
                    diary_issue = str(exc)
        last = seconds, observed, days
    if not elapsed:
        raise ValueError("empty_window")

    gap = max((end - start for start, end in pairwise(elapsed)), default=0)
    issues = []
    if elapsed[0] > 1 or elapsed[-1] < DAY_SECONDS:
        issues.append("short_window")
    if gap > MAX_GAP:
        issues.append("sample_gap")
    missing = len(rows) - good
    if missing:
        issues.append("missing_snapshot")
    if routing["status_stale"] or routing["status_unavailable"]:
        issues.append("routing_status_unavailable")
    if good < 2:
        diary_issue = "too_few_snapshots"
    if diary_issue:
        issues.append(diary_issue)

    diary = None
    if not diary_issue:
        combined: Counter = Counter()
        for counts in totals.values():
            combined.update(counts)
        speed = average_speed(combined) if speed_complete else None
        diary = {
            "days": [{"day": day, **{key: round(value, 2) for key, value in counts.items()}}
                     for day, counts in sorted(totals.items())],
            "totals": {key: round(value, 2) for key, value in combined.items()},
            "average_lead_mbps": round(speed, 2) if speed is not None else None,
        }
    return {"schema": 1, "samples": len(rows), "missing_snapshots": missing,
            "start_elapsed_s": elapsed[0], "end_elapsed_s": elapsed[-1], "max_gap_s": gap,
            "routing_states": dict(routing), "routing_reasons": dict(reasons),
            "routing_transitions": transitions, "coverage": "incomplete" if issues else "complete",
            "issues": issues, "diary": diary}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path, help="the private M3 collector JSONL")
    args = parser.parse_args(argv)
    try:
        with args.samples.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("window_too_large")
        report = summarize([json.loads(line) for line in raw.splitlines()])
    except (OSError, AttributeError, KeyError, TypeError, ValueError, RecursionError):
        print(json.dumps({"schema": 1, "coverage": "invalid", "issues": ["invalid_input"]}))
        return 2
    print(json.dumps(report, allow_nan=False, sort_keys=True))
    return 0 if report["coverage"] == "complete" else 1


if __name__ == "__main__":
    sys.exit(main())
