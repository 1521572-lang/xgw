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

from PyQt6.QtTest import QTest  # noqa: E402

from vpn_ui.qt import Qt  # noqa: E402
from vpn_ui.xgw.backend import GuardedApiClient, XgwBridge  # noqa: E402
from vpn_ui.xgw.catalog import POOL  # noqa: E402
from vpn_ui.xgw.window import XgwWindow  # noqa: E402
from xgw.gui import client, listing, login, model  # noqa: E402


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


def test_qt_cleanup_removes_closed_windows_and_owned_objects(qapp, close_qt):
    from PyQt6 import QtCore, sip

    window = QtWidgets.QWidget()
    child = QtWidgets.QWidget(window)
    owned = QtCore.QObject()
    unrelated = QtWidgets.QWidget()
    try:
        window.close()
        assert not sip.isdeleted(window)
        unrelated.deleteLater()
        close_qt(window, owned)
        assert all(sip.isdeleted(obj) for obj in (window, child, owned))
        assert not sip.isdeleted(unrelated)
    finally:
        close_qt(window, owned)
        close_qt(unrelated)


def test_standalone_status_tracks_the_confirmed_route(tmp_path, qapp, close_qt):
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    try:
        window.show()
        qapp.processEvents()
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
        close_qt(window, window.login, bridge, api)


@pytest.mark.parametrize("route", ["standalone", "standalone_pending", "vpn_restoring"])
def test_standalone_blocks_embedded_posts_and_preserves_return(
    tmp_path, qapp, close_qt, monkeypatch, route,
):
    from docs.helpers.gui_dashboard_demo import preview_state

    sent = []

    def post(self, name, body=None, key=None):
        sent.append((name, body))
        return True

    monkeypatch.setattr(client.ApiClient, "act", post)
    api = GuardedApiClient(None)
    monkeypatch.setattr(api, "fetch", lambda *_args: False)
    bridge = XgwBridge(api)
    bridge.timer.stop()
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    try:
        window.show()
        bridge.link = client.LINK_OK
        data = preview_state()
        bridge.on_state(data)
        window.open_section("subscriptions")
        page = window.tools.pages["subscriptions"]
        assert page.add.isEnabled()
        view = dict(data["zapret2"], gateway_route=route, can_off=True, can_edit=True)
        view["mode"] = "off" if route == "vpn_restoring" else "standalone"
        bridge.on_state({**data, "zapret2": view})
        assert not page.add.isEnabled() and not bridge.can_select
        for key in ("servers", "devices", "diagnostics", "extra", "subscriptions"):
            window.open_section(key)
            assert not window.tools.pages[key].isEnabled()
        window.open_section("traffic")
        assert window.tools.pages["traffic"].isEnabled()
        window.open_section("zapret2")
        zapret = window.tools.pages["zapret2"]
        assert zapret.isEnabled() and not zapret.settings_rows.isEnabled()
        for name in (
            "pin", "unpin", "sticky", "freepool/pin", "device/route", "direct", "power",
            "subscription/edit", "add", "servers", "refresh", "scan", "netcheck", "phones/rename",
            "tailscale/serve", "cores/update", "zapret2/settings", "zapret2/job/start",
        ):
            assert not api.act(name, {}, key="open-dialog")
        assert not api.act("zapret2/mode", {"mode": "selective"})
        assert not api.act("zapret2/mode", {"mode": "off", "expected": "old"})
        assert not sent
        restore = {"mode": "off", "expected": view["config_key"]}
        assert api.act("zapret2/mode", restore) is (route != "vpn_restoring")
        assert sent == ([] if route == "vpn_restoring" else [("zapret2/mode", restore)])
        view["job"] = {"state": "running", "id": "test-job"}
        bridge.on_state({**data, "zapret2": view})
        assert not api.act("zapret2/mode", restore)
        assert not api.act("zapret2/job/cancel", {"id": "previous"})
        assert api.act("zapret2/job/cancel", {"id": "test-job"})
        assert sent[-1] == ("zapret2/job/cancel", {"id": "test-job"})
        bridge.on_state(data)
        window.open_section("subscriptions")
        assert page.add.isEnabled() and bridge.can_select
        assert api.act("refresh")
    finally:
        close_qt(window, window.login, bridge, api)


