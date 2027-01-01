"""Verify the web panel served from an installed Linux release archive in a browser."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import socket
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

from xgw.watch.panel import PANEL_UI_FILES, require_ui_files

from .gui_dashboard_prefix import stage
from .noble_browser_image import PLAYWRIGHT
from .release_archive_gui import prepare_archive

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ("panel_demo.py", "fake_tailscale.py", "panel_server_tabs_browser.py")
DRIVER = """
import sys
from pathlib import Path

from xgw.watch.panel import UI_DIR
from panel_server_tabs_browser import main

installed = Path(sys.argv.pop(1))
if UI_DIR.resolve() != (installed / "xgw/ui").resolve():
    raise RuntimeError("The demo panel is not serving from the installed prefix")
print("IMPORTS=INSTALLED_PREFIX", flush=True)
main()
"""


def noble_browser_env(root: Path) -> dict[str, str]:
    release = platform.freedesktop_os_release()
    guest = (release.get("ID"), release.get("VERSION_ID"), platform.machine())
    if guest != ("ubuntu", "24.04", "x86_64"):
        raise ValueError("The browser cache requires an Ubuntu 24.04 x86_64 guest")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], timeout=5, check=True)
    if {name for _, name in socket.if_nameindex()} != {"lo"}:
        raise ValueError("The browser cache requires a guest with only the loopback interface")
    root = root.resolve(strict=True)
    if Path(sys.prefix).resolve() != root / "venv":
        raise ValueError("Use the Python interpreter from the cached browser environment")
    if version("playwright") != PLAYWRIGHT:
        raise ValueError(f"The browser cache requires Playwright {PLAYWRIGHT}")
    browsers = root / "browsers"
    if not browsers.is_dir():
        raise ValueError("Cached browser binaries are missing")
    boot_id = UUID(Path("/proc/sys/kernel/random/boot_id").read_text(encoding="ascii").strip())
    print(f"BROWSER_CACHE=PASS PLAYWRIGHT={PLAYWRIGHT} BOOT_ID={boot_id}", flush=True)
    return {"PLAYWRIGHT_BROWSERS_PATH": str(browsers)}


def rehearse(
    archive: Path, checksum: str, baseline: Path, browser: str, work: Path,
    *, focus_baseline: Path | None = None, source_focus_baseline: Path | None = None,
    device_focus_baseline: Path | None = None,
    pool_replies_baseline: Path | None = None, pool_tooltip_baseline: Path | None = None,
    browser_env: dict[str, str] | None = None,
) -> None:
    unpacked, prefix = work / "unpacked", work / "prefix"
    fixtures = work / "fixtures/tests"
    for directory in (unpacked, prefix, fixtures):
        directory.mkdir(mode=0o700, parents=True)
    prepare_archive(archive, checksum, unpacked)
    source = unpacked / "xgw"
    stage(source, prefix, {**os.environ, "XGW_ROOT": str(prefix)})
    for name in FIXTURES:
        shutil.copyfile(ROOT / "tests" / name, fixtures / name)

    installed = prefix / "opt/xgw/lib"
    reference = source / "src/xgw/ui"
    require_ui_files(installed / "xgw/ui")
    print(f"INSTALLED_ASSETS=PASS FILES={len(PANEL_UI_FILES)}", flush=True)
    env = {
        **os.environ,
        **(browser_env or {}),
        "PYTHONPATH": os.pathsep.join(map(str, (installed, fixtures))),
        "XGW_ROOT": str(prefix),
    }
    command = [sys.executable, "-B", "-P", "-c", DRIVER, str(installed),
               "--browser", browser, "--baseline", str(baseline),
               "--reference-ui", str(reference)]
    if focus_baseline is not None:
        command.extend(["--pool-focus-baseline", str(focus_baseline),
                        "--subscription-focus-baseline", str(focus_baseline)])
    timeout = 180
    if source_focus_baseline is not None:
        command.extend(["--source-focus-baseline", str(source_focus_baseline)])
        timeout = 240
    if device_focus_baseline is not None:
        command.extend(["--device-focus-baseline", str(device_focus_baseline)])
        timeout = 360
    for option, directory in (("--pool-replies-baseline", pool_replies_baseline),
                              ("--pool-tooltip-baseline", pool_tooltip_baseline)):
        if directory is not None:
            command.extend([option, str(directory.resolve())])
            timeout += 30
    subprocess.run(command, cwd=work, env=env, timeout=timeout, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--focus-baseline", type=Path,
                        help="Directory with panel assets before both server-list focus fixes")
    parser.add_argument("--source-focus-baseline", type=Path,
                        help="Directory with panel assets before source dialog focus fixes")
    parser.add_argument("--device-focus-baseline", type=Path,
                        help="Panel assets before device and recording list focus fixes")
    parser.add_argument("--pool-replies-baseline", type=Path,
                        help="Directory with panel assets before the FreePool response filter")
    parser.add_argument("--pool-tooltip-baseline", type=Path,
                        help="Directory with the filter before the tooltip focus fix")
    parser.add_argument("--browser", choices=("firefox", "chromium"), default="firefox")
    parser.add_argument("--noble-browser-root", type=Path,
                        help="Use the prepared browser cache in an offline Noble VM")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("run as an ordinary user in the disposable VM")
    browser_env = None
    if args.noble_browser_root is not None:
        try:
            browser_env = noble_browser_env(args.noble_browser_root)
        except (OSError, PackageNotFoundError, ValueError, subprocess.SubprocessError) as error:
            parser.exit(1, f"BROWSER_CACHE=FAIL {error}\n")
    output = args.output.resolve(strict=True)
    focus_baseline = args.focus_baseline.resolve() if args.focus_baseline is not None else None
    dialog_baseline = args.source_focus_baseline
    if dialog_baseline is not None:
        dialog_baseline = dialog_baseline.resolve()
    device_baseline = args.device_focus_baseline
    if device_baseline is not None:
        device_baseline = device_baseline.resolve()
    with TemporaryDirectory(prefix="release-web-", dir=output) as temp:
        rehearse(args.archive.resolve(), args.sha256, args.baseline.resolve(), args.browser,
                 Path(temp), focus_baseline=focus_baseline, source_focus_baseline=dialog_baseline,
                 device_focus_baseline=device_baseline,
                 pool_replies_baseline=args.pool_replies_baseline,
                 pool_tooltip_baseline=args.pool_tooltip_baseline,
                 browser_env=browser_env)


if __name__ == "__main__":
    main()
