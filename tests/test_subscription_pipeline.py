"""Pass an offline panel's JSON through the same bridge and picker as the desktop."""

import json
import os
import time
from types import SimpleNamespace

import pytest
from test_panel import Panel, Rig, _snapshot
from test_vpn_ui_dashboard import Qt, QTest, _click_subscription
from test_vpn_ui_dashboard import dashboard as dashboard
from test_vpn_ui_dashboard import gateway_state as gateway_state

from vpn_ui.xgw.catalog import MOBILE
from xgw import config, engine, managed
from xgw.gui.pages import ServersPage, SubscriptionsPage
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


def _panel_state(rig, reply, *, main_mobile=0):
    snapshot = _snapshot()
    snapshot["members"] = []
    snapshot["spares"] = []
    rows = []
    labels = ("Белые списки", "БЕЛ. списки", "Списки для мобильного интернета")
    for i in range(125):
        item = dict(source="main", name=f"NL {i}", fingerprint=f"{i:08x}", protocol="vless")
        is_mobile = i >= 125 - main_mobile
        if is_mobile:
            item["name"] = f"{labels[i % len(labels)]} {i}"
        rows.append(item)
        if i < 15 and not is_mobile:
            snapshot["members"].append(dict(item, tag=f"proxy-nl-{i:04x}", alive=True))
    backup = dict(source="backup", name="FI", fingerprint="ffffffff", protocol="vless")
    if reply == "mobile":
        backup["name"] = "БЕЛ. списки"
    elif reply != "waiting":
        age = 7200 if reply == "stale" else 1
        snapshot["spares"].append(dict(backup, tag="spare-fi-ffff", verdict="OK",
                                       scanned=time.time() - age))
    # A complete refresh can withdraw the last server before the core drops its spare.
    if reply != "withdrawn":
        rows.append(backup)
    atomic_write_json(engine.inventory_file(rig.paths), {"complete": True, "servers": rows})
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
    assert picker.itemData(0) == "sub:main" and picker.itemData(1) == "sub:backup"
    assert picker.findData("sub:hidden") == -1
    selected = []
    picker.activated.connect(selected.append)
    picker.setFocus()
    if method == "mouse":
        _click_subscription(picker, qapp, source="sub:backup")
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


@pytest.mark.parametrize("method", ["mouse", "keyboard"])
@pytest.mark.parametrize("reply", ["live", "mobile", "withdrawn"])
@pytest.mark.parametrize("main_mobile", [0, 110, 125])
def test_panel_switch_keeps_both_subscriptions(
    directory, dashboard, qapp, method, reply, main_mobile, record_property,
):
    """The closed picker must still offer both subscriptions when one has no VPN rows."""
    window, _ = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group("countries")
    pane.filter.setCurrentIndex(1)
    picker, switch = pane.source_picker, pane.other_subscription
    state = _panel_state(directory, reply, main_mobile=main_mobile)
    normal = 125 - main_mobile
    mobile = main_mobile + int(reply == "mobile")
    assert [(sub["name"], sub["servers"]) for sub in state["subscriptions"]] == [
        ("main", normal), ("backup", int(reply == "live")),
    ]
    assert len(state["servers"]) == normal + int(reply == "live")
    assert len(state["mobile_servers"]) == mobile and state["mobile_lists"] is False
    if reply == "withdrawn":
        assert any(row["tag"] == "spare-fi-ffff" for row in state["spares"])
    bridge.on_state(state)
    qapp.processEvents()
    assert picker.itemData(0) == "sub:main" and picker.itemData(1) == "sub:backup"
    assert picker.findData("sub:hidden") == -1
    assert (picker.findData(MOBILE) >= 0) == bool(mobile)
    blocked = [entry for entry in bridge.entries if entry.source == MOBILE]
    assert len(blocked) == mobile
    assert not any(entry.responding or entry.choosable for entry in blocked)
    assert picker.currentData() == "sub:main"
    assert len(pane.locations.rows) == min(normal, 15)
    if normal:
        assert picker.currentText().endswith("отвечают 15")
    else:
        assert "обычных серверов нет" in pane.source_note.text()
    if main_mobile:
        assert f"Мобильный интернет: {main_mobile}" in pane.source_note.text()
    main_rows = len(pane.locations.rows)

    changes = []
    pane.sources.currentRowChanged.connect(changes.append)

    def choose_other(label, target):
        assert picker.isVisible() and not picker.view().isVisible()
        assert switch.isVisible() and switch.isEnabled() and switch.text() == label
        assert switch.source_id == target and label in switch.accessibleName()
        if method == "mouse":
            QTest.mouseClick(switch, Qt.MouseButton.LeftButton)
        else:
            switch.setFocus()
            QTest.keyClick(switch, Qt.Key.Key_Space)
        qapp.processEvents()
        assert picker.currentData() == target and not picker.view().isVisible()
        assert picker.currentIndex() == pane.sources.currentRow()
        assert pane.filter.tabData(pane.filter.currentIndex()) == "responding"
        assert not pane.search.edit.text()

    pane.search.edit.setText("NL")
    choose_other("2/2 · backup", "sub:backup")
    assert changes == [1]
    assert set(pane.locations.rows) == ({"spare-fi-ffff"} if reply == "live" else set())
    backup_rows = len(pane.locations.rows)
    if reply != "live":
        assert pane.source_note.isVisible()
        expected = "Мобильный интернет: 1" if reply == "mobile" else "Серверов нет"
        assert expected in pane.source_note.text()
        pane.filter.setCurrentIndex(0)
        assert not pane.locations.rows and not pane.choose.isEnabled()
        pane.filter.setCurrentIndex(1)

    # A later panel poll must neither switch the source nor leave a withdrawn row behind.
    next_reply = "withdrawn" if reply == "live" else "live"
    bridge.on_state(_panel_state(directory, next_reply, main_mobile=main_mobile))
    qapp.processEvents()
    assert picker.currentData() == "sub:backup" and changes == [1]
    assert set(pane.locations.rows) == ({"spare-fi-ffff"} if next_reply == "live" else set())
    refreshed_rows = len(pane.locations.rows)
    assert switch.text() == "1/2 · main"
    choose_other("1/2 · main", "sub:main")
    assert changes == [1, 0] and len(pane.locations.rows) == min(normal, 15)
    assert switch.text() == "2/2 · backup"
    record_property("panel_switch", json.dumps({
        "vpn": [sub["servers"] for sub in state["subscriptions"]],
        "mobile": len(blocked),
        "visible": [main_rows, backup_rows, refreshed_rows, len(pane.locations.rows)],
        "changes": changes,
        "source": picker.currentData(),
    }))


