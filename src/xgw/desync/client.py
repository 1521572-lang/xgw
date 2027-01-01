"""Local authenticated control and bounded acceptance monitoring; never opens a WAN port."""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import time
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

from .jobs import ACTIVE, CANDIDATES, MAX_SECONDS, WAIT_STAGES
from .monitor_budget import MAX_TIME, budget_summary
from .monitor_expiry import cdn_expiry_summary, valid_cdn_deadline
from .monitor_policy import policy_changes, policy_label
from .monitor_probes import (
    MAX_SAMPLE_GAP_SECONDS,
    exact_range_verified,
    matched_policy,
    probe_summary,
    vpn_probe_attempts,
)
from .monitor_queue import queue_losses, queue_strategy
from .monitor_recovery import recovery_summary, valid_status_time
from .worker import monitor_queue_sample

MATRIX_PHASES = ("policy_apply", "outcome_wait", "off_confirm", "worker_start")


class _HTTPFailure(ValueError):
    def __init__(self, status: int) -> None:
        super().__init__("local_api_unavailable_or_login_expired")
        self.status = status


class _MonitorAdmissionError(ValueError):
    pass


class Client:
    def __init__(self):
        from ..gui.model import load_session, session_file

        self.session = load_session(session_file())
        if self.session is None:
            raise ValueError("Сначала войдите в панель через XGW от пользователя рабочего стола.")

    def request(self, path, body=None):
        if path not in ("/api/state", "/api/zapret2/overview") and not path.startswith(
            "/api/zapret2/"
        ):
            raise ValueError("local_api_path")
        connection = http.client.HTTPConnection("127.0.0.1", self.session.port, timeout=10)
        headers = {"Cookie": "xgw_panel=" + self.session.cookie}
        data = None
        if body is not None:
            headers.update({"X-XGW-Panel": "1", "Content-Type": "application/json"})
            data = json.dumps(body).encode()
        try:
            connection.request("GET" if body is None else "POST", path, data, headers)
            response = connection.getresponse()
            raw = response.read(1024 * 1024 + 1)
            if response.status != 200:
                raise _HTTPFailure(response.status)
            if len(raw) > 1024 * 1024:
                raise ValueError("local_api_unavailable_or_login_expired")
            result = json.loads(raw)
            if not isinstance(result, dict):
                raise ValueError("local_api_schema")
            return result
        finally:
            connection.close()


def _observed_cdn_deadline(card):
    probes = card.get("probe_expiry")
    if card.get("mode") != "selective" or not isinstance(probes, list) or len(probes) != 1:
        return {}
    probe = probes[0]
    if not isinstance(probe, dict) or type(probe.get("probe")) is not int or probe["probe"] != 2:
        return {}
    deadline = probe.get("expires_at")
    if not valid_cdn_deadline(deadline):
        return {}
    return {"cdn_expires_at": deadline}


def observation(state):
    """Whitelist only aggregate metrics: no servers, URLs, cookies, IPs or device IDs."""
    from ..watch.zapret2_control import probe_tls_wait

    card = state.get("zapret2") or {}
    budget = card.get("probe_budget") or {}
    evidence = card.get("evidence") or {}
    pool = state.get("free_pool") or {}
    summary = pool.get("summary") or {}
    traffic = summary.get("traffic") or {}
    now = time.time()
    observed = card.get("observed_at")
    queue_sample = monitor_queue_sample(evidence.get("queue_loss_sample"), now)
    strategy = queue_strategy(card) if queue_sample is not None else None
    return {
        "at": now, "utc_day": time.strftime("%Y-%m-%d", time.gmtime(now)),
        "health": state.get("state"), "updated": state.get("updated"),
        "mode": card.get("mode"), "engine_mode": card.get("engine_mode"),
        "state": card.get("state"),
        "reason": card.get("reason"), "fresh": card.get("fresh"),
        "policy_matched": card.get("policy_matched"),
        "config_key": card.get("config_key"),
        "transport": evidence.get("transport"),
        "vpn_control": evidence.get("vpn_control"),
        "budget": {k: budget[k] for k in ("day", "spent_bytes", "remaining_bytes",
                                         "limit_bytes", "resets_at") if k in budget},
        "job_state": (card.get("job") or {}).get("state"),
        "pool_mode": pool.get("mode"), "pool_closed": traffic.get("closed"),
        **({"observed_at": observed} if valid_status_time(observed, now) else {}),
        **_observed_cdn_deadline(card),
        **({"queue_loss_sample": queue_sample} if queue_sample is not None else {}),
        **({"strategy": strategy} if strategy is not None else {}),
        "probes": {
            name: {
                **{k: row[k] for k in ("ok", "phase", "kind", "elapsed_ms", "http", "connect_http",
                                       "bytes", "started_at", "first_tls_timeout_ms",
                                       "range_verified")
                   if k in row
                   and (k != "connect_http" or (type(row[k]) is int and 0 <= row[k] <= 599))
                   and (k != "range_verified" or (name == "cdn" and type(row[k]) is bool))},
                **({"tls_wait": timing} if (timing := probe_tls_wait(row)) else {}),
            }
            for name, row in (evidence.get("transport_probes") or {}).items()
            if name in ("page", "cdn") and isinstance(row, dict)
        },
        "vpn_probe_attempts": vpn_probe_attempts(evidence, now),
    }


