"""Summarize queue counters inside an independently observed probe interval."""
from __future__ import annotations

import argparse
import json
from itertools import pairwise
from pathlib import Path

from docs.helpers.selective_media_evidence import number, read_log

MAX_GAP_SECONDS = 2.5


def _snapshot(row, start, end):
    left, right = row.get("queue_start_unix"), row.get("queue_end_unix")
    if not (number(left) and number(right) and start <= left <= right <= end):
        return None
    gate, rule, queue = (row.get(key) for key in ("gate", "outgoing", "queue"))
    if not all(isinstance(item, dict) for item in (gate, rule, queue)):
        return None
    if gate.get("marked") is not True:
        return None
    revision, invocation = row.get("revision"), row.get("worker_invocation")
    if not all(isinstance(key, str) and key for key in (revision, invocation)):
        return None
    numeric_identity = (row.get("generation"), rule.get("handle"), queue.get("peer"))
    counters = (rule.get("packets"), *(queue.get(key) for key in (
        "sequence", "kernel_drops", "socket_drops",
    )))
    if not all(type(value) is int and value > 0 for value in numeric_identity):
        return None
    if not all(type(value) is int and value >= 0 for value in counters):
        return None
    identity = (revision, invocation, *numeric_identity)
    return left, right, identity, counters


def summarize(rows, start, end):
    if not (number(start) and number(end) and 0 < end - start <= 60):
        raise ValueError("invalid_probe_interval")
    snapshots = [_snapshot(row, start, end) for row in rows]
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("--start", required=True, type=float)
    parser.add_argument("--end", required=True, type=float)
    args = parser.parse_args()
    try:
        result = summarize(read_log(args.journal), args.start, args.end)
    except (OSError, ValueError, RecursionError):
        print('{"result": "INVALID_INPUT"}')
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
