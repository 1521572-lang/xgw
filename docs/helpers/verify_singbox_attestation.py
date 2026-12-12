"""Verify the release tag and builder identity of a reviewed sing-box Linux archive."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = "SagerNet/sing-box"
WORKFLOW = f"{REPO}/.github/workflows/build.yml"
SOURCE_REF = "refs/heads/stable"
LINUX_ARCHES = ("amd64", "arm64")
# Commits resolved from official release tags.
SOURCE_COMMITS = {
    "1.14.3": "7054cac5124465ffdb145870d7c01885566711b1",
    "1.14.5": "a6844a780ba173e189a018d0ac62df67cd50b8e9",
    "1.14.7": "36c518d82febfc36a2ce65ab5557ab14948e9afa",
}
# Candidate pins from GitHub release metadata. The explicit check runs before admission
# to --reviewed and before any change to the binary selected by XGW.
CANDIDATE_ARCHIVES = {
    "1.14.9": (
        "45705f2fd5aaece9b64ee55802b5ec04e658c6a0",
        {
            "amd64": "24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33",
            "arm64": "4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505",
        },
    ),
}


def verify(version: str, archive: Path) -> None:
    candidate = CANDIDATE_ARCHIVES.get(version)
    commit = candidate[0] if candidate is not None else SOURCE_COMMITS.get(version)
    if commit is None:
        raise ValueError("версия sing-box не сверена для приёмки")
    names = {f"sing-box-{version}-linux-{arch}.tar.gz": arch for arch in LINUX_ARCHES}
    if archive.name not in names or archive.is_symlink() or not archive.is_file():
        raise ValueError("нужен обычный файл официального Linux-архива указанной версии")
    if candidate is not None:
        expected = candidate[1][names[archive.name]]
        with archive.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != expected:
            raise ValueError("ARCHIVE_SHA256=FAIL (хеш архива не совпал с закреплённым)")
        print("ARCHIVE_SHA256=PASS", flush=True)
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


def _download_archive(version: str, archive: Path) -> None:
    url = f"https://github.com/{REPO}/releases/download/v{version}/{archive.name}"
    subprocess.run([
        "curl", "-q", "--fail", "--silent", "--show-error", "--location",
        "--proto", "=https", "--proto-redir", "=https",
        "--max-time", "180", "--retry", "1", "--retry-max-time", "365",
        "--max-filesize", str(80 * 1024 * 1024), "--output", str(archive), url,
    ], check=True, timeout=370)


def verify_reviewed(arch: str | None = None) -> int:
    """Verify the reviewed archives for one or both Linux architectures."""
    if shutil.which("gh") is None:
        raise RuntimeError("нужен GitHub CLI с командами release verify-asset и attestation verify")
    failed = 0
    architectures = LINUX_ARCHES if arch is None else (arch,)
    with tempfile.TemporaryDirectory(prefix="xgw-singbox-proof-") as temp:
        for version in SOURCE_COMMITS:
            for architecture in architectures:
                archive = Path(temp) / f"sing-box-{version}-linux-{architecture}.tar.gz"
                print(f"ARCHIVE {version} {architecture}", flush=True)
                try:
                    _download_archive(version, archive)
                    verify(version, archive)
                except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as exc:
                    # Child diagnostics are already printed. Avoid repeating full paths and argv.
                    detail = exc if isinstance(exc, (ValueError, RuntimeError)) else type(exc).__name__
                    print(f"ARCHIVE_FAIL {version} {architecture}: {detail}",
                          file=sys.stderr, flush=True)
                    failed += 1
                else:
                    print(f"ARCHIVE_PASS {version} {architecture}", flush=True)
                finally:
                    archive.unlink(missing_ok=True)
    print(f"ATTESTATIONS={'FAIL' if failed else 'PASS'}", flush=True)
    return int(bool(failed))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewed", action="store_true",
                        help="скачать и проверить все закреплённые архивы")
    parser.add_argument("--arch", choices=LINUX_ARCHES, help="архитектура для --reviewed")
    parser.add_argument("version", choices=sorted(SOURCE_COMMITS.keys() | CANDIDATE_ARCHIVES.keys()),
                        nargs="?")
    parser.add_argument("archive", type=Path, nargs="?")
    args = parser.parse_args()
    if args.reviewed and (args.version is not None or args.archive is not None):
        parser.error("--reviewed используется без версии и пути к архиву")
    if not args.reviewed:
        if args.arch is not None:
            parser.error("--arch используется только с --reviewed")
        if args.version is None or args.archive is None:
            parser.error("укажите версию и архив или --reviewed")
    try:
        if args.reviewed:
            return verify_reviewed(args.arch)
        verify(args.version, args.archive)
    except (ValueError, RuntimeError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
