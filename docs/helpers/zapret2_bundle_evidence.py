"""Compare installed zapret2 files with a validated archive and a publisher digest."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

CORE_FILES = ("nfqws2", "lua/zapret-lib.lua", "lua/zapret-antidpi.lua")
MAX_FILE_SIZE = 64 * 1024 * 1024


def file_evidence(path: Path) -> tuple[str, str | None]:
    try:
        if path.resolve(strict=True) != path:
            return "LINKED", None
        info = path.stat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_FILE_SIZE:
            return "UNSUPPORTED", None
        with path.open("rb") as stream:
            return "READ", hashlib.file_digest(stream, "sha256").hexdigest()
    except FileNotFoundError:
        return "MISSING", None
    except (OSError, RuntimeError):
        return "UNREADABLE", None


def compare(installed: Path, reference: Path, publisher_digest: str) -> dict:
    from xgw.zapret2_bundle import validate

    if not re.fullmatch(r"[a-f0-9]{64}", publisher_digest):
        raise ValueError("invalid publisher SHA-256")
    expected = validate(reference)["files"]
    installed = installed.absolute()
    resolved = installed.resolve()
    layout = "LINKED" if installed != resolved else "DIRECT"
    if not resolved.is_dir():
        return {"layout": layout, "installed": "UNAVAILABLE"}

    files = {}
    publisher = "UNAVAILABLE"
    for name in CORE_FILES:
        outcome, digest = file_evidence(resolved / name)
        if digest is not None:
            outcome = "MATCH" if digest == expected[name] else "DIFFERENT"
            if name == "nfqws2":
                publisher = "MATCH" if digest == publisher_digest else "DIFFERENT"
        files[name] = outcome
    manifest_path = resolved / "bundle.json"
    manifest = "LINKED" if manifest_path.is_symlink() else (
        "PRESENT" if manifest_path.is_file() else "ABSENT"
    )
    return {"layout": layout, "installed": "AVAILABLE", "manifest": manifest,
            "xgw_archive": files, "publisher_binary": publisher}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed", required=True, type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--publisher-sha256", required=True)
    args = parser.parse_args()
    try:
        result = compare(args.installed, args.reference, args.publisher_sha256)
    except (OSError, ValueError, RuntimeError):
        print("zapret2 evidence unavailable", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    raise SystemExit(main())
