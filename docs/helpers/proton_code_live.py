"""Install the accepted Proton package in a local window with exact code rollback."""

from __future__ import annotations

import argparse
import hashlib
import os
import sqlite3
import stat
import subprocess
import tarfile
import time
import tomllib
from contextlib import closing
from pathlib import Path

from xgw.paths import file_lock, sync_directory
from xgw.store import SCHEMA_VERSION
from xgw.watch.status_snapshot import load_json_object

from . import install_code_live as live
from . import install_code_readiness as attestation
from . import install_code_runtime as health
from .proton_code_rehearsal import (
    BACKUP_PATHS,
    CODE_PATHS,
    backup_filter,
    fingerprint,
    restore_code,
)

RELEASE_SHA256 = "f571a02717dd3271fa5e316ecb20a5c913726663bf3af9f541717d0744c18e9a"
ACCEPTED_RELEASES = {
    "d5026fb925b52c9f11c6c9590cfd45a9f559ad9e":
        "0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63",
    "06fbbf65bd517adbe1fdcd47b5690b60ae564a6b":
        "2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273",
    "77877ecde63c46392c739c0f8c4e80df4706f88a":
        "02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f",
    "362c25dd76f297508ca88ec6c2e9bb2c58a7c609":
        "018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6",
    "19211a6708d009d82f5e04c1e9a07440332f0c7a":
        "d1fd2587c8e8f4b9db5499dd008a8b298df1d5ece217f63874f21f6e2d5039dc",
    "f75e21a0cd8167e9fdd45537c4d70a2297877bef":
        "979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f",
    "a051a30db9d737076a52cca0b051bd348daa97c9":
        "0d0238d11d7c3576254a99205eeda4f3b6369c2c94ff82218c97dd32b77f9465",
    "af5c1409cb5a9af8fbdf0ab3f9bbb64db8d44938":
        "ce1fe3c58a83d7c05adbe8f53b4f3c28398293136c68b438b06ac593b9c16d77",
    "2e8e7e6e60bbdc8f9939b1835cfbfaab2970c907":
        "84736424d414509debdee6485fa79a405ae5bad873f5435b9f251b9608ff5dc6",
    "b66c9e45b91d83d9fef7f67a8f7b3ac91715b1b3":
        "a213d861ba410809688aa0c6297c138e10da2cd52482c80a6405bc51b41ff622",
    "0389d54fdca732c3f5643252837d2f19637c04bf":
        "35470528badea2a4a3309ac469acdfee5bd9001d35b6e2daae268c0e70a6c5fe",
    "fdc9174d2483a80666155da627ce7e69f665f896":
        "b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045",
    "08330aecd80fcb8dd329af51f1bc7eceef9adcd3":
        "25ae1350b9b46410f2b74f5c8be45b072a54cbc64d5d39295fec9f24850d17c2",
    "0545dfb10bebaa55252e958868f0169d676a4798":
        "b9115e57770d5830e47e2693fa2296cabe51060ddda2c104f9d3fc17f34635c7",
    "9ed45471681bd0eb588ace7a864bfe6101a74be1":
        "d494d1fbe98357addcc9c166247078cab255f8e5eb2901257924db6b2a9698ce",
    "7b6d8ca5ab09bceaed6fae47fbf0666431772f13":
        "d70583072a151d76680d45015a4d4859339dbba99775b478c5a42e9c9ed37cef",
    "8b231684724531d10be054bee231b6e574147a8b":
        "6370be73623bcc6caea1dd60b4044b3a930e19c4f59a2d0cb7d081517c941c4a",
    "722fa3f7cc7d1fde95d3c6525157e86e0b495dcb":
        "d7579e73f08d088ad26fbb2aeb7f992e4c6108707ccd2c2bf15db7fad3af92a5",
    "2a1c0f0d03d1d7c3959cc193214c6089155a9e7c":
        "d07884d4fa78696cc5e8c4504bd0de05c04cd49ef13b1fd27b1a3c45c7292f19",
}
SHARED_PATHS = (
    Path("etc/xgw/config.toml"), Path("etc/xgw/panel.json"), BACKUP_PATHS[-1],
)
DB = Path("var/lib/xgw/state.db")
LIB = Path("opt/xgw/lib")


