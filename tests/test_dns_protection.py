"""DNS policy, spoofed negative replies and separation of resolver paths, all offline."""

import json
import struct
from pathlib import Path

import links
import pytest

from xgw import config, diag, fetch, zapret2
from xgw.generator import builder, phone
from xgw.generator.diff import diff_configs
from xgw.model import raw_to_node
from xgw.net import nft
from xgw.parsers.common import parse_links_text
from xgw.paths import Paths, atomic_write_json
from xgw.watch import resolvers, status


@pytest.fixture(autouse=True)
def isolate_resolver_order(monkeypatch):
    monkeypatch.setattr(fetch, "_resolver_down", {})


def build(cfg, **kwargs):
    raws, _, _ = parse_links_text(links.VLESS_REALITY, "fixture")
    selection = builder.select_nodes([raw_to_node(raws[0], "fixture")], cfg)
    return builder.build(cfg, selection, hosts={}, **kwargs).config


def test_auto_encryption_is_in_memory_and_preserves_user_resolvers(tmp_path):
    path = tmp_path / "config.toml"
    text = """[dns]
proxy_servers = ["1.1.1.1", "8.8.8.8"]
direct_servers = ["8.8.8.8:53", "192.0.2.1:5353"]
bootstrap = ["udp://1.1.1.1:53", "udp://192.0.2.2"]
bootstrap_extra = ["udp://8.8.8.8", "udp://1.1.1.1:5353"]
"""
    path.write_text(text)
    cfg, _ = config.load(path)
    first, second = config.DEFAULT_PROXY_DNS
    assert cfg.dns.proxy_servers == [first, second]
    assert cfg.dns.direct_servers == [second, "192.0.2.1:5353"]
    assert cfg.dns.resolvers == [first, "udp://192.0.2.2", second, "udp://1.1.1.1:5353"]
    assert path.read_text() == text
    path.write_text(text + 'protection = "manual"\n')
    cfg, _ = config.load(path)
    assert cfg.dns.proxy_servers == ["1.1.1.1", "8.8.8.8"]
    assert cfg.dns.resolvers[0] == "udp://1.1.1.1:53"
    assert build(cfg, pool_all=True)["dns"]["servers"][-2:] == ["tcp://1.1.1.1", "tcp://8.8.8.8"]


@pytest.mark.parametrize("line", [
    'proxy_servers = []', 'direct_servers = []', 'bootstrap = []\nbootstrap_extra = []',
    'proxy_servers = ["https+local://1.1.1.1/dns-query"]', 'proxy_servers = ["localhost"]',
    'direct_servers = ["tcp://192.0.2.53"]', 'direct_servers = ["https://example.test/a"]',
    'proxy_servers = ["https://user:secret@192.0.2.1/dns-query"]',
    'proxy_servers = ["https://192.0.2.1:65536/dns-query"]',
    'proxy_servers = ["https://192.0.2.1:0/dns-query"]',
    'proxy_servers = ["https://192.0.2.1/dns-query?secret"]',
    'bootstrap = ["tls://example.test"]', 'bootstrap_extra = ["udp://192.0.2.53"]',
    'bootstrap_extra = ["tls://192.0.2.1/secret"]', 'bootstrap = ["https://[bad"]',
    'bootstrap = "tls://192.0.2.2"', '[capture]\nfail_mode = "open"',
    '[capture]\nhold = "direct"', '[network]\nlan_if = "lan0"\n[capture]\nlan = false',
])
def test_strict_refuses_unprotected_or_ambiguous_inputs(tmp_path, line):
    path = tmp_path / "config.toml"
    path.write_text('[dns]\nprotection = "strict"\n' + line + "\n")
    with pytest.raises(config.ConfigError) as error:
        config.load(path)
    assert "secret" not in str(error.value)


@pytest.mark.parametrize("value", ['"strcit"', "false", "1"])
def test_wrong_policy_never_silently_disables_protection(tmp_path, value):
    path = tmp_path / "config.toml"
    path.write_text(f"[dns]\nprotection = {value}\n")
    with pytest.raises(config.ConfigError, match=r"dns\.protection"):
        config.load(path)


@pytest.mark.parametrize("mode", ["off", "selective", "standalone"])
def test_encrypted_xray_dns_is_routed_by_role_even_with_shared_ip(mode):
    cfg = config.Config()
    cfg.dns.protection = "strict"
    cfg.zapret2.mode = mode
    cfg.dns.direct_servers = ["https://1.1.1.1/private"]
    cfg.routing.direct_ips = ["1.1.1.1/32"]
    generated = build(cfg)
    assert builder.protected_dns_capture(generated, cfg, ["tproxy-in"])
    if mode == "standalone":
        assert generated["dns"]["servers"] == cfg.dns.direct_servers
        assert generated["routing"]["rules"][-1]["outboundTag"] == zapret2.DIRECT
        return
    if mode == "selective":
        generated = zapret2.patch(generated, cfg, enabled=True)
    rules = generated["routing"]["rules"]
    proxy = {"type": "field", "inboundTag": [builder.DNS_PROXY], "balancerTag": "auto"}
    direct = {"type": "field", "inboundTag": [builder.DNS_DIRECT], "outboundTag": "direct"}
    by_ip = next(i for i, rule in enumerate(rules) if rule.get("ip") == ["1.1.1.1/32"])
    assert rules.index(proxy) < by_ip and rules.index(direct) < by_ip
    assert builder.protected_dns_capture(generated, cfg, ["tproxy-in"])
    if mode == "off":
        mobile = phone.build(generated)
        assert proxy in mobile["routing"]["rules"] and direct in mobile["routing"]["rules"]


