"""Веха М2б.1: устройство через бесплатный пул — допуск серверов пула, балансировщик «pool» в
рабочем конфиге, «закрыто» без серверов, выбор в панели и закреплённый сервер у демона."""

import json
import logging
import threading
import time
from types import SimpleNamespace

import pytest

from xgw import actions, engine, managed
from xgw.config import Config
from xgw.freepool import pool, providers, traffic, wan_epoch
from xgw.freepool import stats as poolstats
from xgw.freepool.models import ProviderResult, Status
from xgw.freepool.store import SOURCE_LEASE, PoolStore
from xgw.generator import builder, diff
from xgw.model import raw_to_node
from xgw.parsers.common import parse_links_text
from xgw.paths import Paths, atomic_write_bytes, atomic_write_json

LOG = logging.getLogger("test")
NOW = 1_800_000_000.0
DEVICE = "192.168.50.120"
UUID = "0b6a2a3c-1d2e-4f50-8a9b-0c1d2e3f4a5b"


def _link(host: str, name: str) -> str:
    return (f"vless://{UUID}@{host}:443?security=tls&sni=a.example.com&type=tcp"
            f"#{name}")


LINKS = {
    "fast": _link("198.51.100.21", "fast"),
    "slow": _link("198.51.100.22", "slow"),
    "ok": _link("198.51.100.23", "ok"),
    "named": _link("srv.example.com", "named"),
    "stale": _link("198.51.100.24", "stale"),
    "us": _link("198.51.100.25", "us"),
    "dead": _link("198.51.100.26", "dead"),
}


