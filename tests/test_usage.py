"""Учёт расхода трафика (usage.py): таблица учёта nftables и разбор её счётчиков, разницы
отсчётов со сбросами, запись по дням, сводка для панели и `xgw traffic`."""

import datetime
import json
import sqlite3
from contextlib import closing
from urllib.parse import quote

import pytest

from xgw import usage
from xgw.config import Config
from xgw.generator import builder
from xgw.model import raw_to_node
from xgw.net import cmd, dnsmasq
from xgw.parsers.common import parse_links_text
from xgw.paths import Paths
from xgw.store import Store

UUID = "0b6a2a3c-1d2e-4f50-8a9b-0c1d2e3f4a5b"
NOW = 1_800_000_000.0
PHONE = "aa:bb:cc:00:11:22"


@pytest.fixture()
def paths(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    found = Paths.from_env()
    found.ensure()
    return found


def _node(host: str, name: str, source: str):
    link = f"vless://{UUID}@{host}:443?security=tls&sni=a.example.com&type=tcp#{quote(name)}"
    raws, _meta, _warnings = parse_links_text(link, source)
    return raw_to_node(raws[0], source)


def _nft_json(ups: dict, downs: dict, wan_in: int, wan_out: int) -> str:
    def elems(found: dict) -> list:
        return [{"elem": {"val": ip, "timeout": 86400, "expires": 86000,
                          "counter": {"packets": 1, "bytes": value}}}
                for ip, value in found.items()]

    return json.dumps({"nftables": [
        {"metainfo": {"version": "1.0.9", "json_schema_version": 1}},
        {"table": {"family": "ip", "name": usage.TABLE, "handle": 1}},
        {"set": {"family": "ip", "name": "dev_up", "table": usage.TABLE, "type": "ipv4_addr",
                 "flags": ["dynamic", "timeout"], "elem": elems(ups)}},
        {"set": {"family": "ip", "name": "dev_down", "table": usage.TABLE, "type": "ipv4_addr",
                 "flags": ["dynamic", "timeout"], "elem": elems(downs)}},
        {"counter": {"family": "ip", "name": "wan_in", "table": usage.TABLE, "packets": 9,
                     "bytes": wan_in}},
        {"counter": {"family": "ip", "name": "wan_out", "table": usage.TABLE, "packets": 9,
                     "bytes": wan_out}},
    ]})


class _Nft:
    """Подставной nft: таблицу учёта запоминает, её счётчики отдаёт из listing."""

    def __init__(self):
        self.loads: list[str] = []
        self.accounting_calls: list[str] = []
        self.listing = ""
        self.listing_error: cmd.CommandError | None = None
        self.install_error: cmd.CommandError | None = None
        self.routes = "[]"
        self.route_error: cmd.CommandError | None = None

    def __call__(self, argv, *, input=None, timeout=15.0, check=True):
        if argv == ["ip", "-j", "route", "show", "default"]:
            if self.route_error is not None:
                raise self.route_error
            return self.routes
        if argv[:3] == ["nft", "-f", "-"]:
            self.accounting_calls.append("load")
            if self.install_error is not None:
                raise self.install_error
            self.loads.append(input)
            return ""
        if argv[:5] == ["nft", "-j", "list", "table", "ip"]:
            self.accounting_calls.append("read")
            if self.listing_error is not None:
                raise self.listing_error
            return self.listing
        raise AssertionError(f"неожиданная команда: {argv}")


def test_accounting_table_counts_devices_and_wan():
    """Своя таблица ip xgw_acct: наборы со счётчиком на адрес устройства (от LAN и в LAN),
    счётчики WAN; только считает (policy accept). Разбор JSON nft — по адресам и именам."""
    text = usage.render("lan0", "192.168.50.0/24", "wan0")
    assert text.startswith("table ip xgw_acct\ndelete table ip xgw_acct\n")
    assert 'iifname "lan0" ip saddr 192.168.50.0/24 update @dev_up { ip saddr counter }' in text
    assert 'oifname "lan0" ip daddr 192.168.50.0/24 update @dev_down { ip daddr counter }' in text
    assert 'iifname "wan0" counter name "wan_in"' in text
    assert 'oifname "wan0" counter name "wan_out"' in text
    assert "flags dynamic,timeout" in text and "timeout 1d" in text
    assert "hook prerouting priority -300; policy accept;" in text
    assert "hook postrouting priority 300; policy accept;" in text
    only_wan = usage.render("", "", "wan0")
    assert "dev_up" not in only_wan and "wan_out" in only_wan
    assert usage.render("", "", "") == ""
    up, down, named = usage.parse(_nft_json({"192.168.50.20": 700}, {"192.168.50.20": 9000},
                                            50, 5))
    assert up == {"192.168.50.20": 700} and down == {"192.168.50.20": 9000}
    assert named == {"wan_in": 50, "wan_out": 5}
    bare = {"nftables": [{"set": {"name": "dev_up", "elem": ["192.168.50.9"]}}]}
    assert usage.parse(json.dumps(bare)) == ({}, {}, {})
    assert [usage.size(value) for value in (850_000, 12_400_000, 3_100_000_000, 250_000_000_000)] \
        == ["850 КБ", "12,4 МБ", "3,1 ГБ", "250 ГБ"]


@pytest.mark.parametrize("broken_listing", [
    None,
    "{broken",
    '{}',
    '{"nftables":[{"counter":{"name":"wan_in","bytes":false}}]}',
], ids=["read-timeout", "invalid-json", "invalid-shape", "invalid-counter"])
def test_meter_keeps_nft_baseline_after_an_unavailable_listing(paths, broken_listing):
    cfg = Config()
    cfg.network.lan_if, cfg.network.wan_if = "lan0", "wan0"
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    ip = "192.168.50.20"
    runner = _Nft()
    meter = usage.Meter(cfg, paths, runner=runner, clock=lambda: now)

    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, {}, None, ())
        runner.listing = _nft_json({ip: 40}, {ip: 80}, 200, 100)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())

        if broken_listing is None:
            runner.listing_error = cmd.CommandError("fixture read timeout")
        else:
            runner.listing = broken_listing
        now += usage.USAGE_EVERY
        assert not meter.step(store, {}, None, ())

        runner.listing_error = None
        runner.listing = _nft_json({ip: 50}, {ip: 90}, 230, 120)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())
        assert len(runner.loads) == 1
        rows = store.usage_since(usage.today(lambda: now))
        assert sorted(rows, key=lambda row: row["kind"]) == [
            {"kind": usage.DEVICE, "key": f"ip:{ip}", "up": 50, "down": 90, "billed": 0},
            {"kind": usage.WAN, "key": usage.WAN, "up": 120, "down": 230, "billed": 0},
        ]


