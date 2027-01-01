"""Export an exact Flash handoff from Git without changing the checkout."""

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def _git(*args: str) -> bytes:
    return subprocess.check_output(
        ["git", *args], stderr=subprocess.PIPE, timeout=60,
    )


def _pinned_blob(task: str, path: str, expected: str, label: str) -> bytes:
    data = _git("cat-file", "blob", f"{task}:{path}")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{label}_SHA256_MISMATCH")
    return data


def export(
    task: str, card: str, card_sha256: str, bundle: str, bundle_sha256: str,
    candidate: str, ref: str, output: Path,
) -> None:
    """Only publish the file after the card, bundle and single advertised head agree."""
    if not all(re.fullmatch(r"[a-f0-9]{40}", value) for value in (task, candidate)):
        raise ValueError("COMMIT_PIN_INVALID")
    if not all(re.fullmatch(r"[a-f0-9]{64}", value) for value in (card_sha256, bundle_sha256)):
        raise ValueError("DIGEST_PIN_INVALID")
    if (not re.fullmatch(r"docs/handoff/[A-Za-z0-9_-]+\.md", card)
            or not re.fullmatch(r"docs/handoff/artifacts/[A-Za-z0-9_-]+\.bundle", bundle)
            or not re.fullmatch(r"refs/heads/codex/[A-Za-z0-9_-]+", ref)):
        raise ValueError("HANDOFF_PATH_INVALID")
    _pinned_blob(task, card, card_sha256, "CARD")
    data = _pinned_blob(task, bundle, bundle_sha256, "BUNDLE")
    with TemporaryDirectory(dir=output.parent) as temp:
        staged = Path(temp) / "code.bundle"
        staged.write_bytes(data)
        staged.chmod(0o600)
        _git("bundle", "verify", str(staged))
        if _git("bundle", "list-heads", str(staged)) != f"{candidate} {ref}\n".encode():
            raise ValueError("BUNDLE_HEAD_MISMATCH")
        # A previous attempt must never be silently replaced or reused.
        output.hardlink_to(staged)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True)
    parser.add_argument("--card", required=True)
    parser.add_argument("--card-sha256", required=True)
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--bundle-sha256", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        export(**vars(args))
    except ValueError as exc:
        print(f"HANDOFF=BLOCKED {exc}", file=sys.stderr)
        return 2
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"HANDOFF=BLOCKED {type(exc).__name__}", file=sys.stderr)
        return 2
    print(f"HANDOFF=PASS CANDIDATE={args.candidate} BUNDLE_SHA256={args.bundle_sha256}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