@pytest.fixture()
def paths(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    found = Paths.from_env()
    found.ensure()
    return found


def _cfg(mode: str = "observe") -> Config:
    cfg = Config()
    cfg.free_pool.mode = mode
    cfg.free_pool.providers = [providers.MAHDIBLAND]
    cfg.managed.routes = {DEVICE: managed.POOL_ROUTE}
    return cfg


def _pool(paths) -> dict[str, str]:
    """Снимок списка и итоги проверок: имя → id варианта."""
    result = providers.parse_link_list(providers.MAHDIBLAND, [("u", "\n".join(LINKS.values()))],
                                       now=NOW)
    store = PoolStore(paths)
    store.commit(ProviderResult(providers.MAHDIBLAND, Status.SUCCESS, variants=result.variants,
                                retrieved_at=NOW, complete_response=True))
    ids = {variant.name.split()[-1]: variant.variant_id for variant in result.variants}
    record = {"checked_at": NOW - 600, "verdict": "OK", "seconds": 1.0, "bytes": 100_000,
              "egress_country": "DE", "backend": "xray", "provider": providers.MAHDIBLAND}
    store.save_candidates({
        ids["fast"]: {**record, "bytes": 900_000},
        ids["slow"]: {**record, "verdict": "SLOW", "bytes": 2_000_000},
        ids["ok"]: record,
        ids["named"]: record,
        ids["stale"]: {**record, "checked_at": NOW - traffic.FRESH - 1},
        ids["us"]: {**record, "egress_country": "US"},
        ids["dead"]: {**record, "verdict": "TIMEOUT"},
    })
    return ids


def test_admitted_are_fresh_working_servers_of_the_region_with_an_address(paths):
    """Допуск — только по своей свежей проверке шлюза и стране выхода в регионе; сервер с
    именем вместо адреса пока не допускается (его имя Xray до перезапуска разрешал бы своим
    DNS). Порядок — OK раньше SLOW, затем скорость проверки."""
    ids = _pool(paths)
    found = traffic.admitted(_cfg(), paths, NOW)
    assert [item.node.fingerprint for item in found] == [ids["fast"], ids["ok"], ids["slow"]]
    node = found[0].node
    assert (node.country, node.source, node.address) == ("de", "pool:mahdibland",
                                                         "198.51.100.21")
    assert traffic.admitted(_cfg("off"), paths, NOW) == []


def test_panel_rows_tell_why_a_pool_server_is_not_admitted(paths):
    """Вкладка «Бесплатные серверы»: строка на каждый сервер пула с итогом проверки и причиной,
    по которой он не допущен; допущенные — те же, что у admitted; ссылок и ключей в строках нет."""
    ids = _pool(paths)
    rows = {row["id"]: row for row in pool.server_rows(_cfg(), paths, NOW)}
    assert set(rows) == set(ids.values())
    admitted = {item.node.fingerprint for item in traffic.admitted(_cfg(), paths, NOW)}
    assert {key for key, row in rows.items() if not row["why"]} == admitted
    why = {name: rows[key]["why"] for name, key in ids.items()}
    assert "имя" in why["named"] and "старше 3 ч" in why["stale"]
    assert "US" in why["us"] and why["dead"] == "последняя проверка не прошла"
    fast = rows[ids["fast"]]
    assert (fast["country"], fast["egress"], fast["verdict"], fast["delay_ms"]) == ("DE", True,
                                                                                   "OK", 1000)
    assert fast["next_at"] == NOW - 600 + pool.LIST_CHECK_EVERY
    assert rows[ids["dead"]]["delay_ms"] is None
    assert UUID not in str(rows) and "outbound" not in str(rows)
    assert pool.server_rows(_cfg("off"), paths, NOW) == []


def test_panel_rows_keep_servers_with_invalid_measurements(paths):
    ids = _pool(paths)
    store = PoolStore(paths)
    records = store.candidates()
    records[ids["fast"]].update(seconds="1e308", connect_seconds="NaN")
    records[ids["ok"]].update(seconds={"old": 1}, connect_seconds="0.4")
    store.save_candidates(records)
    rows = {row["id"]: row for row in pool.server_rows(_cfg(), paths, NOW)}
    assert set(rows) == set(ids.values())
    assert rows[ids["fast"]]["verdict"] == "OK"
    assert rows[ids["fast"]]["delay_ms"] is None and rows[ids["fast"]]["connect_s"] is None
    assert rows[ids["ok"]]["delay_ms"] is None and rows[ids["ok"]]["connect_s"] == 0.4
    assert rows[ids["slow"]]["delay_ms"] == 1000


def test_pool_member_keeps_its_place_with_an_old_check(paths):
    """Восстановление (М3): сервер, уже стоящий в «pool», допущен со старой удачной проверкой до
    traffic.KEEP — после сна шлюза устройства не закрываются, пока проверки догоняют; новый
    сервер с такой же проверкой — нет."""
    ids = _pool(paths)
    member = ids["stale"][:8]
    assert ids["stale"] not in {item.node.fingerprint
                                for item in traffic.admitted(_cfg(), paths, NOW)}
    kept = traffic.admitted(_cfg(), paths, NOW, members={member})
    assert ids["stale"] in {item.node.fingerprint for item in kept}
    later = NOW - traffic.FRESH - 1 + traffic.KEEP + 1
    assert ids["stale"] not in {item.node.fingerprint for item in traffic.admitted(
        _cfg(), paths, later, members={member})}
    variant = next(item for item in PoolStore(paths).variants(providers.MAHDIBLAND)
                   if item.variant_id == ids["stale"])
    record = PoolStore(paths).candidates()[ids["stale"]]
    assert traffic.refusal(_cfg(), variant, record, later, catalog_fresh=True, member=True) == (
        "проверка старше 24 ч — ждёт новой")


def test_catalog_lease_blocks_new_exits_until_catalog_is_accepted(paths, monkeypatch):
    ids = _pool(paths)
    cfg = _cfg()
    store = PoolStore(paths)
    source = providers.MAHDIBLAND
    expires = NOW + SOURCE_LEASE
    clock = [expires - 1]
    checker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    variants = {item.variant_id: item for item in store.variants(source)}
    working = [ids["fast"], ids["ok"]]
    for key in working:
        checker._record(variants[key], pool.probing.Outcome("OK", 1.0, 600_000, "DE"))

    found = traffic.admitted(cfg, paths, clock[0])
    assert {item.node.fingerprint for item in found} == set(working)
    clock[0] = expires
    assert not store.commit(ProviderResult(source, Status.RATE_LIMITED, retrieved_at=expires))
    checker._record(variants[ids["ok"]], pool.probing.Outcome("OK", 1.0, 600_000, "DE"))
    assert traffic.admitted(cfg, paths, expires) == []
    summary = checker.summary()
    assert summary["sources"][0]["stale"] and summary["ready"] == 0
    assert summary["retain_active_on_catalog_stale"] is True
    report = traffic.candidate_report(cfg, paths, expires)
    assert report["eligible"] == 0 and report["by_reason"]["catalog_stale"] == 2
    rows = {row["id"]: row for row in pool.server_rows(cfg, paths, expires)}
    assert rows[ids["ok"]]["why"] == traffic.ADMISSION_TEXT[traffic.Admission.CATALOG_STALE]
    assert traffic.pin_gone(cfg, paths, ids["ok"]) == ""

    monkeypatch.setattr(engine.time, "time", lambda: clock[0])
    applied = {"outbounds": [{"tag": f"pool-de-{ids['fast'][:8]}"}]}

    def composed():
        servers, _hosts = engine._pool_servers(
            cfg, paths, engine.Inventory(), applied, None, LOG, active=True,
        )
        return {item.node.fingerprint for item in servers}

    assert composed() == {ids["fast"]}
    cfg.free_pool.retain_active_on_catalog_stale = False
    assert composed() == set()
    cfg.free_pool.retain_active_on_catalog_stale = True
    clock[0] += traffic.FRESH + 1
    assert composed() == set()

    assert store.commit(ProviderResult(source, Status.PARTIAL, list(variants.values()), clock[0]))
    checker._record(variants[ids["ok"]], pool.probing.Outcome("OK", 1.0, 600_000, "DE"))
    assert {item.node.fingerprint for item in traffic.admitted(cfg, paths, clock[0])} == {ids["ok"]}
    assert not checker.summary()["sources"][0]["stale"]


@pytest.mark.parametrize("timestamp", [None, True, "broken", 0, float("inf"), NOW + 1])
def test_catalog_lease_requires_valid_source_timestamp(paths, timestamp):
    _pool(paths)
    store = PoolStore(paths)
    source = providers.MAHDIBLAND
    snap = store.snapshot(source)
    snap.pop("snapshot_sha256")  # совместимость с прежними снимками без контрольной суммы
    snap["retrieved_at"] = timestamp
    atomic_write_json(store.snapshot_path(source), snap, mode=0o600)
    assert traffic.admitted(_cfg(), paths, NOW) == []
    assert pool.source_rows(_cfg(), store, NOW)[0]["stale"] is True


def test_region_evidence_expires_independently_of_recent_downloads(paths):
    ids = _pool(paths)
    cfg = _cfg()
    clock = [NOW]
    worker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    key = ids["fast"]
    variant = next(item for item in worker.variants() if item.variant_id == key)
    worker._record(variant, pool.probing.Outcome("OK", 0.5, 500_000, "DE"))
    expiry = NOW + cfg.free_pool.geo_ttl_seconds
    clock[0] = expiry - 1
    worker._record(variant, pool.probing.Outcome("OK", 0.5, 500_000))
    record = worker.store.candidates()[key]
    assert (record["checked_at"], record["geo_checked_at"], record["egress_country"]) == (
        expiry - 1, NOW, "DE",
    )
    assert key in {item.variant.variant_id for item in traffic.admitted(cfg, paths, clock[0])}
    clock[0] = expiry
    worker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    assert traffic.admitted(cfg, paths, expiry, members={key[:8]}) == []
    assert traffic.candidate_report(cfg, paths, expiry)["by_reason"]["region_evidence_expired"] == 1
    row = next(row for row in pool.server_rows(cfg, paths, expiry) if row["id"] == key)
    assert row["verdict"] == "OK" and not row["egress"] and "истёк" in row["why"]
    assert not traffic.pin_gone(cfg, paths, key, now=expiry)
    worker._record(variant, pool.probing.Outcome("OK", 0.5, 500_000, "DE"))
    assert [item.variant.variant_id for item in traffic.admitted(cfg, paths, expiry)] == [key]


def test_region_evidence_invalidates_on_trace_conflict_or_changed_address(paths):
    ids = _pool(paths)
    cfg = _cfg()
    clock = [NOW]
    worker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    key = ids["fast"]
    variant = next(item for item in worker.variants() if item.variant_id == key)

    def evidence(body):
        item = pool.probing.Outcome("OK", 0.5, 500_000)
        pool.probing._trace_evidence(item, body)
        worker._record(variant, item)
        clock[0] += 1
        return worker.store.candidates()[key]

    first = evidence(b"ip=8.8.8.8\nloc=DE\n")
    assert first["geo_checked_at"] == NOW and "8.8.8.8" not in str(first)
    same = evidence(b"ip=8.8.8.8\n")
    assert same["geo_checked_at"] == NOW
    changed = evidence(b"ip=9.9.9.9\n")
    assert changed["geo_checked_at"] == 0 and changed["egress_ip_key"] != first["egress_ip_key"]
    conflict = evidence(b"ip=9.9.9.9\nloc=DE\nloc=US\n")
    assert conflict["geo_conflict"] and not conflict["egress_country"]
    assert traffic.candidate_report(cfg, paths, clock[0])["by_reason"]["egress_conflict"] == 1
    evidence(b"ip=9.9.9.9\nloc=US\n")
    assert traffic.refusal(cfg, variant, worker.store.candidates()[key], clock[0],
                           catalog_fresh=True) == "выход US — не в регионе EU"


def test_region_refresh_is_due_before_catalog_provider_health_interval(paths):
    cfg = _cfg()
    cfg.free_pool.providers = ["vpnbook"]
    clock = [NOW]
    worker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    catalog = providers.parse_link_list("vpnbook", [("fixture", LINKS["fast"])], now=NOW)
    [variant] = catalog.variants
    assert worker.store.commit(catalog)
    worker._record(variant, pool.probing.Outcome("OK", 0.5, 500_000, "DE"))
    due = NOW + cfg.free_pool.geo_ttl_seconds - pool.GEO_REFRESH_LEAD
    assert pool.server_rows(cfg, paths, NOW)[0]["next_at"] == due
    clock[0] = due - 1
    assert not worker.next_checks(None)
    clock[0] = due
    assert worker.next_checks(None) == [variant]


def test_pool_checks_its_servers_and_former_good_ones_first(paths):
    """Восстановление (М3): сервер «pool», который молчит у проб ядра, проверяется вне
    расписания, но не чаще URGENT_GAP; когда пора, остальные серверы «pool» и прежде пригодные
    идут раньше прочих — после перерыва допуск возвращается с них."""
    ids = _pool(paths)
    names = {key: name for name, key in ids.items()}
    clock = [NOW + 600]
    checker = pool.FreePool(_cfg(), paths, clock=lambda: clock[0])
    checker.members = frozenset({ids["fast"][:8], ids["ok"][:8]})
    checker.urgent = frozenset({ids["ok"][:8]})

    def order() -> list[str]:
        return [names[variant.variant_id] for variant in checker.next_checks(None)]

    assert order() == ["ok", "stale"]  # прочим ещё рано, «stale» — проверка старше 2 ч
    clock[0] = NOW - 600 + pool.URGENT_GAP - 1
    assert order() == ["stale"]
    clock[0] = NOW + pool.LIST_CHECK_EVERY
    found = order()
    assert found[:3] == ["ok", "fast", "stale"]
    assert set(found[3:5]) == {"slow", "named"} and set(found[5:]) == {"us", "dead"}


def test_pool_composition_keeps_applied_servers_first():
    """Сборка не перетасовывает «pool»: применённые и ещё допущенные — первыми; сервер,
    совпавший с сервером подписки, — не в пуле."""
    found = [SimpleNamespace(node=SimpleNamespace(fingerprint=name)) for name in "abcd"]
    chosen = traffic.choose(found, {"c"}, exclude={"b"}, limit=2)
    assert [item.node.fingerprint for item in chosen] == ["c", "a"]


def test_pool_server_chosen_by_hand(paths, tmp_path, monkeypatch):
    """П. 272: сервер пула, выбранный вручную на вкладке, — только из допущенных (по id или его
    началу); в состав «pool» он идёт первым, демон держит его, пока жив, а умер — сервер выбирает
    шлюз; нет его в составе — срочная сборка; «auto» — снова выбирает шлюз."""
    ids = _pool(paths)
    cfg = _cfg("on")
    cfg.managed.routes = {}
    monkeypatch.setattr("time.time", lambda: NOW)
    store = tmp_path / "panel.json"
    assert actions.set_pool_pin(paths, store, cfg, ids["dead"]).code == 2  # не допущен
    assert actions.set_pool_pin(paths, store, cfg, ids["fast"][:4]).code == 2  # короткое начало
    done = actions.set_pool_pin(paths, store, cfg, ids["slow"][:8])
    assert done.ok and "slow» (DE)" in done.text
    assert managed.load(store)[0]["free_pool_pin"] == ids["slow"]
    found = traffic.admitted(cfg, paths, NOW)
    chosen = traffic.choose(found, {ids["fast"]}, exclude=set(), limit=2, prefer=ids["slow"])
    assert [item.node.fingerprint for item in chosen] == [ids["slow"], ids["fast"]]
    # Демон: выбранный держится, хотя другой быстрее; умер — выбирает шлюз, с пометкой.
    fast, slow = f"pool-de-{ids['fast'][:8]}", f"pool-de-{ids['slow'][:8]}"
    applied = {"outbounds": [{"tag": fast}, {"tag": slow}]}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    daemon = _daemon(paths)
    daemon.cfg = cfg
    daemon._pool_tags = {fast, slow}
    cfg.managed.free_pool_pin = ids["slow"]
    daemon._pool_step(applied, {fast: {"alive": True, "delay": 0.1},
                                slow: {"alive": True, "delay": 0.4}})
    assert daemon.api.calls == [("pin", "pool", slow)]
    assert daemon._pool_traffic["manual"] == "on" and "выбран вручную" in daemon.events[-1]
    daemon._pool_step(applied, {fast: {"alive": True, "delay": 0.1}, slow: {"alive": False}})
    assert daemon.api.calls[-1] == ("pin", "pool", fast)
    assert daemon._pool_traffic["manual"] == "down" and "не отвечает" in daemon.events[-1]
    # Выбранного нет в составе «pool» — срочная сборка (engine.assemble поставит его первым).
    daemon._pool_due({"outbounds": [{"tag": fast}]}, NOW)
    assert daemon._urgent_rebuild == "бесплатный пул: выбранный вручную сервер"
    back = actions.set_pool_pin(paths, store, cfg, "auto")
    assert back.ok and managed.load(store)[0]["free_pool_pin"] == ""
    with actions.open_store(paths) as db:
        texts = [row["detail"] for row in db.recent_events(2)]
    assert texts[0] == "бесплатный пул: выбор сервера вручную снят — сервер выбирает шлюз"
    assert texts[1].startswith("бесплатный пул: сервер «")
    assert texts[1].endswith("slow» (DE) выбран вручную")


def _selection(*links_text: str) -> builder.Selection:
    raws, _meta, _warnings = parse_links_text("\n".join(links_text), "main")
    return builder.Selection(members=[raw_to_node(raw, "main") for raw in raws])


SUBSCRIPTION = _link("203.0.113.10", "DE%20sub")


def test_pool_devices_go_through_the_pool_balancer_after_direct_domains(paths):
    """Устройство через пул — балансировщиком «pool» (все мертвы — block), правило после
    прямых доменов (российские сайты — напрямую); подписка серверов пула не получает."""
    _pool(paths)
    cfg = _cfg()
    pool = [item.node for item in traffic.admitted(cfg, paths, NOW)]
    result = builder.build(cfg, _selection(SUBSCRIPTION), hosts={}, pool=pool,
                           pool_devices=[DEVICE])
    config = result.config
    tags = [outbound["tag"] for outbound in config["outbounds"]]
    assert [info.tag for info in result.pool] == [tag for tag in tags if tag.startswith("pool-")]
    assert len(result.pool) == 3 and len(result.nodes) == 1
    balancers = {item["tag"]: item for item in config["routing"]["balancers"]}
    assert balancers["auto"]["selector"] == ["proxy-"]
    assert balancers["pool"] == {"tag": "pool", "selector": ["pool-"],
                                 "strategy": {"type": "leastPing"}, "fallbackTag": "block"}
    assert config["burstObservatory"]["subjectSelector"] == ["proxy-", "pool-"]
    rules = config["routing"]["rules"]
    device = next(i for i, rule in enumerate(rules) if rule.get("source") == [DEVICE])
    direct = next(i for i, rule in enumerate(rules) if "domain:ru" in (rule.get("domain") or []))
    assert direct < device and rules[device]["balancerTag"] == "pool"
    inbounds = {inbound["tag"] for inbound in config["inbounds"]}
    assert {info.probe_tag for info in result.pool} <= inbounds
    applied = builder.applied_pool(config, pool)
    assert {info.fingerprint for info in applied} == {node.fingerprint for node in pool}


def test_pool_device_is_closed_without_pool_servers_and_xray_is_not_restarted(paths):
    """Серверов пула нет — у устройства закрыто (block), а не подписка. Пробы ядра для пула
    остаются по наличию устройства: секция burstObservatory меняется только перезапуском Xray,
    а состав пула (outbounds pool-*) — через API."""
    _pool(paths)
    cfg = _cfg()
    pool = [item.node for item in traffic.admitted(cfg, paths, NOW)]
    full = builder.build(cfg, _selection(SUBSCRIPTION), hosts={}, pool=pool,
                         pool_devices=[DEVICE]).config
    empty = builder.build(cfg, _selection(SUBSCRIPTION), hosts={}, pool=[],
                          pool_devices=[DEVICE]).config
    rule = next(rule for rule in empty["routing"]["rules"] if rule.get("source") == [DEVICE])
    assert rule["outboundTag"] == "block"
    assert [item["tag"] for item in empty["routing"]["balancers"]] == ["auto"]
    assert empty["burstObservatory"] == full["burstObservatory"]
    change = diff.diff_configs(full, empty)
    assert change.plan is not None and change.restart_reasons == []
    removed = sorted(change.plan.remove_outbound_tags)
    assert removed == sorted(info.tag for info in builder.applied_pool(full))


def test_whole_house_goes_through_the_pool_and_the_subscription_carries_the_daemon(
        paths, monkeypatch):
    """Весь дом через пул (М2б.2): прочий трафик и DNS Xray — в «pool» (пуст — block), прямые
    домены — напрямую раньше; серверы подписки — только входам демона (несущий канал); свои
    серверы устройств (Ф4) и правило устройств пула не нужны; пробы ядра для пула — по режиму."""
    _pool(paths)
    cfg = _cfg("on")
    pool = [item.node for item in traffic.admitted(cfg, paths, NOW)]
    selection = _selection(SUBSCRIPTION)
    cfg.managed.routes = {DEVICE: managed.POOL_ROUTE,
                          "192.168.50.130": selection.members[0].fingerprint}
    usual = builder.build(cfg, selection, hosts={}, pool=pool, pool_devices=[DEVICE]).config
    assert [rule["source"] for rule in usual["routing"]["rules"] if rule.get("source")] \
        == [["192.168.50.130"], [DEVICE]]
    config = builder.build(cfg, selection, hosts={}, pool=pool, pool_devices=[DEVICE],
                           pool_all=True).config
    rules = config["routing"]["rules"]
    assert not [rule for rule in rules if rule.get("source")]
    carrier = rules.index({"type": "field", "inboundTag": ["http-in", "socks-in"],
                           "balancerTag": "auto"})
    direct = next(i for i, rule in enumerate(rules) if "domain:ru" in (rule.get("domain") or []))
    assert direct < carrier < len(rules) - 1
    assert rules[-1] == {"type": "field", "network": "tcp,udp", "balancerTag": "pool"}
    assert config["burstObservatory"]["subjectSelector"] == ["proxy-", "pool-"]
    # Управление и DERP Tailscale — через подписку, а их имена — прямыми серверами DNS: без них
    # удалённый доступ к шлюзу терялся (отчёт m2b2fix, дефект 1). В режиме подписок — как было.
    tailscale = rules.index({"type": "field", "domain": list(builder.TS_CONTROL),
                             "balancerTag": "auto"})
    assert carrier < tailscale < len(rules) - 1
    assert not [rule for rule in usual["routing"]["rules"]
                if rule.get("domain") == list(builder.TS_CONTROL)]
    direct_dns = [entry for entry in config["dns"]["servers"] if "domains" in entry]
    assert direct_dns and all(set(builder.TS_CONTROL) <= set(entry["domains"])
                              for entry in direct_dns)
    assert not [entry for entry in usual["dns"]["servers"] if "domains" in entry
                and set(builder.TS_CONTROL) & set(entry["domains"])]
    # DoH работает по TCP и сохраняет выбранный канал.
    for generated, channel in ((usual, "auto"), (config, "pool")):
        assert generated["dns"]["servers"][-2:] == [
            {"address": f"https://{ip}/dns-query", "tag": builder.DNS_PROXY}
            for ip in ("1.1.1.1", "8.8.8.8")
        ]
        assert {"type": "field", "inboundTag": [builder.DNS_PROXY],
                "balancerTag": channel} in generated["routing"]["rules"]
    # xgw diag: весь дом — в «pool», входы демона и Tailscale — через подписку; правила
    # Tailscale нет — FAIL (удалённый доступ к шлюзу может пропасть).
    from xgw.diag import FAIL, OK, Diag

    atomic_write_json(paths.xray_config_file, config)
    check = Diag(cfg, paths, net=False)._pool_house()[0]
    assert check.level == OK and "Tailscale" in check.text
    atomic_write_json(paths.xray_config_file, {
        **config, "routing": {**config["routing"],
                              "rules": [rule for i, rule in enumerate(rules) if i != tailscale]}})
    assert Diag(cfg, paths, net=False)._pool_house()[0].level == FAIL
    empty = builder.build(cfg, selection, hosts={}, pool=[], pool_all=True).config
    assert {"type": "field", "inboundTag": [builder.DNS_PROXY],
            "outboundTag": "block"} in empty["routing"]["rules"]
    assert empty["routing"]["rules"][-1] == {"type": "field", "network": "tcp,udp",
                                             "outboundTag": "block"}
    assert empty["burstObservatory"] == config["burstObservatory"]
    # Режим включён без устройств через пул — сборка всё равно берёт допущенных.
    raws, _meta, _warnings = parse_links_text(SUBSCRIPTION, "main")
    inventory = engine.Inventory([raw_to_node(raw, "main") for raw in raws])
    cfg.managed.routes = {}
    monkeypatch.setattr(engine, "time", SimpleNamespace(time=lambda: NOW, monotonic=time.monotonic))
    assembly = engine.assemble(cfg, paths, inventory, mark=None, logger=LOG, xray_bin=None,
                               check=False)
    assert assembly.result.pool and assembly.pool_devices == []
    assert assembly.result.config["routing"]["rules"][-1]["balancerTag"] == "pool"


def test_whole_house_is_not_switched_on_without_admitted_servers(paths, tmp_path):
    """Панель не включает весь дом без допущенных серверов (закрылось бы всё), команда
    включает и предупреждает; возврат в режим подписок — своим событием."""
    store = tmp_path / "panel.json"
    refused = actions.set_pool_mode(paths, store, "on", refuse_closing=True, ready=0)
    assert refused.code == 2 and "Допущенных" in refused.text
    done = actions.set_pool_mode(paths, store, "on", ready=0)
    assert done.ok and "сейчас нет" in done.text
    assert managed.load(store)[0]["free_pool_mode"] == "on"
    assert actions.set_pool_mode(paths, store, "observe", refuse_closing=True).ok
    with actions.open_store(paths) as db:
        texts = [row["detail"] for row in db.recent_events(10)]
    assert texts[:2] == ["бесплатный пул: режим подписок возвращён, наблюдение продолжается",
                         "бесплатный пул: весь дом через бесплатные серверы"]


def test_whole_house_does_not_survive_a_reboot(paths, tmp_path):
    """Отчёт m2b2fix, дефект 1: весь дом вернулся сам после перезагрузки, а снять его без
    удалённого доступа было нечем. Метки этой загрузки нет — режим подписок (observe) и событие;
    метка есть (перезапуск службы, установка) — весь дом остаётся."""
    store = tmp_path / "panel.json"
    assert managed.set_free_pool_mode(store, "on")
    paths.house_file.touch()
    assert not actions.house_after_boot(paths, store)
    assert managed.load(store)[0]["free_pool_mode"] == "on"
    paths.house_file.unlink()
    assert actions.house_after_boot(paths, store)
    assert managed.load(store)[0]["free_pool_mode"] == "observe"
    with actions.open_store(paths) as db:
        assert db.recent_events(1)[0]["detail"] == actions.HOUSE_BOOT_EVENT


@pytest.mark.parametrize(("changes", "whole"), [
    ({"inboundTag": ["socks-in", "http-in"]}, True),
    ({"inboundTag": ["http-in"]}, False),
    ({"inboundTag": ["http-in", "http-in"]}, False),
    ({"inboundTag": ["http-in", "socks-in", "tun-in"]}, False),
    ({"inboundTag": "http-in"}, False),
    ({"balancerTag": "pool"}, False),
    ({"network": "tcp", "port": "443"}, False),
    ({"source": [DEVICE]}, False),
    ({"domain": ["domain:example.org"]}, False),
])
def test_whole_house_requires_the_unrestricted_carrier(changes, whole):
    rule = {"type": "field", "inboundTag": ["http-in", "socks-in"],
            "balancerTag": "auto", **changes}
    assert builder.applied_whole({"routing": {"rules": [rule]}}) is whole


def test_the_working_config_follows_the_mode(paths):
    """Отчёт m2b2fix2, дефект 1: после перезагрузки режим снят, а рабочий конфиг Xray — «весь
    дом», и сборка без пула ждала окна перезапуска (смены режима этого не меняли). Расхождение
    режима и рабочего конфига — срочная сборка, не чаще HOUSE_SYNC; xgw diag — FAIL. Сводка
    пула — с режимом из настроек; проверки пула выключение останавливает."""
    import threading

    from xgw.daemon import HOUSE_SYNC, _PoolCancel
    from xgw.diag import FAIL, Diag

    _pool(paths)
    selection = _selection(SUBSCRIPTION)
    pool = [item.node for item in traffic.admitted(_cfg("on"), paths, NOW)]
    house = builder.build(_cfg("on"), selection, hosts={}, pool=pool, pool_all=True).config
    usual = builder.build(_cfg(), selection, hosts={}, pool=pool, pool_devices=[DEVICE]).config
    assert builder.applied_whole(house) and not builder.applied_whole(usual)
    assert not builder.applied_whole(None) and not builder.applied_whole({"routing": {}})
    daemon = _daemon(paths)  # режим observe
    daemon._house_sync(usual, 100.0)
    assert daemon._urgent_rebuild == ""
    daemon._house_sync(house, 100.0)
    assert daemon._urgent_rebuild == "бесплатный пул: режим подписок"
    daemon._urgent_rebuild = ""  # сборку отклонили — снова не раньше HOUSE_SYNC
    daemon._house_sync(house, 100.0 + HOUSE_SYNC - 1)
    assert daemon._urgent_rebuild == ""
    daemon._house_sync(house, 100.0 + HOUSE_SYNC)
    assert daemon._urgent_rebuild == "бесплатный пул: режим подписок"
    daemon.cfg, daemon._urgent_rebuild = _cfg("on"), ""
    daemon._house_sync(usual, 100.0 + 2 * HOUSE_SYNC)
    assert daemon._urgent_rebuild == "бесплатный пул: весь дом"
    atomic_write_json(paths.xray_config_file, house)
    check = Diag(_cfg(), paths, net=False)._pool_traffic()[0]
    assert check.level == FAIL and "всё ещё ведёт весь дом" in check.text
    # Фоновый шаг пула пересчитывает сводку после проверок — режим в ней из настроек.
    daemon.cfg = _cfg()
    daemon.freepool.summary_snapshot = {"mode": "on", "region": "EU", "found": 3}
    assert daemon._pool_summary() == {"mode": "observe", "region": "EU",
                                      "region_policy": "strict", "found": 3,
                                      "background_paused": False}
    holder = SimpleNamespace(cfg=_cfg())
    cancel = _PoolCancel(threading.Event(), holder)
    assert not cancel.is_set()
    holder.cfg = _cfg("off")
    assert cancel.is_set()


def test_assemble_puts_admitted_pool_servers_into_the_config(paths, monkeypatch):
    """engine.assemble берёт допущенные серверы пула сам — каждая сборка демона, CLI и
    установки одинаково ведёт устройство через пул."""
    _pool(paths)
    monkeypatch.setattr(engine.time, "time", lambda: NOW)
    raws, _meta, _warnings = parse_links_text(SUBSCRIPTION, "main")
    inventory = engine.Inventory([raw_to_node(raw, "main") for raw in raws])
    assembly = engine.assemble(_cfg(), paths, inventory, mark=None, logger=LOG, xray_bin=None,
                               check=False)
    assert len(assembly.result.pool) == len(assembly.pool) >= 1
    assert assembly.pool_devices == [DEVICE]


def test_assemble_reuses_the_bridge_port_for_a_full_freepool_id(paths, monkeypatch):
    from xgw.generator import singbox

    catalog = providers.parse_link_list(providers.MAHDIBLAND, [(
        "fixture", "hysteria2://test@198.51.100.22:443/?sni=example.test#DE",
    )], now=NOW)
    (variant,) = catalog.variants
    assert len(variant.variant_id) == 32 and variant.singbox is not None
    store = PoolStore(paths)
    store.commit(catalog)
    store.save_candidates({
        variant.variant_id: {"checked_at": NOW, "verdict": "OK", "egress_country": "DE"},
    })
    raws, _meta, _warnings = parse_links_text(SUBSCRIPTION, "main")
    inventory = engine.Inventory([raw_to_node(raw, "main") for raw in raws])
    cfg = _cfg()
    monkeypatch.setattr(engine.time, "time", lambda: NOW)

    def assemble():
        return engine.assemble(cfg, paths, inventory, mark=None, logger=LOG, xray_bin=None,
                               check=False, singbox_ok=True)

    first = assemble()
    (info,) = first.result.pool
    assert info.fingerprint == variant.variant_id
    sb_config = first.singbox.config
    key = (variant.variant_id, "d")
    inbound = next(row for row in sb_config["inbounds"] if row["tag"] == singbox.tag_in(*key))
    xray_config = first.result.config
    outbound = next(row for row in xray_config["outbounds"] if row["tag"] == info.tag)
    assert singbox.bridge_variant(outbound) == "d"
    port = cfg.core.port_base + 100
    inbound["listen_port"] = outbound["settings"]["servers"][0]["port"] = port
    atomic_write_json(paths.singbox_config_file, sb_config)
    atomic_write_json(paths.xray_config_file, xray_config)

    rebuilt = assemble()
    assert singbox.bridge_ports(rebuilt.singbox.config)[key] == port
    after = next(row for row in rebuilt.result.config["outbounds"] if row["tag"] == info.tag)
    assert after["settings"]["servers"][0]["port"] == port


def test_panel_route_to_the_pool_and_turning_the_pool_off(paths, tmp_path):
    """В панели у устройства — «Бесплатные серверы»; выключить пул панель тогда не даёт
    (у устройства закрылись бы зарубежные сайты), команда выключает и говорит об этом."""
    store = tmp_path / "panel.json"
    assert managed.set_route(store, "aa:bb:cc:00:11:22", DEVICE, "tv", managed.POOL_ROUTE)
    assert managed.load(store)[0]["routes"][0]["server"] == managed.POOL_ROUTE
    with pytest.raises(managed.ManagedError):
        managed.set_route(store, "aa:bb:cc:00:11:33", "192.168.50.130", "", "pool2")
    refused = actions.set_pool_mode(paths, store, "off", refuse_closing=True)
    assert refused.code == 2 and "«tv»" in refused.text
    done = actions.set_pool_mode(paths, store, "off")
    assert done.ok and "без зарубежных сайтов" in done.text
    assert managed.load(store)[0]["routes"][0]["server"] == managed.POOL_ROUTE
    with pytest.raises(managed.ManagedError, match="Сначала включите наблюдение"):
        managed.set_route(store, "aa:bb:cc:00:11:33", "192.168.50.130", "", managed.POOL_ROUTE)
    assert managed.set_route(store, "aa:bb:cc:00:11:22", "", "", "")


class _Api:
    def __init__(self):
        self.calls: list[tuple] = []

    def pin(self, balancer, tag):
        self.calls.append(("pin", balancer, tag))

    def unpin(self, balancer):
        self.calls.append(("unpin", balancer))


class _Meta:
    """meta базы в памяти — для дневника пула."""

    def __init__(self):
        self.meta = {}

    def get_meta(self, key):
        return self.meta.get(key)

    def set_meta(self, key, value):
        self.meta[key] = value

    def record_scan_body(self, *args, **kwargs):
        pass


def _daemon(paths):
    from xgw.daemon import Daemon
    from xgw.xraycore.service import measurement_generation

    daemon = Daemon.__new__(Daemon)
    daemon.cfg, daemon.paths = _cfg(), paths
    daemon.inventory = None
    daemon.api, daemon.log = _Api(), LOG
    daemon.events = []
    daemon.notifier = SimpleNamespace(event=lambda kind, text, **_k: daemon.events.append(text))
    daemon.wall = lambda: NOW
    daemon.clock = lambda: 0.0
    daemon._urgent_rebuild = ""
    for name, value in (("_pool_pinned", ""), ("_pool_pin_key", 0), ("_pool_pin_generation", None),
                        ("_pool_checked_at", NOW), ("_pool_rebuilt_at", 0.0),
                        ("_pool_region_valid_until", None),
                        ("_pool_region_expired", False),
                        ("_pool_names", {}), ("_pool_traffic", None),
                        ("_pool_wait_until", None), ("_house_synced_at", None),
                        ("_pool_ids", {}), ("_pool_speed", {}), ("_pool_since", 0.0),
                        ("_pool_basis", ""), ("_pool_deferred_since", None),
                        ("_pool_bytes", None), ("_pool_own", 0), ("_speed_ran", False),
                        ("_metrics", {}), ("_pool_downlinks", {}), ("_pool_measured", ("", 0)),
                        ("_pool_spared_tag", ""), ("_pool_silent", {}),
                        ("_pool_refreshed_at", None), ("_freepool_force", False),
                        ("_pool_tags", set()), ("_pool_boot", ""), ("_pool_saved", ""),
                        ("_pool_speed_ran", False), ("_youtube", {}), ("_youtube_down", None),
                        ("_youtube_rates", {}), ("_youtube_own", ("", 0)),
                        ("_youtube_tainted", False), ("_youtube_bg_at", 0.0),
                        ("_youtube_switches", []), ("_youtube_paused_until", 0.0),
                        ("_youtube_noted", set()), ("probe_target", ""),
                        ("_stop", threading.Event()), ("main", None)):
        setattr(daemon, name, value)
    daemon.store = _Meta()
    daemon._pool_wan = wan_epoch.Epoch(daemon.store)
    daemon._pool_wan.observe("test-route")
    daemon._pool_policy = wan_epoch.Epoch(daemon.store, key=wan_epoch.POLICY_META_KEY)
    daemon._observe_pool_policy()
    daemon.service = SimpleNamespace(runtime_generation=lambda: "test-xray")
    daemon.xray_bin = paths.root / "fixture-xray"
    daemon.xray_bin.write_bytes(b"fixture")
    daemon._pool_xray_generation = measurement_generation(daemon.service, daemon.xray_bin)
    daemon._pool_traffic_context = None
    daemon._pool_paths = {}
    daemon._pool_traffic_paths = {}
    daemon._observe_pool_wan = lambda: daemon._pool_wan.observe("test-route")
    daemon.freepool = SimpleNamespace(
        members=frozenset(), urgent=frozenset(), store=PoolStore(paths),
        cached_summary=lambda: daemon.freepool.summary_snapshot, summary_snapshot=None,
    )
    daemon.diary = poolstats.Diary(_Meta(), clock=lambda: daemon.wall())
    return daemon


@pytest.mark.parametrize("alternative", [True, False])
def test_pool_region_deadline_bypasses_composition_cooldown(paths, monkeypatch, alternative):
    ids = _pool(paths)
    cfg = _cfg("on")
    variant = ids["fast"]
    tag = f"pool-de-{variant[:8]}"
    deadline = NOW + 10
    store = PoolStore(paths)
    records = {key: store.candidates()[key] for key in (variant, ids["ok"])}
    records[variant]["geo_checked_at"] = deadline - cfg.free_pool.geo_ttl_seconds
    if not alternative:
        del records[ids["ok"]]
    store.save_candidates(records)
    cfg.managed.free_pool_pin = variant
    managed.set_free_pool_pin(managed.path_for(paths.config_file), variant)
    daemon = _daemon(paths)
    daemon.cfg = cfg
    clock = [NOW]
    daemon.wall = lambda: clock[0]
    daemon._pool_rebuilt_at = NOW
    daemon._pool_tags = {tag}
    applied = {"outbounds": [{"tag": tag}]}
    alive = {tag: {"alive": True, "delay": 0.1}}
    daemon._pool_due(applied, NOW)
    assert daemon._pool_region_valid_until == deadline and not daemon._urgent_rebuild

    clock[0] = deadline - 1
    daemon._pool_step(applied, alive)
    assert not daemon._urgent_rebuild
    clock[0] = deadline
    daemon._pool_step(applied, alive)
    assert daemon._pool_region_valid_until is None
    assert daemon._urgent_rebuild == "бесплатный пул: срок подтверждения страны выхода истёк"
    assert managed.load(managed.path_for(paths.config_file))[0]["free_pool_pin"] == variant

    monkeypatch.setattr(engine, "time", SimpleNamespace(
        time=lambda: clock[0], monotonic=time.monotonic))
    raws, _meta, _warnings = parse_links_text(SUBSCRIPTION, "main")
    inventory = engine.Inventory([raw_to_node(raw, "main") for raw in raws])
    rebuilt = engine.assemble(cfg, paths, inventory, mark=None, logger=LOG, xray_bin=None,
                              check=False).result
    assert all(info.fingerprint != variant for info in rebuilt.pool)
    last = rebuilt.config["routing"]["rules"][-1]
    if alternative:
        assert [info.fingerprint for info in rebuilt.pool] == [ids["ok"]]
        assert last["balancerTag"] == "pool"
    else:
        assert not rebuilt.pool and last["outboundTag"] == "block"
    daemon._urgent_rebuild = ""
    daemon._pool_step(rebuilt.config, {info.tag: {"alive": True} for info in rebuilt.pool})
    flow = daemon._pool_traffic
    if alternative:
        assert not flow["closed"] and "closed_reason" not in flow
    else:
        assert flow["closed"] and flow["closed_reason"] == "region_evidence_expired"
        assert "срок подтверждения страны выхода истёк" in traffic.text(flow)
        assert "срок подтверждения страны выхода истёк" in daemon.events[-1]

        records[variant]["checked_at"] = records[variant]["geo_checked_at"] = clock[0]
        store.save_candidates(records)
        daemon._pool_due(rebuilt.config, clock[0])
        daemon._pool_step(rebuilt.config, {})
        assert "closed_reason" not in daemon._pool_traffic  # появился пригодный выход
        assert traffic.text(daemon._pool_traffic).endswith("допущенных серверов нет")


def test_pool_detects_conflicting_country_during_composition_cooldown(paths):
    ids = _pool(paths)
    daemon = _daemon(paths)
    store = daemon.freepool.store
    records = store.candidates()
    records[ids["fast"]]["geo_conflict"] = True
    store.save_candidates(records)
    daemon._pool_rebuilt_at = NOW
    # Чужой вариант с противоречием не вызывает срочную пересборку.
    daemon._pool_due({"outbounds": [{"tag": f"pool-de-{ids['ok'][:8]}"}]}, NOW)
    assert not daemon._urgent_rebuild
    daemon._pool_due({"outbounds": [{"tag": f"pool-de-{ids['fast'][:8]}"}]}, NOW)
    assert "противоречивые сведения" in daemon._urgent_rebuild


def test_pool_expiry_cause_requires_a_compatible_country_and_catalog(paths):
    ids = _pool(paths)
    cfg = _cfg("on")
    store = PoolStore(paths)
    record = store.candidates()[ids["us"]]
    record["geo_checked_at"] = NOW - cfg.free_pool.geo_ttl_seconds
    store.save_candidates({ids["us"]: record})

    assert not traffic.admission_snapshot(cfg, paths, NOW).expired_region
    cfg.free_pool.region = "US"
    snapshot = traffic.admission_snapshot(cfg, paths, NOW)
    assert snapshot.expired_region and not snapshot.servers

    later = NOW + SOURCE_LEASE
    record["checked_at"] = later
    store.save_candidates({ids["us"]: record})
    assert not traffic.admission_snapshot(cfg, paths, later).expired_region


def test_daemon_pins_a_live_pool_server_without_jumping(paths):
    """Закреплён живой с меньшей задержкой; более быстрый позже — не повод прыгать; закреплённый
    умер — следующий живой; живых нет — закрепление снято, у устройства закрыто."""
    applied = {"outbounds": [{"tag": "pool-de-aaaa"}, {"tag": "pool-de-bbbb"}]}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    daemon = _daemon(paths)
    daemon._pool_step(applied, {"pool-de-aaaa": {"alive": True, "delay": 0.3},
                                "pool-de-bbbb": {"alive": True, "delay": 0.1}})
    assert daemon.api.calls == [("pin", "pool", "pool-de-bbbb")]
    # Строкам вкладки «Бесплатные серверы» — весь состав «pool» с задержкой по пробам ядра.
    assert daemon._pool_traffic["servers"] == [
        {"id": "aaaa", "tag": "pool-de-aaaa", "alive": True, "delay_ms": 300, "mbps": None},
        {"id": "bbbb", "tag": "pool-de-bbbb", "alive": True, "delay_ms": 100, "mbps": None}]
    daemon._pool_step(applied, {"pool-de-aaaa": {"alive": True, "delay": 0.05},
                                "pool-de-bbbb": {"alive": True, "delay": 0.2}})
    assert daemon.api.calls == [("pin", "pool", "pool-de-bbbb")]
    daemon._pool_step(applied, {"pool-de-aaaa": {"alive": True, "delay": 0.05},
                                "pool-de-bbbb": {"alive": False, "delay": None}})
    assert daemon.api.calls[-1] == ("pin", "pool", "pool-de-aaaa")
    daemon._pool_step(applied, {"pool-de-aaaa": {"alive": False}, "pool-de-bbbb": {}})
    assert daemon.api.calls[-1] == ("unpin", "pool")
    assert daemon._pool_traffic["closed"] and "закрыто" in daemon.events[-1]
    assert len(daemon.events) == 3


@pytest.mark.parametrize("operation", ["pin", "unpin"])
def test_freepool_exit_retries_after_xray_api_failure(paths, monkeypatch, operation):
    from xgw.daemon import POOL_PINNED_META
    from xgw.xraycore.api import ApiError

    first, second = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": first}, {"tag": second}]}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {first: "a" * 32, second: "b" * 32}
    daemon._pool_step(applied, {first: {"alive": True}, second: {"alive": False}})
    assert daemon.api.calls == [("pin", "pool", first)]
    assert daemon.store.get_meta(POOL_PINNED_META) == daemon._pool_ids[first]
    old_summary = daemon._pool_summary()["traffic"]
    old_events = list(daemon.events)
    day = poolstats.day_of(NOW)
    old_diary = dict(daemon.diary.days()[day])

    def unavailable(*_args):
        raise ApiError("недоступен")

    observatory = {first: {"alive": False}, second: {"alive": operation == "pin"}}
    with monkeypatch.context() as patch:
        patch.setattr(daemon.api, operation, unavailable)
        daemon._pool_step(applied, observatory)
    assert daemon._pool_pinned == first
    assert daemon.store.get_meta(POOL_PINNED_META) == daemon._pool_ids[first]
    assert daemon._pool_summary()["traffic"] == old_summary
    assert daemon.events == old_events
    assert daemon.diary.days()[day] == old_diary

    daemon._pool_step(applied, observatory)
    tag = second if operation == "pin" else ""
    assert daemon._pool_pinned == tag
    assert daemon.store.get_meta(POOL_PINNED_META) == daemon._pool_ids.get(tag, "")
    assert daemon._pool_summary()["traffic"]["tag"] == tag
    assert len(daemon.events) == len(old_events) + 1
    assert daemon.api.calls[-1] == (("pin", "pool", second) if tag else ("unpin", "pool"))
    counter = "switch_dead" if tag else "closures"
    assert daemon.diary.days()[day][counter] == old_diary.get(counter, 0) + 1

    daemon._pool_step(applied, observatory)
    assert len(daemon.api.calls) == 2
    assert len(daemon.events) == len(old_events) + 1
    assert daemon.diary.days()[day][counter] == old_diary.get(counter, 0) + 1


@pytest.mark.parametrize("config_present", [True, False])
def test_pool_boot_pin_is_retried_without_publishing_a_switch(paths, monkeypatch, config_present):
    from xgw.daemon import POOL_PINNED_META
    from xgw.xraycore.api import ApiError

    tag = "pool-de-aaaa"
    saved = "a" * 32
    applied = {"outbounds": [{"tag": tag}]}
    observatory = {tag: {"alive": True}}
    if config_present:
        paths.xray_config_file.write_text("{}", encoding="utf-8")
    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {tag: saved}
    daemon._pool_boot = daemon._pool_saved = saved
    daemon.store.set_meta(POOL_PINNED_META, saved)

    def unavailable(*_args):
        raise ApiError("недоступен")

    with monkeypatch.context() as patch:
        patch.setattr(daemon.api, "pin", unavailable)
        daemon._pool_step(applied, observatory)
    assert daemon._pool_pinned == ""
    assert daemon._pool_boot == saved
    assert daemon._pool_since == 0.0
    assert daemon._pool_traffic is None
    assert daemon.store.get_meta(POOL_PINNED_META) == saved
    assert daemon.events == []

    daemon.wall = lambda: NOW + 1
    daemon._pool_step(applied, observatory)
    assert daemon.api.calls == [("pin", "pool", tag)]
    assert daemon._pool_pinned == tag
    assert daemon._pool_boot == ""
    assert daemon._pool_since == NOW + 1
    assert daemon._pool_summary()["traffic"]["tag"] == tag
    assert daemon.store.get_meta(POOL_PINNED_META) == saved
    assert daemon.events == []
    assert "switch_first" not in daemon.diary.days().get(poolstats.day_of(NOW), {})

    daemon._pool_step(applied, observatory)
    assert daemon.api.calls == [("pin", "pool", tag)]


@pytest.mark.parametrize("fail_first", [False, True], ids=["success", "retry"])
def test_freepool_pin_generation_reconciles_after_xray_restart(paths, monkeypatch, fail_first):
    from xgw.daemon import POOL_PINNED_META
    from xgw.xraycore.api import ApiError

    daemon = _daemon(paths)
    tag = "pool-de-aaaa"
    daemon._pool_ids = {tag: "a" * 32}
    applied = {"outbounds": [{"tag": tag}]}
    live = {tag: {"alive": True}}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    initial_mtime = paths.xray_config_file.stat().st_mtime_ns
    daemon._pool_step(applied, live)
    first = ("pin", "pool", tag)
    assert daemon.api.calls == [first]
    assert daemon._pool_pin_generation == "test-xray"
    events = list(daemon.events)
    day = poolstats.day_of(NOW)
    diary = dict(daemon.diary.days()[day])

    daemon.service.runtime_generation = lambda: "restarted-xray"
    daemon._pool_step(applied, {})
    assert daemon._pool_traffic is None and daemon.api.calls == [first]
    assert daemon._pool_pin_generation == "test-xray"
    if fail_first:
        def unavailable(*_args):
            raise ApiError("недоступен")

        with monkeypatch.context() as patch:
            patch.setattr(daemon.api, "pin", unavailable)
            daemon._pool_step(applied, live)
        assert daemon._pool_pin_generation == "test-xray"
        assert daemon._pool_traffic is None
        assert daemon.events == events

    daemon._pool_step(applied, live)
    daemon._pool_step(applied, live)
    assert paths.xray_config_file.stat().st_mtime_ns == initial_mtime
    assert daemon.api.calls == [first, first]
    assert daemon._pool_pin_generation == "restarted-xray"
    assert daemon._pool_traffic["tag"] == tag
    assert daemon.store.get_meta(POOL_PINNED_META) == daemon._pool_ids[tag]
    assert daemon.events == events
    assert daemon.diary.days()[day] == diary


def test_freepool_pin_combined_retries_storage_after_xray_restarts(paths, monkeypatch):
    from sqlite3 import OperationalError

    from xgw.daemon import POOL_PINNED_META

    daemon = _daemon(paths)
    tag = "pool-de-aaaa"
    variant = "a" * 32
    daemon._pool_ids = {tag: variant}
    applied = {"outbounds": [{"tag": tag}]}
    live = {tag: {"alive": True}}
    pin = ("pin", "pool", tag)
    writes = []
    locked = True
    save = daemon.store.set_meta

    def write_pin(key, value):
        if key == POOL_PINNED_META:
            writes.append(value)
            if locked:
                raise OperationalError("database is locked")
        save(key, value)

    monkeypatch.setattr(daemon.store, "set_meta", write_pin)
    daemon._pool_step(applied, live)
    assert daemon.api.calls == [pin]
    assert daemon._pool_pin_generation == "test-xray"
    assert daemon.store.get_meta(POOL_PINNED_META) is None
    assert writes == [variant]
    events = list(daemon.events)
    day = poolstats.day_of(NOW)
    diary = dict(daemon.diary.days()[day])

    daemon.service.runtime_generation = lambda: "restarted-xray"
    daemon._pool_step(applied, {})
    assert daemon._pool_traffic is None
    assert daemon.api.calls == [pin]
    assert writes == [variant]

    daemon._pool_step(applied, live)
    assert daemon._pool_pin_generation == "restarted-xray"
    assert daemon._pool_traffic["tag"] == tag
    assert daemon.api.calls == [pin, pin]
    assert daemon.store.get_meta(POOL_PINNED_META) is None
    assert writes == [variant, variant]

    locked = False
    daemon._pool_step(applied, live)
    daemon._pool_step(applied, live)
    assert daemon.api.calls == [pin, pin]
    assert daemon.store.get_meta(POOL_PINNED_META) == daemon._pool_saved == variant
    assert writes == [variant, variant, variant]
    assert daemon.events == events
    assert daemon.diary.days()[day] == diary


def test_freepool_pin_generation_handles_missing_identity(paths):
    daemon = _daemon(paths)
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag}]}
    live = {tag: {"alive": True}}
    generation = None
    daemon.service.runtime_generation = lambda: generation

    daemon._pool_step(applied, live)
    daemon._pool_step(applied, live)
    pin = ("pin", "pool", tag)
    assert daemon.api.calls == [pin]
    assert daemon._pool_pin_generation is None

    generation = "observed-xray"
    daemon._pool_step(applied, live)
    assert daemon.api.calls == [pin, pin]
    generation = None
    daemon._pool_step(applied, live)
    assert daemon._pool_pin_generation == "observed-xray"
    generation = "observed-xray"
    daemon._pool_step(applied, live)
    assert daemon.api.calls == [pin, pin]

    daemon._pool_step(applied, {tag: {"alive": False}})
    assert daemon.api.calls[-1] == ("unpin", "pool")
    assert daemon._pool_pin_generation is None


