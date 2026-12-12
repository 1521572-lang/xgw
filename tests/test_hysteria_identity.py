"""M2: local profiles only. No external servers, binaries or user configuration."""

import hashlib
import json
import logging
import time
from types import SimpleNamespace

import pytest

from xgw import engine, masking, model, pin
from xgw.config import Config, Subscription
from xgw.generator import builder, profiles, validate
from xgw.parsers.common import parse_body, parse_link
from xgw.paths import Paths, atomic_write_json

A = 'test-A"part\nend'
B = "test-B/other"
LOG = logging.getLogger("test.hysteria")


def _outbound(auth, tag="NL"):
    return {
        "protocol": "hysteria",
        "tag": tag,
        "settings": {"version": 2, "address": "203.0.113.12", "port": 443},
        "streamSettings": {
            "network": "hysteria", "security": "tls",
            "tlsSettings": {"serverName": "edge.example.org"},
            "hysteriaSettings": {"version": 2, "auth": auth},
        },
    }


def _body(*accounts):
    return json.dumps([{"outbounds": [_outbound(auth)]} for auth in accounts])


def _nodes(*accounts):
    raws, _, warnings = parse_body(_body(*accounts), "fixture")
    assert len(raws) == len(accounts) and not warnings
    return [model.raw_to_node(raw, "fixture") for raw in raws]


def _build(nodes, prefer=()):
    cfg = Config()
    cfg.filters.max_members = 1
    selected = builder.select_nodes(nodes, cfg, prefer=prefer)
    result = builder.build(cfg, selected, hosts={}, probe_password="x" * 32)
    return selected, result


def _accounts(result):
    by_tag = {item["tag"]: item for item in result.config["outbounds"]
              if item["protocol"] == "hysteria"}
    return {by_tag[info.tag]["streamSettings"]["hysteriaSettings"]["auth"]: info
            for info in result.nodes}


def test_two_accounts_survive_selection_and_build():
    """Copy just this test module to the parent for the negative control."""
    nodes = _nodes(A, B)
    assert all(node.capability == "xray" for node in nodes)
    model.split_variants(nodes)
    selected, built = _build(nodes)
    assert len(built.nodes) == 2, "M2: two Xray accounts collapsed during selection"
    assert selected.stats["duplicates"] == 0
    assert {info.role for info in built.nodes} == {"proxy", "spare"}
    assert len({node.fingerprint for node in nodes}) == 2
    assert profiles.params_key(nodes[0]) != profiles.params_key(nodes[1])
    accounts = _accounts(built)
    assert accounts[A].fingerprint == nodes[0].fingerprint
    assert accounts[B].fingerprint == nodes[1].fingerprint


def test_cold_order_real_duplicates_and_non_secret_keys():
    def split(*accounts):
        nodes = _nodes(*accounts)
        model.split_variants(nodes)
        return nodes

    first, other, copy = split(A, B, A)
    second, again = split(B, A)
    assert first.fingerprint == again.fingerprint == copy.fingerprint
    assert other.fingerprint == second.fingerprint != first.fingerprint
    selected, result = _build([first, other, copy])
    assert len(result.nodes) == 2 and selected.stats["duplicates"] == 1
    for node in (first, other):
        key = model.variant_key(node)
        assert "test-" not in key and "test-" not in profiles.params_key(node)
    assert model.variant_key(first, legacy=True) == model.variant_key(other, legacy=True)


def test_collect_restart_pin_and_inventory(tmp_path, caplog):
    paths = Paths(root=tmp_path)
    paths.ensure()
    local = tmp_path / "input.json"
    cfg = Config()
    cfg.subscriptions = [Subscription(name="example", url=local.as_uri())]
    caplog.set_level(logging.INFO, logger=LOG.name)

    def poll(*accounts, prefer=()):
        local.write_text(_body(*accounts), encoding="utf-8")
        inventory = engine.collect(cfg, paths, mark=None, logger=LOG)
        assert inventory.complete and len(inventory.nodes) == len(accounts)
        engine.save_inventory(paths, cfg, inventory)
        selected, built = _build(inventory.nodes, prefer)
        assert not selected.stats["duplicates"]
        atomic_write_json(paths.xray_config_file, built.config, mode=0o600)
        return built, inventory.nodes

    original, _ = poll(A)
    saved = {"tag": original.nodes[0].tag, "until": None}
    first = original.nodes[0].fingerprint
    pair, _ = poll(A, B)
    both = _accounts(pair)
    second = both[B].fingerprint
    assert first == both[A].fingerprint != second
    reordered, nodes = poll(B, A, prefer=[second])
    restored = pin.resolve(saved, builder.applied_nodes(reordered.config, nodes))
    assert restored and restored.fingerprint == first and restored.role == "spare"
    assert _accounts(reordered)[B].fingerprint == second
    alone, _ = poll(A)
    assert pin.resolve(saved, alone.nodes).fingerprint == first
    other, _ = poll(B)
    assert pin.resolve(saved, other.nodes) is None
    again, _ = poll(B, A)
    assert _accounts(again)[A].fingerprint == first

    for path in (engine.fingerprints_file(paths), engine.inventory_file(paths)):
        assert "test-" not in path.read_text(encoding="utf-8")
        assert path.stat().st_mode & 0o777 == 0o600
    assert "test-A" not in caplog.text and "test-B" not in caplog.text