def test_map_tracks_a_pin_change_and_restoration_from_gateway_state(tmp_path, qapp, close_qt):
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    try:
        window.show()
        qapp.processEvents()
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
        close_qt(window, window.login, bridge, api)


def test_embedded_sections_open_inside_main_window_and_sync_theme(
    tmp_path, qapp, monkeypatch, close_qt,
):
    stylesheets = []
    set_stylesheet = qapp.setStyleSheet

    def apply_stylesheet(stylesheet):
        stylesheets.append(stylesheet)
        set_stylesheet(stylesheet)

    monkeypatch.setattr(qapp, "setStyleSheet", apply_stylesheet)
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    try:
        assert len(stylesheets) == 1
        window.show()
        qapp.processEvents()
        assert window.tools.parentWidget() is window
        assert not window.tools.isVisible()

        bridge.link = client.LINK_OK
        window.open_section("zapret2")
        qapp.processEvents()
        assert window.tools.isVisible() and window.tools.key == "zapret2"
        assert window.tools.nav_buttons["zapret2"].isChecked()
        assert window.widgets._by_key["zapret2"].property("active") is True

        for key in ("devices", "traffic", "diagnostics", "subscriptions", "servers", "extra"):
            button = window.tools.nav_buttons[key]
            QTest.mouseClick(button, Qt.MouseButton.LeftButton)
            qapp.processEvents()
            assert window.tools.key == key and button.isChecked()
            assert window.tools.pages[key].isVisible()

        width = window.tools.rail.width()
        window.resize(720, 700)
        qapp.processEvents()
        assert window.tools.rail.width() < width
        assert window.tools.nav_buttons["extra"].text() == ""
        assert window.tools.nav_buttons["extra"].accessibleName() == "Ещё"
        window.resize(1000, 700)
        qapp.processEvents()
        assert window.tools.rail.width() == width
        assert window.tools.nav_buttons["extra"].text() == "Ещё"

        window.apply_theme("light")
        assert qapp.property("xgw_colors")["bg"] == "#ffffff"
        window.apply_theme("dark")
        assert qapp.property("xgw_colors")["bg"] == "#16141c"
        assert len(stylesheets) == 3
        for stylesheet in stylesheets:
            assert "QWidget#MainWindow" in stylesheet
            assert stylesheet.count("#SidebarPane QPushButton#SidebarPrimary {") == 1

        QTest.mouseClick(window.tools.back_button, Qt.MouseButton.LeftButton)
        assert not window.tools.isVisible()
        assert window.widgets._by_key["zapret2"].property("active") is False
        window.open_section("devices")
        QTest.keyClick(window.tools, Qt.Key.Key_Escape)
        assert not window.tools.isVisible()
    finally:
        close_qt(window, window.login, bridge, api)


def test_traffic_clears_cached_rows_when_panel_access_is_revoked(
        tmp_path, qapp, close_qt, monkeypatch):
    session = model.Session(8080, "a" * 64)
    api = GuardedApiClient(session)
    bridge = XgwBridge(api)
    bridge.timer.stop()
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    fixtures = Path(__file__).parent / "fixtures/gui"
    state = json.loads((fixtures / "state-work.json").read_text())
    state.update(now=time.time(), updated=time.time())
    report = json.loads((fixtures / "traffic-work.json").read_text()) | {"days": 1}
    pending = []

    def fetch(kind, path, done):
        assert kind == "traffic" and path == "/api/traffic?days=1"
        pending.append(done)
        return True

    monkeypatch.setattr(api, "fetch", fetch)
    try:
        window.show()
        api._set_link(client.LINK_OK, "")
        bridge.on_state(state)
        window.open_section("traffic")
        page = window.tools.pages["traffic"]
        pending.pop()(report, "")
        previous = page.report
        assert previous is not None and not page.table.isHidden()

        api._set_link(client.LINK_OFFLINE, "")
        assert page.report is previous and not page.table.isHidden()
        assert "последние полученные данные" in page.note.text()

        page.last_attempt = None
        api._set_link(client.LINK_OK, "")
        late = pending.pop()
        api._set_link(client.LINK_AUTH, "")
        assert page.report is None and page.table.isHidden()
        assert page.devices.text(1) == "" and page.devices.toolTip(1) == ""
        assert page.devices.childCount() == page.exits.childCount() == 0
        late(report, "")
        assert page.report is None and page.table.isHidden() and not pending

        api.set_session(model.Session(session.port, session.cookie))
        api._set_link(client.LINK_OK, "")
        bridge.on_state(state)
        window.open_section("traffic")
        assert len(pending) == 1
        pending.pop()(report, "")
        assert page.report == previous and not page.table.isHidden()
    finally:
        close_qt(window, window.login, bridge, api)


