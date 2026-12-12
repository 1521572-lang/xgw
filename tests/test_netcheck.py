"""Проверка сети (Ф3 `VPN_IMPROVEMENT_PLAN.md`, ASSUMPTIONS п. 242): вердикты каждой проверки на
подменённой сети; STUN, SOCKS5 UDP и DNS — на настоящих сокетах loopback; кнопка панели и
`xgw diag --netcheck`. Наружу тесты не ходят — настоящую сеть проверяет ТЗ на машине."""

import http.client
import json
import socket
import sqlite3
import struct
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager

import pytest
from test_ops import root  # noqa: F401  (фикстура)
from test_panel import TOKEN, Rig

from xgw import cli, netcheck
from xgw.config import Config
from xgw.diag import FAIL, OK, WARN, Check
from xgw.paths import Paths, atomic_write_text
from xgw.store import Store


class FakeNet:
    """Сеть проверок по сценарию: что ответит каждый вызов."""

    def __init__(self, **answers) -> None:
        self.mark = answers.pop("mark", 2)
        self.pings: dict = answers.pop("pings", {})  # размер (None — обычный) → ответ
        self.answers = answers
        self.asked: list = []

    def resolve(self, host):
        return self.answers.get("resolve", {}).get(host, host)

    def ping(self, address, size=None):
        self.asked.append(("ping", size))
        return self.pings.get(size, False)

    def stun(self, host, port):
        self.asked.append(("stun", host))
        return host in self.answers.get("stun", ())

    def stun_via_xray(self, host, port):
        self.asked.append(("xray", host))
        return host in self.answers.get("xray_stun", ())

    def xray_up(self):
        return self.answers.get("xray", True)

    def dns_answered(self, *, mark=None):
        if mark is not None:
            return self.answers.get("dns_bypass", False)  # провайдер, подменяющий DNS
        return self.answers.get("dns", True)

    def v6_connect(self):
        return self.answers.get("v6", "unreachable")


class FakeCapture:
    def __init__(self, **info) -> None:
        self.info = {"mode": "on", "local": True, "inbound_missing": "", **info}

    def describe(self, *, check=True):
        return self.info


def _paths(tmp_path, *, main="proxy-de-aaaa") -> Paths:
    paths = Paths(root=tmp_path / "root")
    paths.ensure()
    store = Store(paths.db_file)
    store.replace_nodes([
        {"fingerprint": "aaaa", "tag": "proxy-de-aaaa", "role": "proxy", "name": "Германия 1",
         "source": "main", "address": "de.example.net", "port": 443, "updated": 1},
        {"fingerprint": "bbbb", "tag": "proxy-nl-bbbb", "role": "proxy", "name": "Нидерланды",
         "source": "main", "address": "198.51.100.7", "port": 443, "updated": 1},
    ])
    if main:
        store.set_meta("main", json.dumps({"tag": main}))
    store.close()
    return paths


def _check(tmp_path, net, *, cfg=None, capture=None, main="proxy-de-aaaa", **kwargs):
    return netcheck.Netcheck(
        cfg or Config(), _paths(tmp_path, main=main), net=net,
        capture=capture or FakeCapture(), runner=lambda *a, **k: "", **kwargs,
    )


def _one(checks, name) -> Check:
    found = [check for check in checks if check.name == name]
    assert len(found) == 1, checks
    return found[0]


# --- вердикты ---------------------------------------------------------------------------


def test_pmtu_full_path_short_path_and_closed_ping(tmp_path):
    net = FakeNet(pings={None: True, 1472: True}, resolve={"de.example.net": "203.0.113.5"})
    check = _check(tmp_path / "a", net)._pmtu()[0]
    assert check.level == OK and "1500" in check.text and "«Германия 1»" in check.text
    assert "203.0.113.5" not in check.text and "de.example.net" not in check.text
    # PPPoE: проходит 1492 (1464 + 28), а 1500 — нет.
    net = FakeNet(pings={None: True, 1464: True})
    check = _check(tmp_path / "b", net)._pmtu()[0]
    assert check.level == WARN and "1492" in check.text and "PPPoE" in check.text
    assert [size for kind, size in net.asked] == [None, 1472, 1464]
    # Сервер не отвечает на ping — это не ошибка: размер просто не проверен.
    net = FakeNet(pings={})
    check = _check(tmp_path / "c", net)._pmtu()[0]
    assert check.level == OK and "не проверен" in check.text and net.asked == [("ping", None)]
    net = FakeNet(pings={None: True})
    assert _check(tmp_path / "d", net)._pmtu()[0].level == WARN  # даже 1440 не проходит


