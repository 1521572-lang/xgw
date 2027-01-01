"""Карточки с действительным состоянием шлюза в стиле Proton VPN для Windows."""
from xgw.gui import client as api
from xgw.gui import listing, model

from .. import theme
from ..components.custom_titlebar import IconLabel
from ..components.status_badge import ProgressRing
from ..core.state import format_speed
from ..qt import Qt, QtCore, QtGui, QtWidgets, Signal
from ..theme import svg_loader
from ..theme.tokens import Metrics
from ..views.connection_card_view import ConnectionCardView, SpeedPanel
from .locations import short_name
from .overview import SECTION_INFO, guard_status, overview, zapret_status
from .sidebar import country_name

SHORTCUTS = ("zapret2", "devices", "traffic", "diagnostics", "extra")


class Card(ConnectionCardView):
    def __init__(self, bridge, parent=None):
        super().__init__(bridge, parent)
        self.title.setTextFormat(Qt.TextFormat.PlainText)
        self.subtitle.setTextFormat(Qt.TextFormat.PlainText)
        self.error_text.setTextFormat(Qt.TextFormat.PlainText)
        self.error_text.setProperty("elide", False)
        self.error_text.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding,
                                      QtWidgets.QSizePolicy.Policy.Preferred)
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle.setMinimumHeight(28)
        self.pill.setTextFormat(Qt.TextFormat.PlainText)
        bridge.gateway_changed.connect(self.refresh)

    def _fit_heading(self):
        space = max(1, self.width() - self.badge.width() - 24)
        self.title.setText(self.title.fontMetrics().elidedText(
            self.title.toolTip(), Qt.TextElideMode.ElideRight, space))
        strip = (self.flags.width() + 8 if not self.flags.isHidden() else 0)
        if not self.pill.isHidden():
            strip += self.pill.sizeHint().width() + 8
        if not self.more.isHidden():
            strip += self.more.sizeHint().width() + 8
        self.subtitle.setText(self.subtitle.fontMetrics().elidedText(
            self.subtitle.toolTip(), Qt.TextElideMode.ElideRight, max(1, self.width() - strip - 8)))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_heading()

    def _connect(self):
        if self.bridge.link == api.LINK_AUTH:
            self.bridge.section_requested.emit("login")
        else:
            self.bridge.power()

    def refresh(self):
        bridge = self.bridge
        power = model.power(bridge.state or None, bridge.stale, acting=bridge.busy)
        country = bridge.map_country()
        standalone = model.standalone_route(bridge.state, bridge.stale)
        if country:
            self.badge.show_flag(country)
        elif standalone:
            self.badge.show_icon("Globe")
        else:
            self.badge.show_icon("Bolt")
        state = bridge.state
        view = overview(state, bridge.stale, bridge.busy)
        mode = (state.get("capture") or {}).get("mode")
        title, subtitle, codes = power.title, power.sub, []
        if bridge.stale:
            title = "Нет свежих данных"
            subtitle = ("Войдите в панель для управления шлюзом" if bridge.link == api.LINK_AUTH
                        else "Ожидается ответ шлюза")
        elif standalone:
            title, subtitle = view.status, view.source
        elif not bridge.busy:
            if mode == "on" and view.tone == "ok":
                title = country_name(country) if country else view.server
                server = short_name(view.server, title) if country and view.server != title else ""
                subtitle = " · ".join(filter(None, (server, view.source)))
            elif mode == "off" and not state.get("pin") and not model.pool_house(state):
                title, subtitle = "Автовыбор сервера", "Выбор сервера после подключения"
                codes = sorted({entry.country for entry in bridge.entries if entry.country
                                and not entry.pool})
                if codes:
                    subtitle = "Страны в каталоге"
        self.flags.set_codes(codes)
        self.more.setText(f"+{len(codes) - 3}" if len(codes) > 3 else "")
        self.more.setVisible(len(codes) > 3)
        self.title.setToolTip(title)
        self.title.setAccessibleName(title)
        self.subtitle.setToolTip(subtitle)
        self.subtitle.setAccessibleName(subtitle)
        if not bridge.stale and standalone == "standalone":
            self.pill.setText("zapret2")
            self.pill.show()
        elif not bridge.stale and mode == "on" and view.tone == "ok" and view.core not in ("", "—"):
            self.pill.setText(view.protocol.upper() or view.core)
            self.pill.show()
        else:
            self.pill.hide()
        self._fit_heading()
        self.info.hide()
        self.cancel_button.hide()
        self.disconnect_button.hide()
        self.connect_button.show()
        auth = bridge.link == api.LINK_AUTH
        self.connect_button.setText("Войти в панель" if auth else
                                    "Ожидание…" if bridge.busy else
                                    "Отключить" if power.pressed else "Подключить")
        variant = "primary" if auth else (
            "cancel" if bridge.busy else ("disconnect" if power.pressed else "primary"))
        if self.connect_button.property("variant") != variant:
            self.connect_button.setProperty("variant", variant)
            self.connect_button.style().unpolish(self.connect_button)
            self.connect_button.style().polish(self.connect_button)
        self.connect_button.setEnabled(auth or power.enabled)
        hint = ("Войти в локальную панель для управления шлюзом." if auth else
                "Включить или выключить текущий режим шлюза. Режим zapret2 выбирается отдельно.")
        self.connect_button.setToolTip(hint)
        self.connect_button.setAccessibleDescription(hint)
        self.error_text.setText(bridge.message)
        self.error.setVisible(bool(bridge.message))


