"""Check a direct XGW APK update against the exact previous APK."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

PACKAGE = "net.xgw.android"
ANDROID = "{http://schemas.android.com/apk/res/android}"
SIGNER_SHA256 = re.compile(
    r"^Signer #(\d+) certificate SHA-256 digest: ([0-9a-f]{64})\s*$", re.IGNORECASE | re.MULTILINE,
)


@dataclass(frozen=True)
class Apk:
    package: str
    version: int
    certificate: str


def _read(argv: list[str], label: str, description: str) -> str:
    try:
        return subprocess.run(
            argv, check=True, capture_output=True, text=True, encoding="utf-8", timeout=45,
        ).stdout
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"{label}: {description} (код {exc.returncode})") from exc
    except (OSError, subprocess.TimeoutExpired, UnicodeError) as exc:
        raise ValueError(f"{label}: {description} ({type(exc).__name__})") from exc


def inspect(path: Path, label: str, apksigner: str, apkanalyzer: str) -> Apk:
    if not path.is_file() or path.suffix.lower() != ".apk":
        raise ValueError(f"{label}: нужен файл APK")
    filename = str(path.resolve())
    signature = _read([apksigner, "verify", "--print-certs", filename],
                      label, "не удалось подтвердить подпись APK")
    signers = SIGNER_SHA256.findall(signature)
    if len(signers) != 1 or signers[0][0] != "1":
        raise ValueError(f"{label}: нужен APK с одним читаемым сертификатом подписи")
    manifest = _read([apkanalyzer, "manifest", "print", filename],
                     label, "не удалось прочитать манифест APK")
    try:
        root = ElementTree.fromstring(manifest)
        package = root.get("package", "")
        version = int(root.attrib[ANDROID + "versionCode"], 10)
        major = int(root.get(ANDROID + "versionCodeMajor", "0"), 10)
    except (ElementTree.ParseError, KeyError, ValueError) as exc:
        raise ValueError(f"{label}: неверный манифест или versionCode") from exc
    if root.tag != "manifest" or not package or not 0 < version <= 0xffffffff or not 0 <= major <= 0x7fffffff:
        raise ValueError(f"{label}: неверный манифест или versionCode")
    app = root.find("application")
    if (root.get("split") or root.find("uses-split") is not None
            or (app is not None and app.get(ANDROID + "isSplitRequired") == "true")):
        raise ValueError(f"{label}: требуется самостоятельный APK")
    return Apk(package, (major << 32) | version, signers[0][1].lower())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path, help="точный APK установленной версии")
    parser.add_argument("candidate", type=Path, help="APK для обновления")
    parser.add_argument("--apksigner", default="apksigner")
    parser.add_argument("--apkanalyzer", default="apkanalyzer")
    parser.add_argument(
        "--expected-cert-sha256", help="независимо утверждённый SHA-256 сертификата подписи",
    )
    args = parser.parse_args(argv)
    expected = args.expected_cert_sha256
    if expected is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", expected):
        print("APK_UPDATE=ERROR ожидаемый SHA-256 должен содержать 64 hex-символа", file=sys.stderr)
        return 2
    try:
        previous = inspect(args.previous, "прежний APK", args.apksigner, args.apkanalyzer)
        candidate = inspect(args.candidate, "кандидат", args.apksigner, args.apkanalyzer)
    except ValueError as exc:
        print(f"APK_UPDATE=ERROR {exc}", file=sys.stderr)
        return 2
    if previous.package != PACKAGE or candidate.package != previous.package:
        print(f"APK_UPDATE=REFUSED PACKAGE {previous.package} -> {candidate.package}", file=sys.stderr)
    elif candidate.certificate != previous.certificate:
        print("APK_UPDATE=REFUSED CERTIFICATE отпечатки SHA-256 различаются", file=sys.stderr)
    elif expected is not None and previous.certificate != expected.lower():
        print("APK_UPDATE=REFUSED EXPECTED_CERTIFICATE подпись не совпадает с утверждённой",
              file=sys.stderr)
    elif candidate.version <= previous.version:
        print(f"APK_UPDATE=REFUSED VERSION_CODE {previous.version} -> {candidate.version}",
              file=sys.stderr)
    else:
        confirmed = " expected_cert=matched" if expected is not None else ""
        print(f"APK_UPDATE=PASS package={PACKAGE} "
              f"versionCode={previous.version}->{candidate.version}{confirmed}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
