"""Summarize queue counters inside an independently observed probe interval."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import pairwise
from pathlib import Path

from docs.helpers.selective_media_evidence import number, read_log

MAX_GAP_SECONDS = 2.5
MAX_QUEUE_GAP_SECONDS = 0.2
READ_STATES = ("listener", "no_listener", "denied", "missing_file", "unavailable", "invalid_row")


def _snapshot(row, start, end):
    left, right = row.get("queue_start_unix"), row.get("queue_end_unix")
    if not (number(left) and number(right) and start <= left <= right <= end):
        return None, "invalid_queue_read_time"
    for field in ("gate", "outgoing", "queue"):
        if not isinstance(row.get(field), dict):
            return None, f"{field}_unavailable"
    gate, rule, queue = (row[key] for key in ("gate", "outgoing", "queue"))
    if gate.get("marked") is not True:
        return None, "gate_unmarked"
    revision, invocation = row.get("revision"), row.get("worker_invocation")
    if not all(isinstance(key, str) and key for key in (revision, invocation)):
        return None, "invalid_identity"
    numeric_identity = (row.get("generation"), rule.get("handle"), queue.get("peer"))
    counters = (rule.get("packets"), *(queue.get(key) for key in (
        "sequence", "kernel_drops", "socket_drops",
    )))
    if not all(type(value) is int and value > 0 for value in numeric_identity):
        return None, "invalid_identity"
    if not all(type(value) is int and value >= 0 for value in counters):
        return None, "invalid_counters"
    identity = (revision, invocation, *numeric_identity)
    return (left, right, identity, counters), None


def _validate_bounds(start, end):
    if not (number(start) and number(end) and 0 < end - start <= 60):
        raise ValueError("invalid_probe_interval")


def summarize(rows, start, end):
    _validate_bounds(start, end)
    snapshots = [_snapshot(row, start, end)[0] for row in rows]
    observed = [row for row in snapshots if row is not None]
    for before, after in pairwise(observed):
        if (before[2] != after[2] or before[1] > after[0] or before[1] >= after[1]
                or any(first > last for first, last in zip(before[3], after[3], strict=True))):
            return {"result": "UNCOMPARABLE"}

    intervals = []
    for before, after in pairwise(snapshots):
        if before is None or after is None:
            continue
        if after[1] - before[0] > MAX_GAP_SECONDS:
            continue
        change = tuple(last - first for first, last in zip(before[3], after[3], strict=True))
        intervals.append((before[1], after[1], change))
    if not intervals:
        return {"result": "NOT_OBSERVED"}

    totals = [sum(values) for values in zip(*(row[2] for row in intervals), strict=True)]
    return {
        "result": "OBSERVED", "intervals": len(intervals),
        "first_sample_ms": round(1000 * (intervals[0][0] - start)),
        "last_sample_ms": round(1000 * (intervals[-1][1] - start)),
        "covered_ms": round(1000 * sum(right - left for left, right, _ in intervals)),
        **dict(zip(("rule_packets", "packet_ids", "kernel_drops", "socket_drops"),
                   totals, strict=True)),
    }


def summarize_presence(rows, start, end):
    _validate_bounds(start, end)
    samples = []
    for row in rows:
        left, right = row.get("queue_start_unix"), row.get("queue_end_unix")
        if not (number(left) and number(right) and start <= left <= right <= end):
            continue
        state = row.get("queue_read_state")
        state = state if state in READ_STATES else "invalid_row"
        queue = row.get("queue") if state == "listener" else None
        fields = ("peer", "sequence", "kernel_drops", "socket_drops")
        values = tuple(queue.get(key) for key in fields) if isinstance(queue, dict) else ()
        if state == "listener" and (
            not values or not all(type(value) is int and value >= 0 for value in values)
            or values[0] == 0
        ):
            state, values = "invalid_row", ()
        samples.append((left, right, state, values))

    states = Counter(row[2] for row in samples)
    outcome = "NOT_OBSERVED"
    if states["listener"]:
        outcome = "LISTENER_OBSERVED"
    elif states["no_listener"] and states["no_listener"] == len(samples):
        outcome = "NO_LISTENER_SAMPLED"
    elif states:
        outcome = "READ_INCOMPLETE"
    result = {"result": outcome, "samples": len(samples), "states": dict(states)}
    if not samples:
        return result
    result["first_sample_ms"] = round((samples[0][0] - start) * 1000)
    result["last_sample_ms"] = round((samples[-1][1] - start) * 1000)
    if any(before[1] > after[0] or before[1] >= after[1] for before, after in pairwise(samples)):
        return {"result": "UNCOMPARABLE", "samples": len(samples), "states": dict(states)}

    deltas = []
    for before, after in pairwise(samples):
        old, new = before[3], after[3]
        if (not old or not new or old[0] != new[0]
                or after[1] - before[1] > MAX_QUEUE_GAP_SECONDS):
            continue
        change = tuple(last - first for first, last in zip(old[1:], new[1:], strict=True))
        if min(change) >= 0:
            deltas.append(change)
    result["counter_intervals"] = len(deltas)
    if deltas:
        totals = map(sum, zip(*deltas, strict=True))
        result.update(zip(("packet_ids", "kernel_drops", "socket_drops"), totals, strict=True))
    return result


def summarize_release(rows, start, end, anchor):
    """Bound the first repeatably observed listener removal after the probe."""
    _validate_bounds(start, end)
    if not number(anchor) or not start <= anchor < end:
        raise ValueError("invalid_release_anchor")
    last_listener = None
    first_empty = None
    latest = start
    for row in rows:
        left, right = row.get("queue_start_unix"), row.get("queue_end_unix")
        if not (number(left) and number(right) and start <= left <= right <= end):
            continue
        if left < latest:
            return {"release": "UNCOMPARABLE"}
        latest = right
        state = row.get("queue_read_state")
        queue = row.get("queue")
        peer = queue.get("peer") if isinstance(queue, dict) else None
        if state == "listener" and type(peer) is int and peer > 0:
            last_listener = right
            first_empty = None
        elif state == "no_listener" and last_listener is not None and left >= anchor:
            if first_empty is not None and 0 < right - first_empty <= MAX_QUEUE_GAP_SECONDS:
                return {
                    "release": "OBSERVED", "last_listener_ms": round(
                        (last_listener - anchor) * 1000),
                    "first_empty_ms": round((first_empty - anchor) * 1000),
                    "confirmation_ms": round((right - anchor) * 1000),
                }
            if not 0 <= right - last_listener <= MAX_QUEUE_GAP_SECONDS:
                last_listener = None
                first_empty = None
                continue
            first_empty = right
        else:
            last_listener = None
            first_empty = None
    return {"release": "NOT_OBSERVED"}


def _depth_sample(row, start, end):
    left, right = row.get("queue_start_unix"), row.get("queue_end_unix")
    queue = row.get("queue")
    if (row.get("queue_read_state") != "listener" or not isinstance(queue, dict)
            or not (number(left) and number(right) and start <= left <= right <= end)):
        return None
    peer, depth, sequence, overflow, netlink = (queue.get(key) for key in (
        "peer", "backlog", "sequence", "kernel_drops", "socket_drops",
    ))
    if (not all(type(value) is int and value >= 0
                for value in (peer, depth, sequence, overflow, netlink)) or peer == 0):
        return None
    return left, right, peer, depth, sequence, overflow, netlink


def summarize_drain(rows, start, end):
    """Observe positive depth reaching zero while the same listener stays bound."""
    _validate_bounds(start, end)
    samples = [_depth_sample(row, start, end) for row in rows]
    valid = [sample for sample in samples if sample is not None]
    if any(first[1] > last[0] or first[1] >= last[1] for first, last in pairwise(valid)):
        return {"drain": "UNCOMPARABLE"}
    result = {"drain": "NOT_OBSERVED", "samples": len(valid), "comparable_pairs": 0}
    if not valid:
        return result
    result["peak_sampled_depth"] = max(sample[3] for sample in valid)
    gaps = []
    for before, after in pairwise(samples):
        if before is None or after is None:
            continue
        if (before[2] != after[2] or after[1] - before[1] > MAX_QUEUE_GAP_SECONDS
                or before[4] > after[4] or before[5:] != after[5:]):
            continue
        result["comparable_pairs"] += 1
        if before[3] > 0 and after[3] == 0:
            gaps.append(round((after[1] - before[1]) * 1000))
    if gaps:
        result.update(drain="OBSERVED", observed_drains=len(gaps),
                      max_drain_sample_gap_ms=max(gaps))
    elif result["comparable_pairs"] and result["peak_sampled_depth"] == 0:
        result["drain"] = "NO_POSITIVE_DEPTH"
    return result


def summarize_continuity(rows, start, end, *, peer=None):
    """Keep the original listener's counter prefix and detect loss during a series."""
    if not (number(start) and number(end) and 0 < end - start <= 300):
        raise ValueError("invalid_series_interval")
    window_start, window_end = start - MAX_GAP_SECONDS, end + MAX_GAP_SECONDS
    before = previous = None
    samples = 0
    result = "START_UNOBSERVED"
    interruption_ms = None

    for row in rows:
        left, right = row.get("queue_start_unix"), row.get("queue_end_unix")
        if not (number(left) and number(right) and window_start <= left <= right <= window_end):
            continue
        current = _depth_sample(row, window_start, window_end)
        if right <= start and (previous is None or previous[1] <= right):
            before = previous = current
            samples = int(current is not None)
            continue
        if previous is None:
            break
        if left < previous[1] or not 0 < right - previous[1] <= MAX_GAP_SECONDS:
            result = "READ_GAP"
        elif current is None:
            result = "LISTENER_LOST" if row.get("queue_read_state") == "no_listener" else "READ_GAP"
        elif current[2] != before[2]:
            result = "LISTENER_CHANGED"
        elif any(new < old for old, new in zip(previous[4:], current[4:], strict=True)):
            result = "COUNTER_RESET"
        else:
            previous = current
            samples += 1
            result = "CONTINUOUS" if right >= end else "END_UNOBSERVED"
            if result == "CONTINUOUS":
                break
            continue
        interruption_ms = round((right - start) * 1000)
        break

    if before is None:
        return {"result": "START_UNOBSERVED", "samples": 0}
    if peer is not None and before[2] != peer:
        return {"result": "LISTENER_CHANGED", "samples": 0}
    if result == "START_UNOBSERVED":
        result = "END_UNOBSERVED"
    summary = {
        "result": result,
        "samples": samples,
        "last_listener_ms": round((previous[1] - start) * 1000),
        "packet_ids": previous[4] - before[4],
        "kernel_drops": previous[5] - before[5],
        "socket_drops": previous[6] - before[6],
    }
    if interruption_ms is not None:
        summary["interruption_ms"] = interruption_ms
    return summary


