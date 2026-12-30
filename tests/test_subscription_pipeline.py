"""Pass an offline panel's JSON through the same bridge and picker as the desktop."""

import json
import time

import pytest
from test_panel import Panel, Rig, _snapshot
from test_vpn_ui_dashboard import Qt, QTest, _click_second_subscription
from test_vpn_ui_dashboard import dashboard as dashboard
from test_vpn_ui_dashboard import gateway_state as gateway_state

from xgw import config, engine, managed
from xgw.paths import atomic_write_json
from xgw.watch import status


@pytest.fixture()
def directory(tmp_path, monkeypatch):
    # Reuse the fake kernel and temporary store, without opening the test HTTP listener.
    monkeypatch.setattr(Panel, "start", lambda self: None)
    rig = Rig(tmp_path, monkeypatch)
    try:
        with rig.config_path.open("a", encoding="utf-8") as stream:
            for name in ("backup", "hidden"):
                stream.write(f'\n[[subscriptions]]\nname = "{name}"\n'
                             f'url = "https://{name}.example.org/feed"\n')
        assert managed.hide_subscription(rig.store_path, "hidden", True)
        cfg, _warnings = config.load(rig.config_path)
        assert [sub.name for sub in cfg.subscriptions] == ["main", "backup"]
        rig.panel.configure(cfg, rig.daemon)
        yield rig
        assert not rig.daemon.asked
    finally:
        rig.panel.stop()


def _panel_state(rig, reply):
    snapshot = _snapshot()
    snapshot["members"] = []
    snapshot["spares"] = []
    rows = []
    for i in range(125):
        item = dict(source="main", name=f"NL {i}", fingerprint=f"{i:08x}", protocol="vless")
        rows.append(item)
        if i < 15:
            snapshot["members"].append(dict(item, tag=f"proxy-nl-{i:04x}", alive=True))
    backup = dict(source="backup", name="FI", fingerprint="ffffffff", protocol="vless")
    if reply == "mobile":
        backup["name"] = "БЕЛ. списки"
    elif reply != "waiting":
        age = 7200 if reply == "stale" else 1
        snapshot["spares"].append(dict(backup, tag="spare-fi-ffff", verdict="OK",
                                       scanned=time.time() - age))
    atomic_write_json(engine.inventory_file(rig.paths), {
        "complete": True, "servers": [*rows, backup],
    })
    status.write_status(rig.paths, snapshot)
    return json.loads(json.dumps(rig.panel.state(), allow_nan=False))


@pytest.mark.parametrize("method", ["keyboard", "mouse"])
@pytest.mark.parametrize("reply", ["live", "stale", "waiting", "mobile"])
def test_panel_state_reaches_second_subscription(directory, dashboard, qapp, method, reply):
    window, _ = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group("countries")
    pane.filter.setCurrentIndex(1)
    state = _panel_state(directory, reply)
    mobile = reply == "mobile"
    assert [(sub["name"], sub["servers"]) for sub in state["subscriptions"]] == [
        ("main", 125), ("backup", 0 if mobile else 1),
    ]
    assert [sub["name"] for sub in state["hidden_subscriptions"]] == ["hidden"]
    assert state["mobile_lists"] is False
    assert len(state["mobile_servers"]) == int(mobile)
    bridge.on_state(state)
    qapp.processEvents()
    picker = pane.source_picker
    assert picker.isVisible() and picker.isEnabled()
    assert picker.currentData() == "sub:main"
    assert picker.currentText().startswith("1/2 · main")
    assert picker.currentText().endswith("отвечают 15")
    assert picker.itemData(1) == "sub:backup" and picker.findData("sub:hidden") == -1
    selected = []
    picker.activated.connect(selected.append)
    picker.setFocus()
    if method == "mouse":
        _click_second_subscription(
            picker, qapp, first_source="sub:main", second_source="sub:backup",
        )
    else:
        QTest.keyClick(picker, Qt.Key.Key_Down)
    qapp.processEvents()
    assert selected == [1] and not picker.view().isVisible()
    assert picker.currentData() == "sub:backup" and picker.currentText().startswith("2/2 · backup")
    assert set(pane.locations.rows) == ({"spare-fi-ffff"} if reply == "live" else set())
    if mobile:
        assert "Мобильный интернет: 1" in pane.source_note.text()
        assert not any(row["source"] == "backup" for row in state["servers"])
    else:
        expected = 1 if reply == "live" else 0
        assert picker.currentText().endswith(f"отвечают {expected}")
        bridge.on_state(_panel_state(directory, "live"))
        qapp.processEvents()
        assert set(pane.locations.rows) == {"spare-fi-ffff"}
        assert picker.currentText().endswith("отвечают 1")
    pane.set_group("subscriptions")
    assert picker.currentData() == "sub:backup" and pane.sources.currentItem().text() == "backup"
    assert pane.servers.topLevelItemCount() == (0 if mobile else 1)
    assert selected == [1]


