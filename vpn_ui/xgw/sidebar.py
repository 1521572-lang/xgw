"""Подписки над серверами. Просмотр и выбор маршрута — разные действия."""
from __future__ import annotations

from functools import lru_cache

from xgw.gui import listing, model

from .. import theme
from ..qt import Qt, QtCore, QtGui, QtWidgets, Signal
from ..theme import svg_loader
from ..theme.tokens import Metrics
from ..views.sidebar_view import NavButton, SearchBox
from .catalog import MOBILE, POOL, Source, filtered
from .locations import Locations
from .overview import SECTION_INFO

GROUPS = (
    ("recent", "Недавние", "Clock"),
    ("countries", "Страны", "Earth"),
    ("subscriptions", "Подписки", "Servers"),
)
GROUP_HINTS = {
    "search": "Найти страну или сервер в текущем источнике.",
    "recent": "Показать серверы, к которым подключались в этом сеансе.",
    "countries": "Сгруппировать серверы по странам.",
    "subscriptions": "Выбрать источник и посмотреть его серверы в таблице.",
}


@lru_cache(maxsize=256)
def country_name(code: str) -> str:
    # Qt возвращает английские имена; распространённые страны интерфейса переводим.
    localized = {
        "AT": "Австрия", "AU": "Австралия", "BE": "Бельгия", "CA": "Канада",
        "CH": "Швейцария", "CZ": "Чехия", "DE": "Германия", "DK": "Дания",
        "EE": "Эстония", "ES": "Испания", "FI": "Финляндия", "FR": "Франция",
        "GB": "Великобритания", "HK": "Гонконг", "IE": "Ирландия", "IL": "Израиль",
        "IN": "Индия", "IT": "Италия", "JP": "Япония", "KR": "Южная Корея",
        "KZ": "Казахстан", "LT": "Литва", "LV": "Латвия", "NL": "Нидерланды",
        "NO": "Норвегия", "PL": "Польша", "RU": "Россия", "SE": "Швеция",
        "SG": "Сингапур", "TR": "Турция", "UA": "Украина", "US": "США",
    }
    if code in localized:
        return localized[code]
    territory = QtCore.QLocale.codeToTerritory(code)
    if territory.value == 0:
        return code or "Страна неизвестна"
    return QtCore.QLocale.territoryToString(territory)


