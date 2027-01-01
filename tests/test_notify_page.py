"""Уведомления на рабочий стол и страница статуса для домашней сети."""

import http.client
import json
import time
from urllib.parse import quote, urlencode

import pytest
from fakesys import FakeSystem

from xgw import config, fetch
from xgw.net.cmd import CommandError
from xgw.paths import Paths
from xgw.watch import notify, status, status_page
from xgw.watch.notify import Notifier

# --- рабочий стол -----------------------------------------------------------------


@pytest.fixture()
def desktop(tmp_path):
    system = FakeSystem()
    system.sessions = [
        {"session": "c1", "uid": 120, "user": "gdm", "class": "greeter"},
        {"session": "3", "uid": 1000, "user": "andre", "class": "user"},
    ]
    system.session_props = {"Type": "wayland", "Active": "yes", "Remote": "no"}
    (tmp_path / "1000").mkdir()
    (tmp_path / "1000" / "bus").write_text("", encoding="ascii")
    return system, tmp_path


def test_desktop_user_is_the_graphical_session_owner(desktop):
    system, run_user = desktop
    assert notify.find_desktop_user(system, run_user) == ("andre", 1000)
    # Экран входа (class=greeter) не спрашиваем вовсе.
    assert system.commands("loginctl", "show-session") == [
        ("loginctl", "show-session", "3", "-p", "Type", "-p", "Active", "-p", "Remote")]


@pytest.mark.parametrize(
    "props",
    [{"Type": "tty", "Active": "yes", "Remote": "no"},
     {"Type": "x11", "Active": "yes", "Remote": "yes"}],
)
def test_text_and_remote_sessions_get_no_desktop_notification(desktop, props):
    system, run_user = desktop
    system.session_props = props
    assert notify.find_desktop_user(system, run_user) is None


def test_no_session_bus_or_no_loginctl_means_nobody_to_notify(desktop, tmp_path):
    system, run_user = desktop
    (run_user / "1000" / "bus").unlink()
    assert notify.find_desktop_user(system, run_user) is None
    system.refuse["loginctl"] = "программа не найдена"
    assert notify.find_desktop_user(system, run_user) is None


def test_desktop_sink_runs_notify_send_as_the_session_user(desktop):
    system, run_user = desktop
    notify.desktop_sink(system, run_user)("LEAK", "выход в RU при включённом перехвате")
    call = system.calls[-1]
    assert call[:5] == ("runuser", "-u", "andre", "--", "env")
    assert call[5] == f"DBUS_SESSION_BUS_ADDRESS=unix:path={(run_user / '1000' / 'bus').as_posix()}"
    assert call[6] == "notify-send" and "--urgency=critical" in call
    assert call[-2:] == ("XGW: выход в домашнюю страну", "выход в RU при включённом перехвате")
    notify.desktop_sink(system, run_user)("rotation", "замена участников")
    assert "--urgency=normal" in system.calls[-1]
    assert system.calls[-1][-2] == "XGW: замена сервера"


def test_desktop_sink_is_silent_when_nobody_is_logged_in(desktop):
    system, run_user = desktop
    system.sessions = []
    notify.desktop_sink(system, run_user)("LEAK", "текст")
    assert not system.commands("runuser")


def test_sinks_follow_the_config():
    cfg = config.Config()
    assert len(notify.build_sinks(cfg, mark=None)) == 1  # рабочий стол включён по умолчанию
    cfg.notify.desktop = False
    assert notify.build_sinks(cfg, mark=None) == []


def test_broken_sink_does_not_break_the_others(tmp_path):
    seen: list[tuple[str, str]] = []

    def broken(kind, text):
        raise CommandError("runuser: программа не найдена")

    notifier = Notifier(tmp_path / "state.db", 10, sinks=[broken, lambda *a: seen.append(a)])
    assert notifier.event("LEAK", "выход в RU", notify=True)
    assert seen == [("LEAK", "выход в RU")]


