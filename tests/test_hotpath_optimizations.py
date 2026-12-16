"""Контракты оптимизаций горячих путей и совместимости плоского settings Xray."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from xgw import config, cost, engine, fetch
from xgw.freepool import providers
from xgw.freepool import store as pool_store_mod
from xgw.freepool.pool import _ExplorationCancel
from xgw.freepool.store import PoolStore
from xgw.generator import phone
from xgw.model import ServerNode
from xgw.parsers import convert
from xgw.paths import Paths, atomic_write_json
from xgw.store import SCHEMA_VERSION, Store


def test_default_tls_context_reuses_cached_context_and_reloads_on_ca_change(monkeypatch):
    created = 0
    real_create = fetch.ssl.create_default_context
    stamp = [(1, 100, 2048)]

    def tracked_create(*args, **kwargs):
        nonlocal created
        created += 1
        return real_create(*args, **kwargs)

    monkeypatch.setattr(fetch, "_tls_cache", None)
    monkeypatch.setattr(fetch, "_ca_bundle_stamp", lambda: stamp[0])
    monkeypatch.setattr(fetch.ssl, "create_default_context", tracked_create)

    first = fetch.default_tls_context()
    second = fetch.default_tls_context()
    assert first is second
    assert created == 1

    stamp[0] = (2, 200, 4096)
    refreshed = fetch.default_tls_context()
    assert refreshed is not first
    assert created == 2


def test_store_creates_and_uses_hot_indexes_for_new_and_legacy_v1_databases(tmp_path):
    fresh_path = tmp_path / "fresh.db"
    with closing(Store(fresh_path)) as store:
        plan_nodes = " ".join(
            str(row[-1])
            for row in store.conn.execute(
                "EXPLAIN QUERY PLAN SELECT source, name FROM nodes WHERE tag=? LIMIT 2",
                ("proxy-nl-1234",),
            )
        )
        plan_events = " ".join(
            str(row[-1])
            for row in store.conn.execute(
                "EXPLAIN QUERY PLAN SELECT ts FROM events WHERE kind=? ORDER BY id DESC LIMIT 1",
                ("rotation",),
            )
        )
        assert "nodes_tag" in plan_nodes
        assert "events_kind_id" in plan_events

    # База схемы v1, созданная до появления индексов: открытие не берёт write-lock,
    # read_only не пишет в файл, а первая штатная запись создаёт недостающие индексы.
    legacy_path = tmp_path / "legacy_v1.db"
    with closing(sqlite3.connect(legacy_path)) as db, db:
        db.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
        db.execute(
            "CREATE TABLE nodes (fingerprint TEXT PRIMARY KEY, tag TEXT, role TEXT, "
            "name TEXT, source TEXT, address TEXT, port INTEGER, updated INTEGER)"
        )
        db.execute(
            "CREATE TABLE events (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, "
            "kind TEXT, detail TEXT)"
        )
        db.execute(
            "CREATE TABLE scans (probe_tag TEXT PRIMARY KEY, verdict TEXT, bytes INTEGER, "
            "seconds REAL, error TEXT, ts REAL)"
        )
        db.execute(
            "CREATE TABLE scan_bodies (ts REAL NOT NULL, origin TEXT NOT NULL, "
            "bytes INTEGER NOT NULL, source TEXT, quota_bytes INTEGER, purpose TEXT)"
        )
        db.execute(
            "CREATE TABLE usage (day TEXT, kind TEXT, key TEXT, up INTEGER NOT NULL DEFAULT 0, "
            "down INTEGER NOT NULL DEFAULT 0, billed INTEGER NOT NULL DEFAULT 0, "
            "PRIMARY KEY (day, kind, key))"
        )
        db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    raw_before = legacy_path.read_bytes()
    with closing(Store(legacy_path, read_only=True)) as ro_store:
        assert ro_store.last_event_time("rotation") is None
    assert legacy_path.read_bytes() == raw_before

    with closing(sqlite3.connect(legacy_path)) as lock_holder:
        lock_holder.execute("BEGIN IMMEDIATE")
        with closing(Store(legacy_path)) as unlocked_open:
            assert unlocked_open.get_meta("missing") is None
        lock_holder.rollback()

    with closing(Store(legacy_path)) as writer:
        writer.add_event("rotation", "a -> b")
        names = {
            row[0]
            for row in writer.conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'index'"
            )
        }
        assert {"nodes_tag", "events_kind_id"}.issubset(names)


def test_cost_multiplier_caches_regex_and_preserves_set_membership():
    cost._compile_multiplier.cache_clear()
    pattern = cost.DEFAULT_MULTIPLIER_REGEX
    for _ in range(25):
        assert cost.multiplier("x10 Германия", pattern) == 10.0
    info = cost._compile_multiplier.cache_info()
    assert info.misses == 1 and info.hits >= 24
    assert cost.cost_of("x5 NL", "sub1", {"sub1"}, pattern) == 5.0
    assert cost.cost_of("x5 NL", "sub2", (name for name in ("sub1",)), pattern) == 0.0


def test_engine_save_and_load_inventory_caches_by_stat_and_isolates_mutations(
    tmp_path, monkeypatch,
):
    paths = Paths(root=tmp_path)
    cfg = config.Config()
    cfg.filters.include_regex = r"NL|DE"
    cfg.managed.disabled = ["fp-disabled"]

    quarantine_calls = 0
    real_quarantined = engine.quarantined

    def counted_quarantined():
        nonlocal quarantine_calls
        quarantine_calls += 1
        return real_quarantined()

    monkeypatch.setattr(engine, "quarantined", counted_quarantined)
    nodes = [
        ServerNode(
            fingerprint=f"fp-{idx:04d}",
            name=f"NL-{idx}",
            source="main",
            protocol="vless",
            address="203.0.113.10",
            port=443,
            country="nl",
            outbound={"protocol": "vless", "settings": {}},
        )
        for idx in range(50)
    ]
    inv = engine.Inventory(nodes=nodes)
    engine.save_inventory(paths, cfg, inv)
    assert quarantine_calls == 1

    engine._read_inventory_cached.cache_clear()
    first = engine.load_inventory(paths)
    assert len(first) == 50
    first[0]["name"] = "MUTATED"
    first.clear()

    second = engine.load_inventory(paths)
    assert len(second) == 50 and second[0]["name"] == "NL-0"
    assert engine._read_inventory_cached.cache_info().hits >= 1

    atomic_write_json(
        engine.inventory_file(paths),
        {"saved": 1.0, "servers": [{"fingerprint": "fp-new", "name": "DE-1"}]},
        mode=0o600,
    )
    updated = engine.load_inventory(paths)
    assert [row["fingerprint"] for row in updated] == ["fp-new"]


def test_pool_store_background_paused_caches_stat_and_tracks_updates(tmp_path, monkeypatch):
    paths = Paths(root=tmp_path)
    store = PoolStore(paths)
    reads = 0
    orig_read = pool_store_mod._read

    def counted_read(path, *, strict=False):
        nonlocal reads
        reads += 1
        return orig_read(path, strict=strict)

    monkeypatch.setattr(pool_store_mod, "_read", counted_read)
    cancel = _ExplorationCancel(store, None)
    for _ in range(40):
        assert not cancel.is_set()
    assert reads == 0

    store.set_background_paused(True)
    reads = 0
    fresh_cancel = _ExplorationCancel(store, None)
    assert fresh_cancel.is_set()
    for _ in range(40):
        assert store.background_paused()
    assert reads == 1

    # Внешняя атомарная запись другим процессом обновляет inode/размер и сразу видна.
    atomic_write_json(store.dir / "background.json", {"paused": False}, mode=0o600)
    assert not store.background_paused()


def test_inventory_cache_retries_after_read_error_without_file_change(tmp_path, monkeypatch):
    paths = Paths(root=tmp_path)
    path = engine.inventory_file(paths)
    row = {"fingerprint": "fp-current", "name": "NL"}
    atomic_write_json(path, {"servers": [row]}, mode=0o600)
    reads = _fail_first_read(path, monkeypatch)

    assert engine.load_inventory(paths) == []
    assert engine._singbox_inventory(paths) == [row]
    assert engine.load_inventory(paths) == [row]
    assert reads == [path, path]


def test_freepool_pause_cache_retries_after_read_error_without_file_change(tmp_path, monkeypatch):
    store = PoolStore(Paths(root=tmp_path))
    store.set_background_paused(True)
    path = store.dir / "background.json"
    reads = _fail_first_read(path, monkeypatch)
    cancel = _ExplorationCancel(store, None)

    assert not cancel.is_set()
    assert cancel.is_set()
    assert store.background_paused()
    assert reads == [path, path]


def _fail_first_read(path, monkeypatch):
    read_text = Path.read_text
    reads = []

    def read_once_with_error(self, *args, **kwargs):
        if self == path:
            reads.append(self)
            if len(reads) == 1:
                raise OSError("temporary read error")
        return read_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read_once_with_error)
    return reads


def test_flat_xray_outbound_settings_validation_and_conversion():
    # 1. Валидация плоского settings в FreePool (совместимость с Xray #7599).
    flat_plain_vless = {
        "protocol": "vless",
        "settings": {
            "address": "203.0.113.5",
            "port": 443,
            "id": "11111111-1111-1111-1111-111111111111",
            "encryption": "none",
        },
        "streamSettings": {"network": "tcp", "security": "none"},
    }
    assert "без TLS и шифрования" in providers.xray_problem(flat_plain_vless)

    flat_bad_flow = {
        "protocol": "vless",
        "settings": {
            "address": "203.0.113.5",
            "port": 443,
            "id": "11111111-1111-1111-1111-111111111111",
            "flow": "xtls-rprx-direct",
        },
        "streamSettings": {"network": "tcp", "security": "tls"},
    }
    assert "убран из Xray" in providers.xray_problem(flat_bad_flow)

    flat_good_vless = {
        "protocol": "vless",
        "settings": {
            "address": "203.0.113.5",
            "port": 443,
            "id": "11111111-1111-1111-1111-111111111111",
            "flow": "xtls-rprx-vision",
        },
        "streamSettings": {"network": "tcp", "security": "tls"},
    }
    assert providers.xray_problem(flat_good_vless) == ""

    flat_bad_ss = {
        "protocol": "shadowsocks",
        "settings": {
            "address": "203.0.113.6",
            "port": 8388,
            "method": "rc4-md5",
            "password": "secret",
        },
    }
    assert "шифр Shadowsocks" in providers.xray_problem(flat_bad_ss)

    # 2. Перевод плоского vmess и socks в sing-box без потери полей.
    flat_vmess = {
        "protocol": "vmess",
        "settings": {
            "address": "203.0.113.7",
            "port": 443,
            "id": "22222222-2222-2222-2222-222222222222",
            "security": "aes-128-gcm",
            "alterId": 2,
        },
        "streamSettings": {"network": "tcp", "security": "tls"},
    }
    sb_vmess = convert.to_singbox(flat_vmess)
    assert sb_vmess is not None
    assert sb_vmess.main["security"] == "aes-128-gcm"
    assert sb_vmess.main["alter_id"] == 2

    flat_socks = {
        "protocol": "socks",
        "settings": {
            "address": "127.0.0.1",
            "port": 10808,
            "user": "xgw",
            "pass": "bridge-secret",
        },
    }
    sb_socks = convert.to_singbox(flat_socks)
    assert sb_socks is not None
    assert sb_socks.main["username"] == "xgw"
    assert sb_socks.main["password"] == "bridge-secret"

    # 3. Определение локального моста sing-box в генераторе конфига телефона.
    assert phone._bridge(flat_socks) is True