def test_meter_reinstalls_a_missing_nft_accounting_table(paths):
    cfg = Config()
    cfg.network.wan_if = "wan0"
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    runner = _Nft()
    meter = usage.Meter(cfg, paths, runner=runner, clock=lambda: now)

    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, {}, None, ())
        now += usage.USAGE_EVERY
        runner.listing = _nft_json({}, {}, 200, 100)
        assert meter.step(store, {}, None, ())

        now += usage.USAGE_EVERY
        runner.listing_error = cmd.CommandError("Error: No such file or directory")
        assert not meter.step(store, {}, None, ())
        runner.listing_error = None
        now += usage.USAGE_EVERY
        assert not meter.step(store, {}, None, ())
        assert len(runner.loads) == 2

        now += usage.USAGE_EVERY
        runner.listing = _nft_json({}, {}, 11, 7)
        assert meter.step(store, {}, None, ())
        assert store.usage_since(usage.today(lambda: now)) == [
            {"kind": usage.WAN, "key": usage.WAN, "up": 107, "down": 211, "billed": 0},
        ]


@pytest.mark.parametrize("broken_route", [None, "", "{broken", "{}", "[null]", '[{"dev":42}]'],
                         ids=["read-timeout", "empty-output", "invalid-json", "invalid-shape",
                              "invalid-row", "invalid-device"])
def test_meter_keeps_wan_accounting_when_route_read_fails(paths, broken_route):
    cfg = Config()
    cfg.network.lan_if, cfg.network.wan_if = "lan0", ""
    runner = _Nft()
    runner.routes = '[{"dev":"wan0"}]'
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    meter = usage.Meter(cfg, paths, runner=runner, clock=lambda: now)

    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, {}, None, ())
        assert 'iifname "wan0" counter name "wan_in"' in runner.loads[0]
        runner.listing = _nft_json({}, {}, 200, 100)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())

        if broken_route is None:
            runner.route_error = cmd.CommandError("fixture route timeout")
        else:
            runner.routes = broken_route
        runner.listing = _nft_json({}, {}, 220, 110)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())
        assert store.usage_since(usage.today(lambda: now)) == [
            {"kind": usage.WAN, "key": usage.WAN, "up": 110, "down": 220, "billed": 0},
        ]

        runner.route_error = None
        runner.routes = '[{"dev":"wan0"}]'
        runner.listing = _nft_json({}, {}, 230, 120)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())
        assert len(runner.loads) == 1
        assert store.usage_since(usage.today(lambda: now)) == [
            {"kind": usage.WAN, "key": usage.WAN, "up": 120, "down": 230, "billed": 0},
        ]


