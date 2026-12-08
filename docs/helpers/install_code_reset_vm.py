#!/usr/bin/env python3
"""Prepare and verify a code-only installer interruption on a disposable VM."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import signal
import stat
import subprocess
import sys
from pathlib import Path

from xgw import install
from xgw.config import Config
from xgw.paths import Paths, atomic_write_json

SOURCE = Path(__file__).resolve().parents[2]
BOOT_ID = Path("/proc/sys/kernel/random/boot_id")
BASELINE_NOTE = b"\n# baseline before reset\n"


def snapshot(paths: Paths) -> dict:
    files = [
        *(paths.lib_dir / "xgw").rglob("*"), *(paths.opt / "packaging").rglob("*"),
        paths.opt / "config.example.toml", paths.launcher, paths.config_file,
    ]
    return {
        str(path.relative_to(paths.root)): [
            hashlib.sha256(path.read_bytes()).hexdigest(), stat.S_IMODE(path.stat().st_mode),
        ]
        for path in files if path.is_file() and "__pycache__" not in path.parts
    } | {"lib_mode": stat.S_IMODE(paths.lib_dir.stat().st_mode)}


def arm(work: Path, paths: Paths) -> None:
    if stat.S_ISREG(os.fstat(sys.stdout.fileno()).st_mode):
        raise RuntimeError("Stream the cut marker to the host without writing a guest log")
    paths.root.mkdir(mode=0o700)
    paths.etc.mkdir(parents=True, mode=0o700)
    paths.config_file.write_text('[free_pool]\nmode = "observe"\n', encoding="utf-8")
    installer = install.Installer(Config(), paths, source_root=SOURCE)
    installer._code()
    paths.lib_dir.chmod(0o750)
    for path in (paths.lib_dir / "xgw/daemon.py", paths.opt / "packaging/xgw.service",
                 paths.opt / "config.example.toml", paths.launcher):
        with path.open("ab") as stream:
            stream.write(BASELINE_NOTE)
    witness = secrets.token_hex(16)
    atomic_write_json(work / "baseline.json", {
        "boot_id": BOOT_ID.read_text().strip(), "files": snapshot(paths), "witness": witness,
    }, mode=0o600, strict_sync=True)
    os.sync()
    publish = install.atomic_write_text

    def pause_after_launcher(path, text, **kwargs):
        publish(path, text, **kwargs)
        if path == paths.launcher:
            if not installer._code_pending().is_file():
                raise RuntimeError("The installer journal is missing at the cut point")
            print(f"CUT_READY launcher_published {witness}", flush=True)
            while True:
                signal.pause()

    install.atomic_write_text = pause_after_launcher
    installer._code()
    raise RuntimeError("The cut point was not reached")


def recover(work: Path, paths: Paths, witness: str) -> None:
    baseline = json.loads((work / "baseline.json").read_text())
    if not secrets.compare_digest(witness, baseline["witness"]):
        raise RuntimeError("The host witness does not match the prepared installation")
    if BOOT_ID.read_text().strip() == baseline["boot_id"]:
        raise RuntimeError("The VM has not rebooted")
    retry = install.Installer(Config(), paths, source_root=work / "unavailable-source")
    if not retry._code_pending().is_file() or snapshot(paths) == baseline["files"]:
        raise RuntimeError("The published but uncommitted installation did not survive the reset")
    try:
        retry._code()
    except OSError as exc:
        if "Proton UI" not in str(exc):
            raise
    else:
        raise RuntimeError("The intentionally incomplete source was accepted")
    if snapshot(paths) != baseline["files"] or retry._code_pending().exists():
        raise RuntimeError("The baseline files or modes were not recovered")
    print("RECOVERY=PASS", flush=True)
    install.Installer(Config(), paths, source_root=SOURCE)._code()
    if (paths.launcher.read_bytes().endswith(BASELINE_NOTE) or retry._code_pending().exists()
            or any(paths.opt.glob("*.old")) or any(paths.lib_dir.glob("*.old"))
            or paths.launcher.with_name(".xgw.install.old").exists()):
        raise RuntimeError("The retry left rollback assets or did not publish the new launcher")
    subprocess.run([str(paths.launcher), "--help"], check=True, stdout=subprocess.DEVNULL,
                   timeout=15)
    print("RETRY=PASS", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("arm", "recover"))
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--witness", help="cut marker from the host-side log")
    args = parser.parse_args()
    if (args.phase == "recover") != bool(args.witness):
        parser.error("--witness is required for recover only")
    work = args.work
    if (os.geteuid() == 0 or not work.is_absolute() or work.is_symlink()
            or not work.name.startswith("xgw-p0-code.")):
        parser.error("use an ordinary user and a private xgw-p0-code.* directory in the VM")
    info = work.stat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) != 0o700):
        parser.error("--work must be owned by the current user with mode 0700")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True)
    paths = Paths(work / "prefix")
    if args.phase == "arm":
        arm(work, paths)
    else:
        recover(work, paths, args.witness)


if __name__ == "__main__":
    main()