def test_fetch_can_post(monkeypatch):
    sent: dict = {}

    class FakeConnection:
        def __init__(self, *args, **kwargs):
            self.sock = None

        def request(self, method, path, body=None, headers=None):
            sent.update(method=method, path=path, body=body, headers=headers)

        def getresponse(self):
            class Response:
                status = 200
                chunked = False

                def read(self, _limit):
                    return b"ok"

                def getheaders(self):
                    return []

            return Response()

    class FakeSocket:
        def close(self):
            pass

    monkeypatch.setattr(fetch.http.client, "HTTPConnection", FakeConnection)
    monkeypatch.setattr(fetch.marknet, "connect_marked", lambda *a, **k: FakeSocket())
    reply = fetch.fetch_url("http://203.0.113.7/send", data=b"a=1",
                            headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert reply.body == b"ok" and sent["method"] == "POST" and sent["body"] == b"a=1"
    fetch.fetch_url("http://203.0.113.7/get")
    assert sent["method"] == "GET" and sent["body"] is None


# --- страница статуса ---------------------------------------------------------------


SNAPSHOT = {
    "updated": time.time(), "daemon": True, "state": "DEGRADED", "since": time.time() - 600,
    "action": "замена участников", "xray": {"ok": True, "version": "26.3.27"},
    "capture": {"mode": "on", "lan_if": "lan0", "lan": True, "local": True,
                "bypass": ["192.168.50.20"], "loaded": True},
    "members": [
        {"tag": "proxy-nl-1", "name": "<script>alert(1)</script>", "alive": True, "delay_ms": 41},
        {"tag": "proxy-de-2", "name": "DE", "alive": False, "delay_ms": None},
    ],
    "spares": [{"tag": "spare-fr-3", "name": "FR", "verdict": "FROZEN", "bytes": 16384,
                "seconds": 5.2, "scanned": time.time()}],
    "selecting": ["proxy-nl-1"], "pin": None, "quota": {},
    "budget": {"probes_mb": 377.5, "scans_mb": 1.6, "total_mb": 379.1, "e2e_mb": 283.1,
               "limit_mb": 1024, "warnings": []},
    "events": [{"ts": time.time(), "kind": "rotation", "detail": "замена: a → <b>"}],
}
DEVICES = [
    {"ip": "192.168.50.20", "name": "tv", "mac": "02:00:00:00:00:20", "expires": 1791628983},
    {"ip": "192.168.50.139", "name": '"><img src=x>', "mac": "e2:1a:01:92:72:d5", "expires": 0},
]


def test_page_shows_state_servers_and_devices_and_escapes_foreign_text():
    page = status_page.render_page(SNAPSHOT, DEVICES, now=SNAPSHOT["updated"])
    for text in ("DEGRADED", "proxy-nl-1 ←", "мёртв", "FROZEN", "16384 Б за 5.2 с",
                 "мимо VPN", "через VPN", "бессрочно", "~379.1 МБ в сутки"):
        assert text in page, text
    # Имена серверов приходят из подписки, имена устройств — от устройств.
    assert "<script>" not in page and "&lt;script&gt;alert(1)&lt;/script&gt;" in page
    assert "<img" not in page and "&lt;b&gt;" in page
    assert 'http-equiv="refresh"' in page


def test_page_shows_the_probe_url_warning_the_node_summary_and_the_monthly_traffic():
    """То же, что в панели и `xgw status`, видно и с телефона: не отвечает адрес проверки
    (серверы при этом работают), сводка разбора подписок, расход на проверки за месяц."""
    snapshot = {
        **SNAPSHOT, "state": "PROBE_TARGET_UNREACHABLE",
        "probe_target": "Внимание: пробы всех серверов падают — вероятно, недоступен "
                        "сам probe.url (HTTP 403 <b>)",
        "nodes": {"members": 5, "spares": 65, "dropped": 4, "duplicates": 12},
        "budget": {**SNAPSHOT["budget"], "all_mb": 1169.5, "month_gb": 35.1},
    }
    page = status_page.render_page(snapshot, DEVICES)
    assert "недоступен сам probe.url (HTTP 403 &lt;b&gt;)" in page
    assert "Узлов: 5 активных, 65 запасных (отброшено 4 недоступных/служебных" in page
    assert "Всего ~1169.5 МБ в сутки, ~35.1 ГБ в месяц." in page
    # Прежний снимок (от демона старой версии) страницу не ломает.
    old = status_page.render_page(SNAPSHOT, DEVICES)
    assert "ГБ в месяц" not in old and "Узлов:" not in old


def test_lan_page_shows_watchdog_failure_alongside_last_snapshot():
    snapshot = dict(SNAPSHOT, watchdog={"tick_failed_at": time.time()})
    failed = status_page.render_page(snapshot, DEVICES)
    assert "Сбой шага watchdog" in failed
    assert "proxy-nl-1" in failed
    assert "Сбой шага watchdog" not in status_page.render_page(SNAPSHOT, DEVICES)


def test_page_without_status_and_with_stale_status():
    assert "ещё не записал статус" in status_page.render_page(None, [])
    stale = dict(SNAPSHOT, updated=time.time() - 3600)
    assert "Статус устарел" in status_page.render_page(stale, [])


def test_lan_page_distinguishes_confirmed_standalone_and_return_to_vpn():
    now = SNAPSHOT["updated"]
    snapshot = dict(SNAPSHOT, standalone_path="standalone", zapret2={
        "state": "active", "without_vpn": True, "valid_until": now + 30,
    })
    confirmed = status_page.render_page(snapshot, DEVICES, now=now)
    assert "Шлюз работает без VPN" in confirmed
    mac_cell = "<td>e2:1a:01:92:72:d5</td>"
    assert mac_cell + "<td>мимо VPN</td>" in confirmed
    expired = status_page.render_page(snapshot, DEVICES, now=now + 31)
    assert "Режим без VPN не подтверждён" in expired
    assert mac_cell + "<td>нет данных</td>" in expired
    snapshot["standalone_path"] = "vpn_restoring"
    page = status_page.render_page(snapshot, DEVICES, now=now)
    assert "Возврат к VPN: ожидается подтверждение" in page
    assert "Шлюз работает без VPN" not in page
    assert mac_cell + "<td>нет данных</td>" in page


@pytest.mark.parametrize(("changes", "age", "expected"), [
    ({}, 0, "через VPN"),
    ({}, 181, "нет данных"),
    ({"loaded": None}, 0, "нет данных"),
    ({"bypass": None}, 0, "нет данных"),
    ({"mode": "off"}, 0, "мимо VPN"),
    ({"blocked": True}, 0, "заблокирован"),
])
def test_lan_page_labels_device_route_from_confirmed_capture(changes, age, expected):
    snapshot = {**SNAPSHOT, "capture": {**SNAPSHOT["capture"], **changes}}
    body = status_page.render_page(snapshot, DEVICES, now=SNAPSHOT["updated"] + age)
    assert f"<td>e2:1a:01:92:72:d5</td><td>{expected}</td>" in body


def test_token_comes_from_config_or_is_generated_once(tmp_path):
    paths = Paths(root=tmp_path)
    cfg = config.Config()
    assert status_page.token_for(cfg, paths) == ""
    token = status_page.ensure_token(cfg, paths)
    assert len(token) >= 20 and status_page.ensure_token(cfg, paths) == token
    cfg.status.token = "свой-токен"
    assert status_page.ensure_token(cfg, paths) == "свой-токен"


def test_page_is_off_without_lan_or_when_disabled(tmp_path):
    paths = Paths(root=tmp_path)
    cfg = config.Config()
    assert status_page.StatusPage.from_config(cfg, paths) is None
    cfg.status.lan_page = True
    assert status_page.StatusPage.from_config(cfg, paths) is None  # LAN не настроен
    cfg.network.lan_if = "lan0"
    page = status_page.StatusPage.from_config(cfg, paths)
    assert page is not None and page.address == "192.168.50.1" and page.port == 8780
    assert page.token == paths.status_token_file.read_text(encoding="ascii").strip()


@pytest.fixture()
def served(tmp_path):
    page = status_page.StatusPage(Paths(root=tmp_path), "секрет-123", "127.0.0.1", port=0)
    page.paths.ensure()
    status.write_status(page.paths, SNAPSHOT)
    page.devices = lambda: DEVICES
    page.start()
    try:
        yield page
    finally:
        page.stop()


def _request(page, path, method="GET", headers=None, body=None):
    connection = http.client.HTTPConnection("127.0.0.1", page.port, timeout=5)
    try:
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        return response.status, dict(response.getheaders()), response.read().decode("utf-8")
    finally:
        connection.close()


def test_server_requires_the_token(served):
    token = quote("секрет-123")
    code, headers, body = _request(served, "/")
    assert code == 403 and 'action="/login" method="post"' in body
    assert "form-action 'self'" in headers["Content-Security-Policy"]
    assert _request(served, "/?token=wrong")[0] == 403
    assert _request(served, "/", headers={"Cookie": "xgw_token=wrong"})[0] == 403
    # Сам токен в cookie не подходит: в браузере хранится производное от него.
    assert _request(served, "/", headers={"Cookie": f"xgw_token={token}"})[0] == 403
    assert _request(served, "/status.json")[0] == 403

    code, headers, _ = _request(served, f"/?token={token}")
    assert code == 403 and "Set-Cookie" not in headers

    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, body = _request(served, "/login", method="POST", headers=form,
                                   body=urlencode({"token": "секрет-123"}))
    assert code == 303 and headers["Location"] == "/" and body == ""
    assert headers["Cache-Control"] == "no-store"
    assert headers["Referrer-Policy"] == "no-referrer"
    cookie = headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Strict" in cookie

    assert cookie.isascii() and "секрет" not in cookie
    auth = {"Cookie": cookie.split(";")[0]}
    code, headers, body = _request(served, "/", headers=auth)
    assert code == 200 and "DEGRADED" in body and "секрет-123" not in body
    assert headers["Cache-Control"] == "no-store"
    assert "default-src 'none'" in headers["Content-Security-Policy"]
    code, _, body = _request(served, "/status.json", headers=auth)
    assert code == 200 and json.loads(body)["devices"][0]["name"] == "tv"
    assert _request(served, "/missing", headers=auth)[0] == 404


@pytest.mark.parametrize(("fields", "valid"), [
    ({"capture": ["loaded"]}, False),
    ({"singbox": "active"}, False),
    ({"capture": None, "singbox": None}, True),
    ({"quota": {"main": {"upload": "1"}}}, False),
    ({"quota": {"old": {"download": 1.5e9, "expire": None}}}, True),
    ({"subscriptions": [{"limited": True}]}, False),
    ({"subscriptions": [{"name": "old"}], "sub_errors": {"old": None}}, True),
])
def test_server_reads_optional_runtime_sections(served, fields, valid):
    snapshot = {"updated": time.time(), "daemon": True, "state": "HEALTHY", **fields}
    status.write_status(served.paths, snapshot)
    before = served.paths.status_file.read_bytes()
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, _ = _request(served, "/login", method="POST", headers=form,
                                body=urlencode({"token": "секрет-123"}))
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";")[0]}
    code, _, body = _request(served, "/", headers=auth)
    assert code == 200
    assert ("HEALTHY" in body) is valid
    assert ("Демон XGW ещё не записал статус." in body) is not valid
    code, _, body = _request(served, "/", method="HEAD", headers=auth)
    assert code == 200 and body == ""
    code, _, body = _request(served, "/status.json", headers=auth)
    assert code == 200
    assert json.loads(body)["status"] == (snapshot if valid else None)
    assert served.paths.status_file.read_bytes() == before