def test_meter_updates_accounting_after_a_confirmed_wan_route_change(paths):
    cfg = Config()
    cfg.network.lan_if, cfg.network.wan_if = "lan0", ""
    runner = _Nft()
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    meter = usage.Meter(cfg, paths, runner=runner, clock=lambda: now)

    with closing(Store(paths.db_file)) as store:
        runner.routes = '[{"dev":"wan0"}]'
        assert not meter.step(store, {}, None, ())
        assert 'iifname "wan0" counter name "wan_in"' in runner.loads[-1]

        now += usage.USAGE_EVERY
        runner.routes = "[]"
        assert not meter.step(store, {}, None, ())
        assert 'iifname "lan0"' in runner.loads[-1] and "wan_in" not in runner.loads[-1]

        now += usage.USAGE_EVERY
        runner.routes = '[{"dev":"ppp0"}]'
        assert not meter.step(store, {}, None, ())
        assert len(runner.loads) == 3
        assert 'iifname "ppp0" counter name "wan_in"' in runner.loads[-1]


@pytest.mark.parametrize("install_fails", [False, True], ids=["replaced", "retry"])
def test_meter_records_final_nft_sample_before_replacing_table(paths, install_fails):
    cfg = Config()
    cfg.network.lan_if, cfg.network.wan_if = "lan0", "wan0"
    ip = "192.168.50.20"
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    runner = _Nft()
    meter = usage.Meter(cfg, paths, runner=runner, clock=lambda: now)

    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, {}, None, ())
        runner.listing = _nft_json({ip: 40}, {ip: 80}, 200, 100)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())

        cfg.network.wan_if = "ppp0"
        runner.listing = _nft_json({ip: 50}, {ip: 90}, 230, 120)
        if install_fails:
            runner.install_error = cmd.CommandError("fixture install failure")
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())
        assert runner.accounting_calls[-2:] == ["read", "load"]
        assert len(runner.loads) == (1 if install_fails else 2)
        day = usage.today(lambda: now)
        assert {row["kind"]: (row["up"], row["down"]) for row in store.usage_since(day)} == {
            usage.DEVICE: (50, 90), usage.WAN: (120, 230),
        }

        if install_fails:
            runner.install_error = None
            now += usage.USAGE_EVERY
            assert not meter.step(store, {}, None, ())  # Тот же отсчёт уже записан.
            assert runner.accounting_calls[-2:] == ["read", "load"]

        assert len(runner.loads) == 2
        assert 'iifname "ppp0" counter name "wan_in"' in runner.loads[-1]
        runner.listing = _nft_json({ip: 12}, {ip: 21}, 11, 7)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())
        assert {row["kind"]: (row["up"], row["down"]) for row in store.usage_since(day)} == {
            usage.DEVICE: (62, 111), usage.WAN: (127, 241),
        }


def test_meter_keeps_the_sample_day_when_nft_replacement_crosses_midnight(paths):
    cfg = Config()
    cfg.network.wan_if = "wan0"
    midnight = datetime.datetime(2026, 12, 12).timestamp()
    now = midnight - 122
    runner = _Nft()

    def run(argv, *, input=None):
        nonlocal now
        output = runner(argv, input=input)
        if input and 'iifname "ppp0"' in input:
            now = midnight + 2
        return output

    meter = usage.Meter(cfg, paths, runner=run, clock=lambda: now)
    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, {}, None, ())
        runner.listing = _nft_json({}, {}, 200, 100)
        now = midnight - 62
        assert meter.step(store, {}, None, ())

        cfg.network.wan_if = "ppp0"
        runner.listing = _nft_json({}, {}, 230, 120)
        now = midnight - 2
        assert meter.step(store, {}, None, ())
        assert now == midnight + 2

        runner.listing = _nft_json({}, {}, 11, 7)
        now = midnight + 62
        assert meter.step(store, {}, None, ())
        rows = store.usage_by_day("2026-12-11", through="2026-12-12")
        assert sorted((row["day"], row["up"], row["down"]) for row in rows) == [
            ("2026-12-11", 120, 230), ("2026-12-12", 7, 11),
        ]


