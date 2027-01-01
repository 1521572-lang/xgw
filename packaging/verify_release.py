#!/usr/bin/env python3
"""Verify an XGW Linux release against a commit and ref obtained independently."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess


REPOSITORY = "1521572-lang/xgw"
REPOSITORY_ID = "1412608423"
SIGNER = f"{REPOSITORY}/.github/workflows/linux-release-provenance.yml"
PROVENANCE_TYPE = "https://slsa.dev/provenance/v1"
REPOSITORY_ID_QUERY = ".[].verificationResult.signature.certificate.sourceRepositoryIdentifier"


def verify_checksum(archive: Path) -> None:
    checksum = archive.with_name(archive.name + ".sha256")
    if not checksum.is_file():
        raise ValueError(f"Файл SHA-256 не найден: {checksum}")

    # Accept a single sha256sum record for this basename, including spaces.
    name = os.fsencode(archive.name)
    with checksum.open("rb") as stream:
        record = stream.read(64 + 2 + len(name) + 3)
    match = re.fullmatch(rb"([a-fA-F0-9]{64}) [ *]([^\r\n]+)(?:\r?\n)?", record)
    if not match or match[2] != name:
        raise ValueError(f"Неверная запись SHA-256 для архива: {archive.name}")
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != match[1].decode("ascii").lower():
        raise ValueError(f"SHA-256 архива не совпадает с контрольной суммой: {archive.name}")


def verify(archive, *, commit, ref, bundle=None, trusted_root=None):
    if not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("Укажите полный SHA коммита из доверенного источника")
    if not re.fullmatch(r"refs/(?:tags/v|heads/test/xgw-release-provenance-)[\w.+-]+", ref,
                        flags=re.ASCII):
        raise ValueError("Укажите полный ref тега выпуска или ветки приёмки происхождения")
    if (bundle is None) != (trusted_root is None):
        raise ValueError("Для автономной проверки укажите и --bundle, и --trusted-root")
    for path in (archive, bundle, trusted_root):
        if path is not None and not path.is_file():
            raise ValueError(f"Файл не найден: {path}")

    verify_checksum(archive)
    command = [
        "gh", "attestation", "verify", str(archive.resolve()), "--hostname", "github.com",
        "--repo", REPOSITORY, "--signer-workflow", SIGNER, "--signer-digest", commit,
        "--source-digest", commit, "--source-ref", ref, "--deny-self-hosted-runners",
        "--predicate-type", PROVENANCE_TYPE, "--format", "json", "--jq", REPOSITORY_ID_QUERY,
    ]
    if bundle is not None:
        command.extend(["--bundle", str(bundle.resolve()), "--custom-trusted-root",
                        str(trusted_root.resolve())])
    env = {**os.environ, "GH_HOST": "github.com", "GH_PROMPT_DISABLED": "1",
           "GH_NO_UPDATE_NOTIFIER": "1"}
    env.pop("GH_DEBUG", None)
    verified = subprocess.run(command, env=env, check=True, stdout=subprocess.PIPE,
                              text=True, timeout=90)
    identifiers = verified.stdout.splitlines()
    if not identifiers or any(identifier != REPOSITORY_ID for identifier in identifiers):
        raise ValueError("Подтверждённая аттестация не содержит ожидаемый ID репозитория XGW")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--commit", required=True, help="trusted full Git commit SHA")
    parser.add_argument("--ref", required=True, help="trusted full Git ref, e.g. refs/tags/v0.2.0")
    parser.add_argument("--bundle", type=Path, help="Sigstore bundle for offline verification")
    parser.add_argument("--trusted-root", type=Path, help="independently obtained Sigstore roots")
    args = parser.parse_args(argv)
    try:
        verify(args.archive, commit=args.commit, ref=args.ref,
               bundle=args.bundle, trusted_root=args.trusted_root)
    except subprocess.CalledProcessError:
        parser.exit(1, "GitHub CLI отклонил проверку происхождения архива\n")
    except subprocess.TimeoutExpired:
        parser.exit(1, "Истекло время проверки происхождения архива\n")
    except (OSError, ValueError) as error:
        if isinstance(error, FileNotFoundError) and error.filename == "gh":
            parser.exit(1, "Не найден GitHub CLI (gh) с поддержкой gh attestation verify\n")
        parser.exit(1, f"{error}\n")
    print(f"Происхождение архива подтверждено: {args.ref} ({args.commit})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
