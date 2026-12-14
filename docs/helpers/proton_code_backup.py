"""Capture the installed XGW code for rollback after checking the expected baseline."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import stat
import subprocess
import tarfile
import tempfile
from pathlib import Path

from xgw.paths import atomic_write_text, sync_directory

from . import install_code_live as live
from . import install_code_readiness as attestation
from .proton_code_live import compare_backup
from .proton_code_rehearsal import BACKUP_PATHS, UNIT, backup_filter, fingerprint

UNIT_REVISIONS = {
    "ca7bc7a9a5953c78b915b66702b4dbd0d111ca13":
        "bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719",
}


def _archive_fingerprint(archive: Path) -> dict[Path, tuple[int, str]]:
    result = {}
    with tarfile.open(archive, "r:") as content:
        for member in content:
            backup_filter(member, str(archive.parent))
            path = Path(member.name)
            if path in result:
                raise live.WindowError("DUPLICATE_BACKUP_PATH")
            digest = ""
            if member.isfile():
                with content.extractfile(member) as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
            result[path] = (stat.S_IMODE(member.mode), digest)
    return result


def capture(baseline: Path, root: Path, directory: Path, *,
            unit_revision: str | None = None) -> Path:
    root = root.resolve(strict=True)
    directory = directory.resolve(strict=True)
    owner = directory.stat()
    if not directory.is_dir() or owner.st_uid != os.geteuid() or owner.st_mode & 0o077:
        raise ValueError("use a private directory owned by the current user")
    if any(directory.is_relative_to(root / path) for path in BACKUP_PATHS):
        raise ValueError("the backup directory must be outside the saved paths")

    expected = attestation.manifest(baseline)
    if not attestation.installed_matches(expected, root):
        raise live.WindowError("INSTALLED_BASELINE_MISMATCH")
    expected_unit = (attestation.digest(baseline.resolve() / "packaging" / UNIT.name)
                     if unit_revision is None else UNIT_REVISIONS.get(unit_revision))
    if expected_unit is None:
        raise live.WindowError("UNKNOWN_UNIT_REVISION")
    if not (root / UNIT).is_file():
        raise live.WindowError("BASELINE_UNIT_MISMATCH")
    original = fingerprint(root, BACKUP_PATHS)
    if original[UNIT][1] != expected_unit:
        raise live.WindowError("BASELINE_UNIT_MISMATCH")
    destination = Path(tempfile.mkdtemp(prefix="xgw-payload-", dir=directory))
    archive = destination / "current-payload.tar"
    try:
        archive.touch(mode=0o600, exist_ok=False)
        live.run(
            ["/usr/bin/tar", "--create", "--format=pax", "--numeric-owner",
             "--exclude=__pycache__", "--directory", str(root), "--file", str(archive),
             "--", *(path.as_posix() for path in BACKUP_PATHS)],
            timeout=90,
        )
        if _archive_fingerprint(archive) != original:
            raise live.WindowError("CAPTURED_PAYLOAD_MISMATCH")
        compare_backup(root, archive)
        if (fingerprint(root, BACKUP_PATHS) != original
                or not attestation.installed_matches(expected, root)):
            raise live.WindowError("INSTALLED_BASELINE_CHANGED_DURING_BACKUP")
        with archive.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
            os.fsync(stream.fileno())
        atomic_write_text(archive.with_suffix(".tar.sha256"), f"{digest}  {archive.name}\n",
                          mode=0o600, strict_sync=True)
        sync_directory(directory)
    except BaseException:
        shutil.rmtree(destination)
        raise
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--unit-revision", choices=UNIT_REVISIONS,
                        help="Select a historical xgw.service by its full Git commit SHA")
    args = parser.parse_args()
    try:
        destination = capture(args.baseline, args.root, args.output, unit_revision=args.unit_revision)
    except (OSError, ValueError, tarfile.TarError, subprocess.SubprocessError, live.WindowError) as exc:
        parser.exit(2, f"BACKUP=FAIL {exc}\n")
    print(f"BACKUP=PASS DIR={destination}")


if __name__ == "__main__":
    main()