@pytest.mark.parametrize("remove_fails", [False, True], ids=["removed", "retry"])
def test_meter_records_final_sample_when_last_accounting_interface_disappears(paths, remove_fails):
    cfg = Config()
    cfg.network.lan_if, cfg.network.wan_if = "", ""
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    runner = _Nft()
    meter = usage.Meter(cfg, paths, runner=runner, clock=lambda: now)

    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, {}, None, ())  # Пустой маршрут при запуске.
        assert runner.accounting_calls == []

        runner.routes = '[{"dev":"wan0"}]'
        now += usage.USAGE_EVERY
        assert not meter.step(store, {}, None, ())
        assert 'iifname "wan0" counter name "wan_in"' in runner.loads[-1]
        runner.listing = _nft_json({}, {}, 200, 100)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())

        runner.routes = "[]"
        runner.listing = _nft_json({}, {}, 230, 120)
        if remove_fails:
            runner.install_error = cmd.CommandError("fixture removal failure")
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())
        assert runner.accounting_calls[-2:] == ["read", "load"]
        assert len(runner.loads) == (1 if remove_fails else 2)

        if remove_fails:
            runner.install_error = None
            now += usage.USAGE_EVERY
            assert not meter.step(store, {}, None, ())
            assert runner.accounting_calls[-2:] == ["read", "load"]

        assert runner.loads[-1] == f"table ip {usage.TABLE}\ndelete table ip {usage.TABLE}\n"
        assert len(runner.loads) == 2
        day = usage.today(lambda: now)
        assert store.usage_since(day) == [
            {"kind": usage.WAN, "key": usage.WAN, "up": 120, "down": 230, "billed": 0},
        ]
        calls = list(runner.accounting_calls)
        now += usage.USAGE_EVERY
        assert not meter.step(store, {}, None, ())
        assert runner.accounting_calls == calls

        runner.routes = '[{"dev":"ppp0"}]'
        now += usage.USAGE_EVERY
        assert not meter.step(store, {}, None, ())
        assert 'iifname "ppp0" counter name "wan_in"' in runner.loads[-1]
        runner.listing = _nft_json({}, {}, 11, 7)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ())
        assert store.usage_since(day) == [
            {"kind": usage.WAN, "key": usage.WAN, "up": 127, "down": 241, "billed": 0},
        ]


def test_meter_writes_deltas_by_device_subscription_and_exit(paths):
    """Первый отсчёт — база; дальше — разницы. Сброс (перезапуск Xray, пересозданный элемент
    набора) — разница равна самому значению. Устройство — по MAC из аренды; подписка — по
    серверу тега, учтено подпиской — с множителем (x10); pool-* — бесплатные, direct —
    напрямую, служебные теги не считаются. Сводка: «шлюз и служебное» = WAN − устройства."""
    cfg = Config()
    cfg.network.lan_if, cfg.network.wan_if = "lan0", "wan0"
    dnsmasq.leases_path(paths).write_text(f"1900000000 {PHONE} 192.168.50.20 phone *\n",
                                          encoding="utf-8")
    nodes = [_node("203.0.113.10", "DE x10", "main"), _node("203.0.113.11", "NL", "second")]
    applied = builder.build(cfg, builder.Selection(members=nodes), hosts={}).config
    tags = {info.fingerprint: info.tag for info in builder.applied_nodes(applied, nodes)}
    ten, one = tags[nodes[0].fingerprint], tags[nodes[1].fingerprint]

    def metrics(ten_up, ten_down, one_down, pool_down, direct_down):
        return {"stats": {"outbound": {
            ten: {"uplink": ten_up, "downlink": ten_down}, one: {"uplink": 0, "downlink": one_down},
            "pool-de-aaaa": {"uplink": 0, "downlink": pool_down},
            "direct": {"uplink": 0, "downlink": direct_down},
            "dns-out": {"uplink": 999, "downlink": 999}}}}

    clock = [NOW]
    nft = _Nft()
    meter = usage.Meter(cfg, paths, runner=nft, clock=lambda: clock[0])
    store = Store(paths.db_file)
    store.add_usage("2020-01-01", [(usage.DEVICE, PHONE, 1, 1, 0)])  # старше USAGE_DAYS
    assert not meter.step(store, metrics(100, 1000, 0, 0, 0), applied, nodes)
    assert len(nft.loads) == 1 and "xgw_acct" in nft.loads[0]  # таблица учёта поставлена
    clock[0] += usage.USAGE_EVERY - 1
    # Счётчики Xray — каждый шаг (копятся до записи), nftables и запись — раз в минуту.
    assert not meter.step(store, metrics(150, 1500, 0, 0, 0), applied, nodes)
    assert store.usage_since("2000-01-01") == []  # до записи ничего; старое убрано сразу
    clock[0] = NOW + usage.USAGE_EVERY
    nft.listing = _nft_json({"192.168.50.20": 1000}, {"192.168.50.20": 5000}, 8000, 3000)
    assert meter.step(store, metrics(300, 2000, 400, 700, 60), applied, nodes)
    clock[0] = NOW + 2 * usage.USAGE_EVERY
    nft.listing = _nft_json({"192.168.50.20": 10}, {"192.168.50.20": 5100}, 8100, 3050)
    assert meter.step(store, metrics(50, 70, 450, 700, 60), applied, nodes)  # Xray перезапущен
    assert len(nft.loads) == 1  # таблица та же — не перезаписывается
    day = usage.today(lambda: clock[0])
    rows = {(row["kind"], row["key"]): (row["up"], row["down"], row["billed"])
            for row in store.usage_since(day)}
    assert rows == {
        (usage.DEVICE, PHONE): (1010, 5100, 0),
        (usage.WAN, usage.WAN): (3050, 8100, 0),
        (usage.SUB, "main"): (250, 1070, 13_200),
        (usage.SUB, "second"): (0, 450, 450),
        (usage.POOL, usage.POOL): (0, 700, 0),
        (usage.DIRECT, usage.DIRECT): (0, 60, 0),
    }
    assert store.usage_since("2000-01-01") == store.usage_since(day)  # старое убрано
    store.set_meta("quota", json.dumps({"main": {"upload": 1_000, "download": 2_000,
                                                 "total": 100_000_000_000, "expire": 0}}))
    found = usage.report(cfg, paths, 1, clock=lambda: clock[0], store=store)
    assert found["devices"] == [{"key": PHONE, "name": "phone", "ip": "192.168.50.20",
                                 "up": 1010, "down": 5100}]
    assert found["gateway"] == {"up": 3050 - 1010, "down": 8100 - 5100}
    assert [item["name"] for item in found["subscriptions"]] == ["main", "second"]
    assert found["subscriptions"][0]["quota"]["used"] == 3_000
    assert found["subscriptions"][1]["quota"] is None
    printed = usage.text(found)
    assert "phone (192.168.50.20)" in printed and "учтено подпиской" in printed
    store.close()