def _set_hidden(rig, source, hidden):
    assert managed.hide_subscription(rig.store_path, source, hidden)
    cfg, _warnings = config.load(rig.config_path)
    rig.panel.configure(cfg, rig.daemon)
    return json.loads(json.dumps(rig.panel.state(), allow_nan=False))


@pytest.mark.parametrize("main_mobile", [0, 110, 125])
@pytest.mark.parametrize("reply", ["live", "mobile"])
def test_first_subscription_returns_without_stealing_selection(
    directory, dashboard, qapp, main_mobile, reply, record_property,
):
    """Keep the second source selected when the first disappears and returns."""
    window, _ = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group("countries")
    pane.filter.setCurrentIndex(1)
    picker, switch = pane.source_picker, pane.other_subscription
    bridge.on_state(_panel_state(directory, reply, main_mobile=main_mobile))
    qapp.processEvents()
    assert picker.currentData() == "sub:main" and switch.isVisible()
    path = engine.inventory_file(directory.paths)
    before = path.read_bytes()

    hidden = _set_hidden(directory, "main", True)
    bridge.on_state(hidden)
    qapp.processEvents()
    assert path.read_bytes() == before
    assert [sub["name"] for sub in hidden["subscriptions"]] == ["backup"]
    assert hidden["sources"] == ["backup", "manual"]
    assert not any(row["source"] == "main" for row in hidden["servers"])
    assert not any("main" in row["sources"] for row in hidden["mobile_servers"])
    assert picker.findData("sub:main") == -1 and not switch.isVisible()
    assert picker.currentData() == "sub:backup" and picker.currentIndex() == 0
    assert picker.currentText().startswith("backup")
    backup_rows = {"spare-fi-ffff"} if reply == "live" else set()
    assert set(pane.locations.rows) == backup_rows
    assert len(hidden["mobile_servers"]) == int(reply == "mobile")

    restored = _set_hidden(directory, "main", False)
    bridge.on_state(restored)
    qapp.processEvents()
    assert path.read_bytes() == before
    assert [sub["name"] for sub in restored["subscriptions"]] == ["main", "backup"]
    assert picker.currentData() == "sub:backup" and picker.currentIndex() == 1
    assert picker.currentText().startswith("2/2 · backup")
    assert switch.isVisible() and switch.text() == "1/2 · main"
    assert set(pane.locations.rows) == backup_rows
    assert len(restored["mobile_servers"]) == main_mobile + int(reply == "mobile")
    assert not any(entry.choosable for entry in bridge.entries if entry.source == MOBILE)
    QTest.mouseClick(switch, Qt.MouseButton.LeftButton)
    qapp.processEvents()
    assert picker.currentData() == "sub:main" and picker.currentIndex() == 0
    assert len(pane.locations.rows) == min(15, 125 - main_mobile)
    assert pane.filter.tabData(pane.filter.currentIndex()) == "responding"
    record_property("first_return", json.dumps({
        "backup_rows": len(backup_rows), "main_rows": len(pane.locations.rows),
        "mobile": [len(hidden["mobile_servers"]), len(restored["mobile_servers"])],
        "sources": [len(hidden["subscriptions"]), len(restored["subscriptions"])],
        "chosen": picker.currentData(),
    }))