def test_transport_change_requires_restart_and_old_generation_is_not_strict():
    cfg = config.Config()
    current = build(cfg)
    cfg.dns.proxy_servers = ["1.1.1.1", "8.8.8.8"]
    old = build(cfg)
    assert "секция dns" in diff_configs(old, current).restart_reasons
    cfg.dns.protection = "strict"
    with pytest.raises(builder.BuildError):
        build(cfg)
    assert not builder.protected_dns_capture(old, cfg, ["tproxy-in"])
    assert not builder.protected_dns_capture(current, cfg, ["tun-in"])
    current["routing"]["rules"].insert(0, {"type": "field", "outboundTag": "direct"})
    assert not builder.protected_dns_capture(current, cfg, ["tproxy-in"])


@pytest.mark.parametrize("servers", [None, [], ["localhost"], ["8.8.8.8"], [{}], [None]])
def test_applied_server_guard_never_accepts_implicit_or_open_dns(servers):
    assert not builder.encrypted_dns_servers({"dns": {"servers": servers}})


@pytest.mark.parametrize(("capture", "blocked"), [(True, False), (False, True), (False, False)])
def test_strict_lan_precedes_bypass_without_dnat(capture, blocked, monkeypatch):
    cfg = config.Config()
    cfg.network.lan_if = "lan0"
    cfg.network.bypass_hosts = ["192.168.50.20"]
    cfg.dns.protection = "strict"
    monkeypatch.setattr(nft, "singbox_user_uid", lambda: None)
    rules, _ = nft.build_rules(cfg, capture=capture, blocked=blocked, time_uids=())
    text = nft.render(rules)
    match = 'iifname "lan0" meta l4proto { tcp, udp } th dport 53 counter '
    assert rules.dns_direct == "" and "chain dns_direct" not in text and "dnat to" not in text
    assert match + "drop" in text
    if capture:
        assert text.index(match + "tproxy") < text.index(match + "drop") < text.index(
            "ip saddr @bypass4 return"
        )
        assert match + "drop" in nft.render_guard(rules)
    else:
        assert "chain dns_closed" in text


def reply(query, *, flags=0x8180, records=()):
    return (query[:2] + struct.pack(">HHHHH", flags, 1, len(records), 0, 0)
            + query[12:] + b"".join(records))


def rr(owner, kind, value):
    return owner + struct.pack(">HHIH", kind, 1, 60, len(value)) + value


def test_udp_ignores_negative_from_wrong_port_or_for_another_question(monkeypatch):
    query = fetch._dns_query("vpn.test")
    monkeypatch.setattr(fetch, "_dns_query", lambda _: query)
    peer = ("192.0.2.1", 53)
    negative = reply(query, flags=0x8183)
    answers = iter([
        (negative, (peer[0], 5353)),
        (negative.replace(b"vpn", b"cdn"), peer),
        (reply(query, records=[rr(b"\xc0\x0c", 1, bytes([192, 0, 2, 44]))]), peer),
    ])

    class Socket:
        def sendto(self, data, destination):
            assert (data, destination) == (query, peer)

        def recvfrom(self, size):
            return next(answers)

        def settimeout(self, timeout):
            assert timeout > 0

        def close(self):
            pass

    monkeypatch.setattr(fetch.marknet, "marked_udp", lambda _: Socket())
    assert fetch.plain_dns(peer[0], "vpn.test") == ["192.0.2.44"]


@pytest.mark.parametrize("case", [
    "id", "name", "qtype", "qclass", "tc", "qr", "opcode", "empty", "wrong_type", "redirect",
])
def test_doh_rejects_mismatched_negatives_before_classification(monkeypatch, case):
    query = fetch._dns_query("vpn.test")
    monkeypatch.setattr(fetch, "_dns_query", lambda _: query)
    payload = bytearray(reply(query, flags=0x8183))
    for label, offset, mask in (
        ("id", 1, 1), ("name", 13, 1), ("qtype", -3, 1), ("qclass", -1, 1),
        ("tc", 2, 2), ("qr", 2, 128), ("opcode", 2, 8),
    ):
        if case == label:
            payload[offset] ^= mask

    def request(url, **opts):
        assert not opts["follow_redirects"] and opts["max_body"] == 65535
        media = "text/html" if case == "wrong_type" else "application/dns-message"
        return fetch.FetchResult(302 if case == "redirect" else 200, {"content-type": media},
                                 b"" if case == "empty" else bytes(payload), url)

    monkeypatch.setattr(fetch, "fetch_url", request)
    with pytest.raises(fetch.ResolveError) as caught:
        fetch.doh_query(config.DEFAULT_PROXY_DNS[0], "vpn.test")
    assert not isinstance(caught.value, fetch.NoSuchDomain)