def test_pmtu_without_ping_main_or_servers(tmp_path):
    net = FakeNet(pings={None: None})
    check = _check(tmp_path / "a", net)._pmtu()[0]
    assert check.level == OK and "iputils-ping" in check.advice
    # Основного нет (sticky выключен) — первый сервер в работе.
    net = FakeNet(pings={None: True, 1472: True})
    assert "«Германия 1»" in _check(tmp_path / "b", net, main="")._pmtu()[0].text
    paths = Paths(root=tmp_path / "c")
    paths.ensure()
    empty = netcheck.Netcheck(Config(), paths, net=net, capture=FakeCapture())
    assert "серверов в работе нет" in empty._pmtu()[0].text


def test_udp_direct_counts_hysteria_and_tuic_when_blocked(tmp_path):
    ok = _check(tmp_path / "a", FakeNet(stun={"stun.cloudflare.com"}))._udp_direct()[0]
    assert ok.level == OK
    check = _check(tmp_path / "b", FakeNet())
    check.paths.singbox_config_file.parent.mkdir(parents=True, exist_ok=True)
    check.paths.singbox_config_file.write_text(json.dumps({"outbounds": [
        {"type": "hysteria2", "tag": "a"}, {"type": "tuic", "tag": "b"},
        {"type": "vless", "tag": "c"}, {"type": "direct", "tag": "direct"},
    ]}), encoding="utf-8")
    blocked = check._udp_direct()[0]
    assert blocked.level == WARN and "у вас их 2" in blocked.advice
    # Без root метки нет — напрямую не проверить (без неё запрос ушёл бы в VPN).
    assert "sudo" in _check(tmp_path / "c", FakeNet(mark=None))._udp_direct()[0].text


def test_udp_through_vpn(tmp_path):
    check = _check(tmp_path / "a", FakeNet(xray_stun={"stun.l.google.com"}))
    check.xray = True
    result = check._udp_vpn()[0]
    assert result.level == OK and "«Германия 1»" in result.text
    check = _check(tmp_path / "b", FakeNet())
    check.xray = True
    assert check._udp_vpn()[0].level == WARN and "другой сервер" in check._udp_vpn()[0].advice
    check.xray = False
    assert "Xray не отвечает" in check._udp_vpn()[0].text


def test_dns_leak(tmp_path):
    check = _check(tmp_path / "a", FakeNet(dns=True))
    check.xray = True
    assert check._dns()[0].level == OK and "мимо VPN — никто" in check._dns()[0].text
    check = _check(tmp_path / "b", FakeNet(dns=False))
    check.xray = True
    assert check._dns()[0].level == FAIL and "xgw net up" in check._dns()[0].advice
    # Провайдер сам отвечает на любой порт 53 (так и WSL): ответ без метки ничего не доказывает.
    check = _check(tmp_path / "h", FakeNet(dns=True, dns_bypass=True))
    check.xray = True
    assert check._dns()[0].level == OK and "не проверена" in check._dns()[0].text
    # Нечего проверять: перехват снят, машина не перехватывается, Xray не готов.
    check = _check(tmp_path / "c", FakeNet(dns=False), capture=FakeCapture(mode="off"))
    check.xray = True
    assert check._dns()[0].level == OK and "перехват снят" in check._dns()[0].text
    check = _check(tmp_path / "d", FakeNet(dns=False), capture=FakeCapture(local=False))
    check.xray = True
    assert "capture.local = false" in check._dns()[0].text
    check = _check(tmp_path / "e", FakeNet(dns=False))
    check.xray = False
    assert check._dns()[0].level == WARN and "не проверен" in check._dns()[0].text


