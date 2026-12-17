"""Prepare and reuse a checked Noble browser image without booting the cached file."""

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

from .noble_vm_shutdown import shutdown_evidence

CACHED_IMAGE = "browser-base.qcow2"
RECORD = "browser-base.json"
PLAYWRIGHT = "1.66.0"


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def qemu_image(*args: str | Path, timeout: int = 120) -> str:
    return subprocess.check_output(
        ["qemu-img", *map(str, args)], text=True, timeout=timeout,
    )


def information(path: Path) -> dict:
    details = json.loads(qemu_image("info", "-f", "qcow2", "--output=json", path))
    if details.get("format") != "qcow2":
        raise ValueError(f"Expected a qcow2 image: {path}")
    return details


def seal(
    accepted: Path, accepted_sha: str, prepared: Path, cache: Path,
    browser_root: str, serial: Path, qemu_exit: int,
) -> dict:
    if not re.fullmatch(r"/var/tmp/xgw-[A-Za-z0-9._-]+", browser_root):
        raise ValueError("Use the private browser preparation directory in the guest")
    if digest(accepted) != accepted_sha:
        raise ValueError("Accepted Noble image digest differs")
    if information(accepted).get("backing-filename"):
        raise ValueError("The accepted image must be self-contained")
    source = information(prepared)
    if (source.get("full-backing-filename") != str(accepted)
            or source.get("backing-filename-format") != "qcow2"):
        raise ValueError("The prepared image must directly use the accepted image")
    qemu_image("check", "-f", "qcow2", prepared)
    with serial.open(encoding="utf-8", errors="replace") as stream:
        shutdown = shutdown_evidence(stream, qemu_exit, 0)
    if shutdown["state"] != "PASS":
        raise ValueError("The prepared guest did not shut down cleanly")

    cache.mkdir(mode=0o700)
    image = cache / CACHED_IMAGE
    qemu_image("convert", "-f", "qcow2", "-O", "qcow2", prepared, image, timeout=600)
    qemu_image("check", "-f", "qcow2", image)
    if information(image).get("backing-filename") or digest(accepted) != accepted_sha:
        raise ValueError("The sealed image is not independent or the accepted image changed")
    image.chmod(0o400)
    record = {"schema": 1, "accepted_sha256": accepted_sha, "image_sha256": digest(image),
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
    if image.is_symlink() or digest(image) != record.get("image_sha256"):
        raise ValueError("Cached browser image digest differs")
    if information(image).get("backing-filename"):
        raise ValueError("Cached browser image has a backing file")
    work.mkdir(mode=0o700)
    trial = work / "trial.qcow2"
    qemu_image("create", "-f", "qcow2", "-F", "qcow2", "-b", image, trial)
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
