"""Exercise a pinned subscription UI in a temporary prefix in an offline Noble VM."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from .gui_dashboard_prefix import stage
from .release_archive_gui import prepare_archive
from .release_archive_web import FIXTURES, ROOT, noble_browser_env

ARCHIVES = {
    "control": "5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa",
    "candidate": "b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e",
}
SESSION = Path(__file__).with_name("subscription_ui_session.py")
STATES = ("responding", "tip", "all", "empty")


def export_review(source: Path, destination: Path, view: str) -> None:
    """Keep only complete, distinct demo frames from a successful isolated session."""
    sizes = ("1280", "390") if view in ("chromium", "firefox") else ("qt",)
    names = {f"{size}-{state}.png" for size in sizes for state in STATES}
    if {entry.name for entry in source.iterdir()} != names:
        raise ValueError("Unexpected review frame set")
    frames = {}
    hashes = set()
    for name in sorted(names):
        path = source / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 8 * 1024**2:
            raise ValueError("Invalid review file")
        data = path.read_bytes()
        if (not data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR")
                or not data.endswith(b"\0\0\0\0IEND\xaeB\x60\x82") or b"IDAT" not in data):
            raise ValueError("Incomplete PNG frame")
        width = int.from_bytes(data[16:20], "big")
        height = int.from_bytes(data[20:24], "big")
        size = name.split("-")[0]
        if not width or not height or (size != "qt" and (width, height) != (int(size), 850)):
            raise ValueError("Unexpected review frame dimensions")
        digest = hashlib.sha256(data).hexdigest()
        if digest in hashes:
            raise ValueError("Duplicate review frame")
        hashes.add(digest)
        frames[name] = data
    destination.mkdir(mode=0o700)
    for name, data in frames.items():
        with (destination / name).open("xb") as file:
            file.write(data)
    print(f"REVIEW_FRAMES={len(frames)} VIEW={view}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--role", required=True, choices=ARCHIVES)
    parser.add_argument("--mobile-sha256", help="Run the mobile group checks for a new candidate")
    parser.add_argument(
        "--view", required=True, choices=("builtin", "proton", "firefox", "chromium"),
    )
    parser.add_argument("--browser-root", type=Path)
    parser.add_argument("--review-dir", type=Path,
                        help="New private directory for local candidate demo frames")
    args = parser.parse_args()
    if args.mobile_sha256 is not None and (
        args.role != "candidate" or args.review_dir is not None
        or len(args.mobile_sha256) != 64
        or any(c not in "0123456789abcdef" for c in args.mobile_sha256)
    ):
        parser.error("--mobile-sha256 requires a candidate hash without review frames")
    if os.geteuid() == 0 or not __debug__:
        parser.error("requires an unprivileged interpreter with assertions enabled")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True, timeout=5)
    if {name for _, name in socket.if_nameindex()} != {"lo"}:
        parser.error("the guest must have loopback only")
    browser = args.view in ("firefox", "chromium")
    if browser != (args.browser_root is not None):
        parser.error("--browser-root is required only for browser sessions")
    if args.review_dir is not None and args.role != "candidate":
        parser.error("--review-dir requires the candidate archive")
    env = {
        "LANG": "C.UTF-8", "PATH": os.defpath, "XGW_UI_QT": "PyQt6",
        "QT_QPA_PLATFORM": "offscreen",
    }
    if browser:
        env.update(noble_browser_env(args.browser_root))
    with TemporaryDirectory(prefix="xgw-sub-ui-") as directory:
        work = Path(directory)
        prefix, unpacked, fixtures = work / "prefix", work / "unpacked", work / "fixtures"
        for folder in (prefix, unpacked, fixtures, work / "runtime", work / "home"):
            folder.mkdir(mode=0o700)
        env.update(HOME=str(work / "home"), XDG_RUNTIME_DIR=str(work / "runtime"),
                   XGW_ROOT=str(prefix))
        prepare_archive(args.archive, args.mobile_sha256 or ARCHIVES[args.role], unpacked)
        stage(unpacked / "xgw", prefix, env)
        for name in FIXTURES:
            shutil.copyfile(ROOT / "tests" / name, fixtures / name)
        # A fresh isolated process keeps checkout imports out of the measured session.
        command = [sys.executable, "-I", "-B", str(SESSION), args.role, args.view]
        if args.mobile_sha256:
            command.append("--mobile")
        if args.review_dir is not None:
            (work / "frames").mkdir(mode=0o700)
            command.append("--review")
        session = subprocess.run(
            command,
            env=env, cwd=work, stdout=subprocess.PIPE, text=True, timeout=150,
        )
        print(session.stdout, end="", flush=True)
        session.check_returncode()
        if "IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS" not in session.stdout.splitlines():
            raise RuntimeError("session ended without completing its assertions")
        if args.mobile_sha256 and "MOBILE_GROUP=PASS" not in session.stdout.splitlines():
            raise RuntimeError("mobile group checks missing")
        if args.review_dir is not None:
            export_review(work / "frames", args.review_dir, args.view)
    print(f"SUBSCRIPTION_UI=PASS ROLE={args.role} VIEW={args.view}", flush=True)


if __name__ == "__main__":
    main()
