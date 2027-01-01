"""Ряды с одинаковой страной сохраняют идентичность при живом обновлении списка."""

import os
from dataclasses import replace

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["XGW_UI_QT"] = "PyQt6"
pytest.importorskip("PyQt6.QtWidgets")
pytest.importorskip("PyQt6.QtSvg")

from PyQt6.QtTest import QSignalSpy, QTest

from vpn_ui.qt import Qt, QtCore, QtWidgets, Signal
from vpn_ui.xgw.catalog import POOL, Entry, Source
from vpn_ui.xgw.sidebar import Sidebar


class Bridge(QtCore.QObject):
    gateway_changed = Signal()
    section_requested = Signal(str)
    can_select = True
    pool_error = ""

    def __init__(self):
        super().__init__()
        self.pool = {}
        self.state = {}
        self.sources = [Source("sub:A", "Подписка", "")]
        self.entries = [Entry(str(index), "sub:A", f"Имя {index:02d}", "VLESS · 22 мс", "NL",
                              "member", False, True, 100 - index, 22, rating=0.75, responding=True)
                        for index in range(30)]
        self.sent = []
        self.message = ""

    def select(self, identifier):
        self.sent.append(identifier)

    def send(self, name, body):
        self.sent.append((name, body))

    def show_message(self, text):
        self.message = text

    def fetch_pool(self):
        pass


