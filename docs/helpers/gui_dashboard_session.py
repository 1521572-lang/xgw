"""Observe the installed Qt widgets without a gateway session or a control client."""

from __future__ import annotations

import json
import math
import os
import socket
import subprocess
import sys
import time
from contextlib import contextmanager, nullcontext
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[2] / "tests/fixtures/gui/state-work.json"


def counters(link):
    return tuple(int((link / "statistics" / name).read_text()) for name in ("rx_bytes", "tx_bytes"))


def check_sample(sample, device, index, lower, upper):
    if (sample is None or sample["device"] != device or sample["ifindex"] != index
            or not lower[0] <= sample["rx"] <= upper[0]
            or not lower[1] <= sample["tx"] <= upper[1]):
        raise ValueError("panel reading outside independent WAN counter bounds")


def check_rates(previous, current, down, up):
    elapsed = current["time_ns"] - previous["time_ns"]
    if elapsed <= 0:
        raise ValueError("clock did not advance")
    for key, actual in (("rx", down), ("tx", up)):
        delta = current[key] - previous[key]
        if delta < 0 or not math.isclose(actual, delta * 8_000_000_000 / elapsed):
            raise ValueError("graph rate disagrees with byte delta")


def fixture_counters(link, step):
    stats = link / "statistics"
    (stats / "rx_bytes").write_text(f"{1000 + step * 250000}\n", encoding="ascii")
    (stats / "tx_bytes").write_text(f"{2000 + step * 75000}\n", encoding="ascii")


@contextmanager
def offline_window(app, prefix):
    from vpn_ui.views.main_window import prepare_application
    from vpn_ui.xgw.backend import GuardedApiClient, XgwBridge
    from vpn_ui.xgw.window import XgwWindow
    from xgw.gui import client, login

    class OfflineClient(GuardedApiClient):
        def fetch(self, kind, path, done):
            return False

        def act(self, name, body=None, key=None):
            raise RuntimeError("no gateway actions in the desktop rehearsal")

    prepare_application(app)
    api = OfflineClient(None)
    bridge = XgwBridge(api)
    bridge.timer.stop()
    bridge.link = client.LINK_OK
    window = XgwWindow(bridge, login.LoginFlow(api.exchange), prefix / "session")
    try:
        window.show()
        app.processEvents()
        yield bridge, window
    finally:
        window.close()
        app.processEvents()


def wan(app, prefix, *, fixture=False):
    from xgw.config import Config, Network
    from xgw.net import lan
    from xgw.paths import Paths
    from xgw.watch.panel import Panel

    if fixture:
        device, index = "wan-test", 17
        sys_net = prefix / "fixture-sys-net"
        link = sys_net / device
        (link / "statistics").mkdir(parents=True)
        (link / "ifindex").write_text(f"{index}\n", encoding="ascii")
    else:
        devices = lan.default_route_interfaces()
        if len(devices) != 1 or devices[0] == "lo":
            print("WAN_ROUTE=BLOCKED", flush=True)
            return 77
        device = devices[0]
        sys_net = lan.SYS_NET
        link = sys_net / device
        index = socket.if_nametoindex(device)
    cfg = Config(network=Network(wan_if=device))
    panel = Panel(Paths(root=prefix), prefix / "etc/xgw/config.toml", None, port=0)
    if fixture:
        panel.sys_net = sys_net

    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    previous = None
    changed = False
    with offline_window(app, prefix) as (bridge, window):
        widget = window.details.wan
        for step in range(4):
            if fixture:
                fixture_counters(link, step)
            elif step:
                time.sleep(3)
            lower = counters(link)
            sample = panel._wan_sample(cfg)
            upper = counters(link)
            if not fixture and (lan.default_route_interfaces() != devices
                                or socket.if_nametoindex(device) != index):
                print("WAN_ROUTE=CHANGED", flush=True)
                return 77
            check_sample(sample, device, index, lower, upper)
            now = time.time()
            bridge.on_state({**data, "now": now, "updated": now, "wan_sample": sample})
            app.processEvents()
            graph = widget.graph
            if len(graph._times) != step or widget.isVisible() != bool(step):
                raise ValueError("unexpected graph visibility or sample count")
            if previous is not None:
                check_rates(previous, sample, graph._down[-1], graph._up[-1])
                changed |= (sample["rx"], sample["tx"]) != (previous["rx"], previous["tx"])
            previous = sample
        print("COUNTERS=4 INTERVALS=3 ACTIVITY=" + ("YES" if changed else "IDLE"), flush=True)
        return 0 if changed else 77