def test_meter_retry_preserves_days_without_duplicate_traffic(paths):
    midnight = datetime.datetime(2026, 12, 12).timestamp()
    previous_day, current_day = "2026-12-11", "2026-12-12"
    now = midnight - 30
    meter = usage.Meter(Config(), paths, runner=None, clock=lambda: now)

    with closing(Store(paths.db_file)) as store:
        store.add_usage(previous_day, [(usage.POOL, usage.POOL, 0, 10, 0)])
        store.conn.execute(
            "CREATE TEMP TRIGGER fail_second_day BEFORE INSERT ON usage "
            "WHEN NEW.day = '2026-12-12' "
            "BEGIN SELECT RAISE(ABORT, 'fixture write failure'); END"
        )

        def step(offset, down):
            nonlocal now
            now = midnight + offset
            metrics = {"stats": {"outbound": {"pool-test": {"uplink": 0, "downlink": down}}}}
            return meter.step(store, metrics, None, ())

        assert not step(-30, 100)
        assert not step(-5, 160)
        assert not step(5, 230)
        with pytest.raises(sqlite3.IntegrityError, match="fixture write failure"):
            step(30, 270)

        assert not store.conn.in_transaction
        assert store.usage_by_day(previous_day, through=current_day) == [
            {"day": previous_day, "kind": usage.POOL, "up": 0, "down": 10},
        ]
        store.conn.execute("DROP TRIGGER fail_second_day")

        assert step(90, 300)
        assert not step(150, 300)
        rows = store.usage_by_day(previous_day, through=current_day)
        assert [(row["day"], row["down"]) for row in rows] == [
            (previous_day, 70), (current_day, 140),
        ]


def test_meter_resumes_writing_after_the_wall_clock_moves_back(paths):
    now = datetime.datetime(2026, 12, 13, 12).timestamp()
    corrected = datetime.datetime(2026, 12, 12, 12).timestamp()
    meter = usage.Meter(Config(), paths, runner=None, clock=lambda: now)

    def metrics(down):
        return {"stats": {"outbound": {"direct": {"uplink": 0, "downlink": down}}}}

    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, metrics(100), None, ())
        now += 15
        assert not meter.step(store, metrics(105), None, ())
        assert store.usage_by_day("2026-12-12") == []

        now = corrected
        assert meter.step(store, metrics(120), None, ())
        rows = store.usage_by_day("2026-12-12")
        assert sorted((row["day"], row["down"]) for row in rows) == [
            ("2026-12-12", 15), ("2026-12-13", 5),
        ]
        now += 10
        assert not meter.step(store, metrics(123), None, ())
        assert store.usage_by_day("2026-12-12", through="2026-12-12")[0]["down"] == 15
        now = corrected + usage.USAGE_EVERY
        assert meter.step(store, metrics(125), None, ())
        assert store.usage_by_day("2026-12-12", through="2026-12-12")[0]["down"] == 20


