"""Verify desktop instance handover using only the staged Linux release."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest


@pytest.fixture(scope="module")
def application():
    from PyQt6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


@pytest.mark.parametrize(("resource", "remove"), [
    pytest.param("map_points.json", False, id="map"),
    pytest.param("icons/InfoCircle_16.svg", False, id="icon"),
    pytest.param("illustrations/dark/settings.png", False, id="illustration"),
    pytest.param("icons/InfoCircle_16.svg", True, id="missing-icon"),
])
def test_installed_asset_handover(monkeypatch, application, resource, remove):
    from vpn_ui import main_xgw
    from xgw.cli import main
    from xgw.gui import app, bundle

    lib = Path(bundle.__file__).resolve().parents[2]
    desktop = lib / "xgw/_desktop"
    assert bundle.import_root() == desktop
    assert bundle.MANIFEST == lib / "xgw/gui/proton-files.txt"
    assert Path(main_xgw.__file__).resolve() == desktop / "vpn_ui/main_xgw.py"
    asset = desktop / "vpn_ui/assets" / resource
    original = asset.read_bytes()
    initial = main_xgw._instance_stamp(False)
    raised, replaced, launches = [], [], []
    notify = app.SingleInstance.notify_desktop

    def record(instance):
        launches.append((instance, notify(instance)))
        return True  # Stop before constructing a window or starting a panel client.

    monkeypatch.setattr(app.SingleInstance, "notify_desktop", record)
    monkeypatch.setattr(sys, "path", list(sys.path))
    with TemporaryDirectory(prefix="xgw-ipc-") as temp:
        endpoint = str(Path(temp) / "gui.sock")
        monkeypatch.setenv(app.INSTANCE_ENV, endpoint)
        old = app.SingleInstance(endpoint, initial)
        try:
            assert old.listen(lambda: raised.append("old"), lambda: replaced.append("old"))
            assert main(["gui"]) == 0
            assert launches[-1][1] and raised == ["old"] and not replaced

            if remove:
                asset.unlink()
            else:
                asset.write_bytes(original + b"\n")
            assert main(["gui"]) == 0
            fresh, redirected = launches[-1]
            try:
                assert not redirected and fresh.stamp != initial
                assert replaced == ["old"] and not old.server.isListening()
                assert fresh.listen(lambda: raised.append("fresh"), lambda: replaced.append("fresh"))
                assert main(["gui"]) == 0
                assert launches[-1][1] and raised == ["old", "fresh"]

                asset.write_bytes(original)
                assert main(["gui"]) == 0
                rollback, redirected = launches[-1]
                assert not redirected and rollback.stamp == initial
                assert replaced == ["old", "fresh"] and not fresh.server.isListening()
                try:
                    assert rollback.listen(lambda: raised.append("rollback"))
                    assert main(["gui"]) == 0
                    assert launches[-1][1] and raised == ["old", "fresh", "rollback"]
                    assert len(launches) == 5
                finally:
                    rollback.server.close()
            finally:
                fresh.server.close()
        finally:
            if not asset.exists() or asset.read_bytes() != original:
                asset.write_bytes(original)
            old.server.close()
            application.processEvents()