def test_alias_chain_accepts_only_the_requested_owner():
    query = fetch._dns_query("site.test")
    alias = b"\x03cdn\xc0\x11"
    cname = rr(b"\xc0\x0c", 5, alias)
    address = rr(alias, 1, bytes([192, 0, 2, 1]))
    other = rr(b"\x03bad\x00", 1, bytes([192, 0, 2, 2]))
    assert fetch._parse_a_answers(reply(query, records=[other, address, cname])) == ["192.0.2.1"]
    for records in ([other], [address], [cname, address[:-1]], [rr(b"\xc0\x0c", 5, b"\xc0\x0c")]):
        with pytest.raises(fetch.ResolveError):
            fetch._parse_a_answers(reply(query, records=records))


@pytest.mark.parametrize("empty", [False, True])
def test_udp_negative_cannot_quarantine_when_encrypted_source_is_unavailable(monkeypatch, empty):
    def negative(*args, **kwargs):
        if empty:
            return []
        raise fetch.NoSuchDomain("NXDOMAIN")

    def unavailable(*args, **kwargs):
        raise TimeoutError

    monkeypatch.setattr(fetch, "plain_dns", negative)
    monkeypatch.setattr(fetch, "dot_query", unavailable)
    entries = ["udp://192.0.2.1", "tls://192.0.2.2"]
    with pytest.raises(fetch.ResolveError) as caught:
        fetch.resolve_domain("vpn.test", entries, public_only=True)
    assert not isinstance(caught.value, fetch.NoSuchDomain)
    monkeypatch.setattr(fetch, "dot_query", lambda *a, **k: ["192.0.2.11"])
    assert fetch.resolve_domain("vpn.test", entries) == ["192.0.2.11"]
    monkeypatch.setattr(fetch, "dot_query", negative)
    with pytest.raises(fetch.NoSuchDomain):
        fetch.resolve_domain("vpn.test", entries)


def test_monitor_reports_disagreement_without_extra_queries_or_secrets(tmp_path, monkeypatch):
    cfg = config.Config()
    cfg.dns.bootstrap = ["udp://192.0.2.53", "https://192.0.2.1/secret"]
    cfg.dns.bootstrap_extra = []
    asked = []

    def resolve(name, entries, **kwargs):
        asked.append(entries[0])
        if entries[0].startswith("udp://"):
            raise fetch.NoSuchDomain("NXDOMAIN")
        return ["192.0.2.13"]

    monkeypatch.setattr(fetch, "resolve_domain", resolve)
    results = resolvers.check_all(cfg, mark=2)
    assert asked == cfg.dns.bootstrap
    assert resolvers.verdict(results) == "conflict"
    assert "NXDOMAIN" in resolvers.event_text(results)
    assert "secret" not in json.dumps(results) and "secret" not in resolvers.event_text(results)
    assert "расходятся" in " ".join(status.render_tspu({"resolvers": {"results": results}}))
    instance = diag.Diag(cfg, Paths(root=tmp_path), net=False)
    monkeypatch.setattr(instance, "_mark", lambda: 2)
    check, = instance._bootstrap()
    assert check.level == diag.WARN and "расходятся" in check.text
    assert not resolvers.conflict(results[:1]) and not resolvers.conflict(results[1:])
    assert not resolvers.conflict([{**row, "answer": "address"} for row in results])
    assert not resolvers.conflict([{"entry": row["entry"], "ok": True} for row in results])
    asked.clear()
    cfg.probe.url = "https://192.0.2.3/"
    cfg.subscriptions = [config.Subscription(url="https://private.test/secret")]
    results = resolvers.check_all(cfg, mark=2)
    assert asked == cfg.dns.bootstrap[1:] and resolvers.verdict(results) == "ok"


def test_offline_diag_checks_applied_config_and_masks_urls(tmp_path: Path):
    cfg = config.Config()
    cfg.dns.protection = "strict"
    paths = Paths(root=tmp_path)
    paths.ensure()
    instance = diag.Diag(cfg, paths, net=False)
    assert instance._dns_protection()[0].level == diag.WARN
    applied = build(cfg)
    atomic_write_json(paths.xray_config_file, applied)
    assert instance._dns_protection()[0].level == diag.OK
    applied["dns"]["servers"].append("http://192.0.2.2/secret")
    atomic_write_json(paths.xray_config_file, applied)
    check, = instance._dns_protection()
    assert check.level == diag.FAIL and "secret" not in check.text
