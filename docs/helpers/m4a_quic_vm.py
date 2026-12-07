#!/usr/bin/env python3
"""Check M4a kernel writes, service restarts and rollback inside a disposable VM."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STAGE = Path("/var/lib/xgw-m4a-vm")
ROOT = STAGE / "root"
STATE = STAGE / "state.json"
RUNTIME = Path("/run/xgw-m4a-vm")
UNIT = Path("/etc/systemd/system/xgw-m4a-vm.service")
SYSCTL_FILE = Path("/etc/sysctl.d/99-zz-xgw-m4a-vm.conf")
BOOT_ID = Path("/proc/sys/kernel/random/boot_id")
KEYS = ("net.core.rmem_max", "net.core.wmem_max")
LOW, FLOOR, HIGH = (4 << 20, 8 << 20, 16 << 20)
BASELINE = dict(zip(KEYS, (LOW, HIGH)))
TUNED = dict(zip(KEYS, (FLOOR, HIGH)))
JOURNAL = RUNTIME / "xgw/quic-buffers.json"
EXPECTED_JOURNAL = {"net/core/rmem_max": LOW}


def command(*args: str, **kwargs) -> str:
    return subprocess.run(args, check=True, text=True, timeout=90, **kwargs).stdout or ""


def limits() -> dict[str, int]:
    return {key: int(command("sysctl", "-n", key, capture_output=True)) for key in KEYS}


def verify_limits(label: str, expected: dict[str, int]) -> None:
    values = limits()
    print(f"{label}={json.dumps(values, sort_keys=True)}", flush=True)
    if values != expected:
        raise RuntimeError(f"{label}: expected {expected}")


def verify_tuned(label: str) -> None:
    command("systemctl", "is-active", "--quiet", UNIT.name)
    verify_limits(label, TUNED)
    if json.loads(JOURNAL.read_text()) != EXPECTED_JOURNAL:
        raise RuntimeError(f"{label}: unexpected values in the rollback journal")


def require_vm() -> None:
    if os.geteuid() != 0:
        raise RuntimeError("Run as root inside a dedicated disposable VM")
    command("systemd-detect-virt", "--vm", "--quiet")
    if not Path("/run/systemd/system").is_dir():
        raise RuntimeError("The VM must be running systemd")
    if any(os.path.lexists(path) for path in ("/opt/xgw", "/usr/local/bin/xgw")):
        raise RuntimeError("Use a VM without an installed XGW")


def read_state() -> dict:
    state = json.loads(STATE.read_text())
    if (set(state.get("original", {})) != set(KEYS)
            or any(type(value) is not int or value < 0 for value in state["original"].values())):
        raise RuntimeError("Invalid VM test state")
    return state


def prepare() -> None:
    if any(os.path.lexists(path) for path in (STAGE, UNIT, SYSCTL_FILE, RUNTIME)):
        raise RuntimeError("M4a test files already exist. Check the previous run before preparing.")
    original = limits()
    STAGE.mkdir(mode=0o700)
    STATE.write_text(json.dumps({"original": original, "boot": BOOT_ID.read_text().strip()}))
    for path in (ROOT / "etc/xgw", ROOT / "var/lib/xgw"):
        path.mkdir(parents=True)
    (ROOT / "run").symlink_to(RUNTIME, target_is_directory=True)
    shutil.copytree(REPO / "src", STAGE / "src")
    (ROOT / "etc/xgw/config.toml").write_text(
        '[network]\nquic_buffer_tuning = true\n\n[capture]\nlan = false\nlocal = false\n',
        encoding="utf-8",
    )
    SYSCTL_FILE.write_text("".join(f"{key} = {value}\n" for key, value in BASELINE.items()))
    unit_path = REPO / "packaging/xgw-net.service"
    unit = unit_path.read_text(encoding="utf-8")
    substitutions = {
        "ConditionPathExists=/etc/xgw/config.toml": f"ConditionPathExists={ROOT}/etc/xgw/config.toml",
        "ExecStart=/usr/local/bin/xgw net up": (
            f"Environment=PYTHONPATH={STAGE}/src XGW_ROOT={ROOT}\n"
            "ExecStart=/usr/bin/python3 -m xgw net up"
        ),
        "ExecReload=/usr/local/bin/xgw net up": "ExecReload=/usr/bin/python3 -m xgw net up",
        "RuntimeDirectory=xgw\n": f"RuntimeDirectory={RUNTIME.name}\n",
        "ReadWritePaths=/var/lib/xgw /run/xgw": f"ReadWritePaths={ROOT}/var/lib/xgw {RUNTIME}",
    }
    for old, new in substitutions.items():
        if unit.count(old) != 1:
            raise RuntimeError(f"Unexpected {unit_path.name} directive: {old}")
        unit = unit.replace(old, new)
    UNIT.write_text(unit, encoding="utf-8")

    command("sysctl", "-p", str(SYSCTL_FILE))
    verify_limits("BASELINE", BASELINE)
    command("systemctl", "daemon-reload")
    command("systemctl", "enable", "--now", UNIT.name)
    verify_tuned("START")
    command("systemctl", "restart", UNIT.name)
    verify_tuned("RESTART")
    print("READY_FOR_REBOOT=1", flush=True)


def after_reboot() -> None:
    state = read_state()
    if state["boot"] == BOOT_ID.read_text().strip():
        raise RuntimeError("The VM has not rebooted")
    verify_tuned("BOOT")
    command("/usr/bin/python3", "-m", "xgw", "net", "down",
            env={**os.environ, "PYTHONPATH": str(STAGE / "src"), "XGW_ROOT": str(ROOT)})
    verify_limits("NET_DOWN", BASELINE)
    if JOURNAL.exists():
        raise RuntimeError("Rollback journal still exists after net down")


def cleanup() -> None:
    state = read_state()
    if UNIT.exists():
        command("systemctl", "disable", "--now", UNIT.name)
        UNIT.unlink()
    SYSCTL_FILE.unlink(missing_ok=True)
    command("systemctl", "daemon-reload")
    command("sysctl", "-w", *(f"{key}={value}" for key, value in state["original"].items()))
    verify_limits("RESTORED", state["original"])
    shutil.rmtree(STAGE)
    print("CLEANUP=PASS", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "after-reboot", "cleanup"))
    args = parser.parse_args()
    require_vm()
    {"prepare": prepare, "after-reboot": after_reboot, "cleanup": cleanup}[args.phase]()


if __name__ == "__main__":
    main()
