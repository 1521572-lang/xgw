"""Фоновая пауза R50, расписание и здоровье действующих участников."""

import json

from xgw import cli
from xgw.config import Config
from xgw.freepool import pool, probe
from xgw.freepool.models import Backend, ProviderResult, Status, Variant
from xgw.freepool.store import PoolStore
from xgw.paths import Paths


def test_pause_and_resume_commands_preserve_mode_and_assignments(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.etc.mkdir(parents=True)
    paths.config_file.write_text('[free_pool]\nmode = "observe"\n', encoding="utf-8")
    settings = paths.config_file.with_name("panel.json")
    settings.write_text('{"free_pool_mode":"observe","free_pool_pin":""}', encoding="utf-8")
    before = settings.read_bytes()
    monkeypatch.setattr(cli.status, "read_status", lambda *_: {"free_pool": {"mode": "observe"}})
    store = PoolStore(paths)

    assert not store.background_paused()
    assert cli.main(["pool", "pause-background"]) == 0
    assert cli.main(["pool", "pause-background"]) == 0
    assert PoolStore(paths).background_paused()
    capsys.readouterr()
    assert cli.main(["pool", "status", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == {
        "mode": "observe", "background_paused": True, "refresh_pending": [], "test_pending": False,
        "selection": {"region": "EU", "policy": "strict"},
    }
    assert cli.main(["pool", "resume-background"]) == 0
    assert not PoolStore(paths).background_paused()
    assert settings.read_bytes() == before


def test_summary_uses_one_candidate_snapshot_for_all_counters(tmp_path, monkeypatch):
    cfg = Config()
    cfg.free_pool.providers = []
    now = 1000
    worker = pool.FreePool(cfg, Paths(tmp_path), clock=lambda: now)
    reads = []

    def candidates():
        reads.append(True)
        return {
            "_tunnels": {"items": [[now, "OK", 1]]},
            "_handshakes": {"items": [[now, "vpngate"]]},
            "_ledger": {"items": [[now, 1_048_576]]},
            "_list_ledger": {"items": [[now, 2_097_152]]},
        }

    monkeypatch.setattr(worker.store, "candidates", candidates)
    summary = worker.summary()
    assert reads == [True]
    assert summary["tunnels_up"] == summary["handshakes_day"] == 1
    assert (summary["spent_mb"], summary["lists_spent_mb"]) == (1, 2)


def test_paused_refresh_keeps_provider_deadlines(tmp_path, monkeypatch):
    cfg = Config()
    cfg.free_pool.providers = ["mahdibland"]
    clock = [1000.0]
    worker = pool.FreePool(cfg, Paths(tmp_path), clock=lambda: clock[0])
    checked = []

    def poll(source, *, via, mark):
        checked.append(source)
        return ProviderResult(source, Status.SUCCESS, retrieved_at=clock[0])

    monkeypatch.setattr(worker, "poll", poll)
    worker.next_refresh = {"mahdibland": 1040.0}
    worker.store.set_background_paused(True)
    assert not worker.refresh_due(via=None, mark=None, force=True)
    assert not checked and worker.next_refresh == {"mahdibland": 1040.0}
    worker.store.set_background_paused(False)
    assert not worker.refresh_due(via=None, mark=None)
    clock[0] = 1041.0
    assert len(worker.refresh_due(via=None, mark=None)) == 1
    assert checked == ["mahdibland"]


def test_pause_allows_member_health_and_defers_new_candidates(tmp_path, monkeypatch):
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["mahdibland"]
    now = 1_800_000_000.0
    worker = pool.FreePool(cfg, Paths(tmp_path), clock=lambda: now)
    variants = [
        Variant(provider="mahdibland", backend=Backend.XRAY, protocol="fixture", host="",
                address=f"198.51.100.{slot}", port=443, transport="tcp", name="",
                country_hint="DE")
        for slot in (10, 11)
    ]
    member, candidate = variants
    worker.store.commit(ProviderResult("mahdibland", Status.SUCCESS, variants, now))
    worker.members = frozenset({member.variant_id[:8]})
    worker.urgent = worker.members
    worker.store.set_background_paused(True)
    checked = []

    def check(variant, **kwargs):
        checked.append(variant.variant_id)
        return probe.Outcome("OK", egress_country="DE")

    monkeypatch.setattr(worker, "_check_proxy", check)
    monkeypatch.setattr(worker, "refresh_backend", lambda: "fixture")
    assert worker.check_some(mark=None, xray_bin=None) == 1
    assert checked == [member.variant_id]
    assert worker.store.candidates()[member.variant_id]["verdict"] == "OK"
    assert candidate.variant_id not in worker.store.candidates()
    worker.store.set_background_paused(False)
    assert worker.check_some(mark=None, xray_bin=None) == 1
    assert checked == [member.variant_id, candidate.variant_id]


def test_exploration_cancellation_stays_latched_through_resume(tmp_path):
    store = PoolStore(Paths(tmp_path))
    cancel = pool._ExplorationCancel(store, None)
    assert not cancel.is_set()
    store.set_background_paused(True)
    assert cancel.is_set()
    store.set_background_paused(False)
    assert cancel.is_set()
