"""Значок XGW в трее — окно Qt (0.1.18, ТЗ R9). Логика — в tray.py, здесь только Qt.

Один графический фреймворк — PyQt6 из пакета Ubuntu python3-pyqt6 (его ставит установка);
нет его — PyQt5 (python3-pyqt5), тот же код. QSystemTrayIcon в KDE Plasma показывается через
StatusNotifierItem рядом с часами. Значок рисуется здесь же: роутер цвета состояния (корпус с
огоньками и три антенны, по рисунку заказчика) — файлов картинок не нужно.
"""

from __future__ import annotations

import importlib
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path

from . import tray
from .gui.model import ActionGuard, PollGate

COLORS = {
    "ok": "#2e9d57", "warn": "#d99a14", "down": "#d23f31", "job": "#2f74c0", "off": "#8a8f98",
}
WAIT_TRAY = 60.0  # столько ждать, пока у сеанса появится трей (панель KDE поднимается позже)
SIZES = (16, 22, 24, 32, 48, 64)  # трей KDE берёт ближайший размер — на 22 точках не мылится


def _qt():
    """(QtCore, QtGui, QtWidgets) из PyQt6, а без него — из PyQt5."""
    for name in ("PyQt6", "PyQt5"):
        try:
            return (importlib.import_module(f"{name}.QtCore"),
                    importlib.import_module(f"{name}.QtGui"),
                    importlib.import_module(f"{name}.QtWidgets"))
        except ImportError:
            continue
    raise tray.TrayError("нет PyQt6 и PyQt5: установите python3-pyqt6 (sudo apt install "
                         "python3-pyqt6) или переустановите XGW")


def _enum(owner, group: str, name: str):
    """Значение перечисления Qt и в PyQt6 (Owner.Group.Name), и в PyQt5 (Owner.Name)."""
    scoped = getattr(owner, group, None)
    return getattr(scoped, name) if scoped is not None else getattr(owner, name)


def icon(QtGui, QtCore, kind: str):
    """Роутер цвета состояния на прозрачном фоне: корпус с тремя огоньками и три антенны с
    шариками. Рисунок задан в клетке 64×64 и рисуется заново под каждый размер из SIZES."""
    color = QtGui.QColor(COLORS.get(kind, COLORS["off"]))
    result = QtGui.QIcon()
    for size in SIZES:
        pixmap = QtGui.QPixmap(size, size)
        pixmap.fill(_enum(QtCore.Qt, "GlobalColor", "transparent"))
        painter = QtGui.QPainter(pixmap)
        painter.setRenderHint(_enum(QtGui.QPainter, "RenderHint", "Antialiasing"))
        painter.scale(size / 64, size / 64)
        pen = QtGui.QPen(color)
        pen.setWidthF(6.0)
        pen.setCapStyle(_enum(QtCore.Qt, "PenCapStyle", "RoundCap"))
        painter.setPen(pen)
        painter.setBrush(_enum(QtCore.Qt, "BrushStyle", "NoBrush"))
        antennas = QtGui.QPainterPath()
        antennas.moveTo(32, 38)
        antennas.lineTo(32, 14)
        for side in (14, 50):  # боковые: от корпуса в сторону и вверх
            antennas.moveTo(32, 36)
            antennas.quadTo(side, 35, side, 22)
        painter.drawPath(antennas)
        # Корпус и шарики — одной заливкой; огоньки — дыры в корпусе (правило чёт-нечет).
        solid = QtGui.QPainterPath()
        solid.addRoundedRect(QtCore.QRectF(6, 38, 52, 20), 6, 6)
        for x in (16, 24, 32):
            solid.addEllipse(QtCore.QPointF(x, 48), 3, 3)
        for x, y, radius in ((32, 9, 6), (14, 17, 5.5), (50, 17, 5.5)):
            solid.addEllipse(QtCore.QPointF(x, y), radius, radius)
        painter.setPen(_enum(QtCore.Qt, "PenStyle", "NoPen"))
        painter.setBrush(color)
        painter.drawPath(solid)
        painter.end()
        result.addPixmap(pixmap)
    return result


