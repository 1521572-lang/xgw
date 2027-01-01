"""Xray outbound formats and optional real-core checks."""

import copy
import json
import logging
import os
from pathlib import Path

import pytest

from xgw import engine
from xgw.config import Config
from xgw.freepool import probe
from xgw.freepool.models import Variant
from xgw.generator import validate
from xgw.model import raw_to_node
from xgw.parsers import convert
from xgw.parsers.common import parse_links_text
from xgw.paths import Paths
from xgw.watch import shadow
from xgw.xraycore import binary

UUID = "11111111-2222-4333-8444-555555555555"
MARKER = b'SOCKS outbound "settings.servers"'
ENDPOINT = {"address": "127.0.0.1", "port": 1080}
ACCOUNTS = {
    "vless": {"id": UUID, "encryption": "none", "level": 1},
    "vmess": {"id": UUID, "alterId": 0, "security": "auto"},
    "trojan": {"password": "fixture"},
    "shadowsocks": {"method": "aes-128-gcm", "password": "fixture"},
    "socks": {"user": "fixture", "pass": "password"},
    "http": {"user": "fixture", "pass": "password"},
}


def nested(protocol):
    fields = ACCOUNTS[protocol]
    key = "vnext" if protocol in ("vless", "vmess") else "servers"
    server = ENDPOINT.copy()
    if protocol in ("trojan", "shadowsocks"):
        server.update(fields)
    else:
        server["users"] = [fields.copy()]
    return {"protocol": protocol, "tag": protocol, "settings": {key: [server]}}


@pytest.mark.parametrize("protocol", ACCOUNTS)
def test_flat_outbound_formats_preserve_settings_and_transport(protocol):
    outbound = nested(protocol)
    if protocol == "http":
        outbound["settings"]["headers"] = {"X-Fixture": "example"}
    outbound["streamSettings"] = {"network": "tcp", "sockopt": {"dialerProxy": "chain-fixture"}}
    original = copy.deepcopy(outbound)
    expected = ENDPOINT | ACCOUNTS[protocol]
    expected.pop("alterId", None)
    if protocol == "http":
        expected["headers"] = {"X-Fixture": "example"}
    assert convert.xray_flat_outbound(outbound) == outbound | {"settings": expected}
    assert outbound == original


@pytest.mark.parametrize("settings", [
    {"servers": [ENDPOINT, ENDPOINT]},
    {"servers": [ENDPOINT | {"users": [{"user": "a"}, {"user": "b"}]}]},
    {"servers": [ENDPOINT | {"users": [{"user": "", "pass": "secret-fixture"}]}]},
    {"servers": [ENDPOINT], "address": "203.0.113.1"},
    {"servers": [ENDPOINT], "port": 444},
    {"servers": [ENDPOINT | {"unknown": "secret-fixture"}]},
])
def test_flat_settings_reject_ambiguous_or_unmapped_data(settings):
    with pytest.raises(convert.Unsupported) as error:
        convert.xray_flat_outbound({"protocol": "socks", "settings": settings})
    assert "secret-fixture" not in str(error.value)


def test_flat_settings_reject_removed_vmess_and_trojan_fields():
    vmess = nested("vmess")
    vmess["settings"]["vnext"][0]["users"][0]["alterId"] = 1
    trojan = nested("trojan")
    trojan["settings"]["servers"][0]["flow"] = "fixture"
    with pytest.raises(convert.Unsupported, match="alterId"):
        convert.xray_flat_outbound(vmess)
    with pytest.raises(convert.Unsupported, match="flow"):
        convert.xray_flat_outbound(trojan)


def test_already_flat_and_unrelated_outbounds_are_preserved():
    for outbound in (
        {"protocol": "freedom", "settings": {"domainStrategy": "UseIPv4"}},
        {"protocol": "vless", "settings": ENDPOINT | ACCOUNTS["vless"]},
    ):
        assert convert.xray_flat_outbound(outbound) == outbound


