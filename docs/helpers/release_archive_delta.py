"""Verify an exact set of source file replacements in two pinned Linux archives."""

from __future__ import annotations

import argparse
import hashlib
import tarfile
from pathlib import Path, PurePosixPath

from .install_code_readiness import digest


def snapshot(archive: Path, checksum: str) -> dict[str, tuple[dict, str | None]]:
    """Keep member order and metadata, hashing file contents without extraction."""
    records = {}
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != checksum:
            raise ValueError(f"archive SHA-256 mismatch: {archive.name}")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:gz") as payload:
            for member in payload:
                path = PurePosixPath(member.name)
                if (not path.is_relative_to("xgw") or ".." in path.parts
                        or path.as_posix() != member.name or member.name in records):
                    raise ValueError(f"invalid or repeated archive path: {member.name}")
                if member.type not in (tarfile.DIRTYPE, tarfile.REGTYPE):
                    raise ValueError(f"unexpected archive member type: {member.name}")
                metadata = member.get_info()
                metadata["pax_headers"] = member.pax_headers
                content = None
                if member.isfile():
                    # Size and header checksum can change when a file is replaced.
                    del metadata["size"], metadata["chksum"]
                    with payload.extractfile(member) as data:
                        content = hashlib.file_digest(data, "sha256").hexdigest()
                records[member.name] = metadata, content
    return records


def compare(
    previous: Path, previous_sha256: str, archive: Path, sha256: str,
    source: Path, changed: list[str],
) -> int:
    """Require the same layout and exactly the listed changes from a pinned checkout."""
    old = snapshot(previous, previous_sha256)
    new = snapshot(archive, sha256)
    if list(old) != list(new):
        raise ValueError("archive member names or order differ")
    actual = []
    for name, (metadata, content) in new.items():
        if metadata != old[name][0]:
            raise ValueError(f"archive metadata changed: {name}")
        if content != old[name][1]:
            actual.append(name)
    if not changed or sorted(actual) != sorted(f"xgw/{name}" for name in changed):
        raise ValueError(f"unexpected changed files: {sorted(actual)}")
    source = source.resolve(strict=True)
    for name in changed:
        if digest(source / name) != new[f"xgw/{name}"][1]:
            raise ValueError(f"archive differs from pinned source: {name}")
    return len(new)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", required=True, type=Path)
    parser.add_argument("--previous-sha256", required=True)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("changed", nargs="+", help="Expected paths relative to the source root")
    args = parser.parse_args()
    try:
        count = compare(args.previous, args.previous_sha256, args.archive, args.sha256,
                        args.source, args.changed)
    except (OSError, EOFError, ValueError, tarfile.TarError) as error:
        parser.exit(1, f"ARCHIVE_DELTA=FAIL {error}\n")
    print(f"ARCHIVE_DELTA=PASS MEMBERS={count} CHANGED={len(args.changed)}")


if __name__ == "__main__":
    main()