def plain_label(name):
    label = QtWidgets.QLabel()
    label.setObjectName(name)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    label.setMinimumWidth(0)
    return label


class Metric(QtWidgets.QFrame):
    def __init__(self, title, tooltip, parent=None):
        super().__init__(parent)
        self.setObjectName("GatewayMetric")
        self._base_tip = tooltip
        self._detail = tooltip
        self.setAccessibleName(title)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(12, 8, 12, 8)
        box.setSpacing(3)
        self.caption = plain_label("GatewayCaption")
        self.caption.setText(title)
        self.value = plain_label("GatewayValue")
        box.addWidget(self.caption)
        box.addWidget(self.value)
        self.set_value("—")

    def set_caption(self, text):
        self.caption.setText(text)
        self._update_help()

    def set_value(self, text, *, detail=None):
        self.value.setText(text)
        self._detail = self._base_tip if detail is None else detail
        self._update_help()

    def _copyable(self):
        return self.value.text() not in ("", "—")

    def _update_help(self):
        value = self.value.text()
        description = f"{value}\n{self._detail}"
        copyable = self._copyable()
        if copyable:
            description += "\nEnter или щелчок — скопировать значение."
        self.setAccessibleDescription(description)
        self.setToolTip(f"{self.caption.text()}: {description}")
        self.setCursor(
            Qt.CursorShape.PointingHandCursor if copyable else Qt.CursorShape.ArrowCursor,
        )

    def _copy_value(self):
        if self._copyable():
            QtGui.QGuiApplication.clipboard().setText(self.value.text())
            QtWidgets.QToolTip.showText(
                self.mapToGlobal(QtCore.QPoint(12, -8)), "Скопировано", self,
            )

    def keyPressEvent(self, event):
        activation = (
            event.modifiers() in (
                Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.KeypadModifier
            )
            and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space)
        )
        if activation or event.matches(QtGui.QKeySequence.StandardKey.Copy):
            self._copy_value()
            event.accept()
            return
        super().keyPressEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.pos()):
            self._copy_value()
        super().mouseReleaseEvent(event)


