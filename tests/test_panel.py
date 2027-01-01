"""Панель управления: вход по одноразовому коду, защита запросов и что
делают её кнопки. Сервер настоящий (127.0.0.1, свободный порт), система подменена."""

import datetime
import http.client
import json
import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from types import SimpleNamespace

import fakexray
import links
import pytest
from fakenet import FakeKernel

from xgw import actions, cli, config, engine, managed, usage, zapret2
from xgw.freepool import pool as pooling
from xgw.freepool import traffic as fptraffic
from xgw.freepool.models import ProviderResult, Status, Variant
from xgw.freepool.store import PoolStore
from xgw.generator.builder import applied_nodes
from xgw.net import dnsmasq
from xgw.net.capture import Capture
from xgw.net.cmd import CommandError
from xgw.paths import Paths, atomic_write_json, atomic_write_text
from xgw.store import Store, SubscriptionCache
from xgw.watch import panel as panel_module
from xgw.watch import panel_netcheck, status, status_page
from xgw.watch.panel import Panel

TOKEN = "panel-token-for-tests"
SUB_URL = "https://sub.example.net/api/sub/S3CR3T-SUB-TOKEN"
CONFIG = f"""
[network]
lan_if = "lan0"

[[subscriptions]]
name = "main"
url = "{SUB_URL}"

[manual]
links = ["{links.TROJAN}"]
"""
# отпечаток, тег, имя, источник, роль в ядре («» — в ядре его нет)
SERVERS = [
    ("aaaa1111", "proxy-nl-aaaa", "NL-1", "main", "member"),
    ("bbbb2222", "proxy-de-bbbb", "DE-1", "main", "member"),
    ("cccc3333", "spare-fi-cccc", "FI-1", "main", "spare"),
    ("dddd4444", "", "<b>KZ</b>", "main", ""),
    ("eeee5555", "", "Осталось 5 ГБ", "main", "filter"),
]


class FakeDaemon:
    def __init__(self) -> None:
        self.poke = threading.Event()
        self.asked: list[str] = []
        self.refresh_pending = self.scan_pending = self.speed_pending = False
        self.cores_pending = False

    def request_refresh(self) -> None:
        self.asked.append("refresh")

    def request_core_check(self) -> None:
        self.asked.append("cores")

    def request_scan(self) -> None:
        self.asked.append("scan")

    def request_speed(self) -> None:
        self.asked.append("speed")

    def request_speed_one(self, key: str) -> None:
        self.asked.append(f"speed:{key}")

    def request_freepool_refresh(self) -> None:
        self.asked.append("freepool")

    def speed_one_pending(self) -> list[str]:
        return [item.removeprefix("speed:") for item in self.asked if item.startswith("speed:")]


