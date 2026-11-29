"""Verify the release tag and builder identity of a reviewed sing-box Linux archive."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "SagerNet/sing-box"
WORKFLOW = f"{REPO}/.github/workflows/build.yml"
SOURCE_REF = "refs/heads/stable"
# Commits resolved from the official v1.14.3 and v1.14.5 Git tags.
SOURCE_COMMITS = {
    "1.14.3": "7054cac5124465ffdb145870d7c01885566711b1",
    "1.14.5": "a6844a780ba173e189a018d0ac62df67cd50b8e9",
}


def verify(version: str, archive: Path) -> None:
    commit = SOURCE_COMMITS.get(version)
    if commit is None:
        raise ValueError("версия sing-box не сверена для приёмки")
    names = {f"sing-box-{version}-linux-{arch}.tar.gz" for arch in ("amd64", "arm64")}
    if archive.name not in names or archive.is_symlink() or not archive.is_file():
        raise ValueError("нужен обычный файл официального Linux-архива указанной версии")
    gh = shutil.which("gh")
    if gh is None:
        raise RuntimeError("нужен GitHub CLI с командами release verify-asset и attestation verify")
    path = str(archive.resolve())
    env = {**os.environ, "GH_HOST": "github.com", "GH_PROMPT_DISABLED": "1",
           "GH_NO_UPDATE_NOTIFIER": "1"}
    env.pop("GH_DEBUG", None)
    phases = (
        ("RELEASE_TAG", [gh, "release", "verify-asset", f"v{version}", path, "--repo", REPO]),
        ("BUILD_PROVENANCE", [
            gh, "attestation", "verify", path, "--repo", REPO, "--signer-workflow", WORKFLOW,
            "--source-ref", SOURCE_REF, "--source-digest", commit, "--deny-self-hosted-runners",
            "--predicate-type", "https://slsa.dev/provenance/v1",
        ]),
    )
    for phase, argv in phases:
        try:
            subprocess.run(argv, env=env, check=True, timeout=90)
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(f"{phase}=FAIL (gh завершился с кодом {exc.returncode})") from exc
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"{phase}=TIMEOUT") from exc
        print(f"{phase}=PASS", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=SOURCE_COMMITS)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        verify(args.version, args.archive)
    except (ValueError, RuntimeError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
