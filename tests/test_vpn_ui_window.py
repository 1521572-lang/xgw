"""The complete Proton window renders confirmed gateway state."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["XGW_UI_QT"] = "PyQt6"
QtWidgets = pytest.importorskip("PyQt6.QtWidgets")
pytest.importorskip("PyQt6.QtSvg")

from vpn_ui.xgw.backend import GuardedApiClient, XgwBridge  # noqa: E402
from vpn_ui.xgw.window import XgwWindow  # noqa: E402
from xgw.gui import client, login  # noqa: E402


def test_theme_belongs_to_current_qapplication():
    code = """
from PyQt6 import QtWidgets, sip
from vpn_ui import theme

app = QtWidgets.QApplication([])
first = theme.manager()
first.set_theme("light")
assert first.parent() is app
sip.delete(app)

app = QtWidgets.QApplication([])
second = theme.manager()
assert second is not first and second.parent() is app
assert second.palette.name == "dark"
second.set_theme("light")
assert second.palette.name == "light"
"""
    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, "-B", "-c", code], cwd=root, check=True, timeout=15,
                   env={**os.environ, "PYTHONPATH": str(root), "XGW_UI_QT": "PyQt6"})


def test_standalone_status_tracks_the_confirmed_route(tmp_path):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    try:
        window.show()
        app.processEvents()
        data = json.loads((Path(__file__).parent / "fixtures/gui/state-work.json").read_text())
        data.update(now=time.time(), updated=time.time())
        bridge.link = client.LINK_OK
        data["zapret2"] = {"mode": "standalone", "state": "preparing", "without_vpn": False}
        bridge.on_state(data)
        assert window.card.title.accessibleName() == "Маршрут Standalone не подтверждён"
        assert window.details.status.text() == window.card.title.accessibleName()

        data["zapret2"].update(state="active", without_vpn=True)
        bridge.on_state(data)
        assert window.card.title.accessibleName() == "zapret2 без VPN"
        assert window.details.status.text() == window.card.title.accessibleName()
        assert not window.map.focus_code

        data["zapret2"] = {"mode": "off", "state": "off", "gateway_route": "vpn_restoring"}
        bridge.on_state(data)
        assert window.card.title.accessibleName() == "Возврат к VPN"
        assert window.details.status.text() == window.card.title.accessibleName()
        assert not window.card.connect_button.isEnabled() and not window.map.focus_code
    finally:
        window.close()


def test_map_tracks_a_pin_change_and_restoration_from_gateway_state(tmp_path):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    try:
        window.show()
        app.processEvents()
        data = json.loads((Path(__file__).parent / "fixtures/gui/state-work.json").read_text())
        data.update(now=time.time(), updated=time.time())
        bridge.link = client.LINK_OK
        original, temporary = data["servers"][:2]
        original["endpoint_country"], temporary["endpoint_country"] = "FR", "JP"
        saved = {"tag": original["tag"], "until": None}
        trial = {"tag": temporary["tag"], "until": time.time() + 600}

        bridge.on_state({**data, "pin": saved})
        assert window.map.focus_code == "FR"
        bridge.on_state({**data, "pin": trial})
        assert window.map.focus_code == "JP"
        bridge.on_state({**data, "pin": saved})
        assert window.map.focus_code == "FR"
    finally:
        window.close()


def test_embedded_sections_open_inside_main_window_and_sync_theme(tmp_path):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    try:
        window.show()
        app.processEvents()
        assert window.tools.parentWidget() is window
        assert not window.tools.isVisible()

        bridge.link = client.LINK_OK
        window.open_section("zapret2")
        app.processEvents()
        assert window.tools.isVisible() and window.tools.key == "zapret2"
        assert window.tools.nav_buttons["zapret2"].isChecked()
        assert window.widgets._by_key["zapret2"].property("active") is True

        window.open_section("devices")
        app.processEvents()
        assert window.tools.key == "devices"
        assert window.tools.nav_buttons["devices"].isChecked()

        window.apply_theme("light")
        assert app.property("xgw_colors")["bg"] == "#ffffff"
        window.apply_theme("dark")
        assert app.property("xgw_colors")["bg"] == "#16141c"

        window._escape()
        assert not window.tools.isVisible()
        assert window.widgets._by_key["devices"].property("active") is False
    finally:
        window.close()


def test_connection_card_variants_and_protocol_pill(tmp_path):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    try:
        window.show()
        app.processEvents()
        data = json.loads((Path(__file__).parent / "fixtures/gui/state-work.json").read_text())
        data.update(now=time.time(), updated=time.time())
        bridge.link = client.LINK_OK

        bridge.on_state({**data, "capture": {**data["capture"], "mode": "off"}})
        assert window.card.connect_button.property("variant") == "primary"
        assert not window.card.pill.isVisible()

        bridge.on_state(data)
        assert window.card.connect_button.property("variant") == "disconnect"
        assert window.card.pill.isVisible()
        assert not window.details.ring.isVisible()

        bridge.waiting["power"] = time.monotonic() + 10
        bridge.render()
        assert window.card.connect_button.property("variant") == "cancel"
        assert window.details.ring.isVisible()
        assert not window.details.icon.isVisible()

        bridge.waiting.clear()
        bridge.render()
        assert not window.details.ring.isVisible()
        assert window.details.icon.isVisible()
    finally:
        bridge.waiting.clear()
        window.close()