def _monitor_sample(client):
    try:
        return observation(client.request("/api/state"))
    except (OSError, ValueError, http.client.HTTPException):
        return {"at": time.time(), "error": "api_unavailable"}


def _require_selective_sample(row):
    if row.get("error"):
        raise _MonitorAdmissionError("api_unavailable")
    if (row.get("mode") != "selective" or row.get("state") != "active"
            or not matched_policy(row, row)):
        raise _MonitorAdmissionError("selective_not_active")
    observed = row.get("observed_at")
    cdn = row["probes"].get("cdn", {})
    if (row.get("transport") != "https_reachable"
            or not exact_range_verified(cdn, cdn.get("ok"))
            or ("cdn_expires_at" in row and row["cdn_expires_at"] <= row["at"])
            or not valid_status_time(observed, row["at"])
            or not valid_status_time(cdn.get("started_at"), observed)):
        raise _MonitorAdmissionError("direct_cdn_range_unconfirmed")


def monitor(client, output, seconds, interval, *, require_selective=False):
    if not 60 <= seconds <= 90000 or not 15 <= interval <= 300:
        raise ValueError("monitor_bounds_60_90000s_interval_15_300s")
    first = None
    if require_selective:
        first = _monitor_sample(client)
        _require_selective_sample(first)
    deadline = time.monotonic() + seconds
    counts = Counter()
    size = samples = 0
    fd = os.open(output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        while True:
            row = first if first is not None else _monitor_sample(client)
            first = None
            counts[row["error"] if "error" in row else str(row["state"])] += 1
            line = json.dumps(row, ensure_ascii=False) + "\n"
            size += len(line.encode())
            if size > 16 * 1024 * 1024:
                raise ValueError("monitor_size_limit")
            stream.write(line)
            stream.flush()
            samples += 1
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(interval, remaining))
    return {"samples": samples, "states": dict(counts), "bytes": size,
            "seconds": seconds, "output": str(output)}


