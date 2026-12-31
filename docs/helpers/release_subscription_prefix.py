"""Prepare the subscription picker checks against an unpacked release in a disposable VM."""

from __future__ import annotations

import importlib
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from . import install_code_readiness as files
from .gui_dashboard_prefix import stage
from .release_archive_gui import prepare_archive
from .release_archive_panel import FIXTURES

ROOT = Path(__file__).resolve().parents[2]
DESKTOP = files.PACKAGE / "_desktop/vpn_ui"
INPUTS = (
    "fake_tailscale.py", "panel_demo.py", "test_generator.py", "test_gui_server_data.py",
    "test_gui_listing.py", "test_gui_qt.py", "test_subscription_access.py",
    "test_vpn_ui_dashboard.py", "test_vpn_ui_sidebar.py", "test_vpn_ui_window.py",
    "test_vpn_ui_map_visibility.py", "test_panel.py", "test_runtime.py",
    "test_subscription_pipeline.py",
)
SUPPORT = ("docs/helpers/gui_dashboard_demo.py", "docs/helpers/subscription_choices.py")


def require_guest() -> None:
    if os.geteuid() == 0 or {name for _, name in socket.if_nameindex()} != {"lo"}:
        raise RuntimeError("Use an ordinary account in a disconnected VM")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True, timeout=5)


def export_archive(archive: Path, checksum: str, output: Path) -> None:
    """Return the tested archive and its sidecar together on the VM result disk."""
    require_guest()
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    sidecar = archive.with_name(archive.name + ".sha256")
    expected = f"{checksum}  {archive.name}\n".encode("ascii")
    with TemporaryDirectory(dir=output.parent) as temp:
        staged = Path(temp) / "release"
        staged.mkdir(mode=0o700)
        for source in (archive, sidecar):
            target = staged / source.name
            shutil.copyfile(source, target)
            target.chmod(0o400)
        if (files.digest(staged / archive.name) != checksum
                or (staged / sidecar.name).read_bytes() != expected):
            raise ValueError("The exported archive or sidecar differs from the accepted build")
        staged.rename(output)
    print(f"EXPORT=PASS SHA256={checksum}", flush=True)


def prepare(archive: Path, checksum: str, work: Path) -> None:
    """Install only the verified payload. Keep fixtures and application imports separate."""
    require_guest()
    work = work.resolve()
    work.mkdir(mode=0o700)
    unpacked = work / "unpacked"
    unpacked.mkdir()
    prepare_archive(archive, checksum, unpacked)
    _stage_checks(unpacked / "xgw", work)


def prepare_source(source: Path, work: Path) -> None:
    """Stage an already verified source tree in a separate disposable VM prefix."""
    require_guest()
    work = work.resolve()
    work.mkdir(mode=0o700)
    _stage_checks(source.resolve(), work)


def _stage_checks(source: Path, work: Path) -> None:
    prefix, checks = work / "prefix", work / "checks"
    for directory in (prefix, checks):
        directory.mkdir()
    stage(source, prefix, {**os.environ, "XGW_ROOT": str(prefix)})
    tests = checks / "tests"
    tests.mkdir()
    for name in (*FIXTURES, *INPUTS):
        shutil.copyfile(ROOT / "tests" / name, tests / name)
    shutil.copytree(ROOT / "tests/fixtures/gui", tests / "fixtures/gui")
    for path in SUPPORT:
        (checks / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, checks / path)

    # The catalog fixture loads a file by path. The theme probe spawns Python from checks.
    (checks / "vpn_ui").symlink_to(prefix / DESKTOP, target_is_directory=True)
    (checks / "xgw").symlink_to(prefix / files.PACKAGE, target_is_directory=True)
    print("PREFIX=PASS", flush=True)


def check_imports(prefix: Path, *, panel_sha256: str | None = None) -> None:
    """Reject source-tree and system copies, including those imported during collection."""
    roots = {"xgw": prefix / files.PACKAGE, "vpn_ui": prefix / DESKTOP}
    found = set()
    for name, module in tuple(sys.modules.items()):
        root = name.partition(".")[0]
        if root not in roots or module is None:
            continue
        path = getattr(module, "__file__", None)
        if path and not Path(path).resolve().is_relative_to(roots[root]):
            raise RuntimeError(f"Unexpected import origin for {name}")
        if path:
            found.add(root)
    if found != roots.keys():
        raise RuntimeError("The installed desktop and core must both be loaded")
    for name in ("vpn_ui.xgw.catalog", "xgw.gui.listing"):
        if name not in sys.modules:
            raise RuntimeError(f"Missing desktop import: {name}")
    if panel_sha256 is not None:
        panel = roots["xgw"] / "watch/panel.py"
        module = importlib.import_module("xgw.watch.panel")
        if Path(module.__file__).resolve() != panel or files.digest(panel) != panel_sha256:
            raise RuntimeError("The installed panel does not match the pinned release")
        print(f"PANEL=PREFIX SHA256={panel_sha256}", flush=True)


def run(
    work: Path, junit: Path, cases: list[str], *, panel_sha256: str | None = None,
) -> int:
    """Run one phase with the installed libraries first and a separate fixture directory."""
    import pytest

    require_guest()
    prefix, checks = work.resolve() / "prefix", work.resolve() / "checks"
    if not sys.flags.isolated or not cases or not junit.is_absolute() or junit.exists():
        raise ValueError("use a fresh report and an isolated Python interpreter")
    if str(ROOT) in sys.path:
        raise ValueError("remove the checkout from the import path before running a phase")
    os.chdir(checks)
    lib = prefix / files.PACKAGE.parent
    desktop = (prefix / DESKTOP).parent
    sys.path[:0] = [str(lib), str(desktop), str(checks), str(checks / "tests")]
    os.environ["XGW_ROOT"] = str(prefix)
    # Each phase gets a fresh interpreter, including the non-GUI status replay.
    importlib.import_module("vpn_ui.xgw.catalog")
    importlib.import_module("xgw.gui.listing")
    check_imports(prefix, panel_sha256=panel_sha256)
    result = pytest.main([
        "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
        "-p", "no:cacheprovider", "--tb=short", "-ra", "--junitxml", str(junit), *cases,
    ])
    check_imports(prefix, panel_sha256=panel_sha256)
    print("IMPORTS=PREFIX", flush=True)
    return int(result)