@pytest.mark.parametrize("complete", [True, False], ids=["complete", "partial"])
@pytest.mark.parametrize("kind", ["live", "mobile", "withdrawn", "shared"])
def test_hidden_subscription_stays_out_of_old_inventory(
    directory, dashboard, qapp, kind, complete, record_property,
):
    """A settings change can reach the panel before the inventory and the core catch up."""
    window, _ = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group("countries")
    pane.filter.setCurrentIndex(1)
    picker, switch = pane.source_picker, pane.other_subscription
    _panel_state(directory, "mobile" if kind == "shared" else kind)
    rows = engine.load_inventory(directory.paths)
    if kind == "shared":
        # A normal-looking alias in the remaining subscription must still be locked.
        rows.append(dict(rows[-1], source="main", name="FI"))
    path = engine.inventory_file(directory.paths)
    atomic_write_json(path, {"complete": complete, "servers": rows})
    before = path.read_bytes()

    def show(hidden):
        state = _set_hidden(directory, "backup", hidden)
        bridge.on_state(state)
        qapp.processEvents()
        assert path.read_bytes() == before
        return state

    bridge.on_state(directory.panel.state())
    qapp.processEvents()
    assert picker.currentData() == "sub:main" and switch.isVisible()
    QTest.mouseClick(switch, Qt.MouseButton.LeftButton)
    qapp.processEvents()
    assert picker.currentData() == "sub:backup"
    hidden = show(True)
    record_property("hidden_inventory", json.dumps({
        "backup_rows": sum(row["source"] == "backup" for row in hidden["servers"]),
        "mobile_refs": sum("backup" in row["sources"] for row in hidden["mobile_servers"]),
        "in_picker": picker.findData("sub:backup") >= 0,
        "selected": picker.currentData() == "sub:backup",
    }))
    assert [sub["name"] for sub in hidden["subscriptions"]] == ["main"]
    assert {sub["name"] for sub in hidden["hidden_subscriptions"]} == {"hidden", "backup"}
    assert [sub["servers"] for sub in hidden["subscriptions"]] == [125]
    assert "backup" not in hidden["sources"]
    assert not any(row["source"] == "backup" for row in hidden["servers"])
    assert [row["sources"] for row in hidden["mobile_servers"]] == (
        [["main"]] if kind == "shared" else []
    )
    assert picker.findData("sub:backup") == -1 and not switch.isVisible()
    assert picker.currentData() == "sub:main" and picker.currentText().startswith("main")
    assert len(pane.locations.rows) == 15
    assert (picker.findData(MOBILE) >= 0) == (kind == "shared")
    assert not any(entry.choosable for entry in bridge.entries if entry.source == MOBILE)

    restored = show(False)
    assert [sub["name"] for sub in restored["subscriptions"]] == ["main", "backup"]
    assert [sub["name"] for sub in restored["hidden_subscriptions"]] == ["hidden"]
    assert picker.currentData() == "sub:main" and switch.text() == "2/2 · backup"
    QTest.mouseClick(switch, Qt.MouseButton.LeftButton)
    qapp.processEvents()
    assert picker.currentData() == "sub:backup"
    visible = kind == "live" or (kind == "withdrawn" and not complete)
    assert set(pane.locations.rows) == ({"spare-fi-ffff"} if visible else set())
    assert len(restored["mobile_servers"]) == int(kind in ("mobile", "shared"))
    record_property("hidden_transition", json.dumps({
        "hidden_sources": len(hidden["subscriptions"]),
        "hidden_mobile": len(hidden["mobile_servers"]),
        "restored_sources": len(restored["subscriptions"]),
        "restored_mobile": len(restored["mobile_servers"]),
        "restored_visible": len(pane.locations.rows),
    }))


