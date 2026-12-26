"""Subscription eligibility and the two desktop views. No real network or gateway."""

from dataclasses import replace

import pytest
from test_generator import _build
from test_gui_server_data import catalog

from xgw import actions, engine
from xgw.freepool.store import PoolStore
from xgw.generator import builder
from xgw.gui import listing
from xgw.model import blocked_server_name
from xgw.paths import Paths, atomic_write_json


@pytest.mark.parametrize("name", [
    "🇳🇱 БЕЛЫЕ СПИСКИ", "DE | обход белых-списков", "белый_список",
    "Белые\u200bСписки", "white list", "WHITELIST", "Белые • списки 2",
])
def test_exclude_provider_labels(name):
    assert blocked_server_name(name)


@pytest.mark.parametrize("name", ["DE x100", "Белый шум", "whiteboard", "NL", None])
def test_keep_other_names(name):
    assert not blocked_server_name(name)


def test_alias_and_chained_dialer_cannot_win_rating_preference_or_reserve():
    _, cfg, selection = _build()
    first, safe = selection.members
    chain = replace(first, keep_tag="hop", name="белые списки")
    child = replace(selection.spares[0],
                    outbound={"streamSettings": {"sockopt": {"dialerProxy": "hop"}}})
    nodes = [first, safe, child, chain]
    bad = {first.fingerprint, child.fingerprint}
    chosen = builder.select_nodes(nodes, cfg, prefer=sorted(bad), reserve=child.fingerprint,
                                  costs={child.fingerprint: 100}, scores=dict.fromkeys(bad, 1000))
    assert chosen.members == [safe]
    assert not chosen.spares and not chosen.chains and chosen.reserve is None
    assert builder.label_exclusions(nodes) == bad
    only = builder.select_nodes([first, child, chain], cfg)
    assert not only.members and not only.spares
    with pytest.raises(builder.BuildError, match="метк"):
        builder.build(cfg, replace(selection, chains=[chain]), hosts={})


@pytest.mark.parametrize("source", ["panel", "cli"])
def test_old_inventory_refuses_manual_selection_before_api(tmp_path, monkeypatch, source):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    built, cfg, selection = _build()
    first = selection.members[0]
    tag = next(node.tag for node in built.nodes if node.fingerprint == first.fingerprint)
    atomic_write_json(paths.xray_config_file, built.config)
    row = {"fingerprint": first.fingerprint, "name": "Белые списки", "source": "A"}
    atomic_write_json(engine.inventory_file(paths), {"servers": [row]})
    monkeypatch.setattr(actions.validate, "find_xray", lambda *_: paths.xray_bin)
    monkeypatch.setattr(engine, "make_api", lambda *_: pytest.fail("must not pin"))
    result = actions.pin(cfg, paths, tag, "forever", source=source)
    assert result.code == 2 and "белые списки" in result.text
    inventory = engine.Inventory([first, replace(first, name=row["name"])])
    engine.save_inventory(paths, cfg, inventory)
    saved = engine.load_inventory(paths)
    assert len(saved) == 2 and all(item["skip"] == "label" for item in saved)


def test_both_cached_pool_generations_reject_labels(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    pool = PoolStore(Paths.from_env())
    row = dict(provider="test", backend="xray", protocol="vless", host="server.test",
               address="192.0.2.3", port=443, transport="tcp", name="NL", country_hint="NL")
    bad = dict(row, name="белые списки", port=8443)
    snapshot = {"variants": [bad, row], "carried_variants": [bad]}
    assert [v.name for v, _ in pool._entries(snapshot)] == ["NL"]


def test_desktops_hide_dead_and_stale_by_default_and_never_show_labels():
    rows = [
        dict(status="member", alive=True), dict(status="member", alive=False),
        dict(status="spare", verdict="SLOW", responding=True),
        dict(status="spare", verdict="OK", responding=False),
        dict(status="spare", verdict="TIMEOUT"), dict(status="waiting"),
        dict(status="member", alive=True, name="Белые списки"),
    ]
    state = {"servers": [
        {"name": str(i), "source": "A", "tag": str(i), "fingerprint": f"{i:08x}", **row}
        for i, row in enumerate(rows)
    ]}
    group, = listing.groups(state, responding_only=True)
    assert [item.name for item in group.items] == ["0", "2"]
    assert not group.can_disable_all
    assert len(listing.groups(state)[0].items) == 6
    _, items = catalog.catalog(state)
    assert len(items) == 6
    visible = catalog.filtered(items, "sub:A", "", "responding", "name")
    assert [item.id for item in visible] == ["0", "2"]
