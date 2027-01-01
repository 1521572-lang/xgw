"""Subscription eligibility and the two desktop views. No real network or gateway."""

import json
from dataclasses import replace

import pytest
from test_generator import _build
from test_gui_server_data import catalog

from docs.helpers.subscription_choices import compare
from xgw import actions, engine
from xgw.freepool.store import PoolStore
from xgw.generator import builder
from xgw.gui import listing
from xgw.model import blocked_server_name
from xgw.paths import Paths, atomic_write_json


@pytest.mark.parametrize("name", [
    "🇳🇱 БЕЛЫЕ СПИСКИ", "DE | обход белых-списков", "белый_список",
    "Белые\u200bСписки", "white list", "WHITELIST", "Белые • списки 2",
    "БЕЛЫЕ СПИСКИ123", "1Бeлыe cпиcки", "Белы́е Спи́ски", "WhiteList12",
])
def test_exclude_provider_labels(name):
    assert blocked_server_name(name)


@pytest.mark.parametrize("name", [
    "БЕЛ. списки", "Бeл. cпиcки №2", "Бел.список", "бел. списков", "Бел_списки-1",
    "Списки для мобильного интернета", "Список под мобильные сети", "моб. списки",
    "Мобильный интернет", "Списки для LTE", "Список 4G", "Списки для мобилы",
    "Mobile lists", "Mobile data lists", "Allowlist", "Обход БС",
])
def test_mobile_list_names(name):
    assert blocked_server_name(name)


@pytest.mark.parametrize("name", [
    "Список серверов", "Белград", "LTE", "Важные списки", "Мобильный клиент",
    "DE Mobile", "x100", "Mobile game", "белый шум", "Мобильный оператор",
])
def test_ordinary_names_do_not_grant_or_deny_by_price_or_country(name):
    assert not blocked_server_name(name)


def test_mobile_policy_filters_all_sources_and_preserves_user_exclusions():
    _, cfg, selection = _build()
    first, second = selection.members
    spare = selection.spares[0]
    mobile = replace(first, name="бел. списки", source="A")
    alias = replace(first, name="NL", source="B")
    disabled = replace(second, name="Mobile lists", source="B")
    cfg.managed.disabled = [second.fingerprint]
    cfg.managed.routes = {"192.168.50.101": first.fingerprint}
    nodes = [alias, mobile, disabled, spare]
    chosen = builder.select_nodes(nodes, cfg, prefer=[first.fingerprint], reserve=first.fingerprint)
    assert chosen.members == [spare] and not chosen.spares and not chosen.reserve
    assert not builder.device_routes(cfg, builder.build(cfg, chosen, hosts={}).nodes)
    only = builder.select_nodes(nodes[:-1], cfg)
    assert not only.members and not only.spares
    with pytest.raises(builder.BuildError, match="балансировщика"):
        builder.build(cfg, only, hosts={})
    cfg.managed.mobile_lists = True
    chosen = builder.select_nodes(nodes, cfg, prefer=[first.fingerprint])
    assert {node.fingerprint for node in chosen.members} == {first.fingerprint, spare.fingerprint}
    assert builder.device_routes(cfg, builder.build(cfg, chosen, hosts={}).nodes)
    cfg.managed.removed = [first.fingerprint]
    assert builder.select_nodes(nodes, cfg).members == [spare]


def test_mobile_only_inventory_needs_authoritative_and_nonempty_feed():
    mobile = {"fingerprint": "1234abcd", "name": "бел. списки"}
    normal = {"fingerprint": "abcddcba", "name": "NL"}
    assert engine.mobile_only_inventory([mobile, dict(normal, skip="retained")], True)
    assert not engine.mobile_only_inventory([mobile], False)
    assert not engine.mobile_only_inventory([], True)
    assert not engine.mobile_only_inventory([mobile, normal], True)