@pytest.mark.parametrize("reply", ["live", "stale", "waiting"])
@pytest.mark.parametrize("main_mobile", [0, 110])
def test_same_state_subscription_visibility(
    directory, dashboard, qapp, close_qt, main_mobile, reply, record_property,
):
    """Compare the management list, built-in filters and the desktop picker on one snapshot."""
    # Only the isolated comparison with the pinned R2 archive uses the old expectations.
    control = os.environ.get("XGW_VISIBILITY_CONTROL") == "R2"
    # Rig supplies a standalone link by default. This comparison has only subscriptions.
    directory.panel.cfg.manual.links.clear()
    state = _panel_state(directory, reply, main_mobile=main_mobile)
    names = ["main", "backup"]
    catalog = [125 - main_mobile, 1]
    replies = [15, int(reply == "live")]
    assert state["links"] == [] and state["sources"] == names
    assert [sub["name"] for sub in state["subscriptions"]] == names
    assert [sub["servers"] for sub in state["subscriptions"]] == catalog
    assert [sub["name"] for sub in state["hidden_subscriptions"]] == ["hidden"]
    assert [sum(row["source"] == name and row.get("responding") is True
                for row in state["servers"]) for name in names] == replies
    assert len(state["mobile_servers"]) == main_mobile and not state["mobile_lists"]

    client = SimpleNamespace(session=object(), actions=SimpleNamespace(busy=lambda _: False))
    main = SimpleNamespace(client=client)
    page, manage = ServersPage(main), SubscriptionsPage(main)
    try:
        page.show_state(state)
        manage.show_state(state)
        visible_names = [
            parts["name"].text() for frame, parts in manage.cards if not frame.isHidden()
        ]
        assert visible_names == names
        assert page.subscription_filter.checkedId() == 0

        def groups():
            return {key: len(widget.group.items) for key, widget in page.groups.items()
                    if not widget.isHidden()}

        responding = groups()
        expected = dict(zip(names, replies, strict=True))
        if control and not replies[1]:
            del expected["backup"]
        assert responding == expected
        page.subscription_filter.button(1).click()
        all_groups = groups()
        assert all_groups == dict(zip(names, catalog, strict=True))
        page.search.setText("NL")
        search_groups = groups()
        assert search_groups == {"main": catalog[0]}
        page.search.clear()
        assert groups() == all_groups
        page.subscription_filter.button(0).click()
        assert groups() == responding
    finally:
        close_qt(page, manage)

    window, _ = dashboard
    pane = window.sidebar
    pane.set_group("countries")
    pane.filter.setCurrentIndex(1)
    window.bridge.on_state(state)
    qapp.processEvents()
    picker = pane.source_picker
    assert picker.isVisible() and picker.currentData() == "sub:main"
    assert picker.findData("sub:hidden") == -1
    assert picker.findData("sub:manual") == -1
    assert [picker.itemData(i) for i in range(2)] == ["sub:main", "sub:backup"]
    assert not picker.view().isVisible()
    assert picker.currentText().startswith("main" if control else "1/2 · main")
    other = getattr(pane, "other_subscription", None)
    if control:
        assert other is None
    else:
        assert other.isVisible() and other.source_id == "sub:backup"
        assert other.text() == "2/2 · backup"
    picker.setFocus()
    try:
        picker.showPopup()
        qapp.processEvents()
        view = picker.view()
        assert view.isVisible() and qapp.activePopupWidget() == view.window()
        assert picker.itemText(1).startswith("backup" if control else "2/2 · backup")
        QTest.keyClick(view, Qt.Key.Key_Down)
        assert view.currentIndex().data(Qt.ItemDataRole.UserRole) == "sub:backup"
        QTest.keyClick(view, Qt.Key.Key_Return)
        qapp.processEvents()
        assert not view.isVisible()
    finally:
        picker.hidePopup()
        qapp.processEvents()
    assert picker.currentData() == "sub:backup"
    assert len(pane.locations.rows) == replies[1]
    pane.filter.setCurrentIndex(0)
    qapp.processEvents()
    assert len(pane.locations.rows) == 1
    pane.set_group("subscriptions")
    qapp.processEvents()
    assert pane.sources.isVisible() and not picker.isVisible()
    assert [pane.sources.item(i).text() for i in range(2)] == names
    assert pane.sources.currentItem().text() == "backup"
    record_property("visibility", json.dumps({
        "catalog": catalog, "replies": replies, "managed": 2, "hidden": 1,
        "responding_groups": len(responding), "all_groups": len(all_groups),
        "search_groups": len(search_groups),
        "closed_labels": 1 if control else 2, "popup_sources": 2, "list_sources": 2,
        "selected_second": True, "second_replies": replies[1], "second_all": 1,
        "mobile": main_mobile,
    }, sort_keys=True))
