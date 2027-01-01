"""Окно XGW на Qt (offscreen): клиент и окно против настоящей панели демо-сцены
(tests/panel_demo.py, watch/panel.py по HTTP на 127.0.0.1). Без PyQt6 — пропускаются."""

import hashlib
import hmac
import json
import os
import socket
import sys
import threading
import time
from contextlib import closing
from http import HTTPStatus
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PyQt6.QtWidgets")

import panel_demo  # noqa: E402

from xgw import usage  # noqa: E402
from xgw.gui import app as gui_app  # noqa: E402
from xgw.gui import client as clienting  # noqa: E402
from xgw.gui import login, model, theme, window  # noqa: E402
from xgw.store import Store  # noqa: E402
from xgw.watch import panel as paneling  # noqa: E402

COOKIE = hmac.new(panel_demo.TOKEN.encode(), b"xgw-panel", hashlib.sha256).hexdigest()


def test_alt9_settings_dialog_preserves_saved_exclusions_and_sends_intentional_clear(qapp):
    from xgw.gui.zapret2 import SettingsDialog

    view = {"selected_strategy": "flowseal_alt9", "flowseal_exclude_domains": ["old.youtube.com"],
            "can_edit_flowseal_exclusions": True}
    dialog = SettingsDialog(None, view)
    try:
        field = dialog.flowseal_exclusions
        assert field.toPlainText() == "old.youtube.com" and not field.isReadOnly()
        assert "flowseal_exclude_domains" not in dialog.values()
        field.setPlainText("  NEW.GOOGLEVIDEO.COM  \n")
        assert dialog.values()["flowseal_exclude_domains"] == ["new.googlevideo.com"]
        field.clear()
        assert dialog.values()["flowseal_exclude_domains"] == []
    finally:
        dialog.close()
    active = SettingsDialog(None, view | {"can_edit_flowseal_exclusions": False})
    try:
        assert active.flowseal_exclusions.isReadOnly()
        active.flowseal_exclusions.clear()
        assert "flowseal_exclude_domains" not in active.values()
    finally:
        active.close()


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def wait(qapp, condition, seconds: float = 10.0) -> None:
    deadline = time.monotonic() + seconds
    while not condition():
        if time.monotonic() > deadline:
            raise AssertionError("не дождались")
        qapp.processEvents()
        time.sleep(0.02)


def test_tray_quick_access_reuses_guarded_actions(qapp, monkeypatch):
    from xgw import trayapp

    ui = trayapp.TrayApp(SimpleNamespace(port=8781), trayapp._qt())
    seen = []
    monkeypatch.setattr(ui, "do", seen.append)
    try:
        assert not ui.quick_buttons["speed"].isEnabled()
        ui._show_state({"state": "HEALTHY", "busy": {"cores": True}}, "")
        assert "в порядке" in ui.quick_status.text()
        folder = os.environ.get("XGW_DASHBOARD_SCREENSHOTS")
        if folder:
            ui.show_quick()
            qapp.processEvents()
            assert ui.quick.grab().save(str(Path(folder) / "quick.png"))
        assert not ui.quick_buttons["cores/check"].isEnabled()
        ui.quick_buttons["cores/check"].click()
        ui.quick_buttons["speed"].click()
        assert seen == ["speed"]
        ui._show_state(None, "connection lost")
        assert "Нет связи" in ui.quick_status.text()
        assert not ui.quick_buttons["speed"].isEnabled()
        ui.quick_buttons["open"].click()
        assert seen == ["speed", "open"]
    finally:
        ui.close()