def test_daemon_keeps_the_whole_house_on_a_live_pool_server(paths):
    """Весь дом через пул (М2б.2) — тот же закреплённый сервер «pool», и без устройств."""
    applied = {"outbounds": [{"tag": "pool-de-aaaa"}]}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    daemon = _daemon(paths)
    daemon.cfg = _cfg("on")
    daemon.cfg.managed.routes = {}
    daemon._pool_step(applied, {"pool-de-aaaa": {"alive": True, "delay": 0.2}})
    assert daemon.api.calls == [("pin", "pool", "pool-de-aaaa")]
    flow = daemon._pool_traffic
    assert flow["all"] and flow["devices"] == [] and "весь дом идёт через" in daemon.events[-1]
    assert traffic.text(flow).startswith("Весь дом через бесплатные серверы — сервер")
    daemon._pool_step(applied, {"pool-de-aaaa": {"alive": False}})
    assert "у всего дома закрыто" in daemon.events[-1]


def test_daemon_moves_the_pool_to_a_faster_server_without_jumping(paths):
    """Закреплённый сервер «pool» — по замеру: выбранный по задержке (замерены не все живые)
    уступает замеренному более быстрому сразу, выбранный по скорости — только продержавшись
    speed.hold_minutes; умер — лучший той же страны, а не самый быстрый вообще."""
    a, b, c = "pool-de-aaaa", "pool-nl-bbbb", "pool-nl-cccc"
    applied = {"outbounds": [{"tag": a}, {"tag": b}, {"tag": c}]}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    clock = [NOW]
    daemon = _daemon(paths)
    daemon.wall = lambda: clock[0]
    daemon._pool_names = {a: ("A", "DE"), b: ("B", "NL"), c: ("C", "NL")}
    daemon._pool_ids = {tag: tag[-4:] * 8 for tag in (a, b, c)}

    def speeds(values):
        epoch, recipe, xray, policy = daemon._pool_probe_context()
        keys = builder.pool_outbound_keys(applied)
        daemon._pool_speed = {
            daemon._pool_ids[tag]: {
                "mbps": value, "ts": NOW, "epoch": epoch, "recipe": recipe, "path": keys[tag],
                "xray": xray, "policy": policy,
            }
            for tag, value in values.items()
        }

    alive = {a: {"alive": True, "delay": 0.3}, b: {"alive": True, "delay": 0.1},
             c: {"alive": True, "delay": 0.5}}
    daemon._pool_step(applied, alive)
    assert daemon.api.calls[-1] == ("pin", "pool", b)  # замеров нет — по задержке
    speeds({a: 40.0, b: 10.0})
    daemon._pool_step(applied, alive)
    assert daemon.api.calls[-1] == ("pin", "pool", a)
    assert daemon.events[-1] == (f"бесплатный пул: устройства {DEVICE} идут через «A» (DE), "
                                 "40 Мбит/с — быстрее, чем «B» (10 Мбит/с)")
    speeds({a: 40.0, b: 10.0, c: 20.0})  # замерены все живые — выбор окончательный
    daemon._pool_step(applied, alive)
    assert daemon.api.calls[-1] == ("pin", "pool", a) and daemon._pool_basis == "speed"
    speeds({a: 40.0, b: 100.0, c: 20.0})
    daemon._pool_step(applied, alive)
    assert daemon.api.calls[-1] == ("pin", "pool", a)  # держится speed.hold_minutes
    clock[0] += daemon.cfg.speed.hold_minutes * 60
    daemon._pool_step(applied, alive)
    assert daemon.api.calls[-1] == ("pin", "pool", b)
    flow = daemon._pool_traffic
    assert flow["mbps"] == 100.0 and "(NL), 100 Мбит/с, задержка 100 мс" in traffic.text(flow)
    assert flow["servers"][1] == {"id": "bbbb", "tag": b, "alive": True, "delay_ms": 100,
                                  "mbps": 100.0, "speed_at": NOW}
    daemon._pool_step(applied, {**alive, b: {"alive": False}})
    assert daemon.api.calls[-1] == ("pin", "pool", c)  # той же страны, хотя A быстрее
    # Отчёт freepool-speed, дефект 1: смена не по скорости — с причиной.
    assert daemon.events[-1].endswith("через «C» (NL), 20 Мбит/с — «B» не отвечает")
    assert len(daemon.events) == 4
    today = daemon.diary.days()[poolstats.day_of(clock[0])]
    assert (today["switch_first"], today["switch_speed"], today["switch_dead"]) == (1, 2, 1)


