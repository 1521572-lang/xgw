"""Read-only runtime checks for the XGW code-only update preflight."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
import time
import tomllib
from collections.abc import Iterable
from pathlib import Path

STATE = Path("run/xgw/singbox-generations.json")
MARKER = Path("run/xgw/singbox-managed")
BASE_CONFIG = Path("etc/xgw/sing-box/config.json")
MANAGED = ("blue", "green")
SERVICE = {"legacy": "xgw-singbox.service",
           **{slot: f"xgw-singbox-{slot}.service" for slot in MANAGED}}
ROTATION_WINDOW_SECONDS = 30 * 60
MAX_ROTATION_WINDOW_SECONDS = 24 * 60 * 60


class StateError(ValueError):
    """A stable runtime could not be confirmed."""


def optional_bytes(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        if path.is_symlink():
            raise
        return None


def settings(root: Path) -> dict[str, str]:
    required = (Path("etc/xgw/config.toml"), Path("etc/xgw/panel.json"), BASE_CONFIG)
    recorded = {path.as_posix(): hashlib.sha256((root / path).read_bytes()).hexdigest()
                for path in required}
    optional = (STATE, MARKER, *(BASE_CONFIG.with_name(f"generation-{slot}.json")
                                 for slot in MANAGED))
    for path in optional:
        data = optional_bytes(root / path)
        recorded[path.as_posix()] = "ABSENT" if data is None else hashlib.sha256(data).hexdigest()
    return recorded


def stable_slot(
    state: dict | None, marker: bytes | None, summary: dict,
    units: dict[str, tuple[str, str, int]],
) -> str:
    # Like singbox_process.read(), an absent volatile state starts in legacy.
    current = {"active": "legacy"} if state is None else state
    slot = current["active"]
    if slot not in SERVICE or summary["active"] != slot:
        raise StateError("SINGBOX_STATE_MISMATCH")
    if any(data.get("pending") is not None or data.get("draining") is not None
           or data.get("resume_managed") for data in (current, summary)):
        raise StateError("SINGBOX_TRANSITION")
    if marker != (None if slot == "legacy" else b"managed\n"):
        raise StateError("SINGBOX_MARKER_MISMATCH")
    for name, (loaded, activity, pid) in units.items():
        if name == slot:
            if loaded != "loaded" or activity != "active" or pid <= 0:
                raise StateError("SINGBOX_EXPECTED_UNIT_INACTIVE")
        elif loaded not in ("loaded", "not-found") or activity != "inactive" or pid != 0:
            raise StateError("SINGBOX_OTHER_UNIT_PRESENT")
    return slot


def unit_state(unit: str) -> tuple[str, str, int]:
    result = subprocess.run(
        ["/usr/bin/systemctl", "show", unit, "-p", "LoadState", "-p", "ActiveState",
         "-p", "MainPID"],
        capture_output=True, text=True, timeout=5, check=False,
    )
    fields = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    loaded = fields["LoadState"]
    if result.returncode and loaded != "not-found":
        raise StateError("SYSTEMD_READ_FAILED")
    return loaded, fields["ActiveState"], int(fields["MainPID"])


def runtime(root: Path, now: float) -> tuple[str, int]:
    status = json.loads((root / "run/xgw/status.json").read_bytes())
    if (status["daemon"] is not True or not 0 <= now - status["updated"] <= 180
            or status["xray"]["ok"] is not True or status["pending_restart"] is not False
            or status["capture"]["mode"] != "on"
            or status["capture"]["lifecycle"] != "connected"):
        raise StateError("XGW_STATUS_UNREADY")
    raw = optional_bytes(root / STATE)
    state = None if raw is None else json.loads(raw)
    if raw is not None and not isinstance(state, dict):
        raise StateError("SINGBOX_STATE_INVALID")
    units = {slot: unit_state(unit) for slot, unit in SERVICE.items()}
    summary = status["singbox"]["generations"]
    slot = stable_slot(state, optional_bytes(root / MARKER), summary, units)
    config = BASE_CONFIG if slot == "legacy" else BASE_CONFIG.with_name(f"generation-{slot}.json")
    if not (root / config).is_file():
        raise StateError("SINGBOX_ACTIVE_CONFIG_MISSING")
    for unit in ("xgw.service", "xgw-xray.service"):
        loaded, active, pid = unit_state(unit)
        if (loaded, active) != ("loaded", "active") or pid <= 0:
            raise StateError("XGW_UNIT_INACTIVE")
    cfg = tomllib.loads((root / "etc/xgw/config.toml").read_text(encoding="utf-8"))
    port = cfg.get("xray", {}).get("http_port", 10809)
    if type(port) is not int or not 1 <= port <= 65535:
        raise StateError("XGW_PROXY_PORT_INVALID")
    return slot, port


def rotation_details(snapshot: dict, members: list[dict], spare_count: int,
                     updated: float | None) -> dict:
    """Keep only closed sets of labels, relative times and aggregate counters."""
    from xgw.apply.rotation import RotationDecision

    selection = snapshot.get("selection")
    selection = selection if isinstance(selection, dict) else {}
    last = selection.get("last")
    assembly = snapshot.get("assembly")
    assembly = assembly if isinstance(assembly, dict) else {}
    watchdog = snapshot.get("watchdog")
    watchdog = watchdog if isinstance(watchdog, dict) else {}

    def age(timestamp):
        if updated is not None and type(timestamp) in (int, float) and 0 < timestamp <= updated:
            return round(updated - timestamp, 1)
        return None

    def count(value):
        return value if type(value) is int and 0 <= value <= spare_count else None

    ages = [age(row.get("dead_since")) for row in members if row.get("alive") is False]
    known_ages = [value for value in ages if value is not None]
    state, outcome = assembly.get("state"), assembly.get("outcome")
    phase = watchdog.get("phase")
    decision = selection.get("rotation_decision")
    allowed_decisions = tuple(item.value for item in RotationDecision)
    return {
        "dead_member_ages_known": len(known_ages),
        "oldest_dead_s": max(known_ages, default=None),
        "newest_dead_s": min(known_ages, default=None),
        "eligible_spares": count(selection.get("spares_ok")),
        "eligible_paths": count(selection.get("paths")),
        "other_eligible_paths": count(selection.get("other_paths")),
        "last_rotation_age_s": age(last.get("ts")) if isinstance(last, dict) else None,
        "assembly_state": state if state in ("idle", "queued", "building", "ready") else None,
        "assembly_outcome": outcome if outcome in (
            "api", "restart", "restart_deferred", "unchanged", "rollback", "rejected", "failed",
        ) else None,
        "watchdog_phase": phase if phase in ("checks", "complete") else None,
        "decision": (
            decision if updated is not None and phase == "complete"
            and decision in allowed_decisions else None
        ),
    }


def snapshot_time_state(updated: object, now: float, *, not_before: float | None = None) -> str:
    if updated is None:
        return "missing"
    if type(updated) not in (int, float) or (type(updated) is float and not math.isfinite(updated)):
        return "invalid"
    if updated > now:
        return "future"
    if updated < (now - 180 if not_before is None else not_before):
        return "expired"
    return "fresh"


def snapshot_reasons(snapshot: dict, *, fresh: bool) -> list[str]:
    """Report the readiness checks shared by the GUI preflight and installer."""
    from xgw.watch.states import State

    xray = snapshot.get("xray")
    capture = snapshot.get("capture")
    capture = capture if isinstance(capture, dict) else {}
    capture_on = capture.get("mode") == "on"
    pending_restart = snapshot.get("pending_restart")
    checks = {
        "XGW_SNAPSHOT_NOT_FRESH": fresh,
        "XGW_DAEMON_NOT_CONFIRMED": snapshot.get("daemon") is True,
        "XGW_GATEWAY_NOT_HEALTHY": snapshot.get("state") == State.HEALTHY,
        "XGW_XRAY_NOT_CONFIRMED": isinstance(xray, dict) and xray.get("ok") is True,
        "XGW_CAPTURE_NOT_ON": capture_on,
        "XGW_CAPTURE_NOT_CONNECTED": not capture_on or capture.get("lifecycle") == "connected",
        "XGW_RESTART_PENDING": pending_restart is not True,
        "XGW_RESTART_STATE_UNKNOWN": type(pending_restart) is bool,
    }
    return [reason for reason, passed in checks.items() if not passed]


def read_snapshot(root: Path) -> dict:
    from xgw.watch.status_snapshot import load_json_object

    snapshot = load_json_object(root / "run/xgw/status.json")
    if snapshot is None:
        raise StateError("XGW_SNAPSHOT_UNREADABLE")
    return snapshot


def snapshot_summary(snapshot: dict, now: float, *, include_rotation: bool) -> dict:
    from xgw.apply.rotation import REPLACEABLE_VERDICTS
    from xgw.watch.states import State

    updated = snapshot.get("updated")
    time_state = snapshot_time_state(updated, now)
    fresh = time_state == "fresh"
    try:
        state = State(snapshot.get("state"))
    except (TypeError, ValueError):
        state = None
    reasons = snapshot_reasons(snapshot, fresh=fresh)

    member_rows, spare_rows = snapshot.get("members"), snapshot.get("spares")
    members = [row for row in (member_rows if isinstance(member_rows, list) else [])
               if isinstance(row, dict)]
    spares = [row for row in (spare_rows if isinstance(spare_rows, list) else [])
              if isinstance(row, dict)]
    alive = sum(row.get("alive") is True for row in members)
    dead = sum(row.get("alive") is False for row in members)
    positive = sum(isinstance(row.get("verdict"), str) and row["verdict"] in REPLACEABLE_VERDICTS
                   for row in spares)
    result = {
        "ready": not reasons,
        "reasons": reasons,
        "state": state.value if state is not None else "UNKNOWN",
        "snapshot_age_s": round(now - updated, 1) if fresh else None,
        "snapshot_time_state": time_state,
        "members": {"alive": alive, "dead": dead, "unmeasured": len(members) - alive - dead},
        "spares": {"total": len(spares), "last_scan_ok_or_slow": positive},
        "replacement_unavailable_reported": bool(snapshot.get("stranded")),
    }
    if include_rotation:
        result["rotation"] = rotation_details(
            snapshot, members, len(spares), updated if fresh else None)
    return result


def gui_snapshot(root: Path, now: float | None = None, *, include_rotation: bool = False) -> dict:
    """Explain whether the last saved daemon status is ready for the GUI window."""
    snapshot = read_snapshot(root)
    return snapshot_summary(snapshot, time.time() if now is None else now,
                            include_rotation=include_rotation)


def rotation_evidence(
    root: Path, journal: Iterable[str], invocation: str, now: float | None = None,
    *, window_seconds: int = ROTATION_WINDOW_SECONDS, invocation_start_unix: int | None = None,
    projection_root: Path | None = None, include_related_changes: bool = False,
) -> dict:
    """Pair a rotation snapshot with a bounded journal window of the same invocation."""
    from .rotation_journal import summarize

    if not 0 < window_seconds <= MAX_ROTATION_WINDOW_SECONDS:
        raise ValueError("the journal window must be between 1 second and 24 hours")
    if invocation_start_unix is not None and invocation_start_unix <= 0:
        raise ValueError("the invocation start must be a positive Unix timestamp")
    snapshot = read_snapshot(root)
    result = snapshot_summary(snapshot, time.time() if now is None else now, include_rotation=True)
    result["journal"] = None
    rotation = result["rotation"]
    if result["snapshot_time_state"] != "fresh":
        rotation["decision_status"] = "snapshot_not_fresh"
        if projection_root is not None:
            result["current_projection"] = {"state": "skipped", "reason": "SNAPSHOT_NOT_FRESH"}
        return result
    selection = snapshot.get("selection")
    if rotation["watchdog_phase"] != "complete":
        rotation["decision_status"] = "watchdog_incomplete"
    elif rotation["decision"] is not None:
        rotation["decision_status"] = "reported"
    elif isinstance(selection, dict) and "rotation_decision" in selection:
        rotation["decision_status"] = "unrecognized"
    else:
        rotation["decision_status"] = "not_reported"
    updated = snapshot["updated"]
    end = int(updated * 1_000_000)
    start = end - window_seconds * 1_000_000
    requested_start = start
    if invocation_start_unix is not None:
        if updated < invocation_start_unix:
            raise StateError("XGW_SNAPSHOT_PREDATES_INVOCATION")
        start = max(start, invocation_start_unix * 1_000_000)
    result["journal"] = summarize(
        journal, invocation, window=(start, end),
        include_event_ages=True, include_restart_sections=True,
        include_related_changes=include_related_changes,
    )
    if invocation_start_unix is not None:
        result["journal"]["window"].update(
            requested_duration_s=window_seconds, clipped_to_invocation=start != requested_start,
        )
    if projection_root is not None:
        result["current_projection"] = rotation_projection(projection_root)
    return result


def rotation_projection(root: Path) -> dict:
    """Keep the plan from today's configuration separate from journal events."""
    from xgw import config
    from xgw.generator import builder
    from xgw.paths import Paths

    from .xray_restart_sections import ProjectionError, rotation_preflight

    try:
        plan = rotation_preflight(Paths(root=root.resolve()), include_automatic=True)
    except ProjectionError as error:
        return {"state": "unavailable", "reason": str(error)}
    except (OSError, ValueError, TypeError, KeyError, AttributeError,
            config.ConfigError, builder.BuildError):
        return {"state": "unavailable", "reason": "XRAY_PROJECTION_UNAVAILABLE"}
    return {"state": "projected", "plan": plan}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("settings", "runtime", "gui-snapshot", "rotation-snapshot",
                                         "rotation-evidence"))
    parser.add_argument("--root", type=Path, default=Path("/"))
    parser.add_argument("--invocation",
                        help="InvocationID to match in journalctl JSON on stdin")
    parser.add_argument("--window-seconds", type=int,
                        help="Journal window for rotation evidence, default 1800, max 86400")
    parser.add_argument("--invocation-start-unix", type=int,
                        help="Unix start time of the same xgw.service invocation")
    parser.add_argument("--projection-root", type=Path,
                        help="Compare the current rotation plan under this root")
    parser.add_argument("--include-related-changes", action="store_true",
                        help="Count rating proposals and separate rating/profile apply outcomes")
    args = parser.parse_args()
    if args.mode == "rotation-evidence":
        if not re.fullmatch(r"[a-f0-9]{32}", args.invocation or "") or args.invocation == "0" * 32:
            parser.error("rotation-evidence requires a valid --invocation")
        if (args.window_seconds is not None
                and not 0 < args.window_seconds <= MAX_ROTATION_WINDOW_SECONDS):
            parser.error("--window-seconds must be between 1 and 86400")
        if args.invocation_start_unix is not None and args.invocation_start_unix <= 0:
            parser.error("--invocation-start-unix must be positive")
    elif args.include_related_changes or any(
        value is not None for value in (args.invocation, args.window_seconds,
                                        args.invocation_start_unix, args.projection_root)
    ):
        parser.error("journal and projection options apply only to rotation-evidence")
    try:
        if args.mode == "settings":
            print(json.dumps(settings(args.root), sort_keys=True))
        elif args.mode == "runtime":
            print(*runtime(args.root, time.time()))
        else:
            if args.mode == "rotation-evidence":
                result = rotation_evidence(
                    args.root, sys.stdin, args.invocation,
                    window_seconds=(ROTATION_WINDOW_SECONDS if args.window_seconds is None
                                    else args.window_seconds),
                    invocation_start_unix=args.invocation_start_unix,
                    projection_root=args.projection_root,
                    include_related_changes=args.include_related_changes,
                )
            else:
                result = gui_snapshot(args.root, include_rotation=args.mode == "rotation-snapshot")
            print(json.dumps(result, sort_keys=True))
            return 0 if result["ready"] else 1
    except StateError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError):
        print("HOST_STATE_UNREADABLE", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