class Details(QtWidgets.QFrame):
    def __init__(self, bridge, parent=None):
        super().__init__(parent)
        self.bridge = bridge
        self.setObjectName("GatewayDetails")
        self.setAccessibleName("Текущее соединение шлюза")
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(12, 8, 12, 8)
        box.setSpacing(12)
        heading = QtWidgets.QHBoxLayout()
        heading.setSpacing(8)
        self.icon = IconLabel("LockOpenFilled2", 20, "danger", self)
        self.ring = ProgressRing(self, 20)
        self.ring.hide()
        self.status = plain_label("GatewayStatus")
        self.description = plain_label("StatusDescription")
        heading.addWidget(self.icon)
        heading.addWidget(self.ring)
        heading.addWidget(self.status)
        heading.addWidget(self.description, 1)
        box.addLayout(heading)
        self.grid = QtWidgets.QGridLayout()
        self.grid.setSpacing(8)
        self.speed = Metric("Последний замер", "Последняя проба сервера, не текущая скорость.")
        self.rtt = Metric("Задержка RTT", "Время соединения в последней пробе XGW.")
        self.core = Metric("Ядро сервера", "Ядро, обслуживающее текущий VPN-сервер.")
        self.policy = Metric("При отказе", "Политика доступа, переданная шлюзом.")
        self.cells = (self.core, self.rtt, self.speed, self.policy)
        self.wan = SpeedPanel(self)
        self.wan.unit.setText("Скорость WAN")
        self.wan.hide()
        self.quota = QtWidgets.QFrame(self)
        self.quota.setObjectName("SettingsCard")
        quota_box = QtWidgets.QVBoxLayout(self.quota)
        quota_box.setContentsMargins(14, 8, 14, 8)
        self.quota_title = plain_label("GatewayValue")
        self.quota_title.setSizePolicy(QtWidgets.QSizePolicy.Policy.Ignored,
                                       QtWidgets.QSizePolicy.Policy.Preferred)
        self.quota_value = plain_label("GatewayCaption")
        self.quota_bar = QtWidgets.QProgressBar()
        self.quota_bar.setObjectName("QuotaBar")
        self.quota_bar.setRange(0, 1000)
        self.quota_bar.setTextVisible(False)
        self.quota_bar.setFixedHeight(5)
        for widget in (self.quota_title, self.quota_value, self.quota_bar):
            quota_box.addWidget(widget)
        self.quota.hide()
        bridge.wan_changed.connect(self.show_wan)
        self._wide = None
        self.set_wide(True)
        box.addLayout(self.grid)
        bridge.gateway_changed.connect(self.refresh)
        self.refresh()

    def show_wan(self, reading):
        if reading is None:
            self.wan.graph.clear()
            self.wan.hide()
            b = self.bridge
            self._show_quota(overview(b.state, b.stale, b.busy).subscription)
            return
        sample, (down, up) = reading
        self.wan.setToolTip(f"{sample.device} · за последнюю минуту, включая прямой трафик")
        self.wan.down.setText(format_speed(down))
        self.wan.up.setText(format_speed(up))
        self.wan.graph.push(down, up, at=sample.timestamp / 1e9)
        self.quota.hide()
        self.wan.show()
        self.set_wide(self.window().width() >= Metrics.DETAILS_BREAK)

    def set_wide(self, wide):
        extra = not self.wan.isHidden() or not self.quota.isHidden()
        beside = wide and self.width() >= 640
        layout = (wide, extra, beside)
        if self._wide == layout:
            return
        self._wide = layout
        self.speed.set_caption("Последний замер" if wide else "Замер скорости")
        self.rtt.set_caption("Задержка RTT" if wide else "RTT")
        self.core.set_caption("Ядро сервера" if wide else "Ядро")
        for cell in (*self.cells, self.wan, self.quota):
            self.grid.removeWidget(cell)
        columns = 4 if wide and not extra else 2
        for col in range(4):
            self.grid.setColumnStretch(col, 1 if col < columns else 0)
        for index, cell in enumerate(self.cells):
            self.grid.addWidget(cell, index // columns, index % columns)
        if extra:
            if beside:
                self.grid.setColumnStretch(2, 2)
            for cell in (self.wan, self.quota):
                if beside:
                    self.grid.addWidget(cell, 0, 2, 2, 1)
                else:
                    self.grid.addWidget(cell, 2, 0, 1, 2)
        self.updateGeometry()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.set_wide(self.window().width() >= Metrics.DETAILS_BREAK)

    def _show_quota(self, source):
        available = source and self.wan.isHidden() and source != "manual"
        sub = next((item for item in listing.subscriptions(self.bridge.state)
                    if item.name == source and item.share is not None), None) if available else None
        if sub:
            self.quota_title.setText("Подписка")
            self.quota_title.setToolTip(sub.name)
            self.quota_value.setText(sub.quota)
            self.quota_bar.setValue(round(1000 * sub.share))
        self.quota.setVisible(sub is not None)
        self.set_wide(self.window().width() >= Metrics.DETAILS_BREAK)

    def refresh(self):
        b = self.bridge
        view = overview(b.state, b.stale, b.busy)
        zapret = b.state.get("zapret2") or {}
        direct = zapret.get("without_vpn") and not b.stale
        selective = (view.tone == "ok" and zapret.get("mode") == "selective"
                     and zapret.get("state") == "active" and zapret.get("fresh") is True
                     and zapret.get("policy_matched") is True)
        tone = "warn" if view.warning else view.tone
        self.status.setText(view.warning or ("VPN и zapret2" if selective else view.status))
        self.status.setToolTip(view.warning_detail)
        self.status.setAccessibleDescription(view.warning_detail)
        self.status.setProperty("tone", "direct" if direct and tone == "ok" else tone)
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)
        power = model.power(b.state or None, b.stale, acting=b.busy)
        busy = tone == "busy"
        self.icon.setVisible(not busy)
        self.ring.setVisible(busy)
        icon, ink = ("LockFilled", "vpn_green") if tone == "ok" and not direct else (
            "LockOpenFilled2", "danger")
        if direct or selective:
            icon, ink = "Globe", "link"
        if tone in ("warn", "bad"):
            icon, ink = "ExclamationCircleFilled", "warning" if tone == "warn" else "danger"
        self.icon.set_icon(icon, ink)
        use_overview = b.stale or model.standalone_route(b.state, b.stale)
        description = view.source if use_overview else power.sub
        if selective and not view.warning:
            description = "Для выбранных доменов включён прямой маршрут"
        self.description.setText(f"• {description}" if description else "")
        self.speed.set_value(view.speed)
        self.rtt.set_value(view.rtt)
        self.core.set_value(view.core)
        guard = guard_status(b.state, b.stale)
        self.policy.set_value(guard.text, detail=guard.detail)
        self._show_quota(view.subscription)


