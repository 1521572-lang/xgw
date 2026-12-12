"""Verify and run a pinned Linux arm64 core in a temporary directory."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from xgw.config import SINGBOX_VERSION, XRAY_VERSION
from xgw.sbcore import binary as singbox
from xgw.xraycore import binary as xray

ARM64 = ("linux", "aarch64")
BAD_OUTBOUND = "xgw-acceptance-unknown-outbound"
ARCHIVE_LIMIT = 80 * 1024 * 1024


def prepare(core: str, archive: Path, directory: Path, *, singbox_version=SINGBOX_VERSION) -> Path:
    if not archive.is_file() or not 0 < archive.stat().st_size <= ARCHIVE_LIMIT:
        raise ValueError("archive missing or outside the size limit")
    if core == "xray":
        name, digest = "Xray-linux-arm64-v8a.zip", xray.PINNED_SHA256[ARM64]
    else:
        name = singbox.asset_name(singbox_version, *ARM64)
        digest = singbox.REVIEWED_SHA256[singbox_version][ARM64]
    if archive.name != name:
        raise ValueError("archive file name does not match the pinned asset")
    payload = archive.read_bytes()
    if hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError("archive digest does not match XGW's Linux arm64 pin")
    print(f"DIGEST=PASS ({digest})", flush=True)

    executable = directory / core
    if core == "xray":
        xray._extract_release(payload, directory)
    else:
        executable.write_bytes(singbox._extract_binary(payload))
    with executable.open("rb") as stream:
        header = stream.read(20)
    if (len(header) != 20 or not header.startswith(b"\x7fELF\x02\x01\x01")
            or int.from_bytes(header[18:20], "little") != 183):  # ELF EM_AARCH64
        raise ValueError("archive executable is not little-endian ELF64 AArch64")
    executable.chmod(0o700)
    print("ELF=PASS (AArch64)", flush=True)
    return executable


def smoke(core: str, argv: list[str], directory: Path, *, singbox_version=SINGBOX_VERSION) -> None:
    env = {"HOME": str(directory), "LANG": "C.UTF-8", "XRAY_LOCATION_ASSET": str(directory)}

    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [*argv, *args], cwd=directory, env=env, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            encoding="utf-8", errors="replace", timeout=45,
        )

    if core == "xray":
        expected = f"Xray {XRAY_VERSION}"
        check_args = ["run", "-test", "-config"]
        outbound_key, default = "protocol", "freedom"
    else:
        expected = f"sing-box version {singbox_version}"
        check_args = ["check", "-c"]
        outbound_key, default = "type", "direct"
    version = run("version")
    first_line = version.stdout.splitlines()[0] if version.stdout else ""
    if version.returncode or not (first_line == expected or first_line.startswith(expected + " ")):
        raise RuntimeError(f"version check failed (exit {version.returncode}): {first_line[:240]}")
    print(f"VERSION=PASS ({first_line})", flush=True)

    valid_file = directory / "valid.json"
    valid_file.write_text(json.dumps({"outbounds": [{"tag": "direct", outbound_key: default}]}),
                          encoding="utf-8")
    good = run(*check_args, str(valid_file))
    if good.returncode:
        raise RuntimeError(f"valid config rejected (exit {good.returncode}): {good.stdout[-800:]}")
    print("VALID_CONFIG=PASS", flush=True)

    invalid_file = directory / "invalid.json"
    invalid_file.write_text(
        json.dumps({"outbounds": [{"tag": "direct", outbound_key: BAD_OUTBOUND}]}),
        encoding="utf-8",
    )
    bad = run(*check_args, str(invalid_file))
    if bad.returncode <= 0 or BAD_OUTBOUND not in bad.stdout:
        raise RuntimeError(f"expected a config error (exit {bad.returncode}): {bad.stdout[-800:]}")
    print("INVALID_CONFIG=PASS", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core", choices=("xray", "sing-box"))
    parser.add_argument("archive", type=Path)
    parser.add_argument("--qemu", type=Path, help="path to a trusted qemu-aarch64 executable")
    parser.add_argument("--sysroot", type=Path, help="AArch64 loader and libraries for QEMU's -L")
    parser.add_argument("--singbox-version", choices=sorted(singbox.REVIEWED_SHA256),
                        help="version with a pinned sing-box archive digest")
    args = parser.parse_args()
    if not sys.platform.startswith("linux") or os.geteuid() == 0:
        parser.error("run as an unprivileged user on Linux")
    if args.singbox_version is not None and args.core != "sing-box":
        parser.error("--singbox-version applies to sing-box")
    singbox_version = args.singbox_version or SINGBOX_VERSION

    try:
        with tempfile.TemporaryDirectory(prefix="xgw-arm64-") as temp:
            directory = Path(temp)
            executable = prepare(args.core, args.archive, directory, singbox_version=singbox_version)
            prefix = []
            if xray.platform_pair() == ARM64:
                print("RUNTIME_MODE=NATIVE", flush=True)
            else:
                emulator = args.qemu or shutil.which("qemu-aarch64-static") or shutil.which(
                    "qemu-aarch64"
                )
                if emulator is None:
                    print("RUNTIME=BLOCKED (qemu-aarch64 unavailable)", flush=True)
                    return 2
                prefix = [str(Path(emulator).resolve(strict=True))]
                if args.sysroot is not None:
                    sysroot = args.sysroot.resolve()
                    if not sysroot.is_dir():
                        raise ValueError("--sysroot must identify an existing directory")
                    prefix.extend(["-L", str(sysroot)])
                    print("QEMU_SYSROOT=EXPLICIT", flush=True)
                print("RUNTIME_MODE=QEMU_USER", flush=True)
            smoke(args.core, [*prefix, str(executable)], directory, singbox_version=singbox_version)
    except (OSError, ValueError, RuntimeError, xray.BinaryError, subprocess.TimeoutExpired) as exc:
        print(f"SMOKE=FAIL: {exc}", file=sys.stderr)
        return 1
    print("RUNTIME=PASS", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
