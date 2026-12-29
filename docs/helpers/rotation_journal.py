"""Count rotation and assembly messages from journalctl JSON on standard input."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from xgw.apply.applier import ApplyOutcome
from xgw.engine import describe
from xgw.generator.diff import RESTART_SECTIONS
from xgw.watch.states import State

from .background_build import log_body

UNIT = "xgw.service"
HEALTH_STATES = frozenset(state.value for state in State)
# The notifier repeats the destination as the event kind. Ignore free-form detail.
HEALTH_TRANSITION = re.compile(r"^(\w+): (\w+) → \1: ")
EVENTS = {
    "build_started": "сборка конфига начата —",
    "build_discarded": "устаревшая сборка конфига отброшена без применения",
    "build_finished": "конфиг собран в фоне за ",
    "generation_prepare_failed": "подготовка поколения sing-box не выполнена:",
    "generation_changed": "поколение sing-box сменено:",
    "watchdog_error": "шаг watchdog завершился ошибкой",
    "rotation_committed": "rotation: замена участников:",
    "rotation_build_error": "config: замена участника:",
}
ROTATION_APPLY = "apply: замена участника: "
APPLY_MODES = ("api", "restart", "restart_deferred", "rejected", "rollback", "failed")
OUTCOMES = {mode: describe(ApplyOutcome(mode)) for mode in APPLY_MODES}
RATING_PROPOSAL = "rotation: в работу — "
RELATED_APPLY = {
    "apply: перестановка по рейтингу: ": "rating_rebalance_apply",
    "apply: профиль обхода: ": "profile_apply",
}
RELATED_OUTCOMES = {**OUTCOMES, "unchanged": describe(ApplyOutcome("unchanged"))}
# _report() includes the build reason before the outcome. Keep unknown text
# private even when it contains a recognizable outcome or another prefix.
APPLY_SOURCES = {
    ROTATION_APPLY: "rotation",
    **RELATED_APPLY,
    "apply: обновление подписки: ": "subscription",
    "apply: изменение настроек: ": "settings",
    "apply: отложенный перезапуск: ": "pending_restart",
    "apply: смена резервного сервера: ": "reserve",
    "apply: перевод запасного в работу: ": "promotion",
    "apply: замена придушенного участника: ": "throttled",
    "apply: смена адреса проб ядра: ": "probe_target",
    "apply: свой сервер устройства: ": "device",
    "apply: появился Docker: контейнерам нужен inbound TUN: ": "docker_tun",
    "apply: конфиг sing-box (окно перезапуска): ": "singbox_window",
    "apply: sing-box снова работает: ": "singbox_recovered",
    "apply: sing-box не поднимается: ": "singbox_failed",
    "apply: Возврат к поколениям sing-box: ": "singbox_generation",
    "apply: zapret2: маршрут: ": "zapret2_route",
    "apply: YouTube: выход для видео: ": "youtube_route",
}
PREPARE_WARNING = EVENTS["generation_prepare_failed"] + " "
PREPARE_ABORT = "поколение sing-box не подготовлено; прежнее сохранено"
PREPARE_SOURCES = {
    f"config: {prefix.removeprefix('apply: ')}{PREPARE_ABORT}": source
    for prefix, source in APPLY_SOURCES.items()
}
XRAY_RESTART_REQUIRED = "смена поколения потребовала бы перезапуска Xray"
XRAY_RESTART_SECTION_LABELS = {
    **{f"секция {name}": name for name in (*RESTART_SECTIONS, "dns")},
    "основные inbounds": "inbounds",
    "основные outbounds": "outbounds",
}
PREPARE_RETRY_US = 60_000_000  # The DEGRADED retry interval used by the daemon.
PREPARE_REASONS = (
    ("core_unready", "новое поколение не прошло настоящий запрос через мост: sing-box не готов"),
    ("bridge_probe_failed", "новое поколение не прошло настоящий запрос через мост"),
    ("xray_restart_required", XRAY_RESTART_REQUIRED),
    ("config_check_failed", "новый sing-box не прошёл check"),
    ("generation_busy", "предыдущее поколение ещё завершается или API требует восстановления"),
    ("missing_baseline", "нет исходного поколения sing-box"),
    ("wireguard_conflict", "параллельная смена WireGuard не поддерживается"),
    ("run_unconfirmed", "запуск кандидата sing-box не подтверждён"),
    ("run_changed", "процесс нового поколения сменился во время проверки моста"),
    ("prepare_cancelled", "подготовка поколения была отменена"),
)


def _timestamp(value: object) -> int | None:
    if isinstance(value, str) and 1 <= len(value) <= 20 and value.isascii() and value.isdigit():
        return int(value)
    return None


@dataclass
class _RotationErrorSpacing:
    previous: tuple[str, int] | None = None
    comparable_gaps: int = 0
    under_60_seconds: int = 0
    missing_clock: int = 0
    clock_regressions: int = 0
    boot_changes: int = 0
    min_gap_us: int | None = None
    max_gap_us: int | None = None

    def observe(self, row: dict) -> None:
        boot = row.get("_BOOT_ID")
        stamp = _timestamp(row.get("__MONOTONIC_TIMESTAMP"))
        if not isinstance(boot, str) or not re.fullmatch(r"[a-f0-9]{32}", boot) or stamp is None:
            self.missing_clock += 1
            self.previous = None
            return
        previous, self.previous = self.previous, (boot, stamp)
        if previous is None:
            return
        if previous[0] != boot:
            self.boot_changes += 1
            return
        gap = stamp - previous[1]
        if gap < 0:
            self.clock_regressions += 1
            self.previous = None
            return
        self.comparable_gaps += 1
        self.under_60_seconds += gap < PREPARE_RETRY_US
        self.min_gap_us = gap if self.min_gap_us is None else min(self.min_gap_us, gap)
        self.max_gap_us = gap if self.max_gap_us is None else max(self.max_gap_us, gap)

    def summary(self) -> dict:
        return {
            "comparable_gaps": self.comparable_gaps,
            "under_60_seconds": self.under_60_seconds,
            "missing_clock": self.missing_clock,
            "clock_regressions": self.clock_regressions,
            "boot_changes": self.boot_changes,
            "min_gap_us": self.min_gap_us,
            "max_gap_us": self.max_gap_us,
        }


def _profile_notice(body: str) -> str | None:
    """Classify daemon notices by their action, never by the private server label."""
    if not body.startswith(("profile: ", "fragment: ")):
        return None
    _, separator, action = body.partition(") ")
    if not separator:
        return "other"
    if action.startswith("в работе не отвечает"):
        return "member_failure"
    if action.startswith("не отвечает на профиле «") and "» — пробую «" in action:
        return "next_trial"
    if action.startswith("не отвечает ни на одном профиле — возвращён «"):
        return "exhausted"
    if action.startswith("на профиле «") and "» не отвечает — возвращён «" in action:
        return "failed_recheck"
    if action.startswith("отвечает на профиле «") and "» — он закреплён " in action:
        return "kept"
    if action.startswith(("отвечает и на профиле «", "отвечает и без ")):
        return "base_restored"
    if action.startswith(("отвечает только с дроблением ", "отвечает только с нарезкой ")):
        return "kept"
    if action.startswith(("не отвечает и с дроблением ", "без дробления ", "без нарезки ")):
        # Older Xray notices do not distinguish a failed recheck from an exhausted ladder.
        return "fragment_return"
    return "other"


class _AssemblyIntervals:
    """Pair only visible build boundaries. Log gaps are not a health window."""

    def __init__(self):
        self.started = self.closed = self.last_stamp = None
        self.source = None
        self.gaps = []
        self.pairs = {}
        self.unpaired = self.ambiguous = self.regressions = 0
        self.durations = {"build_finished": [], "build_discarded": []}
        self.after_discard = []
        self.last_close = None

    def observe(self, stamp: int, event: str | None, source: str | None) -> None:
        if self.last_stamp is not None and stamp < self.last_stamp:
            self.regressions += 1
            self.started = self.closed = None
        self.last_stamp = stamp
        if event == "build_started":
            if self.started is not None:
                self.unpaired += 1
            if self.closed is not None:
                self.gaps.append(stamp - self.closed)
                if self.last_close == "build_discarded":
                    self.after_discard.append(stamp - self.closed)
            self.started, self.closed, self.source = stamp, None, None
        elif event in ("build_finished", "build_discarded"):
            if self.started is None:
                self.unpaired += 1
                self.closed = None
                return
            if event == "build_finished":
                label = self.source or "unknown"
                self.pairs[label] = self.pairs.get(label, 0) + 1
            self.durations[event].append(stamp - self.started)
            self.last_close = event
            self.started, self.closed = None, stamp
        elif source is not None and self.started is not None:
            self.source = source if self.source is None else "ambiguous"
            if self.source == "ambiguous":
                self.ambiguous += 1

    def summary(self) -> dict:
        return {
            "finished_by_source": self.pairs, "unpaired_boundaries": self.unpaired,
            "open_at_end": self.started is not None, "ambiguous_applies": self.ambiguous,
            "clock_regressions": self.regressions, "gaps": len(self.gaps),
            "gaps_at_least_300s": sum(gap >= 300_000_000 for gap in self.gaps),
            "min_gap_us": min(self.gaps, default=None), "max_gap_us": max(self.gaps, default=None),
        }

    def activity(self) -> dict:
        """Only paired durations and interior gaps count. Edges remain unknown."""
        durations = {
            outcome: {"count": len(values), "total_us": sum(values),
                      "min_us": min(values, default=None), "max_us": max(values, default=None)}
            for outcome, values in self.durations.items()
        }
        return {
            "durations": durations,
            "gap_buckets": {
                "under_60s": sum(gap < 60_000_000 for gap in self.gaps),
                "from_60_to_under_300s": sum(60_000_000 <= gap < 300_000_000 for gap in self.gaps),
                "at_least_300s": sum(gap >= 300_000_000 for gap in self.gaps),
            },
            "after_discard": {"count": len(self.after_discard),
                              "max_gap_us": max(self.after_discard, default=None)},
        }


def _xray_restart_labels(reason: str) -> set[str | None]:
    prefix = XRAY_RESTART_REQUIRED + ": "
    if not reason.startswith(prefix):
        return {None}
    return {XRAY_RESTART_SECTION_LABELS.get(label.strip())
            for label in reason.removeprefix(prefix).split(",")}


def _apply_mode(value: str, descriptions: dict[str, str]) -> str | None:
    return next((mode for mode, text in descriptions.items()
                 if value == text or value.startswith((text + ":", text + " ("))), None)


def _preparation_history(timeline: list[dict]) -> dict:
    """Attribute a refusal only to a visible, unambiguous build with a terminal notice.

    A rating proposal alone is insufficient. A newer request can replace it before
    preparation, and a failed resume can still be followed by a normal apply.
    """
    attempts = []
    started = None
    pending = []
    applied = False
    previous = None
    for row in timeline:
        stamp = row["offset_us"]
        if previous is not None and stamp < previous:
            return {"status": "CLOCK_REGRESSION", "attempts": [], "by_source": {}}
        previous = stamp
        event = row["event"]
        if event == "build_started":
            started, pending, applied = stamp, [], False
        elif event == "generation_prepare_failed":
            attempt = {"start_us": started, "failed_us": stamp, "terminal_us": None,
                       "source": None, "outcome": "unconfirmed"}
            attempts.append(attempt)
            if started is not None:
                pending.append(attempt)
        elif event == "apply" and started is not None:
            applied = True
        elif event in ("build_finished", "build_discarded", "preparation_aborted"):
            for attempt in pending:
                attempt["terminal_us"] = stamp
                if event == "build_discarded":
                    attempt["outcome"] = "discarded"
                elif event == "build_finished":
                    attempt["outcome"] = "finished"
                elif len(pending) == 1 and not applied and row["source"] != "other":
                    attempt.update(outcome="aborted", source=row["source"])
            started, pending, applied = None, [], False
    return {
        "status": "OBSERVED", "attempts": attempts,
        "by_source": dict(Counter(item["source"] for item in attempts if item["source"])),
    }


def summarize(
    lines: Iterable[str], invocation: str, *, window: tuple[int, int] | None = None,
    include_spacing: bool = False, include_event_ages: bool = False,
    include_restart_sections: bool = False, include_related_changes: bool = False,
    include_apply_sources: bool = False, include_assembly_intervals: bool = False,
    include_profile_history: bool = False, include_timeline: bool = False,
    include_preparation_history: bool = False,
) -> dict:
    """Count events for one invocation, optionally in a half-open microsecond interval."""
    if include_event_ages and window is None:
        raise ValueError("event ages require a fixed window")
    if (include_timeline or include_preparation_history) and window is None:
        raise ValueError("timeline requires a fixed window")
    if (include_assembly_intervals or include_profile_history) and window is None:
        raise ValueError("assembly intervals require a fixed window")
    intervals = _AssemblyIntervals() if include_assembly_intervals or include_profile_history else None
    notices = Counter()
    latest = dict.fromkeys((*EVENTS, "xray_restart_required")) if include_event_ages else None
    counts = dict.fromkeys(EVENTS, 0)
    outcomes = dict.fromkeys(APPLY_MODES, 0)
    failures = dict.fromkeys((kind for kind, _ in PREPARE_REASONS), 0)
    failures["other"] = 0
    restart_sections = dict.fromkeys(XRAY_RESTART_SECTION_LABELS.values(), 0)
    unclassified_restart_records = 0
    records = invalid = timestamped = 0
    missing_timestamp = outside_window = 0
    first = last = None
    last_event = None
    spacing = _RotationErrorSpacing() if include_spacing else None
    related_applies = (
        {name: dict.fromkeys((*RELATED_OUTCOMES, "unknown"), 0)
         for name in RELATED_APPLY.values()} if include_related_changes else None
    )
    rating_proposals = 0
    sources: dict[str, dict[str, int]] = {}
    classify_applies = (include_apply_sources or include_timeline or include_preparation_history
                        or intervals is not None)
    timeline = []
    failure_timeline = [] if include_timeline and include_restart_sections else None
    for line in lines:
        try:
            row = json.loads(line)
        except (ValueError, RecursionError):
            invalid += 1
            continue
        if (not isinstance(row, dict) or row.get("_SYSTEMD_UNIT") != UNIT
                or row.get("_SYSTEMD_INVOCATION_ID") != invocation
                or not isinstance(row.get("MESSAGE"), str)):
            continue
        timestamp = _timestamp(row.get("__REALTIME_TIMESTAMP"))
        if window is not None:
            if timestamp is None:
                missing_timestamp += 1
                continue
            if not window[0] <= timestamp < window[1]:
                outside_window += 1
                continue
        records += 1
        if timestamp is not None:
            timestamped += 1
            first = timestamp if first is None else min(first, timestamp)
            last = timestamp if last is None else max(last, timestamp)
        body = log_body(row["MESSAGE"])
        if failure_timeline is not None and (match := HEALTH_TRANSITION.match(body)):
            current, previous = match.groups()
            if previous in HEALTH_STATES and current in HEALTH_STATES and previous != current:
                failure_timeline.append({
                    "offset_us": timestamp - window[0], "event": "health_transition",
                    "previous": previous, "current": current,
                })
        if include_profile_history:
            action = _profile_notice(body)
            if action is not None:
                notices[action] += 1
        source = None
        if classify_applies and body.startswith("apply: "):
            source, outcome = "other", "unknown"
            for prefix, label in APPLY_SOURCES.items():
                if body.startswith(prefix):
                    source = label
                    mode = _apply_mode(body.removeprefix(prefix), RELATED_OUTCOMES)
                    outcome = mode or "unknown"
                    break
            bucket = sources.setdefault(source, {})
            bucket[outcome] = bucket.get(outcome, 0) + 1
        event = next((name for name, prefix in EVENTS.items() if body.startswith(prefix)), None)
        if include_timeline or include_preparation_history:
            # Only relative times and classified labels leave the journal reader.
            if include_preparation_history and body.startswith("config: ") and body.endswith(PREPARE_ABORT):
                timeline.append({"offset_us": timestamp - window[0], "event": "preparation_aborted",
                                 "source": PREPARE_SOURCES.get(body, "other")})
            elif source is not None:
                timeline.append({"offset_us": timestamp - window[0], "event": "apply",
                                 "source": source, "outcome": outcome})
            elif event is not None or body.startswith(RATING_PROPOSAL):
                timeline.append({"offset_us": timestamp - window[0],
                                 "event": event or "rating_rebalance_proposed"})
        if intervals is not None:
            intervals.observe(timestamp, event, source)
        if related_applies is not None:
            if body.startswith(RATING_PROPOSAL):
                rating_proposals += 1
            for prefix, name in RELATED_APPLY.items():
                if body.startswith(prefix):
                    mode = _apply_mode(body.removeprefix(prefix), RELATED_OUTCOMES)
                    related_applies[name][mode or "unknown"] += 1
                    break
        if body.startswith(ROTATION_APPLY):
            value = body.removeprefix(ROTATION_APPLY)
            mode = _apply_mode(value, OUTCOMES)
            if mode is not None:
                outcomes[mode] += 1
                last_event = "rotation_apply_" + mode
            continue
        if event is not None:
            counts[event] += 1
            last_event = event
            kind = None
            if event == "generation_prepare_failed":
                reason = body.removeprefix(PREPARE_WARNING)
                kind = next((kind for kind, text in PREPARE_REASONS if reason.startswith(text)),
                            "other")
                failures[kind] += 1
                if failure_timeline is not None:
                    failure_timeline.append({
                        "offset_us": timestamp - window[0], "event": event, "reason": kind,
                    })
                if include_restart_sections and kind == "xray_restart_required":
                    labels = _xray_restart_labels(reason)
                    if failure_timeline is not None:
                        failure_timeline[-1].update(
                            sections=sorted(label for label in labels if label is not None),
                            unclassified_section=None in labels,
                        )
                    for section in labels:
                        if section is None:
                            unclassified_restart_records += 1
                        else:
                            restart_sections[section] += 1
            if latest is not None and timestamp is not None:
                latest[event] = max(latest[event] or 0, timestamp)
                if kind == "xray_restart_required":
                    latest[kind] = max(latest[kind] or 0, timestamp)
            if event == "rotation_build_error" and spacing is not None:
                spacing.observe(row)
    result = {
        "records": records, "invalid_json": invalid, "timestamped_records": timestamped,
        "record_span_s": round((last - first) / 1_000_000, 1) if timestamped >= 2 else None,
        "events": counts, "rotation_apply": outcomes, "generation_prepare_failures": failures,
        "last_recognized_event": last_event,
    }
    if window is not None:
        result["window"] = {
            "duration_s": (window[1] - window[0]) // 1_000_000,
            "outside_records": outside_window,
            "records_without_timestamp": missing_timestamp,
        }
        if latest is not None:
            end = window[1]
            result["window"]["oldest_record_age_us"] = end - first if first is not None else None
            result["window"]["newest_record_age_us"] = end - last if last is not None else None
            result["last_event_age_us"] = {
                name: end - stamp if stamp is not None else None for name, stamp in latest.items()
            }
    if spacing is not None:
        result["rotation_build_error_spacing"] = spacing.summary()
    if include_restart_sections:
        result["xray_restart_required_sections"] = {
            "counts": restart_sections,
            "unclassified_records": unclassified_restart_records,
        }
    if related_applies is not None:
        result["related_changes"] = {"rating_rebalance_proposals": rating_proposals,
                                     **related_applies}
    if include_apply_sources:
        result["apply_sources"] = sources
    if include_timeline:
        result["timeline"] = timeline
    if include_preparation_history:
        result["preparation_history"] = _preparation_history(timeline)
    if failure_timeline is not None:
        result["failure_timeline"] = failure_timeline
    if intervals is not None:
        result["assembly_intervals"] = intervals.summary()
    if include_profile_history:
        result["profile_history"] = {**intervals.activity(), "notices": dict(notices)}
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--invocation", required=True, help="InvocationID of the running xgw unit")
    parser.add_argument("--window-seconds", type=int, help="Length of the journal window")
    parser.add_argument("--end-unix", type=int, help="Exclusive window end, in Unix seconds")
    parser.add_argument("--include-spacing", action="store_true",
                        help="Measure the time between rotation build errors on the same boot")
    parser.add_argument("--include-event-ages", action="store_true",
                        help="Measure the age of the latest events relative to the window end")
    parser.add_argument("--include-restart-sections", action="store_true",
                        help="Count known config sections in Xray restart requirements")
    parser.add_argument("--include-related-changes", action="store_true",
                        help="Count rating proposals and separate rating/profile apply outcomes")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{32}", args.invocation) or args.invocation == "0" * 32:
        parser.error("invalid systemd invocation ID")
    window = None
    if args.window_seconds is not None or args.end_unix is not None:
        if (args.window_seconds is None or args.end_unix is None
                or not 0 < args.window_seconds <= args.end_unix):
            parser.error("--window-seconds and --end-unix require 0 < seconds <= end")
        window = ((args.end_unix - args.window_seconds) * 1_000_000, args.end_unix * 1_000_000)
    if args.include_event_ages and window is None:
        parser.error("--include-event-ages requires --window-seconds and --end-unix")
    result = summarize(
        sys.stdin, args.invocation, window=window, include_spacing=args.include_spacing,
        include_event_ages=args.include_event_ages,
        include_restart_sections=args.include_restart_sections,
        include_related_changes=args.include_related_changes,
    )
    print(json.dumps(result, sort_keys=True))
    return 0 if result["records"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
