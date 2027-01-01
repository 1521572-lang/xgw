"""Разделы управления XGW, встроенные в главное окно в стиле WinUI 3 NavigationView."""
from __future__ import annotations

from xgw.gui import theme as gui_theme
from xgw.gui.devices import DevicesPage
from xgw.gui.operations import DiagnosticsPage, ExtraPage
from xgw.gui.pages import ServersPage, SubscriptionsPage
from xgw.gui.traffic import TrafficPage
from xgw.gui.zapret2 import Zapret2Page

from .. import theme
from ..qt import Qt, QtCore, QtGui, QtWidgets, Signal
from ..theme import svg_loader
from ..theme.qss_builder import combo_controls
from ..theme.tokens import SUBTITLE
from .overview import SECTION_INFO

PAGES = {
    "zapret2": Zapret2Page,
    "devices": DevicesPage,
    "traffic": TrafficPage,
    "diagnostics": DiagnosticsPage,
    "subscriptions": SubscriptionsPage,
    "servers": ServersPage,
    "extra": ExtraPage,
}
RAIL_WIDE = 220
RAIL_COMPACT = 56
COMPACT_BREAK = 760
STALE_NOTICE = "Нет свежих данных шлюза. Изменения недоступны."
PAUSED_NOTICE = "Изменения доступны после возврата к VPN. Запросить возврат можно в zapret2."


