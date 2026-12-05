"""Collect and compare bounded HTTPS schedules from the same probe client."""
from __future__ import annotations

import argparse
import ipaddress
import json
import math
import subprocess
import time
from collections import Counter
from itertools import pairwise
from pathlib import Path

from docs.helpers.nfq_http_fixture import summarize
from docs.helpers.selective_media_evidence import read_log
from docs.helpers.selective_tls_queue import summarize_profile_start

TARGETS = {
    "page": ("www.youtube.com", "/t/terms", 200),
    "cdn": ("redirector.googlevideo.com", "/generate_204", 204),
}
REQUESTS_PER_TARGET = 20
REQUEST_TIMEOUT_S = 6
INTERVAL_S = REQUEST_TIMEOUT_S + 1
MAX_START_LAG_S = 0.5
MAX_BODY = 131_072
CONTROL_REQUESTS_PER_TARGET = REQUESTS_PER_TARGET // 2
CONTROL_DRIFT_LIMIT_PCT = 35


def _timeout_stage(fields):
    try:
        connected, tls, first_byte = map(float, fields)
    except ValueError:
        return "unknown"
    if not all(math.isfinite(value) for value in (connected, tls, first_byte)):
        return "unknown"
    if min(connected, tls, first_byte) < 0:
        return "unknown"
    if connected == 0:
        return "connect" if tls == first_byte == 0 else "unknown"
    if tls == 0:
        return "tls" if first_byte == 0 else "unknown"
    if first_byte == 0:
        return "first_byte" if connected <= tls else "unknown"
    return "body" if connected <= tls <= first_byte else "unknown"


def fetch(target, peer):
    host, path, status = TARGETS[target]
    try:
        result = subprocess.run(
            ["curl", "-q", "--noproxy", "*", "--proto", "=https", "--silent", "--show-error",
             "--connect-timeout", "3", "--max-time", "5", "--max-filesize", str(MAX_BODY),
             "--resolve", f"{host}:443:{peer}", "--output", "/dev/null",
             "--write-out", "%{http_code}\t%{size_download}\t%{time_total}\t%{remote_ip}\t"
             "%{time_connect}\t%{time_appconnect}\t%{time_starttransfer}",
             f"https://{host}{path}"],
            capture_output=True, text=True, timeout=REQUEST_TIMEOUT_S, check=False,
        )
    except subprocess.TimeoutExpired:
        return "process_timeout"
    except OSError:
        return "process_unavailable"
    fields = result.stdout.rstrip("\r\n").split("\t")
    if result.returncode == 28:
        return f"curl_exit_28_{_timeout_stage(fields[-3:] if len(fields) == 7 else [])}"
    if result.returncode != 0:
        return f"curl_exit_{result.returncode}"
    try:
        code, size, seconds, address, connected, tls, first_byte = fields
        code, size, elapsed_ms = int(code), int(size), float(seconds) * 1000
    except ValueError:
        return "invalid_writeout"
    if address != peer:
        return "peer_mismatch"
    if not 100 <= code <= 599 or not math.isfinite(elapsed_ms) or not 0 <= elapsed_ms <= 6000:
        return "invalid_writeout"
    if code != status:
        return f"http_status_{code}"
    if (target == "cdn" and size != 0) or (target == "page" and not 0 < size <= MAX_BODY):
        return "unexpected_body_size"
    try:
        milestones = (0, float(connected), float(tls), float(first_byte), float(seconds))
    except ValueError:
        return elapsed_ms, size
    if not 0 < milestones[1] <= milestones[2] <= milestones[3] <= milestones[4]:
        return elapsed_ms, size
    phases = dict(zip(
        ("connect", "tls", "after_tls_to_first_byte", "body"),
        (round((end - begin) * 1000, 3) for begin, end in pairwise(milestones)),
        strict=True,
    ))
    return elapsed_ms, size, phases


