"""Rehearse release file replacement and rollback in an unprivileged temporary prefix."""

from __future__ import annotations

import argparse
import os
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from xgw import zapret2_bundle
from xgw.install import UNIT_FILES
from xgw.paths import Paths

from . import install_code_readiness as readiness
from .gui_dashboard_prefix import stage
from .proton_code_rehearsal import CODE_PATHS, cli_version, fingerprint, restore_code
from .release_archive_gui import prepare_archive

SERVICE_FIXTURES = ("xgw-core-recover@.service", "xgw-net.service", "xgw.service")
REPLACE = """
import sys
from pathlib import Path

from xgw.config import Config
from xgw.install import UNITS, Installer
from xgw.net import cmd
from xgw.paths import Paths

source, prefix = map(Path, sys.argv[1:])
paths = Paths(root=prefix)
installed = str(paths.lib_dir / "xgw")
staging = str(paths.lib_dir / "xgw.new")
compile_command = [
    sys.executable, "-I", "-m", "compileall", "-q", "-s", staging, "-p", installed, staging,
]
expected = iter([
    (compile_command, None),
    (["systemctl", "is-active", "xgw.service"], "active"),
    (["systemctl", "stop", "xgw.service"], ""),
    (["systemctl", "is-active", "xgw.service"], "inactive"),
    (["systemctl", "daemon-reload"], ""),
    (["systemctl", "enable", *UNITS], ""),
])

def runner(args, **kwargs):
    call = next(expected, None)
    if call is None or list(args) != call[0]:
        raise RuntimeError(f"Unexpected installer command: {args}")
    if call[1] is None:
        output = cmd.run(args, **kwargs)
        print("CODE_COMPILE=PASS", flush=True)
        return output
    return call[1]

installer = Installer(Config(), paths, source_root=source, runner=runner)
installer._code(before_switch=installer._prepare_code_switch)
installer._units()
if next(expected, None) is not None:
    raise RuntimeError("Installer did not complete the expected unit operations")
print("SYSTEMD_SEQUENCE=PASS (simulated)", flush=True)
print("UNITS_CHANGED=" + ",".join(sorted(installer.units_changed)), flush=True)
"""


def save_paths(prefix: Path, saved: Path, paths: tuple[Path, ...]) -> None:
    for relative in paths:
        original, copy = prefix / relative, saved / relative
        copy.parent.mkdir(parents=True, exist_ok=True)
        if original.is_dir():
            shutil.copytree(original, copy, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy2(original, copy)


def prepare_prefix(prefix: Path, baseline: Path, env: dict[str, str]) -> tuple[Path, ...]:
    stage(baseline, prefix, env)
    paths = Paths(root=prefix)
    paths.systemd_dir.mkdir(parents=True)
    for name in UNIT_FILES:
        target = paths.systemd_dir / name
        shutil.copyfile(baseline / "packaging" / name, target)
        if name in SERVICE_FIXTURES:
            with target.open("a", encoding="utf-8") as stream:
                stream.write("\n# Fixture representing a previously installed unit file.\n")
    paths.journal_file.parent.mkdir(parents=True, exist_ok=True)
    paths.journal_file.write_bytes(b'{"finished": true}\n')
    config = prefix / "etc/xgw/config.toml"
    panel = prefix / "etc/xgw/panel.json"
    database = prefix / "var/lib/xgw/state.db"
    previous = paths.opt / "zapret2/1.0.8/nfqws2"
    for path, data in ((config, b"[free_pool]\nmode = 'off'\n"), (panel, b"{}\n"),
                       (previous, b"fixture for the previous bundle\n")):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database)) as db, db:
        db.execute("CREATE TABLE fixture (value TEXT NOT NULL)")
        db.execute("INSERT INTO fixture VALUES ('release-rollback')")
    return tuple(path.relative_to(prefix) for path in (config, panel, database, previous.parent))


def rehearse(archive: Path, sha256: str, baseline: Path, work: Path) -> None:
    unpacked, prefix = work / "unpacked", work / "prefix"
    saved, staging = work / "saved", work / "replaced"
    prefix.mkdir(mode=0o700)
    unpacked.mkdir(mode=0o700)
    prepare_archive(archive, sha256, unpacked)
    source = unpacked / "xgw"
    paths = Paths(root=prefix)
    env = {"PATH": os.defpath, "LANG": "C.UTF-8", "XGW_ROOT": str(prefix)}
    preserved = prepare_prefix(prefix, baseline, env)
    unit_paths = tuple(readiness.SYSTEMD / name for name in UNIT_FILES)
    mutable = (*CODE_PATHS, *unit_paths, paths.journal_file.relative_to(prefix))
    bundle_path = paths.opt / zapret2_bundle.RELATIVE
    expected_bundle = zapret2_bundle.validate(source / zapret2_bundle.RELATIVE)
    original = fingerprint(prefix, mutable)
    untouched = fingerprint(prefix, preserved)
    original_version = cli_version(prefix, work)
    save_paths(prefix, saved, mutable)
    if fingerprint(saved, mutable) != original or bundle_path.exists():
        raise ValueError("the rollback copy does not match the baseline")

    subprocess.run(
        [sys.executable, "-B", "-P", "-c", REPLACE, str(source), str(prefix)], cwd=work,
        env={**env, "PYTHONPATH": str(source / "src")}, timeout=240, check=True,
    )
    updated = readiness.readiness(baseline, source, prefix)
    units = readiness.registered_units(source, prefix, list(UNIT_FILES))
    if (updated["state"] != "CANDIDATE" or units["matched"] != len(UNIT_FILES)
            or zapret2_bundle.validate(bundle_path) != expected_bundle
            or fingerprint(prefix, preserved) != untouched):
        raise ValueError("the updated prefix does not match the accepted release")
    print(f"UPDATE=PASS FILES={updated['expected']} UNITS={units['matched']} "
          f"BUNDLE={expected_bundle['version']} CLI={cli_version(prefix, work)}", flush=True)

    restore_code(prefix, saved, staging, paths=mutable)
    trial_bundle = staging / bundle_path.relative_to(prefix)
    trial_bundle.parent.mkdir(parents=True, exist_ok=True)
    bundle_path.rename(trial_bundle)
    if (fingerprint(prefix, mutable) != original or fingerprint(prefix, preserved) != untouched
            or bundle_path.exists() or cli_version(prefix, work) != original_version):
        raise ValueError("the restored prefix does not match the rollback copy")
    database = prefix / "var/lib/xgw/state.db"
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("fixture database failed quick_check")
    print(f"ROLLBACK=PASS UNITS={len(unit_paths)} OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT "
          "SETTINGS=MATCH DB=OK", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("run as an ordinary user in the disposable VM")
    output = args.output.resolve(strict=True)
    with TemporaryDirectory(prefix="release-rollback-", dir=output) as temp:
        rehearse(args.archive.resolve(), args.sha256, args.baseline.resolve(), Path(temp))


if __name__ == "__main__":
    main()