class ToolsWindow(QtWidgets.QFrame):
    """Встраиваемая панель разделов XGW с левой рейкой навигации и строкой состояния."""

    close_requested = Signal()

    def __init__(self, bridge, parent=None, *, arrow_image=""):
        super().__init__(parent)
        self.bridge = bridge
        self.client = bridge.client
        self.pages: dict[str, QtWidgets.QWidget] = {}
        self.key = ""
        self._arrow_image = arrow_image
        self._compact = False
        self.setObjectName("ToolsOverlay")
        self.setAccessibleName("Разделы XGW")
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        root = QtWidgets.QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.rail = QtWidgets.QFrame(self)
        self.rail.setObjectName("ToolsNavRail")
        self.rail.setFixedWidth(RAIL_WIDE)
        rail_box = QtWidgets.QVBoxLayout(self.rail)
        rail_box.setContentsMargins(10, 12, 10, 12)
        rail_box.setSpacing(4)

        self.back_button = QtWidgets.QPushButton("К карте", self.rail)
        self.back_button.setObjectName("ToolsBack")
        self.back_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_button.setToolTip("Вернуться на главную (Esc)")
        self.back_button.setAccessibleName("Вернуться на главную")
        self.back_button.clicked.connect(self.close_section)
        rail_box.addWidget(self.back_button)
        rail_box.addSpacing(8)

        self.nav_group = QtWidgets.QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_buttons: dict[str, QtWidgets.QPushButton] = {}
        for key in PAGES:
            title, icon, hint = SECTION_INFO[key]
            button = QtWidgets.QPushButton(title, self.rail)
            button.setObjectName("ToolsNavItem")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setToolTip(f"{title}\n{hint}")
            button.setAccessibleDescription(hint)
            button.setAccessibleName(title)
            button.setProperty("icon_name", icon)
            button.setProperty("full_title", title)
            button.clicked.connect(lambda _checked=False, k=key: self.open_section(k))
            self.nav_group.addButton(button)
            self.nav_buttons[key] = button
            button.installEventFilter(self)
            rail_box.addWidget(button)

        rail_box.addStretch(1)
        sep = QtWidgets.QFrame(self.rail)
        sep.setObjectName("ToolsSeparator")
        sep.setFixedHeight(1)
        rail_box.addWidget(sep)
        self.browser_button = QtWidgets.QPushButton("Веб-панель", self.rail)
        self.browser_button.setObjectName("ToolsBrowser")
        self.browser_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.browser_button.setToolTip("Открыть панель управления в браузере")
        self.browser_button.setAccessibleName("Открыть панель в браузере")
        self.browser_button.clicked.connect(self.open_browser)
        rail_box.addWidget(self.browser_button)
        root.addWidget(self.rail)

        content = QtWidgets.QWidget(self)
        content.setObjectName("ToolsContent")
        content_box = QtWidgets.QVBoxLayout(content)
        content_box.setContentsMargins(0, 0, 0, 0)
        content_box.setSpacing(0)

        header = QtWidgets.QFrame(content)
        header.setObjectName("ToolsHeader")
        header.setFixedHeight(56)
        head_row = QtWidgets.QHBoxLayout(header)
        head_row.setContentsMargins(24, 8, 16, 8)
        head_row.setSpacing(12)
        self.header_title = QtWidgets.QLabel("Раздел", header)
        self.header_title.setObjectName("ToolsTitle")
        head_row.addWidget(self.header_title, 1)

        self.close_button = QtWidgets.QToolButton(header)
        self.close_button.setObjectName("ToolsClose")
        self.close_button.setFixedSize(32, 32)
        self.close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.close_button.setToolTip("Закрыть раздел (Esc)")
        self.close_button.setAccessibleName("Закрыть раздел")
        self.close_button.clicked.connect(self.close_section)
        head_row.addWidget(self.close_button)
        content_box.addWidget(header)

        self.stack = QtWidgets.QStackedWidget(content)
        self.stack.setObjectName("ToolsStack")
        content_box.addWidget(self.stack, 1)

        self._status_bar = QtWidgets.QStatusBar(content)
        self._status_bar.setObjectName("ToolsStatusBar")
        self._status_bar.setSizeGripEnabled(False)
        self._status_bar.setFixedHeight(26)
        content_box.addWidget(self._status_bar)
        root.addWidget(content, 1)

        self.hide()
        self.apply_theme(theme.palette().name, arrow_image)
        bridge.gateway_changed.connect(self.refresh)
        self.client.actionFinished.connect(self.action_done)

    @property
    def state(self):
        return self.bridge.state

    @property
    def stale(self):
        return self.bridge.stale

    @property
    def link(self):
        return self.bridge.link

    def statusBar(self) -> QtWidgets.QStatusBar:
        return self._status_bar

    def open_browser(self):
        port = self.client.session.port if self.client.session else 8781
        QtGui.QDesktopServices.openUrl(QtCore.QUrl(f"http://127.0.0.1:{port}/"))

    def _retint_nav(self):
        proton = theme.palette()
        icon_size = QtCore.QSize(16, 16)
        for key, button in self.nav_buttons.items():
            icon = button.property("icon_name")
            ink = proton.text.hex if key == self.key else proton.text_weak.hex
            button.setIcon(svg_loader.load_svg_icon(icon, ink, icon_size))
            button.setIconSize(icon_size)

    def open_section(self, key):
        if key not in PAGES:
            return
        self.key = key
        title, _icon, hint = SECTION_INFO[key]
        if key not in self.pages:
            self.pages[key] = PAGES[key](self)
            self.stack.addWidget(self.pages[key])
        self.header_title.setText(title)
        self.header_title.setToolTip(hint)
        self.header_title.setAccessibleDescription(hint)
        if key in self.nav_buttons:
            self.nav_buttons[key].setChecked(True)
        self._retint_nav()
        self.stack.setCurrentWidget(self.pages[key])
        self.show()
        self.raise_()
        self.refresh()
        self.nav_buttons[key].setFocus(Qt.FocusReason.OtherFocusReason)

    def close_section(self):
        self.hide()
        self.close_requested.emit()

    def apply_theme(self, name: str, arrow_image: str = ""):
        if arrow_image:
            self._arrow_image = arrow_image
        colors = gui_theme.DARK if name == "dark" else gui_theme.LIGHT
        proton = theme.palette()
        self.setPalette(gui_theme.palette(colors))
        overlay_qss = f"""
QFrame#ToolsOverlay {{
    background: {proton.bg_norm.qss};
    border-top: 1px solid {proton.border_weak.qss};
}}
QFrame#ToolsNavRail {{
    background: {colors['nav']};
    border-right: 1px solid {proton.border_weak.qss};
}}
QWidget#ToolsContent, QStackedWidget#ToolsStack {{
    background: {colors['bg']};
}}
QFrame#ToolsHeader {{
    background: {colors['panel']};
    border-bottom: 1px solid {proton.border_weak.qss};
}}
QLabel#ToolsTitle {{
    color: {proton.text.qss};
    font-size: {SUBTITLE.size}px;
    font-weight: {SUBTITLE.weight};
    background: transparent;
}}
QFrame#ToolsSeparator {{
    background: {proton.border_weak.qss};
    border: none;
}}
QPushButton#ToolsBack, QPushButton#ToolsBrowser {{
    background: {proton.fill.qss};
    color: {proton.text.qss};
    border: 1px solid {proton.border_weak.qss};
    border-radius: 6px;
    padding: 7px 10px;
    text-align: left;
    font-weight: 600;
}}
QPushButton#ToolsBack:hover, QPushButton#ToolsBrowser:hover {{
    background: {proton.fill_hover.qss};
    border-color: {proton.border_norm.qss};
}}
QPushButton#ToolsNavItem {{
    background: transparent;
    color: {proton.text_weak.qss};
    border: none;
    border-left: 3px solid transparent;
    border-radius: 6px;
    padding: 8px 10px;
    text-align: left;
    font-size: 13px;
}}
QPushButton#ToolsNavItem:hover {{
    background: {proton.fill_hover.qss};
    color: {proton.text.qss};
}}
QPushButton#ToolsNavItem:checked {{
    background: {proton.fill_selected.qss};
    color: {proton.text.qss};
    border-left: 3px solid {proton.primary.qss};
    font-weight: 600;
}}
QPushButton#ToolsNavItem:focus, QPushButton#ToolsBack:focus, QPushButton#ToolsBrowser:focus {{
    border: 2px solid {proton.border_focus.qss};
}}
QToolButton#ToolsClose {{
    background: transparent;
    border: none;
    border-radius: 6px;
}}
QToolButton#ToolsClose:hover {{
    background: {proton.fill_hover.qss};
}}
QToolButton#ToolsClose:focus {{
    border: 2px solid {proton.border_focus.qss};
}}
QStatusBar#ToolsStatusBar {{
    background: {colors['panel']};
    color: {proton.text_weak.qss};
    border-top: 1px solid {proton.border_weak.qss};
    font-size: 12px;
}}
"""
        base = gui_theme.stylesheet(colors) + combo_controls(self._arrow_image)
        self.setStyleSheet(base + overlay_qss)
        icon_size = QtCore.QSize(16, 16)
        self.back_button.setIcon(svg_loader.load_svg_icon(
            "ChevronLeft", proton.text.hex, icon_size))
        self.back_button.setIconSize(icon_size)
        self.browser_button.setIcon(svg_loader.load_svg_icon("Globe", proton.text_weak.hex,
                                                             icon_size))
        self.browser_button.setIconSize(icon_size)
        self.close_button.setIcon(svg_loader.load_svg_icon("Cross", proton.text.hex, icon_size))
        self.close_button.setIconSize(icon_size)
        self._retint_nav()
        for page in self.pages.values():
            recolor = getattr(page, "recolor", None)
            if callable(recolor):
                recolor()
        self.refresh()

    def _sync_compact(self):
        compact = self.width() < COMPACT_BREAK
        if compact == self._compact:
            return
        self._compact = compact
        self.rail.setFixedWidth(RAIL_COMPACT if compact else RAIL_WIDE)
        self.back_button.setText("" if compact else "К карте")
        self.browser_button.setText("" if compact else "Веб-панель")
        for button in self.nav_buttons.values():
            button.setText("" if compact else button.property("full_title"))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._sync_compact()

    def refresh(self):
        page = self.pages.get(self.key)
        if page is None or not self.isVisible():
            return
        # Статистика доступна для чтения, а в zapret2 остаётся управление возвратом.
        paused = self.bridge.vpn_paused
        page.setEnabled(
            not self.stale and not self.bridge.busy
            and (not paused or self.key in ("traffic", "zapret2"))
        )
        if self.key == "traffic":
            page.refresh()
        else:
            page.show_state(self.state)
        if self.stale:
            self.statusBar().showMessage(STALE_NOTICE)
        elif paused and self.key != "traffic":
            self.statusBar().showMessage(PAUSED_NOTICE)
        elif self.statusBar().currentMessage() in (STALE_NOTICE, PAUSED_NOTICE):
            self.statusBar().clearMessage()

    def action_done(self, key, ok, text):
        if self.isVisible():
            self.statusBar().showMessage(text, 15000)
        if "subscriptions" in self.pages:
            self.pages["subscriptions"].action_done(key, ok)

    def eventFilter(self, watched: QtCore.QObject, event: QtCore.QEvent) -> bool:
        if (event.type() != QtCore.QEvent.Type.KeyPress
                or event.modifiers() != Qt.KeyboardModifier.NoModifier
                or watched is not QtWidgets.QApplication.focusWidget()):
            return super().eventFilter(watched, event)
        key = event.key()
        if key not in (Qt.Key.Key_Home, Qt.Key.Key_End, Qt.Key.Key_Up, Qt.Key.Key_Down):
            return super().eventFilter(watched, event)

        buttons = [button for button in self.nav_buttons.values()
                   if button.isEnabled() and not button.visibleRegion().isEmpty()]
        if watched not in buttons:
            return super().eventFilter(watched, event)
        if key == Qt.Key.Key_Home:
            index = 0
        elif key == Qt.Key.Key_End:
            index = -1
        else:
            step = 1 if key == Qt.Key.Key_Down else -1
            index = (buttons.index(watched) + step) % len(buttons)
        buttons[index].setFocus(Qt.FocusReason.ShortcutFocusReason)
        event.accept()
        return True

    def keyPressEvent(self, event: QtGui.QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self.close_section()
            event.accept()
            return
        super().keyPressEvent(event)

    def closeEvent(self, event):
        # Скрытие панели не закрывает общий ApiClient.
        self.hide()
        event.accept()
