"""Контракт чтения каталогов FreePool для R50."""

import json
import time

from xgw import cli
from xgw.freepool import pool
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