class Client:
    """Браузер в миниатюре: помнит cookie и шлёт то же, что страница панели."""

    def __init__(self, port: int, paths: Paths) -> None:
        self.port = port
        self.paths = paths
        self.cookie = ""

    def request(self, method: str, path: str, *, body=None, headers=None, host=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        send = {"Host": host or f"127.0.0.1:{self.port}"}
        if self.cookie:
            send["Cookie"] = self.cookie
        send.update(headers or {})
        data = None if body is None else json.dumps(body).encode("utf-8")
        conn.request(method, path, body=data, headers=send)
        response = conn.getresponse()
        text = response.read().decode("utf-8")
        conn.close()
        return response, text

    def login(self) -> None:
        response, _text = self.request("GET", f"/?login={panel_module.new_login(self.paths)}")
        assert response.status == 303
        self.cookie = response.getheader("Set-Cookie").split(";")[0]

    def state(self) -> dict:
        response, text = self.request("GET", "/api/state")
        assert response.status == 200, text
        return json.loads(text)

    def act(self, name: str, body: dict) -> dict:
        response, text = self.request(
            "POST", f"/api/{name}", body=body,
            headers={"X-XGW-Panel": "1", "Content-Type": "application/json",
                     "Origin": f"http://127.0.0.1:{self.port}"},
        )
        assert response.status == 200, text
        return json.loads(text)


def _snapshot(excluded=()) -> dict:
    members, spares = [], []
    for fingerprint, tag, name, source, role in SERVERS:
        base = {"tag": tag, "fingerprint": fingerprint, "name": name, "source": source}
        if fingerprint in excluded:
            continue
        if role == "member":
            members.append({**base, "alive": True, "delay_ms": 80, "dead_since": None})
        elif role == "spare":
            spares.append({**base, "verdict": "OK", "bytes": 65536, "seconds": 0.4,
                           "scanned": time.time()})
    return {
        "updated": time.time(), "daemon": True, "state": "HEALTHY", "action": "",
        "since": time.time(), "xray": {"ok": True, "version": "26.3.27"},
        "capture": {"loaded": True}, "members": members, "spares": spares,
        "quota": {"main": {"upload": 1, "download": 2, "total": 10}},
        "sub_errors": {}, "budget": {"total_mb": 10}, "pending_restart": False, "events": [],
    }


class Rig:
    def __init__(self, tmp_path, monkeypatch) -> None:
        self.paths = Paths(root=tmp_path / "root")
        self.paths.ensure()
        self.config_path = self.paths.config_file
        self.config_path.write_text(CONFIG, encoding="utf-8")
        fakexray.write(self.paths)  # Xray запущен с inbound'ом перехвата
        self.store_path = managed.path_for(self.config_path)
        status.write_status(self.paths, _snapshot())
        atomic_write_json(engine.inventory_file(self.paths), {"servers": [
            {"fingerprint": fingerprint, "name": name, "source": source, "protocol": "vless",
             "skip": role if role == "filter" else ""}
            for fingerprint, _tag, name, source, role in SERVERS
        ]})
        Store(self.paths.db_file).close()
        self.kernel = FakeKernel()
        proc = tmp_path / "proc"
        (proc / "net/ipv4").mkdir(parents=True)
        (proc / "net/ipv4/ip_forward").write_text("0\n", encoding="ascii")
        self.root_problem: str | None = None
        self.system_calls: list[tuple[str, ...]] = []  # systemctl и прочее, кроме nft и ip
        self.dnsmasq_fails = False
        self.xray_up = True
        monkeypatch.setattr(
            engine, "healthy_http_in", lambda _cfg: ("127.0.0.1", 10809) if self.xray_up else None
        )
        self.daemon = FakeDaemon()
        self.panel = Panel(
            self.paths, self.config_path, TOKEN, port=0,
            root_problem=lambda: self.root_problem,
            capture_factory=lambda cfg, paths, **kwargs: Capture(
                cfg, paths, runner=self.kernel, proc_sys=proc, time_uids=(), **kwargs),
            runner=self._system,
        )
        monkeypatch.setattr(Panel, "_selected", lambda self, ok, now: ["proxy-nl-aaaa"])
        cfg, _warnings = config.load(self.config_path)
        self.panel.configure(cfg, self.daemon)
        self.panel.start()
        self.client = Client(self.panel.port, self.paths)

    def _system(self, argv, *, input=None, timeout=15.0, check=True) -> str:
        self.system_calls.append(tuple(argv))
        if self.dnsmasq_fails:
            raise CommandError("systemctl restart xgw-dhcp.service: Job failed")
        return ""

    def saved(self) -> dict:
        return json.loads(self.store_path.read_text(encoding="utf-8"))

    def lease(self, mac="aa:bb:cc:00:11:22", ip="192.168.50.101", name="phone") -> None:
        leases = dnsmasq.leases_path(self.paths)
        leases.parent.mkdir(parents=True, exist_ok=True)
        leases.write_text(f"1791600000 {mac} {ip} {name or '*'} *\n", encoding="utf-8")


@pytest.fixture()
def rig(tmp_path, monkeypatch):
    instance = Rig(tmp_path, monkeypatch)
    yield instance
    instance.panel.stop()


@pytest.fixture()
def user(rig):
    rig.client.login()
    return rig.client


def test_wan_sample_uses_known_interface_and_rejects_bad_counters(rig, user, tmp_path):
    rig.panel.sys_net = tmp_path / "net"
    link = rig.panel.sys_net / "wan0"
    (link / "statistics").mkdir(parents=True)
    (link / "ifindex").write_text("17\n")
    (link / "statistics/rx_bytes").write_text("4000000000\n")
    tx = link / "statistics/tx_bytes"
    tx.write_text("200\n")
    rig.daemon.meter = SimpleNamespace(wan_device="wan0")
    sample = user.state()["wan_sample"]
    assert sample.pop("time_ns") > 0
    assert sample == {"device": "wan0", "ifindex": 17, "rx": 4000000000, "tx": 200}

    for device in ("", "lan0", "../net/wan0", "missing"):
        rig.daemon.meter.wan_device = device
        assert rig.panel._wan_sample(rig.panel.cfg, rig.daemon) is None
    rig.daemon.meter.wan_device = "wan0"
    for text in ("-10", "invalid"):
        tx.write_text(text)
        assert rig.panel._wan_sample(rig.panel.cfg, rig.daemon) is None
    tx.unlink()
    assert user.state()["wan_sample"] is None


@pytest.mark.parametrize("has_successor", [True, False], ids=["replacement", "unavailable"])
def test_state_uses_one_daemon_for_wan_and_busy_during_reload(
    rig, user, tmp_path, monkeypatch, has_successor,
):
    rig.panel.sys_net = tmp_path / "net"
    iface_indices = {"wan0": 17, "wan1": 23}
    for device, index in iface_indices.items():
        link = rig.panel.sys_net / device
        (link / "statistics").mkdir(parents=True)
        (link / "ifindex").write_text(f"{index}\n")
        (link / "statistics/rx_bytes").write_text("4000\n")
        (link / "statistics/tx_bytes").write_text("200\n")
    rig.daemon.meter = SimpleNamespace(wan_device="wan0")
    rig.daemon.refresh_pending = True
    rig.daemon.refresh_wait_reason = "Обновление подписок ждёт подключения к интернету."
    successor = None
    if has_successor:
        successor = FakeDaemon()
        successor.meter = SimpleNamespace(wan_device="wan1")

    def reload_during_selection(_xray_ok, _now):
        rig.panel.configure(rig.panel.cfg, successor)
        return ["proxy-nl-aaaa"]

    monkeypatch.setattr(rig.panel, "_selected", reload_during_selection)
    first = user.state()
    assert first["busy"]["refresh"] is True
    assert first["refresh_wait"] == rig.daemon.refresh_wait_reason
    assert first["wan_sample"]["device"] == "wan0"
    assert first["wan_sample"]["ifindex"] == iface_indices["wan0"]

    second = user.state()
    assert second["busy"]["refresh"] is False and second["refresh_wait"] == ""
    if has_successor:
        assert second["wan_sample"]["device"] == "wan1"
        assert second["wan_sample"]["ifindex"] == iface_indices["wan1"]
    else:
        assert second["wan_sample"] is None


# --- вход и защита запросов --------------------------------------------------------


def test_without_session_there_is_only_the_login_page(rig):
    response, text = rig.client.request("GET", "/")
    assert response.status == 200 and "sudo xgw panel" in text and 'id="power"' not in text
    assert 'name="token"' not in text
    assert response.getheader("Set-Cookie") is None
    assert "default-src 'none'" in response.getheader("Content-Security-Policy")
    assert rig.client.request("GET", "/api/state")[0].status == 401
    response, _text = rig.client.request(
        "POST", "/api/power", body={"on": False}, headers={"X-XGW-Panel": "1"})
    assert response.status == 401 and rig.kernel.calls == []


@pytest.mark.parametrize(("query", "expected"), [
    ("", 1), ("?days=", 1), ("?days=90", 1), ("?days=7&days=30", 7), ("?days=30", 30),
])
def test_traffic_read_legacy_period_and_authentication(rig, monkeypatch, query, expected):
    calls = []

    def report(cfg, paths, days):
        assert cfg is rig.panel.cfg and paths is rig.paths
        calls.append(days)
        return {"days": days}

    monkeypatch.setattr(usage, "report", report)
    route = "/api/traffic" + query
    for method in ("GET", "HEAD"):
        assert rig.client.request(method, route)[0].status == 401
    assert calls == []
    rig.client.login()
    response, payload = rig.client.request("GET", route)
    assert response.status == 200 and json.loads(payload) == {"days": expected}
    assert response.getheader("Cache-Control") == "no-store"
    assert calls == [expected]


def test_traffic_read_limits_concurrency_and_releases_slots(rig, user, monkeypatch):
    entered = {days: threading.Event() for days in (1, 7)}
    release = threading.Event()
    calls = []

    def report(cfg, paths, days):
        calls.append(days)
        if len(calls) == 1:
            raise OSError("private-marker")
        if days in entered:
            entered[days].set()
            if not release.wait(8):
                raise AssertionError("traffic readers did not resume")
            if days == 7:
                raise OSError("private-marker")
        return {"days": days}

    monkeypatch.setattr(usage, "report", report)
    route = "/api/traffic?days=30"
    assert json.loads(user.request("GET", route)[1]) == {
        "days": 30, "error": "учёт трафика не прочитан",
    }
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = {d: pool.submit(user.request, "GET", f"/api/traffic?days={d}") for d in entered}
        try:
            assert all(event.wait(5) for event in entered.values())
            response, payload = user.request("GET", route)
            assert response.status == 200
            assert json.loads(payload) == {
                "days": 30, "error": "уже формируются другие отчёты о трафике",
            }
            head, empty = user.request("HEAD", route)
            assert head.status == 200 and not empty
            assert head.getheader("Content-Length") == response.getheader("Content-Length")
            assert sorted(calls) == [1, 7, 30]
            assert user.request("GET", "/")[0].status == 200
        finally:
            release.set()
        assert json.loads(pending[1].result()[1]) == {"days": 1}
        assert json.loads(pending[7].result()[1]) == {
            "days": 7, "error": "учёт трафика не прочитан",
        }
    assert json.loads(user.request("GET", route)[1]) == {"days": 30}
    assert calls[-1] == 30


@pytest.mark.parametrize("method", ["GET", "HEAD"])
def test_traffic_read_revoked_during_snapshot(tmp_path, monkeypatch, method):
    paths = Paths(tmp_path)
    paths.ensure()
    panel_module.ensure_token(paths)
    route = "/api/traffic?days=7"
    calls = []

    def report(cfg, paths, days):
        calls.append(days)
        if len(calls) == 1:
            atomic_write_text(paths.panel_token_file, "new-test-token\n", mode=0o600)
        return {"days": days, "private": "snapshot-marker"}

    monkeypatch.setattr(usage, "report", report)
    panel = Panel(paths, paths.config_file, None, port=0)
    panel.start()
    try:
        client = Client(panel.port, paths)
        client.login()
        response, payload = client.request(method, route)
        assert response.status == 401 and "snapshot-marker" not in payload
        assert response.getheader("Cache-Control") == "no-store"
        assert client.request("GET", route)[0].status == 401 and calls == [7]
        client.login()
        assert json.loads(client.request("GET", route)[1])["days"] == 7
    finally:
        panel.stop()

    restarted = Panel(paths, paths.config_file, None, port=0)
    restarted.start()
    try:
        client.port = restarted.port
        assert json.loads(client.request("GET", route)[1])["days"] == 7
        assert calls == [7, 7, 7]
    finally:
        restarted.stop()


def test_traffic_read_serve_disabled_during_snapshot(rig, user, monkeypatch):
    rig.panel.cfg.managed.tailscale_serve = "gateway.example"

    def report(cfg, paths, days):
        cfg.managed.tailscale_serve = ""
        return {"days": days, "private": "snapshot-marker"}

    monkeypatch.setattr(usage, "report", report)
    route = "/api/traffic?days=30"
    response, payload = user.request("GET", route, host=rig.panel._tailnet_host())
    assert response.status == 403 and "snapshot-marker" not in payload
    assert json.loads(user.request("GET", route)[1])["days"] == 30


def test_traffic_reader_keeps_the_http_contract_after_database_failure(rig):
    route = "/api/traffic?days=7"
    assert rig.client.request("GET", route)[0].status == 401
    rig.client.login()
    before, body = rig.client.request("GET", route)
    assert before.status == 200 and json.loads(body)["days"] == 7
    head, payload = rig.client.request("HEAD", route)
    assert head.status == 200 and payload == ""
    assert head.getheader("Content-Length") == before.getheader("Content-Length")

    path = rig.paths.db_file
    saved = path.read_bytes()
    path.write_bytes(b"invalid sqlite data")
    response, body = rig.client.request("GET", route)
    assert response.status == 200
    assert json.loads(body) == {"days": 7, "error": "учёт трафика не прочитан"}
    assert path.read_bytes() == b"invalid sqlite data"

    path.write_bytes(saved)
    response, restored = rig.client.request("GET", route)
    assert response.status == 200 and json.loads(restored)["days"] == 7
    assert "error" not in json.loads(restored)


def test_traffic_keeps_counters_when_individual_label_and_quota_fields_are_damaged(rig, user):
    first = "ip:192.168.50.20"
    second = "ip:192.168.50.21"
    with actions.open_store(rig.paths) as writer:
        writer.add_usage(usage.today(), [
            (usage.DEVICE, first, 3, 5, 0),
            (usage.DEVICE, second, 2, 4, 0),
            (usage.SUB, "main", 3, 5, 8),
            (usage.SUB, "other", 2, 4, 6),
        ])
        writer.set_meta(usage.LABELS_META, json.dumps({
            first: ["broken"], second: {"name": "телефон", "ip": False},
        }))
        writer.set_meta("quota", json.dumps({
            "main": {"total": "broken"},
            "other": {"upload": 2, "download": 4, "total": 100, "expire": 10**400},
        }))

    response, text = user.request("GET", "/api/traffic")
    assert response.status == 200
    result = json.loads(text)
    assert result["devices"] == [
        {"key": first, "name": "", "ip": "192.168.50.20", "up": 3, "down": 5},
        {"key": second, "name": "телефон", "ip": "192.168.50.21", "up": 2, "down": 4},
    ]
    assert result["subscriptions"][0]["quota"] is None
    assert result["subscriptions"][1]["quota"] == {"used": 6, "total": 100, "expire": 0}
    assert result["devices_total"] == {"up": 5, "down": 9}


def test_traffic_keeps_valid_bytes_when_individual_counters_are_damaged(
    rig, user, monkeypatch, capsys,
):
    monkeypatch.setenv("XGW_ROOT", str(rig.paths.root))
    today, yesterday = "2026-12-12", "2026-12-11"
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    original_report = usage.report
    monkeypatch.setattr(usage, "report", lambda cfg, paths, days: original_report(
        cfg, paths, days, clock=lambda: now,
    ))
    device = "ip:192.168.50.20"
    with actions.open_store(rig.paths) as writer:
        writer.add_usage(
            yesterday, [(usage.DEVICE, device, 3, 5, 0), (usage.SUB, "main", 10, 20, 30)]
        )
        with writer.conn:
            writer.conn.executemany(
                "INSERT INTO usage (day, kind, key, up, down, billed) VALUES (?, ?, ?, ?, ?, ?)",
                [(today, usage.DEVICE, device, 7, float("inf"), 0),
                 (today, usage.SUB, "main", "invalid", 8, -20)],
            )
    before = rig.paths.db_file.read_bytes()

    response, payload = user.request("GET", "/api/traffic?days=7")
    assert response.status == 200
    result = json.loads(payload)
    assert result["devices_total"] == {"up": 10, "down": 5}
    assert result["subscriptions"] == [
        {"name": "main", "up": 10, "down": 28, "billed": 30, "quota": None},
    ]
    assert cli.main(["traffic", "--days", "7", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == result
    assert rig.paths.db_file.read_bytes() == before


def test_traffic_reports_exact_large_totals_in_cli_and_panel(rig, user, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(rig.paths.root))
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    original_report = usage.report
    monkeypatch.setattr(usage, "report", lambda cfg, paths, days: original_report(
        cfg, paths, days, clock=lambda: now,
    ))
    with actions.open_store(rig.paths) as writer:
        writer.add_usage("2026-12-10", [(usage.SUB, "main", 3, -100, 0)])
        writer.add_usage("2026-12-11", [(usage.SUB, "main", 5, 2**62 + 5, 0)])
        writer.add_usage("2026-12-12", [(usage.SUB, "main", 7, 2**62 + 7, 0)])
        writer.add_usage("2026-12-13", [(usage.SUB, "main", 100, 100, 0)])
    before = rig.paths.db_file.read_bytes()

    response, payload = user.request("GET", "/api/traffic?days=7")
    assert response.status == 200
    result = json.loads(payload)
    assert result["subscriptions"] == [
        {"name": "main", "up": 15, "down": 2**63 + 12, "billed": 0, "quota": None},
    ]
    assert cli.main(["traffic", "--days", "7", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == result
    assert rig.paths.db_file.read_bytes() == before


def test_traffic_json_cli_matches_the_panel_for_each_period(rig, user, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(rig.paths.root))
    fixed_time = 1_800_000_000.0
    today = datetime.date.fromtimestamp(fixed_time)
    original_report = usage.report

    def report_at_fixed_time(cfg, paths, days):
        return original_report(cfg, paths, days, clock=lambda: fixed_time)

    monkeypatch.setattr(usage, "report", report_at_fixed_time)
    with actions.open_store(rig.paths) as writer:
        for offset, received in [(-1, 2000), (0, 9000), (6, 1000), (29, 3000), (30, 5000)]:
            day = (today - datetime.timedelta(days=offset)).isoformat()
            writer.add_usage(day, [(usage.WAN, usage.WAN, 1000, received, 0)])
    before = rig.paths.db_file.read_bytes()

    for days, received in [(1, 9000), (7, 10000), (30, 13000)]:
        response, text = user.request("GET", f"/api/traffic?days={days}")
        assert response.status == 200
        assert cli.main(["traffic", "--days", str(days), "--json"]) == 0
        report = json.loads(capsys.readouterr().out)
        assert report == json.loads(text)
        assert report["wan"]["down"] == received

    tomorrow = today + datetime.timedelta(days=1)
    fixed_time = datetime.datetime.combine(tomorrow, datetime.time(12)).timestamp()
    response, text = user.request("GET", "/api/traffic?days=1")
    assert response.status == 200 and json.loads(text)["wan"]["down"] == 2000
    assert rig.paths.db_file.read_bytes() == before


def test_configured_panel_revokes_sessions_after_token_replacement_or_removal(tmp_path):
    paths = Paths(tmp_path)
    paths.ensure()
    cfg = config.Config()
    cfg.panel.enabled = True
    cfg.panel.port = 0
    panel = Panel.from_config(cfg, paths, paths.config_file)
    assert panel is not None
    panel.state = lambda: {"state": "HEALTHY"}
    panel.start()
    try:
        old = Client(panel.port, paths)
        old.login()
        assert old.state()["state"] == "HEALTHY"

        atomic_write_text(paths.panel_token_file, "replacement-token-for-tests\n", mode=0o600)
        assert old.request("GET", "/api/state")[0].status == 401
        assert old.request("POST", "/api/refresh", body={})[0].status == 401
        current = Client(panel.port, paths)
        current.login()
        assert current.cookie != old.cookie
        assert current.state()["state"] == "HEALTHY"

        paths.panel_token_file.unlink()
        assert current.request("GET", "/api/state")[0].status == 401
        panel_module.ensure_token(paths)
        assert current.request("GET", "/api/state")[0].status == 401
        current.login()
        assert current.state()["state"] == "HEALTHY"
    finally:
        panel.stop()


def test_old_bookmark_redirects_without_issuing_or_replacing_a_session(rig):
    for value in (TOKEN, "guess", ""):
        response, _text = rig.client.request("GET", f"/?token={value}")
        assert response.status == 303 and response.getheader("Location") == "/"
        assert response.getheader("Set-Cookie") is None
        assert response.getheader("Referrer-Policy") == "no-referrer"
    assert "sudo xgw panel" in rig.client.request("GET", "/")[1]
    assert rig.client.request("GET", "/api/state")[0].status == 401
    rig.client.login()
    response, _text = rig.client.request("GET", f"/?token={TOKEN}")
    assert response.status == 303 and response.getheader("Set-Cookie") is None
    assert 'id="power"' in rig.client.request("GET", "/")[1]
    rig.client.cookie = "xgw_panel=" + "0" * 64
    assert rig.client.request("GET", "/api/state")[0].status == 401


def test_panel_pool_read_limits_concurrency_without_blocking_traffic(rig, user, monkeypatch):
    rig.panel.cfg.free_pool.mode = "observe"
    entered = [threading.Event(), threading.Event()]
    release = threading.Event()
    calls = []

    def rows(cfg, paths, now, *, store):
        assert store.strict_reads
        index = len(calls)
        calls.append(index)
        if index == 0:
            raise OSError("private-marker")
        if index in (1, 2):
            entered[index - 1].set()
            if not release.wait(8):
                raise AssertionError("pool readers did not resume")
        return [{"name": f"row-{index}"}]

    monkeypatch.setattr(pooling, "server_rows", rows)
    route = "/api/pool"
    anonymous = Client(user.port, rig.paths)
    for method in ("GET", "HEAD"):
        assert anonymous.request(method, route)[0].status == 401
    assert not calls
    response, payload = user.request("GET", route)
    assert response.status == 503 and "private-marker" not in payload
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = []
        try:
            for event in entered:
                pending.append(pool.submit(user.request, "GET", route))
                assert event.wait(5)
            response, payload = user.request("GET", route)
            assert response.status == 503
            assert payload.strip() == "Список серверов бесплатного пула недоступен"
            head, empty = user.request("HEAD", route)
            assert head.status == 503 and not empty
            assert head.getheader("Content-Length") == response.getheader("Content-Length")
            assert calls == [0, 1, 2]
            traffic, data = user.request("GET", "/api/traffic?days=7")
            assert traffic.status == 200 and "error" not in json.loads(data)
            assert json.loads(data)["days"] == 7
        finally:
            release.set()
        for index, result in enumerate(pending, 1):
            assert json.loads(result.result()[1])["servers"] == [{"name": f"row-{index}"}]
    assert json.loads(user.request("GET", route)[1])["servers"] == [{"name": "row-3"}]


@pytest.mark.parametrize("change", ["mode", "region", "providers", "trace"])
def test_panel_pool_read_retries_changed_settings(rig, user, monkeypatch, change):
    cfg = rig.panel.cfg
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["mahdibland"]

    def rows(snapshot, paths, now, *, store):
        if change == "mode":
            rig.panel.configure(config.Config())
        elif change == "region":
            cfg.free_pool.region = "US"
        elif change == "providers":
            cfg.free_pool.providers.clear()
        else:
            cfg.probe.trace_url = "https://changed.example/test"
        return [{"name": "stale-marker"}]

    with monkeypatch.context() as context:
        context.setattr(pooling, "server_rows", rows)
        response, payload = user.request("GET", "/api/pool")
    assert response.status == 503 and "stale-marker" not in payload
    current = rig.panel.cfg.free_pool
    response, payload = user.request("GET", "/api/pool")
    assert response.status == 200
    assert json.loads(payload) == {"mode": current.mode, "region": current.region, "servers": []}


@pytest.mark.parametrize("method", ["GET", "HEAD"])
@pytest.mark.parametrize("change", ["token", "serve"])
def test_panel_pool_read_rechecks_access(tmp_path, monkeypatch, method, change):
    paths = Paths(tmp_path)
    paths.ensure()
    panel_module.ensure_token(paths)
    panel = Panel(paths, paths.config_file, None, port=0)
    panel.cfg.free_pool.mode = "observe"
    panel.cfg.managed.tailscale_serve = "gateway.example"
    calls = []

    def rows(cfg, paths, now, *, store):
        calls.append(cfg.free_pool.mode)
        if len(calls) == 1:
            if change == "token":
                atomic_write_text(paths.panel_token_file, "new-test-token\n", mode=0o600)
            else:
                panel.cfg.managed.tailscale_serve = ""
        return [{"name": "catalog-marker"}]

    monkeypatch.setattr(pooling, "server_rows", rows)
    panel.start()
    try:
        client = Client(panel.port, paths)
        client.login()
        host = panel._tailnet_host() if change == "serve" else None
        response, payload = client.request(method, "/api/pool", host=host)
        denied = 401 if change == "token" else 403
        assert response.status == denied and "catalog-marker" not in payload
        assert response.getheader("Cache-Control") == "no-store"
        assert client.request("GET", "/api/pool", host=host)[0].status == denied
        assert calls == ["observe"]
        if change == "token":
            client.login()
        assert client.request("GET", "/api/pool")[0].status == 200
    finally:
        panel.stop()
    panel.port = 0
    panel.start()
    try:
        client.port = panel.port
        response, payload = client.request("GET", "/api/pool")
        assert response.status == 200 and "catalog-marker" in payload
        assert calls == ["observe"] * 3
    finally:
        panel.stop()


def test_panel_pool_read_recovers_after_decoder_failure(rig, user, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(rig.paths.root))
    rig.panel.cfg.free_pool.mode = "observe"
    args = ["pool", "candidates", "--json"]

    def unreadable(store):
        assert store.strict_reads
        raise RecursionError("private-marker")

    with monkeypatch.context() as context:
        context.setattr(PoolStore, "candidates", unreadable)
        response, payload = user.request("GET", "/api/pool")
        assert response.status == 503 and "private-marker" not in payload
        capsys.readouterr()
        assert cli.main(args) == 1
        output = capsys.readouterr()
        assert not output.out and "не удалось прочитать кеш" in output.err
        assert "private-marker" not in output.err

    assert json.loads(user.request("GET", "/api/pool")[1])["servers"] == []
    assert cli.main(args) == 0
    assert json.loads(capsys.readouterr().out)["found"] == 0


def test_panel_pool_read_matches_cli_cached_admission(rig, user, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(rig.paths.root))
    rig.config_path.write_text(
        '[free_pool]\nmode = "observe"\nregion = "EU"\nproviders = ["mahdibland"]\n',
        encoding="utf-8",
    )
    cfg, _ = config.load(rig.config_path)
    rig.panel.configure(cfg, rig.daemon)
    store = PoolStore(rig.paths)
    now = time.time()
    variants = [
        Variant("mahdibland", "xray", "vless", "host.example", f"198.51.100.{i}",
                443, "tcp", f"row-{i}", country)
        for i, country in enumerate(("DE", "US"), 1)
    ]
    assert store.commit(ProviderResult("mahdibland", Status.SUCCESS, variants, now))
    store.save_candidates({
        item.variant_id: {"verdict": "OK", "egress_country": item.country_hint,
                          "checked_at": now - 60}
        for item in variants
    })
    before = {path: path.read_bytes() for path in store.dir.rglob("*.json")}
    response, payload = user.request("GET", "/api/pool")
    assert response.status == 200 and response.getheader("Cache-Control") == "no-store"
    data = json.loads(payload)
    assert set(data) == {"mode", "region", "servers"}
    assert cli.main(["pool", "candidates", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["mode"] == data["mode"] == "observe"
    assert report["regions"] == [data["region"]] == ["EU"]
    assert report["found"] == len(data["servers"]) == 2
    assert report["eligible"] == sum(not row["why"] for row in data["servers"]) == 1
    assert [row["country"] for row in data["servers"] if not row["why"]] == ["DE"]
    assert {path: path.read_bytes() for path in store.dir.rglob("*.json")} == before


def test_pool_servers_come_separately_and_only_after_login(rig):
    """Строки бесплатных серверов — отдельным запросом /api/pool (их сотни: в /api/state каждые
    3 с они были бы лишними) и только после входа; наблюдение выключено — строк нет."""
    assert rig.client.request("GET", "/api/pool")[0].status == 401
    rig.client.login()
    response, text = rig.client.request("GET", "/api/pool")
    assert response.status == 200
    assert json.loads(text) == {"mode": "off", "region": "EU", "servers": []}
    head, body = rig.client.request("HEAD", "/api/pool")
    assert head.status == 200 and body == ""
    assert head.getheader("Content-Length") == response.getheader("Content-Length")


def test_pool_read_distinguishes_a_missing_cache_from_a_damaged_one(rig, user):
    source = "mahdibland"
    rig.panel.cfg.free_pool.mode = "observe"
    rig.panel.cfg.free_pool.providers = [source]
    store = PoolStore(rig.paths)
    response, text = user.request("GET", "/api/pool")
    assert response.status == 200 and json.loads(text)["servers"] == []

    variant = Variant(source, "xray", "vless", "198.51.100.21", "198.51.100.21",
                      443, "tcp", "учебный сервер", "DE")
    store.commit(ProviderResult(source, Status.SUCCESS, [variant], time.time()))
    catalog = store.snapshot_path(source)
    healthy = catalog.read_text(encoding="utf-8")
    for path in (catalog, store.dir / "candidates.json"):
        atomic_write_text(path, '["повреждённый кеш"]')
        before = path.read_bytes()
        response, text = user.request("GET", "/api/pool")
        assert response.status == 503
        assert text.strip() == "Список серверов бесплатного пула недоступен"
        head, body = user.request("HEAD", "/api/pool")
        assert head.status == 503 and body == ""
        assert head.getheader("Content-Length") == response.getheader("Content-Length")
        assert path.read_bytes() == before
        atomic_write_text(path, healthy if path == catalog else "{}")

    response, text = user.request("GET", "/api/pool")
    assert response.status == 200
    (row,) = json.loads(text)["servers"]
    assert row["id"] == variant.variant_id


def test_one_time_login_code_works_once_and_only_for_a_minute(rig, monkeypatch):
    """Ссылку для браузера XGW открывает сам (установка, «Войти заново» у ярлыка): в ней
    не постоянный токен, а одноразовый код — адрес виден в списке процессов и журнале."""
    code = panel_module.new_login(rig.paths)
    stored = list(panel_module.login_dir(rig.paths).iterdir())
    assert len(stored) == 1 and code not in stored[0].name  # на диске — только SHA-256
    assert panel_module.login_dir(rig.paths).stat().st_mode & 0o777 == 0o700
    assert stored[0].stat().st_mode & 0o777 == 0o600
    assert rig.client.request("GET", f"/?login={code}", host="foreign.test")[0].status == 403
    head, _text = rig.client.request("HEAD", f"/?login={code}")
    assert head.status == 200 and head.getheader("Set-Cookie") is None
    response, _text = rig.client.request("GET", f"/?login={code}")
    cookie = response.getheader("Set-Cookie")
    assert response.status == 303 and response.getheader("Location") == "/"
    assert cookie and code not in cookie and TOKEN not in cookie
    assert "HttpOnly" in cookie and "SameSite=Strict" in cookie
    assert response.getheader("Referrer-Policy") == "no-referrer"
    rig.client.cookie = cookie.split(";")[0]
    assert rig.client.request("GET", "/api/state")[0].status == 200
    rig.client.cookie = ""
    # Второй раз код не годится, выдуманный — тоже.
    for value in (code, "guess", "x" * 200):
        response, text = rig.client.request("GET", f"/?login={value}")
        assert response.status == 403 and "sudo xgw panel" in text
    assert list(panel_module.login_dir(rig.paths).iterdir()) == []
    # Через минуту код устарел; новый код убирает устаревшие.
    stale = panel_module.new_login(rig.paths)
    later = time.time() + panel_module.LOGIN_TTL + 1
    monkeypatch.setattr(panel_module.time, "time", lambda: later)
    assert rig.client.request("GET", f"/?login={stale}")[0].status == 403
    old = panel_module.new_login(rig.paths, now=lambda: time.time() - 1000)
    panel_module.new_login(rig.paths, now=lambda: later + 1000)
    assert not panel_module.use_login(rig.paths, old)


def test_login_page_points_to_the_sign_in_again_item(rig):
    _response, text = rig.client.request("GET", "/")
    assert "«Войти заново»" in text and "sudo xgw panel" in text


def test_foreign_host_header_is_refused(rig, user):
    """Подмена DNS (rebinding): сайт злоумышленника указывает на 127.0.0.1."""
    for host in ("evil.example", f"evil.example:{rig.panel.port}", "127.0.0.1:1"):
        response, text = user.request("GET", "/api/state", host=host)
        assert response.status == 403 and "127.0.0.1" in text
    assert user.request("GET", "/api/state", host=f"localhost:{rig.panel.port}")[0].status == 200


@pytest.mark.parametrize(
    "headers",
    [
        {},  # обычная форма чужого сайта такой заголовок не отправит
        {"X-XGW-Panel": "1", "Origin": "http://evil.example"},
        {"X-XGW-Panel": "1", "Sec-Fetch-Site": "cross-site"},
    ],
)
def test_changes_are_accepted_only_from_the_panel_page(rig, user, headers):
    response, _text = user.request("POST", "/api/power", body={"on": False}, headers=headers)
    assert response.status == 403
    assert rig.kernel.calls == [] and rig.panel._capture().choice() is None


def test_bad_requests_get_clear_answers(rig, user):
    headers = {"X-XGW-Panel": "1"}
    assert user.request("POST", "/api/power", headers=headers)[0].status == 200  # пустое тело
    conn = http.client.HTTPConnection("127.0.0.1", rig.panel.port, timeout=10)
    conn.request("POST", "/api/power", body=b"{not json",
                 headers={**headers, "Cookie": user.cookie})
    assert conn.getresponse().status == 400
    conn.close()
    response, _text = user.request("POST", "/api/add", body={"text": "x" * 70000}, headers=headers)
    assert response.status == 413
    assert user.act("no-such-action", {}) == {
        "ok": False, "text": "нет такого действия", "notes": []}
    assert user.request("GET", "/../etc/passwd")[0].status == 404
    response, text = user.request("HEAD", "/app.js")
    assert response.status == 200 and text == ""
    for path in ("/app.js", "/app.css", "/icon.svg"):
        assert rig.client.request("GET", path)[0].status == 200


# --- что видно ---------------------------------------------------------------------


def test_zapret2_overview_uses_panel_session_and_limits_state(rig, user):
    from xgw.desync import worker

    slot = worker.WorkerSlot()
    for _ in range(10):
        lease = slot.reserve(worker.SELECTED_UNIT, 201, policy_key="1" * 64)
        slot.release(lease)
    lease = slot.reserve(worker.SELECTED_UNIT, 201, policy_key="1" * 64)
    slot.observe_owner(lease, True, worker.QueueOwner("socket:[private]", (0, 0, 0)))
    slot.observe_owner(lease, True, worker.QueueOwner("socket:[private]", (7, 2, 3)))
    slot.observe_owner(lease, False)
    slot.observe_stopped(lease, lambda *_a, **_kw: '{"MESSAGE":"LUA ERROR: private worker text"}')
    status.write_status(rig.paths, {**_snapshot(), "zapret2_worker_events": slot.snapshot()[1]})
    guest_client = Client(rig.panel.port, rig.paths)
    assert guest_client.request("GET", "/api/zapret2/overview")[0].status == 401
    response, guest = guest_client.request("GET", "/zapret2")
    assert response.status == 200 and 'id="domain-list"' not in guest
    response, page = user.request("GET", "/zapret2")
    assert response.status == 200 and 'src="/zapret2.js"' in page
    assert "script-src 'self'" in response.getheader("Content-Security-Policy")
    response, body = user.request("GET", "/api/zapret2/overview")
    assert response.status == 200
    overview = json.loads(body)
    assert set(overview) == {"zapret2", "journal"}
    assert overview["journal"]["omitted"] == 9
    events = overview["journal"]["events"]
    assert [row["seq"] for row in events] == list(range(25, 9, -1))
    assert events[0]["phase"] == "worker_fault" and events[0]["reason"] == "lua_error_observed"
    assert events[2]["phase"] == "queue_drops"
    assert (events[2]["overflow_delta"], events[2]["netlink_delta"]) == (7, 2)
    assert "socket:[" not in body and "private worker text" not in body
    assert "policy_key" not in body and "probe_urls" not in body and TOKEN not in body
    response, _ = user.request("GET", "/api/zapret2/overview", host="foreign.test")
    assert response.status == 403


def test_state_reads_pin_and_probe_budget_once_per_request(rig, user, monkeypatch):
    now = time.time()
    day = int(now // zapret2.PROBE_DAY_SECONDS)
    monkeypatch.setattr(time, "time", lambda: now)
    opened, queries, closed = [], [], []

    class Reader(Store):
        def __init__(self, path, *, read_only):
            assert read_only
            super().__init__(path, read_only=read_only)
            opened.append(self)
            self.conn.set_trace_callback(queries.append)

        def close(self):
            super().close()
            closed.append(self)

    def extra_reader():
        raise AssertionError("unexpected second connection for metadata")

    def meta_queries():
        return [sql for sql in queries if " AS probe_budget" in sql]

    monkeypatch.setattr(panel_netcheck, "Store", Reader)
    monkeypatch.setattr(rig.panel, "_open_db", extra_reader)
    with actions.open_store(rig.paths) as store:
        store.set_meta("pin", json.dumps({"tag": "proxy-nl-aaaa"}))
        store.set_meta(zapret2.BUDGET, json.dumps({"day": day, "bytes": 128}))
        first = user.state()
        assert first["pin"]["tag"] == "proxy-nl-aaaa"
        assert first["zapret2"]["probe_budget"]["spent_bytes"] == 128
        assert opened == closed and len(opened) == len(meta_queries()) == 1
        query, = meta_queries()
        assert "'pin'" in query and f"'{zapret2.BUDGET}'" in query
        assert queries.index("BEGIN") < queries.index(query) < queries.index("COMMIT")

        store.set_meta("pin", json.dumps({"tag": "proxy-de-bbbb"}))
        store.set_meta(zapret2.BUDGET, json.dumps({"day": day, "bytes": 256}))
        second = user.state()
        assert second["pin"]["tag"] == "proxy-de-bbbb"
        assert second["zapret2"]["probe_budget"]["spent_bytes"] == 256
    assert opened == closed and len(opened) == len(meta_queries()) == 2


def test_state_keeps_missing_meta_distinct_from_a_sqlite_failure(rig, user, monkeypatch):
    def busy(conn):
        assert conn.in_transaction
        raise sqlite3.OperationalError("database is locked")

    with monkeypatch.context() as patch:
        patch.setattr(rig.panel, "_read_state_meta", busy)
        unavailable = user.state()
    assert unavailable["pin"] is None
    assert unavailable["zapret2"]["probe_budget"] is None
    assert "events_read_failed" not in unavailable
    assert "read_failed" not in unavailable["netcheck"]
    empty = user.state()
    assert empty["pin"] is None
    assert empty["zapret2"]["probe_budget"]["spent_bytes"] == 0


def test_state_does_not_reopen_or_replay_metadata_when_snapshot_fails(rig, user, monkeypatch):
    with actions.open_store(rig.paths) as store:
        store.set_meta("pin", json.dumps({"tag": "proxy-nl-aaaa"}))
    assert user.state()["pin"]["tag"] == "proxy-nl-aaaa"

    def blocked(*args, **kwargs):
        raise sqlite3.OperationalError("database is locked")

    def extra_reader():
        raise AssertionError("unexpected fallback connection")

    with monkeypatch.context() as patch:
        patch.setattr(panel_netcheck, "Store", blocked)
        patch.setattr(rig.panel, "_open_db", extra_reader)
        failed = user.state()
    assert failed["pin"] is None and failed["zapret2"]["probe_budget"] is None
    assert failed["events_read_failed"] and failed["netcheck"]["read_failed"]
    assert user.state()["pin"]["tag"] == "proxy-nl-aaaa"


@pytest.mark.parametrize("journal", ["delete", "wal"])
def test_state_keeps_one_snapshot_while_writer_commits(rig, user, monkeypatch, journal):
    now = time.time()
    monkeypatch.setattr(time, "time", lambda: now)
    day = int(now // zapret2.PROBE_DAY_SECONDS)
    events_read, resume = threading.Event(), threading.Event()
    recent_events = Store.recent_events

    def pause_after_events(reader, limit):
        rows = recent_events(reader, limit)
        assert reader.conn.in_transaction
        events_read.set()
        assert resume.wait(10)
        return rows

    def update(conn, tag, spent):
        conn.execute("BEGIN IMMEDIATE")
        conn.executemany("INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)", [
            ("pin", json.dumps({"tag": tag})),
            (zapret2.BUDGET, json.dumps({"day": day, "bytes": spent})),
        ])
        conn.execute("INSERT INTO events (ts, kind, detail) VALUES (?, 'fixture', ?)", (now, tag))

    with actions.open_store(rig.paths) as store:
        writer = store.conn
        assert writer.execute(f"PRAGMA journal_mode={journal}").fetchone()[0] == journal
        writer.execute("PRAGMA busy_timeout=0")
        update(writer, "proxy-nl-aaaa", 128)
        writer.commit()
        with monkeypatch.context() as patch, ThreadPoolExecutor(max_workers=1) as clients:
            patch.setattr(Store, "recent_events", pause_after_events)
            request = clients.submit(user.state)
            try:
                assert events_read.wait(10)
                update(writer, "proxy-de-bbbb", 256)
                if journal == "delete":
                    # Keep the writer pending until the HTTP reader releases its snapshot.
                    with pytest.raises(sqlite3.OperationalError) as failed:
                        writer.commit()
                    assert failed.value.sqlite_errorcode == sqlite3.SQLITE_BUSY
                    assert writer.in_transaction
                else:
                    writer.commit()
            finally:
                resume.set()
            first = request.result(timeout=10)
        if journal == "delete":
            writer.commit()
    second = user.state()
    for data, tag, spent in ((first, "proxy-nl-aaaa", 128), (second, "proxy-de-bbbb", 256)):
        assert data["events"][0]["detail"] == data["pin"]["tag"] == tag
        assert data["zapret2"]["probe_budget"]["spent_bytes"] == spent
        assert "events_read_failed" not in data and "read_failed" not in data["netcheck"]


@pytest.mark.parametrize("broken", ["pin", zapret2.BUDGET])
def test_state_validates_both_meta_fields_independently(rig, user, broken):
    day = int(time.time() // zapret2.PROBE_DAY_SECONDS)
    with actions.open_store(rig.paths) as store:
        store.set_meta("pin", json.dumps({"tag": "proxy-nl-aaaa"}))
        store.set_meta(zapret2.BUDGET, json.dumps({"day": day, "bytes": 256}))
        store.set_meta(broken, "broken JSON")
    state = user.state()
    if broken == "pin":
        assert state["pin"] is None
        assert state["zapret2"]["probe_budget"]["spent_bytes"] == 256
    else:
        assert state["pin"]["tag"] == "proxy-nl-aaaa"
        assert state["zapret2"]["probe_budget"] is None


def test_zapret2_budget_matches_in_both_authenticated_views(rig, user, monkeypatch):
    from xgw import zapret2

    stamp = 21000 * zapret2.PROBE_DAY_SECONDS + 100
    monkeypatch.setattr(time, "time", lambda: stamp)
    ledger = json.dumps({"day": 21000, "bytes": zapret2.PROBE_CHARGE})
    store = Store(rig.paths.db_file)
    try:
        store.set_meta(zapret2.BUDGET, ledger)
        wide = user.state()["zapret2"]["probe_budget"]
        compact = json.loads(user.request("GET", "/api/zapret2/overview")[1])
        assert wide == compact["zapret2"]["probe_budget"]
        assert wide["spent_bytes"] == zapret2.PROBE_CHARGE
        assert wide["resets_at"] == 21001 * zapret2.PROBE_DAY_SECONDS
        assert store.get_meta(zapret2.BUDGET) == ledger
    finally:
        store.close()



def test_zapret2_overview_uses_one_config_during_reload(rig, user, monkeypatch):
    from xgw.desync import schema

    original = rig.panel.cfg
    original.zapret2.daily_probe_mb = 5
    original.desync = schema.migrate(vars(original.zapret2))
    reloaded, _warnings = config.load(rig.config_path)
    reloaded.zapret2.daily_probe_mb = 12
    reloaded.desync = schema.migrate(vars(reloaded.zapret2))
    status.write_status(rig.paths, _snapshot())
    before = rig.paths.status_file.read_bytes()
    capture_factory = rig.panel.capture_factory
    seen = []

    def capture_then_reload(cfg, paths, **kwargs):
        seen.append(cfg)
        rig.panel.configure(reloaded)
        return capture_factory(cfg, paths, **kwargs)

    monkeypatch.setattr(rig.panel, "capture_factory", capture_then_reload)
    route = "/api/zapret2/overview"
    response, payload = user.request("GET", route)
    assert response.status == 200
    first = json.loads(payload)["zapret2"]
    assert first["fresh"] is True and first["daily_probe_mb"] == 5
    assert first["config_key"] == schema.fingerprint(original.desync)
    assert first["probe_budget"]["limit_bytes"] == 5 * 1024**2

    response, payload = user.request("GET", route)
    assert response.status == 200
    second = json.loads(payload)["zapret2"]
    assert second["fresh"] is False and second["daily_probe_mb"] == 12
    assert second["config_key"] == schema.fingerprint(reloaded.desync)
    assert second["probe_budget"]["limit_bytes"] == 12 * 1024**2
    assert seen[0] is original and seen[1] is reloaded
    assert rig.paths.status_file.read_bytes() == before


def test_zapret2_low_budget_rejected_by_real_api_without_rewriting_policy(rig, user, monkeypatch):
    from xgw import zapret2
    from xgw.desync import schema

    monkeypatch.setattr(Capture, "mode", lambda self: "on")
    cfg, _ = config.load(rig.config_path)
    flat = schema.flatten(cfg.desync)
    flat.update(mode="off", engine="off", daily_probe_mb=1, youtube_transport_probe=True,
                domains=list(schema.YOUTUBE_DOMAINS), probe_urls=[
                    "https://www.youtube.com/t/terms", "https://r1.googlevideo.com/generate_204"])
    managed.set_desync(rig.store_path, schema.migrate(flat))
    rig.panel._wake()
    store = Store(rig.paths.db_file)
    try:
        store.set_meta(zapret2.BUDGET, json.dumps({
            "day": int(time.time() // 86400), "bytes": 3 * zapret2.PROBE_CHARGE}))
        card = user.state()["zapret2"]
        before = rig.store_path.read_bytes()
        assert card["probe_budget"]["remaining_bytes"] == zapret2.PROBE_CHARGE
        assert card["blockers"]["selective"]
        result = user.act("zapret2/mode", {"expected": card["config_key"], "mode": "selective"})
        assert result["code"] == "probe_budget"
        assert rig.store_path.read_bytes() == before
    finally:
        store.close()



def test_zapret2_commands_require_session_origin_and_revision(rig, user):
    from xgw.desync import schema

    expected = schema.fingerprint(config.load(rig.config_path)[0].desync)
    payload = {"expected": expected, "settings": {"retry_seconds": 120}}
    guest = Client(rig.panel.port, rig.paths)
    before = rig.store_path.read_bytes() if rig.store_path.exists() else None
    assert guest.request("POST", "/api/zapret2/settings", body=payload)[0].status == 401
    for headers, host in [({}, None),
                          ({"X-XGW-Panel": "1", "Origin": "https://foreign.test"}, None),
                          ({"X-XGW-Panel": "1"}, "foreign.test")]:
        response, _ = user.request("POST", "/api/zapret2/settings", body=payload,
                                   headers=headers, host=host)
        assert response.status == 403
    assert (rig.store_path.read_bytes() if rig.store_path.exists() else None) == before
    assert user.act("zapret2/settings", payload)["code"] == "saved"
    after = rig.store_path.read_bytes(), rig.store_path.stat().st_mtime_ns
    assert user.act("zapret2/settings", payload)["code"] == "conflict"
    assert (rig.store_path.read_bytes(), rig.store_path.stat().st_mtime_ns) == after
    state = user.state()["zapret2"]
    overview = json.loads(user.request("GET", "/api/zapret2/overview")[1])["zapret2"]
    for field in ("config_key", "blockers", "can_edit", "can_off", "selected_strategy"):
        assert state[field] == overview[field]
    assert state["config_key"] != expected and state["can_edit"]
    rig.daemon.poke.clear()
    assert user.act("zapret2/settings", {
        **payload, "expected": state["config_key"]})["code"] == "unchanged"
    assert not rig.daemon.poke.is_set()
    assert (rig.store_path.read_bytes(), rig.store_path.stat().st_mtime_ns) == after
    result = user.act("zapret2/settings", {
        "expected": state["config_key"], "settings": {"probe_urls": [
            "https://www.youtube.com/watch?v=PRIVATE-PROBE",
            "https://r1.googlevideo.com/videoplayback?sig=PRIVATE-PROBE"]}})
    assert result["ok"]
    assert "PRIVATE-PROBE" not in json.dumps(result)
    for path in ("/api/state", "/api/zapret2/overview"):
        assert "PRIVATE-PROBE" not in user.request("GET", path)[1]


@pytest.mark.parametrize("action", ["job/start", "job/cancel", "job/pin", "job/reset",
                                   "probe", "import"])
def test_zapret2_new_actions_keep_auth_and_origin_boundary(rig, user, action):
    guest = Client(rig.panel.port, rig.paths)
    path = "/api/zapret2/" + action
    assert guest.request("POST", path, body={})[0].status == 401
    assert user.request("POST", path, body={}, headers={})[0].status == 403
    response, body = user.request("POST", path, body={}, headers={"X-XGW-Panel": "1"})
    assert response.status == 200
    assert not json.loads(body)["ok"]


def test_slow_state_logs_only_stage_durations_and_limits_frequency(rig, monkeypatch):
    elapsed = 10.0
    monkeypatch.setattr(panel_module, "time", SimpleNamespace(
        monotonic=lambda: elapsed, time=time.time,
    ))
    messages = []
    monkeypatch.setattr(rig.panel.log, "warning", lambda msg, *args: messages.append(msg % args))
    original = rig.panel._tailscale_card

    def slow_tailscale():
        nonlocal elapsed
        result = original()
        elapsed += 2
        return result

    monkeypatch.setattr(rig.panel, "_tailscale_card", slow_tailscale)
    assert "tailscale" in rig.panel.state()
    rig.panel.state()
    logs = [msg for msg in messages if msg.startswith("panel_state_timing ")]
    assert len(logs) == 1
    assert "elapsed_ms=2000" in logs[0] and "tailscale_ms=2000" in logs[0]
    assert all(field.endswith("=0") for field in logs[0].split()[2:]
               if not field.startswith("tailscale_ms="))


def test_state_reports_watchdog_failure_without_refreshing_snapshot(rig, user):
    before = user.state()
    assert before["watchdog_failed_at"] is None

    status.set_watchdog_failure(rig.panel.paths, 123.0)
    failed = user.state()
    assert failed["watchdog_failed_at"] == 123.0
    assert failed["updated"] == before["updated"]
    assert failed["state"] == before["state"]
    assert "Сбой шага watchdog" in user.request("GET", "/app.js")[1]

    status.set_watchdog_failure(rig.panel.paths, None)
    assert user.state()["watchdog_failed_at"] is None


def test_state_shows_servers_by_subscription_and_no_secrets(rig, user):
    managed.set_servers(rig.store_path, ["dddd4444"], "disabled")
    rig.panel._wake()
    _response, text = user.request("GET", "/api/state")
    state = json.loads(text)
    assert "S3CR3T" not in text and "fake-trojan" not in text.lower() and TOKEN not in text
    assert state["subscriptions"] == [{
        "name": "main", "host": "sub.example.net", "secure": True, "managed": False,
        "http": False, "allow_http": False,
        "servers": 4, "fetched": None, "error": "",  # с отключённым, без служебной записи
        "quota": {"upload": 1, "download": 2, "total": 10}, "limited": True,
        "user_agent": "", "headers": {},
    }]
    assert state["sources"] == ["main", "manual"]
    by_name = {server["name"]: server for server in state["servers"]}
    assert by_name["NL-1"]["status"] == "member" and by_name["NL-1"]["selected"] is True
    assert by_name["NL-1"]["delay_ms"] == 80 and by_name["FI-1"]["status"] == "spare"
    assert by_name["<b>KZ</b>"]["status"] == "disabled" and not by_name["<b>KZ</b>"]["pending"]
    assert by_name["Осталось 5 ГБ"] == {
        "fingerprint": "eeee5555", "name": "Осталось 5 ГБ", "source": "main",
        "protocol": "vless", "status": "skipped", "skip": "filter", "priority": "medium",
        "capability": "dual", "core_pin": "auto",
    }
    assert [server["status"] for server in state["servers"]] == [
        "member", "member", "spare", "disabled", "skipped"]
    assert state["links"][0]["label"].startswith("trojan · ") and not state["links"][0]["managed"]
    assert state["capture"]["mode"] == "on" and state["lan"] == {
        "interface": "lan0", "gateway": "192.168.50.1"}
    assert state["power"] == {"can_on": False, "can_off": True, "why": ""}


def test_working_server_missing_from_the_list_is_still_shown(rig, user):
    engine.inventory_file(rig.paths).unlink()
    names = [server["name"] for server in user.state()["servers"]]
    assert names == ["NL-1", "DE-1", "FI-1"]


def test_devices_and_events_are_listed(rig, user):
    from xgw.net import dnsmasq

    leases = dnsmasq.leases_path(rig.paths)
    leases.parent.mkdir(parents=True, exist_ok=True)
    leases.write_text(
        "² aa:bb:cc:00:11:21 192.168.50.100 bad-time *\n"
        "1791600000 aa:bb:cc:00:11:22 192.168.50.101 phone *\n"
        "1791600000 aa:bb:cc:00:11:23 192.168.50.999 bad-ip *\n",
        encoding="utf-8",
    )
    before = leases.read_bytes()
    with actions.open_store(rig.paths) as store:
        store.add_event("apply", f"подписка {SUB_URL} применена")
    state = user.state()
    assert state["devices"] == [{"expires": 1791600000, "mac": "aa:bb:cc:00:11:22",
                                 "ip": "192.168.50.101", "name": "phone", "bypass": False,
                                 "managed": False, "route": "", "kernel": False,
                                 "route_down": False}]
    assert state["events"][0]["kind"] == "apply" and "S3CR3T" not in state["events"][0]["detail"]
    assert leases.read_bytes() == before


def test_state_uses_one_device_config_during_reload(rig, user, monkeypatch):
    rig.lease()
    rig.panel.cfg.managed.routes["192.168.50.101"] = "aaaa1111"
    reloaded, _ = config.load(rig.config_path)
    reloaded.network.lan_if = ""
    read_core = rig.panel._core

    def core_then_reload(now, *, cfg):
        snapshot = read_core(now, cfg=cfg)
        rig.panel.configure(reloaded, rig.daemon)
        return snapshot

    monkeypatch.setattr(rig.panel, "_core", core_then_reload)
    before = user.state()
    assert before["lan"]["interface"] == "lan0"
    (device,) = before["devices"]
    assert device["route"] == "aaaa1111"

    after = user.state()
    assert after["lan"]["interface"] == "" and after["devices"] == []


def test_state_keeps_database_events_when_snapshot_events_are_damaged(rig, user):
    with actions.open_store(rig.paths) as store:
        store.add_event("apply", "событие из базы")
    snapshot = {**_snapshot(), "events": {"kind": "broken snapshot events"}}
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"] and state["xray"]["ok"]
    assert [event["detail"] for event in state["events"]] == ["событие из базы"]
    assert rig.paths.status_file.read_bytes() == before


# --- устройства: пустить мимо VPN ----------------------------------------------------

PHONE = "aa:bb:cc:00:11:22"


def _bypass_set(rig) -> str:
    """Что загружено в набор bypass4 таблицы xgw."""
    return rig.kernel.table.split("set bypass4 {")[1].split("}")[0]


def test_device_goes_around_the_vpn_and_back(rig, user):
    rig.lease()
    assert user.act("power", {"on": True})["ok"]  # правила загружены, перехват включён
    rig.kernel.calls.clear()

    result = user.act("device", {"mac": PHONE, "bypass": True})
    assert result["ok"] and "«phone» идёт мимо VPN" in result["text"]
    assert result["notes"] and "не защищён VPN" in result["notes"][0]
    # Адрес закреплён арендой DHCP и записан в панельный файл, config.toml не тронут.
    assert rig.saved()["devices"] == [{"mac": PHONE, "ip": "192.168.50.101", "name": "phone"}]
    assert "bypass_hosts" not in rig.config_path.read_text(encoding="utf-8")
    assert "192.168.50.101" in _bypass_set(rig)
    conf = dnsmasq.conf_path(rig.paths).read_text(encoding="utf-8")
    assert f"dhcp-host={PHONE},192.168.50.101,phone" in conf
    assert rig.system_calls == [("systemctl", "restart", "xgw-dhcp.service")]
    assert ("nft", "-f", "-") in rig.kernel.calls  # правила загружены (одной транзакцией)

    row = user.state()["devices"][0]
    assert row["bypass"] is True and row["managed"] is True
    assert user.state()["capture"]["bypass"] == ["192.168.50.101"]
    assert next(e["kind"] for e in user.state()["events"]) == "panel"
    assert rig.daemon.poke.is_set()

    again = user.act("device", {"mac": PHONE, "bypass": True})
    assert again["ok"] and again["text"] == "Ничего не изменилось"
    assert len(rig.system_calls) == 1  # без изменений сеть не трогаем

    result = user.act("device", {"mac": PHONE, "bypass": False})
    assert result["ok"] and "снова идёт через VPN" in result["text"]
    assert rig.saved()["devices"] == []
    assert "192.168.50.101" not in _bypass_set(rig)
    assert "dhcp-host" not in dnsmasq.conf_path(rig.paths).read_text(encoding="utf-8")
    assert user.state()["devices"][0]["bypass"] is False


@pytest.mark.parametrize("mode", ["disabled", "removed"])
@pytest.mark.parametrize("during_request", [False, True])
def test_device_route_rejects_an_excluded_server(rig, user, monkeypatch, mode, during_request):
    rig.lease()
    fingerprint = "bbbb2222"
    payload = {"mac": PHONE, "server": fingerprint}
    set_route = managed.set_route
    written = []
    applied = []

    def exclude_server():
        assert managed.set_servers(rig.store_path, [fingerprint], mode)
        written.append(rig.store_path.read_bytes())

    def concurrent_write(path, mac, ip, name, server, *, record=None):
        exclude_server()
        return set_route(path, mac, ip, name, server, record=record)

    def apply(cfg, *_args, **_kwargs):
        applied.append(cfg.managed.routes)
        return [], []

    monkeypatch.setattr(actions, "apply_network", apply)
    with monkeypatch.context() as change:
        if during_request:
            change.setattr(managed, "set_route", concurrent_write)
        else:
            exclude_server()
        result = user.act("device/route", payload)

    assert not result["ok"] and result["text"] == managed.SERVER_NOT_ENABLED
    assert written == [rig.store_path.read_bytes()] and rig.saved()["routes"] == []
    assert not applied and not rig.daemon.poke.is_set()
    assert fingerprint in getattr(rig.panel.cfg.managed, mode)
    with actions.open_store(rig.paths) as store:
        assert not store.recent_events()

    assert managed.set_servers(rig.store_path, [fingerprint], "enabled")
    assert user.act("device/route", payload)["ok"] and rig.daemon.poke.is_set()
    assert applied == [{"192.168.50.101": fingerprint}]
    assert user.state()["devices"][0]["route"] == fingerprint


def test_russian_addresses_of_one_device_go_past_xray(rig, user):
    """Ф6 по устройству (пожелание заказчика из отчёта): адрес закрепляется арендой, правила
    загружаются сразу; машина — своим переключателем. При proxy_domains — отказ."""
    from test_geodat import write_geoip

    rig.paths.xray_dir.mkdir(parents=True, exist_ok=True)
    write_geoip(rig.paths.xray_dir / "geoip.dat", {"RU": [("5.8.0.0", 13)]})
    rig.lease()
    assert user.act("power", {"on": True})["ok"]
    result = user.act("device/direct", {"mac": PHONE, "on": True})
    assert result["ok"] and "«phone» российские адреса идут напрямую" in result["text"]
    assert rig.saved()["kernel_devices"] == [
        {"mac": PHONE, "ip": "192.168.50.101", "name": "phone"}]
    assert f"dhcp-host={PHONE},192.168.50.101,phone" in dnsmasq.conf_path(rig.paths).read_text(
        encoding="utf-8")
    assert "ip saddr @direct_lan4 ip daddr @direct4" in rig.kernel.table
    state = user.state()
    assert state["devices"][0]["kernel"] is True and state["kernel_direct"]["on"] is False
    assert user.act("device/direct", {"mac": PHONE, "on": False})["ok"]
    assert rig.saved()["kernel_devices"] == [] and "direct4" not in rig.kernel.table
    assert not user.act("device/direct", {"mac": PHONE})["ok"]

    rig.config_path.write_text(
        CONFIG + '[routing]\nproxy_domains = ["domain:example.ru"]\n', encoding="utf-8")
    rig.panel.configure(config.load(rig.config_path)[0], rig.daemon)
    result = user.act("device/direct", {"mac": PHONE, "on": True})
    assert not result["ok"] and "proxy_domains" in result["text"]
    assert user.state()["kernel_direct"]["reason"]


@pytest.mark.parametrize(("saved", "reason"), [
    (CONFIG.replace('lan_if = "lan0"', 'lan_if = "lan0"\nbypass_hosts = ["192.168.50.96/28"]'),
     managed.DEVICE_BYPASSES_VPN),
    (CONFIG + '[routing]\nproxy_domains = ["domain:example.org"]\n', "routing.proxy_domains"),
])
def test_device_kernel_direct_checks_saved_policy(rig, user, monkeypatch, saved, reason):
    rig.lease()
    rig.config_path.write_text(saved, encoding="utf-8")
    applied = []

    def apply(cfg, *_args, **_kwargs):
        applied.append(list(cfg.managed.kernel_devices))
        return [], []

    monkeypatch.setattr(actions, "apply_network", apply)
    request = {"mac": PHONE, "on": True}
    result = user.act("device/direct", request)
    assert not result["ok"] and reason in result["text"]
    assert not rig.store_path.exists() and not applied and not rig.daemon.poke.is_set()

    rig.config_path.write_text(CONFIG, encoding="utf-8")
    assert user.act("device/direct", request)["ok"] and rig.daemon.poke.is_set()
    assert applied == [["192.168.50.101"]]


def test_device_kernel_direct_refuses_concurrent_full_bypass(rig, user, monkeypatch):
    rig.lease()
    set_kernel_device = managed.set_kernel_device
    written = []
    applied = []

    def concurrent_write(path, mac, ip, name, *, on, record=None):
        assert managed.set_device(path, mac, ip, name, bypass=True)
        written.append(path.read_bytes())
        return set_kernel_device(path, mac, ip, name, on=on, record=record)

    def apply(cfg, *_args, **_kwargs):
        applied.append(list(cfg.managed.kernel_devices))
        return [], []

    monkeypatch.setattr(actions, "apply_network", apply)
    request = {"mac": PHONE, "on": True}
    with monkeypatch.context() as change:
        change.setattr(managed, "set_kernel_device", concurrent_write)
        result = user.act("device/direct", request)

    assert not result["ok"] and result["text"] == managed.DEVICE_BYPASSES_VPN
    assert written == [rig.store_path.read_bytes()]
    assert not applied and not rig.daemon.poke.is_set()
    with actions.open_store(rig.paths) as store:
        assert not store.recent_events()

    assert managed.set_device(rig.store_path, PHONE, "", bypass=False)
    assert user.act("device/direct", request)["ok"] and rig.daemon.poke.is_set()
    assert applied == [["192.168.50.101"]]


def test_bypassed_device_stays_in_the_list_when_it_is_offline(rig, user):
    rig.lease()
    user.act("device", {"mac": PHONE, "bypass": True})
    dnsmasq.leases_path(rig.paths).write_text("", encoding="utf-8")  # аренда истекла
    (row,) = user.state()["devices"]
    assert row["mac"] == PHONE and row["offline"] is True
    assert row["bypass"] is True and row["managed"] is True and row["ip"] == "192.168.50.101"
    assert user.act("device", {"mac": PHONE, "bypass": False})["ok"]  # вернуть можно и так
    assert user.state()["devices"] == []


def test_network_failure_rolls_the_device_back(rig, user):
    rig.lease()
    rig.dnsmasq_fails = True
    result = user.act("device", {"mac": PHONE, "bypass": True})
    assert not result["ok"] and "прежние настройки возвращены" in result["text"]
    assert "dnsmasq не перезапущен" in result["text"]
    assert rig.saved()["devices"] == []  # запись откатилась
    conf = dnsmasq.conf_path(rig.paths)  # файла не было — и после отката нет (п. 347, A-08)
    assert not conf.exists() or "dhcp-host" not in conf.read_text(encoding="utf-8")
    assert "192.168.50.101" not in _bypass_set(rig)
    assert user.state()["devices"][0]["bypass"] is False

    rig.dnsmasq_fails = False
    rig.kernel.refuse = "nft -f"  # ядро не принимает правила
    result = user.act("device", {"mac": PHONE, "bypass": True})
    assert not result["ok"] and "правила сети не обновлены" in result["text"]
    assert rig.saved()["devices"] == []


@pytest.mark.parametrize(("action", "options", "field"), [
    ("device", {"bypass": True}, "devices"),
    ("device/route", {"server": "bbbb2222"}, "routes"),
    ("device/direct", {"on": True}, "kernel_devices"),
])
def test_device_network_rollback_preserves_other_devices(
    rig, user, monkeypatch, action, options, field,
):
    rig.lease()
    applied = []

    def apply(cfg, *_args, **_kwargs):
        applied.append(cfg)
        if len(applied) == 1:
            assert rig.saved()[field][0]["mac"] == PHONE
            assert managed.set_device(
                rig.store_path, "aa:bb:cc:00:11:33", "192.168.50.103", "tv", bypass=True,
            )
            assert managed.set_route(
                rig.store_path, "aa:bb:cc:00:11:44", "192.168.50.104", "pc", "aaaa1111",
            )
            assert managed.set_kernel_device(
                rig.store_path, "aa:bb:cc:00:11:55", "192.168.50.105", "tablet", on=True,
            )
            return [], ["тестовый отказ сети"]
        return [], []

    monkeypatch.setattr(actions, "apply_network", apply)
    result = user.act(action, {"mac": PHONE, **options})
    assert not result["ok"] and "прежние настройки возвращены" in result["text"]
    assert len(applied) == 2 and not rig.daemon.poke.is_set()
    assert [row["mac"] for row in rig.saved()["devices"]] == ["aa:bb:cc:00:11:33"]
    assert [row["mac"] for row in rig.saved()["routes"]] == ["aa:bb:cc:00:11:44"]
    assert [row["mac"] for row in rig.saved()["kernel_devices"]] == ["aa:bb:cc:00:11:55"]
    assert applied[1].managed.devices == ["aa:bb:cc:00:11:33"]
    assert applied[1].managed.routes == {"192.168.50.104": "aaaa1111"}
    assert applied[1].managed.kernel_devices == ["192.168.50.105"]
    with actions.open_store(rig.paths) as store:
        assert not store.recent_events()


def test_device_network_rollback_preserves_a_newer_route_for_the_same_device(
    rig, user, monkeypatch,
):
    rig.lease()
    ip = "192.168.50.101"
    assert managed.set_route(rig.store_path, PHONE, ip, "phone", "aaaa1111")
    applied = []

    def apply(cfg, *_args, **_kwargs):
        applied.append(cfg.managed.routes)
        if len(applied) == 1:
            assert managed.set_route(rig.store_path, PHONE, ip, "phone", "cccc3333")
            return [], ["тестовый отказ сети"]
        return [], []

    monkeypatch.setattr(actions, "apply_network", apply)
    result = user.act("device/route", {"mac": PHONE, "server": "bbbb2222"})
    assert not result["ok"] and "сохранены настройки из параллельной правки" in result["text"]
    assert applied == [{ip: "bbbb2222"}, {ip: "cccc3333"}]
    assert rig.saved()["routes"] == [
        {"mac": PHONE, "ip": ip, "name": "phone", "server": "cccc3333"},
    ]
    assert user.state()["devices"][0]["route"] == "cccc3333"


@pytest.mark.parametrize(("recovery_failure", "reason"), [
    ("network", "отказ повторного применения"),
    ("io", "ошибка записи при восстановлении"),
    ("config", "не удалось прочитать настройки"),
])
def test_device_network_recovery_reports_second_failure(
    rig, user, monkeypatch, recovery_failure, reason,
):
    rig.lease()
    applied = []

    def apply(cfg, *_args, **_kwargs):
        applied.append(list(cfg.managed.devices))
        if len(applied) == 1:
            if recovery_failure == "config":
                rig.config_path.write_text("[broken\n", encoding="utf-8")
            return [], ["первичный отказ"]
        if recovery_failure == "io":
            raise OSError("ошибка записи при восстановлении")
        return [], ["отказ повторного применения"]

    monkeypatch.setattr(actions, "apply_network", apply)
    result = user.act("device", {"mac": PHONE, "bypass": True})

    assert not result["ok"] and "первичный отказ" in result["text"]
    assert "прежние настройки возвращены" in result["text"]
    assert "Повторное применение не удалось" in result["text"] and reason in result["text"]
    assert applied == ([[PHONE]] if recovery_failure == "config" else [[PHONE], []])
    assert rig.saved()["devices"] == [] and not rig.daemon.poke.is_set()
    with actions.open_store(rig.paths) as store:
        assert not store.recent_events()


def test_device_network_recovery_rolls_back_after_initial_io_error(rig, user, monkeypatch):
    rig.lease()
    applied = []

    def apply(cfg, *_args, **_kwargs):
        applied.append(list(cfg.managed.devices))
        if len(applied) == 1:
            raise OSError("сбой записи DHCP")
        return [], []

    monkeypatch.setattr(actions, "apply_network", apply)
    result = user.act("device", {"mac": PHONE, "bypass": True})
    assert not result["ok"] and "сбой записи DHCP" in result["text"]
    assert "прежние настройки возвращены" in result["text"]
    assert "Повторное применение не удалось" not in result["text"]
    assert applied == [[PHONE], []] and rig.saved()["devices"] == []


def test_device_network_recovery_reports_failed_settings_rollback(rig, user, monkeypatch):
    rig.lease()
    applied = []

    def apply(cfg, *_args, **_kwargs):
        applied.append(list(cfg.managed.devices))
        return [], ["первичный отказ"]

    def revert(*_args):
        raise OSError("сбой записи отката")

    monkeypatch.setattr(actions, "apply_network", apply)
    monkeypatch.setattr(managed, "rollback_device", revert)
    result = user.act("device", {"mac": PHONE, "bypass": True})

    assert not result["ok"] and "первичный отказ" in result["text"]
    assert "Откат сохранённых настроек не выполнен" in result["text"]
    assert "сбой записи отката" in result["text"]
    assert applied == [[PHONE]] and rig.saved()["devices"][0]["mac"] == PHONE
    assert not rig.daemon.poke.is_set()


def test_gateway_direct_checks_saved_proxy_domains(rig, user, monkeypatch):
    rig.config_path.write_text(
        CONFIG + '[routing]\nproxy_domains = ["domain:example.org"]\n', encoding="utf-8",
    )
    applied = []

    def apply(cfg, *_args, **_kwargs):
        applied.append(cfg.routing.kernel_direct)
        return [], []

    monkeypatch.setattr(actions, "apply_network", apply)
    result = user.act("direct", {"on": True})
    assert not result["ok"] and "routing.proxy_domains" in result["text"]
    assert not rig.store_path.exists() and not applied and not rig.daemon.poke.is_set()

    rig.config_path.write_text(CONFIG, encoding="utf-8")
    assert user.act("direct", {"on": True})["ok"] and rig.daemon.poke.is_set()
    assert rig.saved()["kernel_direct"] is True and applied == [True]

    rig.daemon.poke.clear()
    rig.panel.stop()
    cfg, _warnings = config.load(rig.config_path)
    rig.panel.configure(cfg, rig.daemon)
    rig.panel.start()
    user.port = rig.panel.port
    result = user.act("direct", {"on": True})
    assert result == {"ok": True, "text": "Ничего не изменилось", "notes": []}
    assert applied == [True] and not rig.daemon.poke.is_set()


@pytest.mark.parametrize("concurrent", ["none", "before", "during"])
def test_gateway_direct_rolls_back_only_its_own_write(rig, user, monkeypatch, concurrent):
    applied = []
    set_direct = managed.set_kernel_direct

    def write_after_external_edit(path, value, *, record_previous=None):
        assert set_direct(path, False)
        return set_direct(path, value, record_previous=record_previous)

    def apply(cfg, *_args, **_kwargs):
        applied.append(cfg.routing.kernel_direct)
        if len(applied) == 1:
            if concurrent == "during":
                assert set_direct(rig.store_path, False)
            return [], ["тестовый отказ сети"]
        return [], []

    if concurrent == "before":
        monkeypatch.setattr(managed, "set_kernel_direct", write_after_external_edit)
    monkeypatch.setattr(actions, "apply_network", apply)
    result = user.act("direct", {"on": True})

    expected = (
        "сохранены настройки из параллельной правки" if concurrent == "during"
        else "прежние настройки возвращены"
    )
    assert not result["ok"] and expected in result["text"]
    assert rig.saved()["kernel_direct"] is (None if concurrent == "none" else False)
    assert applied == [True, False] and not rig.daemon.poke.is_set()
    assert user.state()["kernel_direct"]["on"] is False
    with actions.open_store(rig.paths) as store:
        assert not store.recent_events()


def test_device_requests_are_checked(rig, user):
    rig.lease()
    for body in ({}, {"mac": PHONE}, {"mac": "не mac", "bypass": True},
                 {"mac": PHONE, "bypass": "yes"}, {"mac": 5, "bypass": True}):
        assert not user.act("device", body)["ok"]
    result = user.act("device", {"mac": "aa:bb:cc:99:99:99", "bypass": True})
    assert "в сети нет" in result["text"]
    assert not rig.store_path.exists() and rig.system_calls == []

    rig.root_problem = "нужны права root: sudo xgw …"
    result = user.act("device", {"mac": PHONE, "bypass": True})
    assert not result["ok"] and "root" in result["text"] and not rig.store_path.exists()
    rig.root_problem = None

    # Адрес вне сети шлюза или сам шлюз закрепить нельзя.
    for ip in ("10.9.9.9", "192.168.50.1"):
        rig.lease(ip=ip)
        result = user.act("device", {"mac": PHONE, "bypass": True})
        assert not result["ok"] and "вне сети шлюза" in result["text"], ip
    assert not rig.store_path.exists()


@pytest.mark.parametrize("address_rule", ["192.168.50.7", "192.168.50.0/28"])
def test_device_set_in_config_toml_is_not_changed_by_the_panel(rig, user, address_rule):
    rig.config_path.write_text(
        CONFIG.replace(
            'lan_if = "lan0"', f'lan_if = "lan0"\nbypass_hosts = ["{PHONE}", "{address_rule}"]'
        ),
        encoding="utf-8",
    )
    rig.panel._wake()
    rig.lease()
    other = "aa:bb:cc:00:11:77"
    with dnsmasq.leases_path(rig.paths).open("a", encoding="utf-8") as leases:
        leases.write(f"1791600000 {other} 192.168.50.7 tv *\n")
    tv, phone = user.state()["devices"]  # по возрастанию адреса
    assert (tv["bypass"], tv["managed"]) == (True, False)  # мимо VPN по адресу, из config.toml
    # MAC без статической аренды адреса не даёт, пока устройство не закреплено: через VPN.
    assert (phone["bypass"], phone["managed"]) == (False, False)

    for mac in (PHONE, other):
        result = user.act("device", {"mac": mac, "bypass": False})
        assert not result["ok"] and "network.bypass_hosts" in result["text"]
        result = user.act("device", {"mac": mac, "bypass": True})
        assert result["ok"] and result["text"].endswith("config.toml")
    result = user.act("device/route", {"mac": other, "server": "bbbb2222"})
    assert not result["ok"] and "идёт мимо VPN" in result["text"]
    assert not rig.store_path.exists() and rig.system_calls == []


@pytest.mark.parametrize("bypass", [False, True])
def test_device_bypass_change_reads_saved_state(rig, user, monkeypatch, bypass):
    rig.lease()
    applied = []

    def apply(cfg, *_args, **_kwargs):
        applied.append(list(cfg.managed.devices))
        return [], []

    monkeypatch.setattr(actions, "apply_network", apply)
    if bypass:
        assert user.act("device", {"mac": PHONE, "bypass": True})["ok"]
        applied.clear()
    assert managed.set_device(rig.store_path, PHONE, "192.168.50.101", "phone", bypass=not bypass)
    assert (PHONE in rig.panel.cfg.managed.devices) is bypass
    rig.daemon.poke.clear()

    result = user.act("device", {"mac": PHONE, "bypass": bypass})
    assert result["ok"] and rig.daemon.poke.is_set()
    assert applied == [[PHONE] if bypass else []]
    assert user.state()["devices"][0]["bypass"] is bypass

    rig.daemon.poke.clear()
    rig.panel.stop()
    cfg, _warnings = config.load(rig.config_path)
    rig.panel.configure(cfg, rig.daemon)
    rig.panel.start()
    user.port = rig.panel.port
    result = user.act("device", {"mac": PHONE, "bypass": bypass})
    assert result == {"ok": True, "text": "Ничего не изменилось", "notes": []}
    assert len(applied) == 1 and not rig.daemon.poke.is_set()


# --- кнопка включения ----------------------------------------------------------------


def test_power_button_does_what_enable_and_disable_do(rig, user):
    assert user.act("power", {"on": False})["ok"]
    assert "tproxy" not in rig.kernel.table and "masquerade" in rig.kernel.table
    state = user.state()
    assert state["capture"]["mode"] == "off"
    assert state["power"] == {"can_on": True, "can_off": False, "why": ""}

    result = user.act("power", {"on": True})
    assert result["ok"] and "перехват включён: сеть lan0 и эта машина" in result["text"]
    assert "tproxy to 127.0.0.1:12345" in rig.kernel.table
    assert user.state()["capture"]["mode"] == "on"
    assert [event["kind"] for event in user.state()["events"]][:2] == ["capture", "capture"]


def test_power_on_is_refused_while_xray_is_down(rig, user):
    user.act("power", {"on": False})
    rig.xray_up = False
    calls = len(rig.kernel.calls)
    result = user.act("power", {"on": True})
    assert not result["ok"] and "Xray не отвечает" in result["text"]
    assert len(rig.kernel.calls) == calls and user.state()["capture"]["mode"] == "off"


@pytest.mark.parametrize(("saved", "reason"), [
    ("capture_off", "нечего перехватывать"),
    ("broken_config", "не удалось прочитать настройки"),
    ("broken_panel", "не удалось прочитать настройки"),
])
def test_power_on_uses_saved_capture_settings(rig, user, saved, reason):
    assert user.act("power", {"on": False})["ok"]
    calls = list(rig.kernel.calls)
    capture = rig.panel._capture()
    before = capture.state_file.read_bytes()
    with actions.open_store(rig.paths) as store:
        events = store.recent_events()

    if saved == "capture_off":
        rig.config_path.write_text(
            CONFIG + "[capture]\nlocal = false\nlan = false\n", encoding="utf-8",
        )
    elif saved == "broken_config":
        rig.config_path.write_text("[broken\n", encoding="utf-8")
    else:
        rig.store_path.write_bytes(b"{")

    result = user.act("power", {"on": True})
    assert not result["ok"] and reason in result["text"]
    assert rig.kernel.calls == calls and capture.state_file.read_bytes() == before
    with actions.open_store(rig.paths) as store:
        assert store.recent_events() == events

    rig.config_path.write_text(CONFIG, encoding="utf-8")
    if saved == "broken_panel":
        rig.store_path.write_bytes(b"{}")
    assert user.act("power", {"on": True})["ok"]
    assert user.state()["capture"]["mode"] == "on"


def test_power_off_remains_available_with_unreadable_saved_config(rig, user):
    assert user.act("power", {"on": True})["ok"]
    assert "tproxy" in rig.kernel.table
    rig.config_path.write_text("[broken\n", encoding="utf-8")

    result = user.act("power", {"on": False})
    assert result["ok"] and "перехват снят" in result["text"]
    assert "tproxy" not in rig.kernel.table and not rig.panel._capture().wanted()


def test_power_needs_root_and_servers(rig, user):
    rig.root_problem = "нужны права root: sudo xgw …"
    assert user.state()["power"]["why"] == rig.root_problem
    assert not user.act("power", {"on": False})["ok"] and rig.kernel.calls == []
    rig.root_problem = None
    user.act("power", {"on": False})
    status.write_status(rig.paths, {**_snapshot(), "members": [], "spares": []})
    power = user.state()["power"]
    assert power["can_on"] is False and "добавьте подписку" in power["why"]
    assert not user.act("power", {"on": "yes"})["ok"]


def test_first_run_panel_login_works_without_subscriptions_or_running_xray(rig):
    rig.config_path.write_text('[network]\nlan_if = "lan0"\n', encoding="utf-8")
    cfg, _warnings = config.load(rig.config_path)
    rig.panel.configure(cfg, rig.daemon)
    rig.xray_up = False
    status.write_status(rig.paths, {**_snapshot(), "members": [], "spares": [],
                                    "xray": {"ok": False}, "capture": {"loaded": False}})
    first = Client(rig.panel.port, rig.paths)
    assert first.request("GET", "/api/state")[0].status == 401
    first.login()
    response, page = first.request("GET", "/")
    assert response.status == 200 and 'id="first-source"' in page and 'id="add-text"' in page
    state = first.state()
    assert not state["xray"]["ok"]
    assert not state["subscriptions"] and not state["links"] and not state["members"]
    assert first.request("GET", "/zapret2")[0].status == 200
    assert rig.kernel.calls == [] and rig.system_calls == []


# --- подписки и ссылки ---------------------------------------------------------------


def test_subscription_is_added_shown_at_once_and_removed(rig, user):
    url = "https://new.example.org/sub/ANOTHER-S3CR3T"
    result = user.act("add", {"text": f"  {url}\n"})
    assert result == {"ok": True, "notes": [],
                      "text": "Подписка «new.example.org» добавлена — получаю серверы…"}
    assert rig.saved()["subscriptions"] == [
        {"name": "new.example.org", "url": url, "user_agent": "", "headers": {},
         "refresh_minutes": 60, "allow_http": False}]
    assert rig.store_path.stat().st_mode & 0o777 == 0o600
    assert rig.daemon.poke.is_set()  # демон перечитает настройки сразу
    added = user.state()["subscriptions"][1]
    assert added["name"] == "new.example.org" and added["managed"] and added["fetched"] is None
    cfg, warnings = config.load(rig.config_path)
    assert [sub.url for sub in cfg.subscriptions] == [SUB_URL, url] and warnings == []
    assert cfg.managed.subscriptions == ["new.example.org"]

    assert not user.act("add", {"text": url})["ok"]  # вторая такая же
    SubscriptionCache(rig.paths.cache_dir).save("new.example.org", b"cached body")
    assert user.act("subscription/remove", {"name": "new.example.org"})["ok"]
    assert rig.saved()["subscriptions"] == []
    assert SubscriptionCache(rig.paths.cache_dir).load("new.example.org") is None
    assert not user.act("subscription/remove", {"name": "нет такой"})["ok"]


@pytest.mark.parametrize("hidden", [False, True])
def test_subscription_add_respects_new_config_names_before_the_daemon_reloads(
    rig, user, monkeypatch, hidden,
):
    name = "fresh.example.org"
    original_config = CONFIG + f'\n[[subscriptions]]\nname = "{name}"\nurl = "https://example.org/base"\n'
    rig.config_path.write_text(original_config, encoding="utf-8")
    if hidden:
        assert managed.hide_subscription(rig.store_path, name, True)
    before = rig.store_path.read_bytes() if rig.store_path.exists() else None
    events = []
    monkeypatch.setattr(rig.panel, "_event", events.append)
    assert name not in {sub.name for sub in rig.panel.cfg.subscriptions}

    url = f"https://{name}/new"
    duplicate = user.act("add", {"text": url, "name": name})
    assert not duplicate["ok"] and "уже есть" in duplicate["text"]
    assert (rig.store_path.read_bytes() if rig.store_path.exists() else None) == before
    assert not events and not rig.daemon.poke.is_set()

    assert user.act("add", {"text": url})["ok"]
    assert [sub["name"] for sub in rig.saved()["subscriptions"]] == [f"{name}-2"]
    assert events == [f"подписка «{name}-2» добавлена из панели"] and rig.daemon.poke.is_set()
    assert rig.config_path.read_text(encoding="utf-8") == original_config


def test_server_link_add_skips_a_link_recently_added_to_config(rig, user, monkeypatch):
    manual = json.dumps([links.TROJAN, links.VMESS])
    original_config = CONFIG.replace(f'links = ["{links.TROJAN}"]', f"links = {manual}")
    rig.config_path.write_text(original_config, encoding="utf-8")
    events = []
    monkeypatch.setattr(rig.panel, "_event", events.append)
    assert links.VMESS not in rig.panel.cfg.manual.links

    duplicate = user.act("add", {"text": links.VMESS})
    assert not duplicate["ok"] and "уже добавлены" in duplicate["text"]
    assert not rig.store_path.exists() and not events and not rig.daemon.poke.is_set()

    result = user.act("add", {"text": f"{links.VMESS}\n{links.VLESS_REALITY}"})
    assert result["ok"] and result["text"] == "Добавлено серверов: 1"
    assert rig.saved()["links"] == [links.VLESS_REALITY]
    assert rig.config_path.read_text(encoding="utf-8") == original_config


@pytest.mark.parametrize("text", ["https://example.org/sub", links.VMESS])
def test_add_rejects_unreadable_config_without_writing_settings(rig, user, text):
    rig.config_path.write_text("[broken\n", encoding="utf-8")
    result = user.act("add", {"text": text})
    assert not result["ok"] and "не удалось прочитать настройки" in result["text"]
    assert not rig.store_path.exists() and not rig.daemon.poke.is_set()


def test_subscription_remove_reads_an_addition_from_another_writer(rig, user, monkeypatch):
    cache = SubscriptionCache(rig.paths.cache_dir)
    cache.save("external", b"cached body")
    events = []
    monkeypatch.setattr(rig.panel, "_event", events.append)
    assert managed.add_subscription(
        rig.store_path, "https://example.org/sub", "external", taken={"main"},
    ) == "external"
    assert "external" not in rig.panel.cfg.managed.subscriptions

    assert user.act("subscription/remove", {"name": "external"})["ok"]
    assert rig.saved()["subscriptions"] == [] and cache.load("external") is None
    assert events == ["подписка «external» убрана из панели"] and rig.daemon.poke.is_set()


@pytest.mark.parametrize("from_panel", [False, True])
@pytest.mark.parametrize("during_request", [False, True])
def test_subscription_remove_has_no_side_effects_when_another_writer_removed_it(
    rig, user, monkeypatch, from_panel, during_request,
):
    sub = "external" if from_panel else "main"
    if from_panel:
        assert user.act("add", {"text": "https://example.org/sub", "name": sub})["ok"]
        method, args = "remove_subscription", (rig.store_path, sub)
    else:
        method, args = "hide_subscription", (rig.store_path, sub, True)
    cache = SubscriptionCache(rig.paths.cache_dir)
    cache.save(sub, b"cached body")
    cached = cache.load(sub)
    original_config = rig.config_path.read_bytes()
    rig.daemon.poke.clear()
    events, stored = [], []
    monkeypatch.setattr(rig.panel, "_event", events.append)
    remove = getattr(managed, method)

    def remove_elsewhere():
        assert remove(*args)
        stored.append(rig.store_path.read_bytes())

    if during_request:
        def concurrent_remove(*request_args):
            remove_elsewhere()
            return remove(*request_args)

        monkeypatch.setattr(managed, method, concurrent_remove)
    else:
        remove_elsewhere()

    result = user.act("subscription/remove", {"name": sub})
    assert not result["ok"] and "такой подписки нет" in result["text"]
    state = user.state()
    assert sub not in [item["name"] for item in state["subscriptions"]]
    assert [item["name"] for item in state["hidden_subscriptions"]] == ([] if from_panel else [sub])
    assert not events and not rig.daemon.poke.is_set()
    assert stored == [rig.store_path.read_bytes()]
    assert rig.config_path.read_bytes() == original_config and cache.load(sub) == cached


def test_http_subscription_consent_is_explicit_and_keeps_saved_set(rig, user):
    url = "http://new.example.org/path?token=PRIVATE_TOKEN"
    refused = user.act("add", {"text": url})
    assert not refused["ok"] and "требуется HTTPS" in refused["text"]
    assert "PRIVATE_TOKEN" not in refused["text"]
    assert not user.act("add", {"text": url, "allow_http": "false"})["ok"]
    assert not rig.store_path.exists()

    # Старые записи не получают разрешение автоматически, включая строковое "true".
    rig.store_path.write_text(json.dumps({"subscriptions": [
        {"name": "legacy", "url": url, "allow_http": "true"},
    ]}), encoding="utf-8")
    cache = SubscriptionCache(rig.paths.cache_dir)
    cache.save("legacy", b"existing set")
    rig.panel._wake()
    old = next(sub for sub in user.state()["subscriptions"] if sub["name"] == "legacy")
    assert old["http"] and old["allow_http"] is False
    assert "PRIVATE_TOKEN" not in json.dumps(old)
    assert not user.act("subscription/edit", {"name": "legacy", "allow_http": 1})["ok"]
    for consent in (True, False):
        assert user.act("subscription/edit", {"name": "legacy", "allow_http": consent})["ok"]
        saved = rig.saved()["subscriptions"][0]
        assert saved["allow_http"] is consent and saved["url"] == url
        assert cache.load("legacy").body == b"existing set"

    assert user.act("add", {
        "text": "http://another.example.org/source", "allow_http": True,
    })["ok"]
    assert rig.saved()["subscriptions"][1]["allow_http"] is True


def test_config_subscription_is_removed_without_rewriting_and_restored(rig, user):
    """П. 337: подписку из config.toml можно убрать — config.toml цел, отметка в panel.json."""
    before = rig.config_path.read_bytes()
    SubscriptionCache(rig.paths.cache_dir).save("main", b"cached body")
    result = user.act("subscription/remove", {"name": "main"})
    assert SubscriptionCache(rig.paths.cache_dir).load("main") is not None  # для возврата
    assert result["ok"] and "config.toml сохранена" in result["text"]
    assert rig.config_path.read_bytes() == before
    assert rig.saved()["hidden_subscriptions"] == ["main"]
    cfg, warnings = config.load(rig.config_path)
    assert cfg.subscriptions == [] and list(cfg.managed.hidden) == ["main"] and warnings == []
    state = user.state()
    assert state["subscriptions"] == []
    assert [item["name"] for item in state["hidden_subscriptions"]] == ["main"]
    assert "S3CR3T" not in json.dumps(state["hidden_subscriptions"])  # адрес под маской
    # Имя остаётся занятым: другую подписку с таким именем панель не добавит.
    assert not user.act("add", {"text": "https://other.example.org/x", "name": "main"})["ok"]
    assert not user.act("subscription/edit", {"name": "main", "user_agent": "x"})["ok"]
    assert user.act("subscription/restore", {"name": "main"})["ok"]
    assert rig.saved()["hidden_subscriptions"] == []
    assert [sub.url for sub in config.load(rig.config_path)[0].subscriptions] == [SUB_URL]
    assert user.state()["hidden_subscriptions"] == []
    assert not user.act("subscription/restore", {"name": "main"})["ok"]


def test_subscription_restore_reads_a_hide_from_another_writer(rig, user, monkeypatch):
    cache = SubscriptionCache(rig.paths.cache_dir)
    cache.save("main", b"cached body")
    cached = cache.load("main")
    original_config = rig.config_path.read_bytes()
    events = []
    monkeypatch.setattr(rig.panel, "_event", events.append)
    assert managed.hide_subscription(rig.store_path, "main", True)
    assert "main" not in rig.panel.cfg.managed.hidden

    assert user.act("subscription/restore", {"name": "main"})["ok"]
    assert rig.saved()["hidden_subscriptions"] == []
    assert [sub["name"] for sub in user.state()["subscriptions"]] == ["main"]
    assert events == ["подписка «main» возвращена из панели"] and rig.daemon.poke.is_set()
    assert rig.config_path.read_bytes() == original_config and cache.load("main") == cached


@pytest.mark.parametrize("during_request", [False, True])
def test_subscription_restore_has_no_side_effects_when_another_writer_restored_it(
    rig, user, monkeypatch, during_request,
):
    cache = SubscriptionCache(rig.paths.cache_dir)
    cache.save("main", b"cached body")
    cached = cache.load("main")
    original_config = rig.config_path.read_bytes()
    assert user.act("subscription/remove", {"name": "main"})["ok"]
    rig.daemon.poke.clear()
    events, stored = [], []
    monkeypatch.setattr(rig.panel, "_event", events.append)
    hide_subscription = managed.hide_subscription

    def restore_elsewhere():
        assert hide_subscription(rig.store_path, "main", False)
        stored.append(rig.store_path.read_bytes())

    if during_request:
        def concurrent_restore(path, name, hidden):
            restore_elsewhere()
            return hide_subscription(path, name, hidden)

        monkeypatch.setattr(managed, "hide_subscription", concurrent_restore)
    else:
        restore_elsewhere()

    result = user.act("subscription/restore", {"name": "main"})
    assert not result["ok"] and "такой убранной подписки нет" in result["text"]
    state = user.state()
    assert state["hidden_subscriptions"] == []
    assert [sub["name"] for sub in state["subscriptions"]] == ["main"]
    assert not events and not rig.daemon.poke.is_set()
    assert stored == [rig.store_path.read_bytes()]
    assert rig.config_path.read_bytes() == original_config and cache.load("main") == cached


def test_subscription_restore_keeps_the_hidden_marker_if_settings_are_unreadable(rig, user):
    assert user.act("subscription/remove", {"name": "main"})["ok"]
    stored = rig.store_path.read_bytes()
    rig.config_path.write_text("[broken\n", encoding="utf-8")
    rig.daemon.poke.clear()

    result = user.act("subscription/restore", {"name": "main"})
    assert not result["ok"] and "не удалось прочитать настройки" in result["text"]
    assert rig.store_path.read_bytes() == stored
    assert "main" in rig.panel.cfg.managed.hidden and not rig.daemon.poke.is_set()


def test_happ_preset_keeps_one_gateway_id_and_other_headers(rig, user):
    etc = rig.paths.root / "etc"
    etc.mkdir(parents=True, exist_ok=True)
    (etc / "machine-id").write_text("abc123def456" + chr(10), encoding="ascii")
    (etc / "os-release").write_text('NAME="Ubuntu"' + chr(10) + 'VERSION_ID="24.04"' + chr(10),
                                    encoding="utf-8")
    assert user.act("add", {"text": "https://new.example.org/sub/S3", "preset": "happ"})["ok"]
    saved = rig.saved()["subscriptions"][0]
    hwid = saved["headers"]["x-hwid"]
    assert saved["user_agent"].startswith("Happ/") and len(hwid) == 16
    assert "abc123def456" not in hwid  # machine-id наружу не уходит
    assert saved["headers"]["x-device-os"] == "Linux" and saved["headers"]["x-ver-os"] == "24.04"
    assert user.act("subscription/edit", {
        "name": "new.example.org", "user_agent": "другой",
        "headers": {"X-HWID": "чужой", "Authorization": "свой"}, "preset": "happ",
    })["ok"]
    again = rig.saved()["subscriptions"][0]
    assert again["user_agent"].startswith("Happ/") and again["headers"]["x-hwid"] == hwid
    assert "X-HWID" not in again["headers"] and again["headers"]["Authorization"] == "свой"


def test_happ_preset_without_machine_id_adds_nothing(rig, user):
    (rig.paths.root / "etc" / "machine-id").unlink(missing_ok=True)
    result = user.act("add", {"text": "https://new.example.org/sub/S3", "preset": "happ"})
    assert not result["ok"] and "machine-id" in result["text"]
    assert not rig.store_path.exists()


def test_subscription_user_agent_and_headers_are_editable(rig, user):
    url = "https://new.example.org/sub/ANOTHER-S3CR3T"
    user.act("add", {"text": url})
    cache = SubscriptionCache(rig.paths.cache_dir)
    cache.save("new.example.org", b"old cached body")
    result = user.act("subscription/edit", {
        "name": "new.example.org",
        "user_agent": "Happ/1.0",
        "headers": {"X-Custom": "value"},
    })
    assert result["ok"] and "изменена" in result["text"]
    assert rig.saved()["subscriptions"][0]["user_agent"] == "Happ/1.0"
    assert rig.saved()["subscriptions"][0]["headers"] == {"X-Custom": "value"}
    assert cache.load("new.example.org") is None
    added = user.state()["subscriptions"][1]
    assert added["user_agent"] == "Happ/1.0"
    assert added["headers"] == {"X-Custom": "value"}
    result = user.act("subscription/edit", {"name": "main", "user_agent": "x"})
    assert not result["ok"] and "config.toml" in result["text"]


def test_subscription_edit_keeps_cache_for_unchanged_effective_settings(rig, user, monkeypatch):
    sub = "fixture"
    assert user.act("add", {
        "text": "https://example.org/sub", "name": sub,
        "user_agent": "Fixture/1.0", "headers": {"X-Fixture": "value"},
    })["ok"]
    cache = SubscriptionCache(rig.paths.cache_dir)
    cache.save(sub, b"cached body")
    cached = cache.load(sub)
    before = rig.store_path.read_bytes(), rig.store_path.stat().st_ino
    rig.daemon.poke.clear()
    events = []
    monkeypatch.setattr(rig.panel, "_event", events.append)

    result = user.act("subscription/edit", {
        "name": sub, "user_agent": " Fixture/1.0 ", "headers": {" X-Fixture ": " value "},
        "allow_http": True,
    })
    assert result["ok"] and "не изменились" in result["text"]
    assert (rig.store_path.read_bytes(), rig.store_path.stat().st_ino) == before
    assert cache.load(sub) == cached and not events and not rig.daemon.poke.is_set()


def test_subscription_edit_detects_an_equivalent_concurrent_write(rig, user, monkeypatch):
    sub = "fixture"
    assert user.act("add", {"text": "https://example.org/sub", "name": sub})["ok"]
    edit = managed.edit_subscription
    cache = SubscriptionCache(rig.paths.cache_dir)
    rig.daemon.poke.clear()
    written, events = [], []
    monkeypatch.setattr(rig.panel, "_event", events.append)

    def concurrent_edit(path, name, **values):
        assert edit(path, name, **values) is managed.SubscriptionEdit.HEADERS_CHANGED
        cache.save(name, b"cached for new headers")
        written.append((path.read_bytes(), path.stat().st_ino))
        return edit(path, name, **values)

    monkeypatch.setattr(managed, "edit_subscription", concurrent_edit)
    result = user.act("subscription/edit", {"name": sub, "user_agent": "Fixture/2.0"})
    assert result["ok"] and "не изменились" in result["text"]
    saved = next(item for item in user.state()["subscriptions"] if item["name"] == sub)
    assert saved["user_agent"] == "Fixture/2.0"
    assert written == [(rig.store_path.read_bytes(), rig.store_path.stat().st_ino)]
    assert cache.load(sub).body == b"cached for new headers"
    assert not events and not rig.daemon.poke.is_set()


@pytest.mark.parametrize(
    "text",
    ["file:///etc/shadow", "ftp://example.org/sub", "https://", "просто текст", "", "vless://x"],
)
def test_bad_input_is_refused_with_a_reason(rig, user, text):
    result = user.act("add", {"text": text})
    assert not result["ok"] and result["text"]
    assert not rig.store_path.exists()


@pytest.mark.parametrize("link", [
    "tuic://2dd61d93-75d8-4da4-ac0e-6aece7eac365:pw@tuic.example:8443?sni=t.example#T",
    "anytls://pw@any.example:443?sni=a.example#A",
    *[
        f"{scheme}://{'A' * 43}=@203.0.113.7:51820?publickey={'B' * 43}=&address=10.0.0.2/32"
        for scheme in ("wireguard", "wg")
    ],
    links.SOCKS,
], ids=["tuic", "anytls", "wireguard", "wg", "socks"])
def test_panel_accepts_supported_server_link_without_a_second_scheme(rig, user, link):
    result = user.act("add", {"text": f"  {link}\n"})
    assert result["ok"] and rig.saved()["links"] == [link]
    assert link not in json.dumps(user.state())
    assert not user.act("add", {"text": link})["ok"]


def test_panel_rejects_malformed_new_link_without_partial_write(rig, user):
    assert not user.act("add", {"text": "anytls://pw@any.example:443\nwg://invalid"})["ok"]
    assert not rig.store_path.exists()


def test_server_links_are_added_and_removed(rig, user):
    result = user.act("add", {"text": f"{links.VLESS_REALITY}\n{links.VMESS}\n"})
    assert result["ok"] and result["text"] == "Добавлено серверов: 2"
    state = user.state()
    assert [link["managed"] for link in state["links"]] == [False, True, True]
    assert links.FAKE_PBK not in json.dumps(state)
    assert not user.act("add", {"text": links.VMESS})["ok"]  # уже есть
    assert not user.act("add", {"text": links.TROJAN})["ok"]  # уже есть в config.toml
    ours, theirs = state["links"][1]["id"], state["links"][0]["id"]
    assert user.act("link/remove", {"id": ours})["ok"] and len(rig.saved()["links"]) == 1
    settings = rig.store_path.read_bytes()
    config_before = rig.config_path.read_bytes()
    absent = user.act("link/remove", {"id": ours})
    assert not absent["ok"] and "больше нет" in absent["text"]
    configured = user.act("link/remove", {"id": theirs})
    assert not configured["ok"] and "config.toml" in configured["text"]
    invalid = user.act("link/remove", {"id": False})
    assert not invalid["ok"] and "идентификатор" in invalid["text"]
    assert rig.store_path.read_bytes() == settings and rig.config_path.read_bytes() == config_before


# --- список серверов -----------------------------------------------------------------


def test_server_is_disabled_removed_and_returned(rig, user):
    result = user.act("servers", {"fingerprints": ["bbbb2222"], "mode": "disabled"})
    assert result["ok"] and result["text"] == "сервер «DE-1» отключён"
    assert rig.saved()["disabled"] == ["bbbb2222"] and rig.daemon.poke.is_set()
    server = next(s for s in user.state()["servers"] if s["fingerprint"] == "bbbb2222")
    # Ядро его ещё использует — демон уберёт на ближайшем шаге; панель говорит об этом.
    assert server["status"] == "disabled" and server["pending"] is True
    status.write_status(rig.paths, _snapshot(excluded={"bbbb2222"}))
    server = next(s for s in user.state()["servers"] if s["fingerprint"] == "bbbb2222")
    assert server["pending"] is False

    assert user.act("servers", {"fingerprints": ["bbbb2222"], "mode": "removed"})["ok"]
    assert rig.saved()["disabled"] == [] and rig.saved()["removed"] == ["bbbb2222"]
    state = user.state()
    assert "bbbb2222" not in [s["fingerprint"] for s in state["servers"]]
    assert state["removed"] == [
        {"fingerprint": "bbbb2222", "name": "DE-1", "source": "main", "protocol": "vless",
         "priority": "medium", "capability": "dual", "core_pin": "auto",
         "multiplier": 1.0}]  # у подписки «main» есть лимит трафика

    result = user.act("servers", {"fingerprints": ["bbbb2222"], "mode": "enabled"})
    assert result["text"] == "сервер «DE-1» возвращён в список"
    assert rig.saved()["removed"] == [] and user.state()["removed"] == []
    cfg, _warnings = config.load(rig.config_path)
    assert cfg.managed.disabled == [] and cfg.managed.removed == []


def test_server_priority_is_set_from_the_panel(rig, user):
    result = user.act("priority", {"fingerprints": ["bbbb2222"], "level": "high"})
    assert result["ok"] and result["text"] == "Приоритет сервера «DE-1»: высокий"
    assert "уровнем ниже" in result["notes"][0]
    assert rig.saved()["priority"] == {"bbbb2222": "high"} and rig.daemon.poke.is_set()
    by_print = {s["fingerprint"]: s for s in user.state()["servers"]}
    assert by_print["bbbb2222"]["priority"] == "high"
    assert by_print["aaaa1111"]["priority"] == "medium"
    both = user.act("priority", {"fingerprints": ["aaaa1111", "bbbb2222"], "level": "low"})
    assert both["text"] == "Приоритет серверов (2): низкий"
    assert rig.saved()["priority"] == {"aaaa1111": "low", "bbbb2222": "low"}
    assert user.act("priority", {"fingerprints": ["aaaa1111"], "level": "medium"})["ok"]
    assert rig.saved()["priority"] == {"bbbb2222": "low"}
    cfg, _warnings = config.load(rig.config_path)
    assert cfg.managed.priority == {"bbbb2222": "low"}
    again = user.act("priority", {"fingerprints": ["bbbb2222"], "level": "low"})
    assert again["text"] == "Ничего не изменилось"
    for body in ({"fingerprints": ["ffff0000"], "level": "high"},
                 {"fingerprints": ["aaaa1111"], "level": "срочно"},
                 {"fingerprints": "aaaa1111", "level": "high"}):
        assert not user.act("priority", body)["ok"]
    assert rig.saved()["priority"] == {"bbbb2222": "low"}


@pytest.mark.parametrize(("initial", "level"), [("medium", "high"), ("high", "medium")])
def test_server_priority_repeat_refreshes_a_saved_choice_without_waking(rig, user, initial, level):
    fingerprint = "bbbb2222"
    payload = {"fingerprints": [fingerprint], "level": level}
    assert user.act("priority", {**payload, "level": initial})["ok"]
    rig.daemon.poke.clear()
    assert managed.set_priority(rig.store_path, [fingerprint], level)
    assert rig.panel.cfg.managed.priority.get(fingerprint, "medium") == initial
    before = rig.store_path.read_bytes()
    inode = rig.store_path.stat().st_ino
    with actions.open_store(rig.paths) as store:
        events = store.recent_events()

    result = user.act("priority", payload)
    assert result == {"ok": True, "text": "Ничего не изменилось", "notes": []}
    row = next(row for row in user.state()["servers"] if row["fingerprint"] == fingerprint)
    assert row["priority"] == level
    assert not rig.daemon.poke.is_set()

    rig.panel.stop()
    cfg, _warnings = config.load(rig.config_path)
    rig.panel.configure(cfg, rig.daemon)
    rig.panel.start()
    user.port = rig.panel.port
    assert user.act("priority", payload) == result
    assert not rig.daemon.poke.is_set()
    assert rig.store_path.read_bytes() == before and rig.store_path.stat().st_ino == inode
    with actions.open_store(rig.paths) as store:
        assert store.recent_events() == events


def test_server_priority_can_retry_after_unreadable_saved_settings(rig, user):
    damaged = b"{"
    rig.store_path.write_bytes(damaged)
    payload = {"fingerprints": ["bbbb2222"], "level": "high"}
    result = user.act("priority", payload)
    assert not result["ok"] and "не читается" in result["text"]
    assert rig.store_path.read_bytes() == damaged and not rig.daemon.poke.is_set()
    with actions.open_store(rig.paths) as store:
        assert not store.recent_events()

    rig.store_path.write_bytes(b"{}")
    assert user.act("priority", payload)["ok"] and rig.daemon.poke.is_set()
    assert rig.saved()["priority"] == {"bbbb2222": "high"}


def test_last_enabled_server_cannot_be_switched_off(rig, user):
    others = ["aaaa1111", "bbbb2222", "dddd4444"]
    assert user.act("servers", {"fingerprints": others, "mode": "disabled"})["ok"]
    result = user.act("servers", {"fingerprints": ["cccc3333"], "mode": "removed"})
    assert not result["ok"] and "ни одного включённого сервера" in result["text"]
    assert rig.saved()["removed"] == []


@pytest.mark.parametrize("during_request", [False, True])
def test_last_enabled_server_uses_saved_exclusions(rig, user, monkeypatch, during_request):
    fingerprint = "cccc3333"
    payload = {"fingerprints": [fingerprint, fingerprint], "mode": "removed"}
    others = ["aaaa1111", "bbbb2222", "dddd4444"]
    set_servers = managed.set_servers
    written = []

    def exclude_others():
        assert set_servers(rig.store_path, others, "disabled")
        written.append(rig.store_path.read_bytes())

    def concurrent_write(path, fingerprints, mode, **kwargs):
        exclude_others()
        return set_servers(path, fingerprints, mode, **kwargs)

    with monkeypatch.context() as change:
        if during_request:
            change.setattr(managed, "set_servers", concurrent_write)
        else:
            exclude_others()
        result = user.act("servers", payload)

    assert not result["ok"]
    expected = "список серверов изменился" if during_request else "ни одного включённого сервера"
    assert expected in result["text"]
    assert written == [rig.store_path.read_bytes()]
    assert rig.saved()["removed"] == [] and not rig.daemon.poke.is_set()
    rows = {row["fingerprint"]: row["status"] for row in user.state()["servers"]}
    assert all(rows[item] == "disabled" for item in others)
    with actions.open_store(rig.paths) as store:
        assert not store.recent_events()

    if during_request:
        retry = user.act("servers", payload)
        assert not retry["ok"] and "ни одного включённого сервера" in retry["text"]
    assert user.act("servers", {"fingerprints": [others[0]], "mode": "enabled"})["ok"]
    result = user.act("servers", payload)
    assert result["ok"] and result["text"] == "сервер «FI-1» убран из списка"
    assert rig.saved()["removed"] == [fingerprint]

    rig.daemon.poke.clear()
    rig.panel.stop()
    cfg, _warnings = config.load(rig.config_path)
    rig.panel.configure(cfg, rig.daemon)
    rig.panel.start()
    user.port = rig.panel.port
    result = user.act("servers", payload)
    assert result["ok"] and result["text"] == "Ничего не изменилось"
    assert rig.saved()["removed"] == [fingerprint] and not rig.daemon.poke.is_set()


def test_switching_everything_off_keeps_one_server(rig, user):
    everyone = ["aaaa1111", "bbbb2222", "cccc3333", "dddd4444"]
    result = user.act("servers", {"fingerprints": everyone, "mode": "disabled"})
    assert result["ok"] and result["text"] == "серверов отключено: 3"
    assert "«NL-1» оставлен включённым" in result["notes"][0]
    assert rig.saved()["disabled"] == ["bbbb2222", "cccc3333", "dddd4444"]


@pytest.mark.parametrize(
    "body",
    [
        {"fingerprints": ["ffff0000"], "mode": "disabled"},  # такого сервера нет
        {"fingerprints": ["aaaa1111"], "mode": "вон"},
        {"fingerprints": "aaaa1111", "mode": "disabled"},
        {"fingerprints": [], "mode": "disabled"},
        {"fingerprints": [["aaaa1111"]], "mode": "disabled"},
    ],
)
def test_wrong_server_requests_change_nothing(rig, user, body):
    assert not user.act("servers", body)["ok"]
    assert not rig.store_path.exists()


# --- закрепление, обновление, проверка ------------------------------------------------


def test_pin_goes_through_the_same_code_as_the_command(rig, user, monkeypatch):
    seen: list[tuple] = []

    def fake_pin(cfg, paths, tag, ttl, *, source):
        seen.append((tag, ttl, source))
        return actions.Outcome(0, f"{tag} закреплён на {ttl}", hints=("снять раньше: xgw unpin",))

    def fake_unpin(cfg, paths, *, source):
        seen.append(("unpin", source))
        return actions.Outcome(0, "снято")

    monkeypatch.setattr(actions, "pin", fake_pin)
    monkeypatch.setattr(actions, "unpin", fake_unpin)
    result = user.act("pin", {"tag": "proxy-nl-aaaa", "ttl": "1h", "source": "cli"})
    # Подсказки с командами терминала панель не показывает.
    assert result == {"ok": True, "text": "proxy-nl-aaaa закреплён на 1h", "notes": []}
    assert seen == [("proxy-nl-aaaa", "1h", "panel")]
    assert not user.act("pin", {"tag": "proxy-nl-aaaa", "ttl": "99h"})["ok"] and len(seen) == 1
    # Кнопка «Выбрать» — бессрочно, как в клиентах VPN; без срока — тоже бессрочно.
    assert user.act("pin", {"tag": "spare-de-bbbb", "ttl": "forever"})["ok"]
    assert user.act("pin", {"tag": "spare-de-bbbb"})["ok"]
    assert seen[1:] == [("spare-de-bbbb", "forever", "panel")] * 2
    assert user.act("unpin", {})["ok"]
    assert seen[-1] == ("unpin", "panel")


def test_pin_from_the_store_is_shown(rig, user):
    with actions.open_store(rig.paths) as store:
        store.set_meta("pin", json.dumps({"tag": "proxy-nl-aaaa", "until": time.time() + 600}))
    assert user.state()["pin"]["tag"] == "proxy-nl-aaaa"
    with actions.open_store(rig.paths) as store:
        store.set_meta("pin", json.dumps({"tag": "proxy-nl-aaaa", "until": time.time() - 1}))
    assert user.state()["pin"] is None
    # Бессрочный выбор; выбранный не отвечает — панель знает об этом (down).
    with actions.open_store(rig.paths) as store:
        store.set_meta("pin", json.dumps({
            "tag": "spare-de-bbbb", "name": "Германия", "until": None, "down": time.time(),
        }))
    pin = user.state()["pin"]
    assert pin["tag"] == "spare-de-bbbb" and pin["name"] == "Германия"
    assert pin["until"] is None and pin["down"]
    assert "pin_ttls" not in user.state()


def test_state_keeps_current_pin_and_valid_main_when_snapshot_reserve_is_damaged(rig, user):
    with actions.open_store(rig.paths) as store:
        store.set_meta("pin", json.dumps({"tag": "proxy-nl-aaaa"}))
    main = {"tag": "proxy-fr-bbbb", "name": "Основной"}
    snapshot = {**_snapshot(), "pin": "bad", "main": {**main, "since": {}, "mbps": "bad"},
                "reserve": {"tag": ["spare"], "cost": 2}}
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"]
    assert state["pin"]["tag"] == "proxy-nl-aaaa" and state["pin"]["until"] is None
    assert state["main"] == main and state["reserve"] is None
    assert rig.paths.status_file.read_bytes() == before


def test_state_uses_one_server_config_when_settings_reload_during_the_read(rig, user, monkeypatch):
    snapshot = _snapshot()
    snapshot["members"][0]["main"] = True
    snapshot["main"] = {"tag": "proxy-nl-aaaa", "name": "NL-1"}
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()

    updated, _warnings = config.load(rig.config_path)
    updated.speed.sticky = False
    updated.managed.disabled = ["bbbb2222"]

    def selected(_xray_ok, _now):
        rig.panel.configure(updated, rig.daemon)
        return ["proxy-nl-aaaa"]

    monkeypatch.setattr(rig.panel, "_selected", selected)
    first = user.state()
    assert first["sticky"]["on"] is True and first["main"] == snapshot["main"]
    assert first["members"][0]["main"] is True
    rows = {row["fingerprint"]: row for row in first["servers"]}
    assert rows["aaaa1111"]["main"] is True and rows["aaaa1111"]["selected"] is True
    assert rows["bbbb2222"]["status"] == "member"

    second = user.state()
    assert second["sticky"]["on"] is False and second["main"] is None
    assert second["members"][0]["main"] is False
    rows = {row["fingerprint"]: row for row in second["servers"]}
    assert rows["aaaa1111"]["main"] is False and rows["aaaa1111"]["selected"] is True
    assert rows["bbbb2222"]["status"] == "disabled" and rows["bbbb2222"]["pending"] is True
    assert rig.paths.status_file.read_bytes() == before


_SERVER_REQUEST_TEXT = {
    "refresh": "Обновляю подписки…",
    "scan": "Проверяю запасные серверы…",
    "speed": "Замеряю скорость всех живых серверов — в работе и запасных…",
    "speed/one": "Замеряю скорость «FI-1»…",
}


def _server_request_body(action):
    return {"tag": "spare-fi-cccc"} if action == "speed/one" else {}


def _server_request_key(action):
    return "speed:cccc3333" if action == "speed/one" else action


@pytest.fixture(params=["refresh", "scan", "speed", pytest.param("speed/one", id="single")])
def server_action(request):
    return request.param


@pytest.mark.parametrize("stage", ["queued", "reading"])
@pytest.mark.parametrize("change", ["token", "serve"])
def test_panel_server_request_rechecks_access_before_enqueue(
    rig, user, monkeypatch, server_action, stage, change,
):
    panel = rig.panel
    atomic_write_text(rig.paths.panel_token_file, TOKEN + "\n", mode=0o600)
    panel._token = None  # Как у Panel.from_config, токен для каждого запроса читается с диска.
    panel.cfg.managed.tailscale_serve = "gateway.example"
    host = panel._tailnet_host() if change == "serve" else None
    headers = {"X-XGW-Panel": "1"}
    if host:
        headers["Origin"] = f"https://{host}"
    reached = threading.Event()
    release = threading.Event()
    lock, load = panel._lock, config.load

    def pause():
        reached.set()
        if not release.wait(5):
            raise AssertionError("server request was not released")

    @contextmanager
    def waiting_lock():
        pause()
        with lock:
            yield

    def delayed_load(path):
        pause()
        return load(path)

    with monkeypatch.context() as context, ThreadPoolExecutor(max_workers=1) as pool:
        if stage == "queued":
            context.setattr(panel, "_lock", waiting_lock())
        else:
            context.setattr(config, "load", delayed_load)
        request = pool.submit(
            user.request, "POST", f"/api/{server_action}", body=_server_request_body(server_action),
            headers=headers, host=host,
        )
        try:
            assert reached.wait(5)
            if change == "token":
                atomic_write_text(rig.paths.panel_token_file, "replacement-token\n", mode=0o600)
            else:
                panel.cfg.managed.tailscale_serve = ""
        finally:
            release.set()
        response, payload = request.result()
    assert response.status == (401 if change == "token" else 403)
    assert response.getheader("Cache-Control") == "no-store"
    assert SUB_URL not in payload and rig.daemon.asked == []
    if change == "token":
        user.login()
    assert user.act(server_action, _server_request_body(server_action)) == {
        "ok": True, "text": _SERVER_REQUEST_TEXT[server_action], "notes": [],
    }
    assert rig.daemon.asked == [_server_request_key(server_action)]


@pytest.mark.parametrize("replacement", ["ready", "absent", "standalone"])
def test_panel_server_request_uses_current_daemon_after_reload(
    rig, user, monkeypatch, server_action, replacement,
):
    successor = FakeDaemon()
    load = config.load

    def reload_panel(path):
        saved, warnings = load(path)
        active = config.Config()
        if replacement == "standalone":
            active.zapret2.mode = "standalone"
        successor.cfg = active
        rig.panel.configure(active, None if replacement == "absent" else successor)
        return saved, warnings

    with monkeypatch.context() as context:
        context.setattr(config, "load", reload_panel)
        result = user.act(server_action, _server_request_body(server_action))
    assert rig.daemon.asked == []
    if replacement == "ready":
        assert result["ok"] and successor.asked == [_server_request_key(server_action)]
        return

    reason = "ещё не готов" if replacement == "absent" else "после возврата VPN"
    assert not result["ok"] and reason in result["text"] and successor.asked == []

    restored = load(rig.config_path)[0]
    if replacement == "standalone" and server_action in ("speed", "speed/one"):
        # Панель может видеть новый конфиг раньше, чем демон вернётся в режим VPN.
        rig.panel.configure(restored, successor)
        pending = user.act(server_action, _server_request_body(server_action))
        assert not pending["ok"] and "после возврата VPN" in pending["text"]
        assert successor.asked == []

    # Как при перечитывании в _cmd_run, панель получает настройки вместе с новым демоном.
    reloaded = FakeDaemon()
    reloaded.cfg = restored
    rig.panel.configure(restored, reloaded)
    assert user.act(server_action, _server_request_body(server_action))["ok"]
    assert reloaded.asked == [_server_request_key(server_action)]
    assert not rig.daemon.asked and not successor.asked


def test_panel_server_request_failure_is_retryable(rig, user, monkeypatch, server_action):
    attempted = []

    def failed(*_args):
        attempted.append(server_action)
        raise OSError("private-marker")

    before = rig.config_path.read_bytes()
    with monkeypatch.context() as context:
        method = f"request_{server_action.replace('/', '_')}"
        context.setattr(rig.daemon, method, failed)
        result = user.act(server_action, _server_request_body(server_action))
    assert not result["ok"] and "подтвердить заявку" in result["text"]
    assert "private-marker" not in str(result) and attempted == [server_action]
    assert rig.daemon.asked == []
    assert user.act(server_action, _server_request_body(server_action))["ok"]
    assert rig.daemon.asked == [_server_request_key(server_action)]
    assert rig.config_path.read_bytes() == before and not rig.store_path.exists()


def test_panel_server_request_legacy_post_and_origin_checks(rig, user, server_action):
    route = f"/api/{server_action}"
    headers = {"X-XGW-Panel": "1"}
    assert Client(user.port, rig.paths).request("POST", route, headers=headers)[0].status == 401
    assert user.request("POST", route, body={})[0].status == 403
    foreign = {**headers, "Origin": "https://other.example"}
    assert user.request("POST", route, headers=foreign, body={})[0].status == 403
    assert user.request("POST", route, headers=headers, body=[])[0].status == 400
    assert not rig.daemon.asked
    body = _server_request_body(server_action)
    response, payload = user.request("POST", route, headers=headers, body=body or None)
    assert response.status == 200
    assert json.loads(payload) == {
        "ok": True, "text": _SERVER_REQUEST_TEXT[server_action], "notes": [],
    }
    assert rig.daemon.asked == [_server_request_key(server_action)]


def test_panel_server_request_restart_does_not_replay_previous_request(rig, user, server_action):
    assert user.act(server_action, _server_request_body(server_action))["ok"]
    assert rig.daemon.asked == [_server_request_key(server_action)]
    rig.panel.stop()
    successor = FakeDaemon()
    rig.panel.configure(rig.panel.cfg, successor)
    rig.panel.port = 0
    rig.panel.start()
    user.port = rig.panel.port
    busy = user.state()["busy"]
    assert not busy["speed_one" if server_action == "speed/one" else server_action]
    assert not successor.asked
    assert user.act(server_action, _server_request_body(server_action))["ok"]
    assert successor.asked == rig.daemon.asked == [_server_request_key(server_action)]


@pytest.mark.parametrize("change", ["applied", "daemon"])
def test_panel_speed_one_uses_current_state_after_target_lookup(rig, user, monkeypatch, change):
    snapshot = rig.panel._core
    successor = FakeDaemon()
    xray = rig.paths.xray_config_file
    before = xray.read_bytes()
    target = {"tag": "proxy-fi-cccc"}  # запасной остаётся тем же сервером при смене роли

    def snapshot_then_change(now, *, cfg):
        found = snapshot(now, cfg=cfg)
        if change == "applied":
            atomic_write_json(xray, {"outbounds": [{"tag": zapret2.DIRECT}]})
        else:
            rig.panel.configure(rig.panel.cfg, successor)
        return found

    with monkeypatch.context() as context:
        context.setattr(rig.panel, "_core", snapshot_then_change)
        result = user.act("speed/one", target)
    assert rig.daemon.asked == []
    if change == "daemon":
        assert result["ok"] and successor.asked == ["speed:cccc3333"]
    else:
        assert not result["ok"] and "после возврата VPN" in result["text"]
        xray.write_bytes(before)
        assert user.act("speed/one", target)["ok"]
        assert rig.daemon.asked == ["speed:cccc3333"]


def test_panel_scan_refuses_if_applied_mode_changes_during_preflight(rig, user, monkeypatch):
    xray = rig.paths.xray_config_file
    before = xray.read_bytes()
    load = config.load

    def load_then_switch(path):
        result = load(path)
        atomic_write_json(xray, {"outbounds": [{"tag": zapret2.DIRECT}]})
        return result

    with monkeypatch.context() as context:
        context.setattr(config, "load", load_then_switch)
        result = user.act("scan", {})
    assert not result["ok"] and "после возврата VPN" in result["text"]
    assert rig.daemon.asked == []
    xray.write_bytes(before)
    assert user.act("scan", {})["ok"]
    assert rig.daemon.asked == ["scan"]


def test_panel_scan_keeps_the_applied_mode_error_when_saved_settings_are_invalid(rig, user):
    atomic_write_json(rig.paths.xray_config_file, {"outbounds": [{"tag": zapret2.DIRECT}]})
    rig.config_path.write_text("[broken\n", encoding="utf-8")
    result = user.act("scan", {})
    assert not result["ok"] and "после возврата VPN" in result["text"]
    assert rig.daemon.asked == []


def test_refresh_and_scan_are_passed_to_the_daemon(rig, user):
    assert user.act("refresh", {})["ok"] and user.act("scan", {})["ok"]
    assert rig.daemon.asked == ["refresh", "scan"]
    rig.daemon.refresh_pending = True
    assert user.state()["busy"] == {
        "refresh": True, "scan": False, "speed": False, "speed_one": [], "cores": False,
    }
    rig.panel.configure(rig.panel.cfg, None)  # демон ещё не создан
    assert not user.act("refresh", {})["ok"]


def test_state_exposes_why_a_spare_scan_is_waiting(rig, user):
    assert user.state()["scan_wait"] == ""
    rig.daemon.scan_wait = "Проверка запасных ждёт восстановления адреса проб."
    state = user.state()
    assert state["scan_wait"] == rig.daemon.scan_wait and state["busy"]["scan"] is True

    rig.daemon.scan_wait = ""
    rig.daemon.scan_pending = True
    state = user.state()
    assert state["scan_wait"] == "" and state["busy"]["scan"] is True


def test_state_exposes_why_a_subscription_refresh_is_waiting(rig, user):
    assert user.state()["refresh_wait"] == ""
    rig.daemon.refresh_pending = True
    rig.daemon.refresh_wait_reason = "Обновление подписок ждёт подключения к интернету."
    state = user.state()
    assert state["refresh_wait"] == rig.daemon.refresh_wait_reason
    assert state["busy"]["refresh"] is True

    rig.daemon.refresh_wait_reason = ""
    state = user.state()
    assert state["refresh_wait"] == "" and state["busy"]["refresh"] is True


def test_state_exposes_speed_wait_for_one_server_without_marking_bulk_busy(rig, user):
    assert user.state()["speed_wait"] == ""
    rig.daemon.request_speed_one("aaaa1111")
    rig.daemon.speed_wait = "Замер скорости ждёт подключения к интернету."
    state = user.state()
    assert state["speed_wait"] == rig.daemon.speed_wait
    assert state["busy"]["speed_one"] == ["aaaa1111"] and state["busy"]["speed"] is False


@pytest.mark.parametrize("fields", [
    {"updated": None}, {"xray": "bad"}, {"spares": [None]},
    {"capture": "loaded"}, {"singbox": False}, {"quota": ["broken"]},
    {"sub_errors": {"main": "offline"}},
])
def test_state_stays_readable_when_the_daemon_snapshot_is_invalid(rig, user, fields):
    status.write_status(rig.paths, {**_snapshot(), **fields})
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] is None and not state["xray"]["ok"]
    assert rig.paths.status_file.read_bytes() == before


def test_state_reads_a_subscription_error_without_its_timestamp(rig, user):
    snapshot = {**_snapshot(), "sub_errors": {"main": {"error": "провайдер недоступен"}}}
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"]
    assert state["subscriptions"][0]["error"] == "провайдер недоступен"
    assert state["subscriptions"][0]["limited"] is True
    assert rig.paths.status_file.read_bytes() == before


def test_state_keeps_scan_ledger_when_the_forecast_is_damaged(rig, user):
    ledger = {"bytes": 1200, "attempts": 2, "by_purpose": {"scan": {"bytes": 1200}}}
    snapshot = {**_snapshot(), "budget": {"quota_share": ["broken"], "scan_actual_24h": ledger}}
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"] and state["xray"]["ok"]
    assert state["budget"] == {"scan_actual_24h": ledger}
    assert rig.paths.status_file.read_bytes() == before


def test_state_keeps_valid_network_observations(rig, user):
    host = {"host": "probe.example", "url": "https://probe.example/a", "errors": 2}
    failed = {"entry": "tls://192.0.2.1", "ok": False}
    snapshot = {
        **_snapshot(),
        "probe_hosts": {"current": host["url"], "hosts": [host, None]},
        "resolvers": {"results": [{"entry": "unknown", "ok": None}, failed]},
    }
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"] and state["xray"]["ok"]
    masked_url = "https://probe.example/…"
    assert state["probe_hosts"] == {"current": masked_url, "hosts": [{**host, "url": masked_url}]}
    assert state["resolvers"] == {"results": [failed]}
    assert rig.paths.status_file.read_bytes() == before


def test_state_keeps_probe_activity_when_urls_share_a_mask(rig, user):
    first = {"host": "probe.example", "url": "https://probe.example/first", "active": False}
    second = {"host": "probe.example", "url": "https://probe.example/second", "active": True}
    snapshot = {**_snapshot(), "probe_hosts": {"current": second["url"], "hosts": [first, second]}}
    status.write_status(rig.paths, snapshot)
    masked_url = "https://probe.example/…"
    assert user.state()["probe_hosts"] == {"current": masked_url, "hosts": [
        {**first, "url": masked_url}, {**second, "url": masked_url},
    ]}


def test_state_keeps_spare_with_invalid_probe_fields(rig, user):
    snapshot = _snapshot()
    snapshot["spares"][0].update(scanned=1e30, delay_ms="bad", verdict=[])
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"]
    spare = next(row for row in state["servers"] if row.get("tag") == "spare-fi-cccc")
    assert spare["status"] == "spare"
    assert spare["scanned"] is None and spare["delay_ms"] is None and spare["verdict"] is None
    assert rig.paths.status_file.read_bytes() == before


def test_state_keeps_member_with_invalid_probe_fields(rig, user):
    snapshot = _snapshot()
    snapshot["members"][0].update(
        alive="bad", dead_since={}, delay_ms="bad", speed_mbps="NaN", speed_ts=1e30,
    )
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"]
    member = next(row for row in state["servers"] if row.get("tag") == "proxy-nl-aaaa")
    assert member["status"] == "member" and member["selected"] is True
    assert all(member[key] is None for key in ("alive", "dead_since", "delay_ms",
                                              "speed_mbps", "speed_ts"))
    assert rig.paths.status_file.read_bytes() == before


def test_state_stays_readable_when_the_snapshot_exceeds_json_nesting(
    rig, user, snapshot_beyond_json_nesting,
):
    payload = snapshot_beyond_json_nesting
    rig.paths.status_file.write_bytes(payload)
    state = user.state()
    assert state["updated"] is None and not state["xray"]["ok"]
    assert rig.paths.status_file.read_bytes() == payload

    snapshot = _snapshot()
    status.write_status(rig.paths, snapshot)
    state = user.state()
    assert state["updated"] == snapshot["updated"] and state["xray"]["ok"]


def test_state_reads_the_next_snapshot_after_a_future_timestamp(rig, user):
    snapshot = _snapshot()
    status.write_status(rig.paths, {**snapshot, "updated": snapshot["updated"] + 3600})
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] is None and not state["xray"]["ok"]
    assert rig.paths.status_file.read_bytes() == before

    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"] and state["xray"]["ok"]
    assert rig.paths.status_file.read_bytes() == before


def test_state_accepts_null_runtime_sections(rig, user):
    snapshot = {**_snapshot(), "capture": None, "singbox": None}
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"]
    assert state["capture"]["loaded"] is None
    assert state["singbox"] == {}
    assert rig.paths.status_file.read_bytes() == before


def test_state_does_not_show_damaged_capture_as_confirmed(rig, user):
    snapshot = {**_snapshot(), "capture": {"mode": "on", "loaded": "true",
                                         "lifecycle": "connected"}}
    status.write_status(rig.paths, snapshot)
    before = rig.paths.status_file.read_bytes()
    state = user.state()
    assert state["updated"] == snapshot["updated"] and state["xray"]["ok"]
    assert state["capture"]["loaded"] is None and state["capture"]["lifecycle"] == ""
    assert rig.paths.status_file.read_bytes() == before


def test_refresh_and_scan_are_refused_until_the_vpn_config_returns(rig, user):
    cfg = rig.panel.cfg
    config_file = rig.paths.xray_config_file
    vpn_config = config_file.read_bytes()

    def assert_refused():
        for action in ("refresh", "scan"):
            result = user.act(action, {})
            assert not result["ok"] and "после возврата VPN" in result["text"]
        assert rig.daemon.asked == []

    cfg.zapret2.mode = "standalone"
    assert_refused()

    cfg.zapret2.mode = "off"
    atomic_write_json(config_file, {"outbounds": [{"tag": zapret2.DIRECT}]})
    assert_refused()

    config_file.write_bytes(vpn_config)
    assert user.act("refresh", {})["ok"] and user.act("scan", {})["ok"]
    assert rig.daemon.asked == ["refresh", "scan"]


def test_free_pool_card_switches_observation(rig, user):
    """Карточка «Бесплатные серверы»: наблюдение включается и выключается (трафик через пул —
    не в этой версии); «Опросить источники» — только при включённом наблюдении."""
    assert user.state()["free_pool"] == {"mode": "off", "pin": "", "summary": None}
    assert not user.act("freepool/mode", {"mode": "on"})["ok"]
    assert not user.act("freepool/refresh", {})["ok"]
    assert user.act("freepool/mode", {"mode": "observe"})["ok"]
    assert rig.saved()["free_pool_mode"] == "observe"
    assert user.state()["free_pool"]["mode"] == "observe"
    assert not user.act("freepool/select", {"region": "US"})["ok"]
    assert user.act("freepool/select", {"region": "US", "policy": "strict"})["ok"]
    assert rig.saved()["free_pool_selection"] == {"region": "US", "policy": "strict"}
    assert user.act("freepool/select", {"reset": True})["ok"]
    assert rig.saved()["free_pool_selection"] is None
    assert not user.act("freepool/background", {"paused": "true"})["ok"]
    assert user.act("freepool/background", {"paused": True})["ok"]
    assert not user.act("freepool/refresh", {})["ok"] and rig.daemon.asked == []
    assert user.act("freepool/background", {"paused": False})["ok"]
    assert not user.act("freepool/refresh", {"source": None})["ok"]
    assert user.act("freepool/refresh", {"source": "vpngate"})["ok"]
    assert rig.daemon.asked == []
    assert not user.act("freepool/test", {"id": 1})["ok"]
    assert not user.act("freepool/test", {"id": "0" * 32})["ok"]
    assert user.act("freepool/refresh", {})["ok"] and rig.daemon.asked == ["freepool"]
    assert user.act("freepool/mode", {"mode": "off"})["ok"]
    assert rig.saved()["free_pool_mode"] == "off"


def test_pool_mode_shutdown_preserves_a_concurrent_device_route(rig, user, monkeypatch):
    assert user.act("freepool/mode", {"mode": "observe"})["ok"]
    rig.daemon.poke.clear()
    set_mode = managed.set_free_pool_mode
    written = []

    def add_route_before_mode_change(path, mode, **kwargs):
        assert managed.set_route(path, PHONE, "192.168.50.101", "phone", managed.POOL_ROUTE)
        written.append(path.read_bytes())
        return set_mode(path, mode, **kwargs)

    with actions.open_store(rig.paths) as store:
        events = store.recent_events()
    with monkeypatch.context() as change:
        change.setattr(managed, "set_free_pool_mode", add_route_before_mode_change)
        result = user.act("freepool/mode", {"mode": "off"})

    assert not result["ok"] and "«phone»" in result["text"]
    assert written == [rig.store_path.read_bytes()] and not rig.daemon.poke.is_set()
    assert rig.saved()["free_pool_mode"] == "observe"
    assert rig.saved()["routes"][0]["server"] == managed.POOL_ROUTE
    with actions.open_store(rig.paths) as store:
        assert store.recent_events() == events

    assert managed.set_route(rig.store_path, PHONE, "", "", "")
    assert user.act("freepool/mode", {"mode": "off"})["ok"] and rig.daemon.poke.is_set()
    assert rig.saved()["free_pool_mode"] == "off"


def test_pool_route_respects_a_concurrent_shutdown(rig, user, monkeypatch):
    rig.lease()
    assert user.act("freepool/mode", {"mode": "observe"})["ok"]
    rig.daemon.poke.clear()
    set_route = managed.set_route
    written = []
    applied = []

    def turn_off_before_route(path, mac, ip, name, server, *, record=None):
        assert managed.set_free_pool_mode(path, "off", refuse_closing=True)
        written.append(path.read_bytes())
        return set_route(path, mac, ip, name, server, record=record)

    def apply(cfg, *_args, **_kwargs):
        applied.append(cfg.managed.routes)
        return [], []

    monkeypatch.setattr(actions, "apply_network", apply)
    request = {"mac": PHONE, "server": managed.POOL_ROUTE}
    with monkeypatch.context() as change:
        change.setattr(managed, "set_route", turn_off_before_route)
        result = user.act("device/route", request)

    assert not result["ok"] and result["text"] == managed.POOL_OBSERVATION_REQUIRED
    assert written == [rig.store_path.read_bytes()] and not rig.daemon.poke.is_set()
    assert rig.saved()["routes"] == [] and not applied

    assert user.act("freepool/mode", {"mode": "observe"})["ok"]
    assert user.act("device/route", request)["ok"]
    assert applied == [{"192.168.50.101": managed.POOL_ROUTE}]


@pytest.mark.parametrize(("changed", "observed_policy"), [
    ("region_before", ("observe", "US")),
    ("region_during", ("observe", "US")),
    ("mode_during", ("off", "EU")),
])
def test_pool_house_admission_uses_saved_policy(rig, user, monkeypatch, changed, observed_policy):
    assert user.act("freepool/mode", {"mode": "observe"})["ok"]
    rig.daemon.poke.clear()
    set_mode = managed.set_free_pool_mode
    written = []
    checked = []

    def update_saved_policy():
        if changed == "mode_during":
            assert set_mode(rig.store_path, "off")
        else:
            assert managed.set_free_pool_selection(
                rig.store_path, "US", "strict", preflight=lambda: None,
            )
        written.append(rig.store_path.read_bytes())

    def write_after_policy_change(path, mode, **kwargs):
        update_saved_policy()
        return set_mode(path, mode, **kwargs)

    def admitted(cfg, _paths, _now):
        policy = (cfg.free_pool.mode, cfg.free_pool.region)
        checked.append(policy)
        return [object()] if policy == ("observe", "EU") else []

    monkeypatch.setattr(fptraffic, "admitted", admitted)
    with actions.open_store(rig.paths) as store:
        events = store.recent_events()
    with monkeypatch.context() as change:
        if changed == "region_before":
            update_saved_policy()
        else:
            change.setattr(managed, "set_free_pool_mode", write_after_policy_change)
        result = user.act("freepool/mode", {"mode": "on"})

    assert not result["ok"] and "Допущенных бесплатных серверов" in result["text"]
    assert checked == [observed_policy] and not rig.daemon.poke.is_set()
    assert written == [rig.store_path.read_bytes()]
    with actions.open_store(rig.paths) as store:
        assert store.recent_events() == events

    managed.set_free_pool_mode(rig.store_path, "observe")
    managed.set_free_pool_selection(rig.store_path, "EU", "strict", preflight=lambda: None)
    result = user.act("freepool/mode", {"mode": "on"})
    assert result["ok"] and "сейчас нет" not in result["text"] and rig.daemon.poke.is_set()
    assert checked[-1] == ("observe", "EU") and rig.saved()["free_pool_mode"] == "on"


def test_pool_house_admission_refuses_unreadable_saved_config(rig, user, monkeypatch):
    assert user.act("freepool/mode", {"mode": "observe"})["ok"]
    rig.daemon.poke.clear()
    before = rig.store_path.read_bytes()
    rig.config_path.write_text("[broken\n", encoding="utf-8")
    checked = []

    def admitted(cfg, _paths, _now):
        checked.append(cfg.free_pool.mode)
        return [object()]

    monkeypatch.setattr(fptraffic, "admitted", admitted)
    result = user.act("freepool/mode", {"mode": "on"})
    assert not result["ok"] and "не удалось прочитать настройки" in result["text"]
    assert not checked and rig.store_path.read_bytes() == before and not rig.daemon.poke.is_set()

    rig.config_path.write_text(CONFIG, encoding="utf-8")
    assert user.act("freepool/mode", {"mode": "on"})["ok"]
    assert checked == ["observe"] and rig.saved()["free_pool_mode"] == "on"


@pytest.mark.parametrize("when", ["before_request", "before_write"])
def test_pool_pin_uses_saved_region(rig, user, monkeypatch, when):
    assert user.act("freepool/mode", {"mode": "observe"})["ok"]
    previous_pin, target = "b" * 32, "a" * 32
    assert managed.set_free_pool_pin(rig.store_path, previous_pin)
    rig.daemon.poke.clear()
    candidate = SimpleNamespace(
        node=SimpleNamespace(fingerprint=target, name="pool-exit", country="DE")
    )
    checked = []
    written = []

    def admitted(cfg, _paths, _now):
        checked.append(cfg.free_pool.region)
        return [candidate] if cfg.free_pool.region == "EU" else []

    def change_region():
        assert managed.set_free_pool_selection(
            rig.store_path, "US", "strict", preflight=lambda: None
        )
        written.append(rig.store_path.read_bytes())

    set_pin = managed.set_free_pool_pin

    def write_after_region_change(path, variant_id, **kwargs):
        change_region()
        return set_pin(path, variant_id, **kwargs)

    monkeypatch.setattr(fptraffic, "admitted", admitted)
    with actions.open_store(rig.paths) as store:
        events = store.recent_events()
    with monkeypatch.context() as change:
        if when == "before_request":
            change_region()
        else:
            change.setattr(managed, "set_free_pool_pin", write_after_region_change)
        result = user.act("freepool/pin", {"id": target[:8]})

    assert not result["ok"] and "среди допущенных" in result["text"]
    assert checked == ["US"] and not rig.daemon.poke.is_set()
    assert written == [rig.store_path.read_bytes()]
    assert rig.saved()["free_pool_pin"] == previous_pin
    with actions.open_store(rig.paths) as store:
        assert store.recent_events() == events

    assert managed.set_free_pool_selection(rig.store_path, "EU", "strict", preflight=lambda: None)
    result = user.act("freepool/pin", {"id": target[:8]})
    assert result["ok"] and "pool-exit" in result["text"]
    assert checked == ["US", "EU"] and rig.daemon.poke.is_set()
    assert rig.saved()["free_pool_pin"] == target
    with actions.open_store(rig.paths) as store:
        after = store.recent_events()
    assert len(after) == len(events) + 1 and "pool-exit" in after[0]["detail"]

    rig.daemon.poke.clear()
    saved = rig.store_path.read_bytes()
    assert user.act("freepool/pin", {"id": target})["ok"]
    assert rig.store_path.read_bytes() == saved and not rig.daemon.poke.is_set()
    with actions.open_store(rig.paths) as store:
        assert store.recent_events() == after


def test_pool_pin_can_return_to_auto_with_unreadable_toml(rig, user, monkeypatch):
    previous_pin = "b" * 32
    assert managed.set_free_pool_pin(rig.store_path, previous_pin)
    before = rig.store_path.read_bytes()
    rig.config_path.write_text("[broken\n", encoding="utf-8")

    def admitted(_cfg, _paths, _now):
        pytest.fail("допуск запрошен без читаемых настроек")

    monkeypatch.setattr(fptraffic, "admitted", admitted)
    result = user.act("freepool/pin", {"id": "a" * 32})
    assert not result["ok"] and "не удалось прочитать настройки" in result["text"]
    assert rig.store_path.read_bytes() == before and not rig.daemon.poke.is_set()

    assert user.act("freepool/pin", {"id": "auto"})["ok"]
    assert rig.saved()["free_pool_pin"] == "" and rig.daemon.poke.is_set()
    rig.daemon.poke.clear()
    assert user.act("freepool/pin", {"id": ""})["ok"]
    assert not rig.daemon.poke.is_set()


def test_pool_pin_cli_uses_saved_region_and_requires_a_unique_prefix(rig, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(rig.paths.root))
    target, other = "a" * 32, "a" * 31 + "b"
    assert managed.set_free_pool_mode(rig.store_path, "observe")
    set_pin = managed.set_free_pool_pin

    def write_after_region_change(path, variant_id, **kwargs):
        assert managed.set_free_pool_selection(path, "US", "strict", preflight=lambda: None)
        return set_pin(path, variant_id, **kwargs)

    def admitted(cfg, _paths, _now):
        ids = [target] if cfg.free_pool.region == "EU" else [target, other]
        return [
            SimpleNamespace(
                node=SimpleNamespace(fingerprint=variant_id, name="pool-exit", country="US")
            )
            for variant_id in ids
        ]

    monkeypatch.setattr(fptraffic, "admitted", admitted)
    command = ["pool", "--config", str(rig.config_path), "pin"]
    with monkeypatch.context() as change:
        change.setattr(managed, "set_free_pool_pin", write_after_region_change)
        assert cli.main([*command, target[:8]]) == 2
    assert rig.saved()["free_pool_pin"] == ""
    assert cli.main([*command, target]) == 0 and rig.saved()["free_pool_pin"] == target
    assert cli.main([*command, "auto"]) == 0 and rig.saved()["free_pool_pin"] == ""


def test_free_pool_region_expiry_is_visible_in_panel_state(rig, user):
    flow = {"all": True, "closed": True, "members": 0, "alive": 0,
            "closed_reason": "region_evidence_expired"}
    status.write_status(rig.paths, {**_snapshot(), "free_pool": {"traffic": flow}})
    assert user.state()["free_pool"]["summary"]["traffic"] == flow


def test_refresh_without_subscriptions_is_refused(rig, user):
    rig.config_path.write_text("", encoding="utf-8")
    rig.panel.configure(config.load(rig.config_path)[0], rig.daemon)
    result = user.act("refresh", {})
    assert not result["ok"] and rig.daemon.asked == []


@pytest.mark.parametrize("manual_links", [False, True])
def test_refresh_accepts_a_saved_source_before_the_daemon_reloads(rig, user, manual_links):
    rig.config_path.write_text("", encoding="utf-8")
    initial, _warnings = config.load(rig.config_path)
    rig.panel.configure(initial, rig.daemon)
    if manual_links:
        assert managed.add_links(rig.store_path, links.VMESS, taken=set()) == 1
    else:
        assert managed.add_subscription(rig.store_path, "https://example.org/sub", taken=set())
    assert not engine.has_sources(rig.panel.cfg)
    before = rig.store_path.read_bytes()

    result = user.act("refresh", {})
    assert result["ok"] and "Обновляю подписки" in result["text"]
    assert rig.daemon.asked == ["refresh"]
    assert rig.store_path.read_bytes() == before and rig.panel.cfg is initial


@pytest.mark.parametrize(("saved", "reason"), [
    ("", "обновлять нечего"),
    (CONFIG + '\n[zapret2]\nmode = "standalone"\n', "после возврата VPN"),
    ("[broken\n", "не удалось прочитать настройки"),
])
def test_refresh_rechecks_saved_sources_and_mode(rig, user, saved, reason):
    initial = rig.panel.cfg
    assert engine.has_sources(initial) and initial.zapret2.mode != "standalone"
    rig.config_path.write_text(saved, encoding="utf-8")

    result = user.act("refresh", {})
    assert not result["ok"] and reason in result["text"]
    assert rig.daemon.asked == [] and rig.panel.cfg is initial
    assert rig.config_path.read_text(encoding="utf-8") == saved and not rig.store_path.exists()


@pytest.mark.parametrize(("saved", "reason"), [
    (CONFIG + '\n[zapret2]\nmode = "standalone"\n', "после возврата VPN"),
    ("[broken\n", "не удалось прочитать настройки"),
])
def test_scan_rechecks_saved_mode_and_accepts_a_retry(rig, user, saved, reason):
    initial = rig.panel.cfg
    rig.config_path.write_text(saved, encoding="utf-8")
    applied = rig.paths.xray_config_file.read_bytes()

    result = user.act("scan", {})
    assert not result["ok"] and reason in result["text"]
    assert not rig.daemon.asked and rig.panel.cfg is initial
    assert rig.config_path.read_text(encoding="utf-8") == saved and not rig.store_path.exists()

    # При пустом списке источников проверка ещё может работать с применённым списком.
    rig.config_path.write_text("", encoding="utf-8")
    result = user.act("scan", {})
    assert result["ok"] and "Проверяю запасные" in result["text"]
    assert rig.daemon.asked == ["scan"] and rig.panel.cfg is initial
    assert rig.paths.xray_config_file.read_bytes() == applied and not rig.store_path.exists()


# --- токен и запуск вместе с демоном --------------------------------------------------


def test_token_is_created_once_and_kept_private(tmp_path):
    paths = Paths(root=tmp_path)
    token = panel_module.ensure_token(paths)
    assert len(token) >= 24 and panel_module.ensure_token(paths) == token
    assert panel_module.read_token(paths) == token
    assert panel_module.token_file(paths).stat().st_mode & 0o777 == 0o600


def test_panel_follows_the_config(tmp_path):
    paths = Paths(root=tmp_path)
    cfg = config.Config()
    cfg.panel.enabled = False
    assert Panel.from_config(cfg, paths, paths.config_file) is None
    cfg.panel.enabled, cfg.panel.port = True, 8899
    built = Panel.from_config(cfg, paths, paths.config_file)
    assert built.port == 8899 and built.token == panel_module.read_token(paths)
    assert panel_module.address(cfg) == "http://127.0.0.1:8899/"


def test_state_carries_the_probe_budget_the_node_summary_and_the_probe_url_warning(rig, user):
    """Расход трафика на проверки (в сутки и в месяц), сводка разбора подписок и
    предупреждение «не отвечает сам probe.url» доходят до страницы как есть."""
    snapshot = _snapshot()
    cfg = config.Config()
    budget = status.probe_budget(cfg, members=5, spares=65)
    quotas = {"main": {"total": 200 * 10**9}}
    snapshot["budget"] = status.budget_summary(cfg, budget, quotas, 5, 65)
    snapshot["nodes"] = {"members": 5, "spares": 65, "dropped": 4, "duplicates": 12,
                         "excluded": 0, "dns": 2}
    snapshot["probe_target"] = "Внимание: пробы всех серверов падают"
    snapshot["state"] = "PROBE_TARGET_UNREACHABLE"
    status.write_status(rig.paths, snapshot)
    state = user.state()
    assert state["state"] == "PROBE_TARGET_UNREACHABLE"
    assert state["probe_target"] == snapshot["probe_target"]
    assert state["nodes"]["dropped"] == 4 and state["nodes"]["duplicates"] == 12
    shown = state["budget"]
    assert shown["month_gb"] == 35.1 and shown["all_mb"] > shown["total_mb"] == 919.6
    assert shown["over"] is False and shown["quota_share"] == {"main": 17.5}
    assert shown["probe_bytes"] == 57_620 and shown["members"] == 5

    # Страница умеет это показать: блоки есть в разметке, тексты — в сценарии.
    page = user.request("GET", "/")[1]
    for block in ('id="budget-note"', 'id="nodes-note"', 'id="probe-note"'):
        assert block in page
    script = user.request("GET", "/app.js")[1]
    for text in ("PROBE_TARGET_UNREACHABLE", "ГБ в месяц", "Это больше лимита", "inbound_missing"):
        assert text in script


def test_state_counts_applied_servers_after_mobile_retirement(rig, user):
    # Снимок ThinkCentre после переноса двух участников и части запасных.
    previous = {"members": 5, "spares": 243, "dropped": 6, "duplicates": 4}
    with actions.open_store(rig.paths) as store:
        store.set_meta("nodes_summary", json.dumps(previous))

    outbounds = [
        {"tag": f"{role}-nl-{index:04x}", "protocol": "vless" if index < active else "blackhole"}
        for role, total, active in (("proxy", 5, 3), ("spare", 243, 58))
        for index in range(total)
    ]
    snapshot = status.collect_status(
        config.Config(), rig.paths, applied_nodes({"outbounds": outbounds}),
        observatory=None, xray_ok=True, daemon=True,
    )
    status.write_status(rig.paths, snapshot)
    state = user.state()
    assert len(state["members"]) == 3 and len(state["spares"]) == 58
    assert state["nodes"] == {**previous, "members": 3, "spares": 58}
    line = "Узлов: 3 активных, 58 запасных"
    assert line in status.render_status(snapshot)
    assert line in status_page.render_page(snapshot, [])


def test_state_shows_speeds_of_members_and_spares(rig, user):
    """Скорость — у серверов в работе и у запасных, которых замерили, пока они были в
    работе."""
    snapshot = _snapshot()
    snapshot["members"][0].update(speed_mbps=87.3, speed_ts=1000.0)
    snapshot["spares"][0].update(speed_mbps=63.4, speed_ts=900.0)
    status.write_status(rig.paths, snapshot)
    by_name = {server["name"]: server for server in user.state()["servers"]}
    assert by_name["NL-1"]["speed_mbps"] == 87.3 and by_name["NL-1"]["speed_ts"] == 1000.0
    assert by_name["DE-1"]["speed_mbps"] is None
    assert by_name["FI-1"]["speed_mbps"] == 63.4 and by_name["FI-1"]["speed_ts"] == 900.0


def test_state_shows_multipliers_the_reserve_and_unlimited_subscriptions(rig, user):
    """Подписка «main» — с лимитом трафика: у её серверов множитель расхода; резервный
    выход отмечен; пока трафик идёт через него (RESERVE), страница говорит об этом."""
    snapshot = _snapshot()
    snapshot["spares"][0].update(reserve=True)
    snapshot["reserve"] = {"tag": "spare-fi-cccc", "name": "FI-1", "source": "main",
                           "multiplier": 1.0, "cost": 1.0}
    snapshot["state"] = "RESERVE"
    status.write_status(rig.paths, snapshot)
    state = user.state()
    by_name = {server["name"]: server for server in state["servers"]}
    assert by_name["FI-1"]["reserve"] is True and by_name["FI-1"]["multiplier"] == 1.0
    assert by_name["NL-1"]["multiplier"] == 1.0 and "reserve" not in by_name["NL-1"]
    assert "multiplier" not in by_name["Осталось 5 ГБ"]  # служебная запись — не сервер
    assert state["reserve"]["name"] == "FI-1" and state["state"] == "RESERVE"
    assert state["subscriptions"][0]["limited"] is True
    # Подписка без лимита трафика: множителей нет, подписка — безлимитная.
    snapshot["quota"] = {"main": {"upload": 1, "download": 2, "total": 0}}
    status.write_status(rig.paths, snapshot)
    state = user.state()
    assert all("multiplier" not in server for server in state["servers"])
    assert state["subscriptions"][0]["limited"] is False
    page = user.request("GET", "/")[1]
    assert 'id="reserve-note"' in page
    script = user.request("GET", "/app.js")[1]
    for text in ("Работает резервный сервер", "резервный", "Безлимитная", "осталось"):
        assert text in script


def test_state_carries_the_stranded_note_and_the_class_warning(rig, user):
    """Тексты пишет шлюз (daemon.stranded_note, status.class_warning); страница их только
    показывает — под заголовком «Серверы»."""
    snapshot = _snapshot()
    state = user.state()
    assert state["stranded"] == "" and state["class_warning"] == ""
    snapshot.update(stranded="не отвечает сервер в работе «NL-1», а заменить некем: …",
                    class_warning="в работе — лимитированные серверы x10 уровня «высокий» …")
    status.write_status(rig.paths, snapshot)
    state = user.state()
    assert state["stranded"].startswith("не отвечает сервер в работе «NL-1»")
    assert state["class_warning"].startswith("в работе — лимитированные серверы x10")
    page = user.request("GET", "/")[1]
    assert 'id="stranded-note"' in page and 'id="class-note"' in page
    script = user.request("GET", "/app.js")[1]
    assert "s.stranded" in script and "s.class_warning" in script


def test_state_tells_the_page_that_capture_waits_for_xray(rig, user):
    fakexray.write(rig.paths, {"inbounds": [{"tag": "socks-in"}]})  # Xray без tproxy-in
    capture = user.state()["capture"]
    assert capture["mode"] == "on" and "tproxy-in" in capture["inbound_missing"]
    fakexray.write(rig.paths)
    assert user.state()["capture"]["inbound_missing"] == ""


def test_state_shows_the_capture_lifecycle_written_by_the_daemon(rig, user):
    """Строку «Перехват: …» панель берёт из status.json: жизненный цикл считает демон."""
    assert user.state()["capture"]["lifecycle"] == ""  # демон его ещё не писал
    snapshot = _snapshot()
    snapshot["capture"] = {"loaded": True, "lifecycle": "blocked",
                           "lifecycle_reason": "Xray не отвечает"}
    status.write_status(rig.paths, snapshot)
    capture = user.state()["capture"]
    assert capture["lifecycle"] == "blocked" and capture["lifecycle_reason"] == "Xray не отвечает"
    assert capture["mode"] == "on"  # остальное — как прежде, на момент запроса


def test_sticky_switch_and_speed_button(rig, user):
    state = user.state()
    assert state["sticky"]["on"] is True
    # 0.1.18: фоном — редко (решение заказчика 24.10.2026), запасные — раз в сутки.
    sticky = state["sticky"]
    assert (sticky["unlimited_hours"], sticky["limited_hours"], sticky["spare_hours"]) == (6, 6, 24)
    assert sticky["guard"] is True
    assert user.act("speed", {})["ok"] and rig.daemon.asked == ["speed"]
    reply = user.act("sticky", {"on": False})
    assert reply["ok"] and "выключен" in reply["text"]
    assert user.state()["sticky"]["on"] is False
    assert managed.load(managed.path_for(rig.config_path))[0]["sticky"] is False
    # Замеры идут и без основного (ASSUMPTIONS п. 325): кнопка «Замерить все» работает.
    assert user.act("speed", {})["ok"] and rig.daemon.asked == ["speed", "speed"]
    assert user.act("sticky", {"on": True})["ok"] and user.state()["sticky"]["on"] is True
    assert not user.act("sticky", {"on": "да"})["ok"]


@pytest.mark.parametrize("on", [False, True])
def test_sticky_repeat_reads_saved_mode_without_waking(rig, user, on):
    if on:
        assert user.act("sticky", {"on": False})["ok"]
    rig.daemon.poke.clear()
    assert managed.set_sticky(rig.store_path, on)
    assert rig.panel.cfg.speed.sticky is not on
    before = rig.store_path.read_bytes()
    inode = rig.store_path.stat().st_ino
    with actions.open_store(rig.paths) as store:
        events = store.recent_events()

    result = user.act("sticky", {"on": on})
    assert result["ok"] and user.state()["sticky"]["on"] is on
    assert not rig.daemon.poke.is_set()

    rig.panel.stop()
    cfg, _warnings = config.load(rig.config_path)
    rig.panel.configure(cfg, rig.daemon)
    rig.panel.start()
    user.port = rig.panel.port
    assert user.act("sticky", {"on": on}) == result
    assert not rig.daemon.poke.is_set()
    assert rig.store_path.read_bytes() == before and rig.store_path.stat().st_ino == inode
    with actions.open_store(rig.paths) as store:
        assert store.recent_events() == events


def test_sticky_repeat_can_retry_after_unreadable_saved_settings(rig, user):
    damaged = b"{"
    rig.store_path.write_bytes(damaged)
    result = user.act("sticky", {"on": False})
    assert not result["ok"] and "не читается" in result["text"]
    assert user.state()["sticky"]["on"] is True
    assert rig.store_path.read_bytes() == damaged and not rig.daemon.poke.is_set()
    with actions.open_store(rig.paths) as store:
        assert not store.recent_events()

    rig.store_path.write_bytes(b"{}")
    assert user.act("sticky", {"on": False})["ok"] and rig.daemon.poke.is_set()
    assert user.state()["sticky"]["on"] is False


_SPEED_DISABLED = CONFIG + "\n[speed]\nunlimited_hours = 0\nlimited_hours = 0\n"


@pytest.mark.parametrize(("saved", "reason"), [
    (_SPEED_DISABLED, "замер скорости выключен"),
    (CONFIG + '\n[zapret2]\nmode = "standalone"\n', "после возврата VPN"),
    ("[broken\n", "не удалось прочитать настройки"),
])
def test_speed_rechecks_saved_settings_and_accepts_a_retry(rig, user, saved, reason):
    initial = rig.panel.cfg
    rig.config_path.write_text(saved, encoding="utf-8")
    applied = rig.paths.xray_config_file.read_bytes()

    result = user.act("speed", {})
    assert not result["ok"] and reason in result["text"]
    assert not rig.daemon.asked and not rig.daemon.poke.is_set()
    assert rig.config_path.read_text(encoding="utf-8") == saved and rig.panel.cfg is initial

    rig.config_path.write_text(CONFIG, encoding="utf-8")
    assert user.act("speed", {})["ok"]
    assert rig.daemon.asked == ["speed"]
    assert rig.paths.xray_config_file.read_bytes() == applied and not rig.store_path.exists()


def test_panel_speed_waits_if_replacement_daemon_has_measurement_disabled(rig, user, monkeypatch):
    successor = FakeDaemon()
    successor.cfg = config.Config()
    successor.cfg.speed.unlimited_hours = successor.cfg.speed.limited_hours = 0
    rig.daemon.cfg = rig.panel.cfg
    load = config.load

    def load_then_replace(path):
        result = load(path)
        # Панель уже показывает новое расписание, но демон его ещё не применил.
        rig.panel.configure(result[0], successor)
        return result

    with monkeypatch.context() as context:
        context.setattr(config, "load", load_then_replace)
        result = user.act("speed", {})
    assert not result["ok"] and "после применения настроек" in result["text"]
    assert rig.daemon.asked == successor.asked == []
    successor.cfg = rig.panel.cfg
    assert user.act("speed", {})["ok"]
    assert successor.asked == ["speed"] and not rig.daemon.asked


def test_panel_speed_waits_if_applied_mode_changes_during_preflight(rig, user, monkeypatch):
    xray = rig.paths.xray_config_file
    before = xray.read_bytes()
    load = config.load

    def load_then_switch(path):
        result = load(path)
        atomic_write_json(xray, {"outbounds": [{"tag": zapret2.DIRECT}]})
        return result

    with monkeypatch.context() as context:
        context.setattr(config, "load", load_then_switch)
        result = user.act("speed", {})
    assert not result["ok"] and "после возврата VPN" in result["text"]
    assert rig.daemon.asked == []
    xray.write_bytes(before)
    assert user.act("speed", {})["ok"]
    assert rig.daemon.asked == ["speed"]


def test_speed_requires_the_vpn_path_and_applied_speed_settings(rig, user):
    applied = rig.paths.xray_config_file.read_bytes()
    atomic_write_json(rig.paths.xray_config_file, {"outbounds": [{"tag": zapret2.DIRECT}]})
    result = user.act("speed", {})
    assert not result["ok"] and "после возврата VPN" in result["text"]
    assert not rig.daemon.asked
    rig.paths.xray_config_file.write_bytes(applied)

    rig.daemon.cfg = config.load(rig.config_path)[0]
    rig.daemon.cfg.zapret2.mode = "standalone"
    result = user.act("speed", {})
    assert not result["ok"] and "после возврата VPN" in result["text"]
    assert not rig.daemon.asked

    rig.config_path.write_text(_SPEED_DISABLED, encoding="utf-8")
    rig.daemon.cfg = config.load(rig.config_path)[0]
    rig.config_path.write_text(
        CONFIG + "\n[speed]\nunlimited_hours = 0\nlimited_hours = 6\n", encoding="utf-8",
    )
    rig.panel._wake()
    result = user.act("speed", {})
    assert not result["ok"] and "после применения настроек" in result["text"]
    assert not rig.daemon.asked

    rig.daemon.cfg = rig.panel.cfg
    assert user.act("speed", {})["ok"]
    assert rig.daemon.asked == ["speed"]


def test_server_core_is_set_from_the_panel(rig, user):
    result = user.act("core", {"fingerprint": "bbbb2222", "core": "sing-box"})
    assert result["ok"], result
    assert rig.saved()["core"] == {"bbbb2222": "sing-box"} and rig.daemon.poke.is_set()
    by_print = {row["fingerprint"]: row for row in user.state()["servers"]}
    assert by_print["bbbb2222"]["core_pin"] == "sing-box"
    assert by_print["aaaa1111"]["core_pin"] == "auto"
    assert by_print["aaaa1111"]["capability"] == "dual"
    assert user.act("core", {"fingerprint": "bbbb2222", "core": "auto"})["ok"]
    assert rig.saved()["core"] == {}
    assert not user.act("core", {"fingerprint": "bbbb2222", "core": "mihomo"})["ok"]
    assert not user.act("core", {"fingerprint": "zzzz9999", "core": "xray"})["ok"]
    cfg, _warnings = config.load(rig.config_path)
    assert cfg.managed.core == {}


def test_server_core_repeat_refreshes_a_saved_cli_choice_without_waking(rig, user):
    fingerprint = "bbbb2222"
    payload = {"fingerprint": fingerprint, "core": "sing-box"}
    outcome = actions.set_core(rig.paths, rig.store_path, fingerprint, "sing-box")
    assert outcome.ok and outcome.changed
    assert rig.panel.cfg.managed.core == {}
    saved = rig.store_path.read_bytes()
    inode = rig.store_path.stat().st_ino
    with actions.open_store(rig.paths) as store:
        events = store.recent_events(20)

    result = user.act("core", payload)
    assert result == {"ok": True, "text": "ядро сервера «DE-1» уже: только sing-box", "notes": []}
    assert rig.panel.cfg.managed.core == {fingerprint: "sing-box"}
    assert not rig.daemon.poke.is_set()

    rig.panel.stop()
    cfg, _warnings = config.load(rig.config_path)
    rig.panel.configure(cfg, rig.daemon)
    rig.panel.start()
    user.port = rig.panel.port
    assert user.act("core", payload) == result
    assert not rig.daemon.poke.is_set()
    assert rig.store_path.read_bytes() == saved and rig.store_path.stat().st_ino == inode
    with actions.open_store(rig.paths) as store:
        assert store.recent_events(20) == events


def test_server_core_can_retry_after_unreadable_saved_settings(rig, user):
    damaged = b"{"
    rig.store_path.write_bytes(damaged)
    payload = {"fingerprint": "bbbb2222", "core": "sing-box"}

    result = user.act("core", payload)
    assert not result["ok"] and rig.store_path.read_bytes() == damaged
    assert not rig.daemon.poke.is_set()
    with actions.open_store(rig.paths) as store:
        assert not store.recent_events(20)

    rig.store_path.write_bytes(b"{}")
    result = user.act("core", payload)
    assert result["ok"] and rig.daemon.poke.is_set()
    assert rig.saved()["core"] == {"bbbb2222": "sing-box"}


def test_one_server_speed_button(rig, user):
    """Иконка у скорости сервера (отчёт cores 24.10.2026): замер одного сервера — участника
    или запасного; демон получает его отпечаток, а пока замер ждёт — сервер в busy.speed_one.
    Сервер x100 и неизвестный тег — отказ; при выключенном основном сервере кнопка работает
    (05.11.2026: иконка пропадала вместе с плановыми замерами)."""
    reply = user.act("speed/one", {"tag": "spare-fi-cccc"})
    assert reply["ok"] and "FI-1" in reply["text"]
    assert rig.daemon.asked == ["speed:cccc3333"]
    assert user.state()["busy"]["speed_one"] == ["cccc3333"]
    assert user.act("speed/one", {"tag": "proxy-de-bbbb"})["ok"]
    assert rig.daemon.asked[-1] == "speed:bbbb2222"
    # Запасной стал участником: тег сменил роль — сервер тот же.
    assert user.act("speed/one", {"tag": "proxy-fi-cccc"})["ok"]
    assert not user.act("speed/one", {"tag": "spare-zz-0000"})["ok"]
    assert not user.act("speed/one", {})["ok"]
    snapshot = _snapshot()
    snapshot["spares"][0]["cost"] = 100.0
    status.write_status(rig.paths, snapshot)
    reply = user.act("speed/one", {"tag": "spare-fi-cccc"})
    assert not reply["ok"] and "x100" in reply["text"]
    assert user.act("sticky", {"on": False})["ok"]
    rig.config_path.write_text(_SPEED_DISABLED, encoding="utf-8")
    rig.panel.configure(config.load(rig.config_path)[0], rig.daemon)
    assert user.act("speed/one", {"tag": "proxy-de-bbbb"})["ok"]


@pytest.mark.parametrize(("phase", "reason"), [
    ("saved", "после возврата VPN"),
    ("applied", "после возврата VPN"),
    ("daemon", "после возврата VPN"),
    ("invalid", "не удалось прочитать настройки"),
])
def test_one_server_speed_waits_for_the_vpn_path_before_admission(rig, user, phase, reason):
    settings = rig.config_path.read_bytes()
    applied = rig.paths.xray_config_file.read_bytes()
    if phase == "saved":
        rig.config_path.write_bytes(settings + b'\n[zapret2]\nmode = "standalone"\n')
    elif phase == "applied":
        atomic_write_json(rig.paths.xray_config_file, {"outbounds": [{"tag": zapret2.DIRECT}]})
    elif phase == "daemon":
        rig.daemon.cfg = config.load(rig.config_path)[0]
        rig.daemon.cfg.zapret2.mode = "standalone"
    else:
        rig.config_path.write_text("[broken\n", encoding="utf-8")

    before = rig.config_path.read_bytes(), rig.paths.xray_config_file.read_bytes()
    body = {"tag": "spare-fi-cccc"}
    result = user.act("speed/one", body)
    assert not result["ok"] and reason in result["text"]
    assert rig.daemon.asked == [] and not rig.daemon.poke.is_set()
    assert (rig.config_path.read_bytes(), rig.paths.xray_config_file.read_bytes()) == before

    rig.config_path.write_text(_SPEED_DISABLED, encoding="utf-8")
    rig.paths.xray_config_file.write_bytes(applied)
    rig.daemon.cfg = config.load(rig.config_path)[0]
    assert user.act("speed/one", body)["ok"]
    assert rig.daemon.asked == ["speed:cccc3333"] and not rig.store_path.exists()


def test_page_has_the_one_server_speed_icon(rig, user):
    response, text = user.request("GET", "/app.js")
    assert response.status == 200
    assert 'act("speed/one", { tag: server.tag }' in text and "speed_queued" in text


def test_panel_connections_are_capped_and_a_slow_request_is_cut(tmp_path, monkeypatch):
    """Пятый аудит, A2: у панели, как у API приложения, соединений сразу — не больше
    PANEL_CONNECTIONS, а запрос, который шлют по байту, закрывается по сроку."""
    import socket

    monkeypatch.setattr(panel_module, "PANEL_CONNECTIONS", 1)
    monkeypatch.setattr(panel_module, "PANEL_READ_DEADLINE", 0.5)
    rig = Rig(tmp_path, monkeypatch)
    try:
        slow = socket.create_connection(("127.0.0.1", rig.panel.port), timeout=5)
        slow.sendall(b"GET / HTTP/1.1\r\n")  # заголовки не дописаны
        time.sleep(0.2)
        extra = socket.create_connection(("127.0.0.1", rig.panel.port), timeout=5)
        extra.sendall(b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
        assert extra.recv(100) == b""  # единственное место занято — закрыто без ответа
        extra.close()
        started = time.monotonic()
        assert slow.recv(100) == b""
        assert time.monotonic() - started < 3
        slow.close()
    finally:
        rig.panel.stop()


def test_server_country_uses_applied_xray_and_singbox_addresses(rig, user, monkeypatch):
    from test_geodat import write_geoip

    from xgw import geodat
    from xgw.generator import singbox

    paths = rig.paths
    paths.xray_dir.mkdir(parents=True, exist_ok=True)
    asset = write_geoip(paths.xray_dir / "geoip.dat", {
        "SE": [("8.8.8.0", 24)], "PT": [("1.1.1.0", 24)], "IT": [("9.9.9.0", 24)],
    })
    hosts = {"masked.example": ["8.8.8.8", "8.8.8.9"]}
    bridge = singbox.bridge_outbound(12000, "d", "private-secret")
    rig.paths.singbox_config_dir.mkdir(parents=True, exist_ok=True)
    atomic_write_json(paths.singbox_config_file, {
        "inbounds": [{"tag": "sb-in-bbbb2222-d", "listen_port": 12000}],
        "outbounds": [{"tag": "sb-out-bbbb2222-d", "server": "1.1.1.1"}],
    })
    config = engine.read_json(paths.xray_config_file) or {}
    config.update(dns={"hosts": hosts}, outbounds=[
        {"tag": "proxy-nl-aaaa", "settings": {"vnext": [{"address": "masked.example"}]}},
        {"tag": "proxy-de-bbbb", **bridge},
    ])
    atomic_write_json(paths.xray_config_file, config)
    release, started = threading.Event(), threading.Event()
    build = geodat._build_countries

    def slow_build(source):
        started.set()
        assert release.wait(3)
        return build(source)

    monkeypatch.setattr(geodat, "_build_countries", slow_build)
    try:
        response, text = user.request("GET", "/api/state")
        assert response.status == 200
        assert started.wait(2)
        cold = json.loads(text)["servers"]
        assert {"NL-1", "DE-1"} <= {row["name"] for row in cold}
        assert not any(row.get("endpoint_country") for row in cold)
    finally:
        release.set()
    geodat.countries(asset)
    _response, text = user.request("GET", "/api/state")
    assert "masked.example" not in text and "8.8.8.8" not in text and "1.1.1.1" not in text
    assert "private-secret" not in text
    rows = {row["name"]: row for row in json.loads(text)["servers"]}
    assert rows["NL-1"]["endpoint_country"] == "SE"
    assert rows["DE-1"]["endpoint_country"] == "PT"
    assert "endpoint_country" not in rows["FI-1"]
    hosts["masked.example"].append("9.9.9.9")
    atomic_write_json(paths.xray_config_file, config)
    rows = {row["name"]: row for row in user.state()["servers"]}
    assert "endpoint_country" not in rows["NL-1"]
    preferred = write_geoip(paths.xray_dir / "geoip-ui.dat", {"BE": [("1.1.1.0", 24)]})
    geodat.countries(preferred)
    rows = {row["name"]: row for row in user.state()["servers"]}
    assert rows["DE-1"]["endpoint_country"] == "BE"


def test_mobile_group_consent_and_aliases_across_subscriptions(rig, user):
    path = engine.inventory_file(rig.paths)
    rows = engine.load_inventory(rig.paths)
    first = rows[0]
    alias = dict(first, source="other", name="БЕЛ. списки")
    rows[1]["name"] = "Списки для мобильного интернета"
    rows[2]["name"] = "Whitelist"
    assert managed.set_servers(rig.store_path, [rows[1]["fingerprint"]], "disabled")
    assert managed.set_servers(rig.store_path, [rows[2]["fingerprint"]], "removed")
    atomic_write_json(path, {"complete": True, "servers": [*rows, alias]})
    rig.panel._wake()
    state = user.state()
    assert state["mobile_lists"] is False
    mobile = {row["fingerprint"]: row for row in state["mobile_servers"]}
    assert set(mobile) == {first["fingerprint"], rows[1]["fingerprint"]}
    assert set(mobile[first["fingerprint"]]["sources"]) == {first["source"], "other"}
    assert mobile[rows[1]["fingerprint"]]["status"] == "disabled"
    assert all(not row.get("tag") and not row.get("responding") for row in mobile.values())
    assert not any(row["fingerprint"] in mobile for row in state["servers"])
    assert not user.act("mobile-lists", {"on": True})["ok"]
    assert not user.act("mobile-lists", {"on": True, "confirmed": 1})["ok"]
    assert not user.act("device", {"mac": PHONE, "server": first["fingerprint"]})["ok"]
    assert user.act("mobile-lists", {"on": True, "confirmed": True})["ok"]
    state = user.state()
    assert state["mobile_lists"] is True
    assert sum(row.get("responding") is True for row in state["mobile_servers"]) == 1
    assert not any(row["fingerprint"] in mobile for row in state["servers"])
    assert user.act("mobile-lists", {"on": False})["ok"]
    state = user.state()
    assert not state["mobile_lists"] and not any(r.get("tag") for r in state["mobile_servers"])
    assert rig.saved()["disabled"] == [rows[1]["fingerprint"]]
    assert rig.saved()["removed"] == [rows[2]["fingerprint"]]


def test_subscription_replies_require_fresh_health_and_exclude_old_labels(rig, user):
    snapshot = _snapshot()
    snapshot["members"][1]["name"] = "Обход белых списков"
    snapshot["whitelist"] = {"offer": snapshot["members"][1]}
    status.write_status(rig.paths, snapshot)
    state = user.state()
    assert state["whitelist"]["offer"] is None
    by_name = {s["name"]: s for s in state["servers"]}
    assert "DE-1" not in by_name
    assert by_name["NL-1"]["responding"] and by_name["FI-1"]["responding"]
    snapshot["spares"][0]["scanned"] = time.time() - 86400
    snapshot["members"][0]["alive"] = False
    status.write_status(rig.paths, snapshot)
    assert not any(row.get("responding") for row in user.state()["servers"])
    snapshot = _snapshot()
    snapshot["xray"]["ok"] = False
    status.write_status(rig.paths, snapshot)
    assert not any(row.get("responding") for row in user.state()["servers"])


def test_current_feed_wins_over_old_core_but_incomplete_feed_can_fall_back(rig, user):
    path = engine.inventory_file(rig.paths)
    active, removed, retained, *_ = engine.load_inventory(rig.paths)
    retained["skip"] = "retained"
    saved = {"complete": True, "servers": [active, retained]}
    atomic_write_json(path, saved)
    assert [row["name"] for row in user.state()["servers"]] == [active["name"]]
    atomic_write_json(path, dict(saved, complete=False))
    assert {row["name"] for row in user.state()["servers"]} == {active["name"], removed["name"]}