def test_meter_retries_pruning_without_replaying_written_traffic(paths):
    current = datetime.datetime(2026, 12, 12, 12)
    today = current.date().isoformat()
    oldest = current.date() - datetime.timedelta(days=usage.USAGE_DAYS)
    expired = (oldest - datetime.timedelta(days=1)).isoformat()
    now = (current - datetime.timedelta(days=1)).timestamp()
    meter = usage.Meter(Config(), paths, runner=None, clock=lambda: now)

    def metrics(down):
        return {"stats": {"outbound": {"pool-test": {"uplink": 0, "downlink": down}}}}

    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, metrics(100), None, ())
        store.add_usage(expired, [(usage.POOL, usage.POOL, 0, 9, 0)])
        store.add_usage(oldest.isoformat(), [(usage.POOL, usage.POOL, 0, 12, 0)])
        store.conn.execute(
            "CREATE TEMP TRIGGER fail_prune BEFORE DELETE ON usage "
            "BEGIN SELECT RAISE(ABORT, 'fixture prune failure'); END"
        )
        now = current.timestamp()
        with pytest.raises(sqlite3.IntegrityError, match="fixture prune failure"):
            meter.step(store, metrics(130), None, ())

        rows = store.usage_by_day(expired)
        assert sorted((row["day"], row["down"]) for row in rows) == [
            (expired, 9), (oldest.isoformat(), 12), (today, 30),
        ]
        store.conn.execute("DROP TRIGGER fail_prune")
        now += usage.USAGE_EVERY
        assert not meter.step(store, metrics(130), None, ())
        rows = store.usage_by_day(expired)
        assert sorted((row["day"], row["down"]) for row in rows) == [
            (oldest.isoformat(), 12), (today, 30),
        ]


@pytest.mark.parametrize("failed_table", ["usage", "meta"])
def test_meter_retries_device_labels_after_the_device_goes_offline(paths, failed_table):
    cfg = Config()
    cfg.network.lan_if, cfg.network.wan_if = "lan0", "wan0"
    ip = "192.168.50.20"
    dnsmasq.leases_path(paths).write_text(f"1900000000 {PHONE} {ip} phone *\n", encoding="utf-8")
    saved_labels = {"old-device": {"name": "station", "ip": "192.168.50.30"}}
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    day = usage.today(lambda: now)
    nft = _Nft()
    meter = usage.Meter(cfg, paths, runner=nft, clock=lambda: now)

    with closing(Store(paths.db_file)) as store:
        store.set_meta(usage.LABELS_META, json.dumps(saved_labels))
        assert not meter.step(store, {}, None, ())  # создание таблицы на первом шаге
        store.conn.execute(
            f"CREATE TEMP TRIGGER fail_sample BEFORE INSERT ON {failed_table} "
            "BEGIN SELECT RAISE(ABORT, 'fixture write failure'); END"
        )
        nft.listing = _nft_json({ip: 7}, {ip: 11}, 0, 0)
        now += usage.USAGE_EVERY
        with pytest.raises(sqlite3.IntegrityError, match="fixture write failure"):
            meter.step(store, {}, None, ())
        assert json.loads(store.get_meta(usage.LABELS_META)) == saved_labels
        assert bool(store.usage_since(day)) == (failed_table == "meta")
        store.conn.execute("DROP TRIGGER fail_sample")

        nft.listing = _nft_json({}, {}, 0, 0)
        now += usage.USAGE_EVERY
        assert meter.step(store, {}, None, ()) == (failed_table == "usage")
        now += usage.USAGE_EVERY
        assert not meter.step(store, {}, None, ())
        assert json.loads(store.get_meta(usage.LABELS_META)) == {
            **saved_labels, PHONE: {"name": "phone", "ip": ip},
        }
        assert usage.report(cfg, paths, 1, clock=lambda: now)["devices"] == [
            {"key": PHONE, "name": "phone", "ip": ip, "up": 7, "down": 11},
        ]


def test_meter_replaces_device_labels_after_a_decoder_error(paths, monkeypatch):
    failed_data = '{"sample":"unreadable"}'
    decode = json.loads

    def decode_labels(raw, *args, **kwargs):
        if raw == failed_data:
            raise RecursionError("injected decoder failure")
        return decode(raw, *args, **kwargs)

    monkeypatch.setattr(json, "loads", decode_labels)
    labels = {PHONE: {"name": "phone", "ip": "192.168.50.20"}}
    dnsmasq.leases_path(paths).write_text(
        f"1900000000 {PHONE} 192.168.50.20 phone *\n", encoding="utf-8",
    )
    cfg = Config()
    cfg.network.lan_if, cfg.network.wan_if = "lan0", "wan0"
    now = NOW
    runner = _Nft()
    meter = usage.Meter(cfg, paths, runner=runner, clock=lambda: now)
    with closing(Store(paths.db_file)) as store:
        store.set_meta(usage.LABELS_META, failed_data)
        assert not meter.step(store, {}, None, ())
        runner.listing = _nft_json({"192.168.50.20": 0}, {}, 0, 0)
        now += usage.USAGE_EVERY
        assert not meter.step(store, {}, None, ())
        assert json.loads(store.get_meta(usage.LABELS_META)) == labels


