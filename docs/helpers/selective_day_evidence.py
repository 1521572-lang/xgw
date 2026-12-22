"""Audit one private T12 monitor journal offline, for the 60-second sampling plan.

A complete recording can include blocked or fallback states. It proves neither
continuous service between samples nor actual playback. No session is opened.
"""

import argparse
import json
import os
import stat
from collections import Counter
from pathlib import Path

from xgw.desync.client import _MonitorAdmissionError, _require_selective_sample
from xgw.desync.experiment import private_path
from xgw.desync.monitor_budget import MAX_TIME, budget_summary
from xgw.desync.monitor_expiry import cdn_expiry_summary, valid_cdn_deadline
from xgw.desync.monitor_probes import matched_policy, probe_summary
from xgw.desync.monitor_recovery import valid_status_time
from xgw.desync.route_evidence import _unique_object
from xgw.watch.zapret2_control import FRESH_SECONDS, REASONS
from xgw.zapret2 import PROBE_DAY_SECONDS

MAX_BYTES = 16 * 1024 * 1024
MAX_SAMPLES = 6002
INTERVAL = 60
STATES = ("active", "fallback", "blocked", "preparing", "pending", "error")


def _stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _read(path):
    private_path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                or info.st_mode & 0o077 or info.st_size > MAX_BYTES):
            raise ValueError("private_journal_required")
        data = stream.read(MAX_BYTES + 1)
        if (len(data) != info.st_size or _stamp(os.fstat(fd)) != _stamp(info)
                or _stamp(path.lstat()) != _stamp(info)):
            raise ValueError("journal_changed")
    # monitor() flushes one JSON object with its newline. Keep a complete
    # prefix after interruption, never silently count an unfinished sample.
    if not 0 < data.count(b"\n") <= MAX_SAMPLES:
        raise ValueError("journal_length")
    *lines, tail = data.split(b"\n")
    rows = []
    for line in lines:
        row = json.loads(line.decode("utf-8"), object_pairs_hook=_unique_object)
        at = row.get("at") if isinstance(row, dict) else None
        if type(at) not in (int, float) or not 0 < at < MAX_TIME:
            raise ValueError("sample_time")
        rows.append(row)
    return rows, bool(tail)


def _problem(row, initial):
    if "error" in row:
        return "api_error"
    if (row.get("mode") != "selective" or row.get("engine_mode") not in ("off", "auto")
            or row["engine_mode"] != initial.get("engine_mode")):
        return "mode_mismatch"
    if not matched_policy(row, row):
        return "unconfirmed_policy"
    if row["config_key"] != initial.get("config_key"):
        return "different_revision"
    observed = row.get("observed_at")
    if not valid_status_time(observed, row["at"]) or row["at"] - observed > FRESH_SECONDS:
        return "invalid_status_time"
    if row.get("state") not in STATES:
        return "unknown_state"
    if "cdn_expires_at" in row and not valid_cdn_deadline(row["cdn_expires_at"]):
        return "invalid_deadline"
    return None


def _coverage(rows, issues):
    states, fallback = Counter(), Counter()
    transitions = expired_active = 0
    previous = None
    latest = latest_status = 0
    widest = 0
    for row in rows:
        at = row["at"]
        if at <= latest:
            issues["clock_not_increasing"] += 1
            previous = None
            continue
        if latest:
            widest = max(widest, at - latest)
        latest = at
        if problem := _problem(row, rows[0]):
            issues[problem] += 1
            previous = None
            continue
        observed = row["observed_at"]
        if observed < latest_status:
            issues["status_rewound"] += 1
            previous = None
            continue
        latest_status = observed
        if row["state"] == "active" and observed >= row.get("cdn_expires_at", MAX_TIME):
            expired_active += 1
        if previous is not None:
            seconds = at - previous["at"]
            # The general analyzer allows up to 600 s. Here two full periods
            # without a sample cannot establish coverage at the requested cadence.
            if seconds >= 2 * INTERVAL:
                issues["sampling_gap"] += 1
            elif previous["state"] == row["state"]:
                states[row["state"]] += seconds
                if row["state"] == "fallback":
                    reason = row.get("reason")
                    known = (isinstance(reason, str) and reason in REASONS
                             and reason == previous.get("reason"))
                    fallback[reason if known else "unconfirmed"] += seconds
            elif observed <= previous["at"]:
                issues["transition_without_new_status"] += 1
            else:
                transitions += seconds
        previous = row
    span = latest - rows[0]["at"]
    if not PROBE_DAY_SECONDS <= span <= 90_000:
        issues["duration_outside_day_run"] += 1
    return {
        "elapsed_seconds": span, "widest_gap_seconds": widest,
        "state_seconds": dict(states), "transition_seconds": transitions,
        "fallback_seconds_by_reason": dict(fallback),
        "unconfirmed_seconds": max(0, span - sum(states.values()) - transitions),
        "active_samples_after_expiry": expired_active,
    }


def audit(path):
    rows, interrupted = _read(path)
    issues = Counter()
    if interrupted:
        issues["unfinished_line"] += 1
    try:
        _require_selective_sample(rows[0])
    except (_MonitorAdmissionError, KeyError, TypeError, AttributeError):
        issues["start_unconfirmed"] += 1
    coverage = _coverage(rows, issues)
    budget = budget_summary(rows)
    if budget["unavailable_samples"]:
        issues["budget_unavailable"] = budget["unavailable_samples"]
    if not budget["confirmed_utc_rollovers"]:
        issues["utc_rollover_unconfirmed"] += 1
    # A clock reset, policy change, limit change or a rollback of the spent
    # counter must not be hidden by a plausible aggregate for the entire day.
    comparable = sum(day["comparable_intervals"] for day in budget["days"])
    missing = len(rows) - 1 - comparable - budget["confirmed_utc_rollovers"]
    if missing:
        issues["budget_intervals_unconfirmed"] = missing
    return {
        "day_record_complete": not issues, "samples": len(rows), "issues": dict(issues),
        **coverage, "budget": budget, "cdn_expiry": cdn_expiry_summary(rows),
        "observed_probe_attempts": probe_summary(rows),
        "playback_verified": False, "ordinary_vpn_verified": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    try:
        result = audit(parser.parse_args().journal)
    except (OSError, ValueError, TypeError, KeyError, OverflowError, AttributeError,
            RecursionError):
        result = {"day_record_complete": False, "error": "invalid_or_unavailable_journal"}
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0 if result["day_record_complete"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
