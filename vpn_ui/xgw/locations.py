"""Country groups and recent connections in the existing XGW catalog."""
from __future__ import annotations

from xgw.gui import model

from .. import theme
from ..qt import Qt, QtCore, QtGui, QtWidgets, Signal
from ..theme import svg_loader

IDENTITY = Qt.ItemDataRole.UserRole
COUNTRY = IDENTITY.value + 1


def short_name(name: str, country: str) -> str:
    """Only trim a redundant prefix when the endpoint confirms the country."""
    if country:
        for separator in (" · ", " — ", " - "):
            prefix, _, rest = name.partition(separator)
            if rest.strip() and prefix.casefold() == country.casefold():
                return rest.strip()
    return name


class Locations(QtWidgets.QTreeWidget):
    enter_pressed = Signal()

    def __init__(self, country_name, parent=None):
        super().__init__(parent)
        self.country_name = country_name
        self.setObjectName("Locations")
        self.setColumnCount(2)
        self.setHeaderHidden(True)
        self.setRootIsDecorated(False)
        self.setExpandsOnDoubleClick(False)
        self.setIndentation(17)
        self.setIconSize(QtCore.QSize(27, 18))
        self.setMouseTracking(True)
        self.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.header().setStretchLastSection(False)
        self.header().setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.header().setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.Fixed)
        self.setColumnWidth(1, 58)
        self.itemExpanded.connect(self._chevron)
        self.itemCollapsed.connect(self._chevron)
        self.groups = {}
        self.rows = {}
        self._layout_key = None
        self._active = ""
        self._search_expansion: tuple[set[str], set[str], str] | None = None

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.enter_pressed.emit()
        else:
            super().keyPressEvent(event)

    def _chevron(self, row):
        name = "ChevronUpFilled" if row.isExpanded() else "ChevronDownFilled"
        row.setIcon(1, QtGui.QIcon(svg_loader.icon_pixmap(name, theme.palette().text_weak, 16)))

    def reveal(self, code):
        country = self.groups.get(code)
        if country is not None:
            country.setExpanded(True)
            self.setCurrentItem(country)
            self.scrollToItem(country)
            self.setFocus()

    def _item_for(self, identifier, country):
        return self.rows.get(identifier) if identifier is not None else self.groups.get(country)

    def populate(self, entries, *, grouped, active_id, searching, source):
        layout_key = (source, grouped, searching, tuple((e.country, e.id) for e in entries))
        changed = layout_key != self._layout_key
        current = self.currentItem()
        selected = current.data(0, IDENTITY) if current else None
        selected_country = current.data(0, COUNTRY) if current else None
        previous_countries = set(self.groups)
        expanded = {code for code, row in self.groups.items() if row.isExpanded()}
        previous_active = self._active
        scroll = self.verticalScrollBar()
        offset = scroll.value()
        anchor = None
        if (changed and offset and not searching and self._layout_key is not None
                and self._layout_key[:3] == layout_key[:3]):
            first = self.itemAt(self.viewport().rect().center().x(), 0)
            if first is not None:
                anchor = (first.data(0, IDENTITY), first.data(0, COUNTRY),
                          self.visualItemRect(first).top())
        palette = theme.palette()
        with QtCore.QSignalBlocker(self):
            for group in self.groups.values():
                group.setForeground(0, QtGui.QBrush(theme.qcolor(palette.text)))
            if changed:
                if self._layout_key is None or self._layout_key[:2] != layout_key[:2]:
                    previous_countries.clear()
                    expanded.clear()
                    offset = 0
                    selected = selected_country = None
                    self._search_expansion = (set(), set(), "") if grouped and searching else None
                elif grouped and searching and not self._layout_key[2]:
                    self._search_expansion = (previous_countries, expanded.copy(), previous_active)
                elif grouped and not searching and self._search_expansion is not None:
                    previous_countries, expanded, previous_active = self._search_expansion
                    self._search_expansion = None
                self.clear()
                self.rows.clear()
                self.groups.clear()
                self._layout_key = layout_key
            for entry in entries:
                country = self.country_name(entry.country)
                group = None
                if grouped:
                    group = self.groups.get(entry.country)
                    if group is None:
                        group = self.groups[entry.country] = QtWidgets.QTreeWidgetItem(self)
                        group.setText(0, country)
                        group.setData(0, COUNTRY, entry.country)
                        group.setSizeHint(0, QtCore.QSize(0, 42))
                row = self.rows.get(entry.id)
                if row is None:
                    row = self.rows[entry.id] = QtWidgets.QTreeWidgetItem(
                        group if grouped else self)
                    row.setData(0, IDENTITY, entry.id)
                    row.setSizeHint(0, QtCore.QSize(0, 36 if grouped else 43))
                    row.setTextAlignment(1, Qt.AlignmentFlag.AlignRight |
                                         Qt.AlignmentFlag.AlignVCenter)
                name = short_name(entry.name, country if entry.country else "")
                row.setText(0, name if grouped else entry.name)
                row.setText(1, model.ms_text(entry.delay) if entry.delay is not None else "")
                row.setToolTip(0, entry.name + "\n" + entry.detail)
                row.setData(0, Qt.ItemDataRole.AccessibleTextRole, f"{entry.name}, {country}")
                active = entry.id == active_id
                ink = palette.link if entry.chosen else palette.text
                if active:
                    ink = palette.vpn_green
                row.setForeground(0, QtGui.QBrush(theme.qcolor(ink)))
                row.setForeground(1, QtGui.QBrush(theme.qcolor(palette.text_weak)))
                if not grouped:
                    row.setIcon(0, QtGui.QIcon(svg_loader.flag_pixmap(entry.country, 27, 18)))
                elif active:
                    group.setForeground(0, QtGui.QBrush(theme.qcolor(palette.vpn_green)))
                    if changed and (active_id != previous_active
                                    or entry.country not in previous_countries):
                        expanded.add(entry.country)
            if not changed and grouped and self._active != active_id and active_id in self.rows:
                self.rows[active_id].parent().setExpanded(True)
            self._active = active_id
            for code, group in self.groups.items():
                group.setIcon(0, QtGui.QIcon(svg_loader.flag_pixmap(code, 27, 18)))
                group.setToolTip(0, f"{group.text(0)} · серверов {group.childCount()}")
                if changed:
                    group.setExpanded(searching or code in expanded)
                self._chevron(group)
            if changed:
                self.setCurrentItem(self._item_for(selected, selected_country))
                self.doItemsLayout()
                if anchor is not None:
                    identifier, country, top = anchor
                    row = self._item_for(identifier, country)
                    if row is not None and (row.parent() is None or row.parent().isExpanded()):
                        self.scrollToItem(row, QtWidgets.QAbstractItemView.ScrollHint.PositionAtTop)
                        offset = scroll.value() - top
                scroll.setValue(offset)