@pytest.mark.parametrize("layout", ["missing", "empty_legacy", "usage_legacy"])
def test_report_reads_without_creating_or_migrating_state(paths, layout):
    day = usage.today(lambda: NOW)
    if layout == "empty_legacy":
        paths.db_file.touch()
    elif layout == "usage_legacy":
        with closing(sqlite3.connect(paths.db_file)) as db, db:
            db.execute("CREATE TABLE usage (day, kind, key, up, down, billed)")
            tomorrow = (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()
            db.executemany("INSERT INTO usage VALUES (?, ?, ?, ?, ?, ?)", [
                (day, usage.WAN, usage.WAN, 4, 8, 0),
                (tomorrow, usage.WAN, usage.WAN, 7, 11, 0),
            ])
    before = paths.db_file.read_bytes() if layout != "missing" else None
    result = usage.report(Config(), paths, 1, clock=lambda: NOW)
    assert result["wan"] == ({"up": 4, "down": 8} if layout == "usage_legacy" else None)
    assert result["devices"] == result["subscriptions"] == []
    if layout == "missing":
        assert not paths.db_file.exists()
    else:
        assert paths.db_file.read_bytes() == before


def test_report_reads_traffic_and_quota_from_one_snapshot(paths, monkeypatch):
    day = usage.today(lambda: NOW)
    quota = {"main": {"upload": 5, "download": 10, "total": 100}}
    with closing(Store(paths.db_file)) as writer:
        assert writer.conn.execute("PRAGMA journal_mode = WAL").fetchone()[0] == "wal"
        writer.add_usage(day, [(usage.SUB, "main", 5, 10, 15)])
        writer.set_meta("quota", json.dumps(quota))
        read_usage = Store.usage_since

        def append_after_read(reader, since, *, through):
            assert since == through == day
            rows = read_usage(reader, since, through=through)
            assert reader.conn.in_transaction
            with pytest.raises(sqlite3.OperationalError, match="readonly"):
                reader.conn.execute("UPDATE meta SET value = 'unexpected'")
            with writer.conn:
                writer.conn.execute("UPDATE usage SET down = 30 WHERE key = 'main'")
                quota["main"]["download"] = 30
                writer.conn.execute("UPDATE meta SET value = ? WHERE key = 'quota'",
                                    (json.dumps(quota),))
            return rows

        with monkeypatch.context() as patch:
            patch.setattr(Store, "usage_since", append_after_read)
            first = usage.report(Config(), paths, 1, clock=lambda: NOW)
        second = usage.report(Config(), paths, 1, clock=lambda: NOW)

    before, after = first["subscriptions"][0], second["subscriptions"][0]
    assert (before["down"], before["quota"]["used"]) == (10, 15)
    assert (after["down"], after["quota"]["used"]) == (30, 35)


def test_report_reads_labels_and_quotas_independently(paths):
    day = usage.today(lambda: NOW)
    labels = json.dumps({PHONE: {"name": "телефон", "ip": "192.168.50.20"}})
    quotas = json.dumps({"main": {"upload": "8", "download": "4", "total": "100"}})
    with closing(Store(paths.db_file)) as writer:
        writer.add_usage(day, [(usage.DEVICE, PHONE, 5, 15, 0), (usage.SUB, "main", 5, 15, 20)])
        writer.set_meta(usage.LABELS_META, "[" * 10000 + "]" * 10000)
        writer.set_meta("quota", quotas)
        no_label = usage.report(Config(), paths, 1, clock=lambda: NOW)
        assert no_label["devices"][0]["name"] == ""
        assert no_label["subscriptions"][0]["quota"] == {"used": 12, "total": 100, "expire": 0}

        writer.set_meta(usage.LABELS_META, labels)
        writer.set_meta("quota", "{")
        no_quota = usage.report(Config(), paths, 1, clock=lambda: NOW)
        assert no_quota["devices"][0]["name"] == "телефон"
        assert no_quota["subscriptions"][0]["quota"] is None
        assert no_quota["devices_total"] == no_label["devices_total"] == {"up": 5, "down": 15}
        assert writer.get_meta(usage.LABELS_META) == labels
        assert writer.get_meta("quota") == "{"


def test_meter_keeps_traffic_of_an_outbound_removed_between_writes(paths):
    """Отчёт usage: 26,8 МБ из 30 у подписки. Сервер пересобрали между записями — его outbound и
    счётчик пропали; отсчёт на каждом шаге демона успел взять его трафик."""
    clock = [NOW]
    meter = usage.Meter(Config(), paths, runner=None, clock=lambda: clock[0])
    store = Store(paths.db_file)
    meter.step(store, {"stats": {"outbound": {"direct": {"uplink": 0, "downlink": 0}}}}, None, ())
    clock[0] += 30
    meter.step(store, {"stats": {"outbound": {"direct": {"uplink": 0, "downlink": 500}}}},
               None, ())
    clock[0] += usage.USAGE_EVERY
    assert meter.step(store, {"stats": {"outbound": {}}}, None, ())  # outbound убран
    assert store.usage_since("2000-01-01") == [
        {"kind": usage.DIRECT, "key": usage.DIRECT, "up": 0, "down": 500, "billed": 0}]
    store.close()


@pytest.mark.parametrize(("gap", "recovered", "expected"), [
    ({}, 125, 25),
    ({"stats": {}}, 125, 25),
    ({"stats": {"outbound": []}}, 125, 25),
    ({"stats": {"outbound": {}}}, 125, 125),
    ({}, 4, 4),
], ids=["unavailable", "no-counters", "malformed", "outbound-removed", "counter-reset"])
def test_meter_distinguishes_a_missing_snapshot_from_an_empty_snapshot(
    paths, gap, recovered, expected,
):
    clock = [NOW]
    meter = usage.Meter(Config(), paths, runner=None, clock=lambda: clock[0])

    def snapshot(down):
        return {"stats": {"outbound": {"direct": {"uplink": 0, "downlink": down}}}}

    store = Store(paths.db_file)
    try:
        assert not meter.step(store, snapshot(100), None, ())
        clock[0] += usage.USAGE_EVERY
        assert not meter.step(store, gap, None, ())
        clock[0] += usage.USAGE_EVERY
        assert meter.step(store, snapshot(recovered), None, ())
        assert store.usage_since("2000-01-01") == [
            {"kind": usage.DIRECT, "key": usage.DIRECT, "up": 0, "down": expected, "billed": 0}
        ]
    finally:
        store.close()


@pytest.mark.parametrize(("partial", "sampled_up"), [
    ({"uplink": 12}, 2),
    ({"uplink": 12, "downlink": "invalid"}, 2),
    ({"uplink": 12, "downlink": -1}, 2),
    ({"uplink": 12, "downlink": True}, 2),
    (None, 0),
], ids=["missing", "invalid", "negative", "boolean", "no-row-data"])
def test_meter_keeps_last_counter_when_one_reading_is_unavailable(paths, partial, sampled_up):
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    day = usage.today(lambda: now)
    meter = usage.Meter(Config(), paths, runner=None, clock=lambda: now)

    def snapshot(row):
        return {"stats": {"outbound": {"direct": row}}}

    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, snapshot({"uplink": 10, "downlink": 100}), None, ())
        now += usage.USAGE_EVERY
        assert meter.step(store, snapshot(partial), None, ()) == bool(sampled_up)
        intermediate = store.usage_since(day)
        assert sum(row["up"] for row in intermediate) == sampled_up
        assert sum(row["down"] for row in intermediate) == 0

        now += usage.USAGE_EVERY
        assert meter.step(store, snapshot({"uplink": 15, "downlink": 125}), None, ())
        assert store.usage_since(day) == [
            {"kind": usage.DIRECT, "key": usage.DIRECT, "up": 5, "down": 25, "billed": 0},
        ]