def analyze(path):
    from ..watch.zapret2_control import REASONS, TITLES

    if path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("monitor_size_limit")
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            at = row.get("at") if isinstance(row, dict) else None
            if type(at) not in (int, float) or not 0 <= at < MAX_TIME:
                raise ValueError("monitor_schema")
            rows.append(row)
            if len(rows) > 6002:
                raise ValueError("monitor_sample_limit")
    durations, policies, fallback = Counter(), Counter(), Counter()
    seconds_by_policy_and_state = defaultdict(Counter)
    unconfirmed_policy_state = 0
    boundaries = gaps = 0
    latest_at = rows[0]["at"] if rows else 0
    for first, last in pairwise(rows):
        elapsed = last["at"] - first["at"]
        overlaps = first["at"] < latest_at
        latest_at = max(latest_at, last["at"])
        if overlaps or not 0 < elapsed <= MAX_SAMPLE_GAP_SECONDS:
            gaps += 1
            continue
        matched = matched_policy(first, last)
        state, mode = first.get("state"), policy_label(first)
        same_state = (matched and isinstance(state, str) and state in TITLES
                      and state == last.get("state"))
        durations[state if same_state else "unconfirmed"] += elapsed
        if same_state and state == "fallback":
            reason = first.get("reason")
            known = isinstance(reason, str) and reason in REASONS and reason == last.get("reason")
            fallback[reason if known else "unconfirmed"] += elapsed
        same_mode = matched and mode and mode == policy_label(last)
        policies[mode if same_mode else "unconfirmed"] += elapsed
        if same_mode and same_state:
            seconds_by_policy_and_state[mode][state] += elapsed
        else:
            unconfirmed_policy_state += elapsed
        a, b = first.get("budget"), last.get("budget")
        a = a if isinstance(a, dict) else {}
        b = b if isinstance(b, dict) else {}
        if (isinstance(a.get("resets_at"), int) and isinstance(b.get("resets_at"), int)
                and b["resets_at"] - a["resets_at"] == 86400):
            boundaries += 1
    return {"samples": len(rows), "elapsed_seconds": (
        rows[-1]["at"] - rows[0]["at"] if rows else 0),
        "confirmed_interval_seconds": dict(durations), "policy_interval_seconds": dict(policies),
        "large_or_backward_gaps": gaps,
        "utc_boundary_sample_pairs": boundaries,
        "api_errors": sum(bool(r.get("error")) for r in rows),
        "fallback_seconds_by_reason": dict(fallback),
        "observed_probe_attempts": probe_summary(rows),
        "budget": budget_summary(rows),
        "cdn_expiry": cdn_expiry_summary(rows),
        "selected_recovery": recovery_summary(rows),
        "policy_changes": policy_changes(rows),
        "queue_losses": queue_losses(rows),
        "policy_state_intervals": {
            "seconds_by_policy_and_state": {
                mode: dict(states) for mode, states in seconds_by_policy_and_state.items()
            },
            "unconfirmed_seconds": unconfirmed_policy_state,
        },
        "note": "Sampled status and probe outcomes do not prove playback or a free-pool recovery."}