@pytest.mark.parametrize("with_history", [True, False])
def test_pre_upgrade_tag_follows_applied_account_not_input_order(tmp_path, with_history):
    paths = Paths(root=tmp_path)
    paths.ensure()
    (old,) = _nodes(A)
    base = old.fingerprint
    _, applied = _build([old])
    atomic_write_json(paths.xray_config_file, applied.config, mode=0o600)
    engine.save_inventory(paths, Config(), engine.Inventory(nodes=[old]))
    if with_history:
        # Exact pre-M2 key. There was no transport credential in this history.
        key = json.dumps({"tlsSettings.serverName": "edge.example.org"})
        digest = hashlib.sha256(key.encode()).hexdigest()[:16]
        atomic_write_json(engine.fingerprints_file(paths),
                          {"known": {base: {digest: [base, time.time()]}}}, mode=0o600)
    local = tmp_path / "pair.json"
    local.write_text(_body(B, A), encoding="utf-8")
    cfg = Config()
    cfg.subscriptions = [Subscription(name="example", url=local.as_uri())]
    nodes = engine.collect(cfg, paths, mark=None, logger=LOG).nodes
    assert len(nodes) == 2 and nodes[1].fingerprint == base != nodes[0].fingerprint
    _, rebuilt = _build(nodes)
    saved = {"tag": applied.nodes[0].tag}
    assert pin.resolve(saved, rebuilt.nodes) == _accounts(rebuilt)[A]


def test_an_unknown_replacement_cannot_claim_a_pin():
    known = {}
    (original,) = _nodes(A)
    model.split_variants([original], known, now=1)
    (replacement,) = _nodes(B)
    model.split_variants([replacement], known, now=2)
    assert original.fingerprint[:4] != replacement.fingerprint[:4]
    (again,) = _nodes(A)
    model.split_variants([again], known, now=3)
    assert again.fingerprint == original.fingerprint

    ambiguous = _nodes(B, A)
    model.split_variants(ambiguous, previous={original.fingerprint})
    assert all(item.fingerprint[:4] != original.fingerprint[:4] for item in ambiguous)


def test_validator_masks_auth_in_text_and_escaped_json(monkeypatch, tmp_path):
    payload = {"outbounds": [_outbound(A), _outbound(B)]}
    message = f"rejected: {A} {json.dumps(A)} {B}"
    monkeypatch.setattr(validate, "secret_tempdir", lambda: str(tmp_path))
    monkeypatch.setattr(validate.subprocess, "run",
                        lambda *args, **kwargs: SimpleNamespace(
                            stdout="", stderr=message, returncode=1))
    ok, output = validate._test_once(payload, tmp_path / "xray")
    assert ok is False and output == 'rejected: *** "***" ***'
    assert "test-" not in masking.mask_text(json.dumps(payload), masking.collect_secrets(payload))


def test_wrong_protocol_as_chain_link_cannot_enter_the_build():
    main = _outbound(A)
    main["streamSettings"]["sockopt"] = {"dialerProxy": "hop"}
    wrong = {**_outbound(B, tag="hop"), "protocol": "hysteria2"}
    raw, _, warnings = parse_body(json.dumps({"outbounds": [main, wrong]}))
    assert not raw and any("hysteria2" in message for message in warnings)
    assert "test-" not in str(warnings)


def test_json_and_uri_formats_stay_separate():
    wrong = {**_outbound(A, tag=A), "protocol": "hysteria2"}
    raw, _, warnings = parse_body(json.dumps({"outbounds": [wrong, _outbound(B)]}))
    assert len(raw) == len(warnings) == 1
    assert raw[0].protocol == "hysteria" and raw[0].singbox is None
    assert "hysteria2" in warnings[0] and "26.10.10" not in warnings[0]
    assert "test-" not in warnings[0]
    uri = parse_link("hy2://fixture@edge.example.org:443")
    assert uri.protocol == "hysteria2" and uri.singbox and not uri.outbound
    sb = {"type": "hysteria2", "server": "edge.example.org", "server_port": 443,
          "password": "fixture", "tls": {"enabled": True}}
    servers, _, warnings = parse_body(json.dumps({"outbounds": [sb]}))
    assert len(servers) == 1 and not warnings
    assert servers[0].singbox and not servers[0].outbound