def collect(
    peers, *, count=REQUESTS_PER_TARGET, request=fetch, clock=time.monotonic,
    wall_clock=time.time, sleep=time.sleep
):
    samples = {target: [] for target in TARGETS}
    timeout_windows = []
    request_windows = []
    started = clock()
    started_unix = wall_clock()
    max_lag_s = 0.0
    for index, target in enumerate(tuple(TARGETS) * count):
        due = started + index * INTERVAL_S
        remaining = due - clock()
        if remaining > 0:
            sleep(remaining)
        request_start = clock()
        lag = request_start - due
        max_lag_s = max(max_lag_s, lag)
        if lag > MAX_START_LAG_S:
            break
        outcome = request(target, peers[target])
        samples[target].append(outcome)
        window = {
            "target": target,
            "attempt": len(samples[target]),
            "start_ms": round((request_start - started) * 1000),
            "end_ms": round((clock() - started) * 1000),
        }
        request_windows.append(window)
        if isinstance(outcome, str) and (
            outcome.startswith("curl_exit_28_") or outcome == "process_timeout"
        ):
            timeout_windows.append({**window, "reason": outcome})
    return {
        "peers": peers,
        "samples": samples,
        "started_unix": started_unix,
        "ended_unix": started_unix + (clock() - started),
        "timeout_windows": timeout_windows,
        "request_windows": request_windows,
        "interval_s": INTERVAL_S,
        "max_start_lag_ms": round(max_lag_s * 1000),
    }


def _metrics(samples):
    successful = [item for item in samples if isinstance(item, (list, tuple))]
    durations = [item[0] if isinstance(item, (list, tuple)) else None for item in samples]
    sizes = Counter(item[1] for item in successful)
    phases = {}
    for item in successful:
        if len(item) == 3:
            for name, duration in item[2].items():
                phases.setdefault(name, []).append(duration)
    return {
        **summarize(durations, 0),
        "phase_ms": {name: summarize(values, 0) for name, values in phases.items()},
        "error_counts": Counter(
            item if isinstance(item, str) else "unclassified"
            for item in samples if not isinstance(item, (list, tuple))
        ),
        "received_bytes": sum(size * count for size, count in sizes.items()),
        "response_sizes": sorted(sizes),
        "size_counts": sizes,
    }


def _time_delta(selected, reference):
    return {key: round(selected[key] - reference[key], 3) for key in ("p50_ms", "p95_ms")}


def _outcome_delta(selected, reference):
    delta = {
        "failure": round(100 * (
            selected["failed"] / selected["attempted"]
            - reference["failed"] / reference["attempted"]
        ), 3),
        "tls_timeout": round(100 * (
            selected["error_counts"]["curl_exit_28_tls"] / selected["attempted"]
            - reference["error_counts"]["curl_exit_28_tls"] / reference["attempted"]
        ), 3),
    }
    active = selected["error_counts"].get("curl_exit_28_first_byte", 0)
    control = reference["error_counts"].get("curl_exit_28_first_byte", 0)
    if active or control:
        delta["first_byte_timeout"] = round(
            100 * (active / selected["attempted"] - control / reference["attempted"]), 3,
        )
    return delta


def _control_stability(before, after, *, same_peer, same_interval):
    if any(row["attempted"] != CONTROL_REQUESTS_PER_TARGET
           or row["succeeded"] != CONTROL_REQUESTS_PER_TARGET for row in (before, after)):
        return {"result": "UNCOMPARABLE", "reason": "incomplete_series"}
    if not same_interval:
        return {"result": "UNCOMPARABLE", "reason": "schedule_mismatch"}
    if not same_peer:
        return {"result": "UNCOMPARABLE", "reason": "peer_mismatch"}
    if before["size_counts"] != after["size_counts"]:
        return {"result": "UNCOMPARABLE", "reason": "response_sizes_mismatch"}
    medians = before["p50_ms"], after["p50_ms"]
    if not all(math.isfinite(value) and value >= 0 for value in medians):
        return {"result": "UNCOMPARABLE", "reason": "invalid_p50"}
    faster, slower = sorted(medians)
    drift = (slower - faster) * 100 / slower if slower else 0
    return {
        "result": "STABLE" if drift <= CONTROL_DRIFT_LIMIT_PCT else "DRIFT",
        "p50_drift_pct": round(drift, 3),
    }


