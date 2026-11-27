"""Observe the sing-box topology during the bounded Standalone return trial."""

import argparse
import json
import subprocess
import time
from pathlib import Path

from xgw.apply import singbox_process as processes
from xgw.paths import Paths

STOPPED = ("inactive", "failed")
POLL_SECONDS = 2


def project(state, marker, units):
    active = state["active"]
    return {
        "active": active, "marker": marker,
        "pending": bool(state["pending"]), "draining": bool(state["draining"]),
        "resume_managed": processes.resume_requested(state),
        "stale_resume_managed": active in processes.SLOTS and state.get("resume_managed") is True,
        "standalone_stopping": state.get("standalone_stopping") is True,
        "units": units,
    }


def ready(wanted, sample):
    if wanted == "observed":
        return True
    active, units = sample["active"], sample["units"]
    if sample["pending"] or sample["standalone_stopping"]:
        return False
    if wanted in ("legacy_resume", "paused"):
        if (active != "legacy" or sample["marker"] or not sample["resume_managed"]
                or sample["draining"]):
            return False
        if wanted == "legacy_resume":
            return units.get(processes.LEGACY) == "active"
        return all(value in STOPPED for value in units.values())
    if (active not in processes.SLOTS or not sample["marker"]
            or units.get(processes.unit(active)) != "active"):
        return False
    if wanted == "managed":
        return True
    return not sample["draining"] and all(
        name == processes.unit(active) or value in STOPPED for name, value in units.items())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wanted", choices=("observed", "legacy_resume", "paused", "managed",
                                          "stable"))
    max_wait = processes.DRAIN_SECONDS + 60
    parser.add_argument("seconds", type=int, choices=range(1, max_wait + 1),
                        metavar=f"1..{max_wait}")
    args = parser.parse_args()
    paths = Paths(Path("/"))
    deadline = time.monotonic() + args.seconds
    last = None
    while True:
        listing = subprocess.check_output(
            ["systemctl", "list-units", "--type=service", "--all", "--plain", "--no-legend",
             "--no-pager", "xgw-singbox*.service"], timeout=8, text=True,
        )
        units = {row[0]: row[2] for row in map(str.split, listing.splitlines()) if len(row) >= 3}
        state = json.loads(processes.state_path(paths).read_bytes())
        sample = project(state, processes.marker_path(paths).is_file(), units)
        old = state["draining"]
        sample["drain_slot"] = old["slot"] if old else None
        sample["drain_phase"] = processes.drain_phase(paths, old, now=time.monotonic())
        if sample != last:
            print(json.dumps(sample, sort_keys=True), flush=True)
            last = sample
        if ready(args.wanted, sample):
            return 0
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        # Read once more at the deadline, even if the remaining window is shorter than a poll.
        time.sleep(min(POLL_SECONDS, remaining))
    raise SystemExit("topology_not_confirmed")


if __name__ == "__main__":
    raise SystemExit(main())
