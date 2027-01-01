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

from vpn_ui.qt import Qt, QtCore, QtGui  # noqa: E402
from vpn_ui.xgw.backend import GuardedApiClient, XgwBridge  # noqa: E402
from vpn_ui.xgw.catalog import POOL  # noqa: E402
from vpn_ui.xgw.overview import SECTION_INFO, WanSample  # noqa: E402
from vpn_ui.xgw.window import XgwWindow  # noqa: E402
from xgw.gui import client, login, model  # noqa: E402


@pytest.fixture()
def gateway_state():
    data = json.loads((Path(__file__).parent / "fixtures/gui/state-work.json").read_text())
    data.update(now=time.time(), updated=time.time())
    data["pin"] = {"tag": data["servers"][0]["tag"], "until": None}
    return data


@pytest.fixture()
def dashboard(qapp, gateway_state, tmp_path, monkeypatch, close_qt):
    api = GuardedApiClient(None)
    monkeypatch.setattr(api, "fetch", lambda *_args: False)
    posts = []
    monkeypatch.setattr(api, "act", lambda name, *args, **kw: posts.append(name))
    bridge = XgwBridge(api)
    bridge.timer.stop()
    bridge.link = client.LINK_OK
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), tmp_path / "session")
    data = gateway_state
    data["subscriptions"][0]["quota"]["expire"] = int(time.time()) + 86400
    for row, country in zip(data["servers"], ("NL", "DE", "FI", "", "NL"), strict=False):
        row["endpoint_country"] = country
    try:
        window.show()
        bridge.on_state(data)
        qapp.processEvents()
        window.map.set_focus("NL", animate=False)
        yield window, data
        assert posts == []
    finally:
        close_qt(window, window.login, bridge, api)


@pytest.fixture()
def action_bridge(qapp, gateway_state, close_qt):
    api = GuardedApiClient(None)
    bridge = XgwBridge(api)
    bridge.timer.stop()
    bridge.link = client.LINK_OK
    bridge.on_state(gateway_state)
    try:
        yield bridge, gateway_state
    finally:
        close_qt(bridge, api)


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_preview_renders_zapret2_on_open_and_refresh(dashboard, theme):
    from docs.helpers.gui_dashboard_demo import preview_state

    window, _data = dashboard
    data = preview_state()
    window.apply_theme(theme)
    window.bridge.on_state(data)
    window.open_section("zapret2")
    page = window.tools.pages["zapret2"]
    assert page.isVisible()
    assert page.status_note.text() == "zapret2 · Выключен"
    primary = page.status.items["mode"].buttons[0]
    assert primary.text() == "YouTube через zapret2 + VPN"
    assert page.advanced.isHidden()
    page.more.click()
    assert page.advanced.isVisible()
    assert page.results_note.text() == "Результатов проверок пока нет."
    window.bridge.on_state({**data, "updated": time.time()})
    window.tools.refresh()
    assert page.status_note.text() == "zapret2 · Выключен"
    assert page.advanced.isVisible()
    assert primary is page.status.items["mode"].buttons[0]
    page.more.click()
    assert page.advanced.isHidden()
    assert page.jobs_note.text()


@pytest.mark.parametrize(("results", "damaged", "summary"), [
    ((True, True, False, False, False), False, "Отвечают 2 из 5. Не отвечают 3."),
    ((True, True, False, None, "true"), False, "Отвечают 2 из 5. Не отвечают 1. Без результата 2."),
    ((None, None, None, None, None), False, ""),
    ((True, True, False, None, None), True, ""),
], ids=["known", "pending", "no-results", "invalid-members"])
def test_degraded_gateway_exposes_member_probe_counts(dashboard, results, damaged, summary):
    window, data = dashboard
    bridge, status = window.bridge, window.details.status
    members = [
        {**row, "alive": result} for row, result in zip(data["members"], results, strict=True)
    ]
    if damaged:
        members[-1] = None
    degraded = {**data, "state": "DEGRADED", "members": members}
    bridge.on_state(degraded)
    assert status.text() == "Часть серверов недоступна"
    assert status.toolTip() == status.accessibleDescription() == summary

    bridge.on_state({**degraded, "now": data["updated"] + model.STALE_S + 1})
    assert status.text() == "Данные устарели"
    assert status.toolTip() == status.accessibleDescription() == ""

    bridge.on_state(degraded)
    assert status.toolTip() == status.accessibleDescription() == summary
    bridge.on_state({**degraded, "state": "HEALTHY"})
    assert status.text() == "Защищено"
    assert status.toolTip() == status.accessibleDescription() == ""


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


@pytest.mark.parametrize("scenario", ["history", "search", "source", "new-session"])
def test_map_markers_follow_visible_recent_servers(dashboard, scenario):
    window, data = dashboard
    bridge, pane = window.bridge, window.sidebar
    first, second = [row["tag"] for row in data["servers"][:2]]
    # The fixture's wall clock moves to today. This scenario needs a responding
    # spare outside recent history, not a scan from the original capture date.
    servers = [
        dict(row, endpoint_country="PL", scanned=data["now"] - 60)
        if row.get("tag") == "spare-pl-f6f6" else row
        for row in data["servers"]
    ]
    changed = {**data, "servers": servers, "pin": {"tag": second, "until": None}}
    bridge.on_state(changed)
    assert bridge.recent == [("sub:main", second), ("sub:main", first)]
    assert "PL" in window.map.markers
    pane.nav["recent"].click()

    if scenario == "search":
        pane.search.edit.setText("Польша")
        assert bridge.active_id == second
    elif scenario == "source":
        index = pane.source_picker.findData("sub:запасная")
        assert index >= 0
        pane.source_picker.setCurrentIndex(index)
        pane.source_picker.activated.emit(index)
        assert pane.source_picker.currentData() == "sub:запасная"
    elif scenario == "new-session":
        bridge.on_link(client.LINK_AUTH, "")
        bridge.on_link(client.LINK_OK, "")
        bridge.on_state({**changed, "capture": {**changed["capture"], "blocked": True}})
        main_source = pane.source_picker.findData("sub:main")
        assert main_source >= 0
        pane.sources.setCurrentRow(main_source)
        assert not bridge.recent
        assert not bridge.active_id

    assert list(pane.locations.rows) == ([second, first] if scenario == "history" else [])
    assert window.map.markers == (["DE", "NL"] if scenario == "history" else [])
    if scenario == "history":
        assert window.map.focus_code == "DE"
        pane.nav["countries"].click()
        assert "PL" in window.map.markers
        assert window.map.focus_code == "DE"
    elif scenario == "search":
        pane.search.edit.clear()
        assert list(pane.locations.rows) == [second, first]
        assert window.map.markers == ["DE", "NL"]
    elif scenario == "new-session":
        bridge.on_state(changed)
        assert list(pane.locations.rows) == [second]
        assert window.map.markers == ["DE"]


def test_degraded_gateway_keeps_confirmed_vpn_details(dashboard):
    window, data = dashboard
    bridge, card, details = window.bridge, window.card, window.details
    healthy = {**data, "state": "HEALTHY"}
    degraded = {**data, "state": "DEGRADED"}
    bridge.on_state(healthy)
    assert details.status.text() == "Защищено"
    assert details.status.property("tone") == "ok"
    metrics = (details.speed.value.text(), details.rtt.value.text(), details.core.value.text())
    assert metrics[0] != "—" and metrics[2] == "xray"

    bridge.on_state(degraded)
    assert details.status.text() == "Часть серверов недоступна"
    assert details.status.property("tone") == "warn"
    assert "выходят через VPN" in details.description.text()
    assert (details.speed.value.text(), details.rtt.value.text(),
            details.core.value.text()) == metrics
    assert card.title.accessibleName() == "Нидерланды"
    assert card.pill.isVisible() and card.pill.text() == "VLESS"
    assert card.connect_button.isEnabled() and card.connect_button.text() == "Отключить"

    bridge.on_state({**degraded, "capture": {**data["capture"], "lifecycle": "connecting"}})
    assert details.status.text() == "Подключение"
    assert details.speed.value.text() == "—" and card.pill.isHidden()
    bridge.on_state({**degraded, "now": data["updated"] + model.STALE_S + 1})
    assert details.status.text() == "Данные устарели"

    pool = {"mode": "on", "summary": {"traffic": {"server": "Free-1", "closed": False}}}
    bridge.on_state({**degraded, "free_pool": pool})
    assert details.status.text() == "Защищено"
    assert "через бесплатные серверы" in details.description.text()

    bridge.on_state(healthy)
    assert details.status.text() == "Защищено"
    assert details.status.property("tone") == "ok"
    assert card.pill.isVisible() and card.pill.text() == "VLESS"


def test_subscription_picker_never_counts_enabled_rows_as_live(dashboard):
    window, data = dashboard
    pane = window.sidebar
    pane.set_group("subscriptions")
    rows = [
        dict(source="main", name=f"NL {i}", tag=f"spare-nl-{i:04x}", fingerprint=f"{i:08x}",
             verdict="OK", status="spare", scanned=data["now"] - (1 if i < 15 else 7200))
        for i in range(126)
    ]
    rows[-1].update(status="disabled")
    state = dict(data, servers=rows, members=[], spares=[], pin=None, main=None, removed=[])
    window.bridge.on_state(state)
    assert pane.source_picker.currentText().endswith("отвечают 15")
    assert pane.servers.topLevelItemCount() == 15
    window.bridge.on_link(client.LINK_OFFLINE, "")
    assert pane.servers.topLevelItemCount() == 0
    assert not any(item.choosable for item in window.bridge.entries)
    window.bridge.on_link(client.LINK_OK, "")
    window.bridge.on_state(dict(state, servers=[dict(row, name="Белые списки") for row in rows]))
    assert not window.bridge.entries
    pane.filter.setCurrentIndex(0)
    assert pane.servers.topLevelItemCount() == 0