def _profile_snapshots(rows):
    snapshots = []
    for index, row in enumerate(rows, start=1):
        snapshot, reason = _snapshot(row, -float("inf"), float("inf"))
        if reason is None and index <= 3 and row.get("state") != "active":
            reason = "expected_active"
        if reason is not None:
            return None, {"result": "SNAPSHOT_UNCONFIRMED", "snapshot": index, "reason": reason}
        snapshots.append(snapshot)
    return snapshots, None


def _snapshots_in_order(snapshots):
    return all(before[1] <= after[0] and before[1] < after[1]
               for before, after in pairwise(snapshots))


def summarize_profile_start(rows):
    """Check the background and pre-series snapshots before starting client requests."""
    if len(rows) != 3:
        return {"result": "SNAPSHOT_INCOMPLETE", "snapshots": len(rows)}
    snapshots, rejection = _profile_snapshots(rows)
    if rejection is not None:
        return rejection
    if not _snapshots_in_order(snapshots):
        return {"result": "TIMING_UNCONFIRMED"}
    if len({item[2] for item in snapshots}) != 1:
        return {"result": "IDENTITY_CHANGED"}
    return {"result": "READY"}


def summarize_profile_path(rows, start, end, *, queue_rows=None):
    """Compare four ordered snapshots and optionally verify a return to active."""
    if not (number(start) and number(end) and 0 < end - start <= 290):
        raise ValueError("invalid_series_interval")
    if len(rows) not in (4, 5):
        return {"result": "SNAPSHOT_INCOMPLETE", "snapshots": len(rows)}
    snapshots, rejection = _profile_snapshots(rows[:4])
    if rejection is not None:
        return rejection
    if not snapshots[2][1] <= start < end <= snapshots[3][0] or not _snapshots_in_order(snapshots):
        return {"result": "TIMING_UNCONFIRMED"}
    if len({item[2] for item in snapshots}) != 1:
        return {"result": "IDENTITY_CHANGED"}
    byte_counts = [row["outgoing"].get("bytes") for row in rows[:4]]
    for index, count in enumerate(byte_counts, start=1):
        if type(count) is not int or count < 0:
            return {
                "result": "SNAPSHOT_UNCONFIRMED", "snapshot": index,
                "reason": "invalid_rule_bytes",
            }
    counters = [(*item[3], size) for item, size in zip(snapshots, byte_counts, strict=True)]
    if any(
        any(old > new for old, new in zip(before, after, strict=True))
        for before, after in pairwise(counters)
    ):
        return {"result": "COUNTER_RESET"}
    fields = ("rule_packets", "packet_ids", "kernel_drops", "socket_drops", "rule_bytes")
    result = {"result": "COUNTERS_OBSERVED"}
    for label, earlier, later in (("background", 0, 1), ("series", 2, 3)):
        result[label] = dict(zip(fields, (
            new - old for old, new in zip(counters[earlier], counters[later], strict=True)
        ), strict=True))
    after = rows[3]
    if after.get("state") == "active":
        return result
    result["result"] = "END_STATE_UNCONFIRMED"
    if not (after.get("state") == "pending" and after.get("reason") == "route_reconcile"
            and len(rows) == 5 and rows[4].get("state") == "active"):
        return result
    recovered, _ = _snapshot(rows[4], -float("inf"), float("inf"))
    if (recovered is None or recovered[2] != snapshots[3][2]
            or not snapshots[3][1] <= recovered[0] < recovered[1]):
        return result
    recovered_bytes = rows[4]["outgoing"].get("bytes")
    if type(recovered_bytes) is not int or recovered_bytes < 0:
        return result
    if (*recovered[3], recovered_bytes) != counters[3]:
        result["result"] = "COUNTERS_CHANGED_AFTER_SERIES"
        return result
    confirmed_at = recovered[1]
    if queue_rows is None or confirmed_at - start > 300:
        return result
    continuity = summarize_continuity(queue_rows, start, confirmed_at, peer=snapshots[3][2][-1])
    if continuity["result"] == "CONTINUOUS":
        result.update(
            result="COUNTERS_OBSERVED",
            route_reconciled_ms=round((confirmed_at - snapshots[3][1]) * 1000),
        )
    return result