def test_server_reads_the_next_snapshot_after_a_future_timestamp(served):
    snapshot = {"updated": time.time(), "daemon": True, "state": "HEALTHY"}
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, _ = _request(served, "/login", method="POST", headers=form,
                                body=urlencode({"token": "секрет-123"}))
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";")[0]}
    for current, expected in (({**snapshot, "updated": snapshot["updated"] + 3600}, None),
                              (snapshot, snapshot)):
        status.write_status(served.paths, current)
        before = served.paths.status_file.read_bytes()
        code, _, body = _request(served, "/", headers=auth)
        assert code == 200
        assert ("HEALTHY" in body) is (expected is not None)
        assert ("Демон XGW ещё не записал статус." in body) is (expected is None)
        code, _, body = _request(served, "/status.json", headers=auth)
        assert code == 200 and json.loads(body)["status"] == expected
        assert served.paths.status_file.read_bytes() == before


def test_server_preserves_valid_events_when_journal_rows_are_damaged(served):
    events = [
        {"ts": time.time(), "kind": "apply", "detail": "событие <тест>"},
        {"kind": "rotation", "detail": "старое событие"},
    ]
    snapshot = {"updated": time.time(), "daemon": True, "state": "HEALTHY",
                "events": [None, events[0], {"kind": "bad row"}, events[1]]}
    status.write_status(served.paths, snapshot)
    before = served.paths.status_file.read_bytes()
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, _ = _request(served, "/login", method="POST", headers=form,
                                body=urlencode({"token": "секрет-123"}))
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";")[0]}
    code, _, body = _request(served, "/", headers=auth)
    assert code == 200 and "HEALTHY" in body
    assert body.index("событие &lt;тест&gt;") < body.index(events[1]["detail"])
    assert "bad row" not in body
    code, _, body = _request(served, "/status.json", headers=auth)
    assert code == 200 and json.loads(body)["status"] == {**snapshot, "events": events}
    assert served.paths.status_file.read_bytes() == before


