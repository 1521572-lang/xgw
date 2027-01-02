"""Check the local inputs for the A31 Android acceptance in an offline VM."""

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import NamedTuple

ANDROID = Path(__file__).resolve().parents[2] / "android"
WRAPPER = "gradle/wrapper/gradle-wrapper.jar"
WRAPPER_SHA256 = "497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7"
PINS = {
    "Xray-android-arm64-v8a.zip": (
        "edcefc25b9b3195b11e18624c8269a969d6aabc39c6298a9a5ab29de15d46f3b"
    ),
    "Xray-android-amd64.zip": "48c266cdb9660dade968814e2f91d84e6aff534b7c3762ca3e385fb8aa475bd8",
    "gradle-9.6.1-bin.zip": "9c0f7faeeb306cb14e4279a3e084ca6b596894089a0638e68a07c945a32c9e14",
    "xray": "e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d",
    "geoip.dat": "283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4",
    "geosite.dat": "daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7",
}


class Input(NamedTuple):
    status: str
    sha256: str | None


def inspect_file(path: Path, expected: str) -> Input:
    """Check a regular file without executing it or following a link at the input name."""
    try:
        if path.is_symlink():
            return Input("INVALID", None)
        if not path.exists():
            return Input("MISSING", None)
        if not path.is_file():
            return Input("INVALID", None)
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
    except OSError:
        return Input("INVALID", None)
    return Input("MATCH" if digest == expected else "INVALID", digest)


def local_path(variable: str, suffix: str = "") -> Path | None:
    value = os.environ.get(variable)
    if not value or not Path(value).is_absolute():
        return None
    return Path(value) / suffix


def tool(variable: str, suffix: str = "", *, executable: bool = False) -> bool:
    path = local_path(variable, suffix)
    return bool(path and path.is_file() and os.access(path, os.X_OK if executable else os.R_OK))


def prerequisites(directory: Path) -> dict:
    """Presence only. Offline resolution and actual builds remain separate checks."""
    files = {name: inspect_file(directory / name, digest) for name, digest in PINS.items()}
    files[WRAPPER] = inspect_file(ANDROID / WRAPPER, WRAPPER_SHA256)
    cache = local_path("GRADLE_USER_HOME", "caches/modules-2/files-2.1")
    try:
        has_cache = bool(cache and cache.is_dir() and any(cache.iterdir()))
    except OSError:
        has_cache = False
    tools = {
        "java": tool("JAVA_HOME", "bin/java", executable=True),
        "keytool": tool("JAVA_HOME", "bin/keytool", executable=True),
        "kotlinc": tool("KOTLINC", executable=True),
        "junit": tool("JUNIT4"),
        "hamcrest": tool("HAMCREST"),
        "android.jar": tool("ANDROID_HOME", "platforms/android-36/android.jar"),
        "aapt2": tool("ANDROID_HOME", "build-tools/36.0.0/aapt2", executable=True),
        "apksigner": tool("ANDROID_HOME", "build-tools/36.0.0/apksigner", executable=True),
        "apkanalyzer": tool("XGW_TEST_APKANALYZER", executable=True),
        "ndk": tool("ANDROID_HOME", "ndk/28.2.13676358/source.properties"),
        "cmake": tool("ANDROID_HOME", "cmake/3.22.1/bin/cmake", executable=True),
        "gradle_cache": has_cache,
    }
    available = {name for name, item in files.items() if item.status == "MATCH"}
    available.update(name for name, present in tools.items() if present)
    gradle = [WRAPPER, "gradle-9.6.1-bin.zip", "java", "android.jar", "gradle_cache"]
    requirements = {
        "XRAY": ["xray", "geoip.dat", "geosite.dat"],
        "JVM_LOCAL": ["java", "kotlinc", "junit", "hamcrest"],
        "GRADLE": gradle,
        "APK": [
            *gradle, "Xray-android-arm64-v8a.zip", "Xray-android-amd64.zip",
            "ndk", "cmake", "keytool", "aapt2", "apksigner", "apkanalyzer",
        ],
    }
    invalid = any(item.status == "INVALID" for item in files.values())
    phases = {}
    for phase, needed in requirements.items():
        missing = [name for name in needed if name not in available]
        phases[phase] = {"ready": not invalid and not missing, "missing": missing}
    return {
        "integrity": "INVALID" if invalid else "OK",
        "files": {name: item._asdict() for name, item in files.items()},
        "tools": tools,
        "phases": phases,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    directory = parser.parse_args().inputs
    if not directory.is_absolute() or directory.is_symlink() or not directory.is_dir():
        parser.error("Нужен абсолютный путь к локальному каталогу входов")
    report = prerequisites(directory)
    print(json.dumps(report, sort_keys=True))
    if report["integrity"] == "INVALID":
        return 2
    return 0 if report["phases"]["XRAY"]["ready"] and report["phases"]["APK"]["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