def test_subscription_map_tracks_fresh_replies_and_label_changes(dashboard):
    window, data = dashboard
    pane, bridge = window.sidebar, window.bridge
    # Synthetic applied subset. Keep label exclusions distinct from expired
    # results, which can remain in the management view but cannot be selected.
    now = int(data["now"])
    rows = [
        dict(source="main", fingerprint=f"{i:08x}", tag=f"spare-{i:04x}",
             name=f"Белые списки {i}" if i < 116 else f"Server {i}",
             endpoint_country="NL" if i < 116 else "DE" if i == 124 else "PL",
             status="spare", verdict="OK", scanned=now - (3601 if i == 124 else 3600))
        for i in range(125)
    ]
    state = dict(data, servers=rows, now=now, updated=now, members=[], spares=[],
                 pin=None, main=None, removed=[])
    bridge.on_state(state)
    visible = {row["tag"] for row in rows[116:124]}
    assert set(pane.locations.rows) == visible
    assert window.map.markers == ["PL"]
    assert pane.source_picker.currentText().endswith("отвечают 8")
    assert {entry.id for entry in bridge.entries if entry.choosable} == visible

    # Only the observation ages out. The gateway snapshot is still current.
    state = dict(state, now=now + 1, updated=now + 1)
    bridge.on_state(state)
    assert not pane.locations.rows and not window.map.markers
    assert pane.source_picker.currentText().endswith("отвечают 0")
    assert len(bridge.entries) == 9 and not any(e.choosable for e in bridge.entries)
    bridge.select(rows[-1]["tag"])  # the dashboard fixture rejects any POST

    fresh = dict(rows[-1], scanned=now + 1, verdict="SLOW")
    bridge.on_state(dict(state, servers=[*rows[:-1], fresh]))
    assert list(pane.locations.rows) == [fresh["tag"]]
    assert window.map.markers == ["DE"]
    assert pane.source_picker.currentText().endswith("отвечают 1")
    bridge.on_state(dict(state, servers=[*rows[:-1], dict(fresh, name="Белые списки №9")]))
    assert not pane.locations.rows and not window.map.markers
    pane.set_group("subscriptions")
    pane.filter.setCurrentIndex(0)
    assert set(pane._rows) == visible
    assert not any(e.choosable for e in bridge.entries)


