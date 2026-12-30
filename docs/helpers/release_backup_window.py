"""Verify that the runtime stays consistent while the final rollback copy is made."""

from __future__ import annotations

import math
import time
from pathlib import Path

from . import install_code_runtime as runtime
from . import release_archive_window_readiness as window
from .release_native_audit import MOBILE_REHEARSAL


def sample_after_r5_window(
    root: Path, opening: dict, readiness: dict, *, previous: dict | None = None,
) -> dict:
    """Use the current strict R2/R5 result at both boundaries of a rollback copy.

    The caller supplies the result of its immediately preceding check. The public
    result contains counts only. The private opening still pins each member.
    """
    if readiness.get("archives") != {
        "baseline_sha256": MOBILE_REHEARSAL,
        "upgrade_sha256": window.SUBSCRIPTION_PICKER_R5_SHA256,
    }:
        raise runtime.StateError("R5_BACKUP_ARCHIVE_MISMATCH")

    gate = readiness.get("window_check")
    health = readiness.get("health_window")
    snapshot = readiness.get("snapshot")
    if not all(isinstance(value, dict) for value in (gate, health, snapshot)):
        raise runtime.StateError("R5_BACKUP_WINDOW_UNCONFIRMED")
    if (gate.get("state") != "CHECKS_PASSED" or gate.get("missing_checks") != []
            or readiness.get("blocked_by") != [] or readiness.get("daemon_snapshot") != "current"
            or health.get("stable") is not True or health.get("reason") is not None
            or health.get("required_s") != window.HEALTH_WINDOW_S
            or not all(type(health.get(key)) in (int, float) and math.isfinite(health[key])
                       and health[key] >= window.HEALTH_WINDOW_S
                       for key in ("observed_s", "measurement_span_s"))
            or snapshot.get("ready") is not True or snapshot.get("snapshot_time_state") != "fresh"
            or snapshot.get("measured_health_required") is not True):
        raise runtime.StateError("R5_BACKUP_WINDOW_UNCONFIRMED")

    members = snapshot.get("members")
    if (not isinstance(members, dict) or type(members.get("alive")) is not int
            or members["alive"] < 1 or any(type(members.get(key)) is not int or members[key] != 0
                                          for key in ("dead", "unmeasured"))):
        raise runtime.StateError("R5_BACKUP_MEMBERS_UNCONFIRMED")
    return sample(root, opening, previous=previous, expected_members=members["alive"])


def sample(
    root: Path, opening: dict, *, previous: dict | None = None, expected_members: int = 5,
) -> dict:
    """Check a local boundary after strict readiness. Neither read grants readiness."""
    identity = window.daemon_identity()
    if identity is None or identity.invocation != opening["invocation"]:
        raise runtime.StateError("SYSTEMD_DAEMON_CHANGED_DURING_BACKUP")
    raw = runtime.read_snapshot(root)
    updated = raw.get("updated")
    fresh = runtime.snapshot_time_state(updated, time.time()) == "fresh"
    issues = runtime.snapshot_reasons(raw, fresh=fresh)
    issues.extend(window._measured_health_reasons(raw, allow_checkpoint=True))
    if issues:
        raise runtime.StateError(issues[0])
    if updated < identity.started or raw.get("since") != opening["since"]:
        raise runtime.StateError("XGW_HEALTH_STATE_CHANGED")
    keys = window._member_keys(raw["members"])
    # R3 callers bind the size to the completed strict window. R2 keeps its five-member check.
    if (type(expected_members) is not int or expected_members < 1 or keys is None
            or len(keys) != expected_members or sorted(map(list, keys)) != opening["members"]):
        raise runtime.StateError("XGW_MEMBERS_CHANGED")
    builds = raw["assembly"].get("builds")
    if type(builds) is not int or builds < 0:
        raise runtime.StateError("XGW_ASSEMBLY_COUNT_UNCONFIRMED")
    observed = raw["watchdog"]["health_observed"]
    if previous is not None:
        if builds != previous["builds"]:
            raise runtime.StateError("XGW_ASSEMBLY_CHANGED_DURING_BACKUP")
        for key, stamp in (("updated", updated), ("observed", observed)):
            if runtime.snapshot_time_state(previous[key], stamp) != "fresh":
                raise runtime.StateError("XGW_BACKUP_OBSERVATION_GAP")

    if runtime.runtime(root, time.time()) != (opening["slot"], opening["port"]):
        raise runtime.StateError("XGW_ROUTE_CHANGED_DURING_BACKUP")
    settings = runtime.settings(root)
    for key in ("etc/xgw/config.toml", "etc/xgw/panel.json"):
        if settings[key] != opening["settings"][key]:
            raise runtime.StateError("XGW_SETTINGS_CHANGED")
    if previous is not None and settings != previous["settings"]:
        raise runtime.StateError("XGW_RUNTIME_CHANGED_DURING_BACKUP")
    if window.daemon_identity() != identity:
        raise runtime.StateError("SYSTEMD_DAEMON_CHANGED_DURING_BACKUP")
    # Keep the hashes and timestamps in the private rollback directory.
    return {"builds": builds, "updated": updated, "observed": observed, "settings": settings}
