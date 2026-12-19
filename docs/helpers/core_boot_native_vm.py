#!/usr/bin/env python3
"""Verify core recovery contracts using the packaged systemd sandbox in a VM."""

from __future__ import annotations

import argparse
import configparser
import grp
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
UNIT = ROOT / "packaging/xgw-core-recover@.service"
POLICY = (
    "CapabilityBoundingSet", "PrivateNetwork", "PrivateTmp", "NoNewPrivileges",
    "UMask", "ProtectSystem", "TimeoutStartSec",
)
SANDBOX_TEST = "test_boot_recovery_with_restricted_systemd_unit"
XRAY_TEST = "test_xray_precheck_with_the_real_binary"
TRANSITION_TEST = "test_boot_recovers_xray_transition_with_restricted_systemd_unit"
TRANSITION_STAGES = ("partial-config", "after-exchange", "conflict", "verified")


def recovery_service() -> configparser.SectionProxy:
    config = configparser.ConfigParser(interpolation=None)
    with UNIT.open(encoding="utf-8") as handle:
        config.read_file(handle)
    service = config["Service"]
    if service["Type"] != "oneshot" or service["PrivateNetwork"] != "true":
        raise RuntimeError("The packaged recovery service lacks the expected isolation")
    return service


def unit_loaded(unit: str) -> bool:
    status = subprocess.run(
        ["systemctl", "show", unit, "-p", "LoadState", "--value"],
        text=True, capture_output=True, timeout=10,
    )
    if status.stdout.strip() == "not-found":
        return False
    status.check_returncode()
    if not status.stdout.strip():
        raise RuntimeError(f"No load state for transient unit {unit}")
    return True


def remove_unit(unit: str) -> None:
    if not unit_loaded(unit):
        return
    stop = subprocess.run(["systemctl", "stop", unit], timeout=20)
    if stop.returncode and unit_loaded(unit):
        stop.check_returncode()


def prepare_transition_roots(root: Path, read_write: str) -> list[str]:
    gid = grp.getgrnam("nogroup").gr_gid
    mounts = []
    for stage in TRANSITION_STAGES:
        tree = root / stage
        for item in read_write.split():
            path = tree / item.removeprefix("-").lstrip("/")
            path.mkdir(parents=True, exist_ok=True)
            optional = "-" if item.startswith("-") else ""
            mounts.append(f"{optional}{path}")
        etc = tree / "etc/xgw"
        (etc / "config.toml").write_text("", encoding="utf-8")
        directory = etc / "xray"
        os.chown(directory, 0, gid)
        directory.chmod(0o2750)
    return mounts