def gateway_status(app, prefix):
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    with offline_window(app, prefix) as (bridge, window):
        card, details = window.card, window.details

        def show_state(state, label, tone):
            now = time.time()
            bridge.on_state({**data, "state": state, "now": now, "updated": now})
            app.processEvents()
            shown = details.status.text(), details.status.property("tone")
            if shown != (label, tone):
                raise ValueError(f"{state}: expected {(label, tone)!r}, got {shown!r}")

        def route_details():
            return (card.title.accessibleName(), card.pill.text(), details.core.value.text(),
                    details.rtt.value.text(), details.speed.value.text())

        show_state("HEALTHY", "Защищено", "ok")
        route = route_details()
        if not card.pill.isVisible() or any(value in ("", "—") for value in route):
            raise ValueError("fixture did not establish the normal VPN route and its metrics")
        show_state("DEGRADED", "Часть серверов недоступна", "warn")
        if (route_details() != route or not card.pill.isVisible()
                or not card.connect_button.isEnabled()
                or card.connect_button.text() != "Отключить"):
            raise ValueError("confirmed VPN route or controls lost during partial gateway failure")
        show_state("HEALTHY", "Защищено", "ok")
    print("GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH", flush=True)
    return 0


@contextmanager
def tray_host():
    with subprocess.Popen(["trayer", "--edge", "top", "--align", "right",
                           "--widthtype", "request", "--height", "30"]) as process:
        try:
            yield
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)


