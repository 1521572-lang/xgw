"""Passively distinguish member recovery, recurring failures and roster changes.

This diagnostic never grants an installation window. The separate strict check
must observe its own fresh series and validate the installed archive and systemd.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import time
from collections import Counter
from collections.abc import Iterator
from pathlib import Path

from . import install_code_runtime as runtime
from . import release_archive_window_readiness as window
from .rotation_journal import UNIT, _timestamp, summarize

INTERVAL = 10
DURATION = 20 * 60
IDLE_START_LIMIT = 10 * 60
PROFILE_QUIET_LIMIT = 30 * 60
RECOVERY_LIMIT = 90 * 60
# The supported interval leaves room for the first fresh completion. A shorter
# observation budget can expire before the requested interval is reached.
MAX_ROSTER_QUIET_S = RECOVERY_LIMIT - INTERVAL
FOLLOWUP_LIMIT = 120
JOURNAL_LIMIT = 2000
JOURNAL_REQUESTS = 31
JOURNAL_SECONDS = 45


def summarize_blockers(samples: list[dict]) -> dict:
    """Count overlapping symptoms without inferring readiness or publishing row values."""
    groups = {}
    for kind in ("complete", "checkpoint", "repeat"):
        counts = Counter()
        for row in samples:
            if row["kind"] != kind:
                continue
            counts["readings"] += 1
            issues = row["issues"]
            if not issues:
                counts["without_issues"] += 1
            elif row["state"] == "HEALTHY":
                counts["healthy_with_issues"] += 1
            if "XGW_MEMBERS_UNMEASURED" in issues:
                counts["unmeasured"] += 1
            if "XGW_MEMBERS_UNAVAILABLE" in issues:
                counts["unavailable"] += 1
            if "XGW_ASSEMBLY_IDLE_UNCONFIRMED" in issues:
                counts["assembly_not_idle"] += 1
                if len(issues) == 1:
                    counts["assembly_only"] += 1
            if kind == "complete" and row["rotation"]["decision"] == "changed_config":
                counts["changed_config"] += 1
                if row["state"] == "DEGRADED":
                    counts["degraded_changed_config"] += 1
        groups[kind] = dict(counts)
    return groups


def _reserve_evidence(rotation: dict, total: int) -> str:
    """Only consistent counts can distinguish absent spares from shared paths."""
    spares = rotation.get("eligible_spares")
    paths = rotation.get("eligible_paths")
    other = rotation.get("other_eligible_paths")
    if type(spares) is not int or not 0 <= spares <= total:
        return "unknown"
    if spares == 0:
        # A partial snapshot with no spares may omit the two path counters.
        if all(value is None or (type(value) is int and value == 0) for value in (paths, other)):
            return "no_spares"
        return "unknown"
    if type(paths) is not int or not 0 < paths <= spares:
        return "unknown"
    if other is None:
        return "paths_only"
    if type(other) is not int or not 0 <= other <= paths:
        return "unknown"
    return "different_path" if other else "shared_paths_only"


def _no_plan_readings(samples: list[dict]) -> Iterator[tuple[str | None, int, str, float | None]]:
    """One result per completed decision, with an age only for full coverage."""
    for row in samples:
        if row["kind"] != "complete" or row["rotation"].get("decision") != "no_plan":
            continue
        dead = row["members"]["dead"]
        if not dead:
            continue
        rotation = row["rotation"]
        reserve = _reserve_evidence(rotation, row["spares"]["total"])
        known = rotation.get("dead_member_ages_known")
        age = rotation.get("oldest_dead_s")
        if (type(known) is int and known == dead and type(age) in (float, int)
                and math.isfinite(age) and age >= 0):
            yield row.get("state"), dead, reserve, age
        else:
            yield row.get("state"), dead, reserve, None


def summarize_no_plan(samples: list[dict]) -> dict:
    """Count complete decisions once, including simultaneous member failures.

    The counters describe the reserve at publication time. They cannot reveal
    the configured replacement delay, urgency or which spare a planner would use.
    """
    reserve = Counter()
    dead_reads = overlap = complete_ages = 0
    oldest = None
    for _state, dead, category, age in _no_plan_readings(samples):
        reserve[category] += 1
        dead_reads += dead
        overlap += dead > 1
        if age is not None:
            complete_ages += 1
            oldest = max(oldest, age) if oldest is not None else age
    return {
        "completions": reserve.total(), "dead_member_readings": dead_reads,
        "multi_dead_completions": overlap, "reserve": dict(reserve),
        "fully_aged_completions": complete_ages, "max_fully_measured_age_s": oldest,
    }


def compare_no_plan_delay(samples: list[dict], delay_s: int) -> dict:
    """Compare published ages with a reference delay, never an inferred host setting.

    Only DEGRADED is comparable with an ordinary delay. ALL_DEAD and RESERVE
    pass zero to the planner after any reserve grace period. HEALTHY and LEAK
    enter rotation for exceptional targets. The state alone cannot establish
    why a specific member stayed in the roster.

    Ages are rounded to tenths of a second. A reading on the boundary cannot
    distinguish the two sides of the planner's inclusive comparison. Even above
    it, urgency, excluded members and planner inputs are not in these samples.
    """
    if type(delay_s) is not int or delay_s < 0:
        raise ValueError("invalid reference delay")
    counts = Counter()
    alternate = Counter()
    for state, _dead, category, age in _no_plan_readings(samples):
        if state in ("ALL_DEAD", "RESERVE"):
            band = "emergency"
        elif state in ("HEALTHY", "LEAK"):
            band = "exception"
        elif state != "DEGRADED" or age is None:
            band = "unknown"
        elif age < delay_s:
            band = "below"
        elif age == delay_s and delay_s:
            band = "boundary"
        else:
            band = "reached"
        counts[band] += 1
        if category == "different_path":
            alternate[band] += 1
    return {"reference_s": delay_s, "completions": dict(counts),
            "different_path": dict(alternate)}


class Observation:
    """Keep member keys in memory only. Compare adjacent *completed* samples."""

    def __init__(self):
        self.last_seen = None
        self.last_update = None
        self.last_complete = None
        self.last_complete_elapsed = None
        self.completion_gap = False
        self.completion_gaps = []
        self.last_complete_ok = False
        self.previous = {}
        self.recovered = set()
        self.checkpoint_dead = set()
        self.checkpoint_outcomes = Counter()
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
        # A failure seen during checks is provisional. Compare it only with
        # the next distinct completion, without counting it as a transition.
        for key in self.checkpoint_dead:
            if key not in current:
                self.checkpoint_outcomes["removed"] += 1
            elif current[key] is None:
                self.checkpoint_outcomes["unmeasured"] += 1
            else:
                self.checkpoint_outcomes["alive" if current[key] else "dead"] += 1
        self.checkpoint_dead.clear()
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
        # A fresh checkpoint can carry a new health timestamp while the last
        # completed cycle is already stale. Check both clocks as in preflight.
        self.completion_gap = self.last_complete is not None and (
            runtime.snapshot_time_state(self.last_complete, observed) != "fresh"
            or runtime.snapshot_time_state(self.last_complete_elapsed, elapsed) != "fresh"
        )
        if watchdog["phase"] == "checks":
            kind = "checkpoint"
            for member in members:
                if member.get("alive") is False:
                    self.checkpoint_dead.update(window._member_keys([member]))
        elif self.last_complete == observed:
            kind = "repeat"
        else:
            kind = "complete"
            if self.completion_gap:
                self.events["completion_gaps"] += 1
                self.completion_gaps.append({
                    "before_s": round(self.last_complete_elapsed, 3), "after_s": round(elapsed, 3),
                    "read_gap_s": round(elapsed - self.last_complete_elapsed, 3),
                    "measurement_gap_s": round(observed - self.last_complete, 3),
                })
                self.previous.clear()
                self.recovered.clear()
                self.checkpoint_outcomes["gap"] += len(self.checkpoint_dead)
                self.checkpoint_dead.clear()
            self.last_complete = observed
            self.last_complete_elapsed = elapsed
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

    def report(self, reason: str | None, *, fresh_segment: bool = False) -> dict:
        from xgw.config import Filters

        counts = Counter(row["kind"] for row in self.timeline)
        if reason is None and not counts["complete"]:
            reason = "NO_COMPLETED_MEASUREMENTS"
        if reason is None and self.events["completion_gaps"] and not fresh_segment:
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
            "checkpoint_failures": {
                **self.checkpoint_outcomes, "pending": len(self.checkpoint_dead),
            },
            "last": latest, "last_complete": completed, "start_fresh_check": can_recheck,
            "no_plan_evidence": summarize_no_plan(self.timeline),
            "no_plan_default_delay": compare_no_plan_delay(self.timeline, Filters().rotate_after_min * 60),
            "samples": self.timeline, "blockers": summarize_blockers(self.timeline),
        }


def follow_member_failure(root: Path, daemon: window.DaemonIdentity, failure: dict) -> dict:
    """Compare a failed checkpoint to its next completion, without granting readiness."""
    series = Observation()
    start = time.monotonic()
    reason = series.add(failure, daemon.started, 0)
    if reason is None:
        for index in range(1, FOLLOWUP_LIMIT // INTERVAL + 1):
            delay = start + index * INTERVAL - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            raw = window._read_snapshot(root)
            elapsed = time.monotonic() - start
            if elapsed > FOLLOWUP_LIMIT:
                break
            if raw is None:
                reason = "XGW_SNAPSHOT_UNREADABLE"
                break
            reason = series.add(raw, daemon.started, elapsed)
            if reason:
                break
            if "XGW_WATCHDOG_TICK_FAILED" in series.timeline[-1]["issues"]:
                reason = "XGW_WATCHDOG_TICK_FAILED"
                break
            if series.last_complete is not None:
                break
        if reason is None and series.last_complete is None:
            reason = "NO_COMPLETED_MEASUREMENTS"
    result = {
        "status": "BLOCKED" if reason else "OBSERVED", "reason": reason,
        "reads": len(series.timeline), "elapsed_s": round(time.monotonic() - start, 2),
    }
    if not reason:
        result.update(
            checkpoint_failures=dict(series.checkpoint_outcomes),
            completion=series.timeline[-1],
            measurement=("same" if series.last_complete == failure["watchdog"]["health_observed"]
                         else "new"),
        )
    return result


class _JournalLimit(Exception):
    """The full interval could not be enumerated within the read budget."""


def _journal_lines(invocation: str, start: int, end: int, reads: Counter) -> Iterator[str]:
    """Discard overflowing pages. Read smaller slices in chronological order."""
    pending = [(start, end)]
    deadline = time.monotonic() + JOURNAL_SECONDS
    yielded = 0
    while pending:
        left, right = pending.pop()
        remaining = deadline - time.monotonic()
        if remaining <= 0 or reads["requests"] >= JOURNAL_REQUESTS:
            raise _JournalLimit
        reads["requests"] += 1
        lines = subprocess.run(
            ["journalctl", "--system", "--quiet", "--no-pager", "--output=json",
             "--output-fields=MESSAGE,_SYSTEMD_UNIT,_SYSTEMD_INVOCATION_ID",
             "_SYSTEMD_UNIT=xgw.service", f"_SYSTEMD_INVOCATION_ID={invocation}",
             f"--since=@{left}", f"--until=@{right}",
             f"--lines={JOURNAL_LIMIT + 1}"],
            capture_output=True, timeout=min(remaining, 15), check=True,
        ).stdout.splitlines()
        if len(lines) > JOURNAL_LIMIT:
            if right - left <= 1:
                raise _JournalLimit
            middle = (left + right) // 2
            pending.extend(((middle, right), (left, middle)))
            continue
        reads["slices"] += 1
        for raw in lines:
            line = raw.decode("utf-8")
            row = json.loads(line)
            if (not isinstance(row, dict) or not isinstance(row.get("_SYSTEMD_UNIT"), str)
                    or not isinstance(row.get("_SYSTEMD_INVOCATION_ID"), str)):
                raise ValueError
            if row.get("_SYSTEMD_UNIT") != UNIT or row.get("_SYSTEMD_INVOCATION_ID") != invocation:
                continue
            stamp = _timestamp(row.get("__REALTIME_TIMESTAMP"))
            if stamp is None:
                raise ValueError
            # journalctl can return a shared boundary in both slices. Keep
            # every record at that timestamp in the right slice exactly once.
            if left * 1_000_000 <= stamp < right * 1_000_000:
                if not isinstance(row.get("MESSAGE"), str):
                    raise ValueError
                yielded += 1
                yield line
    # Overflow established a lower bound before subdivision. A journal
    # vacuum between reads must not turn a known deficit into a valid total.
    if reads["slices"] > 1 and yielded <= JOURNAL_LIMIT:
        raise ValueError


def rotation_counts(invocation: str, start: float, end: float, *,
                    assembly_history: bool = False, profile_history: bool = False,
                    include_timeline: bool = False, preparation_history: bool = False) -> dict:
    """Return no partial counters if any page is missing, invalid or over budget."""
    reads = Counter()
    try:
        stop = int(end) if assembly_history or profile_history else int(end) + 1
        evidence = summarize(
            _journal_lines(invocation, int(start), stop, reads), invocation,
            window=(int(start * 1_000_000), int(end * 1_000_000)),
            include_event_ages=True, include_related_changes=True, include_restart_sections=True,
            include_apply_sources=True, include_assembly_intervals=assembly_history,
            include_profile_history=profile_history, include_timeline=include_timeline,
            include_preparation_history=preparation_history,
        )
    except _JournalLimit:
        return {"status": "TRUNCATED"}
    except (OSError, subprocess.SubprocessError):
        return {"status": "UNAVAILABLE"}
    except (ValueError, RecursionError):
        return {"status": "INCOMPLETE"}
    if (evidence["invalid_json"] or evidence["window"]["records_without_timestamp"]
            or evidence.get("preparation_history", {}).get("status") == "CLOCK_REGRESSION"):
        return {"status": "INCOMPLETE"}
    if not evidence["records"]:
        return {"status": "NO_VISIBLE_RECORDS"}
    return {"status": "OBSERVED", "counts": evidence, "reads": dict(reads)}


def assembly_history(start: int, end: int, *, profile_history: bool = False,
                     include_timeline: bool = False, preparation_history: bool = False) -> dict:
    """Read an earlier interval only when the current invocation spans it."""
    daemon = window.daemon_identity()
    limit = RECOVERY_LIMIT + INTERVAL if profile_history or preparation_history else 3600
    if (not 0 < start < end <= start + limit or daemon is None
            or daemon.started > start or end > time.time()):
        return {"status": "BLOCKED", "reason": "XGW_JOURNAL_WINDOW_UNCONFIRMED"}
    report = rotation_counts(daemon.invocation, start, end, assembly_history=True,
                             profile_history=profile_history, include_timeline=include_timeline,
                             preparation_history=preparation_history)
    if window.daemon_identity() != daemon:
        return {"status": "BLOCKED", "reason": "SYSTEMD_DAEMON_CHANGED_DURING_READ"}
    return report


class ProfileActivity:
    """Track profile changes locally and find a quiet period for a separate preflight."""

    def __init__(self, required_s: int = window.HEALTH_WINDOW_S):
        self.required_s = required_s
        self.previous = {}
        self.changed = {"members": set(), "spares": set()}
        self.changes = Counter()
        self.unavailable = set()
        self.unavailable_reads = 0
        self.builds = self.first_builds = None
        self.first_read = self.first_measurement = None
        self.interrupted_at = None
        self.resets = 0
        self.longest = self.current = 0.0
        self.samples = 0

    def add(self, raw: dict, series: Observation, elapsed: float, *,
            state_changed: bool = False, wait_swaps: SwapTrace | None = None) -> str | None:
        assembly = raw.get("assembly")
        builds = assembly.get("builds") if isinstance(assembly, dict) else None
        if type(builds) is not int or builds < 0 or (self.builds is not None and builds < self.builds):
            return "XGW_ASSEMBLY_COUNT_UNCONFIRMED"
        current = {}
        for role in ("members", "spares"):
            rows = raw.get(role)
            if not isinstance(rows, list):
                return "XGW_PROFILE_ROSTER_UNCONFIRMED"
            for entry in rows:
                if not isinstance(entry, dict):
                    return "XGW_PROFILE_ROSTER_UNCONFIRMED"
                key, profile = entry.get("fingerprint"), entry.get("profile")
                if not isinstance(key, str) or not key or key in current:
                    return "XGW_PROFILE_ROSTER_UNCONFIRMED"
                if not isinstance(profile, str) or not profile:
                    return "XGW_PROFILE_UNCONFIRMED"
                current[key] = (role, profile)

        if wait_swaps is not None:
            # Keep the rejecting read as evidence, without advancing the quiet interval.
            wait_swaps.add(raw, series.timeline[-1], self.previous, current)
            if wait_swaps.unpaired:
                return "XGW_MEMBERS_CHANGED"

        changed = False
        for key in self.previous.keys() & current.keys():
            old_role, old_profile = self.previous[key]
            role, profile = current[key]
            if old_role == role and old_profile != profile:
                self.changes[role] += 1
                self.changed[role].add(key)
                changed = True
        self.previous = current
        self.samples += 1
        if series.timeline[-1]["kind"] == "complete":
            failed = {entry["fingerprint"] for entry in raw["members"] if entry.get("alive") is False}
            self.unavailable.update(failed)
            self.unavailable_reads += bool(failed)
        if self.first_builds is None:
            self.first_builds = builds
        interrupted = (series.completion_gap or state_changed or builds != self.builds
                       or changed or bool(series.timeline[-1]["issues"]))
        self.builds = builds
        if interrupted:
            if self.first_read is not None:
                self.resets += 1
            self.interrupted_at = series.last_seen
            self.first_read = self.first_measurement = None
            self.current = 0.0
        if (not interrupted and series.timeline[-1]["kind"] == "complete"
                and (self.interrupted_at is None or series.last_seen > self.interrupted_at)):
            if self.first_read is None:
                self.first_read, self.first_measurement = elapsed, series.last_seen
            self.current = min(elapsed - self.first_read, series.last_seen - self.first_measurement)
            self.longest = max(self.longest, self.current)
        return None

    def summary(self) -> dict:
        return {
            "samples": self.samples, "builds": self.builds - self.first_builds if self.samples else 0,
            "changes": dict(self.changes),
            "distinct": {role: len(keys) for role, keys in self.changed.items()},
            "unavailable_complete_reads": self.unavailable_reads,
            "unavailable_distinct": len(self.unavailable),
            "unavailable_with_profile_changes": len(self.unavailable & self.changed["members"]),
            "resets": self.resets, "longest_s": round(self.longest, 3),
            "current_s": round(self.current, 3), "required_s": self.required_s,
        }


class RosterTrace:
    """Compare adjacent completions. Only counts and relative times leave the observer."""

    def __init__(self, wall: float):
        self.origin_us = int(wall * 1_000_000)
        self.previous_us = None
        self.members = {}
        self.spares = set()
        self.pending = set()
        self.changes = []
        self.episodes = {}
        self.open_episodes = {}

    @staticmethod
    def _counts(members: dict, keys: set) -> dict:
        counts = Counter(members.get(key, "absent") for key in keys)
        return dict(counts)

    def _record_episodes(self, current: dict, sample: dict, *, gap: bool) -> None:
        """Group completed observations by member in memory. Publish only episode data."""
        elapsed = sample["elapsed_s"]
        for key, episode in list(self.open_episodes.items()):
            state = "gap" if gap else current.get(key, "absent")
            if state == "dead":
                continue
            episode["outcome"] = "recovered" if state == "alive" else state
            episode["end_s"] = elapsed
            if state == "alive":
                episode["duration_s"] = round(elapsed - episode["first_dead_s"], 2)
            del self.open_episodes[key]

        rotation = sample["rotation"]
        for key, state in current.items():
            if state != "dead":
                continue
            if key not in self.open_episodes:
                episode = {
                    "previous": "gap" if gap else self.members.get(key, "absent"),
                    "first_dead_s": elapsed, "outcome": "open", "end_s": None,
                    "duration_s": None, "dead_reads": 0, "decisions": Counter(),
                }
                self.episodes.setdefault(key, []).append(episode)
                self.open_episodes[key] = episode
            episode = self.open_episodes[key]
            episode["last_dead_s"] = elapsed
            episode["dead_reads"] += 1
            episode["decisions"][rotation["decision"] or "unknown"] += 1
            episode["last_dead_age_s"] = (rotation["oldest_dead_s"]
                                          if sample["members"]["dead"] == 1 else None)
            episode["eligible_spares"] = rotation["eligible_spares"]
            episode["eligible_paths"] = rotation["eligible_paths"]

    def add(self, raw: dict, sample: dict, *, gap: bool) -> None:
        # ProfileActivity has already checked that fingerprints are present and unique.
        current = {}
        for member in raw["members"]:
            value = member.get("alive")
            state = "unknown"
            if type(value) is bool:
                state = "alive" if value else "dead"
            elif "alive" in member and value is None:
                state = "unmeasured"
            current[member["fingerprint"]] = state
        self._record_episodes(current, sample, gap=gap)
        spares = {row["fingerprint"] for row in raw["spares"]}
        stamp = int(raw["updated"] * 1_000_000) - self.origin_us
        if self.pending:
            self.changes[-1]["next_complete"] = self._counts(current, self.pending)
            self.pending = set()
        if self.previous_us is not None and current.keys() != self.members.keys():
            added = current.keys() - self.members.keys()
            removed = self.members.keys() - current.keys()
            self.changes.append({
                "from_us": self.previous_us, "to_us": stamp,
                "added": self._counts(current, added),
                "removed": self._counts(self.members, removed),
                "retained": self._counts(current, current.keys() & self.members.keys()),
                "added_from_spares": len(added & self.spares),
                "removed_to_spares": len(removed & spares),
                "next_complete": None,
            })
            self.pending = added
        self.previous_us, self.members, self.spares = stamp, current, spares


class SwapTrace:
    """Track role changes per read, even when a checkpoint is never completed."""

    def __init__(self, wall: float):
        self.origin_us = int(wall * 1_000_000)
        self.previous_us = None
        self.previous_kind = None
        self.changes = []
        self.pending = []
        self.unpaired = False

    def add(self, raw: dict, row: dict, previous: dict, current: dict) -> bool:
        # ProfileActivity has validated unique fingerprints across both roles.
        stamp = int(raw["updated"] * 1_000_000) - self.origin_us
        before = {key for key, (role, _) in previous.items() if role == "members"}
        after = {key for key, (role, _) in current.items() if role == "members"}
        stop = self.unpaired and row["kind"] == "complete"
        if row["kind"] == "complete":
            for change, expected in self.pending:
                change["next_complete"] = {
                    "offset_us": stamp, "same_roster": expected == after,
                    "members": row["members"], "state": row["state"],
                }
            self.pending.clear()
        if self.previous_us is not None and before != after:
            added, removed = after - before, before - after
            from_spares = len(added & previous.keys())
            to_spares = len(removed & current.keys())
            paired = len(added) == len(removed) == from_spares == to_spares == 1
            change = {
                "from_us": self.previous_us, "to_us": stamp,
                "before_kind": self.previous_kind, "kind": row["kind"],
                "before_count": len(before), "after_count": len(after),
                "added": len(added), "removed": len(removed),
                "from_spares": from_spares, "to_spares": to_spares,
                "spares_before": len(previous) - len(before), "spares_after": len(current) - len(after),
                "paired": paired, "assembly_state": row["rotation"]["assembly_state"],
                "members": row["members"], "next_complete": None,
            }
            self.changes.append(change)
            self.pending.append((change, after))
            self.unpaired |= not paired
        self.previous_us, self.previous_kind = stamp, row["kind"]
        return stop


def _waiting_issues(raw: dict, row: dict, *, recovery: bool) -> list[str]:
    """Only explicit transient states may interrupt the passive wait without ending it."""
    issues = list(row["issues"])
    if row["rotation"]["assembly_state"] in ("queued", "building", "ready"):
        issues.remove("XGW_ASSEMBLY_IDLE_UNCONFIRMED")
    if recovery and "XGW_MEMBERS_UNAVAILABLE" in issues:
        issues.remove("XGW_MEMBERS_UNAVAILABLE")
        if row["state"] == "DEGRADED":
            issues.remove("XGW_GATEWAY_NOT_HEALTHY")
    if (recovery and "XGW_MEMBERS_UNMEASURED" in issues
            and all("alive" in member and (member["alive"] is None or type(member["alive"]) is bool)
                    for member in raw["members"])):
        issues.remove("XGW_MEMBERS_UNMEASURED")
    return issues


def _valid_roster_quiet(seconds: int) -> bool:
    return type(seconds) is int and window.HEALTH_WINDOW_S <= seconds <= MAX_ROSTER_QUIET_S


def observe(*, journal: bool, wait_for_idle_start: bool = False,
            wait_for_profile_quiet: bool = False, profile_trace: bool = False,
            wait_for_recovery: bool = False, wait_for_stable_roster: bool = False,
            swap_trace: bool = False, roster_quiet_s: int | None = None,
            restart_after_completion_gap: bool = False) -> dict:
    if restart_after_completion_gap and not wait_for_stable_roster:
        raise ValueError("Completion gap restarts require stable roster observation")
    if roster_quiet_s is not None and (not wait_for_stable_roster or not _valid_roster_quiet(roster_quiet_s)):
        raise ValueError("Invalid quiet interval for stable roster observation")
    required_s = roster_quiet_s if roster_quiet_s is not None else window.HEALTH_WINDOW_S
    profile_trace = profile_trace or swap_trace
    wait_for_recovery = wait_for_recovery or wait_for_stable_roster
    roster_resets = 0
    last_roster_reset_s = None
    series = Observation()
    daemon = window.daemon_identity()
    start, wall = time.monotonic(), time.time()
    reason = None
    initial_time = initial_since = initial_roster = None
    activity = ProfileActivity(required_s) if wait_for_profile_quiet or profile_trace or wait_for_recovery else None
    trace = RosterTrace(wall) if profile_trace or wait_for_stable_roster else None
    swaps = SwapTrace(wall) if swap_trace or wait_for_stable_roster else None
    limit = IDLE_START_LIMIT if wait_for_idle_start else DURATION
    if wait_for_profile_quiet:
        limit = PROFILE_QUIET_LIMIT
    if wait_for_recovery or swap_trace:
        limit = RECOVERY_LIMIT
    if daemon is None or daemon.started > wall:
        reason = "SYSTEMD_DAEMON_STATE_UNCONFIRMED"
    else:
        for index in range(limit // INTERVAL + 1):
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
            if profile_trace:
                # This diagnostic follows failures and recoveries without
                # ever offering the resulting series as a preflight start.
                previous = activity.previous
                reason = activity.add(raw, series, elapsed)
                if reason:
                    break
                if series.timeline[-1]["kind"] == "complete":
                    trace.add(raw, series.timeline[-1], gap=series.completion_gap)
                if swaps is not None and swaps.add(raw, series.timeline[-1], previous, activity.previous):
                    break
                continue
            if not wait_for_idle_start and activity is None:
                continue
            # A fresh completion after entry is necessary even if the first snapshot was idle.
            row = series.timeline[-1]
            issues = _waiting_issues(raw, row, recovery=wait_for_recovery)
            if issues:
                reason = issues[0]
                break
            since = raw.get("since")
            if runtime.snapshot_time_state(since, raw["updated"], not_before=daemon.started) != "fresh":
                reason = "XGW_HEALTH_SINCE_UNCONFIRMED"
                break
            roster = window._member_keys(raw["members"])
            if initial_time is None:
                initial_time = max(start, series.last_seen)
                initial_since, initial_roster = since, roster
            swapped = roster != initial_roster
            if swapped and not wait_for_stable_roster:
                reason = "XGW_MEMBERS_CHANGED"
                break
            state_changed = since != initial_since
            if state_changed and (not wait_for_recovery or since < initial_since):
                reason = "XGW_HEALTH_STATE_CHANGED"
                break
            initial_since = since
            if elapsed > limit:
                reason = "XGW_PROFILE_QUIET_TIMEOUT" if activity is not None else "XGW_IDLE_START_TIMEOUT"
                break
            if activity is not None:
                # The swap itself and any repeat of its measurement must not start a new window.
                reason = activity.add(raw, series, elapsed, state_changed=state_changed or swapped,
                                      wait_swaps=swaps)
                if reason:
                    break
                if trace is not None and row["kind"] == "complete":
                    trace.add(raw, row, gap=series.completion_gap)
                if swapped:
                    initial_roster = roster
                    roster_resets += 1
                    last_roster_reset_s = round(elapsed, 3)
                if activity.current < activity.required_s:
                    continue
            if (row["kind"] == "complete" and series.last_complete_ok
                    and series.last_seen > initial_time):
                break
        else:
            if wait_for_profile_quiet or wait_for_recovery:
                reason = "XGW_PROFILE_QUIET_TIMEOUT"
            elif wait_for_idle_start:
                reason = "XGW_IDLE_START_TIMEOUT"
    end = time.time()
    restarted = daemon is not None and window.daemon_identity() != daemon
    # Keep every gap in the evidence. Only a separate, fully measured interval
    # after the last gap can start a new strict check, and only in this mode.
    fresh_segment = (restart_after_completion_gap and activity.current >= activity.required_s
                     and series.last_complete_ok and series.timeline[-1]["kind"] == "complete")
    report = series.report(reason, fresh_segment=fresh_segment)
    report["journal"] = {"status": "SKIPPED"}
    if (journal and daemon is not None and not restarted
            and (report["status"] == "OBSERVED" or report["reason"] in (
                "XGW_PROFILE_QUIET_TIMEOUT", "XGW_HEALTH_OBSERVATION_GAP"))):
        report["journal"] = rotation_counts(daemon.invocation, wall, end,
                                            include_timeline=profile_trace or wait_for_stable_roster)
        if profile_trace or wait_for_stable_roster:
            restarted = window.daemon_identity() != daemon
    if restarted:
        # A restart during either the observation or journal pagination invalidates the association.
        report = Observation().report("SYSTEMD_DAEMON_CHANGED_DURING_READ")
        report["journal"] = {"status": "SKIPPED"}
        if activity is not None:
            activity = ProfileActivity(required_s)
        swaps = None
        roster_resets, last_roster_reset_s = 0, None
    if wait_for_idle_start:
        report["idle_start_limit_s"] = limit
    if activity is not None:
        report["profile_activity"] = activity.summary()
    if wait_for_profile_quiet or wait_for_recovery:
        report["profile_quiet_limit_s"] = limit
    if wait_for_stable_roster:
        report["roster_resets"] = roster_resets
        report["last_roster_reset_s"] = last_roster_reset_s
        report["completion_gaps"] = [] if restarted else series.completion_gaps
    if profile_trace:
        report["start_fresh_check"] = False
        report["profile_trace_limit_s"] = limit
        report["roster_transitions"] = trace.changes if report["status"] == "OBSERVED" else []
    if trace is not None:
        # A timeout can still describe completed failures. Discard episodes
        # if the process, clock or roster could no longer be verified.
        keep_episodes = report["status"] == "OBSERVED" or report["reason"] == "XGW_PROFILE_QUIET_TIMEOUT"
        report["member_episodes"] = list(trace.episodes.values()) if keep_episodes else []
    if wait_for_stable_roster:
        report["swap_attempts"] = swaps.changes if swaps is not None else []
    elif swap_trace:
        report["swap_attempts"] = swaps.changes if swaps is not None and report["status"] == "OBSERVED" else []
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rotation-journal", action="store_true",
                        help="Also count visible xgw.service events in this observation")
    parser.add_argument("--roster-quiet-seconds", type=int, metavar="SECONDS",
                        help="Extend the passive quiet interval for --wait-for-stable-roster only")
    parser.add_argument("--restart-after-completion-gap", action="store_true",
                        help="Require a new full quiet interval after a gap in completed measurements")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--wait-for-idle-start", action="store_true",
                       help="Wait up to ten minutes for a fresh idle completion before a separate preflight")
    modes.add_argument("--wait-for-profile-quiet", action="store_true",
                       help="Observe profile and build changes until a quiet interval or a 30 minute timeout")
    modes.add_argument("--wait-for-recovered-quiet", action="store_true",
                       help="Wait up to 90 minutes for a fresh quiet interval after member recovery")
    modes.add_argument("--wait-for-stable-roster", action="store_true",
                       help="Restart the passive quiet interval after a verified one-for-one spare swap")
    modes.add_argument("--profile-trace", action="store_true",
                       help="Observe profiles and roster transitions for 20 minutes without requesting preflight")
    modes.add_argument("--swap-trace", action="store_true",
                       help="Trace all reads until an unpaired change and the next completion, up to 90 minutes")
    modes.add_argument("--assembly-history", nargs=2, type=int, metavar=("START", "END"),
                       help="Summarize past assembly events in a half-open Unix seconds interval")
    modes.add_argument("--profile-history", nargs=2, type=int, metavar=("START", "END"),
                       help="Count profile notices and paired build durations over one recovery observation")
    modes.add_argument("--member-history", nargs=2, type=int, metavar=("START", "END"),
                       help="Report relative times of classified events in a past interval up to one hour")
    modes.add_argument("--preparation-history", nargs=2, type=int, metavar=("START", "END"),
                       help="Match sing-box preparation failures to completed build notices in a past interval")
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Use an ordinary user for read-only observation")
    if args.restart_after_completion_gap and not args.wait_for_stable_roster:
        parser.error("--restart-after-completion-gap requires --wait-for-stable-roster")
    if args.roster_quiet_seconds is not None:
        if not args.wait_for_stable_roster or not _valid_roster_quiet(args.roster_quiet_seconds):
            parser.error(f"--roster-quiet-seconds requires --wait-for-stable-roster and a value "
                         f"from {window.HEALTH_WINDOW_S} to {MAX_ROSTER_QUIET_S}")
    history = args.assembly_history or args.profile_history or args.member_history or args.preparation_history
    if history:
        start, end = history
        limit = RECOVERY_LIMIT + INTERVAL if args.profile_history or args.preparation_history else 3600
        if args.rotation_journal or not (0 < start < end <= start + limit):
            parser.error(f"History requires a separate interval of at most {limit} seconds")
        if args.preparation_history:
            result = assembly_history(start, end, profile_history=True, include_timeline=True,
                                      preparation_history=True)
        else:
            result = assembly_history(start, end, profile_history=bool(args.profile_history),
                                      include_timeline=bool(args.member_history))
    elif args.swap_trace:
        result = observe(journal=args.rotation_journal, swap_trace=True)
    elif args.wait_for_stable_roster:
        result = observe(journal=args.rotation_journal, wait_for_stable_roster=True,
                         roster_quiet_s=args.roster_quiet_seconds,
                         restart_after_completion_gap=args.restart_after_completion_gap)
    else:
        result = observe(journal=args.rotation_journal, wait_for_idle_start=args.wait_for_idle_start,
                         wait_for_profile_quiet=args.wait_for_profile_quiet, profile_trace=args.profile_trace,
                         wait_for_recovery=args.wait_for_recovered_quiet)
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0 if result["status"] == "OBSERVED" else 3


if __name__ == "__main__":
    raise SystemExit(main())
