"""Verify the web panel served from an installed Linux release archive in a browser."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from xgw.watch.panel import PANEL_UI_FILES, require_ui_files

from .gui_dashboard_prefix import stage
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


def rehearse(
    archive: Path, checksum: str, baseline: Path, browser: str, work: Path,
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
        "PYTHONPATH": os.pathsep.join(map(str, (installed, fixtures))),
        "XGW_ROOT": str(prefix),
    }
    subprocess.run(
        [sys.executable, "-B", "-P", "-c", DRIVER, str(installed),
         "--browser", browser, "--baseline", str(baseline),
         "--reference-ui", str(reference)],
        cwd=work, env=env, timeout=180, check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--browser", choices=("firefox", "chromium"), default="firefox")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("run as an ordinary user in the disposable VM")
    output = args.output.resolve(strict=True)
    with TemporaryDirectory(prefix="release-web-", dir=output) as temp:
        rehearse(args.archive.resolve(), args.sha256, args.baseline.resolve(), args.browser,
                 Path(temp))


if __name__ == "__main__":
    main()