def tray(app, *, automatic=False):
    from vpn_ui.qt import Qt, QtCore, QtGui, QtWidgets
    from xgw.trayapp import TrayApp

    if automatic:
        deadline = time.monotonic() + 8
        while (not QtWidgets.QSystemTrayIcon.isSystemTrayAvailable()
               and time.monotonic() < deadline):
            app.processEvents()
            time.sleep(0.1)
    if not QtWidgets.QSystemTrayIcon.isSystemTrayAvailable():
        print("TRAY_HOST=BLOCKED", flush=True)
        return 77

    class TestIcon(TrayApp):
        def do(self, action):
            if action == "quit":
                app.exit(77)

        def refresh(self):
            pass

    ui = TestIcon(None, (QtCore, QtGui, QtWidgets))
    ui.timer.stop()
    for name, action in ui.actions.items():
        action.setVisible(name == "quit")
    for button in ui.quick_buttons.values():
        button.setEnabled(False)
    ui.quick_status.setText("ТЕСТ XGW · закройте клавишей Esc")
    ui.icon.setToolTip("XGW TEST · временный значок")
    ui.quick_action.triggered.connect(lambda: print("QUICK_MENU=YES", flush=True))
    mark = QtGui.QPixmap(48, 48)
    mark.fill(QtGui.QColor("#713bdb"))
    painter = QtGui.QPainter(mark)
    painter.setPen(QtGui.QColor("white"))
    font = QtGui.QFont("Sans", 25)
    font.setBold(True)
    painter.setFont(font)
    painter.drawText(mark.rect(), Qt.AlignmentFlag.AlignCenter, "T")
    painter.end()
    ui.icon.setIcon(QtGui.QIcon(mark))
    opened = False
    middle_clicked = False
    click_attempts = 0
    next_click = 0.0

    def record_activation(reason):
        nonlocal middle_clicked
        if reason == QtWidgets.QSystemTrayIcon.ActivationReason.MiddleClick:
            middle_clicked = True
        print("ACTIVATION=" + reason.name, flush=True)

    ui.icon.activated.connect(record_activation)

    def input_event(*args):
        try:
            subprocess.run(
                ["xdotool", *args], check=True, timeout=3, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except (OSError, subprocess.SubprocessError):
            print("TRAY_INPUT=FAILED", flush=True)
            app.exit(1)

    def observe():
        nonlocal opened, click_attempts, next_click
        now = time.monotonic()
        if automatic and not middle_clicked and click_attempts < 3 and now >= next_click:
            icon = ui.icon.geometry()
            center = icon.center()
            screen = app.screenAt(center)
            if icon.isValid() and screen is not None and screen.geometry().contains(icon):
                if click_attempts == 0:
                    print("TRAY_ICON=DOCKED", flush=True)
                click_attempts += 1
                print(f"TRAY_CLICK_ATTEMPT={click_attempts}", flush=True)
                input_event("mousemove", str(center.x()), str(center.y()), "click", "2")
                next_click = time.monotonic() + 1
        if ui.quick.isVisible():
            if not ui.quick.screen().availableGeometry().contains(ui.quick.frameGeometry()):
                app.exit(1)
            elif not opened:
                opened = True
                print("QUICK=VISIBLE", flush=True)
                if automatic:
                    input_event("key", "Escape")
        elif opened:
            print("QUICK=CLOSED", flush=True)
            app.exit(0)

    def timed_out():
        if automatic:
            waiting_for = "CLOSE" if opened else "OPEN" if middle_clicked else "ACTIVATION"
            print(f"TRAY_TIMEOUT={waiting_for} ATTEMPTS={click_attempts}", flush=True)
        app.exit(1 if automatic else 77)

    timer = QtCore.QTimer()
    timer.timeout.connect(observe)
    timer.start(100)
    QtCore.QTimer.singleShot(25000 if automatic else 150000, timed_out)
    try:
        ui.icon.show()
        print("TRAY_TEST_READY", flush=True)
        result = app.exec()
        if result:
            return result
        if opened and not ui.quick.isVisible() and (not automatic or middle_clicked):
            return 0
        return 1 if automatic else 77
    finally:
        timer.stop()
        ui.close()


def main():
    phase, directory = sys.argv[1:]
    if phase == "tray-auto" and os.environ.get("XGW_TEST_TRAY_XVFB") != "1":
        raise ValueError("the automated tray action requires the disposable Xvfb session")
    prefix = Path(directory).resolve()
    if (os.geteuid() == 0 or prefix == Path("/") or prefix != Path(os.environ["XGW_ROOT"])
            or prefix.stat().st_uid != os.getuid() or prefix.stat().st_mode & 0o077):
        raise ValueError("expected private prefix")
    lib = prefix / "opt/xgw/lib"
    desktop = lib / "xgw/_desktop"
    sys.path[:0] = [str(lib), str(desktop)]
    import vpn_ui
    import xgw
    from vpn_ui.qt import QtWidgets

    if (Path(xgw.__file__).resolve().parent != lib / "xgw"
            or Path(vpn_ui.__file__).resolve().parent != desktop / "vpn_ui"):
        raise ValueError("imports outside temporary installation")
    automatic = phase == "tray-auto"
    with tray_host() if automatic else nullcontext():
        app = QtWidgets.QApplication([])
        app.setApplicationName("XGW TEST")
        if phase in ("wan", "wan-fixture"):
            return wan(app, prefix, fixture=phase == "wan-fixture")
        if phase == "status-fixture":
            return gateway_status(app, prefix)
        if phase in ("tray", "tray-auto"):
            return tray(app, automatic=automatic)
    raise ValueError("unknown phase")


if __name__ == "__main__":
    raise SystemExit(main())
