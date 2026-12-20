"""Compare pinned Git commits before testing an integration candidate."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections.abc import Iterable
from pathlib import Path, PurePosixPath

RELEASE = "packaging/release-files.txt"
GUI = "src/xgw/gui/proton-files.txt"
UPSTREAM = "third_party/zapret2/UPSTREAM.json"
MANIFESTS = (RELEASE, GUI, UPSTREAM)


class PreflightError(ValueError):
    """A failed comparison with a stable report reason."""


def git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(repo), *args],
        stderr=subprocess.PIPE, timeout=30,
    )


def check_pin(repo: Path, pin: str) -> None:
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", pin):
        raise PreflightError("full_commit_required")
    if git(repo, "rev-parse", "--verify", f"{pin}^{{commit}}").decode().strip() != pin:
        raise PreflightError("commit_pin_mismatch")


def input_paths(names: Iterable[str], prefix: str = "") -> list[str]:
    result = []
    for name in names:
        path = PurePosixPath(name)
        if (not path.parts or path.is_absolute() or ".." in path.parts
                or "\\" in name or name != path.as_posix()):
            raise PreflightError("invalid_release_input_path")
        result.append(prefix + name)
    if not result:
        raise PreflightError("empty_release_input_list")
    return result


def release_inputs(repo: Path, rev: str) -> dict[str, tuple[bytes, bytes]]:
    entries = {}
    for line in git(repo, "ls-tree", "-r", "-z", "--full-tree", rev).split(b"\0"):
        if line:
            header, name = line.split(b"\t", 1)
            mode, kind, oid = header.split()
            if kind == b"blob" and mode in (b"100644", b"100755"):
                entries[name] = (mode, oid)

    def read(path: str) -> tuple[bytes, bytes]:
        try:
            return entries[path.encode()]
        except KeyError:
            raise PreflightError("missing_regular_release_input") from None

    release, gui, upstream = (
        git(repo, "cat-file", "blob", read(path)[1].decode()) for path in MANIFESTS
    )
    manifest = json.loads(upstream)
    upstream_files = manifest.get("files") if isinstance(manifest, dict) else None
    if not isinstance(upstream_files, dict):
        raise PreflightError("invalid_upstream_manifest")
    names = (input_paths(release.decode().splitlines())
             + input_paths(gui.decode().splitlines(), "vpn_ui/")
             + input_paths(upstream_files, "third_party/zapret2/"))
    if len(set(names)) != len(names):
        raise PreflightError("duplicate_release_input")
    return {path: read(path) for path in sorted(set(names).union(MANIFESTS))}


def compare_history(repo: Path, target: str, candidate: str) -> dict:
    left, right = map(int, git(repo, "rev-list", "--left-right", "--count",
                               f"{target}...{candidate}").split())
    return {"target": target, "target_only": left, "candidate_only": right}


def preflight(repo: Path, accepted: str, candidate: str, targets: list[str]) -> dict:
    if git(repo, "rev-parse", "--is-shallow-repository").strip() != b"false":
        raise PreflightError("full_git_history_required")
    for pin in (accepted, candidate, *targets):
        check_pin(repo, pin)
    installed = release_inputs(repo, accepted)
    proposed = release_inputs(repo, candidate)
    history = compare_history(repo, accepted, candidate)
    target_history = [compare_history(repo, target, candidate) for target in targets]
    added = sorted(proposed.keys() - installed.keys())
    removed = sorted(installed.keys() - proposed.keys())
    changed = sorted(name for name in installed.keys() & proposed.keys()
                     if installed[name] != proposed[name])
    return {
        "ok": not (added or removed or changed or history["target_only"]
                   or any(row["target_only"] for row in target_history)),
        "accepted": accepted,
        "candidate": candidate,
        "accepted_history": history,
        "targets": target_history,
        "release_inputs": {"accepted_count": len(installed), "candidate_count": len(proposed),
                           "added": added, "removed": removed, "changed": changed},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--accepted", required=True, help="Full commit of the accepted release")
    parser.add_argument("--candidate", required=True, help="Full candidate commit")
    parser.add_argument("--target", required=True, action="append", help="Full target commit")
    args = parser.parse_args(argv)
    try:
        result = preflight(args.repo, args.accepted, args.candidate, args.target)
    except PreflightError as error:
        result = {"ok": False, "reason": str(error)}
    except (OSError, subprocess.SubprocessError, ValueError):
        result = {"ok": False, "reason": "git_or_manifest_unavailable"}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