def test_old_mobile_chains_are_excluded_even_when_their_child_names_are_ordinary():
    config = {"outbounds": [
        {"tag": "бел. списки", "protocol": "vless"},
        {"tag": "hop", "protocol": "socks", "proxySettings": {"tag": "бел. списки"}},
        {"tag": "proxy-nl-1111", "protocol": "vless",
         "streamSettings": {"sockopt": {"dialerProxy": "hop"}}},
        {"tag": "proxy-nl-1112", "protocol": "vless"},
    ]}
    assert builder.excluded_tags(config, set(), {}) == {"бел. списки", "hop", "proxy-nl-1111"}
    assert builder.excluded_tags(config, {"1112abad"}, {"proxy-nl-1112": "1112abcd"}) == {
        "бел. списки", "hop", "proxy-nl-1111",
    }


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
        dict(status="spare", verdict="SLOW", responding=True, scanned=999),
        dict(status="spare", verdict="OK", responding=False, scanned=999),
        dict(status="spare", verdict="TIMEOUT"), dict(status="waiting"),
        dict(status="member", alive=True, name="Белые списки"),
    ]
    state = {"now": 1000, "updated": 999, "servers": [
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


def test_picker_counts_fresh_replies_instead_of_125_enabled_rows():
    rows = [dict(source="A", fingerprint=f"{i:08x}", name=f"NL {i}", tag=f"spare-{i}",
                 status="spare", verdict="OK", scanned=1) for i in range(126)]
    rows[-1].update(status="disabled")
    for row in rows[:15]:
        row["scanned"] = 9999
    state = {"now": 10000, "updated": 9998, "servers": rows}
    summary, = compare(state, panel=True)
    assert summary["enabled_before"] == 125 and summary["positive_but_not_current"] == 110
    assert summary["rows"] == 126 and summary["responding"] == 15
    group, = listing.groups(state, responding_only=True)
    assert len(group.items) == 15 and group.count == "отвечают 15 · в каталоге 126"
    sources, items = catalog.catalog(state)
    assert sources[0].detail == group.count and sum(e.choosable for e in items) == 15
    assert len(catalog.filtered(items, "sub:A", "", "responding", "name")) == 15
    rows[0]["verdict"] = "TIMEOUT"
    rows[1]["name"] = "Белые списки"
    rows[2]["scanned"] = 10001
    group, = listing.groups(state, responding_only=True)
    assert len(group.items) == 12 and group.count == "отвечают 12 · в каталоге 125"
    state["now"] += 100
    assert not listing.groups(state, responding_only=True)
    assert not any(e.choosable for e in catalog.catalog(state)[1])


def test_applied_only_summary_hides_sources_and_does_not_infer_catalog_size():
    row = dict(source="private source", name="private name", status="member",
               alive=True, fingerprint="private id", tag="private tag")
    state = {"now": 1000, "updated": 999, "servers": [row, dict(row, name="Белые списки")]}
    summary, = compare(state, panel=False)
    assert "private" not in json.dumps(summary)
    assert summary["enabled_before"] is None and summary["waiting"] is None
    assert summary["labelled"] == summary["duplicate_ids"] == 1
    assert summary["responding"] == summary["catalog"] == 0


def test_legacy_aliases_never_reappear_in_devices_removed_or_recent_choices():
    safe = dict(source="A", name="NL", status="member", alive=True, fingerprint="11111111",
                tag="proxy-nl-1111")
    alias = dict(safe, source="B", name="UK", fingerprint="22222222", tag="proxy-uk-2222")
    state = {
        "now": 1000, "updated": 999, "lan": {"interface": "lan0"},
        "devices": [{"mac": "test"}], "servers": [safe, safe, alias],
        "removed": [dict(alias, name="Белые списки")],
    }
    assert not listing.removed(state)
    assert set(dict(listing.devices(state)[0].choices)) == {"", safe["fingerprint"]}
    assert [e.id for e in catalog.catalog(state)[1]] == [safe["tag"]]
    state["members"] = [dict(safe, name="Белые списки")]
    assert not catalog.catalog(state)[1]
    assert not listing.groups(state, responding_only=True)


def test_cached_reply_requires_a_current_measurement_and_valid_status():
    row = dict(status="spare", verdict="OK", responding=True, scanned=9500)
    state = {"now": 10000, "updated": 9999}
    assert listing.subscription_reply(row, state)
    for bad in (None, False, 0, 6399, 10001, float("nan"), "9500"):
        assert not listing.subscription_reply(dict(row, scanned=bad), state)
    assert not listing.subscription_reply(row, dict(state, xray={"ok": False}))
    assert not listing.subscription_reply(row, dict(state, updated=None))
    assert not listing.subscription_reply(dict(row, responding=False), state)


def test_partial_alias_and_retained_reality_copy_are_excluded_from_inventory_choices(
    tmp_path, monkeypatch,
):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    _, cfg, selection = _build()
    first, second = selection.members
    twin = replace(second, retained=True)
    engine.save_inventory(paths, cfg, engine.Inventory([first, twin], complete=False),
                          excluded_labels={first.fingerprint})
    rows, complete = engine.load_inventory_snapshot(paths)
    assert not complete and [row["skip"] for row in rows] == ["label", "retained"]
    engine.save_inventory(paths, cfg, engine.Inventory([first, second, twin]))
    rows, complete = engine.load_inventory_snapshot(paths)
    assert complete and len(rows) == 2
    assert all(row["skip"] not in ("label", "retained") for row in rows)