def test_preview_is_anchored_and_refresh_keeps_scroll_and_selection(qapp, close_qt):
    bridge = Bridge()
    parent = QtWidgets.QWidget()
    parent.resize(1024, 720)
    sidebar = Sidebar(bridge, parent)
    sidebar.setGeometry(8, 38, 280, 650)
    parent.show()
    qapp.processEvents()
    try:
        servers = sidebar.servers
        selected = servers.topLevelItem(18)
        servers.setCurrentItem(selected)
        servers.scrollToItem(selected, QtWidgets.QAbstractItemView.ScrollHint.PositionAtCenter)
        qapp.processEvents()
        scroll = servers.verticalScrollBar().value()
        assert scroll > 0
        assert selected.text(0) == "Имя 18\nНидерланды" and "82,0" in selected.text(1)
        assert servers.columnWidth(1) >= servers.fontMetrics().horizontalAdvance(selected.text(1))
        position = servers.visualItemRect(selected).center()
        QTest.mouseMove(servers.viewport(), position)
        QTest.qWait(400)
        assert sidebar.info.isVisible()
        assert sidebar.info.title.text() == "Имя 18"
        assert sidebar.info.x() > sidebar.geometry().right()
        assert sidebar.info.slide.startValue().x() > sidebar.geometry().right()
        assert not bridge.sent
        bridge.entries[18] = replace(bridge.entries[18], speed=81, rating=0.5)
        bridge.gateway_changed.emit()
        qapp.processEvents()
        assert servers.currentItem() is selected
        assert servers.verticalScrollBar().value() == scroll
        assert "81,0" in selected.text(1) and "0,50" in selected.text(2)
        assert sidebar.info.title.text() == "Имя 18"
        assert sidebar.hide_details()
        QTest.keyClick(servers, Qt.Key.Key_Return)
        assert sidebar.info.title.text() == "Имя 18" and sidebar.info.isVisible()
        assert not bridge.sent
        if os.environ.get("XGW_SIDEBAR_SCREENSHOT"):
            parent.grab().save(os.environ["XGW_SIDEBAR_SCREENSHOT"])
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize(("scenario", "expected"), [
    ("removed", "tree"),
    ("empty", "search"),
    ("session_unavailable", "tree"),
    ("updated", "choose"),
    ("outside", "outside"),
])
def test_server_action_focus_after_refresh(qapp, close_qt, scenario, expected):
    bridge = Bridge()
    bridge.entries = bridge.entries[:2]
    parent = QtWidgets.QWidget()
    parent.resize(800, 640)
    sidebar = Sidebar(bridge, parent)
    sidebar.setGeometry(8, 8, 300, 610)
    outside = QtWidgets.QLineEdit(parent)
    outside.setGeometry(350, 8, 230, 34)
    parent.show()
    parent.activateWindow()
    qapp.processEvents()
    try:
        tree = sidebar.servers
        tree.setCurrentItem(tree.topLevelItem(0))
        assert sidebar.choose.isEnabled() and sidebar.auto.isEnabled()
        focus = outside if scenario == "outside" else (
            sidebar.auto if scenario == "session_unavailable" else sidebar.choose
        )
        focus.setFocus()
        qapp.processEvents()
        assert qapp.focusWidget() is focus

        if scenario == "empty":
            bridge.entries.clear()
        elif scenario == "session_unavailable":
            bridge.can_select = False
        elif scenario == "updated":
            bridge.entries[0] = replace(bridge.entries[0], speed=37)
        else:
            bridge.entries.pop(0)
        bridge.gateway_changed.emit()
        qapp.processEvents()

        target = {"tree": tree, "search": sidebar.search.edit, "choose": sidebar.choose,
                  "outside": outside}[expected]
        assert qapp.focusWidget() is target
        if expected in ("tree", "search"):
            QTest.keyClick(target, Qt.Key.Key_Return)
        assert not bridge.sent
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("group", ["subscriptions", "countries"])
@pytest.mark.parametrize("focused", ["tree", "outside"])
def test_empty_search_result_focus_after_refresh(qapp, close_qt, group, focused):
    bridge = Bridge()
    parent = QtWidgets.QWidget()
    parent.resize(800, 640)
    sidebar = Sidebar(bridge, parent)
    sidebar.setGeometry(8, 8, 300, 610)
    outside = QtWidgets.QLineEdit(parent)
    outside.setGeometry(350, 8, 230, 34)
    parent.show()
    parent.activateWindow()
    qapp.processEvents()
    try:
        sidebar.set_group(group)
        search = sidebar.search.edit
        search.setText("Имя 00")
        tree = sidebar.tree
        assert tree.topLevelItemCount() == 1
        QTest.mouseMove(outside, outside.rect().center())
        search.setFocus()
        QTest.keyClick(search, Qt.Key.Key_Down)
        qapp.processEvents()
        assert qapp.focusWidget() is tree
        if focused == "outside":
            outside.setFocus()
            qapp.processEvents()
            assert qapp.focusWidget() is outside

        removed = bridge.entries.pop(0)
        bridge.gateway_changed.emit()
        qapp.processEvents()
        expected = search if focused == "tree" else outside
        assert tree.topLevelItemCount() == 0 and sidebar.empty.isVisible()
        assert qapp.focusWidget() is expected and search.text() == "Имя 00"
        assert not sidebar.info.isVisible() and not bridge.sent

        bridge.entries.insert(0, removed)
        bridge.gateway_changed.emit()
        qapp.processEvents()
        assert tree.topLevelItemCount() == 1 and qapp.focusWidget() is expected
        if focused == "tree":
            QTest.keyClick(search, Qt.Key.Key_Down)
            qapp.processEvents()
            assert qapp.focusWidget() is tree and sidebar.current_entry().id == removed.id
        assert not sidebar.info.isVisible() and not bridge.sent
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("width", [280, 340])
def test_header_clicks_sort_without_selecting_server(qapp, close_qt, width):
    bridge = Bridge()
    bridge.entries = [replace(bridge.entries[0], name="b", speed=9, rating=0.9, chosen=True),
                      replace(bridge.entries[1], name="a", speed=100, rating=0.1),
                      replace(bridge.entries[2], name="c", speed=None, rating=None)]
    parent = QtWidgets.QWidget()
    sidebar = Sidebar(bridge, parent)
    parent.resize(1024, 720)
    sidebar.setGeometry(8, 38, width, 650)
    parent.show()
    qapp.processEvents()
    header = sidebar.servers.header()
    positions = [header.sectionViewportPosition(i) for i in range(3)]
    sizes = [header.sectionSize(i) for i in range(3)]

    def names():
        return [sidebar.servers.topLevelItem(i).text(0).splitlines()[0] for i in range(3)]

    def indicator(column, direction):
        row = sidebar.servers.headerItem()
        assert [row.text(i) for i in range(3)] == ["Серверы (3)", "Мбит/с", "Рейтинг"]
        assert [i for i in range(3) if not row.icon(i).isNull()] == [column]
        assert row.toolTip(column).endswith(direction)
        assert [header.sectionViewportPosition(i) for i in range(3)] == positions
        assert [header.sectionSize(i) for i in range(3)] == sizes

    def click(column, *, near_edge=False):
        x = positions[column] + (6 if near_edge else sizes[column] // 2)
        QTest.mouseClick(header.viewport(), Qt.MouseButton.LeftButton,
                         pos=QtCore.QPoint(x, header.height() // 2))
        qapp.processEvents()

    try:
        assert names() == ["a", "b", "c"]
        assert not header.isSortIndicatorShown()
        indicator(0, "По возрастанию")
        click(0)
        assert names() == ["c", "b", "a"]
        indicator(0, "По убыванию")
        # Clicking the visible start of the speed header must still work after an API tick.
        bridge.entries[1] = replace(bridge.entries[1], speed=123456.7)
        bridge.gateway_changed.emit()
        qapp.processEvents()
        click(1, near_edge=True)
        assert names() == ["a", "b", "c"]
        indicator(1, "По убыванию")
        click(1)
        assert names() == ["b", "a", "c"]
        indicator(1, "По возрастанию")
        click(2)
        assert names() == ["b", "a", "c"]
        indicator(2, "По убыванию")
        click(2)
        assert names() == ["a", "b", "c"]
        indicator(2, "По возрастанию")
        bridge.gateway_changed.emit()
        assert names() == ["a", "b", "c"]
        assert not header.isSortIndicatorShown()
        indicator(2, "По возрастанию")
        QTest.mouseClick(sidebar.filter, Qt.MouseButton.LeftButton,
                         pos=sidebar.filter.tabRect(2).center())
        assert sidebar.servers.topLevelItemCount() == 1
        assert sidebar.servers.topLevelItem(0).text(0).splitlines()[0] == "b"
        bridge.gateway_changed.emit()
        assert sidebar.servers.topLevelItemCount() == 1
        sidebar.filter.setCurrentIndex(0)
        assert names() == ["a", "b", "c"]
        bridge.sources.append(Source(POOL, "Бесплатный пул", "Наблюдение"))
        bridge.entries.extend([
            replace(bridge.entries[0], id="pool:ok", source=POOL, pool=True,
                    chosen=False, choosable=False, admitted=True),
            replace(bridge.entries[1], id="pool:no", source=POOL, pool=True,
                    chosen=False, choosable=False, admitted=False),
        ])
        bridge.gateway_changed.emit()
        sidebar.sources.setCurrentRow(1)
        sidebar.filter.setCurrentIndex(1)
        assert sidebar.filter.tabText(1) == "Допущенные"
        assert sidebar.servers.topLevelItemCount() == 1
        sidebar.servers.setCurrentItem(sidebar.servers.topLevelItem(0))
        assert not sidebar.choose.isEnabled()
        assert bridge.sent == []
    finally:
        close_qt(parent, bridge)


def test_map_pulses_only_for_visible_known_active_country(qapp, close_qt):
    from vpn_ui.core.state import ConnectionState
    from vpn_ui.views.map_canvas_view import MapCanvasView

    canvas = MapCanvasView()
    canvas.resize(900, 600)
    canvas.show()
    try:
        canvas.set_state(ConnectionState.CONNECTED)
        assert not canvas._pulse.isActive()
        canvas.set_focus("JP")
        assert canvas._pulse.isActive()
        assert canvas._move.state() == QtCore.QAbstractAnimation.State.Running
        before = canvas._phase
        ticks = QSignalSpy(canvas._pulse.timeout)
        assert ticks.wait(1500), "таймер не выпустил ни одного импульса"
        assert canvas._phase != before
        canvas.set_focus("")
        assert not canvas._pulse.isActive()
        canvas.set_focus("DE")
        assert canvas._pulse.isActive()
        canvas.hide()
        assert not canvas._pulse.isActive()
        canvas.show()
        assert canvas._pulse.isActive()
        canvas.set_state(ConnectionState.DISCONNECTED)
        assert not canvas._pulse.isActive()
    finally:
        close_qt(canvas)


def test_empty_search_points_to_other_sources(qapp, close_qt):
    bridge = Bridge()
    bridge.sources.append(Source("sub:B", "Другая подписка", ""))
    bridge.entries.append(replace(bridge.entries[0], id="other", source="sub:B", name="Цель"))
    parent = QtWidgets.QWidget()
    sidebar = Sidebar(bridge, parent)
    try:
        sidebar.search.edit.setText("Цель")
        assert sidebar.servers.topLevelItemCount() == 0
        assert "Выберите другой источник" in sidebar.empty.text()
        sidebar.sources.setCurrentRow(1)
        assert not sidebar.search.edit.text()
        assert sidebar.servers.topLevelItemCount() == 1
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("section", ["subscriptions", "countries"])
def test_source_metadata_refresh_keeps_rows_and_pending_source(qapp, close_qt, section):
    bridge = Bridge()
    bridge.sources = [Source("sub:A", "Основная", "включено 1 · 4 ГБ"),
                      Source("sub:B", "Запасная", "включено 2 · 2 ГБ")]
    bridge.entries.append(replace(bridge.entries[0], id="backup", source="sub:B"))
    parent = QtWidgets.QWidget()
    parent.resize(900, 640)
    sidebar = Sidebar(bridge, parent)
    sidebar.setGeometry(10, 10, 320, 610)
    sidebar.set_group(section)
    sidebar.sources.setCurrentRow(1)
    sidebar.search.edit.setText("Имя")
    picker = sidebar.source_picker
    pending = QtCore.QPersistentModelIndex(picker.model().index(0, 0))
    selected = sidebar.sources.currentItem()
    parent.show()
    parent.activateWindow()
    qapp.processEvents()
    try:
        if section == "countries":
            picker.setFocus()
            picker.showPopup()
            qapp.processEvents()
            assert picker.view().isVisible()
            picker.view().setCurrentIndex(picker.model().index(0, 0))
        else:
            sidebar.sources.setFocus()
        bridge.sources = [
            replace(bridge.sources[0], name="Новая основная", detail="включено 3 · 4 ГБ"),
            replace(bridge.sources[1], detail="включено 2 · 1 ГБ"),
        ]
        bridge.gateway_changed.emit()
        qapp.processEvents()

        assert pending.isValid() and pending.data(Qt.ItemDataRole.UserRole) == "sub:A"
        assert sidebar.sources.currentItem() is selected
        assert sidebar.sources.item(0).text() == "Новая основная"
        assert picker.itemText(0) == "Новая основная  ·  включено 3"
        assert selected.toolTip() == "Запасная\nвключено 2 · 1 ГБ"
        assert picker.currentData() == "sub:B"
        assert sidebar.search.edit.text() == "Имя"
        if section == "countries":
            assert picker.view().isVisible()
            assert picker.view().currentIndex().data(Qt.ItemDataRole.UserRole) == "sub:A"
            QTest.keyClick(picker.view(), Qt.Key.Key_Return)
            qapp.processEvents()
            assert not picker.view().isVisible() and picker.currentData() == "sub:A"
            assert not sidebar.search.edit.text()
        else:
            assert qapp.focusWidget() is sidebar.sources
        assert not bridge.sent
    finally:
        picker.hidePopup()
        close_qt(parent, bridge)


@pytest.mark.parametrize("change", ["reorder", "remove"])
def test_source_list_handles_structural_refresh(qapp, close_qt, change):
    bridge = Bridge()
    bridge.sources.append(Source("sub:B", "Запасная", ""))
    parent = QtWidgets.QWidget()
    sidebar = Sidebar(bridge, parent)
    try:
        sidebar.sources.setCurrentRow(1)
        sidebar.search.edit.setText("Имя")
        previous = QtCore.QPersistentModelIndex(sidebar.source_picker.model().index(1, 0))
        if change == "reorder":
            bridge.sources.reverse()
            expected = "sub:B"
        else:
            bridge.sources.pop()
            expected = "sub:A"
        bridge.gateway_changed.emit()
        assert not previous.isValid()
        assert sidebar.source_picker.currentIndex() == sidebar.sources.currentRow() == 0
        assert sidebar.source_picker.currentData() == expected
        assert sidebar.search.edit.text() == "Имя" and not bridge.sent
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("country", ["DE", ""], ids=["country", "unknown"])
def test_country_refresh_preserves_selected_heading(qapp, close_qt, country):
    bridge = Bridge()
    bridge.entries = [replace(bridge.entries[0], country=country)]
    parent = QtWidgets.QWidget()
    parent.resize(900, 640)
    sidebar = Sidebar(bridge, parent)
    sidebar.setGeometry(10, 10, 320, 610)
    sidebar.set_group("countries")
    tree = sidebar.locations
    try:
        parent.show()
        parent.activateWindow()
        tree.setFocus()
        qapp.processEvents()
        tree.setCurrentItem(tree.groups[country])
        assert not tree.groups[country].isExpanded()

        bridge.entries.append(replace(bridge.entries[0], id="new", country="AT"))
        bridge.gateway_changed.emit()
        qapp.processEvents()

        heading = tree.groups[country]
        assert tree.currentItem() is heading and not heading.isExpanded()
        assert qapp.focusWidget() is tree
        QTest.keyClick(tree, Qt.Key.Key_Return)
        assert heading.isExpanded() and sidebar.current_entry() is None
        assert not bridge.sent
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("new_active", [False, True], ids=["same-active", "new-active"])
def test_country_refresh_respects_expansion(qapp, close_qt, new_active):
    bridge = Bridge()
    first, second = bridge.entries[:2]
    bridge.entries = [first, replace(second, country="DE")]
    bridge.active_id = first.id
    parent = QtWidgets.QWidget()
    sidebar = Sidebar(bridge, parent)
    tree = sidebar.locations
    try:
        sidebar.set_group("countries")
        assert tree.groups["NL"].isExpanded() and not tree.groups["DE"].isExpanded()
        tree.groups["NL"].setExpanded(False)

        bridge.entries.append(replace(second, id="new", country="DE"))
        if new_active:
            bridge.active_id = second.id
        bridge.gateway_changed.emit()

        assert not tree.groups["NL"].isExpanded()
        assert tree.groups["DE"].isExpanded() == new_active
        assert not bridge.sent
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("new_active", [False, True], ids=["same-active", "new-active"])
def test_country_search_restores_expansion(qapp, close_qt, new_active):
    bridge = Bridge()
    nl, de, at, fr = bridge.entries[:4]
    bridge.entries = [
        nl, replace(de, country="DE"), replace(at, country="AT"), replace(fr, country="FR"),
    ]
    bridge.active_id = nl.id
    parent = QtWidgets.QWidget()
    sidebar = Sidebar(bridge, parent)
    tree = sidebar.locations
    try:
        sidebar.set_group("countries")
        tree.groups["NL"].setExpanded(False)
        tree.groups["DE"].setExpanded(True)

        sidebar.search.edit.setText("Австрия")
        assert set(tree.groups) == {"AT"} and tree.groups["AT"].isExpanded()
        if new_active:
            bridge.active_id = at.id
            bridge.gateway_changed.emit()
        sidebar.search.edit.setText("Франция")
        assert set(tree.groups) == {"FR"} and tree.groups["FR"].isExpanded()
        sidebar.search.edit.clear()

        assert {code for code, group in tree.groups.items() if group.isExpanded()} == (
            {"AT", "DE"} if new_active else {"DE"}
        )
        assert not bridge.sent
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("entry_point", ["initial", "other-source"])
def test_country_search_starts_with_default_expansion(qapp, close_qt, entry_point):
    bridge = Bridge()
    nl, at = bridge.entries[:2]
    bridge.entries = [nl, replace(at, country="AT")]
    bridge.active_id = nl.id
    parent = QtWidgets.QWidget()
    sidebar = Sidebar(bridge, parent)
    tree = sidebar.locations
    try:
        if entry_point == "other-source":
            bridge.sources.append(Source("sub:B", "Запасная", ""))
            bridge.entries.extend([
                replace(nl, id="other-nl", source="sub:B"),
                replace(at, id="other-at", source="sub:B", country="AT"),
            ])
            sidebar.set_group("countries")
            tree.groups["AT"].setExpanded(True)
        sidebar.search.edit.setText("Австрия")
        if entry_point == "initial":
            sidebar.set_group("countries")
            assert set(tree.groups) == {"AT"} and tree.groups["AT"].isExpanded()
            sidebar.search.edit.clear()
            expected = {"NL"}
        else:
            sidebar.sources.setCurrentRow(1)
            assert not sidebar.search.edit.text()
            expected = set()

        assert set(tree.groups) == {"AT", "NL"}
        assert {code for code, group in tree.groups.items() if group.isExpanded()} == expected
        assert not bridge.sent
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("view", ["country-server", "country-heading", "recent-server"])
def test_location_refresh_retains_first_visible_row(qapp, close_qt, view):
    bridge = Bridge()
    bridge.recent = [(item.source, item.id) for item in bridge.entries]
    grouped = view != "recent-server"
    heading = view == "country-heading"
    if heading:
        bridge.entries.extend(
            replace(item, id=f"de-{item.id}", country="DE") for item in bridge.entries[:8]
        )
    parent = QtWidgets.QWidget()
    parent.resize(900, 640)
    sidebar = Sidebar(bridge, parent)
    sidebar.setGeometry(10, 10, 320, 610)
    sidebar.set_group("countries" if grouped else "recent")
    tree = sidebar.locations
    try:
        parent.show()
        for group in tree.groups.values():
            group.setExpanded(True)
        qapp.processEvents()
        tree.setCurrentItem(tree.rows["16"])
        first = tree.groups["NL"] if heading else tree.rows["12"]
        tree.scrollToItem(first, QtWidgets.QAbstractItemView.ScrollHint.PositionAtTop)
        scroll = tree.verticalScrollBar()
        scroll.setValue(scroll.value() + 7)
        qapp.processEvents()
        x = tree.viewport().rect().center().x()
        top = tree.visualItemRect(first).top()
        offset = scroll.value()
        assert offset > 0 and top < 0 and tree.itemAt(x, 0) is first

        added = replace(
            bridge.entries[0], id="new", name="000 Новый", country="DE" if heading else "NL",
        )
        bridge.entries.append(added)
        bridge.recent.insert(0, (added.source, added.id))
        bridge.gateway_changed.emit()
        qapp.processEvents()

        first = tree.groups["NL"] if heading else tree.rows["12"]
        assert tree.itemAt(x, 0) is first and tree.visualItemRect(first).top() == top
        assert scroll.value() > offset and tree.currentItem() is tree.rows["16"]
        assert not bridge.sent
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("scroll_position", ["top", "removed"])
def test_recent_refresh_keeps_newest_visible_or_falls_back(qapp, close_qt, scroll_position):
    bridge = Bridge()
    bridge.recent = [(item.source, item.id) for item in bridge.entries]
    parent = QtWidgets.QWidget()
    parent.resize(900, 640)
    sidebar = Sidebar(bridge, parent)
    sidebar.setGeometry(10, 10, 320, 610)
    sidebar.set_group("recent")
    tree = sidebar.locations
    try:
        parent.show()
        qapp.processEvents()
        scroll = tree.verticalScrollBar()
        if scroll_position == "removed":
            tree.scrollToItem(tree.rows["12"], QtWidgets.QAbstractItemView.ScrollHint.PositionAtTop)
            qapp.processEvents()
            bridge.recent.remove(("sub:A", "12"))
        else:
            added = replace(bridge.entries[0], id="new")
            bridge.entries.append(added)
            bridge.recent.insert(0, (added.source, added.id))
        offset = scroll.value()

        bridge.gateway_changed.emit()
        qapp.processEvents()

        x = tree.viewport().rect().center().x()
        expected = "13" if scroll_position == "removed" else "new"
        assert scroll.value() == offset
        assert tree.itemAt(x, 0) is tree.rows[expected]
        assert not bridge.sent
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize(("button", "pool", "changed", "expected"), [
    ("На 10 минут", False, False, [("pin", {"tag": "0", "ttl": "10m"})]),
    ("Бессрочно", False, False, ["0"]),
    ("Отмена", False, False, []),
    ("На 10 минут", False, True, []),
    ("Выбрать", True, False, ["0"]),
])
def test_server_confirm_uses_explicit_duration_and_rechecks_row(
    qapp, close_qt, button, pool, changed, expected,
):
    bridge = Bridge()
    if pool:
        bridge.entries[0] = replace(bridge.entries[0], pool=True, source=POOL)
    parent = QtWidgets.QWidget()
    sidebar = Sidebar(bridge, parent)
    clicked = []

    def answer():
        box = qapp.activeModalWidget()
        if box is None:
            return
        buttons = {candidate.text(): candidate for candidate in box.buttons()}
        clicked.append((box.defaultButton().text(), "На 10 минут" in buttons))
        if changed:
            bridge.entries[0] = replace(bridge.entries[0], country="DE")
        buttons.get(button, buttons["Отмена"]).click()

    try:
        QtCore.QTimer.singleShot(0, answer)
        sidebar.select(bridge.entries[0])
        assert clicked == [("Отмена", not pool)]
        assert bridge.sent == expected
        assert bool(bridge.message) is changed
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("pin_changed", [False, True])
def test_server_confirm_explains_manual_pin_replacement_and_rechecks_pin(
    qapp, close_qt, pin_changed,
):
    bridge = Bridge()
    bridge.state = {"pin": {"tag": "1", "until": None}}
    parent = QtWidgets.QWidget()
    sidebar = Sidebar(bridge, parent)
    shown = []

    def answer():
        box = qapp.activeModalWidget()
        shown.append(box.text())
        if pin_changed:
            bridge.state = {"pin": {"tag": "2", "until": None}}
        next(button for button in box.buttons() if button.text() == "На 10 минут").click()

    try:
        QtCore.QTimer.singleShot(0, answer)
        sidebar.select(bridge.entries[0])
        assert "Текущий ручной выбор будет заменён" in shown[0]
        assert "вернётся к автовыбору" in shown[0]
        if pin_changed:
            assert bridge.sent == []
            assert bridge.message
        else:
            assert bridge.sent == [("pin", {"tag": "0", "ttl": "10m"})]
    finally:
        close_qt(parent, bridge)


@pytest.mark.parametrize("change", ["mode", "region", "devices", "whole_house", "pin", "summary"])
def test_pool_server_confirm_rechecks_scope_and_manual_pin(qapp, close_qt, change):
    bridge = Bridge()
    bridge.entries[0] = replace(bridge.entries[0], pool=True, source=POOL)
    pool = {"mode": "observe", "pin": "manual-old", "summary": {
        "region": "EU", "computed_at": 1,
        "traffic": {"all": False, "devices": ["192.0.2.1", "192.0.2.2"]},
    }}
    bridge.state = {"free_pool": pool}
    parent = QtWidgets.QWidget()
    sidebar = Sidebar(bridge, parent)
    shown = []

    def answer():
        box = qapp.activeModalWidget()
        shown.append(box.text())
        if change == "mode":
            pool["mode"] = "on"
        elif change == "region":
            pool["summary"]["region"] = "US"
        elif change == "devices":
            pool["summary"]["traffic"]["devices"].append("192.0.2.3")
        elif change == "whole_house":
            pool["summary"]["traffic"]["all"] = True
        elif change == "pin":
            pool["pin"] = "manual-new"
        else:
            pool["summary"]["computed_at"] = 2
            pool["summary"]["traffic"]["devices"].reverse()
        next(button for button in box.buttons() if button.text() == "Выбрать").click()

    try:
        QtCore.QTimer.singleShot(0, answer)
        sidebar.select(bridge.entries[0])
        if change == "summary":
            assert bridge.sent == ["0"] and not bridge.message
        else:
            assert bridge.sent == []
            assert "подтвердите снова" in bridge.message
        assert "для назначенных устройств" in shown[0]
        assert "Текущий ручной выбор будет заменён." in shown[0]
    finally:
        close_qt(parent, bridge)
