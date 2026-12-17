"""Read the Go build metadata of a reviewed sing-box Linux archive."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from xgw.sbcore import binary

from docs.helpers.verify_singbox_attestation import SOURCE_COMMITS

VERSIONS = ("1.14.7", "1.14.9")
MACHINES = {"amd64": "x86_64", "arm64": "aarch64"}
MAX_ARCHIVE_BYTES = 80 * 1024 * 1024
# Go security bulletin of 2026-12-08. Only classify the release lines it names.
DECEMBER_PATCH_FLOORS = {26: 12, 27: 5}


def december_bulletin_status(go_version: str) -> str:
    match = re.fullmatch(r"go1\.([0-9]{1,2})\.(0|[1-9][0-9]{0,2})", go_version)
    if not match:
        return "unknown"
    minor, patch = (int(value) for value in match.groups())
    floor = DECEMBER_PATCH_FLOORS.get(minor)
    if floor is None:
        return "unknown"
    return "below_bulletin_floor" if patch < floor else "meets_bulletin_floor"


def inventory(go: Path, version: str, arch: str, archive: Path) -> dict[str, str]:
    if not go.is_absolute():
        raise ValueError("укажите абсолютный путь к Go")
    machine = MACHINES[arch]
    if archive.name != binary.asset_name(version, "linux", machine) or not archive.is_file():
        raise ValueError("нужен файл официального Linux-архива указанной версии и архитектуры")
    with archive.open("rb") as stream:
        data = stream.read(MAX_ARCHIVE_BYTES + 1)
    if len(data) > MAX_ARCHIVE_BYTES:
        raise ValueError("архив превышает допустимый размер")
    digest = hashlib.sha256(data).hexdigest()
    if digest != binary.REVIEWED_SHA256[version][("linux", machine)]:
        raise ValueError("SHA-256 архива не совпал с закреплённым")

    with tempfile.TemporaryDirectory(prefix="xgw-singbox-go-") as temp:
        target = Path(temp) / "sing-box"
        # Write bytes only. No executable bit or archive member paths are copied.
        target.write_bytes(binary._extract_binary(data))
        result = subprocess.run(
            [str(go), "version", "-m", "-json", str(target)],
            check=True,
            capture_output=True,
            timeout=30,
            cwd=temp,
            env={
                **os.environ,
                "GOENV": "off",
                "GOFLAGS": "",
                "GOTOOLCHAIN": "local",
                "GOWORK": "off",
            },
        )

    info = json.loads(result.stdout)
    if (not isinstance(info, dict)
            or info.get("Path") != "github.com/sagernet/sing-box/cmd/sing-box"):
        raise ValueError("в метаданных нет ожидаемого пакета sing-box")
    go_version = info.get("GoVersion")
    if not isinstance(go_version, str) or not go_version.strip():
        raise ValueError("в метаданных отсутствует версия Go")
    entries = info.get("Settings")
    if not isinstance(entries, list):
        raise ValueError("в метаданных отсутствуют параметры сборки")

    expected = {"GOOS": "linux", "GOARCH": arch, "vcs.revision": SOURCE_COMMITS[version]}
    settings = {}
    for entry in entries:
        if (not isinstance(entry, dict)
                or not isinstance(key := entry.get("Key"), str)
                or not isinstance(value := entry.get("Value"), str)
                or key in settings):
            raise ValueError("некорректные параметры сборки Go")
        settings[key] = value
    for key, value in expected.items():
        if settings.get(key) != value:
            raise ValueError(f"{key} в метаданных не совпадает с ожидаемым")
    return {
        "sing_box_version": version,
        "architecture": arch,
        "archive_sha256": digest,
        "source_commit": expected["vcs.revision"],
        "go_version": go_version,
        "december_bulletin_status": december_bulletin_status(go_version),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--go", required=True, type=Path, help="абсолютный путь к проверенному Go")
    parser.add_argument("version", choices=VERSIONS)
    parser.add_argument("architecture", choices=MACHINES)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        result = inventory(args.go, args.version, args.architecture, args.archive)
    except subprocess.SubprocessError:
        print("Go не смог прочитать метаданные за отведённое время или завершился с ошибкой",
              file=sys.stderr)
        return 1
    except (OSError, UnicodeError, json.JSONDecodeError):
        print("ошибка чтения архива или JSON с метаданными Go", file=sys.stderr)
        return 1
    except (ValueError, binary.BinaryError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