def matrix_report(path):
    """Recount the ordered results from a single saved job or client status."""
    from ..watch.zapret2_control import REASONS, transport_probes

    with path.open("rb") as stream:
        raw = stream.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError("matrix_size")
    view = json.loads(raw)
    if not isinstance(view, dict):
        raise ValueError("matrix_object")
    job = view.get("job", view)
    if (not isinstance(job, dict) or not isinstance(job.get("id"), str)
            or not re.fullmatch("[0-9a-f]{32}", job["id"])):
        raise ValueError("matrix_job")
    profiles, rounds, rows = job.get("candidates"), job.get("rounds"), job.get("results")
    if (not isinstance(profiles, list) or not 1 <= len(profiles) <= len(CANDIDATES)
            or any(not isinstance(p, str) or p not in CANDIDATES for p in profiles)
            or len(set(profiles)) != len(profiles)
            or type(rounds) is not int or rounds not in (1, 2) or not isinstance(rows, list)):
        raise ValueError("matrix_schedule")
    schedule = [(n + 1, p) for n in range(rounds) for p in profiles[::1 if n == 0 else -1]]
    if len(rows) > len(schedule):
        raise ValueError("extra_rows")
    counts = Counter()
    results = {p: [] for p in profiles}
    now = time.time()

    def timestamp(value):
        return value if type(value) in (int, float) and 0 < value <= now else None

    previous_at = timestamp(job.get("started"))
    for row, (n, profile) in zip(rows, schedule, strict=False):
        if (not isinstance(row, dict) or type(row.get("round")) is not int
                or (row["round"], row.get("candidate")) != (n, profile)
                or row.get("state") not in ("active", "fallback", "blocked", "timeout", "error")):
            raise ValueError("matrix_row_or_order")
        state = row["state"]
        counts[state] += 1
        reason = row.get("reason")
        if not isinstance(reason, str) or (reason not in REASONS and reason != "trial_timeout"):
            reason = "unconfirmed"
        probes = transport_probes(row.get("probes"), now=now)
        cdn = probes.get("cdn", {})
        started, observed_at = cdn.get("started_at"), timestamp(row.get("at"))
        https_ok = state == "active" and row.get("transport") == "https_reachable"
        explicit = cdn.get("range_verified")
        range_ok = None if explicit is None else (
            explicit and https_ok and previous_at is not None and started is not None
            and observed_at is not None and previous_at < started <= observed_at
        )
        if previous_at is None or (observed_at is not None and previous_at <= observed_at):
            previous_at = observed_at
        outcome = {
            "round": n, "state": state, "reason": reason,
            "https_ok": https_ok, "range_ok": range_ok, "probes": probes,
        }
        stage = row.get("wait_stage")
        if state == "timeout" and stage in WAIT_STAGES:
            outcome["wait_stage"] = stage
        elapsed = row.get("elapsed_ms")
        if type(elapsed) is int and 0 <= elapsed <= MAX_SECONDS * 1000:
            outcome["elapsed_ms"] = elapsed
        phase_fields = row.get("phase_ms")
        if isinstance(phase_fields, dict):
            phases = {key: phase_fields[key] for key in MATRIX_PHASES if (
                type(phase_fields.get(key)) is int and 0 <= phase_fields[key] <= MAX_SECONDS * 1000
            )}
            recorded_elapsed = outcome.get("elapsed_ms")
            if ("policy_apply" not in phases or "outcome_wait" not in phases
                    or phases["policy_apply"] + phases["outcome_wait"] != recorded_elapsed):
                phases.pop("policy_apply", None)
                phases.pop("outcome_wait", None)
            if (state != "active" or recorded_elapsed is None
                    or phases.get("worker_start", 0) > recorded_elapsed):
                phases.pop("worker_start", None)
            if phases:
                outcome["phase_ms"] = phases
        results[profile].append(outcome)
    complete = (len(rows) == len(schedule) and job.get("state") == "complete"
                and job.get("restore") == "pass")
    passed_twice = [p for p, runs in results.items()
                    if len(runs) == 2 and all(run["https_ok"] for run in runs)]
    range_passed_twice = [p for p, runs in results.items()
                          if complete and len(runs) == 2 and all(run["range_ok"] for run in runs)]
    return {"ok": complete, "job_id": job["id"], "expected_rows": len(schedule),
            "observed_rows": len(rows), "states": dict(counts), "profiles": results,
            "full_matrix": complete and rounds == 2 and len(profiles) == len(CANDIDATES),
            "two_https_pass": passed_twice, "two_range_pass": range_passed_twice,
            "playback": "NOT_MEASURED"}


def _matrix_outcome(row: dict) -> str:
    from ..zapret2 import CDN_EXPIRED

    reason = row["reason"]
    if row["https_ok"]:
        return "https_pass"
    if reason == CDN_EXPIRED:
        return "expired_cdn_url"
    if row["state"] == "timeout":
        if row.get("wait_stage") in (
            "status_stale", "policy_pending", "matched_other", "no_sample",
        ):
            return "control_wait_timeout"
        return "trial_timeout"
    target = {"youtube_page_probe_failed": "page", "youtube_cdn_probe_failed": "cdn"}.get(reason)
    probe = row["probes"].get(target)
    if not probe or probe["ok"]:
        return "probe_details_unavailable" if target else "other_unconfirmed"
    phase, kind = probe["phase"], probe["kind"]
    if phase == "tls":
        return "tls_timeout" if kind == "timeout" else "tls_failure"
    if phase == "body" and kind in ("stall", "timeout", "truncated", "reset"):
        return "body_stall" if kind in ("stall", "timeout") else "body_interrupted"
    if kind == "range":
        return "range_unconfirmed"
    if kind in ("http", "proxy"):
        return "http_or_proxy_failure"
    if kind == "cancelled":
        return "probe_cancelled"
    return "probe_failure_other"


