"""Attribute an applied Xray config to a write logged by xgw.service."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from itertools import pairwise
from pathlib import Path
from uuid import UUID

from docs.helpers.selective_https_latency import TARGETS
from docs.helpers.selective_media_evidence import MAX_LOG_ROWS, number, read_log, read_rows
from docs.helpers.selective_tls_queue import summarize_continuity, summarize_route_observations
from xgw.apply.applier import WRITE_FINGERPRINT_LENGTH, ApplySource
from xgw.desync import route_evidence

RECORD = re.compile(
    r"(?:^|\s)xgw\.apply: xray_config_write source=([a-z0-9_]+) method=(api|restart|rollback)"
    rf" fingerprint=([0-9a-f]{{{WRITE_FINGERPRINT_LENGTH}}}) mono_ns=([0-9]{{1,20}})$"
)
SOURCES = frozenset(source.value for source in ApplySource)
MAX_LOG_DELAY_NS = 100_000_000
ATTRIBUTED_CHANGES = {"attributed", "attributed_late_log"}


def is_service_record(entry, boot):
    return (entry.get("_BOOT_ID"), entry.get("_SYSTEMD_UNIT"), entry.get("_UID")) == (
        boot, "xgw.service", "0",
    )


def write_records(journal, boot):
    records = set()
    for entry in journal:
        if not is_service_record(entry, boot):
            continue
        message = entry.get("MESSAGE")
        match = RECORD.search(message) if isinstance(message, str) else None
        if match and match[1] in SOURCES:
            records.add((int(match[4]), match[1], match[2], match[3]))
    return records


def analyze(before, after, journal):
    if len(journal) >= MAX_LOG_ROWS:
        return {"state": "inconclusive", "reason": "journal_limit"}
    start, end = before["monotonic_ns"], after["monotonic_ns"]
    boot = UUID(before["xray_epoch"].split(":", 1)[0]).hex
    if not 0 < start < end or boot != UUID(after["xray_epoch"].split(":", 1)[0]).hex:
        return {"state": "inconclusive", "reason": "snapshot_window"}

    records = {row for row in write_records(journal, boot) if start < row[0] <= end}
    same_bytes = before["config_sha256"] == after["config_sha256"]
    result = {
        "state": "none_observed" if same_bytes and not records else "unattributed",
        "same_config_at_boundaries": same_bytes,
        "writes": len(records),
        "by_source": dict(Counter(source for _, source, _, _ in sorted(records))),
    }
    if not records:
        return result
    most_recent = max(at for at, _, _, _ in records)
    latest = [row for row in records if row[0] == most_recent]
    fingerprint = after["config_sha256"][:WRITE_FINGERPRINT_LENGTH]
    if len(latest) == 1 and latest[0][3] == fingerprint:
        at, source, method, _ = latest[0]
        result.update(state="attributed", final_write={
            "source": source, "method": method, "offset_seconds": round((at - start) / 1e9, 3),
        })
    return result


def service_record_times(journal, boot):
    for entry in journal:
        stamp = entry.get("__MONOTONIC_TIMESTAMP")
        # Journal JSON reports microseconds, while the samples use nanoseconds.
        if (is_service_record(entry, boot) and isinstance(stamp, str)
                and re.fullmatch(r"[0-9]{1,20}", stamp)):
            yield int(stamp) * 1000


def match_late_log(records, current, following):
    """Match the post-write log when two reads saw the same applied config."""
    observed_ns, fingerprint = current["observed_mono_ns"], current["fingerprint"]
    following_ns = following.get("observed_mono_ns")
    if (type(following_ns) is not int or following.get("fingerprint") != fingerprint
            or following.get("client_rule") is not current["client_rule"]):
        return None
    # Another write before the next read breaks the link to the observed file.
    candidates = [record for record in records if observed_ns < record[0] <= following_ns]
    if len(candidates) != 1:
        return None
    written, _, _, key = candidates[0]
    if written < following_ns and written - observed_ns <= MAX_LOG_DELAY_NS and key == fingerprint:
        return candidates[0]
    return None


def analyze_rule_changes(observations, journal, boot, *, service_journal=False):
    if len(journal) >= MAX_LOG_ROWS:
        return {"state": "inconclusive", "reason": "journal_limit"}
    if (len(observations) < 2 or observations[-1].get("event") != "end"
            or observations[-1].get("counts", {}).get("unreadable", 0)):
        return {"state": "inconclusive", "reason": "observation_incomplete"}
    rows = observations[:-1]
    boot = UUID(boot).hex
    records = write_records(journal, boot)
    changes = []
    previous_ns = 0
    previous = None
    start = rows[0].get("observed_mono_ns")
    for index, row in enumerate(rows):
        at, present = row["observed_mono_ns"], row["client_rule"]
        fingerprint = row["fingerprint"]
        if (type(at) is not int or at <= previous_ns or type(present) is not bool
                or not re.fullmatch(rf"[0-9a-f]{{{WRITE_FINGERPRINT_LENGTH}}}", fingerprint)):
            return {"state": "inconclusive", "reason": "invalid_observation"}
        if previous is not None and present != previous:
            event = {
                "rule": "restored" if present else "removed",
                "previous_ms": round((previous_ns - start) / 1e6),
                "observed_ms": round((at - start) / 1e6),
                "state": "unattributed",
            }
            eligible = [record for record in records if previous_ns < record[0] <= at]
            most_recent = max((record[0] for record in eligible), default=None)
            matches = [record for record in eligible if record[0] == most_recent]
            if len(matches) > 1:
                event["state"] = "ambiguous"
            elif matches and matches[0][3] == fingerprint:
                written, source, method, _ = matches[0]
                event.update(state="attributed", source=source, method=method,
                             written_ms=round((written - start) / 1e6))
            elif service_journal and not eligible and index + 1 < len(rows):
                late = match_late_log(records, row, rows[index + 1])
                if late is not None:
                    logged, source, method, _ = late
                    event.update(state="attributed_late_log", source=source, method=method,
                                 logged_ms=round((logged - start) / 1e6),
                                 log_delay_ms=round((logged - at) / 1e6))
            changes.append(event)
        previous, previous_ns = present, at
    result = {"state": "observed" if changes else "no_rule_changes", "changes": changes}
    if service_journal:
        service_rows = sum(start <= at <= previous_ns for at in service_record_times(journal, boot))
        if not service_rows:
            return {"state": "inconclusive", "reason": "journal_coverage_unverified"}
        result["service_rows"] = service_rows
        result["writes"] = sum(start < at <= previous_ns for at, *_ in records)
    return result


def series_exposure(changes, observations, series):
    """Measure paired withdrawals and count unresolved events by possible series overlap."""
    start, end = series["started_unix"], series["ended_unix"]
    first, last = observations[0], observations[-2]
    origin, last_sample, observed_end = (
        first.get("observed_unix"), last.get("observed_unix"),
        observations[-1].get("observed_unix"),
    )
    if not all(number(value) for value in (start, end, origin, last_sample, observed_end)):
        return {"state": "inconclusive", "reason": "series_alignment"}
    sample_span = (last["observed_mono_ns"] - first["observed_mono_ns"]) / 1e9
    if (not origin <= start < end <= observed_end or end - start > 290
            or abs(last_sample - origin - sample_span) > 0.1):
        return {"state": "inconclusive", "reason": "series_alignment"}

    left = round((start - origin) * 1000)
    right = round((end - origin) * 1000)
    boundaries = {"withdrawal": [], "restoration": []}
    for change in changes:
        if change["state"] == "attributed" and left < change["written_ms"] < right:
            name = "withdrawal" if change["rule"] == "removed" else "restoration"
            boundaries[name].append(change["written_ms"] - left)
    intervals = []
    untimed_intervals = []
    bounded_intervals = []
    bounded_min_ms = 0
    bounded_max_ms = 0
    unpaired = 0
    unpaired_outside = 0
    for removal, following in pairwise([*changes, None]):
        if removal["rule"] != "removed":
            continue
        restoration = following if following and following["rule"] == "restored" else None
        if (restoration is None or removal["state"] not in ATTRIBUTED_CHANGES
                or restoration["state"] not in ATTRIBUTED_CHANGES):
            earliest_removal, _ = route_change_bounds(removal)
            latest_restoration = route_change_bounds(restoration)[1] if restoration else None
            if (earliest_removal >= right
                    or (latest_restoration is not None and latest_restoration <= left)):
                unpaired_outside += 1
            else:
                unpaired += 1
                if following is None:
                    untimed_intervals.append({
                        "start_ms": max(left, earliest_removal) - left, "end_ms": right - left,
                    })
            continue
        if removal["state"] == restoration["state"] == "attributed":
            beginning = max(left, removal["written_ms"])
            ending = min(right, restoration["written_ms"])
            if beginning < ending:
                intervals.append({"start_ms": beginning - left, "end_ms": ending - left})
        else:
            beginning = max(left, removal["previous_ms"])
            ending = min(right, restoration["observed_ms"])
            if beginning < ending:
                untimed_intervals.append({"start_ms": beginning - left, "end_ms": ending - left})
            withdrawal_min, withdrawal_max = route_change_bounds(removal)
            restoration_min, restoration_max = route_change_bounds(restoration)
            possible_start = max(left, withdrawal_min) - left
            possible_end = min(right, restoration_max) - left
            if possible_start < possible_end:
                guaranteed_start = max(left, withdrawal_max) - left
                guaranteed_end = min(right, restoration_min) - left
                guaranteed_duration = max(0, guaranteed_end - guaranteed_start)
                bounded_min_ms += guaranteed_duration
                bounded_max_ms += possible_end - possible_start
                bounded_intervals.append({
                    "possible": [possible_start, possible_end],
                    "guaranteed": (
                        [guaranteed_start, guaranteed_end] if guaranteed_duration else None
                    ),
                })
    exact_ms = sum(row["end_ms"] - row["start_ms"] for row in intervals)
    return {
        "state": "observed",
        "series_ms": right - left,
        "attributed_absence_ms": exact_ms,
        "attributed_intervals": intervals,
        **({"paired_absence_bounds_ms": {
            "min": exact_ms + bounded_min_ms, "max": exact_ms + bounded_max_ms,
        }, "bounded_intervals": bounded_intervals} if bounded_intervals else {}),
        **({"untimed_intervals": untimed_intervals} if untimed_intervals else {}),
        "attributed_boundaries": boundaries,
        "unpaired_removals": unpaired,
        **({"unpaired_removals_outside_series": unpaired_outside} if unpaired_outside else {}),
        "absent_at_first_read": not first["client_rule"],
    }


def route_change_bounds(change):
    if change["state"] == "attributed":
        time_ms = change["written_ms"]
        return time_ms, time_ms
    return change["previous_ms"], change["observed_ms"]


def recovery_phases(changes, observations, series, exposure):
    """Match fresh controller states to measured or bracketed route restorations."""
    if exposure["state"] != "observed":
        return {"state": "inconclusive", "reason": "series_alignment"}
    first = observations[0]
    origin = first["observed_mono_ns"]
    wall_origin = first["observed_unix"]
    left = round((series["started_unix"] - wall_origin) * 1000)
    right = left + exposure["series_ms"]
    # Align the series start once. Use monotonic offsets for rule reads and the observer end.
    last_read_ns = observations[-2]["observed_mono_ns"]
    last_read = round((last_read_ns - origin) / 1e6)
    observer_end_ns = observations[-1].get("observed_mono_ns")
    fresh = [
        (round((row["observed_mono_ns"] - origin) / 1e6), row)
        for row in observations[:-1] if row.get("status_is_newer") is True
    ]
    transitional = {
        ("pending", "route_reconcile"): "route_reconcile_ms",
        ("preparing", "probe_inbound"): "probe_inbound_ms",
        ("preparing", "nfqueue"): "nfqueue_ms",
    }
    pairs = []
    pairs_with_bounds = []
    post_series_pairs = []
    for index, (removal, restoration) in enumerate(pairwise(changes)):
        if (removal["rule"] != "removed" or restoration["rule"] != "restored"
                or removal["state"] not in ATTRIBUTED_CHANGES
                or restoration["state"] not in ATTRIBUTED_CHANGES):
            continue
        withdrawal_min, withdrawal_max = route_change_bounds(removal)
        restoration_min, restoration_max = route_change_bounds(restoration)
        if (not withdrawal_min <= withdrawal_max <= restoration_min <= restoration_max <= last_read
                or restoration_max <= left):
            continue
        wholly_post_series = withdrawal_min >= right
        upper = changes[index + 2]["previous_ms"] if index + 2 < len(changes) else last_read
        phases = {}
        probe_times = {}
        retained_probes = {}
        before = {}
        for observed, row in fresh:
            if observed < withdrawal_min:
                wall = row.get("observed_unix")
                aligned = number(wall) and abs(wall - wall_origin - observed / 1000) <= 0.1
                before = row if aligned else {}
                continue
            if observed > upper:
                break
            if observed < withdrawal_max:
                continue
            state = (row.get("state"), row.get("reason"))
            if observed <= restoration_max and not row["client_rule"] and state in transitional:
                phases.setdefault(transitional[state], observed - left)
            if observed >= restoration_max and row["client_rule"] and state[0] == "active":
                phases["active_ms"] = observed - left
                wall = row.get("observed_unix")
                if number(wall) and abs(wall - wall_origin - observed / 1000) <= 0.1:
                    probe_times = recovery_probe_times(
                        row, observed, left, withdrawal_max, restoration_min,
                    )
                    retained_probes = retained_probe_times(
                        before, row, observed, left, withdrawal_min,
                    )
                break
        detail = {"phases": phases, "service_probes": probe_times}
        if retained_probes:
            detail["retained_probes"] = retained_probes
        if (removal["state"] == restoration["state"] == "attributed"
                and left <= withdrawal_max < restoration_min <= right):
            pairs.append({"withdrawal_ms": withdrawal_max - left,
                          "restoration_ms": restoration_min - left, **detail})
            continue
        if wholly_post_series or restoration_min > right:
            placement = "after_series"
        elif restoration_max <= right:
            placement = "within_series"
        else:
            placement = "straddles_series_end"
        bounded_pair = {
            "withdrawal_bounds_ms": [withdrawal_min - left, withdrawal_max - left],
            "restoration_bounds_ms": [restoration_min - left, restoration_max - left],
            "restoration_window": placement, **detail,
        }
        if placement == "after_series":
            bounded_pair["last_rule_sample_ms"] = last_read - left
            if type(observer_end_ns) is int and observer_end_ns >= last_read_ns:
                bounded_pair["observer_end_ms"] = round((observer_end_ns - origin) / 1e6) - left
        if wholly_post_series:
            bounded_pair["withdrawal_window"] = "after_series"
            post_series_pairs.append(bounded_pair)
            continue
        if withdrawal_min < left:
            bounded_pair["withdrawal_window"] = (
                "before_series" if withdrawal_max < left else "straddles_series_start"
            )
        elif withdrawal_max > right:
            bounded_pair["withdrawal_window"] = "straddles_series_end"
        pairs_with_bounds.append(bounded_pair)
    result = {"state": "observed" if pairs or pairs_with_bounds else "not_observed", "pairs": pairs}
    if pairs_with_bounds:
        result["pairs_with_bounds"] = pairs_with_bounds
    if post_series_pairs:
        result["post_series_pairs"] = post_series_pairs
    return result


def add_post_series_queue_coverage(recovery, series_start, queue_rows):
    """Check queue reads from the earliest withdrawal to a confirmed return."""
    for pair in recovery.get("post_series_pairs", []):
        withdrawal = pair["withdrawal_bounds_ms"][0]
        through = pair["phases"].get("active_ms", pair["restoration_bounds_ms"][1])
        if not 0 < through - withdrawal <= 300_000:
            pair["queue_coverage"] = {"result": "UNCOMPARABLE"}
            continue
        queue = summarize_continuity(
            queue_rows, series_start + withdrawal / 1000, series_start + through / 1000,
        )
        for field in ("last_listener_ms", "interruption_ms"):
            if field in queue:
                queue[field] += withdrawal
        pair["queue_coverage"] = {"from_ms": withdrawal, "through_ms": through, **queue}


def observed_probe_times(row):
    probes = row.get("successful_probes")
    if not isinstance(probes, dict):
        return
    for target in TARGETS:
        probe = probes.get(target)
        if not isinstance(probe, dict):
            continue
        started, duration = probe.get("started_at"), probe.get("elapsed_ms")
        if number(started) and number(duration) and duration >= 0:
            yield target, (started, duration)


def recovery_probe_times(row, observed, series_start, withdrawn, restored):
    result = {}
    for target, (started, duration) in observed_probe_times(row):
        began = observed - (row["observed_unix"] - started) * 1000
        ended = began + duration
        if withdrawn <= began <= ended <= restored:
            result[target] = {"start_ms": round(began - series_start),
                              "end_ms": round(ended - series_start)}
    return result


def retained_probe_times(before, after, observed, series_start, withdrawal_min):
    """Report a successful probe record present on both sides of the withdrawal."""
    wall_before = before.get("observed_unix")
    if (before.get("state") != "active" or before.get("client_rule") is not True
            or not number(wall_before)):
        return {}
    previous = dict(observed_probe_times(before))
    retained = {}
    for target, (started, duration) in observed_probe_times(after):
        if previous.get(target) != (started, duration) or started + duration / 1000 > wall_before:
            continue
        began = observed - (after["observed_unix"] - started) * 1000
        ended = began + duration
        if ended <= withdrawal_min:
            retained[target] = {"start_ms": round(began - series_start),
                                "end_ms": round(ended - series_start)}
    return retained


def validated_requests(series):
    windows = series["request_windows"]
    samples = series.get("samples")
    if (not isinstance(windows, list) or not isinstance(samples, dict)
            or any(not isinstance(samples.get(target), list) for target in TARGETS)):
        return None
    duration = round((series["ended_unix"] - series["started_unix"]) * 1000)
    attempts = []
    next_attempt = dict.fromkeys(TARGETS, 1)
    previous_end = 0
    for window in windows:
        if not isinstance(window, dict):
            return None
        target, attempt = window.get("target"), window.get("attempt")
        start, end = window.get("start_ms"), window.get("end_ms")
        if (not isinstance(target, str) or target not in TARGETS
                or type(attempt) is not int or attempt != next_attempt[target]
                or attempt > len(samples[target])
                or type(start) is not int or type(end) is not int
                or not previous_end <= start <= end <= duration):
            return None
        next_attempt[target] += 1
        previous_end = end
        attempts.append((target, attempt, start, end, samples[target][attempt - 1]))
    if not windows or any(next_attempt[target] != len(samples[target]) + 1 for target in TARGETS):
        return None
    return attempts


def request_overlap(series, exposure):
    """Count client outcomes by overlap with measured rule withdrawals."""
    if "request_windows" not in series:
        return {"state": "not_available", "reason": "request_windows_missing"}
    if exposure["state"] != "observed":
        return {"state": "inconclusive", "reason": "series_alignment"}
    invalid = {"state": "inconclusive", "reason": "invalid_request_windows"}
    attempts = validated_requests(series)
    if attempts is None:
        return invalid

    intervals = [(row["start_ms"], row["end_ms"]) for row in exposure["attributed_intervals"]]
    untimed = [(row["start_ms"], row["end_ms"]) for row in exposure.get("untimed_intervals", [])]
    bounded = exposure.get("bounded_intervals", [])
    guaranteed = [row["guaranteed"] for row in bounded if row["guaranteed"] is not None]
    possible = [row["possible"] for row in bounded]
    boundaries = exposure.get("attributed_boundaries")
    if boundaries is None:
        boundaries = {
            "withdrawal": [left for left, _ in intervals],
            "restoration": [right for _, right in intervals],
        }
    bounded_labels = ("bounded_inside", "bounded_overlap", "bounded_possible") if bounded else ()
    groups = {
        group: {
            target: {"attempted": 0, "succeeded": 0, "tls_timeouts": 0}
            for target in TARGETS
        } for group in ("inside", "overlap", "outside", "unmeasured", *boundaries, *bounded_labels)
    }
    crossing_requests = 0
    first_byte_attempts = []
    for target, attempt, start, end, outcome in attempts:
        group = "outside"
        if start == end:
            group = "unmeasured"
        elif any(left <= start < end <= right for left, right in intervals):
            group = "inside"
        elif any(start < right and left < end for left, right in intervals):
            group = "overlap"
        elif any(start < right and left < end for left, right in untimed):
            group = "unmeasured"
        crossed = [
            name for name, edges in boundaries.items()
            if any(start < edge < end for edge in edges)
        ]
        crossing_requests += bool(crossed)
        labels = [group, *crossed]
        if start < end:
            if any(left <= start < end <= right for left, right in guaranteed):
                labels.append("bounded_inside")
            elif any(start < right and left < end for left, right in guaranteed):
                labels.append("bounded_overlap")
            elif any(start < right and left < end for left, right in possible):
                labels.append("bounded_possible")
        first_byte_timeout = outcome == "curl_exit_28_first_byte"
        if first_byte_timeout:
            first_byte_attempts.append({
                "target": target, "attempt": attempt, "start_ms": start, "end_ms": end,
                "groups": labels,
            })
        for label in labels:
            counters = groups[label][target]
            counters["attempted"] += 1
            counters["succeeded"] += isinstance(outcome, (list, tuple))
            counters["tls_timeouts"] += outcome == "curl_exit_28_tls"
            if first_byte_timeout:
                counters["first_byte_timeouts"] = counters.get("first_byte_timeouts", 0) + 1
    intersections = sum(
        counters["attempted"] for group in ("inside", "overlap")
        for counters in groups[group].values()
    )
    boundary_crossings = {name: groups.pop(name) for name in boundaries}
    bounded_groups = {name.removeprefix("bounded_"): groups.pop(name) for name in bounded_labels}
    result = {
        "state": "observed",
        "overlap_state": "observed" if intersections else "not_observed",
        "intersecting_requests": intersections,
        "crossing_requests": crossing_requests,
        "boundary_crossings": boundary_crossings,
        "groups": groups,
        **({"bounded_groups": bounded_groups} if bounded_groups else {}),
        **({"first_byte_timeout_attempts": first_byte_attempts} if first_byte_attempts else {}),
    }
    if not intersections:
        result["overlap_reason"] = "no_intersecting_requests" if intervals else (
            "no_attributed_intervals"
        )
    return result


def fallback_request_timeline(series, observations, changes, queue_rows, exposure):
    """Compare request windows to a service probe and bracketed listener loss."""
    if exposure["state"] != "observed":
        return {"state": "inconclusive", "reason": "series_alignment"}
    start, end = series["started_unix"], series["ended_unix"]
    route = summarize_route_observations(observations, start, end)
    if route["result"] == "ROUTE_READ_INCOMPLETE":
        return {"state": "inconclusive", "reason": "route_read_incomplete"}
    fallback = route.get("fallback")
    if fallback is None:
        return {"state": "not_observed"}
    probe_start, probe_end = fallback.get("probe_start_ms"), fallback.get("probe_end_ms")
    if probe_start is None or probe_end is None:
        return {"state": "inconclusive", "reason": "probe_times_missing"}
    fallback_observed = fallback["observed_ms"]
    offset = round((start - observations[0]["observed_unix"]) * 1000)
    candidates = [
        change for change in changes
        if probe_end <= change["observed_ms"] - offset <= fallback_observed
    ]
    if len(candidates) != 1:
        return {"state": "inconclusive", "reason": "withdrawal_unconfirmed"}
    change = candidates[0]
    if (change["rule"], change["state"], change.get("source"), change.get("method")) != (
        "removed", "attributed", "zapret2_route", "api",
    ):
        return {"state": "inconclusive", "reason": "withdrawal_unconfirmed"}
    removal = change["written_ms"] - offset
    if not probe_end <= removal <= fallback_observed:
        return {"state": "inconclusive", "reason": "withdrawal_unconfirmed"}
    queue = summarize_continuity(queue_rows, start, end)
    if queue["result"] != "LISTENER_LOST":
        return {"state": "inconclusive", "reason": "listener_loss_unconfirmed"}
    last_listener, first_absent = queue["last_listener_ms"], queue["interruption_ms"]
    if (not 0 <= last_listener < first_absent <= exposure["series_ms"]
            or first_absent < probe_end or last_listener > fallback_observed):
        return {"state": "inconclusive", "reason": "listener_loss_window"}

    attempts = validated_requests(series) if "request_windows" in series else None
    if attempts is None:
        return {"state": "inconclusive", "reason": "invalid_request_windows"}
    groups = {name: [] for name in (
        "probe_overlap", "withdrawal_crossings", "listener_loss_overlap", "after_first_absent_read",
    )}
    for target, attempt, began, ended, outcome in attempts:
        if began == ended:
            continue
        row = {
            "target": target, "attempt": attempt, "start_ms": began, "end_ms": ended,
            "succeeded": isinstance(outcome, (list, tuple)),
            "tls_timeout": outcome == "curl_exit_28_tls",
        }
        if began < probe_end and probe_start < ended:
            groups["probe_overlap"].append(row)
        if began < removal < ended:
            groups["withdrawal_crossings"].append(row)
        if began < first_absent and last_listener < ended:
            groups["listener_loss_overlap"].append(row)
        if began >= first_absent:
            groups["after_first_absent_read"].append(row)
    return {
        "state": "observed", "probe_start_ms": probe_start, "probe_end_ms": probe_end,
        "withdrawal_ms": removal, "last_listener_ms": last_listener,
        "first_absent_read_ms": first_absent, "fallback_observed_ms": fallback_observed,
        "attempts": groups,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--after", type=Path)
    parser.add_argument("--rule-observations", type=Path)
    parser.add_argument("--boot-id")
    parser.add_argument("--service-journal", action="store_true",
                        help="require an in-window service record in the unfiltered journal")
    parser.add_argument("--series", type=Path,
                        help="clip attributed write pairs to the client series time bounds")
    parser.add_argument("--queue-journal", type=Path,
                        help="compare queue reads with fallback and post-series recovery")
    args = parser.parse_args()
    if args.queue_journal is not None and args.series is None:
        parser.error("--queue-journal requires --series")
    if args.series is not None and not (args.rule_observations and args.service_journal):
        parser.error("--series requires --rule-observations and --service-journal")
    if args.rule_observations is not None:
        if args.boot_id is None or args.before is not None or args.after is not None:
            parser.error("--rule-observations requires --boot-id and replaces --before/--after")
    elif (args.before is None or args.after is None or args.boot_id is not None
          or args.service_journal):
        parser.error("--before and --after are required for boundary snapshots")
    try:
        journal = read_rows(sys.stdin.buffer)
        if args.rule_observations is not None:
            observations = read_log(args.rule_observations)
            result = analyze_rule_changes(observations, journal, args.boot_id,
                                          service_journal=args.service_journal)
            if args.series is not None and result["state"] != "inconclusive":
                series = json.loads(args.series.read_text(encoding="utf-8"))
                exposure = series_exposure(result["changes"], observations, series)
                result["series_exposure"] = exposure
                result["recovery_phases"] = recovery_phases(
                    result["changes"], observations, series, exposure,
                )
                result["request_overlap"] = request_overlap(series, exposure)
                if args.queue_journal is not None:
                    try:
                        queue_rows = read_log(args.queue_journal)
                    except (OSError, ValueError, RecursionError):
                        result["fallback_requests"] = {
                            "state": "inconclusive", "reason": "queue_input",
                        }
                    else:
                        result["fallback_requests"] = fallback_request_timeline(
                            series, observations, result["changes"], queue_rows, exposure,
                        )
                        add_post_series_queue_coverage(
                            result["recovery_phases"], series["started_unix"], queue_rows,
                        )
        else:
            result = analyze(route_evidence._read_snapshot(args.before),
                             route_evidence._read_snapshot(args.after), journal)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        print(json.dumps({"state": "inconclusive", "reason": "invalid_evidence"}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
