"""Verify that the runtime stays consistent while the final rollback copy is made."""

from __future__ import annotations

import time
from pathlib import Path

from . import install_code_runtime as runtime
from . import release_archive_window_readiness as window


def sample(root: Path, opening: dict, *, previous: dict | None = None) -> dict:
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
    if keys is None or len(keys) != 5 or sorted(map(list, keys)) != opening["members"]:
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