def test_wan_epoch_expires_speed_without_switching_the_live_pool(paths):
    a, b = "pool-de-aaaa", "pool-nl-bbbb"
    applied = {"outbounds": [{"tag": tag} for tag in (a, b)]}
    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {a: "a" * 32, b: "b" * 32}
    epoch_a, recipe, xray, policy = daemon._pool_probe_context()
    tagged = {
        "mbps": 20.0, "ts": NOW, "epoch": epoch_a, "recipe": recipe, "busy": True,
        "path": builder.pool_outbound_keys(applied)[a], "xray": xray, "policy": policy,
    }
    daemon._pool_speed = {
        "a" * 32: tagged,
        "b" * 32: {"mbps": 100.0, "ts": NOW},  # данные до появления эпох
    }
    live = {a: {"alive": True, "delay": 0.3}, b: {"alive": True, "delay": 0.1}}
    daemon._pool_step(applied, live)
    assert daemon._pool_pinned == a
    assert daemon._pool_summary()["traffic"]["mbps"] == 20.0

    daemon._pool_wan.observe(None)
    hidden = daemon._pool_summary()["traffic"]
    assert hidden["mbps"] is None and hidden["servers"][0]["mbps"] is None
    assert "speed_at" not in hidden["servers"][0] and "speed_busy" not in hidden["servers"][0]
    daemon._pool_wan.observe("test-route")
    assert daemon._pool_wan.current == epoch_a
    assert daemon._pool_summary()["traffic"]["mbps"] == 20.0

    daemon._pool_wan.observe("other-route")
    assert daemon._pool_wan.current != epoch_a
    assert daemon._pool_summary()["traffic"]["mbps"] is None
    daemon._pool_step(applied, live)
    assert daemon._pool_pinned == a and daemon.api.calls == [("pin", "pool", a)]
    assert daemon._pool_speed["a" * 32] == tagged
    daemon._pool_wan.observe("test-route")
    epoch_back = daemon._pool_wan.current
    assert epoch_back != epoch_a
    daemon._pool_wan = wan_epoch.Epoch(daemon.store)
    daemon._pool_wan.observe("test-route")
    assert daemon._pool_wan.current == epoch_back
    daemon._pool_step(applied, live)
    assert daemon._pool_summary()["traffic"]["mbps"] is None