def db_version(root: Path) -> int:
    uri = (root / DB).as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True, timeout=5)) as db:
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise live.WindowError("DATABASE_QUICK_CHECK_FAILED")
        return db.execute("PRAGMA user_version").fetchone()[0]


def healthy_status(root: Path, *, not_before: float) -> None:
    status = load_json_object(root / "run/xgw/status.json") or {}
    time_state = health.snapshot_time_state(
        status.get("updated"), time.time(), not_before=not_before,
    )
    if health.snapshot_reasons(status, fresh=time_state == "fresh"):
        raise live.WindowError("XGW_STATUS_UNREADY")


def verify_runtime(root: Path, before: dict[str, str], shared: dict, schema: int, port: int,
                   *, since: float, restarted: bool) -> None:
    after = live.units()
    for service in (live.DAEMON, "xgw-xray.service"):
        if "ActiveState=active" not in after[service].splitlines():
            raise live.WindowError("XGW_UNIT_INACTIVE")
    if any(before[name] != after[name] for name in live.CORES):
        raise live.WindowError("CORE_PROCESSES_CHANGED")
    if (before[live.DAEMON] != after[live.DAEMON]) != restarted:
        raise live.WindowError("UNEXPECTED_DAEMON_IDENTITY")
    if fingerprint(root, SHARED_PATHS) != shared or db_version(root) != schema:
        raise live.WindowError("SETTINGS_UNIT_OR_DATABASE_CHANGED")
    healthy_status(root, not_before=since)
    live.https(port)
    if live.units() != after or fingerprint(root, SHARED_PATHS) != shared:
        raise live.WindowError("POST_CONTROL_DRIFT")
    healthy_status(root, not_before=since)


def start(root: Path) -> float:
    since = time.time()
    live.run(["/usr/bin/systemctl", "start", live.DAEMON], timeout=120)
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        try:
            healthy_status(root, not_before=since)
        except (OSError, ValueError, live.WindowError):
            time.sleep(2)
        else:
            return since
    raise live.WindowError("NO_FRESH_HEALTHY_DAEMON_STATUS")


def extract_backup(archive: Path, destination: Path) -> None:
    destination.mkdir()
    with tarfile.open(archive, "r:*") as content:
        for member in content:
            backup_filter(member, str(destination))
    # Use the same timestamp handling for extraction and GNU tar --compare.
    live.run(
        ["/usr/bin/tar", "--extract", "--numeric-owner", "--same-permissions",
         "--delay-directory-restore", "--directory", str(destination), "--file", str(archive)],
        timeout=40,
    )


def recover_pending(source: Path, root: Path) -> None:
    if (root / attestation.PENDING[0]).exists():
        script = """
from pathlib import Path
from xgw.config import Config
from xgw.install import Installer
from xgw.paths import Paths, file_lock
paths = Paths(root=Path('/'))
with file_lock(paths.opt / '.install-code.lock', mode=0o600):
    Installer(Config(), paths)._recover_code_files()
"""
        subprocess.run(
            ["/usr/bin/python3", "-B", "-P", "-c", script], check=True, timeout=120,
            env={**live.ENV, "PYTHONPATH": str(source / "src")},
        )


def compare_backup(root: Path, backup: Path) -> None:
    live.run(
        ["/usr/bin/tar", "--compare", "--numeric-owner", "--directory", str(root),
         "--file", str(backup)],
        timeout=40,
    )