def test_meter_uses_first_valid_reading_as_baseline_for_an_unavailable_direction(paths):
    now = datetime.datetime(2026, 12, 12, 12).timestamp()
    day = usage.today(lambda: now)
    meter = usage.Meter(Config(), paths, runner=None, clock=lambda: now)

    def snapshot(row):
        return {"stats": {"outbound": {"direct": row}}}

    with closing(Store(paths.db_file)) as store:
        assert not meter.step(store, snapshot({"uplink": 10}), None, ())
        now += usage.USAGE_EVERY
        assert not meter.step(store, snapshot({"uplink": 10, "downlink": 100}), None, ())
        now += usage.USAGE_EVERY
        assert meter.step(store, snapshot({"uplink": 10, "downlink": 125}), None, ())
        assert store.usage_since(day) == [
            {"kind": usage.DIRECT, "key": usage.DIRECT, "up": 0, "down": 25, "billed": 0},
        ]


def test_meter_without_nftables_counts_only_xray(paths):
    """Демон без перехвата (и тесты демона) nft не запускает: только счётчики Xray."""
    cfg = Config()
    cfg.network.lan_if, cfg.network.wan_if = "lan0", "wan0"
    clock = [NOW]
    meter = usage.Meter(cfg, paths, runner=None, clock=lambda: clock[0])
    store = Store(paths.db_file)
    out = {"stats": {"outbound": {"direct": {"uplink": 1, "downlink": 2}}}}
    meter.step(store, out, None, ())
    clock[0] += usage.USAGE_EVERY
    out = {"stats": {"outbound": {"direct": {"uplink": 11, "downlink": 32}}}}
    assert meter.step(store, out, None, ())
    assert store.usage_since("2000-01-01") == [
        {"kind": usage.DIRECT, "key": usage.DIRECT, "up": 10, "down": 30, "billed": 0}]
    store.close()