def _prefix_score(order: list[str], holdout: dict) -> dict:
    """Measure a hypothetical first-success stop using only held-out costs and outcomes."""
    hits = [i for i, candidate in enumerate(order, 1) if holdout[candidate]["https_ok"]]
    first = hits[0] if hits else None
    prefix = order[:first]

    def total(candidates: list[str]) -> int | None:
        costs = [holdout[name].get("elapsed_ms") for name in candidates]
        return None if None in costs else sum(costs)

    body_sizes = [[probe["bytes"] for probe in holdout[name]["probes"].values()
                   if probe["bytes"] is not None] for name in prefix]
    return {
        "order": order, "full_attempt_ms": total(order),
        "first_pass_attempt": first, "first_pass_ms": total(prefix) if first else None,
        "attempts_if_stop_after_pass": len(prefix),
        "attempt_ms_if_stop_after_pass": total(prefix),
        "observed_probe_bytes_if_stop_after_pass": sum(sum(sizes) for sizes in body_sizes)
        if any(body_sizes) else None,
        "attempts_with_byte_samples": sum(bool(sizes) for sizes in body_sizes),
        "untried_https_passes": [order[i - 1] for i in hits[1:]],
    }


def matrix_replay(report: dict) -> dict:
    """Compare a prior-round order on recorded HTTPS trials. No change to gateway policy."""
    profiles = report["profiles"]
    outcomes: dict[int, Counter] = {1: Counter(), 2: Counter()}
    ranges: dict[int, Counter] = {1: Counter(), 2: Counter()}
    timings: dict[int, dict[str, list[int]]] = {1: {}, 2: {}}
    range_status = {None: "unavailable", False: "unconfirmed", True: "verified"}
    for runs in profiles.values():
        for sample in runs:
            index = sample["round"]
            outcomes[index][_matrix_outcome(sample)] += 1
            ranges[index][range_status[sample.get("range_ok")]] += 1
            metrics = dict(sample.get("phase_ms", {}))
            if "elapsed_ms" in sample:
                metrics["attempt"] = sample["elapsed_ms"]
                if "worker_start" in metrics:
                    metrics["attempt_with_worker_start"] = sample["elapsed_ms"]
            for target, probe in sample["probes"].items():
                if probe["elapsed_ms"] is not None:
                    metrics[f"{target}_probe"] = probe["elapsed_ms"]
            for name, value in metrics.items():
                timings[index].setdefault(name, []).append(value)
    measures = ("attempt", *MATRIX_PHASES, "attempt_with_worker_start", "page_probe", "cdn_probe")
    result = {
        "ok": report["ok"], "expected_rows": report["expected_rows"],
        "observed_rows": report["observed_rows"], "full_matrix": report["full_matrix"],
        "outcomes_by_round": {n: dict(counts) for n, counts in outcomes.items()},
        "two_https_pass": report["two_https_pass"],
        "two_range_pass": report.get("two_range_pass", []),
        "range_by_round": {n: dict(counts) for n, counts in ranges.items()},
        "timing_by_round": {n: {
            name: {"samples": len(metrics.get(name, [])),
                   "total_ms": sum(metrics[name]) if name in metrics else None}
            for name in measures} for n, metrics in timings.items()},
        "replay": {"state": "two_complete_rounds_required"},
        "endpoint_context": "NOT_VERIFIED", "playback": "NOT_MEASURED", "apply": False,
    }
    if not report["ok"] or not all(len(runs) == 2 for runs in profiles.values()):
        return result
    baseline = list(reversed(profiles))
    training = {name: runs[0] for name, runs in profiles.items()}
    holdout = {name: runs[1] for name, runs in profiles.items()}

    def rank(name: str) -> tuple[bool, float]:
        prior = training[name]
        # Unknown or unsuccessful trials stay in the original relative order.
        if prior["https_ok"]:
            return False, prior.get("elapsed_ms", float("inf"))
        return True, float("inf")

    proposed = sorted(baseline, key=rank)
    result["replay"] = {
        "state": "descriptive", "training_round": 1, "held_out_round": 2,
        "training_https_passes": sum(row["https_ok"] for row in training.values()),
        "recorded": _prefix_score(baseline, holdout),
        "prior_round_order": _prefix_score(proposed, holdout),
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    status = sub.add_parser("status")
    status.add_argument("--summary", action="store_true",
                        help="Пять полей статуса через изолированную службу чтения")
    start = sub.add_parser("start")
    start.add_argument("--candidates", nargs="+", choices=CANDIDATES, default=list(CANDIDATES))
    start.add_argument("--rounds", type=int, choices=(1, 2), default=2)
    start.add_argument("--seconds", type=int, default=3600)
    for name in ("cancel", "reset", "probe-persistent", "import-flowseal"):
        sub.add_parser(name)
    exclusions = sub.add_parser("flowseal-exclusions", help="Заменить исключения ALT9 в режиме off")
    changes = exclusions.add_mutually_exclusive_group(required=True)
    changes.add_argument("--domains", nargs="+", metavar="HOST")
    changes.add_argument("--clear", dest="domains", action="store_const", const=[])
    pin = sub.add_parser("pin")
    pin.add_argument("candidate", choices=CANDIDATES)
    watch = sub.add_parser("monitor")
    watch.add_argument("--output", type=Path, required=True)
    watch.add_argument("--seconds", type=int, default=86400)
    watch.add_argument("--interval", type=int, default=60)
    watch.add_argument("--require-selective", action="store_true",
                       help="Начать только при active Selective и подтверждённом диапазоне CDN")
    review = sub.add_parser("analyze")
    review.add_argument("input", type=Path)
    matrix = sub.add_parser("matrix", help="Summarize one saved job without contacting the gateway")
    matrix.add_argument("input", type=Path)
    matrix.add_argument("--replay", action="store_true", help="Compare a prior-round order offline")
    args = parser.parse_args()
    try:
        client = None if args.action in ("analyze", "matrix") else Client()
        if args.action == "matrix":
            result = matrix_report(args.input)
            if args.replay:
                result = matrix_replay(result)
        elif args.action == "analyze":
            result = analyze(args.input)
        elif args.action == "monitor":
            result = monitor(client, args.output, args.seconds, args.interval,
                             require_selective=args.require_selective)
        elif args.action == "status" and args.summary:
            from ..watch.panel_ipc import project

            result = project(client.request("/api/zapret2/status").get("zapret2"))
        else:
            view = client.request("/api/zapret2/overview")["zapret2"]
            job = view.get("job") or {}
            body = {"expected": view["config_key"]}
            if args.action == "status":
                result = view
            else:
                if args.action in ("cancel", "reset", "pin"):
                    if not job.get("id"):
                        raise ValueError("no_job")
                    body["id"] = job["id"]
                if args.action == "cancel":
                    body.pop("expected")
                    if job.get("state") not in ACTIVE:
                        raise ValueError("no_active_job")
                if args.action == "pin":
                    body["candidate"] = args.candidate
                if args.action == "start":
                    body.update(candidates=args.candidates, rounds=args.rounds,
                                budget_seconds=args.seconds)
                if args.action == "probe-persistent":
                    action, body["probe"] = "probe", "persistent"
                elif args.action == "import-flowseal":
                    action, body["import"] = "import", "flowseal_alt9"
                elif args.action == "flowseal-exclusions":
                    action = "settings"
                    body["settings"] = {"flowseal_exclude_domains": args.domains}
                else:
                    action = "job/" + args.action
                result = client.request("/api/zapret2/" + action, body)
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result.get("ok", True) else 2
    except _MonitorAdmissionError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    except (OSError, ValueError, KeyError, RecursionError, http.client.HTTPException) as exc:
        if args.action == "matrix":
            print(json.dumps({"ok": False, "error": "invalid_or_missing_job_snapshot"}))
            return 2
        if (args.action == "status" and args.summary and isinstance(exc, _HTTPFailure)
                and exc.status in (404, 503)):
            print(json.dumps({"ok": False, "error": "isolated_status_unavailable",
                              "http_status": exc.status,
                              "text": "Изолированная служба статуса недоступна."},
                             ensure_ascii=False))
            return 2
        print(json.dumps({"ok": False, "error": "local_api_or_parameters",
                          "text": "Проверьте вход в панель и параметры команды."},
                         ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

