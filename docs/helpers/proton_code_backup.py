"""Capture the installed XGW code for rollback after checking the expected baseline."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

from xgw.paths import atomic_write_text, sync_directory

from . import install_code_live as live
from . import install_code_readiness as attestation
from .proton_code_live import compare_backup
from .proton_code_rehearsal import BACKUP_PATHS, UNIT, backup_filter, fingerprint


def capture(baseline: Path, root: Path, directory: Path) -> Path:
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
    if attestation.registered_units(baseline, root, [UNIT.name])["matched"] != 1:
        raise live.WindowError("BASELINE_UNIT_MISMATCH")
    original = fingerprint(root, BACKUP_PATHS)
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
        with tarfile.open(archive, "r:") as content:
            for member in content:
                backup_filter(member, str(destination))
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
    args = parser.parse_args()
    try:
        destination = capture(args.baseline, args.root, args.output)
    except (OSError, ValueError, tarfile.TarError, subprocess.SubprocessError, live.WindowError) as exc:
        parser.exit(2, f"BACKUP=FAIL {exc}\n")
    print(f"BACKUP=PASS DIR={destination}")


if __name__ == "__main__":
    main()
