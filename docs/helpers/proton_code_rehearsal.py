"""Rehearse a code-only XGW update from the exact installed backup in a VM."""

from __future__ import annotations

import argparse
import os
import shutil
import sqlite3
import stat
import subprocess
import sys
import tarfile
import tempfile
from contextlib import closing
from pathlib import Path

from . import install_code_readiness as attestation

PACKAGING = Path("opt/xgw/packaging")
LAUNCHER = Path("usr/local/bin/xgw")
UNIT = Path("etc/systemd/system/xgw.service")
CODE_PATHS = (attestation.PACKAGE, PACKAGING, attestation.EXAMPLE, LAUNCHER)
BACKUP_PATHS = (*CODE_PATHS, UNIT)
INSTALL = """
import sys
from pathlib import Path
from xgw.config import Config
from xgw.install import Installer
from xgw.paths import Paths

source, prefix = map(Path, sys.argv[1:])
Installer(Config(), Paths(root=prefix), source_root=source)._code()
"""
VERSION = """
import sys
sys.path.insert(0, sys.argv.pop(1))
from xgw.cli import main
raise SystemExit(main(["--version"]))
"""


def backup_filter(member: tarfile.TarInfo, destination: str) -> tarfile.TarInfo | None:
    path = Path(member.name)
    in_code_tree = any(path.is_relative_to(base) for base in (attestation.PACKAGE, PACKAGING))
    if path.is_absolute() or ".." in path.parts or not (path in BACKUP_PATHS or in_code_tree):
        raise tarfile.FilterError("unexpected path in installed-code backup")
    if not (member.isfile() or member.isdir()):
        raise tarfile.FilterError("expected a regular file or directory")
    return tarfile.data_filter(member, destination)


def fingerprint(prefix: Path, paths: tuple[Path, ...]) -> dict[Path, tuple[int, str]]:
    result = {}
    for relative in paths:
        path = prefix / relative
        items = (path, *path.rglob("*")) if path.is_dir() else (path,)
        for item in items:
            if "__pycache__" in item.parts:
                continue
            mode = stat.S_IMODE(item.stat().st_mode)
            digest = "" if item.is_dir() and not item.is_symlink() else attestation.digest(item)
            result[item.relative_to(prefix)] = (mode, digest)
    return result


def cli_version(prefix: Path, cwd: Path) -> str:
    return subprocess.check_output(
        [sys.executable, "-I", "-B", "-c", VERSION, str(prefix / "opt/xgw/lib")],
        cwd=cwd, env={**os.environ, "XGW_ROOT": str(prefix)}, timeout=30, text=True,
    ).strip()


def restore_code(
    prefix: Path, saved: Path, staging: Path, *, paths: tuple[Path, ...] = CODE_PATHS,
) -> None:
    """Restore the saved paths and keep the replaced files in private staging."""
    for relative in paths:
        target = prefix / relative
        replacement = saved / relative
        previous = staging / relative
        previous.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            target.rename(previous)
        try:
            replacement.rename(target)
        except OSError:
            if previous.exists():
                previous.rename(target)
            raise


def rehearse(backup: Path, source: Path, work: Path) -> None:
    saved = work / "saved"
    saved.mkdir()
    with tarfile.open(backup, "r:*") as archive:
        archive.extractall(saved, filter=backup_filter)
    for path in BACKUP_PATHS:
        if not (saved / path).exists():
            raise ValueError(f"missing from installed-code backup: {path}")
    saved_code = fingerprint(saved, CODE_PATHS)
    prefix = work / "installed"
    shutil.copytree(saved, prefix)

    config = Path("etc/xgw/config.toml")
    managed = Path("etc/xgw/panel.json")
    database = Path("var/lib/xgw/state.db")
    for path, body in ((config, b"[free_pool]\nmode = 'off'\n"), (managed, b"{}\n")):
        (prefix / path).parent.mkdir(parents=True, exist_ok=True)
        (prefix / path).write_bytes(body)
    (prefix / database).parent.mkdir(parents=True)
    with closing(sqlite3.connect(prefix / database)) as db, db:
        db.execute("CREATE TABLE fixture (value TEXT NOT NULL)")
        db.execute("INSERT INTO fixture VALUES ('proton-rollout')")
    untouched_paths = (UNIT, config, managed, database)
    untouched = fingerprint(prefix, untouched_paths)
    original_version = cli_version(prefix, work)

    subprocess.run(
        [sys.executable, "-B", "-P", "-c", INSTALL, str(source), str(prefix)],
        cwd=work, env={**os.environ, "PYTHONPATH": str(source / "src"), "XGW_ROOT": str(prefix)},
        timeout=240, check=True,
    )
    state = attestation.readiness(source, source, prefix)
    if state["state"] != "BASELINE" or fingerprint(prefix, untouched_paths) != untouched:
        raise ValueError("installed code or preserved files failed verification")
    print(
        f"CODE_INSTALL=PASS FILES={state['expected']} VERSION={cli_version(prefix, work)}",
        flush=True,
    )

    restore_code(prefix, saved, work / "trial")

    if (fingerprint(prefix, CODE_PATHS) != saved_code
            or fingerprint(prefix, untouched_paths) != untouched):
        raise ValueError("restored files differ from the actual installed-code snapshot")
    if cli_version(prefix, work) != original_version:
        raise ValueError("restored CLI reports a different version")
    with closing(sqlite3.connect((prefix / database).as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("fixture database failed quick_check")
    print("EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("run as an ordinary user in the disposable VM")
    output = args.output.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="proton-code-", dir=output) as directory:
        backup = args.backup.resolve(strict=True)
        source = args.source.resolve(strict=True)
        rehearse(backup, source, Path(directory))


if __name__ == "__main__":
    main()