def test_server_recovers_after_a_snapshot_exceeds_json_nesting(
    served, snapshot_beyond_json_nesting,
):
    payload = snapshot_beyond_json_nesting
    served.paths.status_file.write_bytes(payload)
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, _ = _request(served, "/login", method="POST", headers=form,
                                body=urlencode({"token": "секрет-123"}))
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";")[0]}
    code, _, body = _request(served, "/", headers=auth)
    assert code == 200 and "Демон XGW ещё не записал статус." in body
    code, _, body = _request(served, "/status.json", headers=auth)
    assert code == 200 and json.loads(body)["status"] is None
    assert served.paths.status_file.read_bytes() == payload

    snapshot = {"updated": time.time(), "state": "HEALTHY"}
    status.write_status(served.paths, snapshot)
    code, _, body = _request(served, "/status.json", headers=auth)
    assert code == 200 and json.loads(body)["status"] == snapshot


def test_server_keeps_the_forecast_when_the_scan_ledger_is_damaged(served):
    budget = {"total_mb": 10, "probes_mb": 8, "scans_mb": 2, "limit_mb": 20, "e2e_mb": 3}
    snapshot = {"updated": time.time(), "state": "HEALTHY", "budget": budget}
    status.write_status(served.paths, {
        **snapshot, "budget": {**budget, "scan_actual_24h": {"bytes": "bad"}},
    })
    before = served.paths.status_file.read_bytes()
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, _ = _request(served, "/login", method="POST", headers=form,
                                body=urlencode({"token": "секрет-123"}))
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";")[0]}
    code, _, body = _request(served, "/", headers=auth)
    assert code == 200 and "HEALTHY" in body and "~10 МБ в сутки" in body
    assert "Журнал проверок за 24 ч" not in body
    code, _, body = _request(served, "/status.json", headers=auth)
    assert code == 200 and json.loads(body)["status"] == snapshot
    assert served.paths.status_file.read_bytes() == before


