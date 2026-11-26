"""R50: региональная настройка, предпроверка и сборка пула."""

import json
import logging
import time

import pytest

from xgw import cli, config, engine, managed
from xgw.freepool import traffic
from xgw.freepool.models import Backend, ProviderResult, Status, Variant
from xgw.freepool.store import PoolStore
from xgw.paths import Paths


@pytest.fixture()
def selection_root(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.etc.mkdir(parents=True)
    paths.config_file.write_text(
        '[free_pool]\nmode = "observe"\nregion = "EU"\nregion_policy = "preferred"\n'
        'fallback_regions = ["ASIA"]\nproviders = ["vpnbook"]\n',
        encoding="utf-8",
    )
    return paths


def test_select_and_reset_report_saved_policy(selection_root, monkeypatch, capsys):
    paths = selection_root
    panel = managed.path_for(paths.config_file)
    panel.write_text('{"free_pool_mode":"observe"}', encoding="utf-8")
    toml = paths.config_file.read_bytes()
    monkeypatch.setattr(cli.status, "read_status", lambda *_: {"free_pool": {
        "mode": "observe", "region": "EU", "region_policy": "preferred",
    }})
    assert cli.main(["pool", "select", "--region", "US", "--policy", "strict"]) == 0
    capsys.readouterr()
    assert cli.main(["pool", "status", "--json"]) == 0
    status = json.loads(capsys.readouterr().out)
    assert status["mode"] == "observe" and status["region"] == "EU"
    assert status["selection"] == {"region": "US", "policy": "strict"}
    cfg, _ = config.load(paths.config_file)
    assert traffic.wanted_regions(cfg) == ["US"] and cfg.free_pool.fallback_regions == ["ASIA"]
    assert not traffic.pool_active(cfg)
    assert managed.load(panel)[0]["free_pool_selection"] == {"region": "US", "policy": "strict"}
    assert cli.main(["pool", "select", "--reset", "--policy", "strict"]) == 2
    assert cli.main(["pool", "select", "--reset"]) == 0
    cfg, _ = config.load(paths.config_file)
    assert (cfg.free_pool.region, cfg.free_pool.region_policy) == ("EU", "preferred")
    assert traffic.wanted_regions(cfg) == ["EU", "ASIA"]
    assert managed.load(panel)[0]["free_pool_selection"] is None
    assert paths.config_file.read_bytes() == toml


@pytest.mark.parametrize("whole_house", [False, True])
def test_active_pool_preflight_and_strict_region_excludes_old_member(selection_root, whole_house):
    paths = selection_root
    panel = managed.path_for(paths.config_file)
    now = time.time()
    store = PoolStore(paths)
    eu, us = [
        Variant(provider="vpnbook", backend=Backend.XRAY, protocol="fixture", host="",
                address=f"198.51.100.{slot}", port=443, transport="tcp",
                name=country, country_hint=country)
        for slot, country in ((10, "DE"), (11, "US"))
    ]
    store.commit(ProviderResult("vpnbook", Status.SUCCESS, [eu, us], now))
    store.save_candidates({
        eu.variant_id: {"checked_at": now, "verdict": "OK", "egress_country": "DE"},
    })
    panel.write_text(json.dumps({
        "free_pool_mode": "on" if whole_house else "observe",
        "free_pool_pin": eu.variant_id,
        "routes": [{"mac": "02:00:00:00:00:01", "ip": "192.168.50.20", "server": "pool"}],
    }), encoding="utf-8")
    before = panel.read_bytes()
    assert cli.main(["pool", "select", "--region", "US", "--policy", "strict"]) == 2
    assert panel.read_bytes() == before
    store.save_candidates({
        **store.candidates(),
        us.variant_id: {"checked_at": now, "verdict": "OK", "egress_country": "US"},
    })
    assert cli.main(["pool", "select", "--region", "US", "--policy", "strict"]) == 0
    cfg, _ = config.load(paths.config_file)
    assert traffic.pool_active(cfg)
    assert cfg.managed.routes == {"192.168.50.20": "pool"}
    assert cfg.managed.free_pool_pin == eu.variant_id
    old = {"outbounds": [{"tag": f"pool-de-{eu.variant_id[:8]}"}]}
    ready, _hosts = engine._pool_servers(
        cfg, paths, engine.Inventory(), old, None, logging.getLogger("test"), active=True,
    )
    assert [item.variant.variant_id for item in ready] == [us.variant_id]

    store.save_candidates({us.variant_id: store.candidates()[us.variant_id]})
    saved = panel.read_bytes()
    assert cli.main(["pool", "select", "--reset"]) == 2  # TOML region has no ready exit now
    assert panel.read_bytes() == saved


def test_incomplete_region_pair_is_rejected(selection_root):
    path = selection_root.config_file
    managed.path_for(path).write_text('{"free_pool_selection":{"region":"US"}}', encoding="utf-8")
    with pytest.raises(config.ConfigError, match="free_pool_selection"):
        config.load(path)


@pytest.mark.parametrize(("mode", "assigned", "selection", "blockers"), [
    ("observe", False, None, []),
    ("observe", False, {"region": "EU", "policy": "preferred"}, ["saved_selection"]),
    ("observe", True, {"region": "US", "policy": "strict"},
     ["assigned_devices", "saved_selection"]),
    ("on", False, None, ["whole_house"]),
    ("off", True, None, ["assigned_devices"]),
])
def test_rollback_check_reads_saved_policy_without_changes(
    selection_root, capsys, mode, assigned, selection, blockers,
):
    paths = selection_root
    panel = managed.path_for(paths.config_file)
    panel.write_text(json.dumps({
        "free_pool_mode": mode,
        "free_pool_selection": selection,
        "routes": [{"mac": "02:00:00:00:00:01", "ip": "192.0.2.20", "server": "pool"}]
        if assigned else [],
        "subscriptions": [{"name": "sample", "url": "https://example.test/private"}],
    }), encoding="utf-8")
    before = {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()}
    assert cli.main(["pool", "rollback-check", "--json"]) == (2 if blockers else 0)
    output = capsys.readouterr()
    assert not output.err
    assert json.loads(output.out) == {
        "mode": mode,
        "assigned_devices": int(assigned),
        "saved_selection": selection,
        "rollback_selection": {"region": "EU", "policy": "preferred"},
        "blockers": blockers,
    }
    after = {path: path.read_bytes() for path in paths.root.rglob("*") if path.is_file()}
    assert after == before


def test_rollback_check_rejects_unreadable_settings(selection_root, capsys):
    panel = managed.path_for(selection_root.config_file)
    panel.write_text("{", encoding="utf-8")
    assert cli.main(["pool", "rollback-check", "--json"]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "panel.json" in output.err