def test_flat_settings_detection_follows_binary_replacement(tmp_path):
    path = tmp_path / "xray"
    path.write_bytes(b"fixture")
    assert not binary.requires_flat_settings(path)
    replacement = tmp_path / "candidate"
    replacement.write_bytes(b"fixture" + MARKER)
    replacement.replace(path)
    assert binary.requires_flat_settings(path)
    assert not binary.requires_flat_settings(tmp_path / "missing")


def test_assembly_uses_the_selected_binary_layout(tmp_path, monkeypatch):
    cfg = Config()
    paths = Paths(root=tmp_path)
    paths.ensure()
    (raw,), _, _ = parse_links_text(f"vless://{UUID}@203.0.113.10:443#Server", "fixture")
    inventory = engine.Inventory([raw_to_node(raw, "fixture")])
    old = tmp_path / "stable"
    new = tmp_path / "modern"
    old.write_bytes(b"fixture")
    new.write_bytes(MARKER)
    monkeypatch.setattr(engine, "containers_tun", lambda _cfg: False)
    observed = []

    def validate_config(config, path):
        settings = next(item["settings"] for item in config["outbounds"]
                        if item["protocol"] == "vless")
        observed.append((path, settings))
        return True, ""

    monkeypatch.setattr(engine.validate, "validate_config", validate_config)
    results = [
        engine.assemble(cfg, paths, inventory, mark=None, logger=logging.getLogger(__name__),
                        xray_bin=path, singbox_ok=False)
        for path in (old, new)
    ]
    assert observed[0][0] == old and observed[1][0] == new
    assert "vnext" in observed[0][1]
    assert "vnext" not in observed[1][1] and observed[1][1]["id"] == UUID
    assert [item.result.nodes[0].fingerprint for item in results] == [
        inventory.nodes[0].fingerprint, inventory.nodes[0].fingerprint,
    ]


def test_temporary_xray_probes_use_flat_settings_when_required(tmp_path, monkeypatch):
    cfg = Config()
    xray = tmp_path / "modern"
    xray.write_bytes(MARKER)
    outbound = nested("socks")
    variant = Variant(provider="fixture", backend="xray", protocol="socks", host="",
                      address="127.0.0.1", port=1080, transport="tcp", name="fixture",
                      country_hint="", outbound=outbound)
    monkeypatch.setattr(shadow.os, "geteuid", lambda: 1000)
    captured = []

    def spawn(argv, **_kwargs):
        config = json.loads(Path(argv[-1]).read_text())
        captured.append(config["outbounds"][0]["settings"])
        raise OSError("fixture stopped before launch")

    with pytest.raises(shadow.ShadowError, match="fixture stopped"):
        shadow.probe(
            outbound, cfg, xray, url="https://example.invalid", run_dir=tmp_path, spawn=spawn,
        )
    outcome = probe.check_xray(variant, cfg, xray, tmp_path, spawn=spawn)
    assert outcome.stage == "core_start"
    assert captured == [ENDPOINT | ACCOUNTS["socks"], ENDPOINT | ACCOUNTS["socks"]]
    assert outbound == nested("socks")


@pytest.mark.parametrize("kind", ["stable", "flat"])
def test_real_xray_outbound_layout(kind):
    asset = os.environ.get(f"XGW_LAYOUT_{kind.upper()}_XRAY")
    if not asset:
        pytest.skip(f"конкретный бинарник Xray для {kind} не задан")
    path = Path(asset)
    assert binary.requires_flat_settings(path) == (kind == "flat")
    old = [nested(protocol) for protocol in ACCOUNTS]
    new = [convert.xray_flat_outbound(item) for item in old]
    valid, detail = validate.validate_config({"outbounds": new if kind == "flat" else old}, path)
    assert valid is True, detail
    if kind == "flat":
        valid, detail = validate.validate_config({"outbounds": old}, path)
        assert valid is False and "removed" in detail.lower(), detail
