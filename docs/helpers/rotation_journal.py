"""Count rotation and assembly messages from journalctl JSON on standard input."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterable

from xgw.apply.applier import ApplyOutcome
from xgw.engine import describe

from .background_build import log_body

UNIT = "xgw.service"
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
PREPARE_WARNING = EVENTS["generation_prepare_failed"] + " "
PREPARE_REASONS = (
    ("core_unready", "новое поколение не прошло настоящий запрос через мост: sing-box не готов"),
    ("bridge_probe_failed", "новое поколение не прошло настоящий запрос через мост"),
    ("xray_restart_required", "смена поколения потребовала бы перезапуска Xray"),
    ("config_check_failed", "новый sing-box не прошёл check"),
    ("generation_busy", "предыдущее поколение ещё завершается или API требует восстановления"),
    ("missing_baseline", "нет исходного поколения sing-box"),
    ("wireguard_conflict", "параллельная смена WireGuard не поддерживается"),
    ("run_unconfirmed", "запуск кандидата sing-box не подтверждён"),
    ("run_changed", "процесс нового поколения сменился во время проверки моста"),
    ("prepare_cancelled", "подготовка поколения была отменена"),
)


def summarize(
    lines: Iterable[str], invocation: str, *, window: tuple[int, int] | None = None,
) -> dict:
    """Count events for one invocation, optionally in a half-open microsecond interval."""
    counts = dict.fromkeys(EVENTS, 0)
    outcomes = dict.fromkeys(APPLY_MODES, 0)
    failures = dict.fromkeys((kind for kind, _ in PREPARE_REASONS), 0)
    failures["other"] = 0
    records = invalid = timestamped = 0
    missing_timestamp = outside_window = 0
    first = last = None
    last_event = None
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
        stamp = row.get("__REALTIME_TIMESTAMP")
        timestamp = (int(stamp) if isinstance(stamp, str) and 1 <= len(stamp) <= 20
                     and stamp.isascii() and stamp.isdigit() else None)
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
        if body.startswith(ROTATION_APPLY):
            value = body.removeprefix(ROTATION_APPLY)
            mode = next((mode for mode, text in OUTCOMES.items()
                         if value == text or value.startswith((text + ":", text + " ("))), None)
            if mode is not None:
                outcomes[mode] += 1
                last_event = "rotation_apply_" + mode
            continue
        event = next((name for name, prefix in EVENTS.items() if body.startswith(prefix)), None)
        if event is not None:
            counts[event] += 1
            last_event = event
            if event == "generation_prepare_failed":
                reason = body.removeprefix(PREPARE_WARNING)
                kind = next((kind for kind, text in PREPARE_REASONS if reason.startswith(text)),
                            "other")
                failures[kind] += 1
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
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--invocation", required=True, help="InvocationID of the running xgw unit")
    parser.add_argument("--window-seconds", type=int, help="Length of the journal window")
    parser.add_argument("--end-unix", type=int, help="Exclusive window end, in Unix seconds")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{32}", args.invocation) or args.invocation == "0" * 32:
        parser.error("invalid systemd invocation ID")
    window = None
    if args.window_seconds is not None or args.end_unix is not None:
        if (args.window_seconds is None or args.end_unix is None
                or not 0 < args.window_seconds <= args.end_unix):
            parser.error("--window-seconds and --end-unix require 0 < seconds <= end")
        window = ((args.end_unix - args.window_seconds) * 1_000_000, args.end_unix * 1_000_000)
    result = summarize(sys.stdin, args.invocation, window=window)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["records"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
