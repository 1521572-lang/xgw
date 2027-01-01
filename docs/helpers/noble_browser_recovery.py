"""Find the accepted browser pair, or seal a new independent Noble preparation."""

from __future__ import annotations

import argparse
import json
import os
import stat
import subprocess
from pathlib import Path

from . import noble_browser_image as browser

# The 2026-12-17 browser reuse report pins both files, including the guest path.
NOBLE = "b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747"
IMAGE = "41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8"
RECORD = "f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad"


def private_directory(path: Path) -> bool:
    info = path.lstat()
    return (stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
            and not info.st_mode & 0o022 and path.resolve(strict=True) == path)


def check_files(cache: Path, image_sha: str, record_sha: str) -> None:
    if not private_directory(cache):
        raise ValueError("Expected a private cache directory without symlinks")
    for name, expected in ((browser.RECORD, record_sha), (browser.CACHED_IMAGE, image_sha)):
        file = cache / name
        info = file.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                or stat.S_IMODE(info.st_mode) != 0o400):
            raise ValueError(f"Expected an owned read-only regular file: {name}")
        if browser.digest(file) != expected:
            raise ValueError(f"Unexpected digest: {name}")


def locate(root: Path, explicit: Path | None = None) -> Path | None:
    """Look only in the directories created by the original preparation task."""
    if explicit is not None:
        if not explicit.is_absolute():
            raise ValueError("Use an absolute cache path")
        try:
            explicit.lstat()
        except FileNotFoundError:
            return None
        check_files(explicit, IMAGE, RECORD)
        return explicit

    rejected = False
    for parent in sorted(root.glob("xgw-noble-browser-image.????????")):
        if not private_directory(parent):
            continue
        cache = parent / "cache"
        try:
            cache.lstat()
        except FileNotFoundError:
            continue
        try:
            check_files(cache, IMAGE, RECORD)
        except (OSError, ValueError):
            rejected = True
            continue
        return cache
    if rejected:
        raise ValueError("Found cache directories but none matched the accepted pair")
    return None


def recover(args: argparse.Namespace) -> dict | None:
    if args.action == "locate":
        cache = locate(Path("/var/tmp"), args.cache)
        if cache is None:
            return None
        data = json.loads((cache / browser.RECORD).read_bytes())
        return dict(data, origin="ACCEPTED", cache=str(cache), record_sha256=RECORD)

    # Never adopt an arbitrary existing qcow2 as a replacement. seal checks the
    # backing chain, the base digest, qemu-img and the preparation shutdown.
    cache = args.cache
    if (not cache.is_absolute() or not private_directory(cache.parent)
            or cache.exists() or cache.is_symlink()):
        raise ValueError("Use a new absolute cache path under a private directory")
    record = browser.seal(
        args.accepted.resolve(strict=True), NOBLE, args.prepared.resolve(strict=True),
        cache, args.browser_root, args.serial_log, args.qemu_exit,
    )
    record_sha = browser.digest(cache / browser.RECORD)
    check_files(cache, record["image_sha256"], record_sha)
    return dict(record, origin="REBUILT", cache=str(cache), record_sha256=record_sha)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("locate").add_argument("--cache", type=Path)
    seal = commands.add_parser("seal")
    for name in ("accepted", "prepared", "cache", "serial-log"):
        seal.add_argument("--" + name, required=True, type=Path)
    seal.add_argument("--browser-root", required=True)
    seal.add_argument("--qemu-exit", type=int, required=True)
    args = parser.parse_args(argv)
    if os.geteuid() == 0:
        parser.error("Use an ordinary user for browser image preparation")
    try:
        source = recover(args)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"CACHE_SOURCE=REJECTED {error}\n")
    if source is None:
        print(json.dumps({"origin": "MISSING"}))
        return 77
    print(json.dumps(source, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
