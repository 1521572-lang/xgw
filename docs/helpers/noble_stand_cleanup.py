"""Verify that the disposable systemd-nspawn stand has released its resources."""

import argparse
import json
import subprocess
import time
from pathlib import Path

NAME = "xgwm"
SCOPE = f"machine-{NAME}.scope"
NETWORK_NAMES = (f"{NAME}-inet", f"{NAME}-lan")
LINK_NAMES = (f"{NAME}-wan", f"{NAME}-lan")
MOUNT_ESCAPES = str.maketrans({" ": r"\040", "\t": r"\011", "\n": r"\012", "\\": r"\134"})


def _rows(*command: str) -> list[list[str]]:
    result = subprocess.run(command, capture_output=True, text=True, check=True, timeout=5)
    return [line.split() for line in result.stdout.splitlines() if line.strip()]


def remaining_resources(root: Path) -> list[str]:
    resources = []
    if any(row[0] == NAME for row in _rows("machinectl", "--no-legend", "--no-pager", "list")):
        resources.append(f"machine:{NAME}")
    scopes = _rows("systemctl", "--no-pager", "list-units", "--all", "--plain",
                   "--no-legend", "--type=scope", SCOPE)
    for row in scopes:
        if row[0] == SCOPE:
            if len(row) < 4:
                raise ValueError("Incomplete systemd scope state")
            if row[2] != "inactive":
                resources.append(f"scope:{SCOPE}")
    namespaces = {row[0] for row in _rows("ip", "netns", "list")}
    resources.extend(f"netns:{name}" for name in NETWORK_NAMES if name in namespaces)
    links = {path.name for path in Path("/sys/class/net").iterdir()}
    resources.extend(f"link:{name}" for name in LINK_NAMES if name in links)
    mount_rows = Path("/proc/self/mountinfo").read_text(
        encoding="utf-8", errors="surrogateescape",
    ).splitlines()
    targets = {line.split(maxsplit=5)[4] for line in mount_rows}
    mount = str(root).translate(MOUNT_ESCAPES)
    if any(target == mount or target.startswith(f"{mount}/") for target in targets):
        resources.append("mount:stand")
    return resources


def check_cleanup(root: Path, wait_seconds: int) -> dict:
    start = time.monotonic()
    initial = remaining = remaining_resources(root)
    while remaining and (left := start + wait_seconds - time.monotonic()) > 0:
        time.sleep(min(left, 1))
        remaining = remaining_resources(root)
    return {
        "state": "PASS" if not remaining else "BUSY",
        "initial": initial,
        "remaining": remaining,
        "elapsed_seconds": round(time.monotonic() - start, 2),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Mount root of the disposable stand")
    parser.add_argument("--wait-seconds", type=int, default=0)
    args = parser.parse_args()
    if (args.root.parent != Path("/var/lib") or not args.root.name.startswith("xgw-")
            or args.root.name == "xgw-" or args.wait_seconds < 0):
        parser.error("Use a named stand directory under /var/lib and a nonnegative wait")
    try:
        result = check_cleanup(args.root, args.wait_seconds)
    except (OSError, ValueError, IndexError, subprocess.SubprocessError) as error:
        print(json.dumps({"state": "UNCONFIRMED", "error": type(error).__name__}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return int(result["state"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