@pytest.mark.parametrize(("choice", "fill"), [("dark", "#282530"), ("light", "#f0eef6")])
def test_tray_quick_primary_matches_disabled_controls(qapp, monkeypatch, choice, fill):
    from xgw import trayapp

    ui = trayapp.TrayApp(SimpleNamespace(port=8781), trayapp._qt())
    ui.timer.stop()
    settings = SimpleNamespace(value=lambda *_: choice)
    monkeypatch.setattr(ui.QtCore, "QSettings", lambda *_: settings)
    primary = ui.quick_buttons["open"]
    seen = []
    monkeypatch.setattr(ui, "do", seen.append)

    def background(button):
        image = button.grab().toImage()
        return image.pixelColor(image.width() // 10, image.height() // 2).name()

    def snapshot(state):
        folder = os.environ.get("XGW_DASHBOARD_SCREENSHOTS")
        if folder:
            assert ui.quick.grab().save(str(Path(folder) / f"quick-{choice}-{state}.png"))

    try:
        ui.show_quick()
        qapp.processEvents()
        assert background(primary) in {"#6844ed", "#5634ce"}
        snapshot("enabled")
        primary.setEnabled(False)
        qapp.processEvents()
        assert background(primary) == background(ui.quick_buttons["speed"]) == fill
        snapshot("disabled")
        primary.click()
        assert ui.quick.isVisible() and not seen
        primary.setEnabled(True)
        qapp.processEvents()
        assert background(primary) in {"#6844ed", "#5634ce"}
        primary.click()
        assert seen == ["open"] and not ui.quick.isVisible()
    finally:
        ui.close()


def test_tray_quick_stays_on_screen_when_job_status_changes(qapp):
    from xgw import trayapp

    ui = trayapp.TrayApp(SimpleNamespace(port=8781), trayapp._qt())
    ui.timer.stop()
    try:
        ui._show_state({"state": "HEALTHY"}, "")
        ui.show_quick()
        area = qapp.primaryScreen().availableGeometry()
        ui._quick_anchor = area.bottomRight()
        ui._place_quick()
        qapp.processEvents()
        initial = ui.quick.frameGeometry()
        assert area.contains(initial)
        ui._show_state({"state": "HEALTHY", "core_job": True}, "")
        qapp.processEvents()
        expanded = ui.quick.frameGeometry()
        assert expanded.height() > initial.height()
        assert area.contains(expanded) and expanded.bottom() == initial.bottom()
        ui._show_state({"state": "HEALTHY"}, "")
        qapp.processEvents()
        assert ui.quick.frameGeometry() == initial
    finally:
        ui.close()


def test_tray_qt_keeps_events_and_disregards_an_older_poll(qapp, monkeypatch):
    from xgw import trayapp

    old_started, old_release = threading.Event(), threading.Event()
    action_started, action_release = threading.Event(), threading.Event()
    polls, commands, messages, ticks = [], [], [], []
    main_thread = threading.get_ident()

    def state():
        polls.append(threading.get_ident())
        if len(polls) == 1:
            return {"state": "HEALTHY"}
        if len(polls) == 2:
            old_started.set()
            assert old_release.wait(5)
            return {"state": "ALL_DEAD", "enabled": False}
        return {"state": "DEGRADED", "busy": {"speed": True}}

    def act(name):
        commands.append((name, threading.get_ident()))
        action_started.set()
        assert action_release.wait(5)
        return {"ok": True, "text": "scheduled"}

    ui = trayapp.TrayApp(SimpleNamespace(port=8781, state=state, act=act), trayapp._qt())
    monkeypatch.setattr(ui.icon, "showMessage",
                        lambda _, text, *_args: messages.append((text, threading.get_ident())))
    try:
        ui.refresh()
        wait(qapp, lambda: ui.state == {"state": "HEALTHY"})
        ui.refresh()
        assert old_started.wait(2)
        ui.refresh()
        ui.actions["speed"].trigger()
        assert action_started.wait(2)
        assert not ui.actions["speed"].isEnabled()
        ui.do("speed")
        ui.QtCore.QTimer.singleShot(0, lambda: ticks.append(True))
        wait(qapp, lambda: ticks)
        assert len(polls) == 2 and len(commands) == 1
        assert ui.actions["open"].isEnabled()
        action_release.set()
        wait(qapp, lambda: ui.state.get("state") == "DEGRADED")
        assert messages == [("scheduled", main_thread)]
        old_release.set()
        wait(qapp, lambda: not ui._polls)
        assert ui.state["state"] == "DEGRADED" and not ui._closed
        assert not ui.actions["speed"].isEnabled()
        assert len(polls) == 3 and all(worker != main_thread for worker in polls)
        assert commands[0][1] != main_thread
    finally:
        old_release.set()
        action_release.set()
        ui.close()


def test_tray_qt_reports_timeout_on_loopback_and_refreshes(qapp, monkeypatch):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    from xgw import tray, trayapp

    post_entered, release = threading.Event(), threading.Event()
    requests, messages, ticks = [], [], []

    class Panel(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append((self.path, self.headers.get(tray.HEADER)))
            body = b'{"state":"HEALTHY"}'
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            requests.append((self.path, self.headers.get(tray.HEADER)))
            post_entered.set()
            release.wait(5)

        def log_message(self, *_args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Panel) as server:
        serving = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        serving.start()
        ui = trayapp.TrayApp(tray.Client(server.server_port, "test-tray", timeout=0.3),
                             trayapp._qt())
        monkeypatch.setattr(ui.icon, "showMessage",
                            lambda _, text, kind, _ms: messages.append((text, kind)))
        try:
            ui.refresh()
            wait(qapp, lambda: ui.actions["speed"].isEnabled())
            ui.do("speed")
            assert post_entered.wait(2)
            ui.QtCore.QTimer.singleShot(0, lambda: ticks.append(True))
            wait(qapp, lambda: ticks)
            ui.do("speed")
            wait(qapp, lambda: messages)
            warning = trayapp._enum(QtWidgets.QSystemTrayIcon, "MessageIcon", "Warning")
            assert messages[0][1] == warning and "timed out" in messages[0][0]
            wait(qapp, lambda: len(requests) == 3 and not ui._polls)
            assert requests == [("/api/tray", "test-tray"), ("/api/tray/speed", "test-tray"),
                                ("/api/tray", "test-tray")]
            assert ui.actions["speed"].isEnabled()
        finally:
            ui.close()
            release.set()
            server.shutdown()
            serving.join(5)


def test_tray_qt_ignores_reply_after_close(qapp, monkeypatch):
    from xgw import trayapp

    entered, release, completed = threading.Event(), threading.Event(), threading.Event()

    def state():
        entered.set()
        release.wait(5)
        return {"state": "HEALTHY"}

    ui = trayapp.TrayApp(SimpleNamespace(port=8781, state=state), trayapp._qt())
    signal = ui._replies.finished
    signal.connect(lambda *_args: completed.set())
    monkeypatch.setattr(ui.icon, "setToolTip", lambda *_args: pytest.fail("closed tray updated"))
    try:
        ui.refresh()
        assert entered.wait(2)
        ui.close()
        assert not ui.timer.isActive()
        release.set()
        wait(qapp, completed.is_set)
        assert ui.state is None
    finally:
        release.set()
        ui.close()


@pytest.fixture()
def demo(tmp_path):
    panel = panel_demo.build(tmp_path, _free_port(), "work")
    panel.start()
    try:
        yield panel
    finally:
        panel.stop()


OPEN: list = []  # клиенты теста — закрываются после него (ответы не придут к удалённым)


@pytest.fixture(autouse=True)
def _close_clients(qapp):
    yield
    while OPEN:
        OPEN.pop().close()
    qapp.processEvents()


def _client(port: int, cookie: str = COOKIE, session: bool = True) -> clienting.ApiClient:
    client = clienting.ApiClient(model.Session(port, cookie) if session else None,
                                 rng=lambda: 0.5)
    OPEN.append(client)
    return client


def test_client_polls_one_request_at_a_time_and_acts_once(qapp, demo):
    client = _client(demo.port)
    states, done = [], []
    client.stateReceived.connect(states.append)
    client.actionFinished.connect(lambda *args: done.append(args))
    client.start()
    client.poll()
    client.poll()  # первый ещё идёт: второго запроса нет
    assert client.gate.issued == 1
    wait(qapp, lambda: states)
    assert states[0]["state"] == "DEGRADED" and client.link == clienting.LINK_OK
    assert client.act("scan") and not client.act("scan")
    wait(qapp, lambda: done)
    assert done[0][0] == "scan" and done[0][1] is True
    client.stop()


@pytest.mark.parametrize("cookie", ["0" * 64, COOKIE], ids=["expired", "accepted"])
def test_client_keeps_new_login_when_an_old_action_finishes(qapp, demo, monkeypatch, cookie):
    entered, release = threading.Event(), threading.Event()
    post = demo._post
    requests = []

    def delay_first_post(handler, path, host):
        requests.append(path)
        if len(requests) == 1:
            entered.set()
            assert release.wait(8)
        return post(handler, path, host)

    monkeypatch.setattr(demo, "_post", delay_first_post)
    client = _client(demo.port, cookie)
    done, links, busy = [], [], []
    client.actionFinished.connect(lambda *args: done.append(args))
    client.linkChanged.connect(lambda link, _text: links.append(link))
    client.busyChanged.connect(lambda *args: busy.append(args))
    try:
        assert client.act("scan")
        wait(qapp, entered.is_set)
        client.set_session(model.Session(demo.port, COOKIE))
        client.start()
        wait(qapp, lambda: client.link == clienting.LINK_OK)
        assert client.actions.busy("scan") and not client.act("scan")

        release.set()
        wait(qapp, lambda: not client.actions.busy("scan"))
        assert links == [clienting.LINK_OK]
        assert done == [] and requests == ["/api/scan"]
        assert busy == [("scan", True), ("scan", False)]

        assert client.act("scan")
        wait(qapp, lambda: done)
        assert done[0][:2] == ("scan", True)
        assert requests == ["/api/scan", "/api/scan"]
        assert client.link == clienting.LINK_OK
    finally:
        release.set()
        client.stop()


def test_wrong_cookie_asks_for_login_and_stops_polling(qapp, demo):
    client = _client(demo.port, "0" * 64)
    links = []
    client.linkChanged.connect(lambda link, text: links.append(link))
    client.start()
    wait(qapp, lambda: links)
    assert links == [clienting.LINK_AUTH] and not client.timer.isActive()


def test_builtin_window_clears_the_previous_snapshot_at_login(qapp, demo, tmp_path):
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        client.stop()
        assert win.received is not None
        client.linkChanged.emit(clienting.LINK_AUTH, model.error_text(401))
        assert win.stack.currentWidget() is win.login_page
        assert win.state is None and win.received is None
    finally:
        win.close()


def test_current_action_with_expired_login_asks_to_sign_in(qapp, demo):
    client = _client(demo.port, "0" * 64)
    done = []
    client.actionFinished.connect(lambda *args: done.append(args))
    assert client.act("scan")
    wait(qapp, lambda: done)
    assert done[0][:2] == ("scan", False)
    assert client.link == clienting.LINK_AUTH and not client.actions.busy("scan")


def test_lost_panel_backs_off_instead_of_storming(qapp):
    client = _client(_free_port())
    links = []
    client.linkChanged.connect(lambda link, text: links.append((link, text)))
    client.start()
    wait(qapp, lambda: links)
    assert links[0][0] == clienting.LINK_OFFLINE and links[0][1].startswith("Нет связи")
    assert client.gate.issued == 1
    assert 1500 <= client.timer.remainingTime() <= 2100  # пауза 2 с, а не 3 с опроса
    client.stop()


def test_login_code_becomes_the_panel_cookie_once(qapp, demo):
    client = _client(demo.port)
    code = paneling.new_login(demo.paths)
    results = []
    client.exchange(demo.port, code, lambda session, text: results.append((session, text)))
    wait(qapp, lambda: results)
    assert results[0][0] == model.Session(demo.port, COOKIE)
    client.exchange(demo.port, code, lambda session, text: results.append((session, text)))
    wait(qapp, lambda: len(results) == 2)
    assert results[1][0] is None and "не подошёл" in results[1][1]


def test_login_flow_reads_the_code_from_the_admin_command(qapp, demo):
    client = _client(demo.port)
    code = paneling.new_login(demo.paths)
    line = json.dumps({"port": demo.port, "code": code})
    flow = login.LoginFlow(client.exchange,
                           command=lambda: (sys.executable, ["-c", f"print({line!r})"]))
    results = []
    flow.finished.connect(lambda session, text: results.append((session, text)))
    assert flow.start() and not flow.start()
    wait(qapp, lambda: results)
    assert results[0][0] == model.Session(demo.port, COOKIE)
    dismissed = login.LoginFlow(client.exchange,
                                command=lambda: ("/bin/sh", ["-c", "exit 126"]))
    dismissed.finished.connect(lambda session, text: results.append((session, text)))
    dismissed.start()
    wait(qapp, lambda: len(results) == 2)
    assert results[1] == (None, "")
    missing = login.LoginFlow(client.exchange, command=lambda: "нет pkexec")
    missing.finished.connect(lambda session, text: results.append((session, text)))
    assert not missing.start() and results[2] == (None, "нет pkexec")


def _window(client, tmp_path):
    flow = login.LoginFlow(client.exchange, command=lambda: "нет pkexec")
    return window.MainWindow(client, flow, tmp_path / "gui.json")


def test_zapret2_primary_keeps_vpn_and_separates_gateway_actions(qapp):
    from test_zapret2_panel import fixture, view

    from xgw.gui.zapret2 import Zapret2Page

    sent = []
    client = SimpleNamespace(
        session=object(), session_generation=1, actions=SimpleNamespace(busy=lambda _: False),
        act=lambda name, body, *, key: sent.append((name, body, key)),
    )
    card = view(*fixture(engine="off", state="off"))
    card.update(config_key="first", blockers={"selective": [], "standalone": ["Только без VPN"]})
    main = SimpleNamespace(state={"zapret2": card}, stale=False, client=client)
    page = Zapret2Page(main)
    page.resize(760, 600)
    page.show()
    try:
        page.show_state(main.state)
        qapp.processEvents()
        primary, off = page.status.items["mode"].buttons
        assert primary.text() == primary.accessibleName() == "YouTube через zapret2 + VPN"
        assert primary.objectName() == "primary" and primary.isEnabled()
        assert "домашнего IP" in primary.toolTip()
        assert "VPN-серверы подписок" in primary.accessibleDescription()
        assert page.advanced.isHidden() and page.mode_note.isHidden()
        assert not sent
        page.confirm = lambda *_: False
        primary.click()
        assert not sent

        def reconfigured(*_):
            card["config_key"] = "second"
            return True

        page.confirm = reconfigured
        primary.click()
        assert not sent
        page.show_state(main.state)
        page.confirm = lambda *_: True
        primary.click()
        assert sent == [("zapret2/mode", {"mode": "selective", "expected": "second"}, "zapret2")]
        sent.clear()

        card["blockers"] = {"selective": ["Нужна проверка CDN"], "standalone": []}
        card["youtube_scope"] = False
        page.show_state(main.state)
        assert primary.text() == "Домены через zapret2 + VPN"
        assert "YouTube" not in primary.toolTip()
        assert not primary.isEnabled() and "проверка CDN" in page.mode_note.text()
        primary.click()
        page.more.click()
        direct = page.advanced.items["standalone"].buttons[0]
        assert direct.isVisible() and "весь шлюз" in direct.toolTip()
        assert not sent
        direct.click()
        assert sent == [("zapret2/mode", {"mode": "standalone", "expected": "second"}, "zapret2")]
        sent.clear()
        card.update(mode="standalone", gateway_route="standalone")
        page.show_state(main.state)
        page.more.click()
        assert page.advanced.isHidden() and off.text() == "Запросить возврат к VPN"
        off.click()
        assert sent == [("zapret2/mode", {"mode": "off", "expected": "second"}, "zapret2")]
        sent.clear()
        card.update(mode="off", gateway_route="vpn_restoring")
        card.pop("youtube_scope")
        card["blockers"]["selective"] = []
        page.show_state(main.state)
        assert not off.isEnabled() and primary.text() == "Домены через zapret2 + VPN"
        assert "нужен настроенный сервер" in primary.toolTip()
        card["job"] = {"state": "running"}
        page.show_state(main.state)
        assert not primary.isEnabled() and not direct.isEnabled()
        card.pop("job")
        main.stale = True
        page.show_state(main.state)
        assert not primary.isEnabled() and not direct.isEnabled() and not sent
    finally:
        page.close()
        page.deleteLater()
        qapp.processEvents()


def test_zapret2_youtube_presets_only_edit_the_draft(qapp):
    from xgw.desync import schema
    from xgw.gui.zapret2 import SettingsDialog

    original = ["domain:example.org"]
    preset = list(schema.YOUTUBE_DOMAINS)
    dialog = SettingsDialog(None, {"domains": original, "youtube_domains": preset})
    try:
        dialog.show()
        assert dialog.use_youtube.isHidden() and dialog.use_page.isHidden()
        dialog.transport.setChecked(True)
        assert dialog.use_youtube.isVisible() and dialog.use_page.isVisible()
        assert dialog.values()["domains"] == original and "probe_urls" not in dialog.values()
        dialog.use_youtube.click()
        dialog.use_page.click()
        assert dialog.values()["domains"] == preset
        assert dialog.values()["probe_urls"] == ["https://www.youtube.com/t/terms", ""]
        dialog.accept()
        assert dialog.isVisible() and dialog.error.text()
        dialog.clear_urls.setChecked(True)
        assert not dialog.use_page.isEnabled() and dialog.values()["probe_urls"] == []
        dialog.reject()
        assert original == ["domain:example.org"]
    finally:
        dialog.close()
        dialog.deleteLater()
        qapp.processEvents()


def test_zapret2_queue_losses_are_visible_and_clear_on_stale_data(qapp):
    from xgw.config import Config
    from xgw.gui.zapret2 import Zapret2Page
    from xgw.watch.zapret2_control import card

    view = card(Config(), {}, {"mode": "off"}, True)
    view.update(state="active", fresh=True, policy_matched=True)
    view["counters"].update(queue_overflow=7, queue_netlink_dropped=0, queue_pending_packets=0)
    state = {"zapret2": view}
    main = SimpleNamespace(state=state, stale=False)
    page = Zapret2Page(main)
    try:
        def text():
            return "\n".join(label.text() for label in page.status.findChildren(QtWidgets.QLabel))

        page.show_state(state)
        assert "переполнение 7" in text() and "доставка netlink 0" in text()
        assert "Пакеты в очереди · 0" in text()
        view["counters"]["queue_pending_packets"] = 4
        page.show_state(state)
        assert "Пакеты в очереди · 4" in text()
        view["policy_matched"] = False
        page.show_state(state)
        assert "Пакеты в очереди" not in text()
        view["policy_matched"] = True
        main.stale = True
        page.show_state(state)
        assert "Потери очереди" not in text()
        assert "Пакеты в очереди" not in text()
        main.stale = False
        view["counters"] = {"queue_dropped": 0}  # старый API
        page.show_state(state)
        assert "Потери очереди" not in text()
        assert "Пакеты в очереди · нет данных" in text()
    finally:
        page.close()
        page.deleteLater()
        qapp.processEvents()


def test_zapret2_qt_distinguishes_video_range_and_service_endpoint(qapp):
    from test_zapret2_panel import NOW, fixture, view

    from xgw.desync import schema
    from xgw.gui.zapret2 import Zapret2Page

    cfg, snap = fixture(mode="selective", engine="off", reason="youtube_transport_ok",
                        valid_until=NOW + 60)
    cfg.zapret2.youtube_transport_probe = True
    main = SimpleNamespace(state=None, stale=False)
    widget = Zapret2Page(main)
    try:
        for path, proof, message in [
            ("videoplayback", True, "проверочный диапазон 65 536 байт"),
            ("generate_204", None, "служебный адрес CDN"),
        ]:
            cfg.zapret2.probe_urls = ["https://www.youtube.com/t/terms",
                                     f"https://r1.googlevideo.com/{path}"]
            cfg.desync = schema.migrate(vars(cfg.zapret2))
            snap["zapret2_policy_key"] = schema.fingerprint(cfg.desync)
            snap["zapret2"]["transport_probes"] = {
                "page": {"ok": True}, "cdn": {"ok": True, "phase": "body",
                    "http": 206 if proof else 204, "bytes": 65536 if proof else 0,
                    "range_verified": proof},
            }
            main.state = {"zapret2": view(cfg, snap)}
            widget.show_state(main.state)
            text = "\n".join(label.text() for label in widget.status.findChildren(QtWidgets.QLabel))
            assert message in text and "Воспроизведение проверяется отдельно" in text
            assert ("проверочный диапазон" in text) is bool(proof)
    finally:
        widget.close()
        widget.deleteLater()
        qapp.processEvents()


def test_window_shows_real_state_and_keeps_working_when_resized(qapp, demo, tmp_path):
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    wait(qapp, lambda: win.state is not None)
    assert "Часть серверов недоступна" in win.chip.text() and win.chip.text().startswith("!")
    overview = win.overview
    assert overview.power.text() == "Выключить VPN" and overview.power.isEnabled()
    assert overview.metrics["speed"].text() == "87,3 Мбит/с"
    assert overview.metrics["rtt"].text() == "29 мс"
    assert overview.metrics["delay"].text() == "84 мс"
    assert "Xray 26.3.27" in overview.versions.text()
    assert overview.word.text() == "ЗАЩИЩЕНО" and overview.orb.tone == "ok"
    assert overview.orb.country == "NL"
    assert set(overview.quick_buttons) == {"devices", "traffic", "diagnostics", "extra"}
    overview.quick_buttons["devices"].click()
    assert win.stack.currentWidget() is win.devices
    win.nav.setCurrentRow(0)
    rows = overview.members.visible_rows()
    assert len(rows) == 5 and rows[0].is_main and not any(r.is_main for r in rows[1:])
    assert rows[0].name.text() == "Нидерланды · Амстердам 1"
    assert len(overview.spares.visible_rows()) == 4
    assert overview.alert.isVisible() and overview.fix_buttons["scan"].isVisible()
    for row in range(len(window.SECTIONS)):
        win.nav.setCurrentRow(row)
        assert win.stack.currentWidget() is win.pages[window.SECTIONS[row][0]]
    win.nav.setCurrentRow(0)
    win.resize(*window.MIN_SIZE)
    qapp.processEvents()
    shots = os.environ.get("XGW_GUI_SHOTS")
    if shots:
        for choice in ("light", "dark"):
            theme.apply(qapp, choice)
            for size in (window.MIN_SIZE, window.START_SIZE):
                win.resize(*size)
                qapp.processEvents()
                win.recolor()
                qapp.processEvents()
                win.grab().save(str(Path(shots) / f"overview-{choice}-{size[0]}x{size[1]}.png"))
            win.nav.setCurrentRow(1)
            qapp.processEvents()
            win.grab().save(str(Path(shots) / f"pending-{choice}.png"))
            win.nav.setCurrentRow(0)
    client.stop()
    win.close()


def test_power_click_goes_to_the_panel_once(qapp, demo, tmp_path):
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    wait(qapp, lambda: win.state is not None)
    done = []
    client.actionFinished.connect(lambda *args: done.append(args))
    win.overview.power.click()
    assert client.actions.busy("power") and not win.overview.power.isEnabled()
    win.overview.power.click()  # пока ждём ответа — второй раз не уходит
    wait(qapp, lambda: done)
    assert len(done) == 1 and done[0][0] == "power" and done[0][1] is True
    wait(qapp, lambda: win.overview.power.text() == "Включить VPN")
    client.stop()
    win.close()


def test_window_without_login_offers_to_sign_in(qapp, tmp_path):
    client = _client(0, session=False)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    wait(qapp, lambda: win.stack.currentWidget() is win.login_page)
    win.login_page.button.click()
    wait(qapp, lambda: win.login_page.error.text() == "нет pkexec")
    client.stop()
    win.close()


@pytest.mark.parametrize("choice", ["dark", "light", "system"])
def test_builtin_theme_survives_reopen(qapp, tmp_path, monkeypatch, close_qt, choice):
    from PyQt6.QtCore import QSettings

    def settings(org, app):
        assert (org, app) == ("XGW", "Desktop")
        return QSettings(str(tmp_path / "Desktop.ini"), QSettings.Format.IniFormat)

    monkeypatch.setattr(window, "QSettings", settings)
    monkeypatch.setattr(theme, "system_theme", lambda: "dark")
    prefs = settings("XGW", "Desktop")
    initial = "light" if choice != "light" else "dark"
    prefs.setValue("appearance/theme", initial)
    prefs.sync()
    win = _window(clienting.ApiClient(None), tmp_path)
    try:
        assert win.theme_choice == initial
        actions = {action.data(): action for action in win.theme_button.menu().actions()}
        assert actions[initial].isChecked()
        page = win.stack.currentWidget()
        actions[choice].trigger()
        assert win.stack.currentWidget() is page
        assert [key for key, action in actions.items() if action.isChecked()] == [choice]
        assert theme.current(qapp) == (theme.LIGHT if choice == "light" else theme.DARK)
    finally:
        close_qt(win, win.client, win.login)

    assert prefs.value("appearance/theme") == choice
    assert theme.desktop_choice(prefs, "dark") == choice
    monkeypatch.setattr(theme, "system_theme", lambda: "light")
    reopened = _window(clienting.ApiClient(None), tmp_path)
    try:
        assert reopened.theme_choice == choice
        assert theme.current(qapp) == (theme.DARK if choice == "dark" else theme.LIGHT)
        assert not reopened.theme_button.icon().isNull()
        checked = [a.data() for a in reopened.theme_button.menu().actions() if a.isChecked()]
        assert checked == [choice]
    finally:
        close_qt(reopened, reopened.client, reopened.login)


@pytest.mark.parametrize("saved", [None, "invalid"])
def test_builtin_theme_uses_light_without_a_valid_preference(
    qapp, tmp_path, monkeypatch, close_qt, saved,
):
    settings = SimpleNamespace(value=lambda key: saved)
    monkeypatch.setattr(window, "QSettings", lambda *_: settings)
    win = _window(clienting.ApiClient(None), tmp_path)
    try:
        assert win.theme_choice == "light"
        assert theme.current(qapp) == theme.LIGHT
        assert theme.desktop_choice(settings, "dark") == "dark"
    finally:
        close_qt(win, win.client, win.login)


def test_second_start_raises_the_first_window(qapp):
    name = f"xgw-gui-test-{os.getpid()}"
    raised = []
    first = gui_app.SingleInstance(name)
    assert first.listen(lambda: raised.append(1))
    assert gui_app.SingleInstance(name).notify_running()
    wait(qapp, lambda: raised)
    first.server.close()
    assert not gui_app.SingleInstance(name + "-none").notify_running()


def test_live_gui_socket_survives_startup_collision(qapp):
    name = f"xgw-gui-race-{os.getpid()}"
    first = gui_app.SingleInstance(name, "same")
    second = gui_app.SingleInstance(name, "same")
    raised = []
    try:
        assert first.listen(lambda: raised.append("first"))
        assert not second.listen(lambda: raised.append("second"))
        assert second.claim(lambda: raised.append("second"), lambda: None) == 0
        wait(qapp, lambda: raised)
        assert raised == ["first"]
    finally:
        second.server.close()
        first.server.close()


def test_gui_recovers_stale_socket(qapp):
    with TemporaryDirectory(prefix="xgw-ipc-") as temp:
        endpoint = str(Path(temp) / "gui.sock")
        with socket.socket(socket.AF_UNIX) as stale:
            stale.bind(endpoint)
        single = gui_app.SingleInstance(endpoint)
        raised = []
        try:
            assert single.claim(lambda: raised.append(True), lambda: None) is None
            assert gui_app.SingleInstance(endpoint).notify_running()
            wait(qapp, lambda: raised)
        finally:
            single.server.close()


def test_gui_keeps_regular_file_at_socket_path(qapp, capsys):
    with TemporaryDirectory(prefix="xgw-ipc-") as temp:
        endpoint = Path(temp) / "gui.sock"
        endpoint.write_text("keep", encoding="utf-8")
        single = gui_app.SingleInstance(str(endpoint))
        try:
            assert single.claim(lambda: None, lambda: None) == 2
            assert endpoint.read_text(encoding="utf-8") == "keep"
            assert "не удалось занять локальный сокет" in capsys.readouterr().err
        finally:
            single.server.close()


def test_launcher_default_and_persistent_builtin_rollback(tmp_path, monkeypatch, qapp):
    from vpn_ui import main_xgw
    from xgw.cli import main

    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.setattr(os, "geteuid", lambda: 1000)
    monkeypatch.setattr(main_xgw, "main", lambda argv: 17)
    monkeypatch.setattr(gui_app.SingleInstance, "notify_desktop", lambda self: True)
    monkeypatch.setattr(sys, "path", list(sys.path))
    assert main(["gui"]) == 17
    assert main(["gui", "--builtin"]) == 0
    assert main(["gui"]) == 17
    assert main(["gui", "--set-default", "builtin"]) == 0
    assert main(["gui"]) == 0
    assert main(["gui", "--set-default", "proton"]) == 0
    assert main(["gui"]) == 17
    received = []
    monkeypatch.setattr(main_xgw, "main", lambda argv: received.append(argv) or 17)
    assert main(["gui", "--set-default", "proton-native"]) == 0
    assert main(["gui"]) == 17
    assert main(["gui", "--builtin"]) == 0
    assert main(["gui", "--set-default", "proton"]) == 0
    assert main(["gui"]) == 17
    assert received == [["--native-titlebar"], []]


def test_new_version_replaces_the_open_window_of_the_old_one(qapp):
    name = f"xgw-gui-test-swap-{os.getpid()}"
    raised, replaced = [], []
    old = gui_app.SingleInstance(name, "old")
    assert old.listen(lambda: raised.append(1), lambda: replaced.append(1))
    assert gui_app.SingleInstance(name, "old").notify_running()  # та же версия — вперёд
    wait(qapp, lambda: raised)
    assert not gui_app.SingleInstance(name, "new").notify_running()  # другая — замена
    assert replaced and not old.server.isListening()
    fresh = gui_app.SingleInstance(name, "new")
    assert fresh.listen(lambda: None)
    fresh.server.close()
    legacy = gui_app.SingleInstance(name + "-proton", "old-proton")
    assert legacy.listen(lambda: None, lambda: replaced.append(2))
    assert not fresh.notify_desktop()
    assert replaced == [1, 2] and not legacy.server.isListening()
    assert len(gui_app.code_stamp()) == 16


@pytest.fixture
def proton_launch_stamp(tmp_path, monkeypatch, qapp):
    from vpn_ui import main_xgw
    from vpn_ui.views import main_window
    from xgw.gui import bundle

    tree = tmp_path / "vpn_ui"
    assets = ("assets/map_points.json", "assets/icons/InfoCircle_16.svg",
              "assets/illustrations/dark/settings.png")
    for name in (*assets, "main_xgw.py"):
        path = tree / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"old")
    manifest = tmp_path / "proton-files.txt"
    manifest.write_text("\n".join((*assets, "main_xgw.py")), encoding="utf-8")
    monkeypatch.setattr(bundle, "MANIFEST", manifest)
    monkeypatch.setattr(main_xgw, "__file__", str(tree / "main_xgw.py"))
    monkeypatch.setattr(main_window, "prepare_application", lambda _app: None)
    monkeypatch.setattr(gui_app, "code_stamp", lambda: "base-code")
    monkeypatch.setattr(os, "geteuid", lambda: 1000)

    def launch(*args):
        stamps = []

        def capture(instance):
            stamps.append(instance.stamp)
            return True

        with monkeypatch.context() as patch:
            patch.setattr(gui_app.SingleInstance, "notify_desktop", capture)
            assert main_xgw.main(list(args)) == 0
        stamp, = stamps
        return stamp

    return tree, launch


@pytest.mark.parametrize("name", (
    "assets/map_points.json",
    "assets/icons/InfoCircle_16.svg",
    "assets/illustrations/dark/settings.png",
))
def test_proton_launch_stamp_changes_with_packaged_asset(proton_launch_stamp, name):
    tree, launch = proton_launch_stamp
    before = launch()
    path = tree / name
    stat = path.stat()
    path.write_bytes(b"new")
    os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    assert launch() != before
    path.write_bytes(b"old")
    assert launch() == before


def test_proton_launch_stamp_tracks_optional_packaged_asset_presence(proton_launch_stamp):
    tree, launch = proton_launch_stamp
    before = launch()
    path = tree / "assets/icons/InfoCircle_16.svg"
    path.unlink()
    assert launch() != before
    path.write_bytes(b"old")
    assert launch() == before


def test_proton_launch_stamp_keeps_existing_code_and_frame_rules(proton_launch_stamp):
    tree, launch = proton_launch_stamp
    before = launch()
    (tree / "assets/local-preview.svg").write_bytes(b"not in manifest")
    (tree / "README.md").write_bytes(b"notes")
    os.utime(tree / "assets/map_points.json", (1, 1))
    assert launch("--theme", "light") == before
    assert launch("--native-titlebar") != before
    (tree / "main_xgw.py").write_bytes(b"new")
    assert launch() != before


def test_proton_asset_update_replaces_open_instance(qapp, proton_launch_stamp):
    tree, launch = proton_launch_stamp
    raised, replaced = [], []
    with TemporaryDirectory(prefix="xgw-ipc-") as temp:
        name = str(Path(temp) / "gui.sock")
        old = gui_app.SingleInstance(name, launch())
        try:
            assert old.listen(lambda: raised.append(True), lambda: replaced.append(True))
            assert gui_app.SingleInstance(name, launch()).notify_running()
            wait(qapp, lambda: raised)
            (tree / "assets/map_points.json").write_bytes(b"new")
            fresh = gui_app.SingleInstance(name, launch())
            try:
                assert not fresh.notify_running()
                assert replaced == [True] and not old.server.isListening()
                assert fresh.listen(lambda: raised.append(True))
                assert gui_app.SingleInstance(name, launch()).notify_running()
                wait(qapp, lambda: len(raised) == 2)
            finally:
                fresh.server.close()
        finally:
            old.server.close()


def test_status_word_hint_covers_the_row_and_closing_quits(qapp, demo, tmp_path):
    """У строки — карточка с параметрами, у узкой правой колонки — короткое состояние."""
    import faulthandler

    client = _client(demo.port)
    win = _window(client, tmp_path)
    quits = []

    class App:
        def quit(self):
            quits.append(1)

    gui_app._watch_exit(win, App())
    win.resize(1024, 720)
    win.show()
    client.start()
    wait(qapp, lambda: win.overview.members.visible_rows())
    row = win.overview.members.visible_rows()[0]
    status = row.holder.toolTip()
    assert status and row.dot.toolTip() == status
    details = row.toolTip()
    assert row.name.text() in details
    assert all(text in details for text in ("Состояние", "Скорость", "Задержка"))
    win.close()
    faulthandler.cancel_dump_traceback_later()  # в тесте процесс не завершать
    assert quits == [1]


def test_builtin_keeps_empty_subscription_until_hidden(qapp, close_qt):
    from xgw.gui.pages import ServersPage, SubscriptionsPage

    client = SimpleNamespace(session=object(), actions=SimpleNamespace(busy=lambda _: False))
    main = SimpleNamespace(client=client)
    page, manage = ServersPage(main), SubscriptionsPage(main)
    state = dict(subscriptions=[{"name": "primary"}, {"name": "backup"}],
                 sources=["primary", "backup"], servers=[])
    try:
        page.show_state(state)
        manage.show_state(state)
        assert not page.groups["backup"].isHidden()
        assert not page.groups["backup"].group.items
        assert manage.title.text() == "Подписки (2)"
        assert manage.cards[1][1]["name"].text() == "backup"
        state.update(subscriptions=[{"name": "primary"}], sources=["primary"],
                     hidden_subscriptions=[{"name": "backup"}])
        page.show_state(state)
        manage.show_state(state)
        assert page.groups["backup"].isHidden() and manage.cards[1][0].isHidden()
        assert manage.title.text() == "Подписки (1) · убрано: 1"
        assert not manage.hidden_rows[0][0].isHidden()
        assert manage.hidden_rows[0][1].text() == "backup"
    finally:
        close_qt(page, manage)


def test_builtin_mobile_group_is_separate_and_requires_confirmation(qapp, close_qt):
    from xgw.gui.pages import ServersPage

    calls = []
    client = SimpleNamespace(session=object(), actions=SimpleNamespace(busy=lambda _: False),
                             act=lambda name, body, **kw: calls.append((name, body)))
    page = ServersPage(SimpleNamespace(client=client))
    row = dict(name="бел. списки", sources=["A", "B"], source="A", fingerprint="1234abcd",
               status="member", tag="proxy-nl-1234", alive=True)
    state = dict(now=100, updated=100, mobile_lists=False, mobile_servers=[row])
    try:
        page.show_state(state)
        assert not page.groups
        page.subscription_filter.button(2).click()
        card, = page.groups["mobile:"].cards
        assert "A, B" in card.name.text() and card.choose.isHidden()
        page.confirm = lambda *_: False
        page.mobile_toggle.click()
        assert calls == []
        page.confirm = lambda *_: True
        page.mobile_toggle.click()
        assert calls == [("mobile-lists", {"on": True, "confirmed": True})]
        page.show_state(dict(state, mobile_lists=True))
        assert not card.choose.isHidden()
        page.mobile_toggle.click()
        assert calls[-1] == ("mobile-lists", {"on": False, "confirmed": False})
        page.show_state(dict(state, mobile_servers=[]))
        assert page.mobile_toggle.isHidden() and page.subscription_filter.checkedId() == 0
    finally:
        close_qt(page)


def test_servers_page_reports_why_speed_measurement_is_waiting(qapp):
    from xgw.gui.pages import ServersPage

    actions = SimpleNamespace(busy=lambda _key: False)
    client = SimpleNamespace(actions=actions, session=object())
    page = ServersPage(SimpleNamespace(client=client))
    reason = "Замер скорости ждёт подключения к интернету."
    try:
        page.show_state({"busy": {"speed": True}})
        assert page.speed_note.isHidden() and not page.speed_all.isEnabled()
        page.show_state({"busy": {"speed": True}, "speed_wait": reason})
        assert not page.speed_note.isHidden() and page.speed_note.text() == reason
        page.show_state({"busy": {"speed_one": ["aaa"]}, "speed_wait": reason})
        assert not page.speed_note.isHidden() and page.speed_all.isEnabled()
        page.show_state({"busy": {"speed_one": ["aaa"]}})
        assert page.speed_note.isHidden() and page.speed_note.text() == ""
        page.show_state({"busy": {"speed_one": []}, "speed_wait": reason})
        assert page.speed_note.isHidden()
    finally:
        page.close()


def test_servers_page_acts_through_the_panel(qapp, demo, tmp_path):
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    wait(qapp, lambda: win.state is not None)
    win.nav.setCurrentRow(1)
    page = win.servers
    wait(qapp, lambda: page.groups and any(not w.isHidden() for w in page.groups.values()))
    cards = [card for group in page.groups.values() for card in group.cards
             if not card.isHidden() and card.item is not None]
    germany = next(card for card in cards if card.item.code == "DE")
    done = []
    client.actionFinished.connect(lambda *args: done.append(args))
    germany.choose.click()
    wait(qapp, lambda: done)
    assert done[-1][0] == "pin" and done[-1][1] is True
    page.priority(germany.item, "high")
    wait(qapp, lambda: len(done) >= 2)
    assert done[-1][0].startswith("priority:") and done[-1][1] is True
    page.confirm = lambda title, text, yes: True
    page.remove(germany.item)
    wait(qapp, lambda: len(done) >= 3)
    assert done[-1][0] == "servers" and done[-1][1] is True
    page.search.setText("финл")
    assert all(card.item.code == "FI" for group in page.groups.values() if not group.isHidden()
               for card in group.cards if not card.isHidden())
    page.tab_buttons[1].click()
    assert page.pool_observe.isVisible() and not page.pool_house.isVisible()
    client.stop()
    win.close()


def test_pool_list_discards_the_old_region_and_keeps_the_search(qapp, demo, tmp_path, monkeypatch):
    region = "EU"
    requests = []
    release = {key: threading.Event() for key in ("EU", "US")}
    original = demo.state

    def state():
        # Older summaries may already contain a region without computed_at.
        return original() | {"free_pool": {"mode": "observe", "summary": {"region": region}}}

    def pool_servers():
        requested = region
        requests.append(requested)
        release[requested].wait(5)
        return {"mode": "observe", "region": requested, "servers": []}

    monkeypatch.setattr(demo, "state", state)
    monkeypatch.setattr(demo, "pool_servers", pool_servers)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        win.nav.setCurrentRow(1)
        page = win.servers
        page.search.setText("учебный")
        page.tab_buttons[1].click()
        wait(qapp, lambda: requests == ["EU"])

        region = "US"
        client.poll_soon(0)
        wait(qapp, lambda: win.state["free_pool"]["summary"]["region"] == "US")
        assert requests == ["EU"]
        release["EU"].set()
        wait(qapp, lambda: requests == ["EU", "US"])
        assert page.pool is None
        release["US"].set()
        wait(qapp, lambda: page.pool is not None)
        assert page.pool["region"] == "US"
        assert page.search.text() == "учебный"
        page.show_state(win.state)
        assert not client.side["pool"].busy
    finally:
        for event in release.values():
            event.set()
        win.close()


@pytest.mark.parametrize("failure", ["http", "mismatch"])
def test_pool_list_keeps_read_warning_until_success(qapp, demo, tmp_path, monkeypatch, failure):
    generation = 1
    failing = False
    attempts = []
    original = demo.state

    def state():
        return original() | {"free_pool": {"mode": "observe", "summary": {
            "region": "EU", "computed_at": generation,
        }}}

    def pool_servers():
        attempts.append(generation)
        if failing and failure == "http":
            raise paneling.Refused(
                HTTPStatus.SERVICE_UNAVAILABLE, "Список серверов бесплатного пула недоступен",
            )
        return {"mode": "observe", "region": "US" if failing else "EU", "servers": [
            {"id": str(generation), "source": "mahdibland", "name": f"учебный {generation}"},
        ]}

    monkeypatch.setattr(demo, "state", state)
    monkeypatch.setattr(demo, "pool_servers", pool_servers)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        win.nav.setCurrentRow(1)
        page = win.servers
        page.search.setText("учебный")
        page.tab_buttons[1].click()
        wait(qapp, lambda: page.pool_key == ("observe", "EU", 1))

        failing = True
        generation = 2
        client.poll_soon(0)
        wait(qapp, lambda: 2 in attempts and not client.side["pool"].busy)
        assert page.pool["servers"][0]["name"] == "учебный 1"
        assert page.pool_key == ("observe", "EU", 1)
        prefix = ("Список серверов не получен" if failure == "http"
                  else "Список серверов не соответствует текущей сводке.")
        note = page.pool_empty.text()
        assert not page.pool_empty.isHidden() and note.startswith(prefix)
        assert "Показан последний полученный список." in note

        failing = False
        page.show_state(win.state)
        assert not page.pool_empty.isHidden() and page.pool_empty.text() == note
        wait(qapp, lambda: page.pool_key == ("observe", "EU", 2))
        assert page.pool["servers"][0]["name"] == "учебный 2"
        assert page.pool_empty.isHidden() and not page.pool_empty.text()
        assert page.search.text() == "учебный"
    finally:
        win.close()


def test_devices_page_only_changes_routes_through_the_panel(qapp, demo, tmp_path, monkeypatch):
    sent = []

    def act(name, body):
        sent.append((name, body))
        return panel_demo.actions.Outcome(0, "Готово")

    monkeypatch.setattr(demo, "_act", act)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    wait(qapp, lambda: win.state is not None)
    win.nav.setCurrentRow(3)
    page = win.devices
    fixed = next(card for card in page.cards.values() if card.item.locked)
    card = next(card for card in page.cards.values() if not card.item.bypass)
    assert not fixed.bypass.isEnabled() and fixed.route.isHidden()
    assert card.route.isEnabled() and card.route.currentData() == ""
    done = []
    client.actionFinished.connect(lambda *args: done.append(args))
    selected = card.route.itemData(1)
    card.route.setCurrentIndex(1)
    card.route.activated.emit(1)
    wait(qapp, lambda: len(done) == 1)
    assert sent == [("device/route", {"mac": card.item.mac, "server": selected})]
    assert card.route.currentData() == ""
    page.confirm = lambda *_args: False
    card.bypass.click()
    assert not client.actions.busy(f"device:{card.item.mac}")
    page.confirm = lambda *_args: True
    card.bypass.click()
    wait(qapp, lambda: len(done) == 2)
    assert sent[1] == ("device", {"mac": card.item.mac, "bypass": True})
    client.stop()
    win.on_link(clienting.LINK_OFFLINE, "")
    assert not card.bypass.isEnabled() and not card.route.isEnabled()
    win.close()


@pytest.mark.parametrize("final_days, heading", [(7, "За 7 дней"), (1, "Сегодня")])
def test_traffic_discards_a_late_reply_after_period_changes(
        qapp, demo, tmp_path, monkeypatch, final_days, heading):
    fetched = []
    first, second = threading.Event(), threading.Event()
    original = demo.traffic

    def traffic(days):
        fetched.append(days)
        (first if len(fetched) == 1 else second).wait(10)
        return original(days)

    monkeypatch.setattr(demo, "traffic", traffic)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        assert fetched == []
        win.nav.setCurrentRow(4)
        wait(qapp, lambda: fetched == ["1"])
        page = win.traffic
        page.periods.button(7).click()
        if final_days == 1:
            page.periods.button(1).click()
        assert fetched == ["1"]
        first.set()
        wait(qapp, lambda: fetched == ["1", str(final_days)])
        assert page.report is None and page.table.isHidden()
        second.set()
        wait(qapp, lambda: page.report is not None)
        assert page.report.period.startswith(heading) and not page.table.isHidden()
        assert page.devices.text(1) == "0 КБ"
        assert page.exits.child(0).text(0) == "Напрямую (мимо VPN)"
    finally:
        first.set()
        second.set()
        win.close()


@pytest.mark.parametrize("failure", ["error", "busy", "incomplete"])
def test_traffic_retries_the_selected_period_after_a_panel_error(
        qapp, demo, tmp_path, monkeypatch, failure):
    day = usage.today()
    with closing(Store(demo.paths.db_file)) as writer:
        writer.add_usage(day, [(usage.WAN, usage.WAN, 3000, 9000, 0)])
    fail = threading.Event()
    original = demo.traffic

    def traffic(days):
        if fail.is_set():
            if failure == "incomplete":
                return original(days) | {"wan": {"down": True, "up": 3000}}
            if failure == "busy":
                return {"days": int(days), "error": "уже формируются другие отчёты о трафике"}
            return {"days": int(days), "error": "учёт трафика не прочитан"}
        return original(days)

    monkeypatch.setattr(demo, "traffic", traffic)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        page = win.traffic
        page.periods.button(7).click()
        win.nav.setCurrentRow(4)
        wait(qapp, lambda: page.report is not None)
        previous = page.report
        assert previous.period.startswith("За 7 дней")
        row = page.exits.child(1)
        assert (row.text(0), row.text(1), row.text(2)) == (
            "Всего через провайдера (WAN)", "9 КБ", "3 КБ")

        fail.set()
        page.last_attempt -= 61
        page.refresh()
        wait(qapp, lambda: bool(page.error))
        assert page.report is previous and not page.table.isHidden()
        assert "последние полученные данные" in page.note.text()
        if failure == "incomplete":
            assert page.error == "Панель вернула неполный отчёт"

        demo.stop()
        with closing(Store(demo.paths.db_file)) as writer:
            writer.add_usage(day, [(usage.WAN, usage.WAN, 0, 3000, 0)])
        fail.clear()
        demo.start()
        page.last_attempt -= 11
        page.refresh()
        wait(qapp, lambda: not page.error and page.report is not previous)
        assert page.periods.checkedId() == 7 and page.report.period.startswith("За 7 дней")
        assert (page.exits.child(1).text(1), page.exits.child(1).text(2)) == ("12 КБ", "3 КБ")
    finally:
        win.close()


def test_tailscale_status_qt_updates_existing_peer_without_claiming_a_route(qapp):
    from xgw.gui.operations import ExtraPage

    page = ExtraPage(SimpleNamespace(stale=False))
    peer = {"name": "phone", "ip": "100.64.1.9", "LastProtocol": "historical-marker"}
    card = {"state": "running", "peers": [peer], "exit": {"advertised": True}}
    try:
        page.show_state({"tailscale": card})
        assert "Статус связи неизвестен" in page.ts_note.text()
        assert "одобрения неизвестен" in page.tailscale.items["exit"].detail.text()
        item = page.tailscale.items["peer:100.64.1.9"]
        assert "статус неизвестен" in item.detail.text()
        for online, label in [(True, "в сети"), (False, "не в сети"), (None, "статус неизвестен")]:
            peer["online"] = online
            card["self_online"] = True
            page.show_state({"tailscale": card})
            assert page.tailscale.items["peer:100.64.1.9"] is item
            assert item.detail.text() == f"100.64.1.9 · {label} · Правило VPN"
        card["self_online"] = False
        peer["direct"] = True
        page.show_state({"tailscale": card})
        assert "Нет связи" in page.ts_note.text()
        assert "Правило без VPN" in item.detail.text()
        assert "historical-marker" not in item.detail.text()
    finally:
        page.close()
        page.deleteLater()
        qapp.processEvents()


def test_diagnostics_and_extra_use_panel_actions_and_confirm_changes(qapp, demo, tmp_path,
                                                                  monkeypatch):
    sent = []
    original = demo.state

    def state():
        data = original()
        now = data["now"]
        data["netcheck"] = {"at": now, "checks": [
            {"name": "DNS", "level": "WARN", "text": "проверить"}]}
        data["tailscale"] = {"state": "running", "ssh": False}
        data["phones"] = {"available": True}
        data["cores"] = {"rows": [{"core": "xray", "title": "Xray", "installed": "26.1.1",
                                   "latest": {"version": "26.2.2"}, "previous": "26.1.0"}]}
        return data

    def act(name, body):
        sent.append((name, body))
        return panel_demo.actions.Outcome(0, "Готово")

    monkeypatch.setattr(demo, "state", state)
    monkeypatch.setattr(demo, "_act", act)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        done = []
        client.actionFinished.connect(lambda *args: done.append(args))
        win.nav.setCurrentRow(5)
        page = win.diagnostics
        assert page.checks.items["0"].title.text() == "DNS · Внимание"
        assert page.events.items
        saved = win.state["netcheck"]
        page.show_state(win.state | {"netcheck": {"checks": saved["checks"]}})
        assert page.check_note.text() == "Время сохранённой проверки неизвестно."
        assert page.checks.items["0"].title.text() == "DNS · Внимание"
        page.show_state(win.state | {"netcheck": saved | {"save_failed": True}})
        assert "Результат проверки сети не сохранён" in page.check_note.text()
        assert "Проверено" in page.check_note.text()
        assert page.checks.items["0"].title.text() == "DNS · Внимание"
        assert page.run.isEnabled()
        page.show_state(win.state | {"netcheck": saved | {"running": True}})
        assert page.check_note.text() == "Проверяю сеть…" and not page.run.isEnabled()
        page.show_state(win.state | {"netcheck": {"running": False, "read_failed": True}})
        assert page.check_note.text() == "Не удалось прочитать сохранённую проверку сети."
        assert page.run.isEnabled() and page.events.items
        page.show_state(win.state | {"events": [], "events_read_failed": True})
        assert page.events_note.text() == "Не удалось прочитать журнал событий."
        assert "Проверено" in page.check_note.text()
        page.show_state(win.state | {"events": []})
        assert page.events_note.text() == "Событий пока нет"
        page.show_state(win.state)
        assert page.events_note.isHidden()
        assert "Проверено" in page.check_note.text()
        assert page.checks.items["0"].title.text() == "DNS · Внимание"
        page.run.click()
        wait(qapp, lambda: len(done) == 1)
        assert sent == [("netcheck", {})]
        win.nav.setCurrentRow(6)
        extra = win.extra
        ssh = extra.tailscale.items["ssh"].buttons[0]
        pair = extra.phones.items["pair"].buttons[0]
        update = extra.cores.items["xray"].buttons[0]
        rollback = extra.cores.items["xray"].buttons[1]
        core_card = win.state["cores"]
        for update_status, expected in (
            ({"active": True, "queued": True, "job": {"state": "ok", "text": "Прежний итог"}},
             "Задание ждёт запуска службы"),
            ({"active": True, "queued": False, "job": {"state": "running", "stage": "Проверяю"}},
             "Проверяю"),
            ({"active": True}, "Выполняется задание для ядра"),
        ):
            extra.show_state(win.state | {"cores": core_card | update_status})
            assert extra.core_note.text() == expected
            assert not update.isEnabled()
        extra.show_state(win.state)
        assert update.isEnabled()
        extra.confirm = lambda *_args: False
        for button in (ssh, pair, update, rollback):
            button.click()
        assert not client.actions.running
        extra.confirm = lambda *_args: True
        for number, button in enumerate((ssh, pair, update, rollback), 2):
            button.click()
            wait(qapp, lambda target=number: len(done) == target)
        assert sent[1:] == [
            ("tailscale/ssh", {"on": True}), ("phones/pair", {}),
            ("cores/update", {"core": "xray", "version": "26.2.2"}),
            ("cores/rollback", {"core": "xray", "version": "26.1.0"}),
        ]
        client.stop()
        fixture = state()
        fixture["phones"]["pairing"] = {"until": time.time() + 300, "qr": ["0" * 21] * 21}
        win.on_state(fixture)
        assert extra.pair_qr.isVisible()
        win.on_link(clienting.LINK_OFFLINE, "")
        assert extra.pair_qr.isHidden() and not update.isEnabled()
    finally:
        win.close()


@pytest.mark.parametrize(("index", "action", "version"), [
    (0, "cores/update", "26.2.2"), (1, "cores/rollback", "26.1.0"),
])
def test_core_confirmation_is_discarded_after_qt_session_changes(
    qapp, demo, tmp_path, monkeypatch, index, action, version,
):
    original_state = demo.state
    sent = []

    def state():
        return original_state() | {"cores": {"rows": [{
            "core": "xray", "installed": "26.1.1",
            "latest": {"version": "26.2.2"}, "previous": "26.1.0",
        }]}}

    def act(name, body):
        sent.append((name, body))
        return panel_demo.actions.Outcome(0, "Готово")

    monkeypatch.setattr(demo, "state", state)
    monkeypatch.setattr(demo, "_act", act)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    done = []
    client.actionFinished.connect(lambda *args: done.append(args))
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        win.nav.setCurrentRow(6)
        page = win.extra
        button = page.cores.items["xray"].buttons[index]
        assert button.isEnabled()

        def renew_session(*_args):
            # Вход на ту же панель может вернуть тот же cookie.
            client.set_session(model.Session(demo.port, COOKIE))
            wait(qapp, lambda: client.state is not None)
            return True

        page.confirm = renew_session
        button.click()
        assert not client.actions.busy("cores") and not sent
        assert button.isEnabled()

        page.confirm = lambda *_args: True
        button.click()
        wait(qapp, lambda: done)
        assert done[0][:2] == ("cores", True)
        assert sent == [(action, {"core": "xray", "version": version})]
    finally:
        win.close()


def test_subscription_labels_preserve_literal_text_on_refresh(qapp):
    from PyQt6.QtCore import Qt

    from xgw.gui.pages import SubscriptionsPage

    actions = SimpleNamespace(busy=lambda _key: False)
    page = SubscriptionsPage(SimpleNamespace(client=SimpleNamespace(actions=actions)))
    markup = "<b>А &amp; Б</b>"
    try:
        page.show_state({"subscriptions": [{"name": "Обычное имя"}]})
        _, labels = page.cards[0]
        page.show_state({"subscriptions": [{"name": markup, "host": markup, "error": markup}]})
        assert page.cards[0][1] is labels
        expected = {
            "name": markup,
            "sub": f"{markup} · серверов: 0 · ещё не получена",
            "error": f"Не обновилась: {markup}",
        }
        for key, text in expected.items():
            widget = labels[key]
            assert widget.textFormat() == Qt.TextFormat.PlainText
            widget.setSelection(0, len(text))
            assert widget.selectedText() == text
    finally:
        page.close()


def test_subscription_refresh_wait_note_follows_current_state(qapp):
    from xgw.gui.pages import SubscriptionsPage

    actions = SimpleNamespace(busy=lambda _key: False)
    page = SubscriptionsPage(SimpleNamespace(client=SimpleNamespace(actions=actions)))
    reason = "Обновление подписок ждёт подключения к интернету."
    try:
        page.show_state({"busy": {"refresh": True}})
        assert page.refresh_note.isHidden() and not page.refresh.isEnabled()
        page.show_state({"busy": {"refresh": True}, "refresh_wait": reason})
        assert not page.refresh_note.isHidden() and page.refresh_note.text() == reason
        page.show_state({"busy": {"refresh": False}, "refresh_wait": reason})
        assert page.refresh_note.isHidden() and page.refresh_note.text() == ""
        assert page.refresh.isEnabled()
    finally:
        page.close()


def test_subscriptions_page_adds_a_link_and_clears_the_field_only_on_success(qapp, demo,
                                                                             tmp_path):
    client = _client(demo.port)
    win = _window(client, tmp_path)
    win.show()
    client.start()
    wait(qapp, lambda: win.state is not None)
    win.nav.setCurrentRow(2)
    page = win.subscriptions
    wait(qapp, lambda: page.cards and not page.cards[0][0].isHidden())
    assert page.cards[0][1]["name"].text() == "main" and page.cards[0][1]["edit"].isHidden()
    assert not page.cards[0][1]["remove"].isHidden()  # из config.toml — убрать можно (п. 337)
    assert page.hidden_title.isHidden()
    done = []
    client.actionFinished.connect(lambda *args: done.append(args))
    page.text.setPlainText("это не ссылка")
    page.add.click()
    wait(qapp, lambda: done)
    assert done[-1][1] is False and page.text.toPlainText() == "это не ссылка"
    page.text.setPlainText("trojan://secret@example.org:443#Новый")
    page.add.click()
    wait(qapp, lambda: len(done) >= 2)
    assert done[-1][1] is True and page.text.toPlainText() == ""
    client.stop()
    win.close()


def test_subscription_form_sends_user_agent_or_the_happ_preset(qapp, demo, tmp_path):
    client = _client(demo.port)
    win = _window(client, tmp_path)
    page = win.subscriptions
    sent = []

    def send(name, body, key=None):
        sent.append((name, body))
        return True

    client.act = send
    page.text.setPlainText("https://example.org/s")
    page.agent.setText("Clash")
    page._add()
    page.happ.setChecked(True)
    assert not page.agent.isEnabled()
    page._add()
    assert sent[0][1]["user_agent"] == "Clash" and "preset" not in sent[0][1]
    assert sent[1][1]["preset"] == "happ" and "user_agent" not in sent[1][1]
    page.text.setPlainText("http://example.org/s")
    page.confirm = lambda *_args: False
    page._add()
    assert len(sent) == 2

    def renew_session(*_args):
        client.set_session(model.Session(demo.port, COOKIE))
        return True

    page.confirm = renew_session
    page._add()
    assert len(sent) == 2 and page.text.toPlainText() == "http://example.org/s"

    def change_draft(*_args):
        page.text.setPlainText("http://example.org/new")
        return True

    page.confirm = change_draft
    page._add()
    assert len(sent) == 2 and page.text.toPlainText() == "http://example.org/new"

    page.confirm = lambda *_args: True
    page._add()
    assert sent[-1] == ("add", {"text": "http://example.org/new", "name": "",
                                "allow_http": True, "preset": "happ"})
    page.action_done("add", True)
    assert page.agent.text() == "" and not page.happ.isChecked() and page.agent.isEnabled()
    win.close()


def test_subscription_form_keeps_a_new_draft_after_success(qapp, demo, tmp_path, monkeypatch):
    entered, release = threading.Event(), threading.Event()
    sent = []

    def act(name, body):
        sent.append((name, body))
        if len(sent) == 1:
            entered.set()
            assert release.wait(8)
        return panel_demo.actions.Outcome(0, "Готово")

    monkeypatch.setattr(demo, "_act", act)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    done = []
    client.actionFinished.connect(lambda *args: done.append(args))
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        win.nav.setCurrentRow(2)
        page = win.subscriptions
        page.text.setPlainText("https://example.org/first")
        page.name.setText("Первая")
        page.add.click()
        wait(qapp, entered.is_set)
        assert not page.add.isEnabled()

        page.text.setPlainText("https://example.org/second")
        page.name.setText("Вторая")
        page.agent.setText("Clash")
        page.happ.setChecked(True)
        release.set()
        wait(qapp, lambda: len(done) == 1)
        assert done[0][:2] == ("add", True) and page.add.isEnabled()
        assert page.text.toPlainText() == "https://example.org/second"
        assert page.name.text() == "Вторая"
        assert page.agent.text() == "Clash"
        assert page.happ.isChecked()

        page.add.click()
        wait(qapp, lambda: len(done) == 2)
        assert sent == [
            ("add", {"text": "https://example.org/first", "name": "Первая"}),
            ("add", {"text": "https://example.org/second", "name": "Вторая", "preset": "happ"}),
        ]
        assert not page.text.toPlainText() and not page.name.text() and not page.agent.text()
        assert not page.happ.isChecked()
    finally:
        release.set()
        win.close()


def test_subscription_editor_discards_confirmation_from_an_old_session(
    qapp, demo, tmp_path, monkeypatch,
):
    from xgw.gui import pages

    original_state = demo.state
    sent = []

    def state():
        return original_state() | {"subscriptions": [{"name": "fixture", "managed": True,
                                                      "http": True, "allow_http": False}]}

    def act(name, body):
        sent.append((name, body))
        return panel_demo.actions.Outcome(0, "Готово")

    client = _client(demo.port)
    answers = iter(("cancel", "relogin", "save"))

    class FixtureDialog(pages.EditDialog):
        def exec(self):
            self.agent.setText(" Fixture/1.0 ")
            self.headers.setPlainText("X-Fixture: first:second\nunusable line")
            self.allow_http.setChecked(True)
            answer = next(answers)
            if answer == "cancel":
                return QtWidgets.QDialog.DialogCode.Rejected
            if answer == "relogin":
                client.set_session(model.Session(demo.port, COOKIE))
                wait(qapp, lambda: client.state is not None)
            return QtWidgets.QDialog.DialogCode.Accepted

    monkeypatch.setattr(pages, "EditDialog", FixtureDialog)
    monkeypatch.setattr(demo, "state", state)
    monkeypatch.setattr(demo, "_act", act)
    win = _window(client, tmp_path)
    done = []
    client.actionFinished.connect(lambda *args: done.append(args))
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        win.nav.setCurrentRow(2)
        button = win.subscriptions.cards[0][1]["edit"]
        button.click()
        button.click()
        assert not client.actions.busy("subscription/edit") and not sent
        button.click()
        wait(qapp, lambda: done)
        assert done[0][:2] == ("subscription/edit", True)
        assert sent == [("subscription/edit", {
            "name": "fixture", "user_agent": "Fixture/1.0",
            "headers": {"X-Fixture": "first:second"}, "allow_http": True,
        })]
    finally:
        win.close()


def test_subscription_removal_confirms_the_latest_warning_in_the_same_session(
    qapp, demo, tmp_path, monkeypatch,
):
    original_state = demo.state
    subscriptions = [{"name": "fixture", "managed": True}, {"name": "other"}]
    sent = []

    def state():
        return original_state() | {"subscriptions": list(subscriptions), "links": []}

    def act(name, body):
        sent.append((name, body))
        return panel_demo.actions.Outcome(0, "Готово")

    monkeypatch.setattr(demo, "state", state)
    monkeypatch.setattr(demo, "_act", act)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    done = []
    warnings = []
    client.actionFinished.connect(lambda *args: done.append(args))
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        win.nav.setCurrentRow(2)
        page = win.subscriptions
        remove = page.cards[0][1]["remove"]

        def drop_other(_title, text, _label):
            warnings.append(text)
            subscriptions.pop()
            win.on_state(state())
            return True

        page.confirm = drop_other
        remove.click()
        assert "единственная подписка" not in warnings[-1]
        assert not client.actions.busy("subscription/remove") and not sent
        assert "Список подписок изменился" in win.statusBar().currentMessage()

        def renew_session(_title, text, _label):
            warnings.append(text)
            client.set_session(model.Session(demo.port, COOKIE))
            wait(qapp, lambda: client.state is not None)
            return True

        page.confirm = renew_session
        remove.click()
        assert "единственная подписка" in warnings[-1]
        assert not client.actions.busy("subscription/remove") and not sent

        page.confirm = lambda *_args: True
        remove.click()
        wait(qapp, lambda: done)
        assert done[0][:2] == ("subscription/remove", True)
        assert sent == [("subscription/remove", {"name": "fixture"})]
    finally:
        win.close()


def test_subscription_page_rechecks_server_link_and_session_before_removal(
    qapp, demo, tmp_path, monkeypatch,
):
    original_state = demo.state
    link = {"id": "0123456789ab", "label": "Fixture", "managed": True}
    sent = []

    def state():
        return original_state() | {"links": [link]}

    def act(name, body):
        sent.append((name, body))
        return panel_demo.actions.Outcome(0, "Готово")

    monkeypatch.setattr(demo, "state", state)
    monkeypatch.setattr(demo, "_act", act)
    client = _client(demo.port)
    win = _window(client, tmp_path)
    done = []
    client.actionFinished.connect(lambda *args: done.append(args))
    win.show()
    client.start()
    try:
        wait(qapp, lambda: win.state is not None)
        win.nav.setCurrentRow(2)
        page = win.subscriptions
        remove = page.link_rows[0][3]

        def drop_link(*_args):
            win.on_state(state() | {"links": []})
            return True

        page.confirm = drop_link
        remove.click()
        assert not client.actions.busy("link/remove") and not sent
        assert "Список ссылок изменился" in win.statusBar().currentMessage()
        win.on_state(state())

        def renew_session(*_args):
            client.set_session(model.Session(demo.port, COOKIE))
            wait(qapp, lambda: client.state is not None)
            return True

        page.confirm = renew_session
        remove.click()
        assert not client.actions.busy("link/remove") and not sent

        page.confirm = lambda *_args: True
        remove.click()
        wait(qapp, lambda: done)
        assert done[0][:2] == ("link/remove", True)
        assert sent == [("link/remove", {"id": link["id"]})]
    finally:
        win.close()
