"""Rehearse the accepted desktop payload in a disposable, unprivileged prefix."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from . import install_code_readiness as attestation
from .proton_code_rehearsal import CODE_PATHS, INSTALL, fingerprint

ROOT = Path(__file__).resolve().parents[2]
SESSION = Path(__file__).with_name("gui_dashboard_session.py")


def stage(source, prefix, env):
    expected = attestation.manifest(source)
    subprocess.run(
        [sys.executable, "-B", "-P", "-c", INSTALL, str(source), str(prefix)],
        cwd=prefix.parent, env={**env, "PYTHONPATH": str(source / "src")},
        check=True, timeout=240, stdout=subprocess.DEVNULL,
    )
    if not attestation.installed_matches(expected, prefix):
        raise ValueError("temporary installation differs from its manifest")
    print(f"MANIFEST=MATCH FILES={len(expected)}", flush=True)


def probe(phase, prefix, env):
    try:
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(SESSION), phase, str(prefix)],
            env=env, cwd=prefix.parent, timeout=180,
        )
        rc = result.returncode
    except subprocess.TimeoutExpired:
        rc = 124
    status = {0: "PASS", 77: "BLOCKED"}.get(rc, "FAIL")
    print(f"{phase.replace('-', '_').upper()}={status} RC={rc}", flush=True)
    return status


def rehearse(baseline, work, tray, *, source=ROOT, fixture_wan=False, fixture_status=False):
    prefix = work / "prefix"
    prefix.mkdir(mode=0o700)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("XGW_", "PYTHON"))}
    env.setdefault("XAUTHORITY", str(Path.home() / ".Xauthority"))
    env.update(XGW_ROOT=str(prefix), XGW_UI_QT="PyQt6", PYTHONNOUSERSITE="1")
    for key in ("HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME"):
        folder = work / key
        folder.mkdir(mode=0o700)
        env[key] = str(folder)
    stage(baseline, prefix, env)
    original = fingerprint(prefix, CODE_PATHS)
    print("BASELINE=PASS", flush=True)
    try:
        stage(source, prefix, env)
        print("PREFIX=PASS", flush=True)
        phase = "wan-fixture" if fixture_wan else "wan"
        offscreen = {**env, "QT_QPA_PLATFORM": "offscreen"}
        results = [probe(phase, prefix, offscreen)]
        if fixture_status:
            results.append(probe("status-fixture", prefix, offscreen))
        if tray and (env.get("DISPLAY") or env.get("WAYLAND_DISPLAY")):
            results.append(probe("tray", prefix, env))
        else:
            print("TRAY=BLOCKED NO_DESKTOP_OR_NOT_REQUESTED", flush=True)
            results.append("BLOCKED")
    finally:
        stage(baseline, prefix, env)
        if fingerprint(prefix, CODE_PATHS) != original:
            raise ValueError("restored payload or file modes differ from baseline")
        print("RESTORE=PASS", flush=True)
    return 1 if "FAIL" in results else 77 if "BLOCKED" in results else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("--source", type=Path, default=ROOT, help="Unpacked candidate release")
    parser.add_argument("--fixture-wan", action="store_true", help="Use counters in the test prefix")
    parser.add_argument("--fixture-status", action="store_true",
                        help="Check VPN transition labels with an offline gateway fixture")
    parser.add_argument("--tray", action="store_true", help="Show a temporary TEST tray item")
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("run as a regular user")
    os.umask(0o077)
    with TemporaryDirectory(prefix="xgw-dashboard-") as work:
        return rehearse(args.baseline.resolve(strict=True), Path(work).resolve(), args.tray,
                        source=args.source.resolve(strict=True), fixture_wan=args.fixture_wan,
                        fixture_status=args.fixture_status)


if __name__ == "__main__":
    raise SystemExit(main())
