"""Check shutdown evidence from one disposable Noble VM run."""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Iterable
from pathlib import Path

POWER_DOWN = re.compile(r"(?:^|\]\s*)reboot: Power down\s*$")
DISK_ERROR = re.compile(
    r"\bI/O error(?:,| on)\s+dev\s+[a-z0-9._-]+\b",
    re.IGNORECASE,
)


def shutdown_evidence(lines: Iterable[str], qemu_exit: int, image_check_exit: int) -> dict:
    power_down = False
    before_power_down = after_power_down = 0
    for line in lines:
        if POWER_DOWN.search(line):
            power_down = True
        if DISK_ERROR.search(line):
            if power_down:
                after_power_down += 1
            else:
                before_power_down += 1

    reasons = []
    if not power_down:
        reasons.append("POWER_DOWN_MISSING")
    if before_power_down or after_power_down:
        reasons.append("GUEST_DISK_IO_ERROR")
    if qemu_exit:
        reasons.append("QEMU_EXIT_FAILED")
    if image_check_exit:
        reasons.append("IMAGE_CHECK_FAILED")
    return {
        "state": "FAIL" if reasons else "PASS",
        "reasons": reasons,
        "guest_power_down": power_down,
        "disk_io_errors_before_power_down": before_power_down,
        "disk_io_errors_after_power_down": after_power_down,
        "qemu_exit": qemu_exit,
        "image_check_exit": image_check_exit,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial-log", type=Path, required=True)
    parser.add_argument("--qemu-exit", type=int, required=True)
    parser.add_argument("--image-check-exit", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        with args.serial_log.open(encoding="utf-8", errors="replace") as serial:
            result = shutdown_evidence(serial, args.qemu_exit, args.image_check_exit)
    except OSError:
        print(json.dumps({"state": "BLOCKED", "reasons": ["SERIAL_LOG_UNREADABLE"]}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result["state"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
