"""Prepare and reuse a checked Noble browser image without booting the cached file."""

import argparse
import json
import os
import re
import subprocess
from pathlib import Path

from .noble_image_cache import create_overlay, seal_image
from .noble_image_cache import digest as digest
from .noble_image_cache import information as information
from .noble_image_cache import qemu_image as qemu_image

CACHED_IMAGE = "browser-base.qcow2"
RECORD = "browser-base.json"
PLAYWRIGHT = "1.66.0"


def seal(
    accepted: Path, accepted_sha: str, prepared: Path, cache: Path,
    browser_root: str, serial: Path, qemu_exit: int,
) -> dict:
    if not re.fullmatch(r"/var/tmp/xgw-[A-Za-z0-9._-]+", browser_root):
        raise ValueError("Use the private browser preparation directory in the guest")
    image_sha = seal_image(accepted, accepted_sha, prepared, cache / CACHED_IMAGE, serial, qemu_exit)
    record = {"schema": 1, "accepted_sha256": accepted_sha, "image_sha256": image_sha,
              "playwright": PLAYWRIGHT, "browser_root": browser_root}
    path = cache / RECORD
    path.write_text(json.dumps(record, sort_keys=True) + "\n", encoding="utf-8")
    path.chmod(0o400)
    return record


def overlay(cache: Path, accepted_sha: str, work: Path) -> dict:
    image = cache / CACHED_IMAGE
    record = json.loads((cache / RECORD).read_text(encoding="utf-8"))
    if (not isinstance(record, dict) or record.get("schema") != 1
            or record.get("accepted_sha256") != accepted_sha
            or record.get("playwright") != PLAYWRIGHT
            or not re.fullmatch(r"/var/tmp/xgw-[A-Za-z0-9._-]+",
                                str(record.get("browser_root")))):
        raise ValueError("The cached image record does not match the requested browser setup")
    trial = create_overlay(image, record.get("image_sha256"), work)
    return {**record, "trial": str(trial)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    prepare = commands.add_parser("seal")
    prepare.add_argument("--accepted", required=True, type=Path)
    prepare.add_argument("--prepared", required=True, type=Path)
    prepare.add_argument("--browser-root", required=True)
    prepare.add_argument("--serial-log", required=True, type=Path)
    prepare.add_argument("--qemu-exit", required=True, type=int)
    trial = commands.add_parser("overlay")
    trial.add_argument("--work", required=True, type=Path)
    for command in (prepare, trial):
        command.add_argument("--accepted-sha256", required=True)
        command.add_argument("--cache", required=True, type=Path)
    args = parser.parse_args(argv)
    if os.geteuid() == 0:
        parser.error("Use an ordinary user for the browser image")
    if not re.fullmatch(r"[a-f0-9]{64}", args.accepted_sha256):
        parser.error("Use the SHA-256 from the accepted Noble report")
    try:
        if args.action == "seal":
            result = seal(args.accepted.resolve(strict=True), args.accepted_sha256,
                          args.prepared.resolve(strict=True), args.cache.resolve(),
                          args.browser_root, args.serial_log, args.qemu_exit)
        else:
            result = overlay(args.cache.resolve(strict=True), args.accepted_sha256,
                             args.work.resolve())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
