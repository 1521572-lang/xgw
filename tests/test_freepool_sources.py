"""Контракт чтения каталогов FreePool для R50."""

import json
import time
from dataclasses import replace

import pytest

from xgw import cli
from xgw.config import Config
from xgw.freepool import pool, traffic
from xgw.freepool.models import Backend, ProviderResult, Status, Variant
from xgw.freepool.store import SOURCE_LEASE, PoolStore
from xgw.paths import Paths


def test_sources_keeps_last_good_catalog_after_failed_refresh(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path / "gateway"))
    paths = Paths.from_env()
    paths.etc.mkdir(parents=True)
    paths.config_file.write_text(
        '[free_pool]\nmode = "observe"\nproviders = ["vpngate", "vpnbook"]\n', encoding="utf-8"
    )
    store = PoolStore(paths)
    now = int(time.time())
    when = now - SOURCE_LEASE - 60
    variant = Variant(
        provider="vpngate", backend=Backend.SSTP, protocol="sstp", host="private.example",
        address="", port=443, transport="tcp", name="private", country_hint="NL",
        source_url="https://private.example/catalog?token=private",
    )
    assert store.commit(ProviderResult("vpngate", Status.SUCCESS, [variant], when))
    assert not store.commit(ProviderResult(
        "vpngate", Status.RATE_LIMITED, retrieved_at=now, detail="private refresh response",
    ))
    files = {file: file.read_bytes() for file in store.dir.rglob("*.json")}

    def unexpected_pool(*args, **kwargs):
        raise AssertionError("sources must not start a pool runtime")

    monkeypatch.setattr(pool, "FreePool", unexpected_pool)
    assert cli.main(["pool", "sources", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload == {
        "mode": "observe",
        "sources": [
            {"id": "vpngate", "status": "RATE_LIMITED", "retrieved_at": when,
             "attempted_at": now, "variants": 1, "stale": True},
            {"id": "vpnbook", "status": "—", "retrieved_at": None, "attempted_at": None,
             "variants": 0, "stale": False},
        ],
    }
    assert cli.main(["pool", "sources"]) == 0
    text = capsys.readouterr().out
    assert "просит реже" in text and "список устарел" in text and "списка ещё нет" in text
    assert "private" not in text
    assert {file: file.read_bytes() for file in store.dir.rglob("*.json")} == files
    assert not paths.db_file.exists()


@pytest.mark.parametrize(("status", "complete", "authoritative"), [
    (Status.PARTIAL, False, True),
    (Status.SUCCESS, True, False),
])
def test_catalog_lease_follows_each_variant_when_an_update_is_incomplete(
    tmp_path, status, complete, authoritative,
):
    paths = Paths(tmp_path)
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["igareck"]
    store = PoolStore(paths)
    now = 1_800_000_000.0
    old = Variant(
        provider="igareck", backend=Backend.XRAY, protocol="vless", host="",
        address="198.51.100.10", port=443, transport="tcp", name="fixture A", country_hint="DE",
    )
    visible = replace(old, address="198.51.100.11", name="fixture B")
    assert store.commit(ProviderResult("igareck", Status.SUCCESS, [old, visible], now, True, True))
    for hours in (1, 23):
        at = now + hours * 3600
        assert store.commit(
            ProviderResult("igareck", status, [visible], at, complete, authoritative),
        )
    end = now + SOURCE_LEASE
    assert not store.commit(ProviderResult("igareck", Status.RATE_LIMITED, retrieved_at=end))
    store = PoolStore(paths, strict_reads=True)
    snap = store.snapshot("igareck")
    assert [row["name"] for row in snap["variants"]] == ["fixture B"]
    assert [row["last_seen"] for row in snap["carried_variants"]] == [now]
    assert store.variants("igareck") == [visible, old]
    store.save_candidates({variant.variant_id: {
        "checked_at": end - 1, "verdict": "OK", "egress_country": "DE", "provider": "igareck",
    } for variant in (old, visible)})
    assert {item.variant.variant_id for item in traffic.admitted(cfg, paths, end - 1)} == {
        old.variant_id, visible.variant_id,
    }
    assert [item.variant for item in traffic.admitted(cfg, paths, end)] == [visible]
    report = traffic.candidate_report(cfg, paths, end)
    assert report["by_reason"] == {"eligible": 1, "catalog_stale": 1}
    assert pool.FreePool(cfg, paths, clock=lambda: end).summary()["ready"] == 1
    assert traffic.pin_gone(cfg, paths, old.variant_id) == ""

    assert store.commit(
        ProviderResult("igareck", status, [visible], end + 1, complete, authoritative),
    )
    assert store.variants("igareck") == [visible]
    assert store.commit(
        ProviderResult("igareck", status, [old, visible], end + 2, complete, authoritative),
    )
    assert traffic.candidate_report(cfg, paths, end + 2)["eligible"] == 2


def test_authoritative_complete_catalog_replaces_carried_variants(tmp_path):
    store = PoolStore(Paths(tmp_path))
    old = Variant("vpnbook", Backend.XRAY, "fixture", "", "198.51.100.10", 443, "tcp", "A", "DE")
    visible = replace(old, address="198.51.100.11", name="B")
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, [old, visible], 100, True, True))
    assert store.commit(ProviderResult("vpnbook", Status.PARTIAL, [visible], 200))
    assert store.variants("vpnbook") == [visible, old]
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, [visible], 300, True, True))
    assert store.variants("vpnbook") == [visible]
