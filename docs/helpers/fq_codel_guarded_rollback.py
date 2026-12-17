"""Remove the experiment's CAKE root and verify the saved kernel-default fq_codel."""

from __future__ import annotations

import argparse
import json
import os
import stat
from pathlib import Path

from xgw.net import cmd, lan

from docs.helpers import fq_codel_default_capture as default
from docs.helpers import fq_codel_restore as restore

TRIAL_HANDLE = "2a:"


def read_saved(path: Path) -> object:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o077:
            raise restore.SnapshotError("expected_private_root_snapshot")
        raw = stream.read(restore.MAX_JSON_BYTES + 1)
    if len(raw) > restore.MAX_JSON_BYTES:
        raise restore.SnapshotError("input_too_large")
    return json.loads(raw)


def rollback(
    interface: str,
    saved: object,
    *,
    runner: cmd.Runner = cmd.run,
    sys_net: Path = default.SYS_NET,
    proc: Path = default.PROC,
) -> str:
    if not lan.valid_interface(interface) or interface == "lo":
        raise restore.SnapshotError("invalid_interface")
    if not isinstance(saved, dict) or saved.get("status") != "captured" or saved.get("schema") != 1:
        raise restore.SnapshotError("invalid_baseline")
    baseline = saved.get("queue")
    if not isinstance(baseline, dict) or baseline.get("handle") != "0:":
        raise restore.SnapshotError("invalid_baseline")
    restore.parse_queue(
        [{"kind": "fq_codel", "root": True, **baseline}], interface,
    )
    identity = default.read_identity(interface, sys_net, proc)
    if saved.get("identity") != identity:
        raise restore.SnapshotError("device_changed")
    default_path = proc / "sys/net/core/default_qdisc"
    if default_path.read_text().strip() != "fq_codel":
        raise restore.SnapshotError("kernel_default_is_not_fq_codel")

    def verify_current() -> None:
        default.verify(saved, default.capture(interface, runner=runner, sys_net=sys_net, proc=proc))

    data = json.loads(runner(["tc", "-j", "-d", "qdisc", "show", "dev", interface], timeout=3))
    if not isinstance(data, list) or len(data) != 1 or not isinstance(data[0], dict):
        raise restore.SnapshotError("expected_single_root")
    root = data[0]
    if root.get("root") is not True or root.get("dev", interface) != interface:
        raise restore.SnapshotError("unexpected_root")
    if root.get("kind") == "fq_codel" and root.get("handle") == "0:":
        verify_current()
        return "already_restored"
    if root.get("kind") != "cake" or root.get("handle") != TRIAL_HANDLE:
        raise restore.SnapshotError("unexpected_root")
    if any(root.get(name) for name in ("ingress_block", "egress_block", "offloaded", "hw_offload")):
        raise restore.SnapshotError("unsupported_queue_attachment")
    filters = runner(["tc", "-j", "filter", "show", "dev", interface, "root"], timeout=3)
    if json.loads(filters) != []:
        raise restore.SnapshotError("expected_empty_root_filters")
    if default.read_identity(interface, sys_net, proc) != identity:
        raise restore.SnapshotError("device_changed")
    if default_path.read_text().strip() != "fq_codel":
        raise restore.SnapshotError("kernel_default_is_not_fq_codel")

    try:
        # The kernel also checks both handle and kind in the delete request.
        runner(["tc", "qdisc", "del", "dev", interface, "root", "handle", TRIAL_HANDLE, "cake"],
               timeout=5)
    except cmd.CommandError:
        # A normal rollback may have completed while the timer was being dispatched.
        verify_current()
        return "already_restored"
    verify_current()
    return "restored"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interface", required=True)
    parser.add_argument("baseline", type=Path)
    args = parser.parse_args()
    try:
        if os.geteuid() != 0:
            raise restore.SnapshotError("requires_root")
        status = rollback(args.interface, read_saved(args.baseline))
    except restore.SnapshotError as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}))
        return 1
    except (cmd.CommandError, OSError, ValueError, RecursionError):
        print(json.dumps({"status": "blocked", "reason": "rollback_unverified"}))
        return 1
    print(json.dumps({"status": status}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
