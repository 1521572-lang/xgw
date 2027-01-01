"""Оформление Proton с каталогом, встроенными разделами и семантикой XGW."""
from contextlib import suppress

from xgw.gui import client as api
from xgw.gui import model
from xgw.gui import theme as gui_theme

from .. import theme
from ..qt import Qt, QtCore, QtGui, QtWidgets, Signal
from ..theme.tokens import Metrics, Palette
from ..views.main_window import MainWindow
from .panels import Card, Details, Settings, WidgetBar
from .sidebar import Sidebar, country_name
from .tools_window import ToolsWindow


class XgwWindow(MainWindow):
    closed = Signal()
    sidebar_type = Sidebar
    card_type = Card
    details_type = Details
    widgets_type = WidgetBar
    drawer_type = Settings

    def __init__(self, bridge, login, session_path, **kwargs):
        self.login, self.session_path = login, session_path
        self.theme_choice = "dark"
        self._keyboard_tooltip_widgets: list[QtWidgets.QWidget] = []
        self._sidebar_previous_focus: QtWidgets.QWidget | None = None
        super().__init__(bridge, title="XGW", **kwargs)
        self._keyboard_tooltip = QtWidgets.QLabel(self)
        self._keyboard_tooltip.setObjectName("KeyboardTooltip")
        self._keyboard_tooltip.setTextFormat(Qt.TextFormat.PlainText)
        self._keyboard_tooltip.setWordWrap(True)
        self._keyboard_tooltip.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._keyboard_tooltip.hide()
        QtWidgets.QApplication.instance().focusChanged.connect(self._hide_control_help)
        self.map.enable_selection(country_name)
        self.map.country_clicked.connect(self._reveal_country)
        self.sidebar.markers_changed.connect(self.map.set_markers)
        self.sidebar.set_group("countries")
        self.map.set_markers(self.sidebar._markers or [])
        hints = QtGui.QGuiApplication.styleHints()
        if hasattr(hints, "colorSchemeChanged"):
            hints.colorSchemeChanged.connect(self._system_theme_changed)
        else:
            QtGui.QGuiApplication.instance().paletteChanged.connect(self._system_theme_changed)
        colors = theme.palette()
        self.tools = ToolsWindow(bridge, self, arrow_image=self.combo_arrow(colors))
        self._tools_previous_focus = None
        self._settings_previous_focus = None
        self.tools.close_requested.connect(self._close_tools)
        bridge.section_requested.connect(self.open_section)
        login.finished.connect(self.on_login)

    def _build_shortcuts(self):
        self.shortcuts = []
        for keys, handler in {"Ctrl+F": self.focus_search, "Ctrl+,": self.open_settings,
                              "Ctrl+1": lambda: self._open_section("recent"),
                              "Ctrl+2": lambda: self._open_section("countries"),
                              "Ctrl+3": lambda: self._open_section("subscriptions"),
                              "Escape": self._escape,
                              "F1": self._show_control_help,
                              "F5": lambda: self.bridge.client.poll_soon(0)}.items():
            shortcut = QtGui.QShortcut(QtGui.QKeySequence(keys), self)
            shortcut.activated.connect(handler)
            self.shortcuts.append(shortcut)

    def _open_section(self, group):
        if self.drawer.isVisible() or self.tools.isVisible():
            return
        super()._open_section(group)
        self.sidebar.tree.setFocus()

    def focus_search(self):
        if not self.drawer.isVisible() and not self.tools.isVisible():
            super().focus_search()

    def set_overlay(self, shown: bool) -> None:
        focused = self.focusWidget()
        opening = shown and self.sidebar.compact
        closing = not shown and self._overlay
        if opening:
            self._sidebar_previous_focus = focused
        super().set_overlay(shown)
        if opening and self._overlay and focused is self.sidebar.expand_button:
            self.sidebar.focus_search(select_query=False)
        if closing:
            previous, self._sidebar_previous_focus = self._sidebar_previous_focus, None
            if (
                focused is not None
                and (focused is self.sidebar or self.sidebar.isAncestorOf(focused))
            ):
                self._restore_focus(previous, self.sidebar.expand_button)

    def _reveal_country(self, code):
        if self.sidebar.compact:
            self.set_overlay(True)
        self.sidebar.reveal_country(code)

    def _servers(self, servers):
        # The sidebar owns visible markers, including its source and search filters.
        self._refocus()

    def _hide_control_help(self, *_focus_change) -> None:
        if self._keyboard_tooltip_widgets:
            self._keyboard_tooltip_widgets.clear()
            app = QtWidgets.QApplication.instance()
            if app is not None:
                app.removeEventFilter(self)
        if hasattr(self, "_keyboard_tooltip"):
            self._keyboard_tooltip.hide()

    def eventFilter(self, watched, event):
        kind = event.type()
        hover_help = (
            kind == QtCore.QEvent.Type.ToolTip
            and isinstance(watched, QtWidgets.QWidget)
            and watched.window() is self
            and watched.toolTip()
        )
        if hover_help or (
            watched in self._keyboard_tooltip_widgets
            and (
                kind in (
                    QtCore.QEvent.Type.Hide,
                    QtCore.QEvent.Type.Move,
                    QtCore.QEvent.Type.Resize,
                    QtCore.QEvent.Type.ParentChange,
                )
                or (
                    kind == QtCore.QEvent.Type.ToolTipChange
                    and watched is self._keyboard_tooltip_widgets[0]
                    and watched.toolTip() != self._keyboard_tooltip.text()
                )
            )
        ):
            self._hide_control_help()
        return super().eventFilter(watched, event)

    def _show_control_help(self) -> None:
        self._hide_control_help()
        widget = self.focusWidget()
        if (widget is None or widget.visibleRegion().isEmpty()
                or QtWidgets.QApplication.activePopupWidget() is not None):
            return
        panel = self._active_panel()
        if panel is not None and not panel.isAncestorOf(widget):
            return
        text = widget.toolTip()
        if not text:
            return
        QtWidgets.QToolTip.hideText()
        tip = self._keyboard_tooltip
        tip.setText(text)
        edge = Metrics.EDGE
        tip.setMaximumWidth(min(360, self.width() - 2 * edge))
        tip.adjustSize()
        anchor = widget.mapTo(self, widget.rect().bottomLeft())
        x = max(edge, min(anchor.x(), self.width() - tip.width() - edge))
        y = anchor.y() + 1
        if y + tip.height() + edge > self.height():
            y = widget.mapTo(self, widget.rect().topLeft()).y() - tip.height()
        tip.move(x, max(edge, y))
        # Track the focused control's containers and hover help elsewhere in this window.
        self._keyboard_tooltip_widgets.append(widget)
        container = widget.parentWidget()
        while container is not None and container is not self:
            self._keyboard_tooltip_widgets.append(container)
            container = container.parentWidget()
        QtWidgets.QApplication.instance().installEventFilter(self)
        tip.raise_()
        tip.show()

    def _escape(self):
        if self._keyboard_tooltip.isVisible():
            self._hide_control_help()
            return
        if self.sidebar.hide_details():
            return
        if self.backdrop.isVisible():
            self.close_settings()
        elif hasattr(self, "tools") and self.tools.isVisible():
            self._close_tools()
        else:
            search = self.sidebar.search.edit
            if self.focusWidget() is search and search.text():
                search.clear()
            else:
                super()._escape()

    @staticmethod
    def _system_theme():
        hints = QtGui.QGuiApplication.styleHints()
        if (hasattr(hints, "colorScheme")
                and hints.colorScheme() != QtCore.Qt.ColorScheme.Unknown):
            dark = hints.colorScheme() == QtCore.Qt.ColorScheme.Dark
        else:
            dark = QtGui.QGuiApplication.palette().window().color().lightness() < 128
        return "dark" if dark else "light"

    def _system_theme_changed(self, _scheme):
        if self.theme_choice == "system" and self._system_theme() != theme.palette().name:
            self.apply_theme("system")

    def _settings(self, settings):
        if settings.theme != self.theme_choice:
            self.apply_theme(settings.theme)

    def apply_theme(self, name):
        self.theme_choice = name
        if name == "system":
            name = self._system_theme()
        super().apply_theme(name)
        c = theme.palette()
        self.bridge.settings.theme = self.theme_choice
        self.drawer.sync_theme()
        app = QtWidgets.QApplication.instance()
        app.setProperty("xgw_colors",
                        dict(gui_theme.DARK if c.name == "dark" else gui_theme.LIGHT))
        if hasattr(self, "tools"):
            self.tools.apply_theme(c.name, self.combo_arrow(c))

    def _theme_stylesheet(self, c: Palette, family: str) -> str:
        return super()._theme_stylesheet(c, family) + f"""
            #SidebarPane QListWidget, #SidebarPane QTreeWidget {{
                background: transparent; color: {c.text.qss}; border: 0;
            }}
            #SidebarPane QTreeWidget::item {{ padding: 6px 4px; border-radius: 6px; }}
            #SidebarPane QListWidget::item {{
                padding: 6px 10px; border-radius: 6px; margin: 1px 0;
                border-left: 3px solid transparent;
            }}
            #SidebarPane QListWidget::item:hover {{ background: {c.fill_hover.qss}; }}
            #SidebarPane QListWidget::item:selected {{
                background: {c.fill_selected.qss}; color: {c.text.qss};
                border-left: 3px solid {c.primary.qss}; font-weight: 600;
            }}
            #SidebarPane QTreeWidget::item:selected {{
                background: {c.fill_selected.qss}; color: {c.text.qss};
            }}
            #SidebarPane QPushButton#SidebarPrimary {{
                background: {c.primary.qss}; color: {c.text_on_primary.qss};
                border: none; border-radius: 6px; padding: 7px 10px;
                min-height: 20px; font-weight: 600;
            }}
            #SidebarPane QPushButton#SidebarPrimary:hover {{ background: {c.primary_hover.qss}; }}
            #SidebarPane QPushButton#SidebarPrimary:pressed {{
                background: {c.primary_active.qss};
            }}
            #SidebarPane QPushButton#SidebarPrimary:disabled {{
                background: {c.fill.qss}; color: {c.text_disabled.qss};
            }}
            #SidebarPane QPushButton#SidebarSecondary {{
                background: {c.fill.qss}; color: {c.text.qss};
                border: 1px solid {c.border_weak.qss}; border-radius: 6px;
                padding: 7px 10px; min-height: 20px;
            }}
            #SidebarPane QPushButton#SidebarSecondary:hover {{ background: {c.fill_hover.qss}; }}
            #SidebarPane QPushButton#SidebarSecondary:disabled {{ color: {c.text_disabled.qss}; }}
            #SidebarPane QPushButton#SidebarLink {{
                background: transparent; color: {c.link.qss}; border: none;
                border-radius: 4px; padding: 3px 8px; font-size: 12px; font-weight: 600;
            }}
            #SidebarPane QPushButton#SidebarLink:hover {{ background: {c.fill_hover.qss}; }}
            #SidebarPane QPushButton, #SettingsDrawer QPushButton {{
                background: {c.fill.qss}; color: {c.text.qss};
                border: 1px solid {c.border_weak.qss}; border-radius: 6px; padding: 6px 10px;
            }}
            #SidebarPane QComboBox, #SettingsDrawer QComboBox {{
                background: {c.pane.qss}; color: {c.text.qss};
                border: 1px solid {c.border_weak.qss}; border-radius: 6px;
                padding: 5px 10px; min-height: 20px;
            }}
            #SidebarPane QComboBox:hover, #SidebarPane QComboBox:on,
            #SettingsDrawer QComboBox:hover, #SettingsDrawer QComboBox:on {{
                background: {c.fill_hover.qss};
            }}
            #SidebarPane QComboBox:focus, #SettingsDrawer QComboBox:focus {{
                border-color: {c.border_focus.qss};
            }}
            #SidebarPane QPushButton:hover, QToolButton#XgwTool:hover {{
                background: {c.fill_hover.qss};
            }}
            #SidebarPane QPushButton:disabled {{ color: {c.text_hint.qss}; }}
            QFrame#GatewayDetails {{ background: transparent; border: none; }}
            QFrame#WidgetPane {{ background: {c.bg_norm.alpha(0.97).qss}; }}
            QLabel#CardSubtitle {{ color: {c.text.alpha(0.86).qss}; font-size: 15px;
                font-weight: 500; }}
            QLabel#DrawerTitle {{ font-size: 26px; font-weight: 600; }}
            QLabel#SettingsTitle {{ font-size: 15px; font-weight: 600; }}
            QProgressBar#QuotaBar {{
                border: none; border-radius: 2px; background: {c.fill_active.qss};
            }}
            QProgressBar#QuotaBar::chunk {{ background: {c.link.qss}; border-radius: 2px; }}
            QFrame#GatewayMetric {{
                background: transparent; border: 1px solid transparent; border-radius: 8px;
            }}
            QFrame#GatewayMetric:hover {{
                background: {c.fill_hover.qss}; border-color: {c.border_norm.qss};
            }}
            QLabel#GatewayCaption, QLabel#ZapretNote {{
                color: {c.text_weak.qss}; font-size: 12px; }}
            QLabel#GatewayStatus {{ color: {c.danger.qss}; font-size: 14px; font-weight: 600; }}
            QLabel#GatewayStatus[tone="ok"] {{ color: {c.vpn_green.qss}; }}
            QLabel#GatewayStatus[tone="direct"] {{ color: {c.link.qss}; }}
            QLabel#GatewayStatus[tone="warn"] {{ color: {c.warning.qss}; }}
            QLabel#GatewayStatus[tone="busy"] {{ color: {c.text.qss}; }}
            QLabel#GatewayStatus[tone="bad"] {{ color: {c.danger.qss}; }}
            QLabel#GatewayValue {{ color: {c.text.qss}; font-size: 14px; font-weight: 600; }}
            QToolButton#XgwTool {{
                color: {c.text.qss}; font-size: 12px; border-radius: 6px; padding: 6px 4px;
            }}
            QToolButton#XgwTool[active="true"] {{
                background: {c.fill_selected.qss};
                border: 1px solid {c.primary.alpha(0.55).qss};
            }}
            QLabel#ZapretNote[tone="ok"] {{ color: {c.success.qss}; }}
            QLabel#ZapretNote[tone="bad"] {{ color: {c.danger.qss}; }}
            #SidebarPane QPushButton:focus {{ border: 2px solid {c.border_focus.qss}; }}
            #SettingsDrawer QPushButton#SettingsLink {{
                text-align: left; background: {c.fill.qss}; border: 1px solid transparent;
                border-radius: 6px; padding: 4px;
            }}
            #SettingsDrawer QPushButton#SettingsLink:hover {{
                background: {c.fill_hover.qss}; border-color: {c.border_weak.qss};
            }}
            #SettingsDrawer QPushButton#SettingsLink:focus,
            #SettingsDrawer QToolButton#DrawerClose:focus {{
                border: 2px solid {c.border_focus.qss};
            }}
        """

    def _refocus(self):
        code = self.bridge.map_country()
        if code not in self.map.points:
            code = ""
        if code != self.map.focus_code:
            self.map.set_focus(code)

    def _drawer_rect(self):
        left = Metrics.EDGE
        if self.width() >= Metrics.SIDEBAR_BREAK:
            left += self.sidebar_width + Metrics.EDGE
        return QtCore.QRect(left, Metrics.TITLE_BAR, self.width() - left - Metrics.EDGE,
                            self.height() - Metrics.TITLE_BAR - Metrics.EDGE)

    def open_settings(self, animate=True):
        if not self.backdrop.isVisible():
            self._settings_previous_focus = self.focusWidget()
        self.sidebar.hide_details()
        super().open_settings(animate)
        self.drawer.close_button.setFocus(Qt.FocusReason.OtherFocusReason)

    def close_settings(self) -> None:
        if not self.backdrop.isVisible():
            return
        super().close_settings()
        previous, self._settings_previous_focus = self._settings_previous_focus, None
        fallback = (self.tools.nav_buttons[self.tools.key] if self.tools.isVisible()
                    else self.widgets.settings_button)
        self._restore_focus(previous, fallback)

    def _tools_rect(self):
        return QtCore.QRect(0, Metrics.TITLE_BAR, self.width(),
                            max(1, self.height() - Metrics.TITLE_BAR))

    def _place(self):
        super()._place()
        if hasattr(self, "tools") and self.tools.isVisible():
            self.tools.setGeometry(self._tools_rect())
            self.tools.raise_()
            if self.drawer.isVisible():
                self.backdrop.raise_()
                self.drawer.raise_()

    def _close_tools(self):
        self.tools.hide()
        self.widgets.set_active_section("")
        previous, self._tools_previous_focus = self._tools_previous_focus, None
        self._restore_focus(previous, self.widgets.settings_button)

    @staticmethod
    def _restore_focus(previous: QtWidgets.QWidget | None, fallback: QtWidgets.QWidget) -> None:
        if previous is not None:
            with suppress(RuntimeError):  # Qt мог удалить элемент, пока был открыт раздел.
                if previous.isVisible() and previous.isEnabled():
                    previous.setFocus(Qt.FocusReason.OtherFocusReason)
                    return
        fallback.setFocus(Qt.FocusReason.OtherFocusReason)

    def open_section(self, key):
        from_drawer = self.backdrop.isVisible()
        previous = self.focusWidget()
        self.close_settings()
        if key == "login" or self.bridge.link == api.LINK_AUTH:
            self.login.start()
            return
        if key not in self.tools.nav_buttons:
            return
        if self.tools.isHidden():
            self._tools_previous_focus = self.widgets.settings_button if from_drawer else previous
        self.sidebar.hide_details()
        self.tools.setGeometry(self._tools_rect())
        self.tools.open_section(key)
        self.tools.raise_()
        self.widgets.set_active_section(key)

    def _active_panel(self) -> QtWidgets.QWidget | None:
        if self.backdrop.isVisible():
            return self.drawer
        if self.tools.isVisible():
            return self.tools
        return None

    def keyPressEvent(self, event: QtGui.QKeyEvent) -> None:
        if (event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
                and event.modifiers() in (Qt.KeyboardModifier.NoModifier,
                                          Qt.KeyboardModifier.KeypadModifier)):
            panel = self._active_panel()
            if panel is self.drawer:
                buttons = (self.drawer.close_button, *self.drawer._links)
            elif panel is self.tools:
                buttons = (self.tools.back_button, self.tools.close_button,
                           self.tools.browser_button, *self.tools.nav_buttons.values())
            else:
                buttons = self.widgets.buttons
            button = self.focusWidget()
            if button in buttons and button.isEnabled() and not button.visibleRegion().isEmpty():
                event.accept()
                if not event.isAutoRepeat():
                    button.click()
                return
        super().keyPressEvent(event)

    def focusNextPrevChild(self, forward: bool) -> bool:
        if not hasattr(self, "tools"):
            return super().focusNextPrevChild(forward)
        scope = self._active_panel()
        if scope is self.drawer:
            fallback = self.drawer.close_button
        elif scope is self.tools:
            fallback = self.tools.nav_buttons[self.tools.key]
        elif self.drawer.isVisible():  # Панель ещё уходит с экрана после закрытия.
            scope = self
            fallback = self.widgets.settings_button
        else:
            return super().focusNextPrevChild(forward)
        origin = self.focusWidget() or fallback
        step = (QtWidgets.QWidget.nextInFocusChain if forward
                else QtWidgets.QWidget.previousInFocusChain)
        reason = Qt.FocusReason.TabFocusReason if forward else Qt.FocusReason.BacktabFocusReason
        widget = step(origin)
        while widget is not origin:
            target = widget.focusProxy() or widget
            in_scope = scope.isAncestorOf(target) and (
                scope is not self or not self.drawer.isAncestorOf(target)
            )
            if (in_scope and target is not origin and target.isVisible()
                    and target.isEnabled() and widget.focusPolicy() & Qt.FocusPolicy.TabFocus):
                widget.setFocus(reason)
                if scope is self.drawer and self.drawer.scroll_area.isAncestorOf(target):
                    self.drawer.scroll_area.ensureWidgetVisible(target)
                return True
            widget = step(widget)
        return True

    def on_login(self, session, text):
        if session is None:
            self.bridge.message = text or "Вход отменён"
        else:
            try:
                model.save_session(self.session_path, session)
            except OSError:
                self.bridge.message = "Вход выполнен, но сохранить сеанс не удалось"
            self.bridge.client.set_session(session)
        self.bridge.render()

    def bring_to_front(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def showEvent(self, event):
        super().showEvent(event)
        self.bridge.client.set_visible(not self.isMinimized())

    def resizeEvent(self, event):
        self._hide_control_help()
        super().resizeEvent(event)

    def hideEvent(self, event):
        self._hide_control_help()
        self.bridge.client.set_visible(False)
        self.bridge.clear_wan()
        super().hideEvent(event)

    def closeEvent(self, event):
        self.tools.hide()
        self.bridge.close()
        if self.login.process is not None:
            self.login.process.kill()
        self.closed.emit()
        event.accept()

    def event(self, event: QtCore.QEvent) -> bool:
        if event.type() == QtCore.QEvent.Type.WindowDeactivate:
            self._hide_control_help()
        return super().event(event)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QtCore.QEvent.Type.WindowStateChange:
            self.bridge.client.set_visible(self.isVisible() and not self.isMinimized())
            if self.isMinimized():
                self._hide_control_help()
                self.bridge.clear_wan()
