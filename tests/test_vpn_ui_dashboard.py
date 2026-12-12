"""Windows-style home screen, using the offline XGW gateway fixture only."""

import json
import os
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
from vpn_ui.xgw.overview import WanSample  # noqa: E402
from vpn_ui.xgw.window import XgwWindow  # noqa: E402
from xgw.gui import client, login  # noqa: E402


@pytest.fixture()
def dashboard(tmp_path, monkeypatch):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    api = GuardedApiClient(None)
    monkeypatch.setattr(api, "fetch", lambda *_args: False)
    posts = []
    monkeypatch.setattr(api, "act", lambda name, *args, **kw: posts.append(name))
    bridge = XgwBridge(api)
    bridge.timer.stop()
    bridge.link = client.LINK_OK
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    data = json.loads((Path(__file__).parent / "fixtures/gui/state-work.json").read_text())
    data.update(now=time.time(), updated=time.time())
    data["subscriptions"][0]["quota"]["expire"] = int(time.time()) + 86400
    for row, country in zip(data["servers"], ("NL", "DE", "FI", "", "NL"), strict=False):
        row["endpoint_country"] = country
    data["pin"] = {"tag": data["servers"][0]["tag"], "until": None}
    try:
        window.show()
        bridge.on_state(data)
        app.processEvents()
        window.map.set_focus("NL", animate=False)
        yield window, data
        assert posts == []
    finally:
        window.close()
        app.processEvents()


def test_map_opens_country_and_recents_only_record_confirmed_servers(dashboard):
    window, data = dashboard
    bridge, pane = window.bridge, window.sidebar
    first, second = [row["tag"] for row in data["servers"][:2]]
    assert window.card.title.accessibleName() == "Нидерланды"
    assert window.card.pill.text() == "VLESS"
    assert pane.group == "countries"
    pane.set_group("subscriptions")
    spot = window.map.map_to_widget("NL").toPoint()
    QTest.mouseClick(window.map, Qt.MouseButton.LeftButton, pos=spot)
    assert pane.group == "countries" and pane.locations.groups["NL"].isExpanded()
    assert not pane.choose.isEnabled()
    pane.search.edit.setText("Германия")
    assert set(pane.locations.groups) == {"DE"}
    assert window.map.markers == ["DE"]
    pane.search.edit.clear()

    changed = {**data, "pin": {"tag": second, "until": None}}
    bridge.on_state({**changed, "capture": {**data["capture"], "blocked": True}})
    assert not bridge.active_id and bridge.recent == [("sub:main", first)]
    bridge.on_state(changed)
    bridge.on_state(changed)
    pane.nav["recent"].click()
    assert list(pane.locations.rows) == [second, first]
    bridge.on_link(client.LINK_AUTH, "")
    bridge.on_link(client.LINK_OK, "")
    assert not bridge.recent and not pane.locations.rows and not bridge.active_id


def test_wan_graph_reset_and_old_panel_fallback(dashboard):
    window, data = dashboard
    details, bridge = window.details, window.bridge
    assert details.quota.isVisible() and details.wan.isHidden()
    sample = {"ifindex": 2, "time_ns": 10**9, "device": "wan0", "rx": 10, "tx": 30}
    bridge.on_state({**data, "wan_sample": sample})
    assert details.wan.isHidden()
    sample.update(time_ns=4 * 10**9, rx=375010, tx=30)
    bridge.on_state({**data, "wan_sample": sample})
    assert details.wan.isVisible() and details.quota.isHidden()
    assert list(details.wan.graph._down) == [1_000_000]
    assert list(details.wan.graph._up) == [0]
    sample.update(time_ns=7 * 10**9, rx=0)
    bridge.on_state({**data, "wan_sample": sample})
    assert not details.wan.graph._times and details.wan.isHidden()
    sample.update(time_ns=10 * 10**9, rx=100)
    bridge.on_state({**data, "wan_sample": sample})
    assert details.wan.isVisible()
    bridge.on_link(client.LINK_OFFLINE, "")
    assert not details.wan.graph._times and details.wan.isHidden()
    assert details.quota.isHidden()
    bridge.on_link(client.LINK_OK, "")
    bridge.on_state(data)
    assert details.quota.isVisible()


def test_wan_rejects_malformed_and_discontinuous_samples():
    base = {"device": "wan0", "ifindex": 1, "time_ns": 10**9, "rx": 2, "tx": 4}
    first = WanSample.read({"wan_sample": base})
    for invalid in (None, [], {}, {**base, "rx": True}, {**base, "tx": -1},
                    {**base, "time_ns": 0}, {**base, "ifindex": 0}):
        assert WanSample.read({"wan_sample": invalid}) is None
    for change in ({"time_ns": 10**9}, {"time_ns": 11 * 10**9}, {"ifindex": 2},
                   {"device": "wan1"}, {"rx": 1}, {"tx": 3}):
        sample = WanSample.read({"wan_sample": {**base, "time_ns": 2 * 10**9, **change}})
        assert sample.rates(first) is None


def test_compact_navigation_and_theme_selection(dashboard):
    window, _data = dashboard
    window.resize(720, 650)
    QtWidgets.QApplication.processEvents()
    assert window.sidebar.compact
    window.sidebar.compact_nav["recent"].click()
    assert not window.sidebar.compact and window.sidebar.group == "recent"
    window.set_overlay(False)
    window.open_settings(animate=False)
    assert len(window.drawer._links) == 7
    for choice in ("system", "dark", "light"):
        window.bridge.request_settings(theme=choice)
        assert window.drawer.theme.currentData() == choice
        assert window.theme_choice == choice
        assert window.bridge.settings.theme == choice


@pytest.mark.parametrize("name", ["dark", "light"])
def test_dashboard_layout(dashboard, name):
    window, data = dashboard
    window.apply_theme(name)
    folder = os.environ.get("XGW_DASHBOARD_SCREENSHOTS")

    def snapshot(screen):
        QtWidgets.QApplication.processEvents()
        if folder:
            assert window.grab().save(str(Path(folder) / f"{screen}-{name}.png"))

    snapshot("quota")
    rx = 0
    for i in range(21):
        rx += 100000 * (1 + (i % 7) ** 2)
        sample = {"device": "wan0", "ifindex": 2, "time_ns": (1 + 3 * i) * 10**9,
                  "rx": rx, "tx": 100000 * i}
        window.bridge.on_state({**data, "wan_sample": sample})
    snapshot("chart")
    assert window.details.wan.isVisible()
    window.resize(720, 650)
    snapshot("compact")
    assert window.sidebar.compact
    window.open_settings(animate=False)
    snapshot("settings")
    assert window.rect().contains(window.drawer.geometry())
    assert all(button.isVisible() for button in window.drawer._links)