def compare(reference, selected, *, off_after=None, profiles=False):
    if profiles and off_after is not None:
        raise ValueError("profile comparison cannot combine off control series")
    baseline, candidate = ("seqovl", "hostfakesplit_md5") if profiles else ("off", "selective")
    phases = {baseline: reference, candidate: selected}
    expected = dict.fromkeys(phases, REQUESTS_PER_TARGET)
    if off_after is not None:
        phases = {"off_before": reference, "selective": selected, "off_after": off_after}
        expected["off_before"] = expected["off_after"] = CONTROL_REQUESTS_PER_TARGET
    groups = {
        phase: {target: _metrics(run["samples"][target]) for target in TARGETS}
        for phase, run in phases.items()
    }
    if off_after is not None:
        groups["off"] = {
            target: _metrics(reference["samples"][target] + off_after["samples"][target])
            for target in TARGETS
        }
    intervals = {phase: run.get("interval_s", 0.75) for phase, run in phases.items()}
    same_interval = len(set(intervals.values())) == 1
    target_comparisons = {}
    outcome_comparisons = {}
    for target in TARGETS:
        control, active = groups[baseline][target], groups[candidate][target]
        missing_attempts = [
            phase for phase in phases if groups[phase][target]["attempted"] != expected[phase]
        ]
        incomplete = [
            phase for phase in phases
            if phase in missing_attempts or groups[phase][target]["succeeded"] != expected[phase]
        ]
        peer = reference["peers"].get(target)
        mismatches = []
        if not same_interval:
            mismatches.append("schedule_mismatch")
        if not peer or any(run["peers"].get(target) != peer for run in phases.values()):
            mismatches.append("peer_mismatch")

        if missing_attempts or mismatches:
            reasons = (["incomplete_attempts"] if missing_attempts else []) + mismatches
            outcomes = {"result": "PARTIAL", "reasons": reasons}
            if missing_attempts:
                outcomes["incomplete_series"] = missing_attempts
        else:
            outcomes = {
                "result": "COMPARABLE_CLIENT_OUTCOMES",
                "delta_pp": _outcome_delta(active, control),
            }
            if off_after is not None:
                outcomes["delta_by_control_pp"] = {
                    phase: _outcome_delta(active, groups[phase][target])
                    for phase in ("off_before", "off_after")
                }
        outcome_comparisons[target] = outcomes

        reasons = (["incomplete_series"] if incomplete else []) + mismatches
        if not incomplete and control["size_counts"] != active["size_counts"]:
            reasons.append("response_sizes_mismatch")
        if reasons:
            target_comparisons[target] = {"result": "PARTIAL", "reasons": reasons}
            if incomplete:
                target_comparisons[target]["incomplete_series"] = incomplete
            continue
        comparison = {"result": "COMPARABLE_CLIENT_TIMES", "delta_ms": _time_delta(active, control)}
        if off_after is not None:
            before, after = groups["off_before"][target], groups["off_after"][target]
            if before["size_counts"] == after["size_counts"]:
                comparison["control_drift_ms"] = _time_delta(after, before)
                comparison["delta_by_control_ms"] = {
                    "off_before": _time_delta(active, before),
                    "off_after": _time_delta(active, after),
                }
        target_comparisons[target] = comparison
    comparable = (
        all(row["result"] == "COMPARABLE_CLIENT_TIMES" for row in target_comparisons.values())
        and all(reference["peers"] == run["peers"] for run in phases.values())
    )
    result = {
        "result": "COMPARABLE_CLIENT_TIMES" if comparable else "PARTIAL",
        "groups": groups,
        "target_comparisons": target_comparisons,
        "outcome_comparisons": outcome_comparisons,
        "interval_s": intervals,
        "max_start_lag_ms": {phase: run["max_start_lag_ms"] for phase, run in phases.items()},
    }
    if comparable:
        result["delta_ms"] = {
            target: comparison["delta_ms"] for target, comparison in target_comparisons.items()
        }
    if off_after is not None:
        same_control_schedule = intervals["off_before"] == intervals["off_after"]
        stability = {
            target: _control_stability(
                groups["off_before"][target], groups["off_after"][target],
                same_peer=bool(reference["peers"].get(target))
                and reference["peers"].get(target) == off_after["peers"].get(target),
                same_interval=same_control_schedule,
            )
            for target in TARGETS
        }
        # These checks describe the client data. The live path is verified separately.
        ready_by_target = {
            target: stability[target]["result"] == "STABLE"
            and comparison["result"] == "COMPARABLE_CLIENT_TIMES"
            for target, comparison in target_comparisons.items()
        }
        result.update(
            control_stability=stability,
            control_drift_limit_pct=CONTROL_DRIFT_LIMIT_PCT,
            control_comparable=all(row["result"] == "STABLE" for row in stability.values()),
            client_latency_ready_by_target=ready_by_target,
            client_latency_ready=comparable and all(ready_by_target.values()),
        )
    for phase in groups.values():
        for group in phase.values():
            del group["size_counts"]
    return result


def _latency_readiness(comparisons):
    return {
        "windows": [
            {
                "client_latency_ready": row["client_latency_ready"],
                "client_latency_ready_by_target": row["client_latency_ready_by_target"],
            }
            for row in comparisons
        ],
        "ready_windows": sum(row["client_latency_ready"] for row in comparisons),
        "ready_windows_by_target": {
            target: sum(row["client_latency_ready_by_target"][target] for row in comparisons)
            for target in TARGETS
        },
    }