def run_contracts(
    lab: Path, python: Path, xray: Path, secondary: Path, junit: Path, *, transition: bool,
    boot_only: bool = False,
) -> int:
    source = lab / "source"
    state = lab / "state"
    state.mkdir()
    for folder in ("src", "tests"):
        shutil.copytree(ROOT / folder, source / folder, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(ROOT / "pyproject.toml", source / "pyproject.toml")
    second_name = "flat-xray" if transition else "sing-box"
    for original, filename in ((xray, "xray"), (secondary, second_name)):
        shutil.copyfile(original, lab / filename)
        (lab / filename).chmod(0o755)
    service = recovery_service()
    mounts = [str(state)]
    if transition:
        root = lab / "transition"
        mounts.extend(prepare_transition_roots(root, service["ReadWritePaths"]))
        variables = [
            f"--setenv=XGW_R05_TRANSITION_ROOT={root}",
            f"--setenv=XGW_R05_FLAT_XRAY_BIN={lab / second_name}",
        ]
        tests = (TRANSITION_TEST,)
    else:
        variables = [f"--setenv=XGW_R05_SINGBOX_BIN={lab / second_name}"]
        tests = (SANDBOX_TEST,) if boot_only else (SANDBOX_TEST, XRAY_TEST)
    unit = f"{lab.name}.service"
    report = state / "cores.xml"
    try:
        result = subprocess.run([
            "systemd-run", "--quiet", "--collect", "--wait", "--pipe", "--service-type=oneshot",
            f"--unit={unit}", f"--working-directory={source}",
            *(f"--property={name}={service[name]}" for name in POLICY),
            f"--property=ReadWritePaths={' '.join(mounts)}",
            f"--setenv=PYTHONPATH={source / 'src'}:{source / 'tests'}",
            "--setenv=PYTEST_DISABLE_PLUGIN_AUTOLOAD=1", "--setenv=PYTEST_ADDOPTS=",
            f"--setenv=XGW_R05_HOST_NETNS={Path('/proc/self/ns/net').stat().st_ino}",
            f"--setenv=XGW_R05_XRAY_BIN={lab / 'xray'}",
            f"--setenv=XGW_XRAY_BIN={lab / 'xray'}", *variables,
            str(python), "-B", "-P", "-m", "pytest", "-o", "addopts=", "-p", "no:cacheprovider",
            "-q", "-rs", "--tb=short", "--basetemp", str(state / "pytest"), "--junitxml", str(report),
            *(f"tests/test_cores.py::{name}" for name in tests),
        ], stdin=subprocess.DEVNULL, timeout=180)
    finally:
        remove_unit(unit)
        if report.is_file():
            shutil.copyfile(report, junit)
    return result.returncode


def verify_junit(junit: Path, *, transition: bool, boot_only: bool = False) -> None:
    if transition:
        expected = {f"{TRANSITION_TEST}[{stage}]": 1 for stage in TRANSITION_STAGES}
        detail = "xray_transition=4"
    else:
        expected = {SANDBOX_TEST: 4}
        detail = "boot_sandbox=4"
        if not boot_only:
            expected[XRAY_TEST] = 1
            detail += " xray_precheck=1"
    counts = dict.fromkeys(expected, 0)
    for case in ET.parse(junit).findall(".//testcase"):
        case_name = case.get("name", "")
        name = case_name if transition else case_name.split("[", 1)[0]
        if name not in counts or any(case.find(tag) is not None
                                     for tag in ("skipped", "failure", "error")):
            raise RuntimeError(f"Native core contract did not pass: {case_name}")
        counts[name] += 1
    if counts != expected:
        raise RuntimeError(f"Native core contract counts differ: {counts}")
    print(f"CORE_NATIVE=PASS {detail}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("python", "xray", "junit"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sing-box", type=Path)
    mode.add_argument("--xray-flat", type=Path)
    parser.add_argument("--boot-only", action="store_true",
                        help="run only the four boot recovery cases with --sing-box")
    args = parser.parse_args()
    if args.boot_only and args.xray_flat is not None:
        parser.error("--boot-only requires --sing-box")
    if os.geteuid() != 0 or subprocess.run(["systemd-detect-virt", "--vm", "--quiet"]).returncode:
        parser.error("run as root inside a dedicated disposable VM")
    if not Path("/run/systemd/system").is_dir():
        parser.error("the VM must use systemd")
    transition = args.xray_flat is not None
    secondary = args.xray_flat if transition else args.sing_box
    for path in (args.python, args.xray, secondary):
        if not path.is_absolute() or not path.is_file() or not os.access(path, os.X_OK):
            parser.error("pass absolute paths to Python and the core executables")
    if not args.junit.is_absolute() or os.path.lexists(args.junit):
        parser.error("--junit must be an absolute path to a new file")
    os.umask(0o077)
    try:
        with TemporaryDirectory(prefix="xgw-core-native-", dir="/opt") as directory:
            lab = Path(directory)
            status = run_contracts(
                lab, args.python, args.xray, secondary, args.junit, transition=transition,
                boot_only=args.boot_only,
            )
        if lab.exists():
            raise RuntimeError("The temporary VM directory still exists")
        print("CLEANUP=PASS", flush=True)
        if status:
            print(f"CORE_NATIVE=FAIL systemd_rc={status}", file=sys.stderr, flush=True)
            return status
        verify_junit(args.junit, transition=transition, boot_only=args.boot_only)
    except (OSError, KeyError, RuntimeError, subprocess.SubprocessError, ET.ParseError) as exc:
        print(f"CORE_NATIVE=FAIL {exc}", file=sys.stderr, flush=True)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
