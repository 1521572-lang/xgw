"""Passively distinguish member recovery, recurring failures and roster changes.

This diagnostic never grants an installation window. The separate strict check
must observe its own fresh series and validate the installed archive and systemd.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from collections import Counter
from pathlib import Path

from . import install_code_runtime as runtime
from . import release_archive_window_readiness as window
from .rotation_journal import summarize

INTERVAL = 10
DURATION = 20 * 60
JOURNAL_LIMIT = 2000


class Observation:
    """Keep member keys in memory only. Compare adjacent *completed* samples."""

    def __init__(self):
        self.last_seen = None
        self.last_update = None
        self.last_complete = None
        self.last_complete_ok = False
        self.previous = {}
        self.recovered = set()
        self.events = Counter()
        self.states = Counter()
        self.decisions = Counter()
        self.timeline = []

    def _members(self, members: list[dict]) -> None:
        current = {}
        for row in members:
            # Use exactly the same fingerprint/tag namespace as the strict check.
            (key,) = window._member_keys([row])
            value = row.get("alive")
            current[key] = value if type(value) is bool else None
        if self.previous and current.keys() != self.previous.keys():
            self.events["roster_changes"] += 1
            self.events["removed_while_dead"] += sum(
                self.previous[k] is False for k in self.previous.keys() - current.keys()
            )
        self.recovered.intersection_update(current)
        for key, alive in current.items():
            previous = self.previous.get(key)
            if alive is None:
                self.recovered.discard(key)
            elif previous is False and alive:
                self.recovered.add(key)
                self.events["dead_to_alive"] += 1
            elif previous is True and not alive:
                self.events["alive_to_dead"] += 1
                if key in self.recovered:
                    self.events["failed_again_after_recovery"] += 1
                    self.recovered.remove(key)
        self.previous = current

    def add(self, raw: dict, daemon_started: float, elapsed: float) -> str | None:
        wall, clock = time.time(), time.monotonic()
        updated = raw.get("updated")
        if runtime.snapshot_time_state(updated, wall) != "fresh":
            return "XGW_SNAPSHOT_NOT_FRESH"
        if raw.get("daemon") is not True or updated < daemon_started:
            return "XGW_DAEMON_SNAPSHOT_UNCONFIRMED"
        watchdog = raw.get("watchdog")
        if not isinstance(watchdog, dict) or watchdog.get("phase") not in ("checks", "complete"):
            return "XGW_WATCHDOG_UNCONFIRMED"
        observed = watchdog.get("health_observed")
        if runtime.snapshot_time_state(observed, clock) != "fresh" or observed <= 0:
            return "XGW_HEALTH_OBSERVATION_NOT_FRESH"
        if self.last_seen is not None:
            if observed < self.last_seen or updated < self.last_update:
                return "XGW_HEALTH_TIME_REGRESSED"
            if (runtime.snapshot_time_state(self.last_seen, observed) != "fresh"
                    or runtime.snapshot_time_state(self.last_update, updated) != "fresh"):
                return "XGW_HEALTH_OBSERVATION_GAP"
        self.last_seen, self.last_update = observed, updated
        members = raw.get("members")
        if (not isinstance(members, list) or not members
                or any(not isinstance(member, dict) for member in members)):
            return "XGW_MEMBER_IDENTITIES_UNCONFIRMED"
        keys = window._member_keys(members)
        if keys is None:
            return "XGW_MEMBER_IDENTITIES_UNCONFIRMED"

        # A status rewrite can change the watchdog failure marker without
        # advancing its measurement clock. Retain every read, count a cycle once.
        summary = runtime.snapshot_summary(raw, wall, include_rotation=True)
        rotation = summary["rotation"]
        issues = summary["reasons"] + window._measured_health_reasons(raw, allow_checkpoint=True)
        if watchdog["phase"] == "checks":
            kind = "checkpoint"
        elif self.last_complete == observed:
            kind = "repeat"
        else:
            kind = "complete"
            if (self.last_complete is not None
                    and runtime.snapshot_time_state(self.last_complete, observed) != "fresh"):
                self.events["completion_gaps"] += 1
                self.previous.clear()
                self.recovered.clear()
            self.last_complete = observed
            self.last_complete_ok = not issues
            self.states[summary["state"]] += 1
            self.decisions[rotation["decision"] or "unknown"] += 1
            self._members(members)
        if (issues or keys != self.previous.keys() or self.last_complete is None
                or runtime.snapshot_time_state(self.last_complete, clock) != "fresh"):
            self.last_complete_ok = False
        self.timeline.append({
            "elapsed_s": round(elapsed, 2), "kind": kind, "state": summary["state"],
            "issues": issues, "members": summary["members"], "rotation": rotation,
            "spares": summary["spares"],
            "replacement_unavailable": summary["replacement_unavailable_reported"],
            "age_s": summary["snapshot_age_s"], "measurement_age_s": round(clock - observed, 2),
        })
        return None

    def report(self, reason: str | None) -> dict:
        counts = Counter(row["kind"] for row in self.timeline)
        if reason is None and not counts["complete"]:
            reason = "NO_COMPLETED_MEASUREMENTS"
        if reason is None and self.events["completion_gaps"]:
            reason = "XGW_HEALTH_OBSERVATION_GAP"
        if (reason is None
                and runtime.snapshot_time_state(self.last_complete, time.monotonic()) != "fresh"):
            reason = "NO_RECENT_COMPLETED_MEASUREMENT"
        latest = self.timeline[-1] if self.timeline else None
        completed = next((row for row in reversed(self.timeline) if row["kind"] == "complete"),
                         None)
        # This is only a hint to start a separate, single preflight. It cannot
        # credit a single second of the required stable window.
        can_recheck = reason is None and self.last_complete_ok
        return {
            "status": "BLOCKED" if reason else "OBSERVED", "reason": reason,
            "completed": counts["complete"], "checkpoints": counts["checkpoint"],
            "repeated": counts["repeat"], "completed_states": dict(self.states),
            "completed_decisions": dict(self.decisions), "events": dict(self.events),
            "last": latest, "last_complete": completed, "start_fresh_check": can_recheck,
            "samples": self.timeline,
        }


def rotation_counts(invocation: str, start: float, end: float) -> dict:
    """Optional bounded evidence. Do not copy raw lines or errors into the output."""
    try:
        result = subprocess.run(
            ["journalctl", "--system", "--quiet", "--no-pager", "--output=json",
             "--output-fields=MESSAGE,_SYSTEMD_UNIT,_SYSTEMD_INVOCATION_ID",
             "_SYSTEMD_UNIT=xgw.service", f"_SYSTEMD_INVOCATION_ID={invocation}",
             f"--since=@{int(start)}", f"--until=@{int(end) + 1}",
             f"--lines={JOURNAL_LIMIT + 1}"],
            capture_output=True, timeout=15, check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return {"status": "UNAVAILABLE"}
    lines = result.stdout.splitlines()
    if len(lines) > JOURNAL_LIMIT:
        return {"status": "TRUNCATED"}
    evidence = summarize(
        (line.decode("utf-8", "replace") for line in lines), invocation,
        window=(int(start * 1_000_000), int(end * 1_000_000)),
        include_event_ages=True, include_related_changes=True, include_restart_sections=True,
    )
    if evidence["invalid_json"] or evidence["window"]["records_without_timestamp"]:
        return {"status": "INCOMPLETE"}
    if not evidence["records"]:
        return {"status": "NO_VISIBLE_RECORDS"}
    return {"status": "OBSERVED", "counts": evidence}


def observe(*, journal: bool) -> dict:
    series = Observation()
    daemon = window.daemon_identity()
    start, wall = time.monotonic(), time.time()
    reason = None
    if daemon is None or daemon.started > wall:
        reason = "SYSTEMD_DAEMON_STATE_UNCONFIRMED"
    else:
        for index in range(DURATION // INTERVAL + 1):
            delay = start + INTERVAL * index - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            raw = window._read_snapshot(Path("/"))
            elapsed = time.monotonic() - start
            if (elapsed - INTERVAL * index >= INTERVAL
                    or abs(time.time() - wall - elapsed) >= INTERVAL):
                reason = "OBSERVATION_CLOCK_GAP"
            elif raw is None:
                reason = "XGW_SNAPSHOT_UNREADABLE"
            else:
                reason = series.add(raw, daemon.started, elapsed)
            if reason:
                break
    end = time.time()
    if daemon is not None and window.daemon_identity() != daemon:
        # Never correlate identities or failures across a daemon restart.
        series = Observation()
        reason = "SYSTEMD_DAEMON_CHANGED_DURING_READ"
    report = series.report(reason)
    report["journal"] = {"status": "SKIPPED"}
    if journal and daemon is not None and report["status"] == "OBSERVED":
        report["journal"] = rotation_counts(daemon.invocation, wall, end)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rotation-journal", action="store_true",
                        help="Also count visible xgw.service events in this observation")
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Use an ordinary user for read-only observation")
    result = observe(journal=args.rotation_journal)
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0 if result["status"] == "OBSERVED" else 3


if __name__ == "__main__":
    raise SystemExit(main())