def test_freepool_speed_requires_matching_measurement_parameters(paths):
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag}]}
    live = {tag: {"alive": True, "delay": 0.1}}
    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {tag: "a" * 32}
    epoch, recipe, xray, policy = daemon._pool_probe_context()
    record = {
        "mbps": 20.0, "ts": NOW, "epoch": epoch, "xray": xray, "policy": policy,
        "path": builder.pool_outbound_keys(applied)[tag],
    }
    daemon._pool_speed = {"a" * 32: record}
    daemon._pool_step(applied, live)
    assert daemon._pool_summary()["traffic"]["mbps"] is None  # без отпечатка пробы

    record["recipe"] = recipe
    daemon._pool_step(applied, live)
    assert daemon._pool_summary()["traffic"]["mbps"] == 20.0
    daemon.cfg.speed.hold_minutes += 5
    assert daemon._pool_summary()["traffic"]["mbps"] == 20.0
    daemon.cfg.speed.url = "https://speed.example.test/other"
    assert daemon._pool_wan.current == epoch
    assert daemon._pool_summary()["traffic"]["mbps"] is None
    daemon._pool_step(applied, live)
    assert daemon._pool_summary()["traffic"]["mbps"] is None
    assert daemon._pool_pinned == tag and daemon.api.calls == [("pin", "pool", tag)]
    assert daemon._pool_speed["a" * 32]["recipe"] == recipe


def test_pool_policy_epoch_hides_old_speed_without_unpinning(paths):
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag}]}
    live = {tag: {"alive": True, "delay": 0.1}}
    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {tag: "a" * 32}
    wan, recipe, xray, first = daemon._pool_probe_context()
    record = {"mbps": 25.0, "ts": NOW, "epoch": wan, "recipe": recipe, "xray": xray,
              "path": builder.pool_outbound_keys(applied)[tag]}
    daemon._pool_speed = {"a" * 32: record}
    daemon._pool_step(applied, live)
    assert daemon._pool_summary()["traffic"]["mbps"] is None  # запись старого формата
    record["policy"] = first
    daemon._pool_step(applied, live)
    assert daemon._pool_summary()["traffic"]["mbps"] == 25.0

    daemon.cfg.free_pool.budget_mb += 1
    daemon.cfg.managed.routes["192.168.50.121"] = managed.POOL_ROUTE
    daemon._observe_pool_policy()
    assert daemon._pool_policy.current == first  # тот же охват и условия допуска

    daemon.cfg.free_pool.region = "US"
    daemon._observe_pool_policy()
    second = daemon._pool_policy.current
    assert second != first and daemon._pool_wan.current == wan
    flow = daemon._pool_summary()["traffic"]
    assert flow["mbps"] is None and not flow["closed"]
    assert daemon.api.calls == [("pin", "pool", tag)]

    daemon._pool_policy = wan_epoch.Epoch(daemon.store, key=wan_epoch.POLICY_META_KEY)
    daemon._observe_pool_policy()
    assert daemon._pool_policy.current == second
    daemon.cfg.free_pool.region = "EU"
    daemon._observe_pool_policy()
    assert daemon._pool_policy.current not in (first, second, None)
    assert daemon._pool_summary()["traffic"]["mbps"] is None
    assert daemon._pool_speed["a" * 32]["policy"] == first


def test_pool_policy_identity_matches_effective_scope_and_admission():
    cfg = _cfg()
    pool = cfg.free_pool
    original = traffic.policy_identity(cfg)
    pool.fallback_regions = ["US", "ASIA"]
    assert traffic.policy_identity(cfg) == original  # strict игнорирует запасные регионы
    pool.region_policy = "preferred"
    preferred = traffic.policy_identity(cfg)
    assert preferred != original
    pool.fallback_regions.reverse()
    assert traffic.policy_identity(cfg) not in (original, preferred)
    pool.fallback_regions.reverse()
    pool.geo_ttl_seconds += 1
    assert traffic.policy_identity(cfg) != preferred
    pool.geo_ttl_seconds -= 1
    assert traffic.policy_identity(cfg) == preferred
    pool.mode = "on"
    assert traffic.policy_identity(cfg) != preferred
    cfg.zapret2.mode = "standalone"
    suspended = traffic.policy_identity(cfg)
    pool.mode = "off"
    cfg.zapret2.mode = "off"
    assert traffic.policy_identity(cfg) == suspended


def test_pool_outbound_keys_follow_chains():
    a, b, c = "pool-de-aaaa", "pool-de-bbbb", "pool-de-cccc"
    rows = [
        {"tag": a, "streamSettings": {"sockopt": {"dialerProxy": "hop"}}},
        {"tag": "hop", "proxySettings": {"tag": "tail"}},
        {"tag": "tail", "settings": {"example": "first"}},
        {"tag": b, "settings": {"example": "independent"}},
        {"tag": c, "proxySettings": {"tag": "missing"}},
    ]
    original = builder.pool_outbound_keys({"outbounds": rows})
    assert set(original) == {a, b}
    assert builder.pool_outbound_keys({"outbounds": rows[::-1]}) == original
    rows[2]["settings"]["example"] = "updated"
    changed = builder.pool_outbound_keys({"outbounds": rows})
    assert changed[a] != original[a] and changed[b] == original[b]
    rows[2]["proxySettings"] = {"tag": a}
    assert builder.pool_outbound_keys({"outbounds": rows}) == {b: original[b]}


def _pool_probe_routes(*tags):
    return {"rules": [{"type": "field", "inboundTag": ["probe-" + tag.removeprefix("pool-")],
                       "outboundTag": tag} for tag in tags]}


def test_pool_outbound_keys_require_the_applied_probe_route():
    a, b = "pool-de-aaaa", "pool-de-bbbb"
    inbounds = [{"tag": "probe-de-aaaa", "port": 20001},
                {"tag": "probe-de-bbbb", "port": 20002}]
    config = {"outbounds": [{"tag": a}, {"tag": b}], "inbounds": inbounds,
              "routing": _pool_probe_routes(a, b)}
    original = builder.pool_outbound_keys(config)
    assert set(original) == {a, b}
    inbounds[0]["port"] = 20003
    changed = builder.pool_outbound_keys(config)
    assert changed[a] != original[a] and changed[b] == original[b]

    rules = config["routing"]["rules"]
    rules.append({"type": "field", "network": "tcp", "outboundTag": b})
    assert builder.pool_outbound_keys(config) == changed
    rules[0]["outboundTag"] = b
    assert builder.pool_outbound_keys(config) == {b: original[b]}
    rules.insert(0, rules.pop())
    assert not builder.pool_outbound_keys(config)
    config.pop("routing")
    assert set(builder.pool_outbound_keys(config)) == {a}


def test_flat_singbox_bridge_needs_its_pool_context():
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag, "protocol": "socks", "settings": {
        "address": "127.0.0.1", "port": 21001, "user": "xgw-d", "pass": "fixture",
    }}]}
    assert builder.pool_outbound_keys(applied) == {}
    assert builder.pool_outbound_keys(applied, bridge_contexts=lambda: {
        (21001, "d"): ("b" * 32, "foreign"),
    }) == {}
    first = builder.pool_outbound_keys(applied, bridge_contexts=lambda: {
        (21001, "d"): ("a" * 32, "blue"),
    })
    second = builder.pool_outbound_keys(applied, bridge_contexts=lambda: {
        (21001, "d"): ("a" * 32, "green"),
    })
    assert set(first) == set(second) == {tag}
    assert first[tag] != second[tag]


def test_singbox_bridge_depends_on_serving_context_only_for_its_outbound(paths, monkeypatch):
    from xgw.generator import singbox
    from xgw.watch import speed

    a, b = "pool-de-aaaa", "pool-de-bbbb"
    bridge = singbox.bridge_outbound(21001, "d", "fixture")
    applied = {
        "outbounds": [{"tag": a, **bridge}, {"tag": b}],
        "inbounds": [
            {"tag": "probe-de-aaaa", "port": 20001,
             "settings": {"accounts": [{"user": "probe", "pass": "fixture"}]}},
        ],
    }
    native = builder.pool_outbound_keys(applied)
    assert set(native) == {b}
    assert builder.pool_outbound_keys(applied, bridge_contexts=lambda: {
        (21002, "d"): ("a" * 32, "one"), (21001, "f"): ("a" * 32, "one"),
    }) == native  # чужой порт либо вариант
    assert builder.pool_outbound_keys(applied, bridge_contexts=lambda: {
        (21001, "d"): ("c" * 32, "one"),
    }) == native  # порт относится к другому узлу

    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {a: "a" * 32, b: "b" * 32}
    bridge_key = ["blue-1"]
    daemon.singbox = SimpleNamespace(bridge_measurement_contexts=lambda: {
        (21001, "d"): ("a" * 32, bridge_key[0]),
    })
    before = daemon._pool_outbound_keys(applied)
    assert set(before) == {a, b} and before[b] == native[b]
    epoch, recipe, xray, policy = daemon._pool_probe_context()
    daemon._pool_speed = {
        daemon._pool_ids[tag]: {
            "mbps": mbps, "ts": NOW, "epoch": epoch, "recipe": recipe, "xray": xray,
            "path": before[tag], "policy": policy,
        }
        for tag, mbps in ((a, 20.0), (b, 10.0))
    }
    live = {tag: {"alive": True, "delay": 0.2} for tag in (a, b)}
    daemon._pool_step(applied, live)
    assert daemon._pool_pinned == a
    assert daemon._pool_summary()["traffic"]["mbps"] == 20.0
    bridge_key[0] = "green-1"
    daemon._pool_step(applied, live)
    assert [row["mbps"] for row in daemon._pool_summary()["traffic"]["servers"]] == [None, 10.0]
    assert daemon.api.calls == [("pin", "pool", a)]

    def measure(*args, **kwargs):
        bridge_key[0] = "green-restarted"
        return speed.SpeedResult(25.0, 1_000_000, 3.2)

    atomic_write_json(paths.xray_config_file, applied)
    monkeypatch.setattr(speed, "measure", measure)
    daemon._pool_speed_step(applied, live, 100.0)
    assert daemon._pool_own == 1_000_000
    assert daemon._pool_speed["a" * 32]["path"] == before[a]


