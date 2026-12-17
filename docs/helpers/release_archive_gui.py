"""Rehearse the accepted GUI tests against an exact Linux release archive."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree.ElementTree import ParseError

from .acceptance_test_gate import read
from .gui_dashboard_prefix import stage

ROOT = Path(__file__).resolve().parents[2]
TEST_FILE = "tests/test_vpn_ui_dashboard.py"
INPUT_FILES = (TEST_FILE, "tests/conftest.py", "tests/fixtures/gui/state-work.json")
X11_TOOLS = ("xvfb-run", "Xvfb", "xauth", "dbus-run-session")
TEST_DRIVER = """
import sys
from pathlib import Path

import pytest

lib, checks, junit, tests = map(Path, sys.argv[1:5])
desktop = lib / "xgw/_desktop"
sys.path[:0] = [str(lib), str(desktop)]

from vpn_ui.xgw import overview, panels, window
from xgw.gui import client

for module, root in ((client, lib / "xgw"), (overview, desktop), (panels, desktop),
                     (window, desktop)):
    if not Path(module.__file__).resolve().is_relative_to(root):
        raise RuntimeError(f"Imported {module.__name__} outside the installed prefix")

print("IMPORTS=INSTALLED_PREFIX", flush=True)
raise SystemExit(pytest.main([
    "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
    "-p", "no:cacheprovider", "--junitxml", str(junit), f"{tests}::{sys.argv[5]}",
]))
"""


def prepare_archive(archive: Path, checksum: str, unpacked: Path) -> None:
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != checksum:
            raise ValueError("archive SHA-256 differs from the accepted report")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:gz") as payload:
            payload.extractall(unpacked, filter="data")
    print(f"ARCHIVE=PASS SHA256={checksum}", flush=True)


def check_gui(
    phase: str, platform: str, test: str, cases: tuple[str, ...],
    prefix: Path, checks: Path, output: Path, env: dict[str, str],
) -> int:
    command = []
    if platform == "xcb":
        missing = [tool for tool in X11_TOOLS if not shutil.which(tool, path=env["PATH"])]
        if missing:
            print(f"{phase}=BLOCKED MISSING={','.join(missing)}", flush=True)
            return 77
        command = ["xvfb-run", "-a", "-s", "-screen 0 1280x800x24 -nolisten tcp",
                   "dbus-run-session", "--"]
    junit = output / f"{phase}.xml"
    command += [
        sys.executable, "-I", "-B", "-c", TEST_DRIVER, str(prefix / "opt/xgw/lib"),
        str(checks), str(junit), str(checks / TEST_FILE), test,
    ]
    try:
        with (output / f"{phase}.log").open("w", encoding="utf-8") as log:
            result = subprocess.run(
                ["timeout", "-k", "5s", "120s", *command], cwd=checks,
                env={**env, "QT_QPA_PLATFORM": platform, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"},
                stdout=log, stderr=subprocess.STDOUT,
            )
        if result.returncode:
            raise ValueError(f"pytest exit {result.returncode}")
        report = read(junit, checks)
        expected = {f"{test}[{case}]" for case in cases}
        passed = {key.partition("::")[2] for key, row in report.items()
                  if row["outcome"] == "passed"}
        if expected != passed or len(report) != len(expected):
            raise ValueError("JUnit does not contain exactly the expected passing cases")
    except (OSError, ParseError, ValueError) as exc:
        print(f"{phase}=FAIL {exc}", flush=True)
        return 1
    print(f"{phase}=PASS CASES={len(expected)}", flush=True)
    return 0


def rehearse(archive: Path, checksum: str, output: Path) -> int:
    output.mkdir(mode=0o700)
    with TemporaryDirectory(prefix="prefix-", dir=output) as temp:
        work = Path(temp)
        unpacked, prefix, checks = (work / name for name in ("unpacked", "prefix", "checks"))
        for directory in (unpacked, prefix, checks):
            directory.mkdir()
        prepare_archive(archive, checksum, unpacked)
        env = {"PATH": os.defpath, "LANG": "C.UTF-8", "XGW_UI_QT": "PyQt6"}
        for key in ("XDG_RUNTIME_DIR", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME",
                    "XDG_STATE_HOME"):
            directory = work / key
            directory.mkdir(mode=0o700)
            env[key] = str(directory)
        stage(unpacked / "xgw", prefix, {**env, "XGW_ROOT": str(prefix)})
        print("PREFIX=PASS", flush=True)
        for name in INPUT_FILES:
            target = checks / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        status = check_gui(
            "PACKED_DEGRADED", "offscreen", "test_degraded_gateway_exposes_member_probe_counts",
            ("known", "pending", "no-results", "invalid-members"), prefix, checks, output, env,
        )
        mouse = check_gui(
            "PACKED_MOUSE_HANDOFF", "xcb", "test_f1_tooltip_yields_to_mouse_help",
            ("same", "other", "empty"), prefix, checks, output, env,
        )
    return 1 if 1 in (status, mouse) else max(status, mouse)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", required=True, type=Path,
                        help="new directory for logs and JUnit")
    args = parser.parse_args()
    try:
        result = rehearse(args.archive.resolve(), args.sha256, args.output.absolute())
    except (OSError, ValueError, tarfile.TarError, subprocess.SubprocessError) as exc:
        print(f"PACKED_GUI=FAIL {exc}", flush=True)
        return 1
    state = {0: "PASS", 1: "FAIL", 77: "BLOCKED"}[result]
    print(f"PACKED_GUI={state}", flush=True)
    return result


if __name__ == "__main__":
    raise SystemExit(main())