def test_server_shows_spares_with_partial_probe_data(served):
    old = {"tag": "spare-legacy", "verdict": "FROZEN"}
    zero = {"tag": "spare-zero", "verdict": "OK", "bytes": 0, "seconds": 0}
    snapshot = {"updated": time.time(), "state": "HEALTHY", "spares": [old, zero]}
    status.write_status(served.paths, {
        **snapshot, "spares": [{**old, "scanned": "bad"}, zero],
    })
    before = served.paths.status_file.read_bytes()
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, _ = _request(served, "/login", method="POST", headers=form,
                                body=urlencode({"token": "секрет-123"}))
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";")[0]}
    code, _, body = _request(served, "/", headers=auth)
    assert code == 200 and "HEALTHY" in body
    assert "<td>spare-legacy</td><td></td><td>FROZEN</td><td>—</td><td>—</td>" in body
    assert "<td>spare-zero</td><td></td><td>OK</td><td>0 Б за 0 с</td>" in body
    code, _, body = _request(served, "/status.json", headers=auth)
    assert code == 200 and json.loads(body)["status"] == snapshot
    assert served.paths.status_file.read_bytes() == before


def test_server_keeps_member_rows_with_invalid_measurements_and_selection(served):
    old = {"tag": "proxy-old"}
    up = {"tag": "proxy-up", "alive": True, "delay_ms": 0}
    snapshot = {"updated": time.time(), "state": "HEALTHY",
                "members": [old, up], "selecting": ["proxy-up"]}
    status.write_status(served.paths, {
        **snapshot, "members": [{**old, "alive": "bad", "delay_ms": "bad"}, up],
        "selecting": [None, {"tag": "bad"}, "proxy-up"],
    })
    before = served.paths.status_file.read_bytes()
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, _ = _request(served, "/login", method="POST", headers=form,
                                body=urlencode({"token": "секрет-123"}))
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";")[0]}
    code, _, body = _request(served, "/", headers=auth)
    assert code == 200 and "HEALTHY" in body
    assert "proxy-old" in body and "нет данных" in body
    assert "proxy-up ←" in body and "0 мс" in body
    code, _, body = _request(served, "/status.json", headers=auth)
    assert code == 200 and json.loads(body)["status"] == snapshot
    assert served.paths.status_file.read_bytes() == before


