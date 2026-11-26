"""R50: очередь опроса, сроки источника и сохранение принятого каталога."""

import json

import pytest

from xgw import actions, cli
from xgw.config import Config
from xgw.freepool import pool
from xgw.freepool.models import Backend, ProviderResult, Status, Variant
from xgw.freepool.store import PoolStore
from xgw.paths import Paths


def test_refresh_command_coalesces_and_reports_a_single_source(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.etc.mkdir(parents=True)
    paths.config_file.write_text(
        '[free_pool]\nmode = "observe"\nproviders = ["vpngate"]\n', encoding="utf-8",
    )
    monkeypatch.setattr(cli.status, "read_status", lambda *_: {"free_pool": {"mode": "observe"}})
    command = ["pool", "refresh", "--source", "vpngate"]
    store = PoolStore(paths)
    assert cli.main(["pool", "refresh", "--source", "vpnbook"]) == 2
    assert store.refresh_requests() == ()
    assert cli.main(command) == 0 and cli.main(command) == 0
    assert "уже ожидает" in capsys.readouterr().out
    assert cli.main(["pool", "status", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["refresh_pending"] == ["vpngate"]
    assert store.refresh_requests() == ("vpngate",)
    assert (store.dir / "refresh-requests.json").stat().st_mode & 0o777 == 0o600
    store.set_background_paused(True)
    assert cli.main(command) == 2
    store.set_background_paused(False)
    paths.config_file.write_text('[free_pool]\nmode = "off"\n', encoding="utf-8")
    assert cli.main(command) == 2 and store.refresh_requests() == ("vpngate",)


def test_requested_poll_respects_schedule_pause_and_rate_limit(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["vpnbook", "vpngate"]
    store = PoolStore(paths)
    variant = Variant(
        provider="vpngate", backend=Backend.SSTP, protocol="sstp", host="",
        address="198.51.100.10", port=443, transport="tcp", name="fixture", country_hint="DE",
    )
    assert store.commit(ProviderResult("vpngate", Status.SUCCESS, [variant], 900),
                        next_refresh_at=1000)
    assert store.commit(ProviderResult("vpnbook", Status.SUCCESS, retrieved_at=950),
                        next_refresh_at=1000)
    assert actions.request_pool_refresh(paths, cfg, "vpngate").ok
    clock = [999.0]
    worker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    calls = []

    def rate_limited(provider, **kwargs):
        calls.append(provider)
        assert actions.request_pool_refresh(paths, cfg, "vpnbook").ok
        return ProviderResult(provider, Status.RATE_LIMITED, retrieved_at=clock[0])

    monkeypatch.setattr(worker, "poll", rate_limited)
    assert not worker.refresh_due(via=None, mark=None)
    assert not calls
    store.set_background_paused(True)
    clock[0] = 1000.0
    assert not worker.refresh_due(via=None, mark=None, force=True)
    assert not calls and store.refresh_requests() == ("vpngate",)
    store.set_background_paused(False)
    [result] = worker.refresh_due(via=None, mark=None)
    assert result.status is Status.RATE_LIMITED and calls == ["vpngate"]
    snapshot = store.snapshot("vpngate")
    assert snapshot["retrieved_at"] == 900 and store.variants("vpngate") == [variant]
    assert snapshot["last_attempt"]["status"] == "RATE_LIMITED"
    assert store.refresh_requests() == ("vpnbook",)

    restarted = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    assert restarted.next_refresh["vpngate"] > clock[0]
    assert restarted.failures["vpngate"] == 1
    assert actions.request_pool_refresh(paths, cfg, "vpngate").ok

    def finish(provider, **kwargs):
        calls.append(provider)
        return ProviderResult(provider, Status.SUCCESS, retrieved_at=clock[0])

    monkeypatch.setattr(restarted, "poll", finish)
    assert [item.provider for item in restarted.refresh_due(via=None, mark=None, force=True)] == [
        "vpnbook",
    ]
    assert store.refresh_requests() == ("vpngate",)
    assert not restarted.refresh_due(via=None, mark=None)
    cfg.free_pool.providers = ["vpngate"]
    assert not restarted.refresh_due(via=None, mark=None, force=True)
    assert calls == ["vpngate", "vpnbook"]


def test_request_remains_queued_if_result_cannot_be_saved(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["vpngate"]
    worker = pool.FreePool(cfg, paths)
    assert actions.request_pool_refresh(paths, cfg, "vpngate").ok
    monkeypatch.setattr(
        worker, "poll",
        lambda name, **kwargs: ProviderResult(name, Status.SUCCESS, retrieved_at=80),
    )

    def fail(*args, **kwargs):
        raise OSError("fixture disk failure")

    monkeypatch.setattr(worker.store, "commit", fail)
    with pytest.raises(OSError, match="fixture disk failure"):
        worker.refresh_due(via=None, mark=None)
    assert worker.store.refresh_requests() == ("vpngate",)
    assert not worker.refresh_due(via=None, mark=None, force=True)


def test_corrupt_request_does_not_disable_scheduled_polling(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["vpngate"]
    worker = pool.FreePool(cfg, paths)
    worker.store.dir.mkdir(parents=True)
    (worker.store.dir / "refresh-requests.json").write_text('{"sources":"vpngate"}', "utf-8")
    assert not actions.request_pool_refresh(paths, cfg, "vpngate").ok
    monkeypatch.setattr(
        worker, "poll",
        lambda name, **kwargs: ProviderResult(name, Status.SUCCESS, retrieved_at=80),
    )
    assert [item.provider for item in worker.refresh_due(via=None, mark=None)] == ["vpngate"]