def test_freepool_speed_checks_only_the_measured_path(paths):
    a, b = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": a}, {"tag": b}, {"tag": "proxy-nl-0001"}]}
    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {a: "a" * 32, b: "b" * 32}
    epoch, recipe, xray, policy = daemon._pool_probe_context()
    paths_before = builder.pool_outbound_keys(applied)
    daemon._pool_speed = {
        "a" * 32: {"mbps": 20.0, "ts": NOW, "epoch": epoch, "recipe": recipe,
                   "path": paths_before[a], "xray": xray, "policy": policy},
        "b" * 32: {"mbps": 10.0, "ts": NOW, "epoch": epoch, "recipe": recipe,
                   "xray": xray, "policy": policy},
    }
    live = {tag: {"alive": True, "delay": 0.2} for tag in (a, b)}
    daemon._pool_step(applied, live)
    rows = daemon._pool_summary()["traffic"]["servers"]
    assert [row["mbps"] for row in rows] == [20.0, None]

    daemon._pool_speed["b" * 32]["path"] = paths_before[b]
    daemon._pool_step(applied, live)
    applied["outbounds"][2]["settings"] = {"example": "subscription change"}
    daemon._pool_paths = builder.pool_outbound_keys(applied)
    assert daemon._pool_summary()["traffic"]["mbps"] == 20.0

    applied["outbounds"][0]["settings"] = {"example": "pool path change"}
    daemon._pool_paths = builder.pool_outbound_keys(applied)
    flow = daemon._pool_summary()["traffic"]
    assert flow["mbps"] is None and not flow["closed"]
    assert [row["mbps"] for row in flow["servers"]] == [None, 10.0]
    daemon._pool_step(applied, live)
    assert daemon.api.calls == [("pin", "pool", a)]
    assert daemon._pool_speed["a" * 32]["path"] == paths_before[a]


def test_freepool_speed_requires_the_current_xray_run(paths):
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag}]}
    live = {tag: {"alive": True, "delay": 0.1}}
    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {tag: "a" * 32}
    epoch, recipe, xray, policy = daemon._pool_probe_context()
    record = {
        "mbps": 20.0, "ts": NOW, "epoch": epoch, "recipe": recipe,
        "path": builder.pool_outbound_keys(applied)[tag], "policy": policy,
    }
    daemon._pool_speed = {"a" * 32: record}
    daemon._pool_step(applied, live)
    assert daemon._pool_summary()["traffic"]["mbps"] is None

    record["xray"] = xray
    daemon._pool_step(applied, live)
    assert daemon._pool_summary()["traffic"]["mbps"] == 20.0
    daemon.service.runtime_generation = lambda: None
    daemon._observe_pool_xray()
    assert daemon._pool_summary()["traffic"]["mbps"] is None

    daemon.service.runtime_generation = lambda: "restarted-xray"
    daemon._observe_pool_xray()
    daemon._pool_step(applied, live)
    assert daemon._pool_wan.current == epoch
    assert daemon._pool_summary()["traffic"]["mbps"] is None
    assert daemon.api.calls == [("pin", "pool", tag)] * 2
    assert record["xray"] == xray


def test_pinned_pool_server_carrying_traffic_is_not_dead(paths):
    """Отчёт freepool-speed, дефект 1: пробы ядра сочли закреплённый мёртвым, а через него идёт
    трафик (проба опоздала в забитом канале) — он остаётся; свой замер через него — не трафик
    клиентов: без трафика он сменяется, и событие называет причину."""
    a, b = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": a}, {"tag": b}]}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    clock = [NOW]
    daemon = _daemon(paths)
    daemon.wall = lambda: clock[0]

    def load(downlink):
        daemon._metrics = {"stats": {"outbound": {a: {"uplink": 0, "downlink": downlink}}}}

    load(0)
    daemon._pool_step(applied, {a: {"alive": True, "delay": 0.1},
                                b: {"alive": True, "delay": 0.3}})
    assert daemon.api.calls == [("pin", "pool", a)]
    dead = {a: {"alive": False}, b: {"alive": True, "delay": 0.3}}
    clock[0] += 20
    load(5_000_000)  # 2,5 МБ за 10 с — больше watchdog.busy_bytes
    daemon._pool_step(applied, dead)
    assert daemon.api.calls == [("pin", "pool", a)]
    assert daemon._pool_traffic["alive"] == 2 and daemon._pool_traffic["servers"][0]["alive"]
    daemon._pool_measured = (a, 5_000_000)  # весь прирост — свой замер
    clock[0] += 20
    load(10_000_000)
    daemon._pool_step(applied, dead)
    assert daemon.api.calls[-1] == ("pin", "pool", b)
    assert daemon.events[-1].endswith("через «pool-de-bbbb» — «pool-de-aaaa» не отвечает")
    daemon._pool_step(applied, {a: {"alive": False}, b: {"alive": False}})
    today = daemon.diary.days()[poolstats.day_of(clock[0])]
    assert (today["spared"], today["switch_dead"], today["closures"]) == (1, 1, 1)
    assert today["active_s"] == 40 and "closed_s" not in today


def test_silent_pool_server_is_rechecked_out_of_turn(paths):
    """Восстановление (М3): сервер «pool», молчащий у проб ядра дольше POOL_SILENT, — на
    перепроверку вне очереди (один раз за эпизод в дневник); ответил — снят. Пул закрыт —
    списки обновляются вне расписания, не чаще POOL_REFRESH. Выбывшие из состава дневник
    считает по самому составу."""
    from xgw.daemon import POOL_REFRESH, POOL_SILENT

    a, b = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": a}, {"tag": b}]}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    clock = [NOW]
    daemon = _daemon(paths)
    daemon.wall = lambda: clock[0]
    daemon.clock = lambda: clock[0] - NOW
    silent = {a: {"alive": True, "delay": 0.1}, b: {"alive": False}}
    daemon._pool_step(applied, silent)
    assert daemon.freepool.urgent == set()
    clock[0] += POOL_SILENT
    daemon._pool_step(applied, silent)
    assert daemon.freepool.urgent == {"bbbb"}
    clock[0] += 60
    daemon._pool_step(applied, silent)
    assert daemon.freepool.urgent == {"bbbb"}
    daemon._pool_step(applied, {a: {"alive": True, "delay": 0.1}, b: {"alive": True}})
    assert daemon.freepool.urgent == set() and daemon._pool_silent == {}
    assert not daemon._freepool_force
    closed = {a: {"alive": False}, b: {"alive": False}}
    daemon._pool_step(applied, closed)
    assert daemon._freepool_force and daemon._pool_traffic["closed"]
    daemon._freepool_force = False
    clock[0] += POOL_REFRESH - 1
    daemon._pool_step(applied, closed)
    assert not daemon._freepool_force
    clock[0] += 1
    daemon._pool_step(applied, closed)
    assert daemon._freepool_force
    daemon._pool_step({"outbounds": [{"tag": a}]}, {a: {"alive": True, "delay": 0.1}})
    today = daemon.diary.days()[poolstats.day_of(clock[0])]
    assert (today["rechecked"], today["refreshed"]) == (3, 2)  # b, затем a и b у закрытого
    assert today["dropped"] == 1 and daemon.freepool.urgent == set()
    daemon.cfg.managed.routes = {}
    daemon._pool_step(applied, closed)  # через пул никто: выключение режима — не «выбыло»
    assert daemon.freepool.urgent == set() and daemon._pool_tags == set()
    assert daemon.diary.days()[poolstats.day_of(clock[0])]["dropped"] == 1


@pytest.mark.parametrize("wall_jump", [-7200, 7200], ids=["backward", "forward"])
def test_freepool_recovery_timing_uses_monotonic_clock(paths, wall_jump):
    from xgw.daemon import POOL_REFRESH, POOL_SILENT

    daemon = _daemon(paths)
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag}]}
    dead = {tag: {"alive": False}}
    daemon._pool_step(applied, dead)
    assert daemon._freepool_force and daemon._pool_refreshed_at == 0.0
    assert daemon.freepool.urgent == frozenset()
    daemon._freepool_force = False

    daemon.wall = lambda: NOW + wall_jump
    daemon.clock = lambda: POOL_SILENT - 1
    daemon._pool_step(applied, dead)
    assert daemon.freepool.urgent == frozenset()
    assert not daemon._freepool_force

    daemon.clock = lambda: POOL_SILENT
    daemon._pool_step(applied, dead)
    assert daemon.freepool.urgent == {"aaaa"}
    assert not daemon._freepool_force

    daemon.clock = lambda: POOL_REFRESH - 1
    daemon._pool_step(applied, dead)
    assert not daemon._freepool_force
    daemon.clock = lambda: POOL_REFRESH
    daemon._pool_step(applied, dead)
    assert daemon._freepool_force and daemon._pool_refreshed_at == POOL_REFRESH


def test_freepool_recovery_timing_paused_refresh_keeps_first_request_available(paths):
    daemon = _daemon(paths)
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag}]}
    dead = {tag: {"alive": False}}
    daemon.freepool.store.set_background_paused(True)
    daemon._pool_step(applied, dead)
    assert not daemon._freepool_force and daemon._pool_refreshed_at is None

    daemon.freepool.store.set_background_paused(False)
    daemon.clock = lambda: 1.0
    daemon._pool_step(applied, dead)
    assert daemon._freepool_force and daemon._pool_refreshed_at == 1.0


def test_freepool_recovery_timing_prunes_removed_outlets_before_background_work(paths):
    from xgw.daemon import POOL_SILENT

    daemon = _daemon(paths)
    daemon._freepool_thread, daemon._freepool_next = None, POOL_SILENT * 10
    first, removed = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": first}, {"tag": removed}]}
    daemon._pool_silent = {first: 0.0, removed: 0.0}
    daemon.freepool.urgent = daemon.freepool.members = frozenset({"aaaa", "bbbb"})

    daemon._freepool_step(POOL_SILENT, {"outbounds": [{"tag": first}]})
    assert daemon.freepool.urgent == daemon.freepool.members == {"aaaa"}
    assert daemon._pool_silent == {first: 0.0}

    daemon.clock = lambda: POOL_SILENT
    daemon._freepool_step(POOL_SILENT, applied)
    daemon._pool_step(applied, {first: {"alive": False}, removed: {"alive": False}})
    assert daemon.freepool.members == {"aaaa", "bbbb"}
    assert daemon.freepool.urgent == {"aaaa"}
    assert daemon._pool_silent[removed] == POOL_SILENT


def test_pool_gets_its_members_before_the_check_thread_starts(paths):
    """Отчёт freepool-recovery: после запуска демона в первую пачку проверок вклинился
    посторонний сервер — состав «pool» пул получал только в _pool_step, после запуска потока.
    Теперь — в _freepool_step, до него; через пул никто не идёт — состав пуст."""
    daemon = _daemon(paths)
    daemon._freepool_thread, daemon._freepool_next = None, NOW + 3600
    applied = {"outbounds": [{"tag": "pool-de-aaaa"}, {"tag": "pool-nl-bbbb"}]}
    daemon._freepool_step(NOW, applied)
    assert daemon.freepool.members == {"aaaa", "bbbb"}
    daemon.cfg.managed.routes = {}
    daemon._freepool_step(NOW, applied)
    assert daemon.freepool.members == set()


def test_pinned_pool_server_that_is_gone_is_released(paths):
    """Отчёт freepool-recovery, наблюдение 3: выбор вручную держался на выбывшем сервере. Как у
    подписки: выбранный сервер ушёл из списков или не прошёл проверку — выбор снимается с
    событием; проверка лишь устарела — нет (её освежит очередь)."""
    ids = _pool(paths)
    store = managed.path_for(paths.config_file)
    daemon = _daemon(paths)
    for pin, kept in ((ids["stale"], True), (ids["dead"], False), ("f" * 32, False)):
        managed.set_free_pool_pin(store, pin)
        daemon.cfg.managed.free_pool_pin = pin
        daemon._pool_due({}, NOW)
        assert (managed.load(store)[0]["free_pool_pin"] == pin) is kept
    assert daemon.events == [
        f"бесплатный пул: выбранный вручную сервер «{ids['dead'][:8]}» больше не допущен "
        "(последняя проверка не прошла) — сервер снова выбирает шлюз",
        "бесплатный пул: выбранный вручную сервер «ffffffff» больше не допущен (его больше нет "
        "в списках источников) — сервер снова выбирает шлюз"]


def test_pool_server_checks_spend_the_health_reserve(paths):
    """R28: прочие проверки каталогов — в бюджете без резерва здоровья, серверы «pool» — с
    резервом, молчащий сервер «pool» — и с аварийным запасом сверху."""
    checker = pool.FreePool(_cfg(), paths)
    budget = checker.cfg.free_pool
    budget.budget_mb, budget.health_reserved_mb, budget.emergency_mb = 512, 128, 64
    checker.members, checker.urgent = frozenset({"aaaa", "bbbb"}), frozenset({"bbbb"})
    assert checker._ceiling("c" * 32) == 384 * 1_048_576
    assert checker._ceiling("a" * 32) == 512 * 1_048_576
    assert checker._ceiling("b" * 32) == 576 * 1_048_576


