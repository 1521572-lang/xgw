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


# https://groups.google.com/g/golang-announce/c/m-SiZ8ZdQyI/m/aUSQXs10AQAJ
# GO-2026-7038 applies only to Go 1.27. The other five cover both lines.
DECEMBER_ADVISORIES = {
    "GO-2026-7037": (26, 27),
    "GO-2026-7038": (27,),
    "GO-2026-7039": (26, 27),
    "GO-2026-7049": (26, 27),
    "GO-2026-7051": (26, 27),
    "GO-2026-7052": (26, 27),
}


def _december_version(go_version: str) -> tuple[int, int] | None:
    match = re.fullmatch(r"go1\.([0-9]{1,2})\.(0|[1-9][0-9]{0,2})", go_version)
    if not match:
        return None
    minor, patch = (int(value) for value in match.groups())
    if minor not in DECEMBER_PATCH_FLOORS:
        return None
    return minor, patch


def december_bulletin_status(go_version: str) -> str:
    version = _december_version(go_version)
    if version is None:
        return "unknown"
    minor, patch = version
    floor = DECEMBER_PATCH_FLOORS[minor]
    return "below_bulletin_floor" if patch < floor else "meets_bulletin_floor"


def december_advisories(go_version: str) -> dict[str, str]:
    """Classify the Go version alone. This says nothing about call paths in the application."""
    version = _december_version(go_version)
    if version is None:
        return dict.fromkeys(DECEMBER_ADVISORIES, "unknown")
    minor, patch = version
    below_floor = patch < DECEMBER_PATCH_FLOORS[minor]
    return {
        report: "in_range" if below_floor and minor in lines else "outside_range"
        for report, lines in DECEMBER_ADVISORIES.items()
    }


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
    parser.add_argument("--december-scope", action="store_true",
                        help="диапазоны версий Go по шести сообщениям от 8 декабря 2026 года")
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
    output: dict[str, object] = dict(result)
    if args.december_scope:
        output["december_advisories"] = december_advisories(result["go_version"])
    print(json.dumps(output, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
