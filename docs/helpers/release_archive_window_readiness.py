"""Compare an accepted release archive, installed files, and the latest gateway snapshot."""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from xgw.install import UNIT_FILES

from . import install_code_readiness as files
from . import install_code_runtime as runtime
from .release_archive_gui import prepare_archive

SYSTEMD_FRAGMENTS = {
    "xgw.service": "xgw.service",
    "xgw-net.service": "xgw-net.service",
    "xgw-core.service": "xgw-core.service",
    "xgw-core-recover@xray.service": "xgw-core-recover@.service",
    "xgw-core-recover@sing-box.service": "xgw-core-recover@.service",
}
SYSTEMD_PROPERTIES = ("LoadState", "FragmentPath", "DropInPaths", "NeedDaemonReload")
DAEMON_PROPERTIES = ("LoadState", "ActiveState", "InvocationID", "MainPID")
SYSTEMD_BLOCKERS = {
    "unconfirmed": "SYSTEMD_UNIT_STATE_UNCONFIRMED",
    "fragment_mismatch": "SYSTEMD_UNIT_FRAGMENT_MISMATCH",
    "drop_ins": "SYSTEMD_UNIT_OVERRIDES_PRESENT",
    "reload_pending": "SYSTEMD_RELOAD_PENDING",
}


class DaemonIdentity(NamedTuple):
    invocation: str
    pid: int
    started: float


def _unit_properties(unit: str, properties: tuple[str, ...]) -> dict[str, str]:
    output = subprocess.check_output(
        ["systemctl", "--system", "--no-pager", "show", "--all",
         "--property=" + ",".join(properties), "--", unit],
        text=True, timeout=5, stderr=subprocess.PIPE,
    )
    return dict(line.split("=", 1) for line in output.splitlines())


def systemd_registration() -> dict:
    issues: dict[str, list[str]] = {key: [] for key in SYSTEMD_BLOCKERS}
    for unit, fragment in SYSTEMD_FRAGMENTS.items():
        try:
            values = _unit_properties(unit, SYSTEMD_PROPERTIES)
        except (OSError, ValueError, subprocess.SubprocessError):
            issues["unconfirmed"].append(unit)
            continue
        if (values.keys() != set(SYSTEMD_PROPERTIES) or values["LoadState"] != "loaded"
                or values["NeedDaemonReload"] not in ("no", "yes")):
            issues["unconfirmed"].append(unit)
            continue
        if values["FragmentPath"] != str(Path("/") / files.SYSTEMD / fragment):
            issues["fragment_mismatch"].append(unit)
        if values["DropInPaths"]:
            issues["drop_ins"].append(unit)
        if values["NeedDaemonReload"] == "yes":
            issues["reload_pending"].append(unit)
    affected = {unit for names in issues.values() for unit in names}
    return {"checked": len(SYSTEMD_FRAGMENTS), "confirmed": len(SYSTEMD_FRAGMENTS) - len(affected),
            **issues}


def daemon_identity() -> DaemonIdentity | None:
    try:
        values = _unit_properties("xgw.service", DAEMON_PROPERTIES)
        if (values.keys() != set(DAEMON_PROPERTIES)
                or (values["LoadState"], values["ActiveState"]) != ("loaded", "active")):
            return None
        invocation = values["InvocationID"]
        pid = int(values["MainPID"])
        if not re.fullmatch(r"[a-f0-9]{32}", invocation) or invocation == "0" * 32 or pid <= 0:
            return None
        # Read the raw realtime timestamp in microseconds so a restart within the same
        # second cannot make the previous process's snapshot look current.
        started = subprocess.check_output(
            ["busctl", "--system", "--no-pager", "get-property", "org.freedesktop.systemd1",
             "/org/freedesktop/systemd1/unit/xgw_2eservice", "org.freedesktop.systemd1.Service",
             "ExecMainStartTimestamp"],
            text=True, timeout=5, stderr=subprocess.PIPE,
        )
        stamp = re.fullmatch(r"t ([0-9]+)", started.strip())
        since = int(stamp[1]) if stamp else 0
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    if not 0 < since < 2**64 - 1:
        return None
    return DaemonIdentity(invocation, pid, since / 1_000_000)


def assess(baseline: Path, source: Path, root: Path, *, inspect_systemd: bool = False) -> dict:
    installed = files.readiness(baseline, source, root)
    units = files.registered_units(source, root, list(UNIT_FILES), baseline=baseline)
    bundle = files.release_bundle_status(source, root)
    registration = systemd_registration() if inspect_systemd else None
    before = daemon_identity() if inspect_systemd else None
    try:
        raw = runtime.read_snapshot(root)
    except runtime.StateError:
        raw = None
    after = daemon_identity() if inspect_systemd else None
    now = time.time()
    snapshot = (runtime.snapshot_summary(raw, now, include_rotation=True) if raw is not None
                else {"ready": False, "reasons": ["XGW_SNAPSHOT_UNREADABLE"]})
    reasons = []
    if installed["state"] != "BASELINE":
        reasons.append("BASELINE_FILES_NOT_MATCHED")
    if bundle["source"] != "VALID" or bundle["target"] not in ("ABSENT", "MATCH"):
        reasons.append("RELEASE_BUNDLE_BLOCKED")
    if units["missing"] or units["differences"]["installed_unreadable"]:
        reasons.append("REGISTERED_UNITS_INCOMPLETE")
    reasons.extend(snapshot["reasons"])
    result = {
        "installed": installed,
        "registered_units": units,
        "release_bundle": bundle,
        "snapshot": snapshot,
        "blocked_by": reasons,
    }
    if inspect_systemd:
        result["systemd"] = registration
        reasons.extend(reason for key, reason in SYSTEMD_BLOCKERS.items() if registration[key])
        if before is None or after is None or before.started > now or after.started > now:
            result["daemon_snapshot"] = "unconfirmed"
            reasons.append("SYSTEMD_DAEMON_STATE_UNCONFIRMED")
        elif before != after:
            result["daemon_snapshot"] = "changed"
            reasons.append("SYSTEMD_DAEMON_CHANGED_DURING_READ")
        elif snapshot.get("snapshot_time_state") != "fresh":
            result["daemon_snapshot"] = "not_fresh"
        elif raw["updated"] < before.started:
            result["daemon_snapshot"] = "previous"
            reasons.append("XGW_SNAPSHOT_PREDATES_DAEMON")
        else:
            result["daemon_snapshot"] = "current"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--sha256", required=True, help="digest from the accepted report")
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--systemd", action="store_true",
                        help="Also read effective systemd units on the current system")
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Use an ordinary user for this read-only check")
    if not re.fullmatch(r"[a-f0-9]{64}", args.sha256):
        parser.error("Use the full SHA-256 from the accepted report")
    if args.systemd and args.root.resolve() != Path("/"):
        parser.error("--systemd requires the current system root")
    try:
        with TemporaryDirectory(prefix="xgw-release-window-") as work:
            dest = Path(work)
            with redirect_stdout(sys.stderr):
                prepare_archive(args.archive, args.sha256, dest)
            result = assess(args.baseline, dest / "xgw", args.root, inspect_systemd=args.systemd)
    except (OSError, ValueError) as error:
        print(f"READINESS=ERROR {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