def _click_subscription(picker, qapp, *, source):
    # Repeated windows can place the popup under the previous click. Move the
    # pointer to the opener first, then cross the other row before the target.
    button = Qt.MouseButton.LeftButton
    arrow = QtCore.QPoint(picker.width() - 9, picker.height() // 2)
    picker.window().activateWindow()
    picker.setFocus()
    qapp.processEvents()
    QTest.mouseMove(picker, arrow)
    try:
        QTest.mouseClick(picker, button, pos=arrow)
        qapp.processEvents()
        view = picker.view()
        popup = view.window()
        assert QTest.qWaitForWindowExposed(popup.windowHandle())
        assert qapp.activePopupWidget() == popup and view.isVisible()
        viewport = view.viewport()

        def hover(row, source):
            index = view.model().index(row, 0)
            assert index.data(Qt.ItemDataRole.UserRole) == source
            point = view.visualRect(index).center()
            assert viewport.rect().contains(point)
            QTest.mouseMove(viewport, point)
            qapp.processEvents()
            assert view.indexAt(point) == index
            return point

        row = picker.findData(source)
        assert row in (0, 1)
        other = 1 - row
        hover(other, picker.itemData(other))
        center = hover(row, source)
        # On X11 hovering need not change the selection. Check the actual click
        # target here and let the caller check the activation and resulting catalog.
        assert view.indexAt(center).data(Qt.ItemDataRole.UserRole) == source
        QTest.mouseClick(viewport, button, pos=center, delay=qapp.doubleClickInterval() + 50)
        qapp.processEvents()
        assert picker.currentData() == source
        assert not popup.isVisible()
    finally:
        picker.hidePopup()
        qapp.processEvents()


@pytest.mark.parametrize("method", ["keyboard", "mouse"])
@pytest.mark.parametrize("reply", ["live", "stale", "unmeasured"])
def test_subscription_input_reaches_second_catalog(dashboard, qapp, method, reply):
    """Choose the smaller catalog with real Qt events, even without recent replies."""
    window, data = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group("countries")
    pane.filter.setCurrentIndex(1)
    picker = pane.source_picker
    first = [
        dict(source="primary", name=f"NL {i}", endpoint_country="NL",
             tag=f"spare-nl-{i:04x}", fingerprint=f"{i:08x}", status="spare",
             verdict="OK", scanned=data["now"] - (1 if i < 15 else 7200))
        for i in range(125)
    ]
    second = dict(source="backup", name="FI", endpoint_country="FI", status="spare",
                  tag="spare-fi-ffff", fingerprint="ffffffff")
    if reply != "unmeasured":
        second.update(verdict="OK", scanned=data["now"] - (1 if reply == "live" else 7200))
    state = dict(data, sources=["primary", "backup", "manual"],
                 subscriptions=[{"name": "primary", "servers": 125},
                                {"name": "backup", "servers": 1}],
                 servers=[*first, second], members=[], spares=[], pin=None, main=None, removed=[])
    bridge.on_state(state)
    qapp.processEvents()
    assert picker.isVisible() and picker.isEnabled()
    assert picker.currentData() == "sub:primary"
    assert set(pane.locations.rows) == {row["tag"] for row in first[:15]}
    initial = picker.currentText()
    activated = []
    picker.activated.connect(activated.append)
    picker.setFocus()
    if method == "keyboard":
        QTest.keyClick(picker, Qt.Key.Key_Down)
    else:
        _click_subscription(picker, qapp, source="sub:backup")
    qapp.processEvents()
    assert activated == [1] and picker.currentData() == "sub:backup"
    assert not picker.view().isVisible()
    assert set(pane.locations.rows) == ({second["tag"]} if reply == "live" else set())
    selected = picker.currentText()
    fresh = dict(second, verdict="OK", scanned=data["now"])
    bridge.on_state(dict(state, servers=[*first, fresh]))
    qapp.processEvents()
    assert picker.currentData() == "sub:backup" and set(pane.locations.rows) == {second["tag"]}
    pane.set_group("subscriptions")
    assert pane.sources.currentItem().text() == "backup"
    assert pane.servers.topLevelItemCount() == 1
    assert activated == [1]
    assert initial.startswith("1/2 · primary") and initial.endswith("отвечают 15")
    assert selected.startswith("2/2 · backup")
    assert selected.endswith("отвечают 1" if reply == "live" else "отвечают 0")
    assert picker.currentText().endswith("отвечают 1")


def test_subscription_picker_shows_both_catalogs_with_one_reply(dashboard):
    window, data = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group("countries")
    pane.filter.setCurrentIndex(1)
    picker = pane.source_picker
    rows = [dict(data["servers"][0], source="primary", status="member", alive=True,
                 responding=True),
            dict(data["servers"][1], source="backup", status="member", alive=False,
                 responding=False)]
    state = dict(data, sources=["primary", "backup", "manual"],
                 subscriptions=[{"name": "primary", "servers": 1},
                                {"name": "backup", "servers": 1}],
                 servers=rows, members=[], spares=[], pin=None, main=None, removed=[])
    bridge.on_state(state)
    assert picker.currentText() == "1/2 · primary  ·  отвечают 1"
    assert "другую подписку" in picker.toolTip()
    assert picker.itemText(1) == "2/2 · backup  ·  отвечают 0"
    assert picker.itemText(picker.findData("sub:manual")) == "Отдельные ссылки"
    assert picker.itemText(picker.findData(POOL)).startswith("Бесплатный пул")
    picker.activated.emit(1)
    assert picker.currentData() == "sub:backup" and not pane.locations.rows
    assert "в каталоге 1" in pane.source_note.text()
    live = dict(rows[1], alive=True, responding=True)
    bridge.on_state(dict(state, servers=[rows[0], live]))
    assert picker.currentText() == "2/2 · backup  ·  отвечают 1"
    assert set(pane.locations.rows) == {live["tag"]}
    pane.set_group("subscriptions")
    assert pane.sources.currentItem().text() == "backup"
    bridge.on_state(dict(state, subscriptions=[{"name": "backup"}], sources=["backup"],
                         servers=[], hidden_subscriptions=[{"name": "primary"}]))
    assert picker.currentText() == "backup" and pane.source_note.text() == "Серверов нет"
    assert "другую подписку" not in picker.toolTip()


def _select_catalog(pane, source):
    row = pane.source_picker.findData(source)
    assert row >= 0, f"missing catalog in fixture: {source}"
    pane.sources.setCurrentRow(row)


def _two_catalogs(dashboard):
    window, data = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group("countries")
    pane.filter.setCurrentIndex(1)
    rows = [dict(data["servers"][0], source="primary", status="member", alive=True,
                 responding=True),
            dict(data["servers"][1], source="backup", status="member", alive=False,
                 responding=False)]
    state = dict(data, sources=["primary", "backup", "manual"],
                 subscriptions=[{"name": "primary", "servers": 1},
                                {"name": "backup", "servers": 1}],
                 servers=rows, members=[], spares=[], pin=None, main=None, removed=[])
    bridge.on_state(state)
    _select_catalog(pane, "sub:primary")
    assert getattr(pane, "other_subscription", None) is not None, (
        "missing second subscription button"
    )
    return window, state


@pytest.mark.parametrize("method", ["mouse", "keyboard"])
def test_other_subscription_switches_without_opening_popup(dashboard, qapp, method):
    window, _ = _two_catalogs(dashboard)
    pane = window.sidebar
    picker, switch = pane.source_picker, pane.other_subscription
    qapp.processEvents()
    assert picker.isVisible() and switch.isVisible() and switch.isEnabled()
    assert picker.currentText().startswith("1/2 · primary")
    assert switch.text() == "2/2 · backup" and "backup" in switch.accessibleName()
    assert picker.geometry().bottom() < switch.geometry().top()
    assert switch.geometry().bottom() < pane.filter.geometry().top()
    assert not picker.view().isVisible()
    changed = []
    pane.sources.currentRowChanged.connect(changed.append)
    pane.search.edit.setText("NL")
    if method == "mouse":
        QTest.mouseClick(switch, Qt.MouseButton.LeftButton)
    else:
        switch.setFocus()
        QTest.keyClick(switch, Qt.Key.Key_Space)
    qapp.processEvents()
    assert changed == [1] and not picker.view().isVisible()
    assert picker.currentData() == "sub:backup" and not pane.search.edit.text()
    assert picker.currentText().endswith("отвечают 0") and not pane.locations.rows
    assert switch.text() == "1/2 · primary"
    assert pane.filter.currentIndex() == 1
    QTest.mouseClick(switch, Qt.MouseButton.LeftButton)
    qapp.processEvents()
    assert changed == [1, 0] and picker.currentData() == "sub:primary"
    assert switch.text() == "2/2 · backup"


def _refresh_catalogs(bridge, state, refresh):
    primary, backup = state["subscriptions"]
    if refresh == "details":
        bridge.on_state(dict(state, subscriptions=[primary, dict(backup, error="refresh")]))
    elif refresh == "reorder":
        bridge.on_state(dict(state, subscriptions=[backup, primary],
                             sources=["backup", "primary", "manual"]))
    elif refresh == "replacement":
        bridge.on_state(dict(state, subscriptions=[primary, {"name": "new"}],
                             sources=["primary", "new", "manual"], servers=state["servers"][:1]))
    elif refresh == "hidden":
        bridge.on_state(dict(state, subscriptions=[primary], sources=["primary", "manual"],
                             servers=state["servers"][:1], hidden_subscriptions=[backup]))
    elif refresh == "third":
        bridge.on_state(dict(state, subscriptions=[primary, backup, {"name": "third"}],
                             sources=["primary", "backup", "third", "manual"]))
    else:
        raise ValueError(refresh)


@pytest.mark.parametrize("method", ["mouse", "keyboard"])
@pytest.mark.parametrize("refresh", ["details", "reorder", "replacement", "hidden"])
def test_subscription_popup_refresh_during_choice(
    dashboard, qapp, method, refresh, record_property
):
    """A pending choice in the open list must never activate a different source."""
    window, state = _two_catalogs(dashboard)
    pane, bridge = window.sidebar, window.bridge
    picker = pane.source_picker
    pane.search.edit.setText("NL")
    window.activateWindow()
    picker.setFocus()
    qapp.processEvents()
    assert picker.currentData() == "sub:primary"
    activated = []
    picker.activated.connect(lambda row: activated.append(picker.itemData(row)))

    def record_choice(name):
        record_property(name, json.dumps({
            "activated": activated,
            "visible": picker.view().isVisible(),
            "source": picker.currentData(),
            "search": pane.search.edit.text(),
            "row": pane.sources.currentRow(),
            "index": picker.currentIndex(),
            "filter": pane.filter.currentIndex(),
        }))

    button = Qt.MouseButton.LeftButton
    QTest.mouseMove(picker, picker.rect().center())
    try:
        picker.showPopup()
        qapp.processEvents()
        view = picker.view()
        popup = view.window()
        assert QTest.qWaitForWindowExposed(popup.windowHandle())
        assert qapp.activePopupWidget() == popup and view.isVisible()
        viewport = view.viewport()
        target = view.model().index(1, 0)
        assert target.data(Qt.ItemDataRole.UserRole) == "sub:backup"
        if method == "mouse":
            point = view.visualRect(target).center()
            QTest.mouseMove(viewport, view.visualRect(view.model().index(0, 0)).center())
            QTest.mouseMove(viewport, point)
            qapp.processEvents()
            assert view.indexAt(point) == target
            QTest.mousePress(viewport, button, pos=point, delay=qapp.doubleClickInterval() + 50)
        else:
            QTest.keyClick(view, Qt.Key.Key_Down)
            assert view.currentIndex() == target
        assert popup.isVisible() and not activated

        _refresh_catalogs(bridge, state, refresh)
        qapp.processEvents()
        assert picker.currentData() == "sub:primary" and not activated
        assert pane.search.edit.text() == "NL"
        if refresh == "details":
            assert popup.isVisible()
        if popup.isVisible():
            if method == "mouse":
                QTest.mouseRelease(viewport, button, pos=point)
            else:
                QTest.keyClick(view, Qt.Key.Key_Return)
            qapp.processEvents()
        record_choice("popup_choice")
        if refresh == "details":
            assert activated == ["sub:backup"] and not popup.isVisible()
        elif refresh == "reorder":
            # A rebuilt list may cancel the pending choice or preserve it by id.
            assert activated in ([], ["sub:backup"])
        else:
            assert not activated
            assert picker.findData("sub:backup") == -1
        assert picker.currentData() == ("sub:backup" if activated else "sub:primary")
        assert pane.sources.currentRow() == picker.currentIndex()
        assert pane.search.edit.text() == ("" if activated else "NL")
        assert pane.filter.currentIndex() == 1
    finally:
        picker.hidePopup()
        qapp.processEvents()

    if activated:
        return

    # A cancelled gesture must leave the refreshed catalog usable. Restore the
    # hidden source before making a new choice, just as a later snapshot would.
    if refresh == "hidden":
        bridge.on_state(state)
        qapp.processEvents()
    source = "sub:new" if refresh == "replacement" else "sub:backup"
    row = picker.findData(source)
    assert row in (0, 1) and row != picker.currentIndex()
    assert not activated and picker.currentData() == "sub:primary"
    assert pane.search.edit.text() == "NL"
    if method == "mouse":
        _click_subscription(picker, qapp, source=source)
    else:
        picker.setFocus()
        try:
            picker.showPopup()
            qapp.processEvents()
            view = picker.view()
            assert qapp.activePopupWidget() == view.window()
            assert view.currentIndex().row() == picker.currentIndex()
            QTest.keyClick(view, Qt.Key.Key_Up if row == 0 else Qt.Key.Key_Down)
            assert view.currentIndex().data(Qt.ItemDataRole.UserRole) == source
            QTest.keyClick(view, Qt.Key.Key_Return)
            qapp.processEvents()
            assert not view.isVisible()
        finally:
            picker.hidePopup()
            qapp.processEvents()
    record_choice("popup_retry")
    assert activated == [source] and picker.currentData() == source
    assert pane.sources.currentRow() == picker.currentIndex() == row
    assert not pane.search.edit.text() and pane.filter.currentIndex() == 1


@pytest.mark.parametrize("method", ["mouse", "keyboard"])
@pytest.mark.parametrize("refresh", [
    "details", "reorder", "replacement", "hidden", "third", "manual",
])
def test_other_subscription_refresh_during_press(dashboard, qapp, method, refresh):
    """A refresh between press and release must not redirect a subscription choice."""
    window, state = _two_catalogs(dashboard)
    pane, bridge = window.sidebar, window.bridge
    picker, switch = pane.source_picker, pane.other_subscription
    pane.search.edit.setText("NL")
    window.activateWindow()
    switch.setFocus()
    qapp.processEvents()
    assert switch.isVisible() and switch.source_id == "sub:backup"
    assert picker.currentData() == "sub:primary"
    # clicked carries only the checked flag. The selection handler has already
    # updated the button to point back to the other subscription by this time.
    clicks = []
    selections = []
    switch.clicked.connect(clicks.append)
    pane.sources.currentRowChanged.connect(lambda index: selections.append(picker.itemData(index)))
    if method == "mouse":
        QTest.mousePress(switch, Qt.MouseButton.LeftButton)
    else:
        QTest.keyPress(switch, Qt.Key.Key_Space)
    assert switch.isDown()

    if refresh == "manual":
        _select_catalog(pane, "sub:manual")
    else:
        _refresh_catalogs(bridge, state, refresh)
    qapp.processEvents()
    selected = "sub:manual" if refresh == "manual" else "sub:primary"
    assert picker.currentData() == selected
    assert not clicks
    assert selections == (["sub:manual"] if refresh == "manual" else [])
    same_target = refresh in ("details", "reorder")
    assert switch.isDown() == same_target
    if same_target:
        assert switch.source_id == "sub:backup"
    if method == "mouse":
        QTest.mouseRelease(switch, Qt.MouseButton.LeftButton)
    else:
        QTest.keyRelease(switch, Qt.Key.Key_Space)
    qapp.processEvents()
    assert not switch.isDown() and not picker.view().isVisible()
    assert pane.filter.currentIndex() == 1
    if same_target:
        assert len(clicks) == 1 and selections == ["sub:backup"]
        assert picker.currentData() == "sub:backup" and not pane.search.edit.text()
        assert switch.source_id == "sub:primary"
    else:
        assert not clicks and picker.currentData() == selected
        assert selections == (["sub:manual"] if refresh == "manual" else [])
        assert pane.search.edit.text() == ("" if refresh == "manual" else "NL")
        if refresh == "replacement":
            assert switch.isVisible() and switch.source_id == "sub:new"
            QTest.mouseClick(switch, Qt.MouseButton.LeftButton)
            assert len(clicks) == 1 and selections == ["sub:new"]
            assert picker.currentData() == "sub:new" and not pane.search.edit.text()
            assert switch.source_id == "sub:primary"
        else:
            assert switch.isHidden() and not switch.source_id
    assert pane.sources.currentRow() == picker.currentIndex()


def test_other_subscription_tracks_identity_across_refresh(dashboard, qapp):
    window, state = _two_catalogs(dashboard)
    pane, bridge = window.sidebar, window.bridge
    picker, switch = pane.source_picker, pane.other_subscription
    qapp.processEvents()
    QTest.mouseClick(switch, Qt.MouseButton.LeftButton)
    assert picker.currentData() == "sub:backup"
    # Reorder the subscriptions while keeping the separate manual source selectable.
    reordered = dict(state, subscriptions=state["subscriptions"][::-1],
                     sources=["backup", "primary", "manual"])
    bridge.on_state(reordered)
    qapp.processEvents()
    assert picker.currentData() == "sub:backup" and switch.text() == "2/2 · primary"
    pane.set_group("subscriptions")
    assert not switch.isVisible() and pane.sources.currentItem().text() == "backup"
    pane.set_group("countries")
    assert switch.isVisible() and picker.currentData() == "sub:backup"
    _select_catalog(pane, "sub:manual")
    assert not switch.isVisible() and picker.currentData() == "sub:manual"
    _select_catalog(pane, "sub:backup")
    assert switch.isVisible()
    bridge.on_state(dict(reordered, sources=["backup", "primary"]))
    qapp.processEvents()
    assert picker.findData("sub:manual") == -1
    assert picker.currentData() == "sub:backup" and switch.text() == "2/2 · primary"
    bridge.on_state(dict(state, subscriptions=state["subscriptions"][1:], sources=["backup"],
                         servers=state["servers"][1:], hidden_subscriptions=[{"name": "primary"}]))
    assert picker.currentData() == "sub:backup" and picker.findData("sub:primary") == -1
    assert switch.isHidden() and not switch.accessibleName() and not switch.toolTip()
    switch.click()
    assert picker.currentData() == "sub:backup"
    bridge.on_state(dict(state, subscriptions=[*state["subscriptions"], {"name": "third"}],
                         sources=["backup", "primary", "third"]))
    assert picker.findData("sub:third") >= 0 and not switch.isVisible()


def test_other_subscription_fits_and_keeps_literal_name(dashboard, qapp):
    window, state = _two_catalogs(dashboard)
    pane, bridge = window.sidebar, window.bridge
    switch = pane.other_subscription
    name = "FI & NL " + "длинное название " * 12
    bridge.on_state(dict(state, subscriptions=[state["subscriptions"][0], {"name": name}],
                         servers=state["servers"][:1], sources=["primary", name]))
    for width in (280, 200, 280):
        window.sidebar_width = width
        window._place()
        qapp.processEvents()
        assert switch.isVisible() and switch.geometry().right() < pane.width()
        assert switch.text().startswith("2/2 · FI && NL")
        assert switch.fontMetrics().horizontalAdvance(switch.text()) <= switch.width()
        assert name in switch.accessibleName() and name in switch.toolTip()
        assert switch.shortcut().isEmpty()
        assert pane.locations.height() > 0
    pane.set_compact(True)
    assert not switch.isVisible()
    pane.set_compact(False)
    qapp.processEvents()
    assert switch.isVisible()
    QTest.mouseClick(switch, Qt.MouseButton.LeftButton)
    assert pane.source_picker.currentData() == "sub:" + name
    assert switch.text() == "1/2 · primary"


def test_subscription_directory_distinguishes_mobile_only_from_hidden(dashboard):
    window, data = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group("subscriptions")
    mobile = dict(source="primary", sources=["primary", "backup"], fingerprint="1234abcd",
                  name="Белые списки", tag="proxy-pl-1234", status="member", alive=True)
    state = dict(data, sources=["primary", "backup", "manual"],
                 subscriptions=[{"name": "primary"}, {"name": "backup"}],
                 servers=[dict(data["servers"][0], source="primary")],
                 members=[], spares=[], mobile_servers=[mobile], mobile_lists=False)
    bridge.on_state(state)
    assert pane.source_title.text() == "Подписки (2)"
    assert [pane.sources.item(i).text() for i in range(2)] == ["primary", "backup"]
    pane.sources.setCurrentRow(1)
    assert pane.source_picker.currentData() == "sub:backup"
    assert "Мобильный интернет: 1" in pane.source_note.text()
    assert not pane._rows and not any(entry.choosable for entry in bridge.entries
                                      if entry.id == mobile["tag"])
    bridge.on_state(dict(state, sources=["primary"], subscriptions=[{"name": "primary"}],
                         hidden_subscriptions=[{"name": "backup"}]))
    assert pane.source_title.text() == "Подписки (1)"
    assert pane.source_picker.findData("sub:backup") == -1


def test_mobile_group_stays_separate_and_restores_subscription_filter(dashboard, monkeypatch):
    from vpn_ui.xgw.catalog import MOBILE

    window, data = dashboard
    pane, bridge = window.sidebar, window.bridge
    pane.set_group("subscriptions")
    mobile = dict(source="A", sources=["A", "B"], name="БЕЛ. списки", fingerprint="1234abcd",
                  status="member", tag="proxy-xx-1234", alive=True, endpoint_country="PL")
    state = dict(data, mobile_servers=[mobile], mobile_lists=False)
    bridge.on_state(state)
    normal = pane.source_picker.currentText()
    assert pane.source_picker.findData(MOBILE) >= 0
    pane.sources.setCurrentRow(pane.source_picker.findData(MOBILE))
    assert pane.filter.currentIndex() == 0 and len(pane._rows) == 1
    assert not window.map.markers and not pane.mobile_toggle.isHidden()
    assert not pane.choose.isEnabled()
    calls = []
    monkeypatch.setattr(bridge, "send", lambda name, body: calls.append((name, body)))
    box = QtWidgets.QMessageBox
    monkeypatch.setattr(box, "question", lambda *args: box.StandardButton.Cancel)
    pane.mobile_toggle.click()
    assert not calls
    monkeypatch.setattr(box, "question", lambda *args: box.StandardButton.Yes)
    pane.mobile_toggle.click()
    assert calls == [("mobile-lists", {"on": True, "confirmed": True})]
    bridge.on_state(dict(state, mobile_lists=True))
    assert window.map.markers == ["PL"]
    assert next(item for item in bridge.entries if item.source == MOBILE).choosable
    pane.mobile_toggle.click()
    assert calls[-1] == ("mobile-lists", {"on": False, "confirmed": False})
    bridge.on_state(state)
    pane.sources.setCurrentRow(pane.source_picker.findData("sub:main"))
    assert pane.filter.currentIndex() == 1 and pane.source_picker.currentText() == normal
    assert pane.mobile_toggle.isHidden() and mobile["tag"] not in pane._rows


@pytest.mark.parametrize("case", ["legacy_name", "legacy_alias", "legacy_selected", "retired",
                                  "mobile_pin", "mobile_main", "mobile_selected"])
def test_hidden_server_cannot_be_current(dashboard, case):
    from vpn_ui.xgw.catalog import MOBILE
    from vpn_ui.xgw.overview import overview

    window, data = dashboard
    bridge = window.bridge
    first = data["servers"][0]
    tag = first["tag"]
    row = dict(first, name="Старый сервер", endpoint_country="PL")
    state = dict(data, servers=[row], pin={"tag": tag, "until": None}, main=None)
    if case in ("legacy_name", "legacy_selected"):
        row["name"] = "Бел. списки"
        if case == "legacy_selected":
            state["pin"] = None
            row["selected"] = True
    elif case == "legacy_alias":
        state["servers"].append(dict(row, name="Белые списки", source="other", tag="proxy-pl-1234"))
    elif case == "retired":
        row["skip"] = "retained"
    else:
        state.update(servers=[], mobile_servers=[row], mobile_lists=False)
        if case != "mobile_pin":
            state["pin"] = None
            state["main"] = {"tag": tag} if case == "mobile_main" else None
            row["selected"] = True

    bridge.on_state(state)
    assert not bridge.active_id and bridge.connection.server_id == "auto"
    assert bridge.map_country() == "" and window.map.focus_code == ""
    assert overview(state, False).server == "Автовыбор XGW"
    assert not any(entry.id == tag for entry in bridge.entries)
    if case.startswith("mobile_"):
        bridge.on_state(dict(state, mobile_lists=True))
        assert bridge.map_country() == "PL" and window.map.focus_code == "PL"
        if case != "mobile_selected":
            assert bridge.active_id == tag and bridge.recent[0] == (MOBILE, tag)
            assert overview(bridge.state, False).server == row["name"]
        bridge.on_state(state)
        assert not bridge.active_id and not bridge.map_country()
        assert window.map.focus_code == ""
        assert not any(entry.id == tag for entry in bridge.entries)

    bridge.on_state(data)
    assert bridge.active_id == tag and window.map.focus_code == "NL"
    assert bridge.recent[0] == ("sub:main", tag)


def test_header_click_sorts_speed_and_keeps_selection(dashboard):
    window, data = dashboard
    pane = window.sidebar
    pane.set_group("subscriptions")
    QtWidgets.QApplication.processEvents()
    tree = pane.servers
    header = tree.header()
    assert pane.filter.tabData(pane.filter.currentIndex()) == "responding"
    assert "proxy-de-b2b2" in pane._rows
    assert len(pane._rows) < sum(row["source"] == "main" for row in data["servers"])
    pane.filter.setCurrentIndex(0)
    # The main subscription includes a measured spare between the two live servers.
    active, spare, selected = "proxy-nl-a1a1", "spare-pl-f6f6", "proxy-de-b2b2"
    source = [row for row in data["servers"] if row["source"] == "main"]
    measured = {row["tag"]: row["speed_mbps"] for row in source
                if row.get("speed_mbps") is not None}
    assert measured == {active: 87.3, spare: 63.4, selected: 41.0}
    assert header.isVisible() and tree.topLevelItemCount() == len(source)
    unknown = set(pane._rows) - measured.keys()
    assert unknown
    tree.setCurrentItem(pane._rows[selected])

    def check_order(expected):
        order = [tree.topLevelItem(i).data(0, Qt.ItemDataRole.UserRole)
                 for i in range(tree.topLevelItemCount())]
        assert order[:len(expected)] == expected
        assert sorted(order[len(expected):]) == sorted(unknown)
        assert pane.current_entry().id == selected
        assert window.bridge.active_id == active

    for expected in ([active, spare, selected], [selected, spare, active]):
        x = header.sectionViewportPosition(1) + header.sectionSize(1) // 2
        point = QtCore.QPoint(x, header.viewport().height() // 2)
        assert header.logicalIndexAt(point) == 1
        QTest.mouseClick(header.viewport(), Qt.MouseButton.LeftButton, pos=point)
        check_order(expected)
        window.bridge.on_state(data)
        check_order(expected)

    # A new measurement moves the highlighted row, without another header click.
    updated = [
        {**row, "speed_mbps": 100.0} if row.get("tag") == selected else row
        for row in data["servers"]
    ]
    window.bridge.on_state({**data, "servers": updated})
    check_order([spare, active, selected])


def test_enter_expands_country_and_opens_server_details(dashboard):
    window, data = dashboard
    pane = window.sidebar
    tree = pane.locations
    group = tree.groups["DE"]
    group.setExpanded(False)
    tree.setCurrentItem(group)
    tree.setFocus()
    QTest.keyClick(tree, Qt.Key.Key_Return)
    assert group.isExpanded() and not pane.info.isVisible()
    row = tree.rows[data["servers"][1]["tag"]]
    tree.setCurrentItem(row)
    tree.scrollToItem(row)
    QtWidgets.QApplication.processEvents()
    QTest.keyClick(tree, Qt.Key.Key_Enter)
    assert pane.info.isVisible() and pane.info.title.text() == pane.current_entry().name
    assert window.bridge.active_id == data["pin"]["tag"]


def test_compact_map_opens_other_country_without_switching(dashboard):
    window, data = dashboard
    window.resize(720, 800)
    QtWidgets.QApplication.processEvents()
    pane = window.sidebar
    assert pane.compact
    window.map.set_focus("NL", animate=False)
    spot = window.map.map_to_widget("DE").toPoint()
    assert window.childAt(window.map.mapTo(window, spot)) is window.map
    QTest.mouseClick(window.map, Qt.MouseButton.LeftButton, pos=spot)
    assert not pane.compact and pane.group == "countries"
    group = pane.locations.groups["DE"]
    assert group.isExpanded() and pane.locations.currentItem() is group
    assert not pane.choose.isEnabled()
    assert window.map.focus_code == "NL" and window.bridge.active_id == data["pin"]["tag"]


def open_pool(window, data, monkeypatch):
    bridge, pane = window.bridge, window.sidebar
    requests = []

    def fetch(kind, path, done):
        assert (kind, path) == ("pool", "/api/pool")
        if requests:
            return False
        requests.append(done)
        return True

    monkeypatch.setattr(bridge.client, "fetch", fetch)
    bridge.on_state({**data, "free_pool": {"mode": "observe", "summary": {"region": "EU"}}})
    pane.set_group("subscriptions")
    pool_row = next(row for row in range(pane.sources.count())
                    if pane.sources.item(row).data(Qt.ItemDataRole.UserRole) == POOL)
    pane.sources.setCurrentRow(pool_row)
    pane.search.edit.setText("учебный")
    return requests


def pool_catalog(mode, region, identifier):
    return {"mode": mode, "region": region, "servers": [
        {"id": identifier, "source": "mahdibland", "name": f"учебный {identifier}"},
    ]}


@pytest.mark.parametrize(("mode", "region"), [("observe", "US"), ("on", "EU")])
def test_pool_sidebar_discards_previous_selection(dashboard, monkeypatch, mode, region):
    window, data = dashboard
    bridge, pane = window.bridge, window.sidebar
    requests = open_pool(window, data, monkeypatch)
    pane.filter.setCurrentIndex(0)
    requests.pop()(pool_catalog("observe", "EU", "before"), "")
    assert pane.servers.topLevelItemCount() == 1
    bridge.pool_at -= 31
    bridge.fetch_pool()
    bridge.on_state({**data, "free_pool": {"mode": mode, "summary": {"region": region}}})
    assert pane.servers.topLevelItemCount() == 0
    bridge.fetch_pool()
    assert len(requests) == 1
    requests.pop()(pool_catalog("observe", "EU", "late"), "")
    assert bridge.pool is None
    bridge.fetch_pool()
    requests.pop()(pool_catalog(mode, region, "after"), "")
    assert pane.servers.topLevelItemCount() == 1 and "pool:after" in pane._rows
    assert pane.search.edit.text() == "учебный"


@pytest.mark.parametrize("failure", ["http", "mismatch"])
def test_pool_sidebar_keeps_read_warning_until_success(dashboard, monkeypatch, failure):
    window, data = dashboard
    bridge, pane = window.bridge, window.sidebar
    requests = open_pool(window, data, monkeypatch)
    pane.filter.setCurrentIndex(0)
    requests.pop()(pool_catalog("observe", "EU", "before"), "")
    bridge.on_state({**data, "free_pool": {"mode": "observe", "summary": {
        "region": "EU", "computed_at": 10,
    }}})
    bridge.fetch_pool()
    assert len(requests) == 1
    respond = requests.pop()
    if failure == "http":
        respond(None, "Список недоступен")
        notice = "Список недоступен"
    else:
        respond(pool_catalog("observe", "US", "elsewhere"), "")
        notice = "Список серверов не соответствует текущей сводке."
    assert "pool:before" in pane._rows and not pane.empty.isHidden()
    assert bridge.pool_error == notice
    expected = f"{notice} Показан последний полученный список."
    assert pane.empty.text() == expected
    bridge.pool_at -= 31
    bridge.fetch_pool()
    bridge.render()
    assert not pane.empty.isHidden() and pane.empty.text() == expected
    requests.pop()(pool_catalog("observe", "EU", "after"), "")
    assert "pool:after" in pane._rows and not bridge.pool_error
    assert pane.empty.isHidden()
    bridge.on_state(data)
    bridge.fetch_pool()
    assert not pane._rows and not requests


def test_pool_sidebar_defaults_to_fresh_replies(dashboard, monkeypatch):
    window, data = dashboard
    bridge, pane = window.bridge, window.sidebar
    requests = open_pool(window, data, monkeypatch)
    pane.search.edit.clear()
    now = data["now"]
    fresh = {"source": "mahdibland", "country": "DE", "checked_at": now - 60,
             "verdict": "OK", "why": "", "delay_ms": 125}
    rows = [
        dict(fresh, id="alpha", name="Альфа"),
        dict(fresh, id="fast", name="Быстрый", delay_ms=42, verdict="SLOW",
             why="выход вне выбранных регионов"),
        dict(fresh, id="old", name="Старый", delay_ms=20, checked_at=now - 4 * 3600,
             why="ждёт новой проверки"),
        dict(fresh, id="failed", name="Отказ", verdict="TIMEOUT", why="не прошёл проверку"),
        dict(fresh, id="pending", name="В очереди", verdict="", checked_at=None,
             delay_ms=None, why="ещё не проверялся"),
    ]
    response = {"mode": "observe", "region": "EU", "servers": rows}
    requests.pop()(response, "")
    assert pane.filter.tabData(pane.filter.currentIndex()) == "responding"
    assert pane.servers.headerItem().text(2) == "Задержка"
    assert [pane.servers.topLevelItem(i).text(2) for i in range(2)] == ["42 мс", "125 мс"]
    assert set(pane._rows) == {"pool:alpha", "pool:fast"}
    pane.servers.setCurrentItem(pane._rows["pool:fast"])
    assert not pane.choose.isEnabled()
    pane.filter.setCurrentIndex(1)
    assert set(pane._rows) == {"pool:alpha"}
    pane.filter.setCurrentIndex(0)
    assert pane.servers.topLevelItemCount() == len(rows)
    assert pane._rows["pool:old"].text(2) == "—"
    pane.filter.setCurrentIndex(pane._responding_tab)
    bridge.on_state({**bridge.state, "now": now + 4 * 3600})
    assert not pane._rows and "Свежих замеров" in pane.empty.text()
    pane.sources.setCurrentRow(0)
    assert pane.filter.tabData(pane.filter.currentIndex()) == "responding"
    assert pane.servers.headerItem().text(2) == "Рейтинг"


def test_minimize_discards_wan_samples_until_two_fresh_readings(dashboard):
    window, data = dashboard
    wan = window.details.wan

    def observe(step):
        sample = {"device": "wan0", "ifindex": 2, "time_ns": (1 + 3 * step) * 10**9,
                  "rx": step * 375000, "tx": 0}
        window.bridge.on_state({**data, "wan_sample": sample})

    observe(0)
    observe(1)
    assert wan.isVisible() and list(wan.graph._down) == [1_000_000]
    window.showMinimized()
    QtWidgets.QApplication.processEvents()
    assert window.isMinimized() and not window.bridge.client.visible
    assert not wan.graph._times
    observe(2)
    assert not wan.graph._times
    window.showNormal()
    QtWidgets.QApplication.processEvents()
    assert window.bridge.client.visible
    observe(3)
    assert wan.isHidden() and not wan.graph._times
    observe(4)
    assert wan.isVisible() and list(wan.graph._down) == [1_000_000]
    assert list(wan.graph._up) == [0]


def test_gateway_action_confirmation_waits_for_current_snapshot(action_bridge, monkeypatch):
    bridge, data = action_bridge
    sent = []

    def submit(name, body, *, key):
        sent.append((name, body, key))
        return True

    monkeypatch.setattr(bridge.client, "act", submit)
    bridge.send("power", {"on": False})
    bridge.on_action("power", True, "Принято")
    assert sent == [("power", {"on": False}, "power")]
    confirmed = {**data, "capture": {**data["capture"], "mode": "off"}}
    bridge.on_state({**confirmed, "updated": data["now"] - model.STALE_S - 1})
    assert "power" in bridge.waiting
    assert bridge.message == "Команда принята; ожидаю состояние шлюза."

    bridge.on_state(confirmed)
    assert not bridge.waiting and not bridge.targets
    assert bridge.message == "Изменение подтверждено состоянием шлюза."


@pytest.mark.parametrize("action", ["unpin", "freepool/pin"], ids=["subscription", "freepool"])
def test_gateway_action_confirmation_requires_an_explicit_pin(action_bridge, monkeypatch, action):
    bridge, data = action_bridge
    monkeypatch.setattr(bridge.client, "act", lambda *args, **kwargs: True)
    if action == "unpin":
        before = data
        incomplete = {key: value for key, value in data.items() if key != "pin"}
        confirmed = {**data, "pin": None}
        body = {}
    else:
        before = {**data, "free_pool": {**data["free_pool"], "mode": "observe", "pin": "old"}}
        incomplete = {**before, "free_pool": {"mode": "observe"}}
        confirmed = {**before, "free_pool": {**before["free_pool"], "pin": ""}}
        body = {"id": ""}
    bridge.on_state(before)
    bridge.send(action, body)
    bridge.on_action(action, True, "Принято")
    bridge.on_state(incomplete)
    assert action in bridge.waiting
    assert bridge.message == "Команда принята; ожидаю состояние шлюза."

    bridge.on_state(confirmed)
    assert not bridge.waiting and not bridge.targets
    assert bridge.message == "Изменение подтверждено состоянием шлюза."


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


@pytest.mark.parametrize(("width", "theme"), [(566, "dark"), (620, "light"), (720, "dark"),
                                            (1002, "light")])
def test_section_help_is_in_tooltips_only(dashboard, width, theme):
    window, _data = dashboard
    window.resize(width, 650)
    window.apply_theme(theme)
    window.open_settings(animate=False)
    QtWidgets.QApplication.processEvents()
    drawer = window.drawer
    assert len(drawer._links) == 7
    assert not drawer.findChildren(QtWidgets.QLabel, "SettingsAbout")
    for button, (key, (title, _icon, hint)) in zip(
        drawer._links, SECTION_INFO.items(), strict=True
    ):
        assert button.accessibleName() == title
        assert button.toolTip() == button.accessibleDescription() == hint
        labels = button.findChildren(QtWidgets.QLabel)
        assert [label.text() for label in labels if label.text()] == [title]
        assert all(label.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
                   for label in labels)
        nav = window.tools.nav_buttons[key]
        assert hint in nav.toolTip() and nav.accessibleDescription() == hint
        if key in window.widgets._by_key:
            assert hint in window.widgets._by_key[key].toolTip()
    for key, nav in window.sidebar.nav.items():
        assert nav.toolTip() and nav.toolTip() in window.sidebar.compact_nav[key].toolTip()
    folder = os.environ.get("XGW_DASHBOARD_SCREENSHOTS")
    if folder:
        assert window.grab().save(str(Path(folder) / f"tooltip-layout-{width}-{theme}.png"))

    button = drawer._links[0]
    point = button.rect().center()
    event = QtGui.QHelpEvent(QtCore.QEvent.Type.ToolTip, point, button.mapToGlobal(point))
    try:
        QtWidgets.QApplication.sendEvent(button, event)
        assert QtWidgets.QToolTip.text() == button.toolTip()
        assert not window.tools.isVisible()
    finally:
        QtWidgets.QToolTip.hideText()
    QTest.mouseClick(button, Qt.MouseButton.LeftButton, pos=point)
    assert window.tools.key == "subscriptions"
    assert window.tools.header_title.toolTip() == button.toolTip()
    assert not window.tools.findChildren(QtWidgets.QLabel, "ToolsSubtitle")


@pytest.mark.parametrize("surface", ["home", "settings", "section"])
def test_f1_shows_focused_control_help(dashboard, surface):
    window, _data = dashboard
    keyboard_tip = window.findChild(QtWidgets.QLabel, "KeyboardTooltip")
    tip = keyboard_tip if keyboard_tip is not None else QtWidgets.QToolTip
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    if surface == "settings":
        window.resize(720, 480)
        window.apply_theme("light")
        window.open_settings(animate=False)
        widget = window.drawer._links[0]
    elif surface == "section":
        window.open_section("diagnostics")
        widget = window.tools.nav_buttons["diagnostics"]
    else:
        widget = window.widgets.settings_button
    widget.setFocus(Qt.FocusReason.TabFocusReason)
    assert widget.toolTip() and window.focusWidget() is widget
    try:
        QTest.keyClick(widget, Qt.Key.Key_F1)
        assert tip.isVisible()
        assert tip.text() == widget.toolTip()
        if keyboard_tip is not None:
            assert window.rect().contains(keyboard_tip.geometry())
        assert window.focusWidget() is widget

        QTest.keyClick(widget, Qt.Key.Key_Escape)
        assert not tip.isVisible()
        assert window.focusWidget() is widget
        assert window.backdrop.isVisible() == (surface == "settings")
        assert window.tools.isVisible() == (surface == "section")
        if surface != "home":
            QTest.keyClick(widget, Qt.Key.Key_Escape)
            assert not window.backdrop.isVisible() and not window.tools.isVisible()
    finally:
        if keyboard_tip is not None:
            keyboard_tip.hide()
        else:
            QtWidgets.QToolTip.hideText()


@pytest.mark.parametrize(("width", "key", "modifier"), [
    (720, Qt.Key.Key_Return, Qt.KeyboardModifier.NoModifier),
    (1180, Qt.Key.Key_C, Qt.KeyboardModifier.ControlModifier),
    (1180, Qt.Key.Key_Enter, Qt.KeyboardModifier.KeypadModifier),
    (720, Qt.Key.Key_Space, Qt.KeyboardModifier.NoModifier),
])
def test_gateway_metric_can_copy_from_keyboard(dashboard, width, key, modifier):
    window, _data = dashboard
    metric = window.details.speed
    tip = window.findChild(QtWidgets.QLabel, "KeyboardTooltip")
    clipboard = QtGui.QGuiApplication.clipboard()
    previous = clipboard.text()
    window.resize(width, 800)
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    assert metric.focusPolicy() & Qt.FocusPolicy.TabFocus
    metric.setFocus(Qt.FocusReason.TabFocusReason)
    try:
        value = metric.value.text()
        assert value != "—" and window.focusWidget() is metric
        assert metric.accessibleName() == "Последний замер"
        assert metric.toolTip().startswith(f"{metric.caption.text()}: {value}")
        assert metric.accessibleDescription().startswith(value)
        QTest.keyClick(metric, Qt.Key.Key_F1)
        assert tip.isVisible() and tip.text() == metric.toolTip()
        QTest.keyClick(metric, Qt.Key.Key_Escape)
        assert not tip.isVisible()

        clipboard.setText("до копирования")
        QTest.keyClick(metric, key, modifier)
        assert clipboard.text() == value and window.focusWidget() is metric
    finally:
        tip.hide()
        QtWidgets.QToolTip.hideText()
        clipboard.setText(previous)


def test_gateway_metric_keeps_mouse_copy_and_skips_unavailable_values(dashboard):
    window, data = dashboard
    window.bridge.on_state({**data, "capture": {**data["capture"], "fail_mode": "closed"}})
    policy = window.details.policy
    metric = window.details.core
    clipboard = QtGui.QGuiApplication.clipboard()
    previous = clipboard.text()
    try:
        assert "При отказе шлюз закрывает доступ в интернет." in policy.toolTip()
        clipboard.setText("до копирования")
        policy.setFocus()
        QTest.keyClick(policy, Qt.Key.Key_Return)
        assert clipboard.text() == "Закрывать доступ"
        QTest.mouseClick(metric, Qt.MouseButton.LeftButton)
        assert clipboard.text() == "xray"

        window.bridge.on_link(client.LINK_OFFLINE, "")
        assert metric.value.text() == "—" and "скопировать" not in metric.toolTip()
        QTest.keyClick(metric, Qt.Key.Key_Return)
        QTest.mouseClick(metric, Qt.MouseButton.LeftButton)
        assert clipboard.text() == "xray"
    finally:
        QtWidgets.QToolTip.hideText()
        clipboard.setText(previous)


@pytest.mark.parametrize("change", ["window-resize", "window-deactivate", "tooltip-text"])
def test_f1_closes_help_when_geometry_or_content_changes(dashboard, change):
    window, _data = dashboard
    metric = window.details.speed
    tip = window.findChild(QtWidgets.QLabel, "KeyboardTooltip")
    window.resize(1180, 800)
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    metric.setFocus(Qt.FocusReason.TabFocusReason)
    assert window.focusWidget() is metric

    QTest.keyClick(metric, Qt.Key.Key_F1)
    assert tip.isVisible() and tip.text() == metric.toolTip()
    old_text = metric.toolTip()
    if change == "window-resize":
        window.resize(720, 600)
    elif change == "window-deactivate":
        event = QtCore.QEvent(QtCore.QEvent.Type.WindowDeactivate)
        QtWidgets.QApplication.sendEvent(window, event)
    else:
        metric.setToolTip(old_text)
        assert tip.isVisible()
        metric.set_value("42 Мбит/с")
        assert metric.toolTip() != old_text

    assert not tip.isVisible()
    if change == "window-deactivate":
        window.activateWindow()
        QtWidgets.QApplication.processEvents()
        metric.setFocus(Qt.FocusReason.TabFocusReason)
    assert window.focusWidget() is metric
    QTest.keyClick(metric, Qt.Key.Key_F1)
    assert tip.isVisible() and tip.text() == metric.toolTip()
    assert window.rect().contains(tip.geometry())
    QTest.keyClick(metric, Qt.Key.Key_Escape)
    assert not tip.isVisible()


@pytest.mark.parametrize("fully_clipped", [False, True], ids=["scroll", "clipped"])
def test_f1_respects_settings_scroll_visibility(dashboard, fully_clipped):
    window, _data = dashboard
    window.resize(window.minimumSize())
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    window.open_settings(animate=False)
    scroll = window.drawer.scroll_area
    viewport = scroll.viewport()
    scroll.widget().setMinimumHeight(2 * viewport.height())
    QtWidgets.QApplication.processEvents()
    widget = window.drawer._links[0]
    tip = window.findChild(QtWidgets.QLabel, "KeyboardTooltip")
    widget.setFocus(Qt.FocusReason.TabFocusReason)
    bar = scroll.verticalScrollBar()
    bar.setValue(bar.minimum())
    assert window.focusWidget() is widget and not widget.visibleRegion().isEmpty()

    before_y = widget.mapTo(viewport, widget.rect().topLeft()).y()
    if not fully_clipped:
        QTest.keyClick(widget, Qt.Key.Key_F1)
        assert tip.isVisible()
    distance = before_y + widget.height() if fully_clipped else 12
    assert bar.maximum() >= bar.minimum() + distance
    bar.setValue(bar.minimum() + distance)
    assert widget.mapTo(viewport, widget.rect().topLeft()).y() == before_y - distance
    assert window.focusWidget() is widget
    assert widget.visibleRegion().isEmpty() == fully_clipped
    if fully_clipped:
        QTest.keyClick(widget, Qt.Key.Key_F1)
    assert not tip.isVisible()

    bar.setValue(bar.minimum())
    QTest.keyClick(widget, Qt.Key.Key_F1)
    assert tip.isVisible() and tip.text() == widget.toolTip()
    assert window.rect().contains(tip.geometry()) and window.focusWidget() is widget
    QTest.keyClick(widget, Qt.Key.Key_Escape)
    assert not tip.isVisible() and window.drawer.isVisible()


def test_f1_leaves_a_control_without_help_alone(dashboard):
    window, _data = dashboard
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    button = window.widgets.settings_button
    button.setToolTip("")
    button.setFocus(Qt.FocusReason.TabFocusReason)
    QTest.keyClick(button, Qt.Key.Key_F1)
    assert window.focusWidget() is button
    assert not window._keyboard_tooltip.isVisible()
    assert not window.backdrop.isVisible() and not window.tools.isVisible()


def test_f1_tooltip_closes_when_focus_moves(dashboard):
    window, _data = dashboard
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    window.open_section("diagnostics")
    widget = window.tools.nav_buttons["diagnostics"]
    QTest.keyClick(widget, Qt.Key.Key_F1)
    assert window._keyboard_tooltip.isVisible()

    QTest.keyClick(widget, Qt.Key.Key_Tab)
    focused = window.focusWidget()
    assert focused is not None and focused is not widget and window.tools.isAncestorOf(focused)
    assert not window._keyboard_tooltip.isVisible()


@pytest.mark.parametrize("target", ["same", "other", "empty"])
def test_f1_tooltip_yields_to_mouse_help(dashboard, target):
    window, _data = dashboard
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    focused = window.widgets.settings_button
    hovered = focused if target == "same" else window.widgets._by_key["diagnostics"]
    if target == "empty":
        hovered.setToolTip("")
    tip = window.findChild(QtWidgets.QLabel, "KeyboardTooltip")
    focused.setFocus(Qt.FocusReason.TabFocusReason)
    QTest.keyClick(focused, Qt.Key.Key_F1)
    assert tip.isVisible() and window.focusWidget() is focused

    point = hovered.rect().center()
    event = QtGui.QHelpEvent(QtCore.QEvent.Type.ToolTip, point, hovered.mapToGlobal(point))
    try:
        QtWidgets.QApplication.sendEvent(hovered, event)
        assert window.focusWidget() is focused
        if target == "empty":
            assert tip.isVisible()
        else:
            assert QtWidgets.QToolTip.text() == hovered.toolTip()
            assert not tip.isVisible()
            QTest.keyClick(focused, Qt.Key.Key_F1)
            assert tip.isVisible() and tip.text() == focused.toolTip()
        QTest.keyClick(focused, Qt.Key.Key_Escape)
        assert not tip.isVisible()
    finally:
        QtWidgets.QToolTip.hideText()


def _check_tab_cycle(window, scope, start, expected, viewport=None):
    for key, modifiers in (
        (Qt.Key.Key_Tab, Qt.KeyboardModifier.NoModifier),
        (Qt.Key.Key_Backtab, Qt.KeyboardModifier.ShiftModifier),
    ):
        seen = set()
        for _ in range(40):
            QTest.keyClick(window.focusWidget(), key, modifiers)
            focused = window.focusWidget()
            assert focused is not None and scope.isAncestorOf(focused)
            if viewport is not None and viewport.isAncestorOf(focused):
                assert viewport.rect().contains(focused.mapTo(viewport, focused.rect().center()))
            if focused is start:
                break
            seen.add(focused)
        else:
            pytest.fail("Tab did not cycle back to its starting control")
        assert expected <= seen


@pytest.mark.parametrize("width", [720, 1002])
def test_tools_keep_tab_navigation_and_restore_the_opener(dashboard, width):
    window, _data = dashboard
    window.resize(width, 650)
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    opener = window.widgets._by_key["diagnostics"]
    opener.setFocus(Qt.FocusReason.TabFocusReason)
    QTest.keyClick(opener, Qt.Key.Key_Space)

    tools = window.tools
    selected = tools.nav_buttons["diagnostics"]
    assert tools.isVisible()
    assert window.focusWidget() is selected
    _check_tab_cycle(window, tools, selected, {tools.back_button, tools.close_button})

    QTest.keyClick(selected, Qt.Key.Key_Escape)
    assert not tools.isVisible()
    assert window.focusWidget() is opener


@pytest.mark.parametrize(("width", "key", "unavailable", "destination"), [
    (1002, Qt.Key.Key_Home, None, "zapret2"),
    (720, Qt.Key.Key_End, None, "extra"),
    (720, Qt.Key.Key_Home, "disabled", "devices"),
    (1002, Qt.Key.Key_End, "hidden", "servers"),
], ids=["home", "end", "home-disabled", "end-hidden"])
def test_tools_home_and_end_move_focus_without_opening_a_section(
        dashboard, width, key, unavailable, destination):
    window, _data = dashboard
    window.resize(width, 650)
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    window.open_section("diagnostics")
    tools = window.tools
    selected = tools.nav_buttons["diagnostics"]
    target = tools.nav_buttons[destination]
    if unavailable == "disabled":
        tools.nav_buttons["zapret2"].setEnabled(False)
    elif unavailable == "hidden":
        tools.nav_buttons["extra"].hide()
    assert window.focusWidget() is selected

    QTest.keyClick(selected, key, Qt.KeyboardModifier.ControlModifier)
    assert window.focusWidget() is selected
    QTest.keyClick(selected, key)
    assert window.focusWidget() is target
    assert tools.key == "diagnostics" and selected.isChecked() and not target.isChecked()

    QTest.keyClick(target, Qt.Key.Key_Return)
    assert tools.key == destination and target.isChecked()


@pytest.mark.parametrize(("width", "start", "key", "unavailable", "destination"), [
    (1002, "diagnostics", Qt.Key.Key_Up, "hidden", "devices"),
    (720, "diagnostics", Qt.Key.Key_Down, "disabled", "servers"),
    (720, "zapret2", Qt.Key.Key_Up, None, "extra"),
    (1002, "extra", Qt.Key.Key_Down, None, "zapret2"),
], ids=["up-hidden", "down-disabled", "up-wrap", "down-wrap"])
def test_tools_arrows_move_focus_without_opening_a_section(
        dashboard, width, start, key, unavailable, destination):
    window, _data = dashboard
    window.resize(width, 650)
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    window.open_section(start)
    tools = window.tools
    selected = tools.nav_buttons[start]
    target = tools.nav_buttons[destination]
    if unavailable == "hidden":
        tools.nav_buttons["traffic"].hide()
    elif unavailable == "disabled":
        tools.nav_buttons["subscriptions"].setEnabled(False)
    assert window.focusWidget() is selected

    QTest.keyClick(selected, key)
    assert tools.key == start and selected.isChecked() and not target.isChecked()
    assert window.focusWidget() is target

    QTest.keyClick(target, Qt.Key.Key_Return)
    assert tools.key == destination and target.isChecked()


def test_tools_return_focus_to_settings_after_opening_from_drawer(dashboard):
    window, _data = dashboard
    window.activateWindow()
    window.open_settings(animate=False)
    button = window.drawer._links[0]
    button.setFocus(Qt.FocusReason.TabFocusReason)
    QTest.keyClick(button, Qt.Key.Key_Space)
    assert window.focusWidget() is window.tools.nav_buttons["subscriptions"]

    window.tools.close_button.click()
    assert not window.tools.isVisible()
    assert window.focusWidget() is window.widgets.settings_button


@pytest.mark.parametrize("width", [720, 1002])
def test_settings_keep_tab_navigation_and_restore_the_opener(dashboard, width):
    window, _data = dashboard
    window.resize(width, 480)
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    opener = window.widgets.settings_button
    opener.setFocus(Qt.FocusReason.TabFocusReason)
    QTest.keyClick(opener, Qt.Key.Key_Space)

    drawer = window.drawer
    assert window.backdrop.isVisible()
    assert window.focusWidget() is drawer.close_button
    _check_tab_cycle(window, drawer, drawer.close_button, {drawer.theme, *drawer._links},
                     viewport=drawer.scroll_area.viewport())

    QTest.keyClick(drawer.close_button, Qt.Key.Key_Escape)
    assert not window.backdrop.isVisible()
    assert window.focusWidget() is opener
    QTest.keyClick(opener, Qt.Key.Key_Tab)
    focused = window.focusWidget()
    assert focused is not None and not drawer.isAncestorOf(focused)


def test_settings_return_focus_to_the_same_control_in_tools(dashboard):
    window, _data = dashboard
    window.activateWindow()
    window.open_section("diagnostics")
    opener = window.tools.back_button
    opener.setFocus(Qt.FocusReason.TabFocusReason)
    window.open_settings(animate=False)
    assert window.focusWidget() is window.drawer.close_button

    QTest.keyClick(window.drawer.close_button, Qt.Key.Key_Space)
    assert not window.backdrop.isVisible() and window.tools.isVisible()
    assert window.focusWidget() is opener


@pytest.mark.parametrize(("surface", "key", "modifiers"), [
    ("home", Qt.Key.Key_Return, Qt.KeyboardModifier.NoModifier),
    ("settings", Qt.Key.Key_Enter, Qt.KeyboardModifier.KeypadModifier),
    ("section", Qt.Key.Key_Return, Qt.KeyboardModifier.NoModifier),
], ids=["home", "settings", "section"])
def test_navigation_buttons_activate_with_enter(dashboard, surface, key, modifiers):
    window, _data = dashboard
    window.resize(720 if surface == "section" else 1180, 800)
    window.activateWindow()
    QtWidgets.QApplication.processEvents()
    if surface == "settings":
        window.open_settings(animate=False)
        button = window.drawer._links[0]
    elif surface == "section":
        window.open_section("diagnostics")
        button = window.tools.nav_buttons["subscriptions"]
    else:
        button = window.widgets.settings_button
    button.setFocus(Qt.FocusReason.TabFocusReason)
    assert window.focusWidget() is button
    clicks = []
    button.clicked.connect(clicks.append)

    QTest.keyClick(button, key, modifiers | Qt.KeyboardModifier.ControlModifier)
    repeated = QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, key, modifiers, "", True)
    QtWidgets.QApplication.sendEvent(button, repeated)
    assert clicks == [] and window.focusWidget() is button

    QTest.keyClick(button, key, modifiers)
    assert len(clicks) == 1
    if surface == "home":
        assert window.drawer.isVisible() and window.focusWidget() is window.drawer.close_button
    else:
        assert not window.backdrop.isVisible() and window.tools.isVisible()
        assert window.tools.key == "subscriptions"
        assert window.focusWidget() is window.tools.nav_buttons["subscriptions"]


def test_setting_control_and_title_share_help(dashboard):
    from vpn_ui.views.settings_drawer_view import SettingsCard

    window, _data = dashboard
    toggle = QtWidgets.QCheckBox()
    card = SettingsCard("Параметр", "Что изменится при включении", toggle, window)
    assert card.toolTip() == card.title.toolTip() == toggle.toolTip()
    assert toggle.accessibleDescription() == "Что изменится при включении"
    assert card.findChildren(QtWidgets.QLabel) == [card.title]


@pytest.mark.parametrize("scenario", [
    "expand", "search", "countries", "shortcut", "disabled-opener", "outside",
])
def test_compact_server_pane_restores_focus(dashboard, qapp, scenario):
    window, _data = dashboard
    pane = window.sidebar
    window.resize(720, 650)
    window.activateWindow()
    qapp.processEvents()
    assert pane.compact
    outside = window.widgets.settings_button
    QTest.mouseMove(outside, outside.rect().center())
    opener = {
        "expand": pane.expand_button,
        "search": pane.compact_nav["search"],
        "countries": pane.compact_nav["countries"],
        "shortcut": outside,
        "disabled-opener": pane.compact_nav["search"],
        "outside": pane.compact_nav["search"],
    }[scenario]
    opener.setFocus()
    qapp.processEvents()
    assert qapp.focusWidget() is opener
    if scenario == "shortcut":
        QTest.keyClick(opener, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    else:
        QTest.keyClick(opener, Qt.Key.Key_Space)
    qapp.processEvents()

    assert not pane.compact
    interior = pane.tree if scenario == "countries" else pane.search.edit
    assert qapp.focusWidget() is interior
    receiver = interior
    expected = opener
    if scenario == "outside":
        outside.setFocus()
        qapp.processEvents()
        assert qapp.focusWidget() is outside
        receiver = expected = outside
    elif scenario == "disabled-opener":
        opener.setEnabled(False)
        expected = pane.expand_button
    QTest.keyClick(receiver, Qt.Key.Key_Escape)
    qapp.processEvents()

    assert pane.compact
    assert qapp.focusWidget() is expected
    assert expected.isVisible() and expected.isEnabled()


@pytest.mark.parametrize("entry_point", ["wide-shortcut", "compact-shortcut", "compact-button"])
def test_search_shortcut_reselects_current_query(dashboard, qapp, entry_point):
    window, _data = dashboard
    pane = window.sidebar
    search = pane.search.edit
    window.resize(980 if entry_point == "wide-shortcut" else 720, 650)
    window.activateWindow()
    qapp.processEvents()
    assert pane.compact == (entry_point != "wide-shortcut")
    search.setText("DE")
    outside = window.widgets.settings_button
    opener = pane.compact_nav["search"] if entry_point == "compact-button" else outside
    opener.setFocus()
    qapp.processEvents()
    assert qapp.focusWidget() is opener
    if entry_point == "compact-button":
        QTest.keyClick(opener, Qt.Key.Key_Space)
    else:
        QTest.keyClick(opener, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    qapp.processEvents()
    assert not pane.compact and qapp.focusWidget() is search

    search.setCursorPosition(len(search.text()))
    assert search.text() == "DE" and not search.hasSelectedText()
    QTest.keyClick(search, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    assert search.selectedText() == "DE"

    QTest.keyClicks(search, "NL")
    assert search.text() == "NL"
    assert set(pane.locations.groups) == {"NL"}


@pytest.mark.parametrize("scenario", ["wide", "compact", "outside"])
def test_search_escape_clears_only_focused_query(dashboard, qapp, scenario):
    window, _data = dashboard
    pane = window.sidebar
    search = pane.search.edit
    compact = scenario != "wide"
    window.resize(720 if compact else 980, 650)
    window.activateWindow()
    qapp.processEvents()
    assert pane.compact == compact

    opener = window.widgets.settings_button
    QTest.mouseMove(opener, opener.rect().center())
    opener.setFocus()
    QTest.keyClick(opener, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    qapp.processEvents()
    assert not pane.compact and qapp.focusWidget() is search

    unfiltered = set(pane.locations.groups)
    assert {"DE", "NL"} <= unfiltered
    QTest.keyClicks(search, "DE")
    assert search.text() == "DE"
    assert set(pane.locations.groups) == {"DE"}

    if scenario == "outside":
        opener.setFocus()
        assert qapp.focusWidget() is opener
        QTest.keyClick(opener, Qt.Key.Key_Escape)
        qapp.processEvents()
        assert pane.compact and qapp.focusWidget() is opener
        assert search.text() == "DE"
        return

    QTest.keyClick(search, Qt.Key.Key_Escape)
    qapp.processEvents()
    assert search.text() == ""
    assert not pane.compact and qapp.focusWidget() is search
    assert set(pane.locations.groups) == unfiltered

    if compact:
        QTest.keyClick(search, Qt.Key.Key_Escape)
        qapp.processEvents()
        assert pane.compact and qapp.focusWidget() is opener


@pytest.mark.parametrize(("width", "group", "query", "server_index"), [
    (980, "countries", "DE", 1),
    (720, "countries", "DE", 1),
    (980, "subscriptions", "DE", 1),
    (980, "recent", "NL", 0),
    (980, "countries", "no-matching-server", None),
    (980, "countries", "", None),
], ids=["countries", "compact", "subscriptions", "recent", "no-match", "empty"])
def test_search_down_focuses_first_result(dashboard, qapp, width, group, query, server_index):
    window, data = dashboard
    pane = window.sidebar
    search = pane.search.edit
    window.resize(width, 650)
    window.activateWindow()
    pane.set_group(group)
    qapp.processEvents()
    assert pane.compact == (width == 720)

    opener = window.widgets.settings_button
    QTest.mouseMove(opener, opener.rect().center())
    opener.setFocus()
    QTest.keyClick(opener, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    qapp.processEvents()
    assert not pane.compact and qapp.focusWidget() is search

    search.setText(query)
    tree = pane.tree
    assert bool(tree.topLevelItemCount()) == (query != "no-matching-server")
    previous = tree.currentItem()
    QTest.keyClick(search, Qt.Key.Key_Down, Qt.KeyboardModifier.ControlModifier)
    qapp.processEvents()
    assert qapp.focusWidget() is search and tree.currentItem() is previous

    QTest.keyClick(search, Qt.Key.Key_Down)
    qapp.processEvents()
    assert search.text() == query
    assert not pane.info.isVisible() and window.bridge.active_id == data["pin"]["tag"]
    if server_index is None:
        assert qapp.focusWidget() is search and tree.currentItem() is previous
    else:
        assert qapp.focusWidget() is tree
        assert pane.current_entry().id == data["servers"][server_index]["tag"]
        assert tree.viewport().rect().intersects(tree.visualItemRect(tree.currentItem()))


@pytest.mark.parametrize(("width", "group", "collapsed"), [
    (980, "countries", False),
    (720, "countries", False),
    (980, "countries", True),
    (980, "subscriptions", False),
    (980, "recent", False),
], ids=["countries", "compact", "collapsed", "subscriptions", "recent"])
def test_search_up_returns_focus_at_top_of_results(dashboard, qapp, width, group, collapsed):
    window, data = dashboard
    pane = window.sidebar
    search = pane.search.edit
    window.resize(width, 650)
    window.activateWindow()
    pane.set_group(group)
    qapp.processEvents()

    opener = window.widgets.settings_button
    QTest.mouseMove(opener, opener.rect().center())
    opener.setFocus()
    QTest.keyClick(opener, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    qapp.processEvents()
    assert not pane.compact and qapp.focusWidget() is search

    query = "NL" if group == "recent" else "DE"
    search.setText(query)
    tree = pane.tree
    first = tree.topLevelItem(0)
    assert first is not None
    if collapsed:
        first.setExpanded(False)
    QTest.keyClick(search, Qt.Key.Key_Down)
    qapp.processEvents()
    assert qapp.focusWidget() is tree

    if group == "countries" and not collapsed:
        assert tree.currentItem() is first.child(0)
        QTest.keyClick(tree, Qt.Key.Key_Up)
        assert qapp.focusWidget() is tree
    assert tree.currentItem() is first
    QTest.keyClick(tree, Qt.Key.Key_Up, Qt.KeyboardModifier.ControlModifier)
    assert qapp.focusWidget() is tree
    tree.setCurrentItem(first)

    QTest.keyClick(tree, Qt.Key.Key_Up)
    qapp.processEvents()
    assert qapp.focusWidget() is search
    assert search.text() == query and tree.currentItem() is first
    assert not pane.compact and not pane.info.isVisible()
    assert window.bridge.active_id == data["pin"]["tag"]
    QTest.keyClick(search, Qt.Key.Key_Down)
    qapp.processEvents()
    assert qapp.focusWidget() is tree and not pane.info.isVisible()


@pytest.mark.parametrize("group", ["countries", "subscriptions"])
def test_search_up_leaves_unfiltered_tree_navigation_unchanged(dashboard, qapp, group):
    window, _data = dashboard
    pane = window.sidebar
    window.resize(980, 650)
    window.activateWindow()
    pane.set_group(group)
    qapp.processEvents()
    assert pane.search.edit.text() == ""
    QTest.mouseMove(window.widgets.settings_button, window.widgets.settings_button.rect().center())
    tree = pane.tree
    first = tree.topLevelItem(0)
    assert first is not None
    tree.setCurrentItem(first)
    tree.setFocus()
    qapp.processEvents()

    QTest.keyClick(tree, Qt.Key.Key_Up)
    qapp.processEvents()
    assert qapp.focusWidget() is tree and tree.currentItem() is first
    assert not pane.info.isVisible()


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