def _summarize_outcome_windows(windows):
    comparisons = [compare(before, active, off_after=after) for before, active, after in windows]
    window_outcomes = [row["outcome_comparisons"] for row in comparisons]
    combined = {}
    for target in TARGETS:
        target_outcomes = [outcomes[target] for outcomes in window_outcomes]
        reasons = []
        if any(row["result"] == "PARTIAL" for row in target_outcomes):
            reasons.append("partial_window")
        if len({window[0]["peers"].get(target) for window in windows}) != 1:
            reasons.append("peer_mismatch")
        if len({window[0].get("interval_s", 0.75) for window in windows}) != 1:
            reasons.append("schedule_mismatch")
        if reasons:
            combined[target] = {"result": "PARTIAL", "reasons": reasons}
            continue
        totals = {}
        for phase in ("off", "selective"):
            groups = [row["groups"][phase][target] for row in comparisons]
            first_byte = sum(group["error_counts"]["curl_exit_28_first_byte"] for group in groups)
            totals[phase] = {
                "attempted": sum(group["attempted"] for group in groups),
                "failed": sum(group["failed"] for group in groups),
                "error_counts": {
                    "curl_exit_28_tls": sum(
                        group["error_counts"]["curl_exit_28_tls"] for group in groups
                    ),
                    **({"curl_exit_28_first_byte": first_byte} if first_byte else {}),
                },
            }
        pooled_delta = _outcome_delta(totals["selective"], totals["off"])
        observed_range = {}
        for metric in pooled_delta:
            deltas = [row["delta_pp"].get(metric, 0) for row in target_outcomes]
            observed_range[metric] = {"min": min(deltas), "max": max(deltas)}
        combined[target] = {
            "result": "COMPARABLE_CLIENT_OUTCOMES",
            "groups": totals,
            "delta_pp": pooled_delta,
            "delta_pp_range": observed_range,
        }
    return {
        "result": ("PARTIAL" if any(row["result"] == "PARTIAL" for row in combined.values())
                   else "COMPARABLE_CLIENT_OUTCOMES"),
        "windows": window_outcomes,
        "outcome_comparisons": combined,
        "latency_readiness": _latency_readiness(comparisons),
    }


def compare_outcome_windows(windows, *, unconfirmed_windows=()):
    """Pool outcomes within each group of nonoverlapping windows."""
    if len(windows) < 2:
        raise ValueError("at least two windows required")
    bounds = []
    for window in (*windows, *unconfirmed_windows):
        stamps = [run[key] for run in window for key in ("started_unix", "ended_unix")]
        before_start, before_end, active_start, active_end, after_start, after_end = stamps
        in_order = before_start < before_end <= active_start < active_end <= after_start < after_end
        if not in_order or not all(-math.inf < stamp < math.inf for stamp in stamps):
            raise ValueError("invalid window chronology")
        bounds.append((before_start, after_end))
    if any(first[1] > second[0] for first, second in pairwise(sorted(bounds))):
        raise ValueError("overlapping windows")

    result = _summarize_outcome_windows(windows)
    if unconfirmed_windows:
        unconfirmed = _summarize_outcome_windows(unconfirmed_windows)
        result["unconfirmed_windows"] = unconfirmed["windows"]
        result["unconfirmed_latency_readiness"] = unconfirmed["latency_readiness"]
        if len(unconfirmed_windows) > 1:
            result["unconfirmed_summary"] = unconfirmed["outcome_comparisons"]
    return result


def _latency_acceptance(comparison, off_path, selective_path):
    """Combine client data with the recorded verdicts for the same window."""
    client_blockers = []
    if not comparison["client_latency_ready"]:
        client_blockers.append("client_latency_not_ready")
    if off_path != "CONFIRMED_NO_PATH":
        client_blockers.append("off_path_unconfirmed")
    profile_blockers = client_blockers.copy()
    if selective_path != "PASS":
        profile_blockers.append("selective_path_unconfirmed")
    return {
        label: {"result": "UNCOMPARABLE" if blockers else "OBSERVED", "blockers": blockers}
        for label, blockers in (("client", client_blockers), ("profile", profile_blockers))
    }


def _window_paths(directory):
    return tuple(directory / name for name in (
        "off-before.json", "hostfakesplit_md5.json", "off-after.json",
    ))


