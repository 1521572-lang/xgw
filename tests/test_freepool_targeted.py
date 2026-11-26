"""R50: одна целевая проверка в штатной очереди FreePool."""

import json
from pathlib import Path

import pytest

from xgw import actions, cli, config
from xgw.freepool import pool, probe, traffic
from xgw.freepool.models import Backend, ProviderResult, Status, Variant
from xgw.freepool.store import PoolStore
from xgw.paths import Paths

NOW = 1_800_000_000.0


@pytest.fixture()
def catalog(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.etc.mkdir(parents=True)
    paths.config_file.write_text(
        '[free_pool]\nmode = "observe"\nproviders = ["vpnbook"]\nchecks_per_step = 1\n',
        encoding="utf-8",
    )
    cfg, _ = config.load(paths.config_file)
    variants = [
        Variant(provider="vpnbook", backend=Backend.XRAY, protocol="fixture", host="",
                address=f"198.51.100.{slot}", port=443, transport="tcp", name="fixture",
                country_hint="DE")
        for slot in (10, 11, 12)
    ]
    store = PoolStore(paths)
    store.commit(ProviderResult("vpnbook", Status.SUCCESS, variants, NOW - 3600))
    return paths, cfg, variants


def test_bounded_cli_validates_and_deduplicates_the_request(catalog, monkeypatch, capsys):
    paths, _cfg, (selected, other, _) = catalog
    store = PoolStore(paths)
    monkeypatch.setattr(cli.status, "read_status", lambda *_: {"free_pool": {"mode": "observe"}})
    command = ["pool", "test", selected.variant_id, "--bounded"]
    with pytest.raises(SystemExit) as invalid:
        cli.main(command[:-1])
    assert invalid.value.code == 2
    assert cli.main(["pool", "test", selected.variant_id[:6], "--bounded"]) == 2
    assert cli.main(["pool", "test", "0" * 32, "--bounded"]) == 2
    assert store.test_request() is None
    assert cli.main(command) == cli.main(command) == 0
    assert cli.main(["pool", "test", other.variant_id, "--bounded"]) == 1
    assert store.test_request() == selected.variant_id
    assert (store.dir / "test-request.json").stat().st_mode & 0o777 == 0o600
    assert "уже ожидает" in capsys.readouterr().out
    assert cli.main(["pool", "status", "--json"]) == 0
    output = capsys.readouterr().out
    assert json.loads(output)["test_pending"] is True and selected.variant_id not in output
    store.set_background_paused(True)
    assert cli.main(command) == 2 and store.test_request() == selected.variant_id


def test_worker_keeps_member_priority_and_candidate_interval(catalog, monkeypatch):
    paths, cfg, (selected, member, _other) = catalog
    clock = [NOW]
    worker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    worker.members = frozenset({member.variant_id[:8]})
    worker.store.save_candidates({
        selected.variant_id: {"checked_at": NOW - pool.CHECK_EVERY + 20, "verdict": "TIMEOUT"},
    })
    assert actions.request_pool_test(paths, cfg, selected.variant_id).ok
    seen = []

    def check(variant, **kwargs):
        seen.append(variant.variant_id)
        return probe.Outcome("TIMEOUT", stage="download", probe_phase="tls")

    monkeypatch.setattr(worker, "refresh_backend", lambda: "fixture")
    monkeypatch.setattr(worker, "_check_proxy", check)
    assert worker.check_some(mark=None, xray_bin=None) == 1
    assert seen == [member.variant_id] and worker.store.test_request() == selected.variant_id

    clock[0] += 25
    worker.store.set_background_paused(True)
    assert worker.check_some(mark=None, xray_bin=None) == 0
    assert seen == [member.variant_id] and worker.store.test_request() == selected.variant_id
    worker.store.set_background_paused(False)
    assert worker.check_some(mark=None, xray_bin=None) == 1
    record = worker.store.candidates()[selected.variant_id]
    assert record["checked_at"] == NOW + 25 and record["probe_phase"] == "tls"
    assert seen == [member.variant_id, selected.variant_id] and worker.store.test_request() is None


def test_manual_probe_respects_routine_budget_and_counts_cancelled_slot(catalog, monkeypatch):
    paths, cfg, (selected, other, _) = catalog
    worker = pool.FreePool(cfg, paths, clock=lambda: NOW)
    cfg.free_pool.budget_mb = 2
    cfg.free_pool.health_reserved_mb = 1
    worker.store.save_candidates({"_ledger": {"items": [[NOW, 1_048_576]]}})
    assert actions.request_pool_test(paths, cfg, selected.variant_id).ok
    seen = []

    def check(variant, **kwargs):
        seen.append(variant.variant_id)
        return probe.Outcome("CANCELLED", bytes_used=17)

    monkeypatch.setattr(worker, "refresh_backend", lambda: "fixture")
    monkeypatch.setattr(worker, "_check_proxy", check)
    assert worker.check_some(mark=None, xray_bin=None) == 0 and not seen
    assert worker.store.test_request() == selected.variant_id
    cfg.free_pool.budget_mb = 3
    assert worker.check_some(mark=None, xray_bin=None) == 0
    assert seen == [selected.variant_id] and worker.store.test_request() == selected.variant_id
    assert worker.spent_today() == 1_048_576 + 17
    assert other.variant_id not in worker.store.candidates()


def test_recovery_waits_survives_restart_and_returns_after_a_fresh_check(catalog, monkeypatch):
    paths, cfg, (selected, _, _) = catalog
    clock = [NOW]
    worker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    key = selected.variant_id
    worker.store.save_candidates({
        key: {"checked_at": NOW - pool.CHECK_EVERY - 1, "verdict": "OK", "egress_country": "DE"},
    })
    monkeypatch.setattr(pool, "_due", lambda delay: delay)
    monkeypatch.setattr(worker, "refresh_backend", lambda: "fixture")
    fail = probe.Outcome("TIMEOUT", stage="download", probe_kind="timeout", probe_phase="tls")
    result = [fail]
    monkeypatch.setattr(worker, "_check_proxy", lambda *_args, **_kwargs: result[0])

    assert worker.check_some(mark=None, xray_bin=None) == 1
    assert traffic.admitted(cfg, paths, NOW) == []
    first = worker.store.candidates()[key]["recovery"]
    assert first == {"failures": 1, "until": NOW + 60, "country": "DE"}
    assert pool.server_rows(cfg, paths, NOW)[0]["next_at"] == NOW + 60
    worker._record(selected, probe.Outcome("CANCELLED", bytes_used=7))
    assert worker.spent_today() == 7 and worker.store.candidates()[key]["recovery"] == first
    assert actions.request_pool_test(paths, cfg, key).ok

    worker = pool.FreePool(cfg, paths, clock=lambda: clock[0])
    monkeypatch.setattr(worker, "refresh_backend", lambda: "fixture")
    monkeypatch.setattr(worker, "_check_proxy", lambda *_args, **_kwargs: result[0])
    for count, delay in enumerate((60, 120, 240, 480, 960, 1920, 3600, 3600), start=1):
        saved = worker.store.candidates()[key]["recovery"]
        assert saved["failures"] == min(count, pool.RECOVERY_STEPS)
        assert saved["until"] == clock[0] + delay
        clock[0] += delay - 1
        assert selected not in worker.next_checks(None, requested=key)
        clock[0] += 1
        if count == 8:
            result[0] = probe.Outcome("OK", egress_country="DE", stage="download")
        worker.members = frozenset({key}) if count == 1 else frozenset()
        worker.urgent = worker.members
        if count == 1:
            assert selected not in worker.next_checks(None, requested=key)
            worker.members = worker.urgent = frozenset()
        assert worker.next_checks(1, requested=key) == [selected]
        assert worker.check_some(mark=None, xray_bin=None) == 1
    current = worker.store.candidates()[key]
    assert current["verdict"] == "OK" and "recovery" not in current
    assert {item.variant.variant_id for item in traffic.admitted(cfg, paths, clock[0])} == {key}
    assert selected not in worker.next_checks(None)


@pytest.mark.parametrize("outcome", [
    probe.Outcome("UNTESTED", stage="core_missing"),
    probe.Outcome("CONNECT_FAIL", stage="download", probe_kind="http", http_status=429),
    probe.Outcome("TIMEOUT", stage="download"),  # у старых записей нет подробностей
])
def test_recovery_does_not_retry_unrelated_failures_early(catalog, outcome):
    paths, cfg, (selected, _, _) = catalog
    worker = pool.FreePool(cfg, paths, clock=lambda: NOW)
    key = selected.variant_id
    worker.store.save_candidates({
        key: {"checked_at": NOW - 600, "verdict": "OK", "egress_country": "DE"},
    })
    worker._record(selected, outcome)
    assert "recovery" not in worker.store.candidates()[key]
    assert selected not in worker.next_checks(None, requested=key)


def test_unknown_variant_keeps_ordinary_probe_interval(catalog):
    paths, cfg, (selected, _, _) = catalog
    worker = pool.FreePool(cfg, paths, clock=lambda: NOW)
    worker._record(selected, probe.Outcome("TIMEOUT", stage="download", probe_kind="timeout"))
    assert "recovery" not in worker.store.candidates()[selected.variant_id]
    assert selected not in worker.next_checks(None, requested=selected.variant_id)


def test_targeted_sstp_waits_at_provider_limit(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    cfg = config.Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["vpngate"]
    cfg.free_pool.provider_handshakes_per_hour = 1
    worker = pool.FreePool(cfg, paths, clock=lambda: NOW)
    variant = Variant(
        provider="vpngate", backend=Backend.SSTP, protocol="sstp", host="",
        address="198.51.100.10", port=443, transport="tcp", name="fixture", country_hint="DE",
    )
    worker.store.commit(ProviderResult("vpngate", Status.SUCCESS, [variant], NOW - 3600))
    worker.store.save_candidates({"_handshakes": {"items": [[NOW - 30, "vpngate"]]}})
    assert actions.request_pool_test(paths, cfg, variant.variant_id).ok
    monkeypatch.setattr(worker, "refresh_backend", lambda: "")
    monkeypatch.setattr(probe, "check_tunnel", lambda *a, **kw: pytest.fail("SSTP over quota"))
    assert worker.check_some(mark=2, xray_bin=Path("/fixture/xray")) == 0
    assert worker.store.test_request() == variant.variant_id
