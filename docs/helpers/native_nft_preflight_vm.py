#!/usr/bin/env python3
"""Run privileged nftables and worker preflight contracts inside a disposable VM."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
NFT = "/usr/sbin/nft"
EXPECTED_CASES = {
    "tests/test_nft.py::test_real_nft_accepts_rules": 9,
    "tests/test_nft.py::test_real_nft_accepts_blocked_rules_in_one_transaction": 5,
    "tests/test_nft.py::test_quic_rules_pass_nft_check": 1,
    "tests/test_desync_worker.py::test_preflight_validates_real_file_ownership_and_mode": 4,
}


def ruleset() -> str:
    return subprocess.check_output([NFT, "list", "ruleset"], text=True, timeout=10)


def run_contracts(python: Path, junit: Path) -> int:
    before = ruleset()
    if before.strip():
        raise RuntimeError("The isolated namespace must start with an empty ruleset")
    try:
        with TemporaryDirectory(prefix="xgw-native-contracts.", dir="/run") as directory:
            fixture = Path(directory)
            env = {
                **os.environ,
                "LC_ALL": "C",
                "PYTHONPATH": os.pathsep.join(str(ROOT / name) for name in ("src", "tests")),
                "PYTEST_ADDOPTS": "",
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                "XGW_R33_TRUST_DIR": str(fixture),
            }
            env.pop("PYTEST_PLUGINS", None)
            result = subprocess.run(
                [str(python), "-B", "-P", "-m", "pytest", "-o", "addopts=", "-p", "no:cacheprovider",
                 "-q", "-rs", "--tb=short", "--basetemp", str(fixture / "pytest"),
                 "--junitxml", str(junit), *EXPECTED_CASES],
                cwd=ROOT, env=env, timeout=120,
            )
    finally:
        if ruleset() != before:
            raise RuntimeError("The nftables ruleset changed during validation")
        print("RULESET=PASS", flush=True)
    if fixture.exists():
        raise RuntimeError("The root-owned fixture directory still exists")
    print("CLEANUP=PASS", flush=True)
    return result.returncode


def verify_junit(junit: Path) -> None:
    cases = ET.parse(junit).findall(".//testcase")
    expected = {node.split("::")[1]: count for node, count in EXPECTED_CASES.items()}
    counts = dict.fromkeys(expected, 0)
    for case in cases:
        case_name = case.get("name", "")
        name = case_name.split("[", 1)[0]
        if name not in counts or any(case.find(tag) is not None
                                     for tag in ("skipped", "failure", "error")):
            raise RuntimeError(f"Native contract did not pass: {case_name}")
        counts[name] += 1
    if counts != expected:
        raise RuntimeError(f"Native contract counts differ: {counts}")
    print(f"NATIVE_CONTRACTS=PASS cases={len(cases)} nft=15 worker_preflight=4", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--junit", type=Path, required=True)
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.error("run as root inside a dedicated disposable VM")
    if subprocess.run(["systemd-detect-virt", "--vm", "--quiet"]).returncode:
        parser.error("run inside a dedicated disposable VM")
    for kind in ("net", "mnt"):
        if os.readlink(f"/proc/self/ns/{kind}") == os.readlink(f"/proc/1/ns/{kind}"):
            parser.error("start the runner in separate network and mount namespaces")
    if not args.python.is_absolute() or not args.python.is_file() or not os.access(args.python, os.X_OK):
        parser.error("--python must be an absolute path to the Python with pytest")
    if not args.junit.is_absolute() or os.path.lexists(args.junit):
        parser.error("--junit must be an absolute path to a new file")
    os.umask(0o077)
    try:
        status = run_contracts(args.python, args.junit)
        if status:
            print(f"NATIVE_CONTRACTS=FAIL pytest_rc={status}", file=sys.stderr, flush=True)
            return status
        verify_junit(args.junit)
    except (OSError, RuntimeError, subprocess.SubprocessError, ET.ParseError) as exc:
        print(f"NATIVE_CONTRACTS=FAIL {exc}", file=sys.stderr, flush=True)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