class ServerDetails(QtWidgets.QFrame):
    """Карточка над картой, привязанная к строке списка."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("ServerDetails")
        self.setAccessibleName("Сведения о сервере")
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(16, 14, 16, 14)
        box.setSpacing(6)
        self.title = self._label("ServerDetailsTitle")
        self.metrics = self._label("ServerDetailsMetrics")
        self.body = self._label("ServerDetailsBody")
        for label in (self.title, self.metrics, self.body):
            box.addWidget(label)
        self.slide = QtCore.QPropertyAnimation(self, b"pos", self)
        self.slide.setDuration(130)
        self.slide.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self.hide()
        theme.manager().changed.connect(self.retint)
        self.retint()

    def _label(self, name):
        label = QtWidgets.QLabel(self)
        label.setObjectName(name)
        label.setWordWrap(True)
        label.setTextFormat(Qt.TextFormat.PlainText)
        return label

    def retint(self):
        c = theme.palette()
        bg = c.bg_weak.qss if c.name == 'dark' else c.bg_norm.qss
        self.setStyleSheet(f"""
            QFrame#ServerDetails {{ background: {bg};
                border: 1px solid {c.border_norm.qss}; border-radius: 10px; }}
            QFrame#ServerDetails QLabel {{ color: {c.text.qss}; background: transparent; }}
            QLabel#ServerDetailsTitle {{ font-size: 14px; font-weight: 600; }}
            QLabel#ServerDetailsMetrics {{
                color: {c.link.qss}; font-size: 12px; font-weight: 600;
            }}
            QLabel#ServerDetailsBody {{ color: {c.text_weak.qss}; font-size: 12px; }}
        """)

    def place(self, item, anchor, animate):
        bounds = self.parentWidget().rect().adjusted(8, 38, -8, -8)
        left, right = anchor.left() - bounds.left(), bounds.right() - anchor.right()
        room = right if right >= 230 or right >= left else left
        width = min(340, max(180, room - 8))
        self.setFixedWidth(width)
        self.title.setText(item.name)
        metric = (f"Задержка пробы {model.ms_text(item.delay)}" if item.pool
                  else f"Рейтинг {rating_text(item.rating)}")
        self.metrics.setText(
            f"{country_name(item.country)} · {model.mbps_text(item.speed)} · {metric}"
        )
        self.body.setText(item.detail)
        # QLabel с переносом рассчитывает высоту по реальной ширине, а не sizeHint.
        padding = self.layout().contentsMargins()
        text_width = width - padding.left() - padding.right() - 2
        for label in (self.title, self.metrics, self.body):
            label.setMinimumHeight(label.heightForWidth(text_width))
        self.layout().activate()
        self.resize(width, self.layout().totalMinimumSize().height())
        x = anchor.right() + 8 if room == right else anchor.left() - width - 8
        x = max(bounds.left(), min(x, bounds.right() - width + 1))
        y = max(bounds.top(), min(anchor.top(), bounds.bottom() - self.height() + 1))
        target = QtCore.QPoint(x, y)
        self.slide.stop()
        if animate:
            start = max(bounds.left(), x - 10)
            if x > anchor.right():
                start = max(start, anchor.right() + 1)
            self.move(start, y)
        else:
            self.move(target)
        self.show()
        self.raise_()
        if animate:
            self.slide.setStartValue(self.pos())
            self.slide.setEndValue(target)
            self.slide.start()


def rating_text(value):
    return "—" if value is None else f"{value:.2f}".replace(".", ",")


class _OtherSubscription(QtWidgets.QPushButton):
    """Keep the other configured subscription visible when the picker is closed."""

    def __init__(self):
        super().__init__()
        self.source_id = ""
        self._label = ""
        self.setObjectName("SidebarLink")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Ignored, QtWidgets.QSizePolicy.Policy.Fixed)
        self.setAutoDefault(False)
        self.hide()

    def set_target(self, source: Source | None):
        identifier = source.id if source else ""
        if self.source_id != identifier:
            # A refresh during a press must not redirect the click to a different source.
            self.setDown(False)
            self.source_id = identifier
        label = f"{source.position} · {source.name}" if source else ""
        if label != self._label:
            self._label = label
            self.setAccessibleName(f"Выбрать подписку {label}" if label else "")
            self.setToolTip(self.accessibleName())
            self._fit_label()
        self.setVisible(source is not None)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_label()

    def _fit_label(self):
        text = self.fontMetrics().elidedText(
            self._label, Qt.TextElideMode.ElideRight, max(0, self.width() - 32))
        self.setText(text.replace("&", "&&"))


class Sidebar(QtWidgets.QFrame):
    expand_requested = Signal()
    activated = Signal()
    markers_changed = Signal(list)

    def __init__(self, bridge, parent=None):
        super().__init__(parent)
        self.bridge = bridge
        self.compact = False
        self.group = "subscriptions"
        self._markers = None
        self._key = None
        self._sources_key: tuple[Source, ...] | None = None
        self._source = ""
        self._preview = ""
        self._details_locked = False
        self._rows = {}
        self._sort_column = 0
        self._descending = False
        self._pool_source = False
        self._mobile_source = False
        self._inactive_source_sort = (2, False)
        self._subscription_filter = 1
        self.info = ServerDetails(parent)
        self.info.installEventFilter(self)
        self.hover_timer = QtCore.QTimer(self, singleShot=True, interval=160)
        self.hover_timer.timeout.connect(self._open_hover)
        self.leave_timer = QtCore.QTimer(self, singleShot=True, interval=160)
        self.leave_timer.timeout.connect(self._close_hover)
        self._hovered = ""
        self.setObjectName("SidebarPane")
        self.stack = QtWidgets.QStackedLayout(self)
        self.stack.setContentsMargins(0, 0, 0, 0)
        page = QtWidgets.QWidget()
        column = QtWidgets.QVBoxLayout(page)
        column.setContentsMargins(12, 12, 12, 12)
        column.setSpacing(4)
        self.search = SearchBox(page)
        self.search.edit.setPlaceholderText("Страна или сервер")
        self.search.edit.textChanged.connect(self.render)
        self.search.edit.installEventFilter(self)
        column.addWidget(self.search)
        self.nav = {}
        self.shortcuts = []
        nav_box = QtWidgets.QGridLayout()
        nav_box.setHorizontalSpacing(2)
        nav_box.setVerticalSpacing(0)
        nav_box.setColumnStretch(0, 1)
        for index, (key, text, icon) in enumerate(GROUPS):
            button = NavButton(text, icon, page)
            button.setToolTip(GROUP_HINTS[key])
            button.setAccessibleDescription(GROUP_HINTS[key])
            button.setChecked(key == self.group)
            button.clicked.connect(lambda _checked=False, group=key: self.set_group(group))
            self.nav[key] = button
            nav_box.addWidget(button, index, 0, Qt.AlignmentFlag.AlignLeft)
            shortcut = QtWidgets.QLabel(f"Ctrl + {index + 1}")
            shortcut.setObjectName("HotkeyLabel")
            self.shortcuts.append(shortcut)
            nav_box.addWidget(shortcut, index, 1, Qt.AlignmentFlag.AlignRight)
        column.addLayout(nav_box)
        self.source_picker = QtWidgets.QComboBox()
        self.source_picker.setAccessibleName("Текущий источник серверов")
        self.source_picker.setMinimumContentsLength(5)
        self.source_picker.setSizeAdjustPolicy(
            QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.source_picker.activated.connect(lambda index: self.sources.setCurrentRow(index))
        column.addWidget(self.source_picker)
        self.other_subscription = _OtherSubscription()
        self.other_subscription.clicked.connect(self._select_other_subscription)
        column.addWidget(self.other_subscription)
        self.source_header = QtWidgets.QWidget()
        head = QtWidgets.QHBoxLayout(self.source_header)
        head.setContentsMargins(0, 0, 0, 0)
        self.source_title = QtWidgets.QLabel("Источники")
        self.source_title.setObjectName("ListHeader")
        head.addWidget(self.source_title)
        head.addStretch()
        manage = QtWidgets.QPushButton("Изменить")
        manage.setObjectName("SidebarLink")
        manage.setCursor(Qt.CursorShape.PointingHandCursor)
        manage.setAccessibleName("Изменить подписки")
        manage.setToolTip(SECTION_INFO["subscriptions"][2])
        manage.clicked.connect(lambda: bridge.section_requested.emit("subscriptions"))
        head.addWidget(manage)
        column.addWidget(self.source_header)
        self.sources = QtWidgets.QListWidget()
        self.sources.setAccessibleName("Подписки и источники серверов")
        self.sources.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.sources.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.sources.currentItemChanged.connect(self.source_changed)
        column.addWidget(self.sources)
        self.source_note = QtWidgets.QLabel()
        self.source_note.setObjectName("GatewayCaption")
        self.source_note.setWordWrap(True)
        self.source_note.setTextFormat(Qt.TextFormat.PlainText)
        self.source_note.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.source_note.installEventFilter(self)
        column.addWidget(self.source_note)
        self.mobile_toggle = QtWidgets.QPushButton()
        self.mobile_toggle.setObjectName("SidebarLink")
        self.mobile_toggle.setToolTip("Общее разрешение для мобильных списков всех подписок.")
        self.mobile_toggle.clicked.connect(self._toggle_mobile)
        self.mobile_toggle.hide()
        column.addWidget(self.mobile_toggle)
        self.filter = QtWidgets.QTabBar()
        self.filter.setObjectName("ServerFilter")
        self.filter.setDrawBase(False)
        self.filter.setExpanding(False)
        self.filter.setUsesScrollButtons(True)
        for title, value in (("Все", "all"), ("Отвечают", "responding"), ("Выбранные", "chosen")):
            self.filter.setTabData(self.filter.addTab(title), value)
        self._responding_tab = self.filter.addTab("Отвечают")
        self.filter.setTabData(self._responding_tab, "responding")
        self.filter.setTabToolTip(self._responding_tab,
                                  "Серверы со свежим замером задержки шлюзом.")
        self.filter.setTabVisible(self._responding_tab, False)
        self.filter.setTabToolTip(1, "Живые участники и запасные со свежей успешной проверкой.")
        self.filter.setCurrentIndex(self._subscription_filter)
        self.filter.setAccessibleName("Состояние серверов")
        self.filter.currentChanged.connect(self.render)
        column.addWidget(self.filter)
        self.order_bar = QtWidgets.QWidget()
        order = QtWidgets.QHBoxLayout(self.order_bar)
        order.setContentsMargins(6, 0, 0, 0)
        self.count = QtWidgets.QLabel()
        self.count.setObjectName("GatewayCaption")
        self.sort = QtWidgets.QPushButton()
        self.sort.setObjectName("SidebarLink")
        self.sort.setToolTip("Выбрать порядок сортировки. Повторный выбор меняет направление.")
        menu = QtWidgets.QMenu(self.sort)
        for index, name in enumerate(("По названию", "По скорости", "По рейтингу")):
            menu.addAction(name, lambda _checked=False, col=index: self.sort_by_column(col))
        self.sort.setMenu(menu)
        order.addWidget(self.count, 1)
        order.addWidget(self.sort)
        column.addWidget(self.order_bar)
        self.locations = Locations(country_name)
        self.locations.enter_pressed.connect(self.details)
        column.addWidget(self.locations, 1)
        self.servers = QtWidgets.QTreeWidget()
        self.servers.setHeaderLabels(["Серверы", "Мбит/с", "Рейтинг"])
        self.servers.setRootIsDecorated(False)
        self.servers.setColumnCount(3)
        self.servers.header().setSectionsClickable(True)
        self.servers.header().setSectionsMovable(False)
        self.servers.header().setSortIndicatorShown(False)
        self.servers.header().setIconSize(QtCore.QSize(12, 12))
        self.servers.header().sectionClicked.connect(self.sort_by_column)
        self.servers.header().setMinimumSectionSize(55)
        self.servers.header().setStretchLastSection(False)
        self.servers.header().setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.servers.header().setSectionResizeMode(
            1, QtWidgets.QHeaderView.ResizeMode.Fixed)
        self.servers.header().setSectionResizeMode(
            2, QtWidgets.QHeaderView.ResizeMode.Fixed)
        self.servers.setAllColumnsShowFocus(True)
        self.servers.setUniformRowHeights(True)
        self.servers.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.servers.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.servers.setMouseTracking(True)
        self._viewports = (self.servers.viewport(), self.locations.viewport())
        for viewport in self._viewports:
            viewport.installEventFilter(self)
        self.servers.setAccessibleName("Серверы выбранной подписки")
        self.servers.setTextElideMode(Qt.TextElideMode.ElideRight)
        for tree in (self.servers, self.locations):
            tree.installEventFilter(self)
            tree.itemClicked.connect(self.details)
            if tree is self.servers:
                tree.itemActivated.connect(self.details)
            tree.itemEntered.connect(self._row_entered)
            tree.currentItemChanged.connect(self.controls)
            tree.verticalScrollBar().valueChanged.connect(self._scroll_changed)
        column.addWidget(self.servers, 1)
        self.empty = QtWidgets.QLabel()
        self.empty.setTextFormat(Qt.TextFormat.PlainText)
        self.empty.setWordWrap(True)
        column.addWidget(self.empty)
        self.choose = QtWidgets.QPushButton("Выбрать сервер")
        self.choose.setObjectName("SidebarPrimary")
        self.choose.setToolTip("Открыть подтверждение выбора выделенного сервера.")
        self.choose.setCursor(Qt.CursorShape.PointingHandCursor)
        self.choose.clicked.connect(self.choose_current)
        self.auto = QtWidgets.QPushButton("Автовыбор XGW")
        self.auto.setObjectName("SidebarSecondary")
        self.auto.setCursor(Qt.CursorShape.PointingHandCursor)
        self.auto.setToolTip("Вернуть выбор серверов демону. "
                             "Фильтр подписки не ограничивает автовыбор.")
        self.auto.clicked.connect(lambda: bridge.automatic(self._source))
        # Both labels need the full sidebar width when the pane is narrow.
        actions = QtWidgets.QVBoxLayout()
        actions.addWidget(self.choose)
        actions.addWidget(self.auto)
        column.addLayout(actions)
        self.stack.addWidget(page)
        compact = QtWidgets.QWidget()
        buttons = QtWidgets.QVBoxLayout(compact)
        buttons.setContentsMargins(6, 12, 6, 6)
        self.expand_button = QtWidgets.QPushButton()
        self.expand_button.setObjectName("CompactExpand")
        self.expand_button.setFixedSize(36, 36)
        self.expand_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.expand_button.setAccessibleName("Показать подписки и серверы")
        self.expand_button.setToolTip("Показать подписки и серверы")
        self.expand_button.clicked.connect(self.expand_requested)
        buttons.addWidget(self.expand_button, 0, Qt.AlignmentFlag.AlignHCenter)
        self.compact_nav = {}
        for key, text, icon in (("search", "Поиск", "Magnifier"), *GROUPS):
            button = QtWidgets.QPushButton()
            button.setObjectName("CompactExpand")
            button.setFixedSize(36, 36)
            button.setIconSize(QtCore.QSize(18, 18))
            button.setProperty("icon_name", icon)
            button.setAccessibleName(text)
            button.setToolTip(f"{text}\n{GROUP_HINTS[key]}")
            button.setAccessibleDescription(GROUP_HINTS[key])
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setCheckable(key != "search")
            button.clicked.connect(lambda _checked=False, group=key: self._expand(group))
            buttons.addWidget(button, 0, Qt.AlignmentFlag.AlignHCenter)
            self.compact_nav[key] = button
        buttons.addStretch(1)
        self.stack.addWidget(compact)
        bridge.gateway_changed.connect(self.render)
        theme.manager().changed.connect(self.retint)
        self.set_group(self.group)
        self.retint()

    @property
    def tree(self):
        return self.servers if self.group == "subscriptions" else self.locations

    def _expand(self, group):
        self.expand_requested.emit()
        if group == "search":
            self.focus_search()
        else:
            self.set_group(group)
            self.tree.setFocus()

    def set_group(self, key):
        self.hide_details()
        self.group = key
        for group, button in self.nav.items():
            button.setChecked(group == key)
            self.compact_nav[group].setChecked(group == key)
        legacy = key == "subscriptions"
        self.source_picker.setVisible(not legacy)
        self.sources.setVisible(legacy)
        self.source_header.setVisible(legacy)
        self.servers.setVisible(legacy)
        self.locations.setVisible(not legacy)
        self.order_bar.setVisible(not legacy)
        self.sort.setVisible(key == "countries")
        self.locations.setAccessibleName(self.nav[key].text())
        self._key = None
        self.render()

    def reveal_country(self, code):
        self.search.edit.clear()
        if self._pool_source:
            self.filter.setCurrentIndex(self._responding_tab)
        self.set_group("countries")
        self.locations.reveal(code)

    def set_compact(self, compact):
        changed = compact != self.compact
        if compact and changed:
            self.hide_details()
        self.compact = compact
        self.stack.setCurrentIndex(1 if compact else 0)
        if changed:
            self._fit_source_note()
        overlay = not compact and self.window().width() < Metrics.SIDEBAR_BREAK
        if self.property("overlay") != overlay:
            self.setProperty("overlay", overlay)
            self.style().unpolish(self)
            self.style().polish(self)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        for shortcut in self.shortcuts:
            shortcut.setVisible(self.width() >= 230)
        self._fit_source_note()

    def _fit_source_note(self):
        if self.compact:
            return
        margins = self.stack.widget(0).layout().contentsMargins()
        width = self.contentsRect().width() - margins.left() - margins.right()
        if width > 0:
            # QLabel includes its current minimum in heightForWidth(). Clear it so a
            # wider pane or a shorter description can shrink the label again.
            self.source_note.setMinimumHeight(0)
            self.source_note.setFixedHeight(max(0, self.source_note.heightForWidth(width)))

    def retint(self):
        c = theme.palette()
        self.setStyleSheet(f"""
            QFrame#SidebarPane {{ background: {c.bg_norm.alpha(0.97).qss};
                border: 1px solid {c.border_weak.qss}; border-radius: {Metrics.PANE_RADIUS}px; }}
            QFrame#SidebarPane[overlay="true"] {{ background: {c.bg_norm.qss}; }}
            QTabBar#ServerFilter::tab {{ background: transparent; color: {c.text_weak.qss};
                padding: 6px 8px; border-bottom: 2px solid transparent; font-size: 13px; }}
            QTabBar#ServerFilter::tab:selected {{ color: {c.text.qss}; font-weight: 600;
                border-color: {c.primary.qss}; }}
            QTabBar#ServerFilter::tab:hover {{ background: {c.fill_hover.qss};
                color: {c.text.qss}; }}
            QTabBar#ServerFilter:focus {{ border: 1px solid {c.border_focus.qss}; }}
            QFrame#SidebarPane QTreeWidget::item {{ padding: 4px 4px; border-radius: 6px; }}
            QFrame#SidebarPane QTreeWidget::item:hover {{ background: {c.fill_hover.qss}; }}
            QFrame#SidebarPane QTreeWidget::item:selected {{ background: {c.fill_selected.qss};
                color: {c.text.qss}; }}
            QFrame#SidebarPane QHeaderView {{ background: {c.bg_norm.qss}; }}
            QFrame#SidebarPane QHeaderView::section {{ background: {c.bg_norm.qss};
                color: {c.text_weak.qss}; border: none;
                border-bottom: 1px solid {c.border_weak.qss};
                padding: 6px 3px; font-size: 12px; font-weight: 600; }}
            QFrame#SidebarPane QHeaderView::section:hover {{ background: {c.fill_hover.qss};
                color: {c.text.qss}; }}
            QTreeWidget#Locations {{ border: 0; background: transparent; color: {c.text.qss}; }}
            QTreeWidget#Locations::item {{ padding: 3px 4px; border-radius: 5px; }}
            QPushButton#SidebarLink::menu-indicator {{ image: none; width: 0; }}
            QPushButton#CompactExpand {{ background: {c.fill.qss}; border: none;
                border-radius: 6px; padding: 0; }}
            QPushButton#CompactExpand:hover {{ background: {c.fill_hover.qss}; }}
            QPushButton#CompactExpand:checked {{ background: {c.fill_selected.qss}; }}
        """)
        self.expand_button.setIcon(svg_loader.load_svg_icon(
            "Hamburger", c.text_weak.hex, QtCore.QSize(16, 16)))
        self.expand_button.setIconSize(QtCore.QSize(16, 16))
        for button in self.compact_nav.values():
            button.setIcon(svg_loader.load_svg_icon(
                button.property("icon_name"), c.text.hex, button.iconSize()))
        self.size_metric_columns()
        self.update_headings(self.servers.topLevelItemCount())
        self._fit_source_note()
        self._key = None
        self.render()

    def size_metric_columns(self):
        header = self.servers.header()
        font = QtGui.QFont(header.font())
        font.setPixelSize(12)
        labels = QtGui.QFontMetrics(font)
        value_width = self.servers.fontMetrics().horizontalAdvance("999999,99") + 8
        # Reserve the same space for the sort icon in both states.
        extra_metric = "Задержка" if self._pool_source else "Рейтинг"
        for column, title in enumerate(("Мбит/с", extra_metric), start=1):
            header.resizeSection(column, max(value_width, labels.horizontalAdvance(title) + 32))

    def update_headings(self, count):
        palette = theme.palette()
        key = (count, self._sort_column, self._descending, palette.name, self._pool_source)
        if key == getattr(self, "_heading_key", None):
            return
        self._heading_key = key
        header = self.servers.headerItem()
        icon_name = "ChevronDownFilled" if self._descending else "ChevronUpFilled"
        direction = "По убыванию" if self._descending else "По возрастанию"
        marker = QtGui.QIcon(svg_loader.icon_pixmap(icon_name, palette.text, 12))
        extra_metric = "Задержка" if self._pool_source else "Рейтинг"
        for column, title in enumerate((f"Серверы ({count})", "Мбит/с", extra_metric)):
            active = column == self._sort_column
            header.setText(column, title)
            header.setIcon(column, marker if active else QtGui.QIcon())
            header.setToolTip(column, f"{title} · {direction}" if active else title)

    def sort_by_column(self, column):
        if column not in (0, 1, 2):
            return
        descending = column == 1 or (column == 2 and not self._pool_source)
        self._descending = not self._descending if column == self._sort_column else descending
        self._sort_column = column
        self.render()

    def focus_search(self, *, select_query: bool = True):
        self.search.edit.setFocus(Qt.FocusReason.ShortcutFocusReason)
        if select_query:
            self.search.edit.selectAll()

    def _toggle_mobile(self):
        if self._source != MOBILE or self.bridge.stale or self.bridge.busy:
            return
        on = self.bridge.state.get("mobile_lists") is not True
        session = self.bridge.client.session
        if on:
            buttons = QtWidgets.QMessageBox.StandardButton
            result = QtWidgets.QMessageBox.question(
                self, listing.MOBILE_TITLE, listing.MOBILE_CONFIRM,
                buttons.Yes | buttons.Cancel, buttons.Cancel,
            )
            if result != buttons.Yes:
                return
        if (self._source == MOBILE and self.bridge.client.session == session
                and self.bridge.state.get("mobile_lists") is not on):
            self.bridge.send("mobile-lists", {"on": on, "confirmed": on})

    def _select_other_subscription(self):
        target = self.other_subscription.source_id
        if target:
            index = self.source_picker.findData(target)
            if index >= 0:
                self.sources.setCurrentRow(index)

    def source_changed(self, current, _previous=None):
        self.hide_details()
        self._source = current.data(Qt.ItemDataRole.UserRole) if current else ""
        self.bridge.pool_visible = self._source == POOL
        self.search.edit.clear()
        self.render()
        if self.bridge.pool_visible:
            self.bridge.fetch_pool()

    def current_entry(self):
        return self._entry(self._id(self.tree.currentItem()))

    @staticmethod
    def _id(row):
        return (row.data(0, Qt.ItemDataRole.UserRole) or "") if row else ""

    def _entry(self, identifier):
        return next((item for item in self.bridge.entries if item.id == identifier), None)

    def controls(self, *_args):
        focused = QtWidgets.QApplication.focusWidget()
        item = self.current_entry()
        self.choose.setEnabled(bool(item and item.choosable and self.bridge.can_select))
        self.auto.setEnabled(self.bridge.can_select)
        if (focused is self.tree and not self.tree.topLevelItemCount()
                and self.search.edit.text().strip()):
            self.focus_search(select_query=False)
        elif focused in (self.choose, self.auto) and not focused.isEnabled():
            if self.tree.topLevelItemCount():
                self.tree.setFocus(Qt.FocusReason.OtherFocusReason)
            else:
                self.focus_search(select_query=False)

    def choose_current(self):
        item = self.current_entry()
        if item:
            self.select(item)

    def _pool_confirmation_context(
        self,
    ) -> tuple[tuple[str, str] | None, bool, tuple[str, ...], str]:
        state = self.bridge.state
        selection = listing.pool_selection(state)
        flow = model.pool_flow(state) or {}
        whole_house = bool(flow.get("all"))
        devices = flow.get("devices")
        addresses = (
            tuple(sorted(ip for ip in devices if isinstance(ip, str)))
            if not whole_house and isinstance(devices, list) else ()
        )
        pin = (state.get("free_pool") or {}).get("pin") or ""
        # Очередной замер не меняет подтверждённый режим, регион и охват трафика.
        return selection[:2] if selection else None, whole_house, addresses, pin

    def select(self, item):
        if not item.choosable or not self.bridge.can_select:
            return
        pool_context = None
        if item.pool:
            pool_context = self._pool_confirmation_context()
            _, whole_house, devices, pin = pool_context
            if whole_house:
                action = "Выбрать сервер бесплатного пула для всего дома?"
            elif devices:
                action = "Выбрать сервер бесплатного пула для назначенных устройств?"
            else:
                action = "Выбрать сервер бесплатного пула для его текущей области трафика?"
        else:
            pin = self.bridge.state.get("pin")
            action = "Закрепить этот сервер в шлюзе?"
        box = QtWidgets.QMessageBox(self)
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setWindowTitle("Выбрать сервер")
        source = next((source.name for source in self.bridge.sources if source.id == item.source),
                      "")
        notice = "Текущий ручной выбор будет заменён." if pin else ""
        if pin and not item.pool:
            notice += " При выборе на 10 минут шлюз после истечения срока вернётся к автовыбору."
        details = (item.name, source, country_name(item.country), action, notice)
        box.setText("\n".join(filter(None, details)))
        accept_role = QtWidgets.QMessageBox.ButtonRole.AcceptRole
        timed = None if item.pool else box.addButton("На 10 минут", accept_role)
        accept = box.addButton("Выбрать" if item.pool else "Бессрочно", accept_role)
        cancel = box.addButton("Отмена", QtWidgets.QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(cancel)
        box.setEscapeButton(cancel)
        c = theme.palette()
        box.setStyleSheet(f"""
            QMessageBox {{ background: {c.bg_weak.qss if c.name == 'dark' else c.bg_norm.qss};
                color: {c.text.qss}; }}
            QMessageBox QLabel {{ color: {c.text.qss}; background: transparent; }}
            QMessageBox QPushButton {{ background: {c.fill.qss}; color: {c.text.qss};
                border: 1px solid {c.border_weak.qss}; border-radius: 6px;
                padding: 6px 14px; min-width: 84px; }}
            QMessageBox QPushButton:hover {{ background: {c.fill_hover.qss};
                border-color: {c.border_norm.qss}; }}
            QMessageBox QPushButton:focus {{ border: 2px solid {c.border_focus.qss}; }}
        """)
        box.exec()
        button = box.clickedButton()
        temporary = timed is not None and button is timed
        if not temporary and button is not accept:
            return
        current = self._entry(item.id)
        if (not self.bridge.can_select or current is None or not current.choosable
                or (item.pool and self._pool_confirmation_context() != pool_context)
                or (not item.pool and self.bridge.state.get("pin") != pin)
                or (current.source, current.name, current.country, current.pool)
                != (item.source, item.name, item.country, item.pool)):
            self.bridge.show_message(
                "Условия выбора изменились. Проверьте сервер и подтвердите снова."
            )
            self.bridge.gateway_changed.emit()
            return
        if temporary:
            self.bridge.send("pin", {"tag": current.id, "ttl": "10m"})
        else:
            self.bridge.select(current.id)

    def details(self, row=None, _column=0):
        row = row or self.tree.currentItem()
        if row and row.childCount():
            self.hide_details()
            row.setExpanded(not row.isExpanded())
            return
        self._details_locked = True
        self._show_details(self._id(row))

    def hide_details(self):
        visible = self.info.isVisible()
        self.hover_timer.stop()
        self.leave_timer.stop()
        self.info.slide.stop()
        self.info.hide()
        self._preview = self._hovered = ""
        self._details_locked = False
        return visible

    def eventFilter(self, watched, event):
        kind = event.type()
        if (kind == QtCore.QEvent.Type.KeyPress
                and event.modifiers() == Qt.KeyboardModifier.NoModifier
                and self.search.edit.text().strip()):
            tree = self.tree
            if watched is self.search.edit and event.key() == Qt.Key.Key_Down:
                row = tree.topLevelItem(0)
                if row is not None:
                    if row.isExpanded() and row.childCount():
                        row = row.child(0)
                    tree.setCurrentItem(row)
                    tree.scrollToItem(row)
                    tree.setFocus(Qt.FocusReason.ShortcutFocusReason)
                    return True
            elif watched is tree and event.key() == Qt.Key.Key_Up:
                row = tree.currentItem()
                if row is not None and tree.itemAbove(row) is None:
                    self.focus_search(select_query=False)
                    return True
        if watched is getattr(self, "source_note", None) and self.stack.count() and kind in (
            QtCore.QEvent.Type.FontChange, QtCore.QEvent.Type.StyleChange,
        ):
            self._fit_source_note()
        if watched is self.info and kind == QtCore.QEvent.Type.Hide:
            self._preview = ""
        if watched is self.info or watched in getattr(self, "_viewports", ()):
            if kind == QtCore.QEvent.Type.Leave:
                self.hover_timer.stop()
                self.leave_timer.start()
            elif kind == QtCore.QEvent.Type.Enter:
                self.leave_timer.stop()
            elif (kind == QtCore.QEvent.Type.MouseMove and watched is not self.info
                  and self.tree.itemAt(event.position().toPoint()) is None):
                self.hover_timer.stop()
                if not self.leave_timer.isActive():
                    self.leave_timer.start()
        return super().eventFilter(watched, event)

    def _row_entered(self, row, _column):
        identifier = self._id(row)
        self.leave_timer.stop()
        if identifier != self._preview or not self.info.isVisible():
            self._details_locked = False
            self._hovered = identifier
            self.hover_timer.start()

    def _open_hover(self):
        point = self.tree.viewport().mapFromGlobal(QtGui.QCursor.pos())
        row = self.tree.itemAt(point)
        if self._id(row) == self._hovered:
            self._show_details(self._hovered)

    def _close_hover(self):
        if not self._details_locked:
            self.hide_details()

    def _scroll_changed(self):
        if not self.tree.signalsBlocked():
            self.hide_details()

    def _show_details(self, identifier, *, animate=True):
        rows = self._rows if self.tree is self.servers else self.locations.rows
        item, row = self._entry(identifier), rows.get(identifier)
        if not self.isVisible() or self.compact or item is None or row is None:
            self.hide_details()
            return
        cell = self.tree.visualItemRect(row)
        if not cell.intersects(self.tree.viewport().rect()):
            self.hide_details()
            return
        host = self.info.parentWidget()
        origin = self.mapTo(host, QtCore.QPoint(0, 0))
        y = self.tree.viewport().mapTo(host, cell.topLeft()).y()
        anchor = QtCore.QRect(origin.x(), y, self.width(), cell.height())
        self._preview = identifier
        self.info.place(item, anchor, animate)

    def _update_servers(self, entries):
        current = self._id(self.servers.currentItem())
        first = self.servers.itemAt(1, 1)
        anchor = self._id(first)
        y = self.servers.visualItemRect(first).top() if first else 0
        scroll = self.servers.verticalScrollBar()
        self.servers.blockSignals(True)
        rows = self._rows
        ids = {item.id for item in entries}
        for identifier in rows.keys() - ids:
            row = rows.pop(identifier)
            self.servers.takeTopLevelItem(self.servers.indexOfTopLevelItem(row))
        for index, item in enumerate(entries):
            row = rows.get(item.id)
            if row is None:
                row = rows[item.id] = QtWidgets.QTreeWidgetItem()
                row.setData(0, Qt.ItemDataRole.UserRole, item.id)
                row.setSizeHint(0, QtCore.QSize(0, 48))
                row.setTextAlignment(1, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                row.setTextAlignment(2, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.servers.insertTopLevelItem(index, row)
            elif self.servers.indexOfTopLevelItem(row) != index:
                self.servers.takeTopLevelItem(self.servers.indexOfTopLevelItem(row))
                self.servers.insertTopLevelItem(index, row)
            row.setText(0, f"{item.name}\n{country_name(item.country)}")
            country_label = "Страна" if item.pool else "Страна по IP"
            row.setToolTip(0, f"{item.name}\n{country_label}: {country_name(item.country)}")
            speed = model.mbps_text(item.speed).removesuffix(" Мбит/с")
            row.setText(1, speed)
            metric = model.ms_text(item.delay) if item.pool else rating_text(item.rating)
            row.setText(2, metric)
            row.setToolTip(2, "Задержка по пробе шлюза"
                           if item.pool and item.delay is not None else "")
            row.setData(0, Qt.ItemDataRole.AccessibleTextRole,
                        f"{item.name}, {country_name(item.country)}")
            row.setData(1, Qt.ItemDataRole.AccessibleTextRole,
                        f"Скорость {model.mbps_text(item.speed)}")
            label = "Задержка пробы" if item.pool else "Рейтинг"
            row.setData(2, Qt.ItemDataRole.AccessibleTextRole, f"{label} {metric}")
            active = item.chosen or item.active
            font = row.font(0)
            font.setWeight(QtGui.QFont.Weight.DemiBold if active else QtGui.QFont.Weight.Normal)
            row.setFont(0, font)
            palette = theme.palette()
            row.setForeground(0, QtGui.QBrush(theme.qcolor(
                palette.vpn_green if item.active else (
                    palette.link if item.chosen else palette.text))))
            row.setIcon(0, QtGui.QIcon(svg_loader.flag_pixmap(item.country, 24, 16)))
        if self._id(self.servers.currentItem()) != current:
            self.servers.setCurrentItem(rows.get(current))
        if anchor in rows:
            self.servers.doItemsLayout()
            scroll.setValue(scroll.value() + self.servers.visualItemRect(rows[anchor]).top() - y)
        self.servers.blockSignals(False)

    def _update_sources(self, sources: list[Source]) -> None:
        updated = tuple(sources)
        previous = self._sources_key
        if updated == previous:
            return
        self._sources_key = updated
        rebuild = previous is None or tuple(item.id for item in previous) != tuple(
            item.id for item in updated)
        with QtCore.QSignalBlocker(self.sources):
            if rebuild:
                self.sources.clear()
                self.source_picker.clear()
            for index, source in enumerate(updated):
                label = f"{source.position} · {source.name}" if source.position else source.name
                if source.detail.startswith(("отвечают ", "включено ")):
                    label += "  ·  " + source.detail.split(" · ", 1)[0]
                if rebuild:
                    self.source_picker.addItem(label, source.id)
                    row = QtWidgets.QListWidgetItem(self.sources)
                    row.setData(Qt.ItemDataRole.UserRole, source.id)
                    if source.id == self._source:
                        self.sources.setCurrentItem(row)
                else:
                    self.source_picker.setItemText(index, label)
                    row = self.sources.item(index)
                row.setText(source.name)
                row.setToolTip(source.name + "\n" + source.detail)
            if rebuild:
                height = max(24, self.sources.sizeHintForRow(0))
                self.sources.setFixedHeight(height * max(1, min(3, len(updated))) + 4)
                if self.sources.currentRow() < 0 and updated:
                    self.sources.setCurrentRow(0)
                current = self.sources.currentItem()
                self._source = current.data(Qt.ItemDataRole.UserRole) if current else ""
                self.bridge.pool_visible = self._source == POOL

    def render(self, *_args):
        sources = self.bridge.sources
        subs = self.bridge.state.get("subscriptions")
        title = f"Подписки ({len(subs)})" if isinstance(subs, list) else "Источники"
        if self.source_title.text() != title:
            self.source_title.setText(title)
        self._update_sources(sources)
        source = next((item for item in sources if item.id == self._source), None)
        detail = source.detail if source else "Добавьте подписку или ссылку сервера"
        self.source_picker.setCurrentIndex(self.sources.currentRow())
        other = None
        if self.group != "subscriptions" and source and source.position:
            alternatives = [item for item in sources if item.position and item.id != source.id]
            if len(alternatives) == 1:
                other = alternatives[0]
        self.other_subscription.set_target(other)
        tooltip = detail
        if source and source.position:
            tooltip = "Откройте список, чтобы выбрать другую подписку.\n" + detail
        self.source_picker.setToolTip(tooltip)
        self.source_note.setVisible(self.group == "subscriptions" or self._source == POOL
                                    or not source or source.error or not any(
                                        e.source == self._source for e in self.bridge.entries))
        if self.source_note.text() != detail:
            self.source_note.setText(detail)
            self._fit_source_note()
        pool_source = self._source == POOL
        mobile = self._source == MOBILE
        self.mobile_toggle.setVisible(mobile)
        if mobile:
            allowed = self.bridge.state.get("mobile_lists") is True
            self.mobile_toggle.setText("Запретить для VPN" if allowed else "Разрешить для VPN")
            self.mobile_toggle.setEnabled(not self.bridge.stale and not self.bridge.busy)
        # Show the separate group even when none of its rows may be probed.
        # Restore the normal subscription filter when returning to other sources.
        if mobile != self._mobile_source:
            with QtCore.QSignalBlocker(self.filter):
                if mobile and not self._pool_source:
                    self._subscription_filter = self.filter.currentIndex()
                if not self._pool_source:
                    self.filter.setCurrentIndex(0 if mobile else self._subscription_filter)
            self._mobile_source = mobile
        if pool_source != self._pool_source:
            self._pool_source = pool_source
            previous_sort = (self._sort_column, self._descending)
            self._sort_column, self._descending = self._inactive_source_sort
            self._inactive_source_sort = previous_sort
            with QtCore.QSignalBlocker(self.filter):
                if pool_source:
                    self._subscription_filter = self.filter.currentIndex()
                self.filter.setTabVisible(self._responding_tab, pool_source)
                self.filter.setCurrentIndex(self._responding_tab if pool_source else
                                            0 if mobile else self._subscription_filter)
            self.filter.setTabText(1, "Допущенные" if pool_source else "Отвечают")
            self.filter.setTabData(1, "admitted" if pool_source else "responding")
            self.filter.setTabToolTip(1, "Допуск по правилам пула. Ручной выбор зависит от режима."
                                      if pool_source else "Живые участники и проверенные запасные.")
            self.sort.menu().actions()[2].setText("По задержке" if pool_source else "По рейтингу")
            self.size_metric_columns()
        order = ("name", "speed", "delay" if pool_source else "rating")[self._sort_column]
        query = self.search.edit.text()
        status_filter = self.filter.tabData(self.filter.currentIndex())
        entries = filtered(self.bridge.entries, self._source, query, status_filter, order,
                           country_name=country_name, descending=self._descending)
        if self.group == "recent":
            by_key = {(e.source, e.id): e for e in entries}
            entries = [by_key[key] for key in self.bridge.recent if key in by_key]
        elif self.group == "countries" and order == "name":
            entries.sort(key=lambda e: country_name(e.country).casefold(), reverse=self._descending)
            entries.sort(key=lambda e: not e.country)
        self.update_headings(len(entries))
        active = getattr(self.bridge, "active_id", "")
        key = (tuple(entries), active, bool(query.strip()), self._source)
        if key != self._key:
            self._key = key
            if self.group == "subscriptions":
                self._update_servers(entries)
            else:
                self.locations.populate(entries, grouped=self.group == "countries",
                                        active_id=active, searching=bool(query.strip()),
                                        source=self._source)
        markers = sorted({entry.country for entry in entries if entry.country})
        if markers != self._markers:
            self._markers = markers
            self.markers_changed.emit(markers)
        if self.group == "countries":
            self.count.setText(f"Страны ({len(markers)})")
            metric = "Задержка" if pool_source else "Рейтинг"
            title = ("Название", "Скорость", metric)[self._sort_column]
            self.sort.setText(title + (" ↓" if self._descending else " ↑"))
        elif self.group == "recent":
            self.count.setText(f"За этот сеанс ({len(entries)})")
        if self._preview:
            self._show_details(self._preview, animate=False)
        pool_error = self.bridge.pool_error if pool_source else ""
        if pool_error:
            message = pool_error
            if entries:
                message += " " + listing.POOL_LAST_RECEIVED
        elif (pool_source and self.bridge.pool is None
              and listing.pool_selection(self.bridge.state) is not None):
            message = "Загрузка бесплатного пула…"
        elif self.group == "recent":
            message = "В этом источнике нет недавних подключений по выбранному фильтру."
        elif status_filter == "responding" and not query.strip():
            message = ("Свежих замеров задержки пока нет. Каталог доступен во вкладке «Все»."
                       if pool_source else "Нет свежих ответов. Откройте «Все» для проверки.")
        elif query.strip() and len(sources) > 1:
            message = "Совпадений в текущем источнике нет. Выберите другой источник слева."
        else:
            message = "По выбранному фильтру серверов нет"
        self.empty.setText(message)
        self.empty.setVisible(bool(pool_error) or not entries)
        self.controls()