@pytest.mark.parametrize("view", ["countries", "subscriptions"])
@pytest.mark.parametrize("initial", ["stale", "waiting"])
def test_second_subscription_survives_filter_and_refresh(directory, dashboard, qapp, view, initial):
    """Distinguish no fresh replies from a missing subscription through successive panel polls."""
    window, _ = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group(view)
    pane.filter.setCurrentIndex(1)
    bridge.on_state(_panel_state(directory, initial))
    qapp.processEvents()
    picker = pane.source_picker
    assert picker.currentData() == "sub:main"
    assert picker.itemText(0).endswith("отвечают 15")
    assert picker.itemText(1).endswith("отвечают 0")
    assert picker.findData("sub:hidden") == -1
    selector = pane.sources if view == "subscriptions" else picker
    assert selector.isVisible() and selector.isEnabled()
    pane.search.edit.setText("NL")
    selector.setFocus()
    QTest.keyClick(selector, Qt.Key.Key_Down)
    qapp.processEvents()
    assert not pane.search.edit.text()

    def check_catalog(mode, visible):
        qapp.processEvents()
        assert picker.currentData() == "sub:backup"
        assert picker.currentText().startswith("2/2 · backup")
        assert pane.sources.currentItem().text() == "backup"
        assert pane.filter.tabData(pane.filter.currentIndex()) == mode
        if view == "subscriptions":
            assert pane.servers.topLevelItemCount() == int(visible)
            if visible:
                assert pane.servers.topLevelItem(0).text(0).splitlines()[0] == "FI"
        else:
            assert len(pane.locations.rows) == int(visible)
            if visible:
                backup = [row for row in bridge.entries if row.source == "sub:backup"]
                assert len(backup) == 1 and set(pane.locations.rows) == {backup[0].id}
        assert pane.empty.isVisible() == (not visible)

    def click_tab(index):
        tab = pane.filter.tabRect(index)
        assert pane.filter.isVisible() and pane.filter.rect().contains(tab.center())
        QTest.mouseClick(pane.filter, Qt.MouseButton.LeftButton, pos=tab.center())

    check_catalog("responding", False)
    assert "«Все»" in pane.empty.text() and "в каталоге 1" in pane.source_note.text()
    click_tab(0)
    check_catalog("all", True)
    assert picker.currentText().endswith("отвечают 0")
    click_tab(1)
    check_catalog("responding", False)

    for reply in ("live", "stale", "waiting", "live"):
        bridge.on_state(_panel_state(directory, reply))
        check_catalog("responding", reply == "live")
        assert picker.currentText().endswith(f"отвечают {int(reply == 'live')}")

    # A mobile-only refresh must also remove the previous live row from All.
    click_tab(0)
    check_catalog("all", True)
    mobile = _panel_state(directory, "mobile")
    assert mobile["mobile_lists"] is False and len(mobile["mobile_servers"]) == 1
    bridge.on_state(mobile)
    check_catalog("all", False)
    assert "Мобильный интернет: 1" in pane.source_note.text()
    assert picker.findData("sub:hidden") == -1
    bridge.on_state(_panel_state(directory, "live"))
    check_catalog("all", True)
    click_tab(1)
    check_catalog("responding", True)
    assert picker.currentText().endswith("отвечают 1")