def run_window(root: Path, source: Path, backup: Path, work: Path) -> None:
    if any((root / path).exists() or (root / path).is_symlink() for path in attestation.PENDING):
        raise live.WindowError("INSTALL_TRANSACTION_ALREADY_PRESENT")
    if any((root / path).parent.stat().st_dev != work.stat().st_dev for path in CODE_PATHS):
        raise live.WindowError("ROLLBACK_STAGING_MUST_SHARE_FILESYSTEM")
    expected = attestation.manifest(source)
    compare_backup(root, backup)
    saved = work / "saved"
    extract_backup(backup, saved)
    compare_backup(saved, backup)
    original = fingerprint(saved, BACKUP_PATHS)
    if fingerprint(root, BACKUP_PATHS) != original:
        raise live.WindowError("INSTALLED_BACKUP_MISMATCH")
    lib_mode = stat.S_IMODE((root / LIB).stat().st_mode)
    launcher = live.entrypoint()
    shared = fingerprint(root, SHARED_PATHS)
    schema = db_version(root)
    if schema != SCHEMA_VERSION:
        raise live.WindowError("DATABASE_MIGRATION_OUTSIDE_WINDOW_SCOPE")
    cfg = tomllib.loads((root / SHARED_PATHS[0]).read_text(encoding="utf-8"))
    port = cfg.get("xray", {}).get("http_port", 10809)
    if type(port) is not int or not 1 <= port <= 65535:
        raise live.WindowError("XGW_PROXY_PORT_INVALID")
    before = live.units()
    verify_runtime(root, before, shared, schema, port, since=time.time() - 180, restarted=False)
    if live.units() != before or fingerprint(root, BACKUP_PATHS) != original:
        raise live.WindowError("PRE_UPDATE_DRIFT")

    try:
        live.install(source)
        if not attestation.installed_matches(expected, root):
            raise live.WindowError("INSTALLED_PAYLOAD_MISMATCH")
        if live.entrypoint() != launcher:
            raise live.WindowError("ENTRYPOINT_CHANGED")
        since = start(root)
        verify_runtime(root, before, shared, schema, port, since=since, restarted=True)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, live.WindowError) as exc:
        print(f"APPLY=FAILED {type(exc).__name__}: {exc}", flush=True)
        try:
            rollback(root, source, backup, work, original, lib_mode, before, shared, schema, port)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError, live.WindowError):
            print("ROLLBACK=FAILED", flush=True)
            raise
        print("ROLLBACK=PASS", flush=True)
        raise live.WindowError("CANDIDATE_REJECTED") from exc
    print(f"APPLY=PASS FILES={len(expected)} CORES=MATCH SETTINGS=MATCH UNIT=MATCH DB=OK",
          flush=True)


def rollback(root: Path, source: Path, backup: Path, work: Path, original: dict, lib_mode: int,
             before: dict, shared: dict, schema: int, port: int) -> None:
    if (not (root / attestation.PENDING[0]).exists() and live.units() == before
            and fingerprint(root, BACKUP_PATHS) == original):
        verify_runtime(root, before, shared, schema, port, since=time.time() - 180, restarted=False)
        return
    live.run(["/usr/bin/systemctl", "stop", live.DAEMON], timeout=120)
    recover_pending(source, root)
    with file_lock(root / "opt/xgw/.install-code.lock", mode=0o600):
        restore_code(root, work / "saved", work / "rejected")
        (root / LIB).chmod(lib_mode)
        for path in CODE_PATHS:
            sync_directory((root / path).parent)
        if fingerprint(root, BACKUP_PATHS) != original:
            raise live.WindowError("RESTORED_PAYLOAD_MISMATCH")
        compare_backup(root, backup)
    since = start(root)
    verify_runtime(root, before, shared, schema, port, since=since, restarted=True)


def unpack_release(work: Path, *, candidate: str | None = None) -> Path:
    """Extract only the archive accepted on ThinkCentre, from the verified file handle."""
    expected = RELEASE_SHA256 if candidate is None else ACCEPTED_RELEASES.get(candidate)
    if expected is None:
        raise live.WindowError("release candidate has no accepted archive")
    source = work / "xgw"
    with (work / "release.tar.gz").open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise live.WindowError("release archive SHA-256 mismatch")
        stream.seek(0)
        source.mkdir()
        with tarfile.open(fileobj=stream, mode="r:gz") as release:
            release.extractall(work, filter="data")
    return source


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--candidate", choices=ACCEPTED_RELEASES,
                        help="Select a newer release accepted on ThinkCentre by its full SHA")
    args = parser.parse_args()
    work = args.work.resolve(strict=True)
    owner = work.stat()
    if os.geteuid() != 0 or owner.st_uid != 0 or owner.st_mode & 0o077:
        parser.error("use the private root-owned working directory in the agreed window")
    try:
        source = unpack_release(work, candidate=args.candidate)
    except live.WindowError as exc:
        parser.error(str(exc))
    with file_lock(Path("/run/xgw-live-code.lock"), timeout=1, mode=0o600):
        run_window(Path("/"), source, work / "current-payload.tar", work)


if __name__ == "__main__":
    main()
