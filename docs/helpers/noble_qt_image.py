"""Seal a prepared Qt test guest and reuse it through independently pinned overlays."""

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

from .noble_image_cache import create_overlay, digest, seal_image

CACHED_IMAGE = "unit-qt-base.qcow2"
RECORD = "unit-qt-base.json"
ENVIRONMENT = "unit-qt-environment.txt"
PROFILE = "noble-unit-qt"


def seal(
    accepted: Path, accepted_sha: str, prepared: Path, cache: Path,
    environment: Path, environment_sha: str, serial: Path, qemu_exit: int,
) -> dict:
    contents = environment.read_bytes()
    if not contents or hashlib.sha256(contents).hexdigest() != environment_sha:
        raise ValueError("Qt preparation environment digest differs")
    image_sha = seal_image(accepted, accepted_sha, prepared, cache / CACHED_IMAGE, serial, qemu_exit)
    manifest = cache / ENVIRONMENT
    manifest.write_bytes(contents)
    manifest.chmod(0o400)
    record = {"schema": 1, "profile": PROFILE, "accepted_sha256": accepted_sha,
              "image_sha256": image_sha, "environment_sha256": environment_sha}
    path = cache / RECORD
    path.write_text(json.dumps(record, sort_keys=True) + "\n", encoding="utf-8")
    path.chmod(0o400)
    return record


def overlay(cache: Path, accepted_sha: str, image_sha: str, environment_sha: str, work: Path) -> dict:
    expected = {"schema": 1, "profile": PROFILE, "accepted_sha256": accepted_sha,
                "image_sha256": image_sha, "environment_sha256": environment_sha}
    record = json.loads((cache / RECORD).read_text(encoding="utf-8"))
    if record != expected:
        raise ValueError("The cached Qt image record does not match the confirmed setup")
    manifest = cache / ENVIRONMENT
    if manifest.is_symlink() or digest(manifest) != environment_sha:
        raise ValueError("Cached Qt environment digest differs")
    trial = create_overlay(cache / CACHED_IMAGE, image_sha, work)
    return {**record, "trial": str(trial)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    prepare = commands.add_parser("seal")
    prepare.add_argument("--accepted", required=True, type=Path)
    prepare.add_argument("--prepared", required=True, type=Path)
    prepare.add_argument("--environment", required=True, type=Path)
    prepare.add_argument("--serial-log", required=True, type=Path)
    prepare.add_argument("--qemu-exit", required=True, type=int)
    trial = commands.add_parser("overlay")
    trial.add_argument("--image-sha256", required=True)
    trial.add_argument("--work", required=True, type=Path)
    for command in (prepare, trial):
        command.add_argument("--accepted-sha256", required=True)
        command.add_argument("--environment-sha256", required=True)
        command.add_argument("--cache", required=True, type=Path)
    args = parser.parse_args(argv)
    if os.geteuid() == 0:
        parser.error("Use an ordinary user for the Qt image")
    sums = (args.accepted_sha256, args.environment_sha256)
    if args.action == "overlay":
        sums += (args.image_sha256,)
    if any(not re.fullmatch(r"[a-f0-9]{64}", checksum) for checksum in sums):
        parser.error("Use full SHA-256 digests")
    try:
        if args.action == "seal":
            result = seal(args.accepted.resolve(strict=True), args.accepted_sha256,
                          args.prepared.resolve(strict=True), args.cache.resolve(), args.environment,
                          args.environment_sha256, args.serial_log, args.qemu_exit)
        else:
            result = overlay(args.cache.resolve(strict=True), args.accepted_sha256,
                             args.image_sha256, args.environment_sha256, args.work.resolve())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