def test_pool_servers_are_measured_one_per_step(paths, monkeypatch):
    """Замер серверов «pool» — по одному за шаг через их probe-inbound: сначала незамеренные
    (закреплённый первым) — и при занятом канале; повторный — через speed.unlimited_hours, при
    занятом канале ждёт, но не дольше SPEED_FORCE_AFTER; в шаге, где уже замеряли серверы
    подписки, — нет."""
    from xgw import daemon as daemon_module
    from xgw.watch import speed

    a, b = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": a}, {"tag": b}], "inbounds": [
        {"tag": f"probe-de-{name}", "port": port,
         "settings": {"accounts": [{"user": "probe", "pass": "secret"}]}}
        for name, port in (("aaaa", 20001), ("bbbb", 20002))]}
    applied["routing"] = _pool_probe_routes(a, b)
    atomic_write_json(paths.xray_config_file, applied)
    measured = []

    def measure(info, cfg, *, probe_pass, max_mb, cancel):
        measured.append((info.tag, info.probe_port, probe_pass, max_mb))
        return speed.SpeedResult(25.0, 10_000_000, 3.2)

    monkeypatch.setattr(speed, "measure", measure)
    clock = [NOW]
    daemon = _daemon(paths)
    saved = daemon.store.meta
    daemon.wall = lambda: clock[0]
    daemon._stop = threading.Event()
    daemon._pool_ids = {a: "a" * 32, b: "b" * 32}
    daemon._pool_pinned = b
    daemon._pool_paths = daemon._pool_outbound_keys(applied)
    _youtube(daemon, "b" * 32, state="ok", fails=0, pool_tag=b)

    def load(downlink):
        daemon._metrics = {"stats": {"outbound": {a: {"uplink": 0, "downlink": downlink}}}}

    alive = {a: {"alive": True, "delay": 0.1}, b: {"alive": True, "delay": 0.3}}
    daemon.freepool.store.set_background_paused(True)
    daemon._pool_deferred_since = 50.0
    load(0)
    daemon._pool_speed_step(applied, alive, 80.0)
    assert not measured and daemon._pool_deferred_since is None
    assert [item[0].tag for item in daemon._youtube_targets([], applied, alive)] == [b]
    daemon.freepool.store.set_background_paused(False)
    load(0)
    daemon._pool_speed_step(applied, alive, 100.0)
    assert measured == [(b, 20002, "secret", 10.0)]
    load(100_000_000)  # канал занят, но у «a» замера нет вовсе
    daemon._pool_speed_step(applied, alive, 120.0)
    assert [item[0] for item in measured] == [b, a]
    record = json.loads(saved[daemon_module.POOL_SPEED_META])["a" * 32]
    assert record["mbps"] == 25.0 and record["busy"] is True
    context = (record["epoch"], record["recipe"], record["xray"], record["policy"])
    assert context == daemon._pool_probe_context()
    assert record["path"] == builder.pool_outbound_keys(applied)[a]
    daemon._pool_speed_step(applied, alive, 140.0)
    assert len(measured) == 2  # оба замерены недавно
    clock[0] += daemon.cfg.speed.unlimited_hours * 3600
    load(200_000_000)
    daemon._pool_speed_step(applied, alive, 160.0)
    assert len(measured) == 2 and daemon._pool_deferred_since == 160.0
    load(3_000_000_000)
    daemon._pool_speed_step(applied, alive, 160.0 + daemon_module.SPEED_FORCE_AFTER)
    assert [item[0] for item in measured] == [b, a, b]
    daemon._speed_ran = True
    daemon._pool_speed_step(applied, alive, 4000.0)
    assert len(measured) == 3

    daemon._speed_ran = False
    clock[0] += daemon.cfg.speed.unlimited_hours * 3600
    previous = saved[daemon_module.POOL_SPEED_META]
    daemon._observe_pool_wan = lambda: daemon._pool_wan.observe("new-route")
    daemon._pool_speed_step(applied, alive, 4200.0)
    assert len(measured) == 4 and daemon._pool_own == 10_000_000
    assert saved[daemon_module.POOL_SPEED_META] == previous  # WAN сменился во время замера

    def changed_parameters(*args, **kwargs):
        result = measure(*args, **kwargs)
        daemon.cfg.probe.user_agent = "new-test-agent"
        return result

    monkeypatch.setattr(speed, "measure", changed_parameters)
    daemon._pool_speed_step(applied, alive, 4400.0)
    assert len(measured) == 5 and daemon._pool_own == 10_000_000
    assert saved[daemon_module.POOL_SPEED_META] == previous

    def changed_outbound(info, cfg, **kwargs):
        result = measure(info, cfg, **kwargs)
        updated = {"outbounds": [{"tag": a}, {"tag": b, "settings": {"updated": True}}]}
        atomic_write_json(paths.xray_config_file, updated)
        return result

    monkeypatch.setattr(speed, "measure", changed_outbound)
    daemon._pool_speed_step(applied, alive, 4600.0)
    assert len(measured) == 6 and measured[-1][0] == b and daemon._pool_own == 10_000_000
    assert saved[daemon_module.POOL_SPEED_META] == previous

    atomic_write_json(paths.xray_config_file, applied)
    daemon.service.runtime_generation = lambda: "restarted-before-probe"
    daemon._pool_speed_step(applied, alive, 4800.0)
    assert len(measured) == 6

    def restarted_xray(*args, **kwargs):
        result = measure(*args, **kwargs)
        daemon.service.runtime_generation = lambda: "restarted-in-probe"
        return result

    monkeypatch.setattr(speed, "measure", restarted_xray)
    daemon._pool_speed_step(applied, alive, 5000.0)
    assert len(measured) == 7 and daemon._pool_own == 10_000_000
    assert saved[daemon_module.POOL_SPEED_META] == previous

    def replaced_xray(*args, **kwargs):
        result = measure(*args, **kwargs)
        atomic_write_bytes(daemon.xray_bin, b"changed")
        return result

    monkeypatch.setattr(speed, "measure", replaced_xray)
    daemon._pool_speed_step(applied, alive, 5200.0)
    assert len(measured) == 8 and daemon._pool_own == 10_000_000
    assert saved[daemon_module.POOL_SPEED_META] == previous

    def changed_pool_policy(*args, **kwargs):
        result = measure(*args, **kwargs)
        daemon.cfg.free_pool.retain_active_on_catalog_stale = False
        return result

    monkeypatch.setattr(speed, "measure", changed_pool_policy)
    daemon._pool_speed_step(applied, alive, 5400.0)
    assert len(measured) == 9 and daemon._pool_own == 10_000_000
    assert saved[daemon_module.POOL_SPEED_META] == previous


def test_pool_speed_waits_for_the_youtube_check_of_the_pinned_server(paths, monkeypatch):
    """Отчёт youtube2, наблюдение 4: после включения «весь дом» восемь серверов пула без замера
    замерялись подряд, шаг за шагом, а проверка YouTube не идёт ни в шаге с замером, ни в
    следующем — ведущий проверен через ~15 мин. Пока через закреплённый пора проверить YouTube,
    другие ждут; сам закреплённый замеряется."""
    from xgw.watch import speed

    a, b = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": a}, {"tag": b}], "inbounds": [
        {"tag": f"probe-de-{name}", "port": port,
         "settings": {"accounts": [{"user": "probe", "pass": "secret"}]}}
        for name, port in (("aaaa", 20001), ("bbbb", 20002))]}
    applied["routing"] = _pool_probe_routes(a, b)
    atomic_write_json(paths.xray_config_file, applied)
    measured = []

    def measure(info, cfg, *, probe_pass, max_mb, cancel):
        measured.append(info.tag)
        return speed.SpeedResult(25.0, 10_000_000, 3.2)

    monkeypatch.setattr(speed, "measure", measure)
    daemon = _daemon(paths)
    daemon._pool_ids = {a: "a" * 32, b: "b" * 32}
    daemon._pool_pinned = b
    alive = {a: {"alive": True, "delay": 0.1}, b: {"alive": True, "delay": 0.3}}
    daemon._pool_speed_step(applied, alive, 100.0)
    daemon._pool_speed_step(applied, alive, 120.0)
    assert measured == [b]  # «a» ждёт: YouTube через «b» ещё не проверялся
    _youtube(daemon, "b" * 32, state="ok", fails=0, pool_tag=b)
    daemon._pool_speed_step(applied, alive, 140.0)
    assert measured == [b, a]


def test_switching_the_whole_house_on_is_connecting_not_closed(paths):
    """Отчёт М2б.2, дефект 1: шаг до пересборки видел старый конфиг без серверов пула и писал
    «допущенных серверов нет — закрыто». Пока пересборка впереди и пока ядро после перезапуска
    (сборкой или установкой — отчёт m2b2fix, дефект 3) не опробовало серверы пула —
    «подключаются» (traffic нет, события нет), но не дольше POOL_WAIT; дольше — закрыто, как
    прежде. Пока весь дом действует — метка этой загрузки (Paths.house_file)."""
    from xgw.daemon import POOL_WAIT

    paths.xray_config_file.write_text("{}", encoding="utf-8")
    daemon = _daemon(paths)
    daemon.cfg = _cfg("on")
    daemon.cfg.managed.routes = {}
    daemon._pool_checked_at = NOW + 10_000  # допущенные здесь не перепроверяются
    daemon._urgent_rebuild = "бесплатный пул: весь дом"
    daemon._pool_step({"outbounds": [{"tag": "proxy-de-0001"}]}, {"proxy-de-0001": {"alive": True}})
    assert daemon._pool_traffic is None and daemon.events == [] and daemon.api.calls == []
    assert paths.house_file.exists()
    daemon._urgent_rebuild = ""
    applied = {"outbounds": [{"tag": "pool-de-aaaa"}]}
    daemon.wall = lambda: NOW + 20
    daemon.clock = lambda: 20.0  # сборка перезапустила Xray: проб ещё не было
    daemon._pool_step(applied, {})
    assert daemon._pool_traffic is None and daemon.events == [] and daemon.api.calls == []
    daemon._pool_step(applied, {"pool-de-aaaa": {"alive": True, "delay": 0.2}})
    assert daemon.api.calls == [("pin", "pool", "pool-de-aaaa")]
    assert len(daemon.events) == 1 and "весь дом идёт через" in daemon.events[0]
    # Xray перезапустила установка (конфиг прежний): снова ждём проб — не дольше POOL_WAIT.
    daemon._pool_step(applied, {})
    assert daemon._pool_traffic is None and len(daemon.events) == 1
    daemon.wall = lambda: NOW + 20 + POOL_WAIT
    daemon.clock = lambda: 20 + POOL_WAIT
    daemon._pool_step(applied, {})
    assert daemon._pool_traffic["closed"] and "все серверы пула молчат" in daemon.events[-1]
    daemon.cfg = _cfg("observe")
    daemon.cfg.managed.routes = {}
    daemon._pool_step(applied, {})
    assert not paths.house_file.exists()


@pytest.mark.parametrize("wall_jump", [-3600, 3600], ids=["backward", "forward"])
def test_freepool_wait_uses_monotonic_deadline(paths, wall_jump):
    from xgw.daemon import POOL_WAIT

    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    applied = {"outbounds": [{"tag": "pool-de-aaaa"}]}
    daemon._pool_step(applied, {})
    assert "traffic" not in daemon._pool_summary()
    assert daemon._pool_wait_until == POOL_WAIT

    daemon.wall = lambda: NOW + wall_jump
    daemon.clock = lambda: POOL_WAIT - 1
    daemon._pool_step(applied, {})
    assert "traffic" not in daemon._pool_summary()
    assert daemon.events == []

    daemon.clock = lambda: POOL_WAIT
    daemon._pool_step(applied, {})
    assert daemon._pool_summary()["traffic"]["closed"] is True
    assert len(daemon.events) == 1
    assert "все серверы пула молчат" in daemon.events[0]

    daemon._pool_step(applied, {})
    assert daemon._pool_summary()["traffic"]["closed"] is True
    assert len(daemon.events) == 1


def test_freepool_wait_starts_over_after_traffic_is_disabled(paths):
    from xgw.daemon import POOL_WAIT

    daemon = _daemon(paths)
    applied = {"outbounds": [{"tag": "pool-de-aaaa"}]}
    daemon._pool_step(applied, {})
    assert daemon._pool_wait_until == POOL_WAIT
    daemon.clock = lambda: POOL_WAIT + 1
    daemon.cfg.managed.routes = {}
    daemon._pool_step(applied, {})
    assert daemon._pool_wait_until is None

    daemon.cfg.managed.routes = {DEVICE: managed.POOL_ROUTE}
    daemon._pool_step(applied, {})
    assert daemon._pool_wait_until == 2 * POOL_WAIT + 1
    assert daemon._pool_traffic is None and not daemon.events


def test_freepool_wait_does_not_restart_when_unpin_fails(paths, monkeypatch):
    from xgw.daemon import POOL_WAIT
    from xgw.xraycore.api import ApiError

    daemon = _daemon(paths)
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag}]}
    daemon._pool_step(applied, {tag: {"alive": True}})
    initial_events = list(daemon.events)
    daemon._pool_step(applied, {})
    daemon.clock = lambda: POOL_WAIT

    def unavailable(*_args):
        raise ApiError("недоступен")

    with monkeypatch.context() as patch:
        patch.setattr(daemon.api, "unpin", unavailable)
        daemon._pool_step(applied, {})
    assert daemon._pool_pinned == tag and daemon._pool_traffic is None
    assert daemon._pool_wait_until == POOL_WAIT
    assert daemon.events == initial_events

    daemon.clock = lambda: POOL_WAIT + 1
    daemon._pool_step(applied, {})
    assert daemon.api.calls == [("pin", "pool", tag), ("unpin", "pool")]
    assert daemon._pool_traffic["closed"] is True
    assert len(daemon.events) == len(initial_events) + 1


def _youtube(daemon, key: str, *, state: str = "blocked", fails: int = 2,
             mbps: float | None = None, pool_tag: str | None = None) -> None:
    """Итог проверки YouTube сервера (Daemon._youtube_step) — прямо в память демона."""
    daemon._youtube[key] = {"state": state, "fails": fails, "mbps": mbps, "error": "",
                            "ts": daemon.wall()}
    if pool_tag is not None:
        daemon._youtube[key]["context"] = daemon._pool_youtube_context(pool_tag)