def test_ipv6_leak(tmp_path):
    assert _check(tmp_path / "a", FakeNet(v6="connected"))._ipv6()[0].level == FAIL
    for outcome in ("unreachable", "refused", "timeout"):
        assert _check(tmp_path / outcome, FakeNet(v6=outcome))._ipv6()[0].level == OK
    cfg = Config()
    cfg.network.ipv6 = "proxy"
    assert "proxy" in _check(tmp_path / "p", FakeNet(v6="connected"), cfg=cfg)._ipv6()[0].text


def test_run_keeps_going_when_a_check_breaks(tmp_path, monkeypatch):
    check = _check(tmp_path, FakeNet(stun={"stun.l.google.com"},
                                     xray_stun={"stun.l.google.com"}), firewall=False)
    monkeypatch.setattr(check, "_ipv6", lambda: 1 / 0)
    checks = check.run()
    names = [item.name for item in checks]
    assert names == ["MTU до сервера", "UDP напрямую", "UDP через VPN", "Утечка DNS",
                     "Утечка IPv6"]
    assert _one(checks, "Утечка IPv6").level == WARN
    assert "не выполнена" in _one(checks, "Утечка IPv6").text


def test_summary_and_saved_result():
    checks = [Check("UDP напрямую", WARN, "x"), Check("Утечка DNS", OK, "y")]
    assert netcheck.summary(checks) == "OK — 1, WARN — 1, FAIL — 0: UDP напрямую"
    saved = netcheck.loads(netcheck.dumps(checks, 100.0, 4.26))
    assert saved["at"] == 100.0 and saved["took"] == 4.3 and saved["checks"][0]["level"] == WARN
    assert netcheck.loads("не JSON") == {} and netcheck.loads(None) == {}


# --- настоящие сокеты на loopback ------------------------------------------------------


