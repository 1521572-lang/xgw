"""Check dashboard snapshot consistency in an installed Linux archive in an offline VM."""

from __future__ import annotations

import argparse
import os
import shutil
import socket
import subprocess
import sys
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree.ElementTree import ParseError

from .acceptance_test_gate import read
from .gui_dashboard_prefix import stage
from .install_code_readiness import PACKAGE, digest
from .release_archive_gui import prepare_archive

ROOT = Path(__file__).resolve().parents[2]
MODULES = ("watch/panel.py", "watch/panel_netcheck.py")
FIXTURES = ("conftest.py", "fakenet.py", "fakesys.py", "fakexray.py", "links.py", "test_ops.py")
CASES = {
    "test_panel": (
        "test_state_reads_pin_and_probe_budget_once_per_request",
        "test_state_keeps_missing_meta_distinct_from_a_sqlite_failure",
        "test_state_does_not_reopen_or_replay_metadata_when_snapshot_fails",
        "test_state_keeps_one_snapshot_while_writer_commits[delete]",
        "test_state_keeps_one_snapshot_while_writer_commits[wal]",
        "test_state_validates_both_meta_fields_independently[pin]",
        "test_state_validates_both_meta_fields_independently[zapret2_probe_budget]",
        "test_zapret2_budget_matches_in_both_authenticated_views",
        "test_state_keeps_database_events_when_snapshot_events_are_damaged",
        "test_state_shows_servers_by_subscription_and_no_secrets",
        "test_pin_from_the_store_is_shown",
        "test_pool_servers_come_separately_and_only_after_login",
    ),
    "test_netcheck": (
        "test_panel_reads_the_netcheck_and_events_from_one_snapshot",
        "test_panel_keeps_the_available_half_of_the_diagnostics_snapshot[events]",
        "test_panel_keeps_the_available_half_of_the_diagnostics_snapshot[meta]",
        "test_panel_saved_diagnostics_accepts_an_absent_or_legacy_database",
        "test_panel_events_recovers_after_a_read_error",
        "test_panel_events_ignores_invalid_rows_without_dropping_the_snapshot",
    ),
}
DRIVER = """
import sys
from pathlib import Path

import pytest

lib, checks, junit = map(Path, sys.argv[1:4])
sys.path[:0] = [str(lib), str(checks)]
from xgw import netcheck, store
from xgw.watch import panel, panel_netcheck

for module in (panel, panel_netcheck, netcheck, store):
    expected = lib.joinpath(*module.__name__.split(".")).with_suffix(".py")
    if Path(module.__file__).resolve() != expected:
        raise RuntimeError("Module outside the installed prefix: " + module.__name__)
print("IMPORTS=INSTALLED_PREFIX", flush=True)
raise SystemExit(pytest.main([
    "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
    "-p", "no:cacheprovider", "--junitxml", str(junit), "-q", "--tb=short", *sys.argv[4:],
]))
"""


def check_modules(package: Path, expected: dict[str, str]) -> None:
    for name in MODULES:
        if digest(package / name) != expected[name]:
            raise ValueError(f"{name} differs from pinned source")


def check_junit(junit: Path, checks: Path) -> None:
    cases = read(junit, checks)
    expected = {f"{module}::{case}" for module, names in CASES.items() for case in names}
    if cases.keys() != expected or any(row["outcome"] != "passed" for row in cases.values()):
        raise ValueError("unexpected panel test identities or outcomes")


def rehearse(archive: Path, checksum: str, output: Path) -> None:
    output.mkdir(mode=0o700)
    expected = {name: digest(ROOT / "src/xgw" / name) for name in MODULES}
    with TemporaryDirectory(prefix="stage-", dir=output) as temp:
        work = Path(temp).resolve()
        unpacked, prefix, checks = (work / name for name in ("unpacked", "prefix", "tests"))
        for directory in (unpacked, prefix, checks):
            directory.mkdir()
        prepare_archive(archive, checksum, unpacked)
        source = unpacked / "xgw"
        check_modules(source / "src/xgw", expected)
        env = {
            "PATH": os.defpath, "LANG": "C.UTF-8", "HOME": str(work), "TMPDIR": str(work),
            "XGW_ROOT": str(prefix), "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        }
        stage(source, prefix, env)
        check_modules(prefix / PACKAGE, expected)
        print(f"PACKED_PANEL_BYTES=MATCH FILES={len(expected)}", flush=True)
        for name in (*FIXTURES, *(f"{module}.py" for module in CASES)):
            shutil.copyfile(ROOT / "tests" / name, checks / name)
        junit = output / "PACKED_PANEL.xml"
        targets = [f"{module}.py::{case}" for module, names in CASES.items() for case in names]
        with (output / "PACKED_PANEL.log").open("x", encoding="utf-8") as log:
            subprocess.run(
                [sys.executable, "-I", "-B", "-c", DRIVER, str((prefix / PACKAGE).parent),
                 str(checks), str(junit), *targets],
                cwd=checks, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=600,
            )
        check_junit(junit, checks)
        check_modules(prefix / PACKAGE, expected)
    print(f"PACKED_PANEL=PASS CASES={len(targets)}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if os.geteuid() == 0 or {name for _, name in socket.if_nameindex()} != {"lo"}:
        parser.error("use an ordinary account in a disposable VM with only loopback")
    try:
        subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True, timeout=5)
        rehearse(args.archive.resolve(strict=True), args.sha256, args.output.resolve())
    except (OSError, ValueError, ParseError, tarfile.TarError, subprocess.SubprocessError) as exc:
        print(f"PACKED_PANEL=FAIL {exc}", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