def test_pool_leaves_a_server_youtube_does_not_pass(paths):
    """Отчёт freepool-recovery2: YouTube через сервер пула буферизовался, и заказчик сменил сервер
    сам. Через закреплённый YouTube плох две проверки подряд — пул уходит на другой живой, с
    причиной в событии и в дневнике; одна неудача — не повод; плохи все — сервер прежний."""
    a, b = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": a}, {"tag": b}]}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {a: "a" * 32, b: "b" * 32}
    daemon._pool_names = {a: ("Первый", "DE"), b: ("Второй", "DE")}
    alive = {a: {"alive": True, "delay": 0.1}, b: {"alive": True, "delay": 0.3}}
    daemon._pool_step(applied, alive)
    assert daemon._pool_pinned == a
    _youtube(daemon, "a" * 32, fails=1, pool_tag=a)
    daemon._pool_step(applied, alive)
    assert daemon._pool_pinned == a
    _youtube(daemon, "a" * 32, state="slow", mbps=1.8, pool_tag=a)
    daemon._pool_step(applied, alive)
    assert daemon.api.calls[-1] == ("pin", "pool", b)
    assert daemon.events[-1] == (
        f"бесплатный пул: устройства {DEVICE} идут через «Второй» (DE) — «Первый» тормозит на "
        "YouTube (1,8 Мбит/с с серверов Google)")
    assert daemon.diary.days()[poolstats.day_of(NOW)]["switch_youtube"] == 1
    assert daemon._pool_summary()["traffic"]["servers"][0]["youtube"] == "slow"
    _youtube(daemon, "b" * 32, pool_tag=b)
    daemon._pool_step(applied, alive)
    assert daemon._pool_pinned == b and len(daemon.events) == 2


def test_pool_server_after_restart_is_not_announced_again(paths):
    """Отчёт freepool-recovery2, дефект 1: после перезапуска демона «весь дом идёт через» писался
    второй раз для того же сервера, хотя смены не было. Прежний сервер, пока жив, остаётся — без
    события и без счёта в дневнике, даже если другой отвечает быстрее; дальше — как всегда;
    прежний молчит — смена с причиной."""
    from xgw.daemon import POOL_PINNED_META

    a, b = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": a}, {"tag": b}]}
    paths.xray_config_file.write_text("{}", encoding="utf-8")
    daemon = _daemon(paths)
    daemon._pool_ids = {a: "a" * 32, b: "b" * 32}
    daemon._pool_boot = daemon._pool_saved = "b" * 32
    daemon._pool_step(applied, {a: {"alive": True, "delay": 0.1}, b: {"alive": True, "delay": 0.3}})
    assert daemon.api.calls == [("pin", "pool", b)] and daemon.events == []
    assert "switch_first" not in daemon.diary.days().get(poolstats.day_of(NOW), {})
    daemon._pool_step(applied, {a: {"alive": True, "delay": 0.1}, b: {"alive": False}})
    assert daemon._pool_pinned == a and "«pool-de-bbbb» не отвечает" in daemon.events[-1]
    assert daemon.store.meta[POOL_PINNED_META] == "a" * 32
    again = _daemon(paths)
    again._pool_ids = dict(daemon._pool_ids)
    again._pool_boot = again._pool_saved = "a" * 32
    again._pool_step(applied, {a: {"alive": False}, b: {"alive": True, "delay": 0.3}})
    assert again._pool_pinned == b and len(again.events) == 1
    assert "«pool-de-aaaa» не отвечает" in again.events[0]


@pytest.mark.parametrize("change", ["switch", "unpin", "disable"])
def test_freepool_pin_persistence_retries_without_reapplying(paths, monkeypatch, change):
    from sqlite3 import OperationalError

    from xgw.daemon import POOL_PINNED_META

    daemon = _daemon(paths)
    first, second = "pool-de-aaaa", "pool-de-bbbb"
    first_id, second_id = "a" * 32, "b" * 32
    daemon._pool_ids = {first: first_id, second: second_id}
    applied = {"outbounds": [{"tag": first}, {"tag": second}]}
    daemon._pool_step(applied, {first: {"alive": True}, second: {"alive": False}})
    assert daemon.store.get_meta(POOL_PINNED_META) == daemon._pool_saved == first_id

    # Only the durable pin write fails. The simulated Xray and the diary can confirm the change.
    save = daemon.store.set_meta

    def blocked(key, value):
        if key == POOL_PINNED_META:
            raise OperationalError("database is locked")
        save(key, value)

    if change == "disable":
        daemon.cfg.managed.routes = {}
    next_state = {first: {"alive": False}, second: {"alive": change == "switch"}}
    expected_tag = second if change == "switch" else ""
    expected_value = second_id if change == "switch" else ""
    with monkeypatch.context() as patch:
        patch.setattr(daemon.store, "set_meta", blocked)
        daemon._pool_step(applied, next_state)
    assert daemon._pool_pinned == expected_tag
    assert daemon.store.get_meta(POOL_PINNED_META) == daemon._pool_saved == first_id
    if change == "disable":
        assert daemon._pool_traffic is None
    else:
        assert daemon._pool_traffic["tag"] == expected_tag

    calls = list(daemon.api.calls)
    expected_calls = {
        "switch": [("pin", "pool", second)],
        "unpin": [("unpin", "pool")],
        "disable": [],
    }
    assert calls == [("pin", "pool", first)] + expected_calls[change]
    events = list(daemon.events)
    day = poolstats.day_of(NOW)
    diary = dict(daemon.diary.days()[day])

    daemon._pool_step(applied, next_state)
    daemon._pool_step(applied, next_state)
    assert daemon.store.get_meta(POOL_PINNED_META) == daemon._pool_saved == expected_value
    assert daemon.api.calls == calls
    assert daemon.events == events
    assert daemon.diary.days()[day] == diary


def test_freepool_pin_persistence_clears_a_missing_saved_exit_after_probes(paths):
    from xgw.daemon import POOL_PINNED_META

    daemon = _daemon(paths)
    missing_id = "b" * 32
    daemon._pool_boot = daemon._pool_saved = missing_id
    daemon.store.set_meta(POOL_PINNED_META, missing_id)
    tag = "pool-de-aaaa"
    applied = {"outbounds": [{"tag": tag}]}

    daemon._pool_step(applied, {})
    assert daemon._pool_boot == daemon.store.get_meta(POOL_PINNED_META) == missing_id
    assert daemon._pool_traffic is None

    daemon._pool_step(applied, {tag: {"alive": False}})
    assert daemon._pool_boot == daemon._pool_saved == daemon.store.get_meta(POOL_PINNED_META) == ""
    assert daemon._pool_traffic["closed"] is True
    assert daemon.api.calls == []


def test_youtube_is_checked_through_the_pool_server_that_carries_traffic(paths):
    """Сервер «pool», через который идёт трафик, проверяется первым — вместе с трафиком клиентов
    через него (без своей проверки); первая неудача подтверждается через YOUTUBE_RETRY; фоном —
    другой живой; шаг с замером скорости и следующий за ним — без проверок (счётчики испорчены)."""
    from xgw import daemon as daemon_module
    from xgw.watch import youtube

    a, b = "pool-de-aaaa", "pool-de-bbbb"
    applied = {"outbounds": [{"tag": a}, {"tag": b}], "inbounds": [
        {"tag": f"probe-de-{name}", "port": port,
         "settings": {"accounts": [{"user": "probe", "pass": "secret"}]}}
        for name, port in (("aaaa", 20001), ("bbbb", 20002))]}
    applied["routing"] = _pool_probe_routes(a, b)
    clock = [NOW]
    daemon = _daemon(paths)
    daemon.cfg = _cfg("on")
    daemon.cfg.managed.routes = {}
    atomic_write_json(paths.xray_config_file, applied)
    daemon._observe_pool_measurement_path()
    daemon.wall = lambda: clock[0]
    daemon._pool_ids = {a: "a" * 32, b: "b" * 32}
    daemon._pool_pinned = b
    checked = []

    def check(info, password, *, client, measure):
        checked.append((info.tag, password, round(client, 1), measure))
        if info.tag == b:
            return youtube.Verdict(youtube.SLOW, 1.0, 4_000_000)
        return youtube.Verdict(youtube.OK, 30.0, 4_000_000)

    daemon._youtube_check = check
    alive = {a: {"alive": True, "delay": 0.1}, b: {"alive": True, "delay": 0.3}}

    def step(seconds: float, downlink: int) -> None:
        clock[0] += seconds
        daemon._metrics = {"stats": {"outbound": {b: {"uplink": 0, "downlink": downlink}}}}
        daemon._youtube_step([], applied, alive, clock[0])

    step(0, 0)
    assert checked == [(b, "secret", 0.0, True)]
    assert daemon._youtube["b" * 32]["fails"] == 1 and daemon._youtube_bad("b" * 32) == ""
    step(20, 54_000_000)  # 50 МБ клиентов за 20 с плюс своя проверка: подтверждение ещё рано
    assert checked[-1][0] == a
    step(40, 79_000_000)  # 25 МБ клиентов за 40 с — 5 Мбит/с
    assert checked[-1] == (b, "secret", 5.0, True)
    assert daemon._youtube_bad("b" * 32) == (
        "тормозит на YouTube (1,0 Мбит/с с серверов Google и 5,0 Мбит/с у клиентов)")
    clock[0] += daemon.cfg.speed.youtube_minutes * 60
    daemon._pool_speed_ran = True
    step(20, 79_000_000)
    daemon._pool_speed_ran = False
    step(20, 79_000_000)
    assert len(checked) == 3
    step(20, 79_000_000)
    assert len(checked) == 4 and checked[-1][0] == b
    saved = json.loads(daemon.store.meta[daemon_module.YOUTUBE_META])
    assert saved["b" * 32]["fails"] == 3 and saved["a" * 32]["state"] == "ok"
    assert daemon.diary.days()[poolstats.day_of(NOW)]["youtube_slow"] == 3


def test_pool_youtube_rechecks_after_wan_and_discards_a_policy_race(paths):
    from xgw.daemon import YOUTUBE_META, YOUTUBE_RETRY
    from xgw.watch import youtube

    tag, key = "pool-de-aaaa", "a" * 32
    applied = {
        "outbounds": [{"tag": tag}],
        "inbounds": [{"tag": "probe-de-aaaa", "port": 20001,
                      "settings": {"accounts": [{"user": "probe", "pass": "secret"}]}}],
    }
    atomic_write_json(paths.xray_config_file, applied)
    daemon = _daemon(paths)
    daemon.freepool.summary_snapshot = {}
    daemon._pool_ids = {tag: key}
    clock = [NOW]
    daemon.wall = lambda: clock[0]
    alive = {tag: {"alive": True, "delay": 0.1}}
    daemon._pool_step(applied, alive)
    _youtube(daemon, key)  # старая запись без контекста
    assert not daemon._youtube_bad(key, pool_tag=tag)
    assert "youtube" not in daemon._pool_summary()["traffic"]["servers"][0]

    blocked = youtube.Verdict(youtube.BLOCKED, bytes_used=1024)
    daemon._youtube_check = lambda *args, **kwargs: blocked
    daemon._youtube_step([], applied, alive, clock[0])
    assert daemon._youtube[key]["fails"] == 1
    clock[0] += YOUTUBE_RETRY
    daemon._youtube_step([], applied, alive, clock[0])
    assert daemon._youtube_bad(key, pool_tag=tag)

    daemon.cfg.speed.max_mb += 1
    assert daemon._youtube_bad(key, pool_tag=tag)
    daemon.cfg.speed.youtube_mbps += 1
    assert not daemon._youtube_bad(key, pool_tag=tag)
    assert "youtube" not in daemon._pool_summary()["traffic"]["servers"][0]
    daemon.cfg.speed.youtube_mbps -= 1

    daemon._observe_pool_wan = lambda: daemon._pool_wan.observe("new-wan")
    daemon._observe_pool_measurement_path()
    assert "youtube" not in daemon._pool_summary()["traffic"]["servers"][0]
    daemon._youtube_step([], applied, alive, clock[0])
    assert daemon._youtube[key]["fails"] == 1 and not daemon._youtube_bad(key, pool_tag=tag)
    assert daemon.api.calls == [("pin", "pool", tag)]

    def changed_policy(*args, **kwargs):
        daemon.cfg.free_pool.region = "US"
        return blocked

    saved = daemon.store.meta[YOUTUBE_META]
    daemon._youtube_check = changed_policy
    clock[0] += YOUTUBE_RETRY
    daemon._youtube_step([], applied, alive, clock[0])
    assert daemon.store.meta[YOUTUBE_META] == saved
    assert daemon._youtube_own == (tag, 1024)
    assert "youtube" not in daemon._pool_summary()["traffic"]["servers"][0]


def test_youtube_switches_pause_when_every_server_is_bad(paths):
    """Три смены из-за YouTube за час — дело не в серверах: смены приостанавливаются на два часа
    (событие), проверки при этом идут."""
    from xgw.daemon import YOUTUBE_PAUSE

    daemon = _daemon(paths)
    _youtube(daemon, "a" * 32)
    assert daemon._youtube_bad("a" * 32) == "не пропускает YouTube"
    for _ in range(3):
        daemon._youtube_switched()
    assert "смены из-за YouTube приостановлены на 2 ч" in daemon.events[-1]
    assert daemon._youtube_bad("a" * 32) == ""
    daemon.wall = lambda: NOW + YOUTUBE_PAUSE
    _youtube(daemon, "a" * 32)
    assert daemon._youtube_bad("a" * 32) == "не пропускает YouTube"
    # Отчёт youtube2: файлы Google через сервер не скачать (ни основной, ни запасной) — неудача.
    _youtube(daemon, "a" * 32, state="unknown")
    assert daemon._youtube_bad("a" * 32).startswith("не даёт замерить скорость YouTube")


def test_long_step_says_where_the_time_went(paths):
    """Отчёт youtube2: шаги по 93–120 с шли «без проверок и замеров» — строка о долгом шаге
    называет части шага не короче TICK_PART, самые долгие первыми."""
    daemon = _daemon(paths)
    daemon._scanned = daemon._youtube_ran = False
    daemon._tick_spent = {"сигналы ядра": 2.0, "подписка и сборка конфига": 85.4,
                          "перехват и конфиг": 12.0}
    assert daemon._tick_work() == (
        "без проверок и замеров; дольше всего — подписка и сборка конфига 85 с, "
        "перехват и конфиг 12 с")