def test_server_reports_pin_availability_with_preserved_reserve(served):
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, _ = _request(served, "/login", method="POST", headers=form,
                                body=urlencode({"token": "секрет-123"}))
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";")[0]}
    pin = {"tag": "proxy-pinned", "until": None}
    reserve = {"tag": "spare-reserve", "name": "Резерв", "cost": 2}
    for saved, expected, message in (
        (pin, pin, "proxy-pinned бессрочно — автопереключение отключено"),
        ({**pin, "down": 123.0}, {**pin, "down": 123.0},
         "proxy-pinned — не отвечает, трафик ведёт автовыбор"),
        ({**pin, "until": 1e30}, None, ""),
    ):
        snapshot = {"updated": time.time(), "state": "RESERVE", "pin": saved, "reserve": reserve}
        status.write_status(served.paths, snapshot)
        before = served.paths.status_file.read_bytes()
        code, _, body = _request(served, "/", headers=auth)
        assert code == 200 and "Резервный выход: Резерв" in body
        if message:
            assert message in body
        assert ("Закреплён вручную" in body) is (expected is not None)
        assert ("автопереключение отключено" in body) is (expected == pin)
        code, _, body = _request(served, "/status.json", headers=auth)
        assert code == 200 and json.loads(body)["status"] == {**snapshot, "pin": expected}
        assert served.paths.status_file.read_bytes() == before


def test_server_keeps_status_but_hides_unconfirmed_capture(served):
    snapshot = {"updated": time.time(), "state": "HEALTHY",
                "capture": {"mode": "on", "lan": True, "loaded": True, "bypass": [{}]}}
    status.write_status(served.paths, snapshot)
    before = served.paths.status_file.read_bytes()
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    code, headers, _ = _request(served, "/login", method="POST", headers=form,
                                body=urlencode({"token": "секрет-123"}))
    assert code == 303
    auth = {"Cookie": headers["Set-Cookie"].split(";")[0]}
    code, _, body = _request(served, "/", headers=auth)
    assert code == 200 and "HEALTHY" in body
    assert "<td>02:00:00:00:00:20</td><td>нет данных</td>" in body
    code, _, body = _request(served, "/status.json", headers=auth)
    assert code == 200 and json.loads(body)["status"] == {**snapshot, "capture": None}
    assert served.paths.status_file.read_bytes() == before


def test_server_is_read_only(served):
    assert _request(served, "/", method="POST")[0] == 404
    for method in ("PUT", "DELETE"):
        assert _request(served, "/", method=method)[0] == 501
    code, _, body = _request(served, "/", method="HEAD",
                             headers={"Cookie": "xgw_token=wrong"})
    assert code == 403 and body == ""


@pytest.mark.parametrize(("headers", "body", "expected"), [
    ({}, "token=test", 415),
    ({}, "token=wrong", 403),
    ({"Origin": "http://outside.invalid"}, "token=test", 403),
    ({"Sec-Fetch-Site": "cross-site"}, "token=test", 403),
    ({}, "token=first&token=second", 400),
])
def test_login_rejects_invalid_forms(served, headers, body, expected):
    if expected != 415:
        headers = {"Content-Type": "application/x-www-form-urlencoded", **headers}
    code, response, _ = _request(served, "/login", method="POST", headers=headers, body=body)
    assert code == expected and "Set-Cookie" not in response


def test_status_server_uses_shared_connection_and_read_limits(served):
    assert isinstance(served._server, status_page.httpbound.BoundedServer)
    handler = served._server.RequestHandlerClass
    assert issubclass(handler, status_page.httpbound.DeadlineHandler)
    assert handler.read_deadline == status_page.READ_DEADLINE