def _read_series(paths):
    series = []
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8")) if path is not None else None
        if path is not None and not isinstance(data, dict):
            raise ValueError("invalid series")
        series.append(data)
    return series


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    sample = commands.add_parser("collect")
    sample.add_argument("--control-half", action="store_true")
    selective = commands.add_parser("collect-selective", help="verify the pre-series snapshots")
    selective.add_argument("snapshots", type=Path)
    for collector in (sample, selective):
        collector.add_argument("--page-peer", type=ipaddress.IPv4Address, required=True)
        collector.add_argument("--cdn-peer", type=ipaddress.IPv4Address, required=True)
    summary = commands.add_parser("compare")
    summary.add_argument("reference", type=Path)
    summary.add_argument("selected", type=Path)
    comparison = summary.add_mutually_exclusive_group()
    comparison.add_argument("--off-after", type=Path)
    comparison.add_argument("--profiles", action="store_true",
                            help="compare seqovl (reference) and hostfakesplit_md5 (selected)")
    window = commands.add_parser("compare-window", help="compare the three series in a window")
    window.add_argument("directory", type=Path)
    for split_comparison in (summary, window):
        split_comparison.add_argument(
            "--path-off", choices=("CONFIRMED_NO_PATH", "UNCONFIRMED"),
            help="recorded verdict for the two off controls in this window",
        )
        split_comparison.add_argument(
            "--path-selective", choices=("PASS", "UNCONFIRMED"),
            help="recorded verdict for the active Selective path in this window",
        )
    windows = commands.add_parser(
        "compare-outcome-windows", help="combine separate windows with confirmed paths",
    )
    windows.add_argument("directories", type=Path, nargs="+")
    windows.add_argument(
        "--unconfirmed-window", type=Path, action="append", default=[],
        help="report this window separately because the active path was unconfirmed",
    )
    args = parser.parse_args()
    if args.action in ("collect", "collect-selective"):
        if not all(addr.is_global and not addr.is_multicast for addr in (
            args.page_peer, args.cdn_peer,
        )):
            parser.error("public IPv4 peers are required")
        peers = {"page": str(args.page_peer), "cdn": str(args.cdn_peer)}
        if args.action == "collect":
            count = CONTROL_REQUESTS_PER_TARGET if args.control_half else REQUESTS_PER_TARGET
            print(json.dumps(collect(peers, count=count)))
            return 0
        try:
            admission = summarize_profile_start(read_log(args.snapshots))
        except (OSError, ValueError, RecursionError):
            print(json.dumps({"result": "INVALID_SNAPSHOTS"}))
            return 2
        if admission["result"] != "READY":
            print(json.dumps({"result": "BLOCKED_ADMISSION", "pre_series": admission}))
            return 3
        series = collect(peers, count=REQUESTS_PER_TARGET)
        series["pre_series"] = admission
        print(json.dumps(series))
        return 0
    if args.action == "compare-outcome-windows" and len(args.directories) < 2:
        parser.error("compare-outcome-windows requires at least two directories")
    with_path_verdicts = args.action in ("compare", "compare-window") and (
        args.path_off is not None or args.path_selective is not None
    )
    if with_path_verdicts and args.action == "compare" and args.off_after is None:
        summary.error("--path-off and --path-selective require --off-after")
    try:
        if args.action == "compare-outcome-windows":
            confirmed = [
                _read_series(_window_paths(directory)) for directory in args.directories
            ]
            unconfirmed = [
                _read_series(_window_paths(directory)) for directory in args.unconfirmed_window
            ]
            result = compare_outcome_windows(confirmed, unconfirmed_windows=unconfirmed)
        elif args.action == "compare-window":
            reference, selected, after = _read_series(_window_paths(args.directory))
            result = compare(reference, selected, off_after=after)
        else:
            paths = (args.reference, args.selected, args.off_after)
            reference, selected, after = _read_series(paths)
            result = compare(reference, selected, off_after=after, profiles=args.profiles)
        if "client_latency_ready_by_target" in result:
            result["latency_readiness"] = _latency_readiness([result])
        if with_path_verdicts:
            result["latency_acceptance"] = _latency_acceptance(
                result, args.path_off, args.path_selective,
            )
    except FileNotFoundError:
        print(json.dumps({"result": "MISSING_SERIES"}))
        return 2
    except (OSError, ValueError, KeyError, TypeError, RecursionError, IndexError, AttributeError):
        print(json.dumps({"result": "INVALID_SERIES"}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