def _stun_server():
    """STUN-сервер на 127.0.0.1: отвечает Binding Success на любой Binding Request."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 0))
    sock.settimeout(5)

    def serve():
        with sock:
            try:
                data, peer = sock.recvfrom(2048)
            except OSError:
                return
            sock.sendto(b"\x01\x01\x00\x00" + data[4:20], peer)

    threading.Thread(target=serve, daemon=True).start()
    return sock.getsockname()[1]


def test_stun_answer_is_recognised_by_its_transaction():
    request, txid = netcheck.stun_request()
    assert len(request) == 20 and request[:2] == b"\x00\x01"
    assert netcheck.is_stun_reply(b"\x01\x01\x00\x00" + request[4:20], txid)
    assert not netcheck.is_stun_reply(b"\x01\x01\x00\x00" + request[4:8] + bytes(12), txid)
    port = _stun_server()
    assert netcheck.Net(Config(), lambda *a, **k: "", None).stun("127.0.0.1", port)


def test_stun_through_socks5_udp_associate():
    """Поддельный вход socks Xray: UDP ASSOCIATE и датаграммы с заголовком RFC 1928."""
    relay = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    relay.bind(("127.0.0.1", 0))
    relay.settimeout(5)
    control = socket.socket()
    control.bind(("127.0.0.1", 0))
    control.listen(1)
    control.settimeout(5)
    seen: dict = {}

    def serve():
        conn, _ = control.accept()
        with conn:
            assert conn.recv(3) == b"\x05\x01\x00"
            conn.sendall(b"\x05\x00")
            assert conn.recv(10)[:2] == b"\x05\x03"
            conn.sendall(b"\x05\x00\x00\x01" + socket.inet_aton("0.0.0.0")
                         + struct.pack(">H", relay.getsockname()[1]))
            data, peer = relay.recvfrom(2048)
            length = data[4]
            seen["host"] = data[5:5 + length].decode()
            seen["port"] = struct.unpack(">H", data[5 + length:7 + length])[0]
            stun = data[7 + length:]
            header = b"\x00\x00\x00\x01" + socket.inet_aton("203.0.113.9") + b"\x4b\x66"
            relay.sendto(header + b"\x01\x01\x00\x00" + stun[4:20], peer)
            time.sleep(0.2)

    threading.Thread(target=serve, daemon=True).start()
    try:
        assert netcheck.socks_udp_stun(control.getsockname(), "stun.l.google.com", 19302)
    finally:
        control.close()
        relay.close()
    assert seen == {"host": "stun.l.google.com", "port": 19302}


def test_dns_answer_only_from_the_probed_address():
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind(("127.0.0.1", 0))
    server.settimeout(5)

    def serve():
        with server:
            data, peer = server.recvfrom(512)
            server.sendto(data[:2] + b"\x81\x80" + data[4:], peer)

    threading.Thread(target=serve, daemon=True).start()
    net = netcheck.Net(Config(), lambda *a, **k: "", None)
    assert net.dns_answered(server.getsockname())


# --- панель и CLI -----------------------------------------------------------------------


@pytest.fixture()
def rig(tmp_path, monkeypatch):
    instance = Rig(tmp_path, monkeypatch)
    yield instance
    instance.panel.stop()


@pytest.mark.parametrize("change", ["token", "serve"])
def test_panel_netcheck_rechecks_access_before_start(rig, monkeypatch, change):
    panel = rig.panel
    client = rig.client
    client.login()
    atomic_write_text(rig.paths.panel_token_file, TOKEN + "\n", mode=0o600)
    panel._token = None
    panel.cfg.managed.tailscale_serve = "gateway.example"
    host = panel._tailnet_host() if change == "serve" else None
    headers = {"X-XGW-Panel": "1"}
    if host:
        headers["Origin"] = f"https://{host}"
    entered, release = threading.Event(), threading.Event()
    calls = []
    original_lock = panel._lock
    previous = panel._netcheck.snapshot(10)

    @contextmanager
    def waiting_lock():
        entered.set()
        if not release.wait(5):
            raise AssertionError("netcheck was not released")
        with original_lock:
            yield

    def run(_check):
        calls.append("netcheck")
        return [Check("DNS", OK, "синтетический результат")]

    monkeypatch.setattr(netcheck.Netcheck, "run", run)
    with monkeypatch.context() as context, ThreadPoolExecutor(max_workers=1) as pool:
        context.setattr(panel, "_lock", waiting_lock())
        request = pool.submit(client.request, "POST", "/api/netcheck", body={},
                              headers=headers, host=host)
        try:
            assert entered.wait(5)
            if change == "token":
                atomic_write_text(rig.paths.panel_token_file, "test-replacement\n", mode=0o600)
            else:
                panel.cfg.managed.tailscale_serve = ""
        finally:
            release.set()
        response, _payload = request.result()
    assert response.status == (401 if change == "token" else 403)
    assert response.getheader("Cache-Control") == "no-store"
    assert panel._netcheck._thread is None and not calls
    assert panel._netcheck.snapshot(10) == previous

    if change == "token":
        client.login()
    assert client.act("netcheck", {})["ok"]
    panel._netcheck._thread.join(5)
    assert calls == ["netcheck"]
    assert client.state()["netcheck"]["checks"][0]["text"] == "синтетический результат"


@pytest.mark.parametrize("error", [RuntimeError, OSError])
def test_panel_netcheck_start_failure_keeps_saved_result_and_allows_retry(rig, monkeypatch, error):
    old = netcheck.dumps([Check("DNS", OK, "прежний результат")], 100.0, 1.0)
    with closing(Store(rig.paths.db_file)) as writer:
        writer.set_meta_with_event(netcheck.META, old, "netcheck", "прежнее событие")
    rig.client.login()
    previous = rig.client.state()["netcheck"]
    calls = []
    start_thread = threading.Thread.start

    def start(thread):
        if thread.name == "xgw-netcheck":
            raise error("test-start-marker")
        return start_thread(thread)

    def run(_check):
        calls.append("netcheck")
        return [Check("DNS", OK, "новый результат")]

    monkeypatch.setattr(netcheck.Netcheck, "run", run)
    with monkeypatch.context() as context:
        context.setattr(threading.Thread, "start", start)
        try:
            result = rig.client.act("netcheck", {})
        except http.client.RemoteDisconnected:
            result = None
        assert result == {
            "ok": False, "text": "Не удалось запустить проверку сети — повторите", "notes": [],
        }
        assert rig.panel._netcheck._thread is None and not calls
        state = rig.client.state()
        assert state["netcheck"] == previous
        assert [row["detail"] for row in state["events"] if row["kind"] == "netcheck"] == [
            "прежнее событие",
        ]
    assert rig.client.act("netcheck", {})["ok"]
    rig.panel._netcheck._thread.join(5)
    assert calls == ["netcheck"]
    state = rig.client.state()
    assert state["netcheck"]["checks"][0]["text"] == "новый результат"
    assert len([row for row in state["events"] if row["kind"] == "netcheck"]) == 2


def test_panel_button_runs_the_check_in_the_background(rig, monkeypatch):
    gate = threading.Event()

    def run(self):
        gate.wait(5)
        return [Check("UDP напрямую", WARN, "STUN-серверы не ответили напрямую", "совет"),
                Check("Утечка DNS", OK, "DNS машины идёт через Xray")]

    monkeypatch.setattr(netcheck.Netcheck, "run", run)
    rig.client.login()
    assert rig.client.state()["netcheck"] == {"running": False}
    result = rig.client.act("netcheck", {})
    assert result["ok"] and "до 15 секунд" in result["text"]
    assert rig.client.state()["netcheck"]["running"] is True
    assert "уже идёт" in rig.client.act("netcheck", {})["text"]  # второй раз не запускается
    gate.set()
    rig.panel._netcheck._thread.join(5)
    card = rig.client.state()["netcheck"]
    assert card["running"] is False and card["at"] and len(card["checks"]) == 2
    assert card["checks"][0] == {"name": "UDP напрямую", "level": WARN,
                                 "text": "STUN-серверы не ответили напрямую", "advice": "совет"}
    events = rig.panel._db("SELECT kind, detail FROM events")
    assert any(row["kind"] == "netcheck"
               and row["detail"] == "проверка сети: OK — 1, WARN — 1, FAIL — 0: UDP напрямую"
               for row in events)


def test_panel_keeps_the_previous_check_and_event_when_recording_fails(rig, monkeypatch):
    old = netcheck.dumps([Check("DNS", OK, "прежний результат")], 100.0, 1.0)
    with closing(Store(rig.paths.db_file)) as writer:
        writer.set_meta_with_event(netcheck.META, old, "netcheck", "прежнее событие")
    checks = [Check("DNS", WARN, "новый итог")]
    monkeypatch.setattr(netcheck.Netcheck, "run", lambda _check: checks)
    rig.client.login()
    rejected = threading.Event()

    def reject_event(store, kind, _detail):
        assert kind == "netcheck"
        assert netcheck.loads(store.get_meta(netcheck.META))["checks"][0]["text"] == "новый итог"
        rejected.set()
        raise sqlite3.OperationalError("фикстура отказа записи")

    with monkeypatch.context() as patch:
        patch.setattr(Store, "_insert_event", reject_event)
        assert rig.client.act("netcheck", {})["ok"]
        rig.panel._netcheck._thread.join(5)
    assert rejected.is_set()
    snapshot = rig.client.state()
    assert snapshot["netcheck"]["running"] is False
    assert snapshot["netcheck"]["save_failed"] is True
    assert snapshot["netcheck"]["at"] == 100.0
    assert snapshot["netcheck"]["checks"][0]["text"] == "прежний результат"
    assert [row["detail"] for row in snapshot["events"] if row["kind"] == "netcheck"] == [
        "прежнее событие",
    ]

    retry = threading.Event()

    def wait_for_retry(_check):
        retry.wait(10)
        return checks

    monkeypatch.setattr(netcheck.Netcheck, "run", wait_for_retry)
    try:
        assert rig.client.act("netcheck", {})["ok"]
        card = rig.client.state()["netcheck"]
        assert card["running"] is True and "save_failed" not in card
    finally:
        retry.set()
    rig.panel._netcheck._thread.join(5)
    snapshot = rig.client.state()
    assert snapshot["netcheck"]["running"] is False and "save_failed" not in snapshot["netcheck"]
    assert snapshot["netcheck"]["checks"][0]["text"] == "новый итог"
    events = [row for row in snapshot["events"] if row["kind"] == "netcheck"]
    assert len(events) == 2 and events[1]["detail"] == "прежнее событие"


def test_stopped_panel_cannot_overwrite_the_result_after_restart(rig, monkeypatch):
    entered = threading.Event()
    release = threading.Event()

    def old_check(_check):
        entered.set()
        release.wait(20)
        return [Check("DNS", WARN, "результат прежнего процесса")]

    monkeypatch.setattr(netcheck.Netcheck, "run", old_check)
    rig.client.login()
    assert rig.client.act("netcheck", {})["ok"]
    old_thread = rig.panel._netcheck._thread
    try:
        assert entered.wait(5)
        rig.panel.stop()
        assert old_thread.is_alive()
        assert not rig.panel.act("netcheck", {})["ok"]

        monkeypatch.setattr(
            netcheck.Netcheck, "run", lambda _check: [Check("DNS", OK, "результат после запуска")],
        )
        rig.panel.start()
        rig.client.login()
        assert rig.client.act("netcheck", {})["ok"]
        rig.panel._netcheck._thread.join(5)
        card = rig.client.state()["netcheck"]
        assert card["running"] is False
        assert card["checks"][0]["text"] == "результат после запуска"
    finally:
        release.set()
        old_thread.join(5)

    assert not old_thread.is_alive()
    state = rig.client.state()
    assert state["netcheck"] == card
    events = [row["detail"] for row in state["events"] if row["kind"] == "netcheck"]
    assert events == ["проверка сети: OK — 1, WARN — 0, FAIL — 0"]


def test_panel_reads_the_netcheck_and_events_from_one_snapshot(rig, monkeypatch):
    rig.client.login()
    old = netcheck.dumps([Check("DNS", OK, "прежний")], 100.0, 1.0)
    new = netcheck.dumps([Check("DNS", WARN, "новый")], 200.0, 1.0)
    with closing(Store(rig.paths.db_file)) as setup:
        assert setup.conn.execute("PRAGMA journal_mode = WAL").fetchone()[0] == "wal"
        setup.set_meta_with_event(netcheck.META, old, "netcheck", "событие-100")
    read_events = Store.recent_events

    def read_then_update(reader, limit):
        rows = read_events(reader, limit)
        assert reader.conn.in_transaction
        with closing(Store(rig.paths.db_file)) as writer:
            writer.set_meta_with_event(netcheck.META, new, "netcheck", "событие-200")
        return rows

    with monkeypatch.context() as patch:
        patch.setattr(Store, "recent_events", read_then_update)
        first = rig.client.state()
    second = rig.client.state()
    for snapshot, started, detail in ((first, 100, "событие-100"), (second, 200, "событие-200")):
        assert snapshot["netcheck"]["at"] == started
        events = [row["detail"] for row in snapshot["events"] if row["kind"] == "netcheck"]
        assert events[0] == detail


@pytest.mark.parametrize("missing_table", ["events", "meta"])
def test_panel_keeps_the_available_half_of_the_diagnostics_snapshot(rig, missing_table):
    rig.client.login()
    previous = netcheck.dumps([Check("DNS", OK, "прежний")], 100.0, 1.0)
    with closing(Store(rig.paths.db_file)) as writer:
        writer.set_meta_with_event(netcheck.META, previous, "netcheck", "прежнее событие")
        writer.conn.execute(f"DROP TABLE {missing_table}")
    snapshot = rig.client.state()
    if missing_table == "events":
        assert snapshot["events"] == [] and snapshot["netcheck"]["at"] == 100
        assert snapshot["events_read_failed"] is True
    else:
        assert snapshot["netcheck"] == {"running": False, "read_failed": True}
        assert any(row["kind"] == "netcheck" for row in snapshot["events"])
        assert "events_read_failed" not in snapshot


def test_panel_keeps_valid_saved_checks_when_netcheck_data_is_damaged(rig):
    rig.client.login()
    dns = {"name": "DNS", "level": OK, "text": "прежняя проверка"}
    mtu = {"name": "MTU", "level": WARN, "text": "размер пакета", "advice": "совет"}
    mixed = json.dumps({
        "at": 10**400,
        "took": float("nan"),
        "running": True,
        "save_failed": True,
        "read_failed": True,
        "checks": [None, {**dns, "advice": 5}, {**dns, "level": "__proto__"},
                   {**dns, "text": 1}, mtu],
    })
    wrong_shape = json.dumps({"at": 100.0, "took": -1, "checks": {"DNS": dns}})
    too_deep = '{"other":' + "[" * 10000 + "]" * 10000 + "}"
    with closing(Store(rig.paths.db_file)) as writer:
        writer.add_event("netcheck", "событие сохранено")
        for raw, expected in (
            (mixed, {"checks": [dns, mtu]}),
            (wrong_shape, {"at": 100.0}),
            (too_deep, {}),
        ):
            writer.set_meta(netcheck.META, raw)
            snapshot = rig.client.state()
            assert snapshot["netcheck"] == {"running": False, **expected}
            assert any(row["detail"] == "событие сохранено" for row in snapshot["events"])
            assert writer.get_meta(netcheck.META) == raw


@pytest.mark.parametrize("storage", ["corrupt", "unreadable_meta"])
def test_panel_saved_diagnostics_recovers_after_read_error(rig, monkeypatch, capsys, storage):
    rig.client.login()
    monkeypatch.setenv("XGW_ROOT", str(rig.paths.root))
    db = rig.paths.db_file
    raw = netcheck.dumps([Check("DNS", OK, "сохранённый результат")], 100.0, 1.0)
    with closing(Store(db)) as writer:
        writer.set_meta_with_event(netcheck.META, raw, "netcheck", "сохранённое событие")
    before = db.read_bytes()
    get_meta = Store.get_meta

    def inaccessible_meta(reader, key):
        if key == netcheck.META:
            raise sqlite3.OperationalError("test-read-marker")
        return get_meta(reader, key)

    def verify():
        state = rig.client.state()
        assert state["netcheck"] == {"running": False, "read_failed": True}
        assert state.get("events_read_failed", False) is (storage == "corrupt")
        if storage == "unreadable_meta":
            assert any(row["detail"] == "сохранённое событие" for row in state["events"])
        assert cli.main(["diag", "--saved-netcheck", "--json"]) == 1
        output = capsys.readouterr()
        assert not output.out and "не удалось прочитать сохранённую проверку сети" in output.err
        assert "test-read-marker" not in output.err

    if storage == "corrupt":
        db.write_bytes(b"damaged database")
        try:
            verify()
            assert db.read_bytes() == b"damaged database"
        finally:
            db.write_bytes(before)
    else:
        with monkeypatch.context() as context:
            context.setattr(Store, "get_meta", inaccessible_meta)
            verify()
        assert db.read_bytes() == before

    recovered = rig.client.state()
    assert recovered["netcheck"] == {"running": False, **netcheck.loads(raw)}
    assert "events_read_failed" not in recovered
    assert any(row["detail"] == "сохранённое событие" for row in recovered["events"])
    assert cli.main(["diag", "--saved-netcheck", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == netcheck.loads(raw)
    assert db.read_bytes() == before


def test_panel_saved_diagnostics_accepts_an_absent_or_legacy_database(rig):
    rig.client.login()
    db = rig.paths.db_file
    db.unlink()
    missing = rig.client.state()
    assert missing["netcheck"] == {"running": False} and "events_read_failed" not in missing
    assert not db.exists()

    with closing(sqlite3.connect(db)) as connection, connection:
        connection.execute("CREATE TABLE legacy (id INTEGER)")
    before = db.read_bytes()
    legacy = rig.client.state()
    assert legacy["netcheck"] == {"running": False} and "events_read_failed" not in legacy
    assert db.read_bytes() == before


def test_panel_events_recovers_after_a_read_error(rig, monkeypatch):
    rig.client.login()
    db = rig.paths.db_file
    raw = netcheck.dumps([Check("DNS", OK, "сохранённый результат")], 100.0, 1.0)
    with closing(Store(db)) as writer:
        writer.set_meta_with_event(netcheck.META, raw, "netcheck", "сохранённое событие")
    before = db.read_bytes()

    def unreadable(_store, _limit):
        raise sqlite3.OperationalError("test-read-marker")

    with monkeypatch.context() as context:
        context.setattr(Store, "recent_events", unreadable)
        failed = rig.client.state()
    assert failed["events"] == [] and failed["events_read_failed"] is True
    assert failed["netcheck"] == {"running": False, **netcheck.loads(raw)}

    recovered = rig.client.state()
    assert "events_read_failed" not in recovered
    assert recovered["netcheck"] == failed["netcheck"]
    assert [row["detail"] for row in recovered["events"]] == ["сохранённое событие"]
    assert db.read_bytes() == before


def test_panel_events_ignores_invalid_rows_without_dropping_the_snapshot(rig):
    rig.client.login()
    raw = netcheck.dumps([Check("DNS", OK, "сохранённый результат")], 100.0, 1.0)
    db = rig.paths.db_file
    with closing(Store(db)) as writer:
        writer.set_meta_with_event(netcheck.META, raw, "netcheck", "сохранённое событие")
        with writer.conn:
            writer.conn.executemany("INSERT INTO events (ts, kind, detail) VALUES (?, ?, ?)", [
                (None, "apply", "старая строка без времени"),
                (200, "apply", b"invalid blob"),
                (1e30, "apply", "недопустимое время"),
                (200, None, "нет типа"),
            ])
    before = db.read_bytes()
    try:
        response, payload = rig.client.request("GET", "/api/state")
    except http.client.RemoteDisconnected:
        pytest.fail("Повреждённая строка прервала ответ панели")
    assert response.status == 200
    state = json.loads(payload)
    assert "events_read_failed" not in state
    assert state["netcheck"] == {"running": False, **netcheck.loads(raw)}
    assert [row["detail"] for row in state["events"]] == [
        "старая строка без времени", "сохранённое событие",
    ]
    assert db.read_bytes() == before


def test_diag_reads_the_same_saved_checks_as_the_panel(rig, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(rig.paths.root))

    def forbidden(*_args, **_kwargs):
        pytest.fail("чтение сохранённого результата запустило диагностику")

    monkeypatch.setattr(cli, "_run_diag", forbidden)
    monkeypatch.setattr(netcheck.Netcheck, "run", forbidden)
    saved = netcheck.dumps([Check("DNS", FAIL, "проверка https://probe.example/private")],
                           100.0, 1.0)
    with closing(Store(rig.paths.db_file)) as writer:
        writer.set_meta(netcheck.META, saved)
    rig.client.login()
    card = rig.client.state()["netcheck"]
    card.pop("running")
    before = rig.paths.db_file.read_bytes()

    assert cli.main(["diag", "--saved-netcheck", "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result == card
    assert result["checks"][0]["text"] == "проверка https://probe.example/…"
    assert cli.main(["diag", "--saved-netcheck"]) == 0
    text = capsys.readouterr().out
    assert "Сохранённая проверка сети" in text and "FAIL  DNS" in text
    assert "Длительность 1 с" in text and "/private" not in text
    assert rig.paths.db_file.read_bytes() == before


def test_diag_handles_missing_legacy_and_unreadable_saved_checks(root, capsys):  # noqa: F811
    command = ["diag", "--saved-netcheck", "--json"]
    assert cli.main(command) == 0
    assert json.loads(capsys.readouterr().out) == {}
    assert not root.db_file.exists()

    root.ensure()
    with closing(sqlite3.connect(root.db_file)) as connection, connection:
        connection.execute("CREATE TABLE legacy (id INTEGER)")
    before = root.db_file.read_bytes()
    assert cli.main(command) == 0
    assert json.loads(capsys.readouterr().out) == {}
    assert root.db_file.read_bytes() == before

    root.db_file.write_bytes(b"damaged database")
    assert cli.main(command) == 1
    output = capsys.readouterr()
    assert output.out == "" and "не удалось прочитать сохранённую проверку сети" in output.err
    assert root.db_file.read_bytes() == b"damaged database"


def test_diag_netcheck_adds_the_network_group(root, monkeypatch, capsys):  # noqa: F811
    taken: dict = {}

    def run(self):
        taken["firewall"] = self.firewall
        return [Check("Утечка IPv6", FAIL, "IPv6 машины выходит в интернет мимо VPN")]

    monkeypatch.setattr(netcheck.Netcheck, "run", run)
    assert cli.main(["diag", "--no-net", "--json", "--netcheck"]) == 1
    checks = json.loads(capsys.readouterr().out)
    assert checks[-1]["name"] == "Утечка IPv6" and checks[-1]["level"] == FAIL
    assert taken == {"firewall": False}  # чужие правила diag уже показал