def test_sidebar_action_labels_fit_at_default_and_minimum_width(tmp_path, qapp, close_qt):
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    window.resize(1000, 700)
    window.show()
    screenshots = os.environ.get("XGW_SIDEBAR_SCREENSHOTS")
    try:
        sidebar = window.sidebar
        for theme_name in ("dark", "light"):
            window.apply_theme(theme_name)
            for width in (280, 200):
                window.sidebar_width = width
                window._place()
                qapp.processEvents()
                assert sidebar.width() == width
                assert sidebar.choose.geometry().bottom() < sidebar.auto.geometry().top()
                for button in (sidebar.choose, sidebar.auto):
                    assert button.isVisible()
                    option = QtWidgets.QStyleOptionButton()
                    button.initStyleOption(option)
                    contents = button.style().subElementRect(
                        QtWidgets.QStyle.SubElement.SE_PushButtonContents, option, button,
                    )
                    assert contents.width() >= button.fontMetrics().horizontalAdvance(button.text())
                if screenshots:
                    path = Path(screenshots) / f"sidebar-{theme_name}-{width}.png"
                    assert sidebar.grab().save(str(path))
    finally:
        close_qt(window, window.login, bridge, api)


def test_sidebar_source_note_reserves_wrapped_height(tmp_path, qapp, close_qt):
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    window.resize(1000, 700)
    state = {"free_pool": {"mode": "off"}, "subscriptions": [{"name": "a", "secure": True}]}
    label_text = listing.pool_summary(state)[1]
    screenshots = os.environ.get("XGW_SIDEBAR_SCREENSHOTS")
    try:
        window.show()
        qapp.processEvents()
        bridge.on_state(state)
        sidebar = window.sidebar
        note = sidebar.source_note
        sources = {}
        for row in range(sidebar.sources.count()):
            item = sidebar.sources.item(row)
            sources[item.data(Qt.ItemDataRole.UserRole)] = item
        assert sources.keys() == {POOL, "sub:a"}
        sidebar.sources.setCurrentItem(sources[POOL])
        for theme_name in ("dark", "light"):
            window.apply_theme(theme_name)
            heights = {}
            for width in (280, 200, 280):
                window.sidebar_width = width
                window._place()
                qapp.processEvents()
                assert note.text() == label_text
                assert note.height() == note.minimumHeight() == note.maximumHeight()
                assert note.height() >= note.heightForWidth(note.width())
                assert note.geometry().bottom() < sidebar.filter.geometry().top()
                assert heights.setdefault(width, note.height()) == note.height()
                if screenshots:
                    path = Path(screenshots) / f"sidebar-note-{theme_name}-{width}.png"
                    assert sidebar.grab().save(str(path))
            assert heights[200] > heights[280]
            sidebar.sources.setCurrentItem(sources["sub:a"])
            qapp.processEvents()
            assert note.text() == "Серверов нет" and note.height() < heights[280]
            sidebar.sources.setCurrentItem(sources[POOL])
            qapp.processEvents()
            assert note.text() == label_text and note.height() == heights[280]
    finally:
        close_qt(window, window.login, bridge, api)


def test_connection_card_variants_and_protocol_pill(tmp_path, qapp, close_qt):
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    try:
        window.show()
        qapp.processEvents()
        data = json.loads((Path(__file__).parent / "fixtures/gui/state-work.json").read_text())
        data.update(now=time.time(), updated=time.time())
        bridge.link = client.LINK_OK

        bridge.on_state({**data, "capture": {**data["capture"], "mode": "off"}})
        assert window.card.connect_button.property("variant") == "primary"
        assert not window.card.pill.isVisible()

        bridge.on_state(data)
        assert window.card.connect_button.property("variant") == "disconnect"
        assert window.card.pill.isVisible()

        bridge.waiting["power"] = time.monotonic() + 10
        bridge.render()
        assert window.card.connect_button.property("variant") == "cancel"
    finally:
        bridge.waiting.clear()
        close_qt(window, window.login, bridge, api)
