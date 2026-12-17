"""Capture and verify the implicit fq_codel root on the same Linux interface."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from xgw.net import cmd, lan

from docs.helpers import fq_codel_restore as restore
from docs.helpers.wan_sqm_snapshot import SYS_NET, read_link

PROC = Path("/proc")


def read_identity(interface: str, sys_net: Path, proc: Path) -> dict:
    link = read_link(sys_net, interface)
    if not link.has_device or link.index != link.lower_index:
        raise restore.SnapshotError("expected_direct_device")
    return {
        "interface": interface,
        "link": asdict(link),
        "device": str((sys_net / interface / "device").resolve(strict=True)),
        "boot_id": (proc / "sys/kernel/random/boot_id").read_text().strip(),
        "netns_inode": (proc / "self/ns/net").stat().st_ino,
    }


def _read_queue(interface: str, runner: cmd.Runner) -> restore.Queue:
    raw = runner(["tc", "-j", "-d", "qdisc", "show", "dev", interface], timeout=3)
    queue = restore.parse_queue(json.loads(raw), interface)
    if queue.handle != "0:":
        raise restore.SnapshotError("expected_implicit_root")
    return queue


def capture(
    interface: str, *, runner: cmd.Runner = cmd.run, sys_net: Path = SYS_NET, proc: Path = PROC,
) -> dict:
    if not lan.valid_interface(interface) or interface == "lo":
        raise restore.SnapshotError("invalid_interface")
    default_path = proc / "sys/net/core/default_qdisc"
    if default_path.read_text().strip() != "fq_codel":
        raise restore.SnapshotError("kernel_default_is_not_fq_codel")
    identity = read_identity(interface, sys_net, proc)
    queue = _read_queue(interface, runner)
    filters = runner(["tc", "-j", "filter", "show", "dev", interface, "root"], timeout=3)
    if json.loads(filters) != []:
        raise restore.SnapshotError("expected_empty_root_filters")
    current_queue = _read_queue(interface, runner)
    current_default = default_path.read_text().strip()
    if read_identity(interface, sys_net, proc) != identity:
        raise restore.SnapshotError("device_changed")
    if current_queue != queue or current_default != "fq_codel":
        raise restore.SnapshotError("queue_changed_during_capture")
    return {"status": "captured", "schema": 1, "identity": identity, "queue": asdict(queue)}


def verify(baseline: object, current: dict) -> None:
    if not isinstance(baseline, dict) or baseline.get("status") != "captured":
        raise restore.SnapshotError("invalid_baseline")
    if baseline.get("schema") != current["schema"]:
        raise restore.SnapshotError("invalid_baseline")
    if baseline.get("identity") != current["identity"]:
        raise restore.SnapshotError("device_changed")
    if baseline.get("queue") != current["queue"]:
        raise restore.SnapshotError("queue_changed")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interface", required=True)
    parser.add_argument("--against", type=Path)
    args = parser.parse_args()
    try:
        reading = capture(args.interface)
        if args.against is not None:
            verify(restore.read_json(args.against), reading)
            reading = {"status": "restored"}
    except restore.SnapshotError as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}))
        return 1
    except (cmd.CommandError, OSError, ValueError, RecursionError):
        print(json.dumps({"status": "blocked", "reason": "unreadable_snapshot"}))
        return 1
    print(json.dumps(reading, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
