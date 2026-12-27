"""Exercise a pinned subscription UI in a temporary prefix in an offline Noble VM."""

from __future__ import annotations

import argparse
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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--role", required=True, choices=ARCHIVES)
    parser.add_argument(
        "--view", required=True, choices=("builtin", "proton", "firefox", "chromium"),
    )
    parser.add_argument("--browser-root", type=Path)
    args = parser.parse_args()
    if os.geteuid() == 0 or not __debug__:
        parser.error("requires an unprivileged interpreter with assertions enabled")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True, timeout=5)
    if {name for _, name in socket.if_nameindex()} != {"lo"}:
        parser.error("the guest must have loopback only")
    browser = args.view in ("firefox", "chromium")
    if browser != (args.browser_root is not None):
        parser.error("--browser-root is required only for browser sessions")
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
        prepare_archive(args.archive, ARCHIVES[args.role], unpacked)
        stage(unpacked / "xgw", prefix, env)
        for name in FIXTURES:
            shutil.copyfile(ROOT / "tests" / name, fixtures / name)
        # A fresh isolated process keeps checkout imports out of the measured session.
        session = subprocess.run(
            [sys.executable, "-I", "-B", str(SESSION), args.role, args.view],
            env=env, cwd=work, stdout=subprocess.PIPE, text=True, timeout=150,
        )
        print(session.stdout, end="", flush=True)
        session.check_returncode()
        if "IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS" not in session.stdout.splitlines():
            raise RuntimeError("session ended without completing its assertions")
    print(f"SUBSCRIPTION_UI=PASS ROLE={args.role} VIEW={args.view}", flush=True)


if __name__ == "__main__":
    main()