def summarize_route_observations(rows, start, end):
    """Report observed client-rule withdrawal separately from listener continuity."""
    if not (number(start) and number(end) and 0 < end - start <= 290):
        raise ValueError("invalid_series_interval")
    if not rows or rows[-1].get("event") != "end":
        return {"result": "ROUTE_READ_INCOMPLETE"}
    stamps = [row.get("observed_unix") for row in rows]
    if not all(number(stamp) for stamp in stamps) or any(
        later < earlier for earlier, later in pairwise(stamps)
    ):
        return {"result": "ROUTE_READ_INCOMPLETE"}
    records = rows[:-1]
    initial = next((row for row in reversed(records) if row["observed_unix"] <= start), None)
    if initial is None or stamps[-1] < end or rows[-1].get("counts", {}).get("unreadable", 0):
        return {"result": "ROUTE_READ_INCOMPLETE"}
    observed = [initial, *(row for row in records if start < row["observed_unix"] <= end)]
    if not all(type(row.get("client_rule")) is bool for row in observed):
        return {"result": "ROUTE_READ_INCOMPLETE"}
    result = {"result": "ROUTE_PRESENT_AT_SAMPLES", "samples": len(observed)}
    for row in observed:
        reason = row.get("reason")
        if (row["observed_unix"] < start or row.get("state") != "fallback"
                or row.get("status_is_newer") is not True or row["client_rule"]
                or reason not in ("youtube_page_probe_failed", "youtube_cdn_probe_failed")):
            continue
        fallback = {
            "observed_ms": round((row["observed_unix"] - start) * 1000),
            "reason": reason,
        }
        probe = row.get("failed_probe")
        if isinstance(probe, dict):
            phase, kind = probe.get("phase"), probe.get("kind")
            if phase in ("connect", "tls", "request", "headers", "body"):
                fallback["probe_phase"] = phase
            if kind in ("timeout", "stall", "reset", "range", "http", "connect",
                        "proxy", "tls", "truncated", "io", "cancelled"):
                fallback["probe_kind"] = kind
            began, spent = probe.get("started_at"), probe.get("elapsed_ms")
            if (number(began) and number(spent) and spent >= 0
                    and began + spent / 1000 <= row["observed_unix"]):
                fallback["probe_start_ms"] = round((began - start) * 1000)
                fallback["probe_end_ms"] = round((began - start) * 1000 + spent)
        result["fallback"] = fallback
        break
    for row in observed:
        if not row["client_rule"]:
            return {
                **result,
                "result": "ROUTE_RULE_ABSENT_AT_SAMPLE",
                "observed_ms": round((row["observed_unix"] - start) * 1000),
            }
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("--start", type=float)
    parser.add_argument("--end", type=float)
    parser.add_argument("--anchor", type=float)
    parser.add_argument("--series", type=Path, help="use the client collection's time bounds")
    parser.add_argument("--queue-journal", type=Path,
                        help="include listener readings through a profile-path follow-up snapshot")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--presence", action="store_true")
    modes.add_argument("--release", action="store_true")
    modes.add_argument("--drain", action="store_true")
    modes.add_argument("--continuity", action="store_true")
    modes.add_argument("--profile-path", action="store_true")
    modes.add_argument("--before-series", action="store_true",
                       help="verify three active bracketing snapshots before the series")
    modes.add_argument("--route-observations", action="store_true")
    args = parser.parse_args()
    if args.queue_journal is not None and not args.profile_path:
        parser.error("--queue-journal requires --profile-path")
    if args.before_series:
        if any(value is not None for value in (args.start, args.end, args.series, args.anchor)):
            parser.error("--before-series uses only the snapshot journal")
    elif args.series is not None:
        series_mode = args.continuity or args.profile_path or args.route_observations
        if not series_mode or (args.start, args.end) != (None, None):
            parser.error("--series requires a series analysis mode and replaces --start and --end")
    elif args.start is None or args.end is None:
        parser.error("--start and --end are required without --series")
    try:
        rows = read_log(args.journal)
        if args.before_series:
            result = summarize_profile_start(rows)
        elif args.release:
            result = summarize_release(rows, args.start, args.end, args.anchor)
        elif args.drain:
            result = summarize_drain(rows, args.start, args.end)
        elif args.continuity or args.profile_path or args.route_observations:
            start, end = args.start, args.end
            if args.series is not None:
                collection = json.loads(args.series.read_text(encoding="utf-8"))
                start, end = collection["started_unix"], collection["ended_unix"]
            if args.profile_path:
                queue_rows = read_log(args.queue_journal) if args.queue_journal else None
                result = summarize_profile_path(rows, start, end, queue_rows=queue_rows)
            elif args.continuity:
                result = summarize_continuity(rows, start, end)
            else:
                result = summarize_route_observations(rows, start, end)
        else:
            analyze = summarize_presence if args.presence else summarize
            result = analyze(rows, args.start, args.end)
    except (OSError, ValueError, RecursionError, KeyError, TypeError):
        print('{"result": "INVALID_INPUT"}')
        return 2
    print(json.dumps(result, sort_keys=True))
    return int(args.before_series and result["result"] != "READY")


if __name__ == "__main__":
    raise SystemExit(main())