def _rpc_signals(QtCore):
    class Replies(QtCore.QObject):
        finished = QtCore.pyqtSignal(object, object, str)

    return Replies()


class TrayApp:
    def __init__(self, client: tray.Client, qt) -> None:
        self.QtCore, self.QtGui, self.QtWidgets = qt
        self.client = client
        self.state: dict | None = None
        self.error = ""
        self._closed = False
        self._poll_gate = PollGate()
        self._polls: set[int] = set()
        self._poll_after_reply = False
        self._commands = ActionGuard()
        self._replies = _rpc_signals(self.QtCore)
        queued = _enum(self.QtCore.Qt, "ConnectionType", "QueuedConnection")
        self._replies.finished.connect(self._rpc_done, type=queued)
        self.app = self.QtWidgets.QApplication.instance() or self.QtWidgets.QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        self.icons = {name: icon(self.QtGui, self.QtCore, name) for name in COLORS}
        self.icon = self.QtWidgets.QSystemTrayIcon(self.icons["off"])
        self.menu = self.QtWidgets.QMenu()
        self.quick_action = self.menu.addAction("Быстрый доступ")
        self.quick_action.triggered.connect(self.show_quick)
        self.menu.addSeparator()
        self.actions: dict[str, object] = {}
        for action, label in tray.MENU:
            item = self.menu.addAction(label)
            item.triggered.connect(lambda _checked=False, name=action: self.do(name))
            self.actions[action] = item
            if action == "about":
                self.menu.addSeparator()
        self._build_quick()
        self.icon.setContextMenu(self.menu)
        self.icon.activated.connect(self.clicked)
        self._update_menu()
        # Открытие панели идёт в своём потоке; пока оно не кончилось (KWin не ответил и т. п.),
        # повторный щелчок новый поток не заводит (ДОП-2). Щелчок вскоре после запуска браузера
        # вторую вкладку не открывает — это tray.LAUNCH_HOLD (отчёт 0.2.0).
        self._opening = threading.Lock()
        self.timer = self.QtCore.QTimer()
        self.timer.timeout.connect(self.refresh)
        self.timer.start(int(tray.POLL_SECONDS * 1000))

    def _build_quick(self) -> None:
        widgets = self.QtWidgets
        self.quick = widgets.QFrame(None, _enum(self.QtCore.Qt, "WindowType", "Popup"))
        self.quick.setObjectName("Quick")
        self.quick.setAccessibleName("Быстрый доступ XGW")
        self.quick.setFixedWidth(318)
        shortcuts = self.QtGui if hasattr(self.QtGui, "QShortcut") else widgets
        escape = shortcuts.QShortcut(self.QtGui.QKeySequence("Esc"), self.quick)
        escape.activated.connect(self.quick.hide)
        layout = widgets.QVBoxLayout(self.quick)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        title = widgets.QLabel("XGW")
        title.setObjectName("Brand")
        self.quick_status = widgets.QLabel()
        self.quick_status.setWordWrap(True)
        self.quick_status.setTextFormat(_enum(self.QtCore.Qt, "TextFormat", "PlainText"))
        layout.addWidget(title)
        layout.addWidget(self.quick_status)
        layout.addSpacing(6)
        self.quick_buttons = {}
        for name in ("open", "speed", "cores/check"):
            action = self.actions[name]
            button = widgets.QPushButton(action.text())
            if name == "open":
                button.setObjectName("Primary")
            button.setCursor(_enum(self.QtCore.Qt, "CursorShape", "PointingHandCursor"))
            button.clicked.connect(self.quick.hide)
            button.clicked.connect(action.trigger)
            layout.addWidget(button)
            self.quick_buttons[name] = button

    def show_quick(self) -> None:
        if self._closed:
            return
        choice = self.QtCore.QSettings("XGW", "Desktop").value("appearance/theme", "dark")
        dark = (self.app.palette().window().color().lightness() < 128
                if choice == "system" else choice != "light")
        bg, ink, fill, hover, hint = (
            ("#16141c", "#ffffff", "#282530", "#3b3844", "#aba6b7") if dark else
            ("#ffffff", "#191824", "#f0eef6", "#e7e4f1", "#656178"))
        self.quick.setStyleSheet(f"""
            QFrame#Quick {{ background: {bg}; border: 1px solid {hover}; }}
            QLabel {{ background: transparent; color: {ink}; }}
            QLabel#Brand {{ font-weight: 600; font-size: 20px; }}
            QPushButton {{ padding: 10px; border-radius: 7px; color: {ink}; background: {fill}; }}
            QPushButton:enabled:hover, QPushButton:enabled:focus {{ background: {hover}; }}
            QPushButton#Primary:enabled {{ color: white; background: #6844ed; font-weight: 600; }}
            QPushButton#Primary:enabled:hover, QPushButton#Primary:enabled:focus {{
                background: #5634ce;
            }}
            QPushButton:disabled, QPushButton#Primary:disabled {{
                color: {hint}; background: {fill};
            }}
        """)
        self._quick_anchor = self.QtGui.QCursor.pos()
        self._place_quick()
        self.quick.show()
        if self.quick_buttons["open"].isEnabled():
            self.quick_buttons["open"].setFocus()

    def _place_quick(self) -> None:
        # Keep a growing status message on the screen where the menu opened.
        self.quick.adjustSize()
        cursor = self._quick_anchor
        screen = self.app.screenAt(cursor) or self.app.primaryScreen()
        area = screen.availableGeometry()
        x = min(cursor.x() - self.quick.width() // 2, area.right() - self.quick.width() + 1)
        y = cursor.y() - self.quick.height() - 6
        if y < area.top():
            y = min(cursor.y() + 6, area.bottom() - self.quick.height() + 1)
        self.quick.move(max(x, area.left()), max(y, area.top()))

    # --- данные ---------------------------------------------------------------

    def _rpc(
        self, request: Callable[[], dict], done: Callable[[dict | None, str], None],
    ) -> None:
        replies = self._replies

        def run() -> None:
            try:
                result, error = request(), ""
            except Exception as exc:
                result, error = None, str(exc) or type(exc).__name__
            replies.finished.emit(done, result, error)

        threading.Thread(target=run, daemon=True).start()

    def _rpc_done(self, done, result: dict | None, error: str) -> None:
        if not self._closed:
            done(result, error)

    def close(self) -> None:
        self._closed = True
        self.timer.stop()
        self.quick.hide()
        self.icon.hide()

    def refresh(self) -> None:
        if self._closed:
            return
        if len(self._polls) >= 2:
            self._poll_after_reply = True
            return
        number = self._poll_gate.begin()
        if number is None:
            return
        self._poll_after_reply = False
        self._polls.add(number)
        self._rpc(self.client.state, lambda state, error: self._state_done(number, state, error))

    def _state_done(self, number: int, state: dict | None, error: str) -> None:
        self._polls.discard(number)
        if self._poll_gate.finish(number):
            self._show_state(state, error)
        if self._poll_after_reply:
            self.refresh()

    def _show_state(self, state: dict | None, error: str) -> None:
        self.state, self.error = state, error
        if self.state is not None and self.state.get("enabled") is False:
            self.close()
            self.app.exit(0)  # tray.enabled = false: значок не нужен
            return
        kind = tray.kind(self.state)
        self.icon.setIcon(self.icons[kind])
        self.icon.setToolTip(tray.tooltip(self.state, self.error))
        self._update_menu()

    def _update_menu(self) -> None:
        for action, _label, enabled in tray.menu(self.state):
            available = enabled and not self._commands.busy(action)
            self.actions[action].setEnabled(available)
            if action in self.quick_buttons:
                self.quick_buttons[action].setEnabled(available)
        status = "Нет связи с панелью"
        if self.state:
            status = tray.WORDS.get(str(self.state.get("state")), "нет данных о состоянии")
            status = "Шлюз · " + status
            if self.state.get("core_job"):
                status += "\nИдёт обновление или возврат ядра"
        if self.quick_status.text() != status:
            self.quick_status.setText(status)
            if self.quick.isVisible():
                self._place_quick()

    # --- действия ---------------------------------------------------------------

    def clicked(self, reason) -> None:
        if reason == _enum(self.QtWidgets.QSystemTrayIcon, "ActivationReason", "Trigger"):
            self.do("open")
        elif reason == _enum(self.QtWidgets.QSystemTrayIcon, "ActivationReason", "MiddleClick"):
            self.show_quick()

    def do(self, action: str) -> None:
        if self._closed:
            return
        if action == "quit":
            self.close()
            self.app.exit(0)  # закрывается только значок; шлюз работает
        elif action in ("open", "browser"):
            url = (self.state or {}).get("panel") or f"http://127.0.0.1:{self.client.port}/"
            # Запуск окна и вывод вперёд вкладки ждут до 3 с — не в потоке Qt, чтобы меню не
            # замирало; окна Qt значка они не трогают. Одно открытие за раз.
            if self._opening.acquire(blocking=False):
                threading.Thread(target=self._open, args=(url, action == "browser"),
                                 daemon=True).start()
        elif action == "about":
            self.QtWidgets.QMessageBox.information(None, "XGW", tray.about(self.state))
        else:
            self._act(action)

    def _open(self, url: str, browser: bool) -> None:
        try:
            if browser:
                tray.open_panel(url, self.client, stamp=tray.launch_stamp())
            else:
                tray.open_window(url, self.client)
        except OSError as exc:
            print(f"значок XGW: браузер не открылся: {exc}", file=sys.stderr)
        finally:
            self._opening.release()

    def _act(self, action: str) -> None:
        if self._closed or not self.actions[action].isEnabled() or not self._commands.begin(action):
            return
        self._update_menu()
        self._rpc(lambda: self.client.act(action),
                  lambda result, error: self._act_done(action, result, error))

    def _act_done(self, action: str, result: dict | None, error: str) -> None:
        self._commands.end(action)
        self._update_menu()
        failed = result is None or not result.get("ok")
        text = error or str((result or {}).get("text") or "Готово")
        icon_kind = _enum(
            self.QtWidgets.QSystemTrayIcon, "MessageIcon", "Warning" if failed else "Information",
        )
        self.icon.showMessage("XGW", text, icon_kind, 5000)
        # A poll sent before the command can no longer update the state.
        self._poll_gate.drop()
        self.refresh()

    def run(self) -> int:
        self.refresh()
        self.icon.show()
        try:
            return int(self.app.exec())
        finally:
            self.close()


def run() -> int:
    """`xgw tray --run`: значок в трее до «Выхода». Код 0 — закрыт человеком (или значок
    выключен в конфиге), NO_TRAY — у сеанса нет трея, NOT_SET — не настроен."""
    try:
        port, token = tray.read_user_file(Path.home())
        qt = _qt()
    except tray.TrayError as exc:
        print(f"значок XGW: {exc}", file=sys.stderr)
        return tray.NOT_SET
    QtWidgets = qt[2]
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    started = time.monotonic()
    while not QtWidgets.QSystemTrayIcon.isSystemTrayAvailable():
        if time.monotonic() - started > WAIT_TRAY:
            print("значок XGW: у сеанса нет системного трея", file=sys.stderr)
            return tray.NO_TRAY
        app.processEvents()
        time.sleep(1.0)
    return TrayApp(tray.Client(port, token), qt).run()