class WidgetBar(QtWidgets.QFrame):
    settings_requested = Signal()

    def __init__(self, bridge, parent=None):
        super().__init__(parent)
        self.bridge = bridge
        self.setObjectName("WidgetPane")
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(6, 6, 6, 6)
        box.setSpacing(2)
        self.buttons = []
        self._by_key = {}
        for key in SHORTCUTS:
            title, icon, hint = SECTION_INFO[key]
            button = QtWidgets.QToolButton()
            button.setText(title)
            button.setObjectName("XgwTool")
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            button.setProperty("icon_name", icon)
            button.setProperty("section_key", key)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            button.setToolTip(f"{title}\n{hint}")
            button.setAccessibleDescription(hint)
            button.clicked.connect(lambda _checked=False, section=key:
                                   bridge.section_requested.emit(section))
            box.addWidget(button)
            self.buttons.append(button)
            self._by_key[key] = button
        settings = QtWidgets.QToolButton()
        settings.setText("Настройки")
        settings.setToolTip("Настройки (Ctrl+,)\nОткрыть разделы XGW и сменить тему окна.")
        settings.setAccessibleDescription("Открыть разделы XGW и сменить тему окна.")
        settings.setObjectName("XgwTool")
        settings.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        settings.setProperty("icon_name", "CogWheel")
        settings.setProperty("section_key", "settings")
        settings.setCursor(Qt.CursorShape.PointingHandCursor)
        settings.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        separator = QtWidgets.QFrame(self)
        separator.setObjectName("WidgetSeparator")
        separator.setFixedHeight(1)
        box.addWidget(separator)
        settings.clicked.connect(self.settings_requested)
        box.addWidget(settings)
        self.buttons.append(settings)
        self.settings_button = settings
        self.zapret_note = plain_label("GatewayCaption")
        self.zapret_note.setObjectName("ZapretNote")
        self.zapret_note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.zapret_note.setAccessibleName("Состояние zapret2")
        box.insertWidget(1, self.zapret_note)
        bridge.gateway_changed.connect(lambda: self.refresh(bridge))
        theme.manager().changed.connect(self.retint)
        self.retint()
        self.refresh(bridge)

    def set_active_section(self, key: str) -> None:
        for button in self.buttons:
            active = button.property("section_key") == key and bool(key)
            if button.property("active") != active:
                button.setProperty("active", active)
                button.style().unpolish(button)
                button.style().polish(button)

    def refresh(self, bridge):
        status = zapret_status(bridge.state, bridge.stale)
        self.zapret_note.setText(status.text)
        self.zapret_note.setToolTip(status.detail)
        hint = SECTION_INFO["zapret2"][2]
        self.buttons[0].setToolTip(f"zapret2 · {status.text}\n{hint}\n{status.detail}")
        self.buttons[0].setAccessibleName("zapret2 · " + status.text + ". Открыть управление")
        self.zapret_note.setProperty("tone", status.tone)
        self.zapret_note.style().unpolish(self.zapret_note)
        self.zapret_note.style().polish(self.zapret_note)
        self.retint()

    def retint(self):
        state = getattr(self.bridge, "state", None) or {}
        stale = getattr(self.bridge, "stale", True)
        devices = state.get("devices") or []
        split_on = not stale and any(
            isinstance(item, dict) and (item.get("bypass") or item.get("server"))
            for item in devices)
        art = {
            "Globe": "split-tunneling-standard" if split_on else "split-tunneling-off",
            "CogWheel": "settings",
        }
        for button in self.buttons:
            name = button.property("icon_name")
            size = QtCore.QSize(28, 28)
            if name in art:
                pixmap = svg_loader.illustration(art[name], theme.palette().name, 28)
                button.setIcon(QtGui.QIcon(pixmap))
            else:
                enabled = name == "Bolt" and self.zapret_note.property("tone") == "ok"
                ink = theme.palette().success if enabled else theme.palette().text_weak
                button.setIcon(QtGui.QIcon(svg_loader.icon_pixmap(name, ink, 26)))
            button.setIconSize(size)

    def set_bar_width(self, width):
        self.setFixedWidth(width)
        style = (Qt.ToolButtonStyle.ToolButtonIconOnly if width <= Metrics.WIDGETS_COMPACT
                 else Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        for button in self.buttons:
            button.setToolButtonStyle(style)
            if button is not self.buttons[0]:
                button.setAccessibleName(button.text())
            button.setFixedHeight(40 if width <= Metrics.WIDGETS_COMPACT else 61)
            button.setFixedWidth(self.width() - 14)


class Settings(QtWidgets.QFrame):
    close_requested = Signal()

    def __init__(self, bridge, parent=None):
        super().__init__(parent)
        self.setObjectName("SettingsDrawer")
        self.bridge = bridge
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(20, 16, 20, 16)
        box.setSpacing(10)

        head = QtWidgets.QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        heading = plain_label("DrawerTitle")
        heading.setText("Настройки XGW")
        self.close_button = QtWidgets.QToolButton(self)
        self.close_button.setObjectName("DrawerClose")
        self.close_button.setFixedSize(32, 32)
        self.close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.close_button.setToolTip("Закрыть настройки (Esc)")
        self.close_button.setAccessibleName("Закрыть настройки")
        self.close_button.clicked.connect(self.close_requested)
        head.addWidget(heading)
        head.addStretch(1)
        head.addWidget(self.close_button)
        box.addLayout(head)

        self.scroll_area = QtWidgets.QScrollArea()
        self.scroll_area.setObjectName("DrawerScroll")
        self.scroll_area.setWidgetResizable(True)
        body = QtWidgets.QWidget()
        body.setObjectName("DrawerBody")
        self.scroll_area.setWidget(body)
        box.addWidget(self.scroll_area, 1)
        contents = QtWidgets.QVBoxLayout(body)
        contents.setContentsMargins(4, 12, 4, 12)
        contents.setSpacing(10)
        group_label = plain_label("SectionTitle")
        group_label.setText("Подключение и сеть")
        contents.addWidget(group_label)
        self.grid = QtWidgets.QGridLayout()
        self.grid.setSpacing(8)
        contents.addLayout(self.grid)
        self._columns = 0
        self._links = []
        for section, (title, icon, hint) in SECTION_INFO.items():
            button = QtWidgets.QPushButton(body)
            button.setObjectName("SettingsLink")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setAccessibleName(title)
            button.setAccessibleDescription(hint)
            button.setToolTip(hint)
            button.setMinimumHeight(56)
            button.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding,
                                 QtWidgets.QSizePolicy.Policy.Minimum)
            row = QtWidgets.QHBoxLayout(button)
            row.setContentsMargins(12, 8, 12, 8)
            row.setSpacing(8)
            icon_lbl = IconLabel(icon, 22, "link" if len(self._links) < 3 else "text_weak", button)
            title_lbl = plain_label("SettingsTitle")
            title_lbl.setText(title)
            chevron = IconLabel("ChevronRight", 16, "text_hint", button)
            for label in (icon_lbl, title_lbl, chevron):
                label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
                row.addWidget(label, int(label is title_lbl))
            button.clicked.connect(lambda _checked=False, key=section:
                                   bridge.section_requested.emit(key))
            self._links.append(button)
        self._arrange()
        contents.addSpacing(10)
        section_lbl = plain_label("SectionTitle")
        section_lbl.setText("Оформление")
        contents.addWidget(section_lbl)

        theme_card = QtWidgets.QFrame(self)
        theme_card.setObjectName("SettingsCard")
        theme_row = QtWidgets.QHBoxLayout(theme_card)
        theme_row.setContentsMargins(14, 10, 14, 10)
        theme_row.setSpacing(12)
        theme_lbl = plain_label("SettingsTitle")
        theme_lbl.setText("Тема окна")
        self.theme = QtWidgets.QComboBox(theme_card)
        self.theme.setObjectName("SettingsCombo")
        self.theme.setAccessibleName("Тема оформления")
        self.theme.setToolTip("Выбрать светлую, тёмную или системную тему.")
        self.theme.addItem("Как в системе", "system")
        self.theme.addItem("Тёмная", "dark")
        self.theme.addItem("Светлая", "light")
        self.theme.activated.connect(lambda _index: bridge.request_settings(
            theme=self.theme.currentData()))
        theme_row.addWidget(theme_lbl, 1)
        theme_row.addWidget(self.theme)
        contents.addWidget(theme_card)
        contents.addStretch(1)

        theme.manager().changed.connect(self.sync_theme)
        theme.manager().changed.connect(self._retint)
        self._retint()
        self.sync_theme()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._arrange()

    def _arrange(self):
        columns = 3 if self.width() >= 645 else 2 if self.width() >= 560 else 1
        if columns == self._columns:
            return
        self._columns = columns
        for button in self._links:
            self.grid.removeWidget(button)
        for i in range(3):
            self.grid.setColumnStretch(i, int(i < columns))
        for index, button in enumerate(self._links[:-1]):
            self.grid.addWidget(button, index // columns, index % columns)
        self.grid.addWidget(self._links[-1], (len(self._links) - 1) // columns, 0, 1, columns)

    def _retint(self):
        self.close_button.setIcon(svg_loader.load_svg_icon(
            "Cross", theme.palette().text.hex, QtCore.QSize(16, 16)))
        self.close_button.setIconSize(QtCore.QSize(16, 16))

    def sync_theme(self):
        # CLI и меню могут переопределить настройку моста до показа шторки.
        self.theme.setCurrentIndex(max(0, self.theme.findData(self.bridge.settings.theme)))
