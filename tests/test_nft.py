"""Правила nftables: генерация текста и проверка `nft -c -f` (без root — пропуск)."""

import dataclasses
import ipaddress
import os
import shutil
import subprocess
import sys

import pytest
from fakenet import FakeKernel

from xgw.config import Config, Network
from xgw.net import nft
from xgw.net.cmd import CommandError


@pytest.fixture(autouse=True)
def _without_system_singbox_user(monkeypatch):
    """Default to the no-account rules regardless of the test host's user database."""
    monkeypatch.setattr(nft, "singbox_user_uid", lambda: None)


def _cfg(**network) -> Config:
    cfg = Config()
    cfg.network.lan_if = "lan0"
    for key, value in network.items():
        setattr(cfg.network, key, value)
    return cfg


def _render(cfg: Config, capture: bool = True, uids=()) -> str:
    rules, _warnings = nft.build_rules(cfg, capture=capture, time_uids=uids)
    return nft.render(rules)


def _chain(text: str, name: str) -> list[str]:
    """Правила цепочки без заголовка."""
    lines = text.split(f"chain {name} {{")[1].split("}\n")[0].strip().splitlines()
    return [line.strip() for line in lines[1:]]


@pytest.mark.parametrize(("rules", "expected"), [
    (["meta skuid 27123 return", "meta l4proto tcp meta mark set 0x1"], True),
    (["meta skuid 27123 return", "meta l4proto tcp meta mark set 1"], True),
    (["meta l4proto tcp meta mark set 1", "meta skuid 27123 return"], False),
    (["meta skuid 27123 udp dport 123 return", "meta mark set 1"], False),
    (["meta skuid 0 return", "meta mark set 1"], False),
    ([], False),
])
def test_singbox_output_rule_matches_the_exact_uid_before_the_capture_mark(rules, expected):
    header = "type route hook output priority mangle; policy accept;"
    text = "\n".join(["table ip xgw {", "chain output {", header, *rules, "}", "}"])

    def runner(argv, *, timeout):
        assert argv == ["nft", "-n", "list", "chain", "ip", "xgw", "output"]
        assert timeout == 5
        return text

    assert nft.singbox_output_exempt(runner, 27123, 1) is expected


def test_singbox_output_rule_unreadable_is_unknown():
    def unavailable(*_args, **_kwargs):
        raise CommandError("Operation not permitted")

    assert nft.singbox_output_exempt(unavailable, 27123, 1) is None
    assert nft.singbox_output_exempt(lambda *_args, **_kw: "", 27123, 1) is None


def test_gateway_with_lan_and_local_capture():
    text = _render(_cfg())
    # Таблица заменяется атомарно и только своя: никакого flush ruleset.
    assert text.startswith("table ip xgw\ndelete table ip xgw\ntable ip xgw {\n")
    assert "flush" not in text
    for chain in ("prerouting", "output", "loopback_guard", "dns_direct", "forward", "postrouting",
                  "containers"):
        assert f"chain {chain} {{" in text

    prerouting = _chain(text, "prerouting")
    assert "hook prerouting priority mangle" in text
    assert prerouting == [
        'iifname "docker0" goto containers',  # контейнеры Docker — своя цепочка
        'iifname "br-*" goto containers',
        'iifname != { "lan0", "lo" } return',  # входящие из интернета в Xray не попадают
        "meta l4proto != { tcp, udp } return",
        'iifname "lo" meta mark != 0x1 return',
        "ip saddr @bypass4 return",
        "fib daddr type local th dport != 53 return",
        "ip daddr @reserved4 th dport != 53 return",
        # QUIC устройств — не в Xray: его отбивает forward.
        "udp dport 443 ip daddr != @reserved4 return",
        "meta l4proto { tcp, udp } counter tproxy to 127.0.0.1:12345 meta mark set 0x1 accept",
    ]

    output = _chain(text, "output")
    assert output[0] == "meta mark 0x2 return"  # сокеты Xray и прямые запросы XGW
    assert output[1] == "ct direction reply return"  # ответы на входящие (SSH на шлюз)
    assert "udp sport 68 return" in output  # DHCP-клиент WAN
    assert output[-1] == "meta l4proto { tcp, udp } counter meta mark set 0x1"
    assert output.index("ip daddr @reserved4 th dport != 53 return") < len(output) - 1

    forward = _chain(text, "forward")
    assert "policy drop" in text.split("chain forward {")[1].splitlines()[1]
    assert forward[0] == (  # QUIC устройств — сразу ICMP «порт недоступен»
        'iifname "lan0" udp dport 443 ip daddr != @reserved4 ip saddr != @bypass4 '
        "counter reject with icmp type port-unreachable"
    )
    # MSS контейнеров в TUN — раньше «чужого форвардинга», иначе их SYN туда не дойдёт.
    assert forward[1] == 'oifname "xgwtun0" tcp flags syn tcp option maxseg size set rt mtu'
    assert forward[2] == 'iifname != "lan0" oifname != "lan0" accept'  # чужой форвардинг
    assert "tcp flags syn tcp option maxseg size set rt mtu" in forward
    assert ('iifname "lan0" oifname != "lan0" ip saddr @bypass4 counter '
            'ct mark set ct mark or 0x20000000 accept') in forward
    assert 'iifname "lan0" oifname != "lan0" meta l4proto icmp counter accept' in forward
    assert 'iifname "lan0" oifname != "lan0" counter accept' not in forward  # fail-closed
    assert _chain(text, "postrouting") == ['iifname "lan0" oifname != "lan0" counter masquerade']
    dns_direct = _chain(text, "dns_direct")[0]  # DNS устройств в обход VPN — на прямой резолвер
    assert "ip saddr @bypass4 meta l4proto { tcp, udp } th dport 53" in dns_direct
    assert dns_direct.endswith("dnat to 77.88.8.8")


def test_containers_go_through_xray_but_their_published_ports_answer_directly():
    """F4 отчёта 14.10: контейнер Docker выходил в интернет с адресом провайдера, пока
    сама машина шла через VPN. Его трафик — транзит с мостов docker0 и br-*: теперь у него
    своя цепочка, которая ставит метку mark_containers (по ней маршрут ведёт в TUN — с
    TPROXY мосты Docker не дружат). Ответы опубликованных портов (docker run -p 8080:80) —
    это ct direction reply, они в Xray не попадают; частные сети и сама машина — тоже мимо,
    а DNS (порт 53) к частным резолверам перехватывается, как у устройств LAN."""
    text = _render(_cfg())
    assert text.index("chain containers {") < text.index("chain prerouting {")
    body = text.split("chain containers {")[1].split("}\n")[0].strip().splitlines()
    assert [line.strip() for line in body] == [
        "meta l4proto != { tcp, udp } return",
        "ct direction reply return",
        "fib daddr type local return",
        "ip daddr @reserved4 th dport != 53 return",
        "meta l4proto { tcp, udp } counter meta mark set 0x3",
    ]
    # Обычная цепочка, без hook: в неё только переходят из prerouting.
    assert "hook" not in text.split("chain containers {")[1].split("chain prerouting")[0]
    # Выключено в конфиге либо перехват снят — ни цепочки, ни переходов в неё.
    cfg = _cfg()
    cfg.capture.containers = False
    assert "containers" not in _render(cfg)
    assert "containers" not in _render(_cfg(), capture=False)
    off = Config()
    off.capture.lan = off.capture.local = False
    assert nft.build_rules(off, capture=True, time_uids=())[0].containers == ()


def test_loopback_guard_refuses_marked_packets_to_loopback():
    """Сокеты direct в Xray помечены mark_bypass; имя из direct_domains, указывающее
    на 127.0.0.1, не должно привести их к службам самого шлюза (ASSUMPTIONS, п. 119)."""
    text = _render(_cfg())
    assert "hook output priority filter" in text.split("chain loopback_guard {")[1].splitlines()[1]
    assert _chain(text, "loopback_guard") == [
        "meta mark 0x2 ip daddr 127.0.0.0/8 counter reject",
        # QUIC самой машины (0.1.18): только помеченное для Xray, не сокеты Xray.
        "meta mark 0x1 udp dport 443 ip daddr != @reserved4 counter reject with icmp type "
        "port-unreachable",
    ]
    cfg = _cfg()
    cfg.capture.mark_bypass = 255
    cfg.network.block_quic = False
    assert _chain(_render(cfg), "loopback_guard") == [
        "meta mark 0xff ip daddr 127.0.0.0/8 counter reject"
    ]
    # Нужна при любом перехвате: и когда Xray обслуживает только LAN, и только машину.
    lan_only = _cfg()
    lan_only.capture.local = False
    assert "chain loopback_guard {" in _render(lan_only)
    assert "chain loopback_guard {" in _render(Config())
    # Перехват снят — Xray трафик устройств не обслуживает, цепочка не нужна.
    assert "loopback_guard" not in _render(_cfg(), capture=False)


def test_reserved_set_has_ranges_from_xray_guide_and_excludes():
    cfg = _cfg()
    cfg.capture.exclude_cidrs = ["203.0.113.0/24", "10.1.0.0/16", "мусор"]
    rules, warnings = nft.build_rules(cfg, capture=True, time_uids=())
    assert rules.reserved == (
        "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8", "169.254.0.0/16", "172.16.0.0/12",
        "192.0.0.0/24", "192.168.0.0/16", "203.0.113.0/24",
        "224.0.0.0/3",  # 224/4, 240/4 и 255.255.255.255 — одним диапазоном, без пересечений
    )
    assert any("exclude_cidrs" in warning and "мусор" in warning for warning in warnings)
    assert "elements = { 10.0.0.0/8, 100.64.0.0/10," in nft.render(rules)


def test_bypass_hosts_mac_goes_through_static_lease():
    cfg = _cfg(
        static_leases=["AA-BB-CC-DD-EE-FF,192.168.50.20,tv"],
        bypass_hosts=["aa:bb:cc:dd:ee:ff", "192.168.50.30", "11:22:33:44:55:66", "не адрес"],
    )
    rules, warnings = nft.build_rules(cfg, capture=True, time_uids=())
    assert rules.bypass == ("192.168.50.20", "192.168.50.30")
    assert any("11:22:33:44:55:66" in warning and "аренды" in warning for warning in warnings)
    assert any("не адрес" in warning for warning in warnings)
    assert "elements = { 192.168.50.20, 192.168.50.30 }" in nft.render(rules)


def test_only_this_machine():
    """lan_if пуст: ни форвардинга, ни правил для LAN — только output и lo."""
    cfg = Config()
    text = _render(cfg)
    assert _chain(text, "prerouting")[2] == 'iifname != "lo" return'
    assert "chain output {" in text
    for absent in ("bypass4", "chain forward", "chain postrouting", "chain dns_direct", "lan"):
        assert absent not in text
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
    text6 = nft.render6(rules)  # IPv6 машины закрыт (v6_guard), форвардинга IPv6 нет
    assert "chain v6_guard {" in text6 and "chain forward" not in text6


def test_lan_without_local_capture():
    cfg = _cfg()
    cfg.capture.local = False
    text = _render(cfg)
    assert "chain output {" not in text
    prerouting = _chain(text, "prerouting")
    assert prerouting[2] == 'iifname != "lan0" return'
    assert not any('"lo"' in rule for rule in prerouting)


def test_capture_removed_leaves_plain_router():
    """xgw disable и fail_mode = open: перехвата нет, сеть ходит напрямую."""
    text = _render(_cfg(), capture=False)
    assert "chain prerouting {" not in text and "chain output {" not in text
    assert "tproxy" not in text
    assert 'iifname "lan0" oifname != "lan0" counter accept' in _chain(text, "forward")
    assert "masquerade" in text
    # DNS-запросы к шлюзу теперь не обслуживает никто — все уходят на прямой резолвер.
    assert _chain(text, "dns_direct") == [
        'iifname "lan0" meta l4proto { tcp, udp } th dport 53 fib daddr type local '
        "counter dnat to 77.88.8.8"
    ]


def test_nothing_to_load_without_lan_and_capture():
    cfg = Config()
    cfg.capture.local = False  # режим none: перехватывать нечего
    rules, _ = nft.build_rules(cfg, capture=False, time_uids=())
    assert rules.empty and nft.render(rules) == "" and nft.render6(rules) == ""
    # Перехват машины снят (xgw disable): IPv4 напрямую, а IPv6 (network.ipv6 = off) закрыт.
    off, _ = nft.build_rules(Config(), capture=False, time_uids=())
    assert off.empty and nft.render(off) == "" and "chain v6_guard {" in nft.render6(off)
    kernel = FakeKernel()
    kernel.tables[("ip", "xgw")] = "table ip xgw {\n}\n"
    assert nft.apply(rules, kernel) == []
    assert kernel.tables == {}  # прежняя таблица убрана


def test_explicit_wan_marks_time_service_and_dns_port():
    cfg = _cfg(wan_if="wan0")
    cfg.capture.mark_proxy, cfg.capture.mark_bypass, cfg.capture.tproxy_port = 17, 255, 7893
    cfg.dns.direct_servers = ["resolver.example.com", "203.0.113.53:5353"]
    text = _render(cfg, uids=(988,))
    assert 'iifname "lan0" oifname "wan0" counter masquerade' in text
    assert "tproxy to 127.0.0.1:7893 meta mark set 0x11 accept" in text
    output = _chain(text, "output")
    assert output[0] == "meta mark 0xff return"
    # Служба времени — мимо перехвата: без точного времени не поднимется Reality.
    assert "meta skuid 988 udp dport 123 return" in output
    assert "meta skuid 988 tcp dport 4460 return" in output
    assert "dnat to 203.0.113.53:5353" in text  # первый direct_server, записанный адресом


def test_bad_interface_name_never_reaches_rules():
    cfg = _cfg(lan_if='lan0" accept; #', wan_if="wan 0")
    rules, warnings = nft.build_rules(cfg, capture=True, time_uids=())
    assert rules.lan_if == "" and rules.wan_if == ""
    assert sum("недопустимое имя интерфейса" in warning for warning in warnings) == 2
    assert "accept; #" not in nft.render(rules)


def test_missing_direct_dns_is_reported():
    cfg = _cfg()
    cfg.dns.direct_servers = []
    rules, warnings = nft.build_rules(cfg, capture=True, time_uids=())
    assert rules.dns_direct == "" and "chain dns_direct" not in nft.render(rules)
    assert any("direct_servers" in warning for warning in warnings)


def test_ip6_table_blocks_forwarding_through_lan():
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    text = nft.render6(rules)
    assert text.startswith("table ip6 xgw6\ndelete table ip6 xgw6\ntable ip6 xgw6 {\n")
    assert 'iifname "lan0" drop' in text and 'oifname "lan0" drop' in text


def _proxy6(**network):
    return _cfg(ipv6="proxy", **network)


def test_ip6_table_without_proxy_has_only_the_forward_block():
    text = nft.render6(nft.build_rules(_cfg(), capture=True, time_uids=())[0])
    assert "chain prerouting" not in text and "chain output" not in text
    assert "reserved6" not in text and "tproxy" not in text


def test_ip6_table_captures_the_machine_when_ipv6_is_proxied():
    rules, warnings = nft.build_rules(_proxy6(), capture=True, time_uids=(100,))
    assert warnings == [] and rules.capture6
    text = nft.render6(rules)
    assert text.startswith("table ip6 xgw6\ndelete table ip6 xgw6\ntable ip6 xgw6 {\n")
    assert "flush" not in text
    assert _chain(text, "prerouting") == [
        'iifname != "lo" return',  # только своя машина: LAN IPv6 не получает
        "meta l4proto != { tcp, udp } return",
        "meta mark != 0x1 return",
        "fib daddr type local th dport != 53 return",
        "ip6 daddr @reserved6 th dport != 53 return",
        "meta l4proto { tcp, udp } counter tproxy ip6 to [::1]:12345 meta mark set 0x1 accept",
    ]
    output = _chain(text, "output")
    assert output[:3] == [
        "meta mark 0x2 return", "ct direction reply return", "meta l4proto != { tcp, udp } return",
    ]
    assert "udp sport 546 return" in output  # DHCPv6-клиент
    assert "meta skuid 100 udp dport 123 return" in output  # служба времени мимо перехвата
    assert output[-1] == "meta l4proto { tcp, udp } counter meta mark set 0x1"
    # Прямой запрос Xray не должен попасть на службы шлюза через ::1 (как в ip xgw); QUIC машины
    # по IPv6 отбивается так же, как по IPv4.
    assert _chain(text, "loopback_guard") == [
        "meta mark 0x2 ip6 daddr ::1 counter reject",
        "meta mark 0x1 udp dport 443 ip6 daddr != @reserved6 counter reject with icmpv6 type "
        "port-unreachable",
    ]
    # Запрет форвардинга IPv6 из LAN остаётся: устройства IPv6 не получают.
    assert _chain(text, "forward") == ['iifname "lan0" drop', 'oifname "lan0" drop']
    assert "elements = { ::/127, fc00::/7, fe80::/10, ff00::/8 }" in text


def test_ip6_capture_follows_the_capture_mode_and_local_flag():
    rules, _ = nft.build_rules(_proxy6(), capture=False, time_uids=())
    assert not rules.capture6 and "tproxy" not in nft.render6(rules)  # xgw disable
    cfg = _proxy6()
    cfg.capture.local = False
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
    assert not rules.capture6  # устройствам IPv6 не выдаётся — перехватывать нечего
    # Без LAN таблица нужна только для IPv6 самой машины: при «off» — закрыть его.
    rules, _ = nft.build_rules(Config(), capture=True, time_uids=())
    text6 = nft.render6(rules)
    assert "chain v6_guard {" in text6 and "chain prerouting" not in text6
    only = Config()
    only.network.ipv6 = "proxy"
    rules, _ = nft.build_rules(only, capture=True, time_uids=())
    text = nft.render6(rules)
    assert "chain prerouting" in text and "chain forward" not in text


def test_unknown_ipv6_value_is_off():
    rules, _ = nft.build_rules(_cfg(ipv6="auto"), capture=True, time_uids=())
    assert not rules.capture6


def test_exclude_cidrs_may_name_ipv6_networks_only_when_ipv6_is_proxied():
    cfg = _proxy6()
    cfg.capture.exclude_cidrs = ["2001:db8:77::/48", "203.0.113.0/24", "мусор"]
    rules, warnings = nft.build_rules(cfg, capture=True, time_uids=())
    assert "2001:db8:77::/48" in rules.reserved6 and "203.0.113.0/24" in rules.reserved
    assert any("мусор" in warning for warning in warnings)
    cfg = _cfg()
    cfg.capture.exclude_cidrs = ["2001:db8:77::/48"]
    rules, warnings = nft.build_rules(cfg, capture=True, time_uids=())
    assert "2001:db8:77::/48" not in rules.reserved6
    assert any("IPv6" in warning and "2001:db8:77::/48" in warning for warning in warnings)


def test_apply_fails_when_proxied_ipv6_rules_cannot_be_loaded():
    """Без таблицы IPv6 машины ушёл бы мимо перехвата: это ошибка, а не предупреждение."""
    kernel = FakeKernel()
    kernel.refuse_ip6 = True
    rules, _ = nft.build_rules(_proxy6(), capture=True, time_uids=())
    with pytest.raises(CommandError):
        nft.apply(rules, kernel)
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    # IPv6 в ядре нет: Capture.rules снимает v6_guard (закрывать нечего).
    rules = dataclasses.replace(rules, v6_guard=False)
    assert len(nft.apply(rules, kernel)) == 1  # без proxy — только предупреждение


def _tun(**network):
    cfg = _cfg(**network)
    cfg.capture.method = "tun"
    return cfg


def test_tun_leaves_tproxy_for_lan_only_and_keeps_the_marking_chain(monkeypatch):
    uid = 27123
    monkeypatch.setattr(nft, "singbox_user_uid", lambda: uid)
    rules, warnings = nft.build_rules(_tun(), capture=True, time_uids=())
    assert warnings == [] and rules.tun and rules.tun_name == "xgwtun0"
    assert rules.singbox_uid == uid
    text = nft.render(rules)
    # Сеть LAN — по-прежнему TPROXY, но на lo он больше не нужен.
    assert _chain(text, "prerouting") == [
        'iifname "docker0" goto containers',  # контейнеры Docker — своя цепочка
        'iifname "br-*" goto containers',
        'iifname != "lan0" return',
        "meta l4proto != { tcp, udp } return",
        "ip saddr @bypass4 return",
        "fib daddr type local th dport != 53 return",
        "ip daddr @reserved4 th dport != 53 return",
        "udp dport 443 ip daddr != @reserved4 return",
        "meta l4proto { tcp, udp } counter tproxy to 127.0.0.1:12345 meta mark set 0x1 accept",
    ]
    tproxy = _chain(_render(_cfg()), "output")
    tun = _chain(text, "output")
    # TUN adds FIN tracking and late ACK handling around the shared UID bypass.
    uid_rule = tproxy.index(f"meta skuid {uid} return")
    arm, bypass, tail = tun[uid_rule:uid_rule + 3]
    assert arm.startswith(f"meta skuid {uid} ") and f"update @{nft.SINGBOX_CLOSE_SET} " in arm
    assert bypass == tproxy[uid_rule]
    assert tail.endswith(f"@{nft.SINGBOX_CLOSE_SET} jump {nft.SINGBOX_ACK_CHAIN}")
    assert [*tun[:uid_rule], bypass, *tun[uid_rule + 3:]] == tproxy
    assert "loopback_guard" in text


def test_tun_without_lan_has_no_tproxy_chain_at_all():
    cfg = Config()
    cfg.capture.method = "tun"
    cfg.capture.containers = False
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
    text = nft.render(rules)
    assert "chain prerouting" not in text and "tproxy" not in text
    assert "chain output" in text and "chain loopback_guard" in text
    assert not rules.prerouting
    # С контейнерами TPROXY нужен только им: в prerouting — одни переходы в их цепочку.
    cfg.capture.containers = True
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
    text = nft.render(rules)
    assert rules.prerouting and _chain(text, "prerouting") == [
        'iifname "docker0" goto containers', 'iifname "br-*" goto containers',
    ]
    assert "mark set 0x3" in text.split("chain containers {")[1].split("chain prerouting")[0]
    assert "tproxy" not in text
    cfg.network.ipv6 = "proxy"
    text6 = nft.render6(nft.build_rules(cfg, capture=True, time_uids=())[0])
    assert "chain prerouting" not in text6 and "tproxy" not in text6
    assert "chain output" in text6 and "chain loopback_guard" in text6


def test_tun_is_ignored_without_local_capture_or_while_capture_is_off():
    cfg = _tun()
    cfg.capture.local = False
    assert not nft.build_rules(cfg, capture=True, time_uids=())[0].tun
    assert not nft.build_rules(_tun(), capture=False, time_uids=())[0].tun
    assert not nft.build_rules(_cfg(), capture=True, time_uids=())[0].tun
    cfg = _cfg()
    cfg.capture.method = "что-то"  # непонятное слово — tproxy, а не tun
    assert not nft.build_rules(cfg, capture=True, time_uids=())[0].tun


def test_apply_is_one_transaction_and_tolerates_missing_ipv6():
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    kernel = FakeKernel()
    assert nft.apply(rules, kernel) == []
    # Обе таблицы — одной транзакцией: между ними правила семей не расходятся. Отдельной
    # проверки `nft -c` нет: ядро проверяет транзакцию само (третий аудит 0.2.0).
    assert [call[1:] for call in kernel.calls] == [("-f", "-")]
    assert nft.loaded_chains(kernel) == {
        "prerouting", "containers", "output", "loopback_guard", "dns_direct", "forward",
        "postrouting",
    }

    class NoIpv6(FakeKernel):
        def _nft(self, argv, text):
            if "table ip6 " in text:
                raise CommandError("nft: Operation not supported")
            return super()._nft(argv, text)

    no_ipv6 = NoIpv6()
    warnings = nft.apply(dataclasses.replace(rules, v6_guard=False), no_ipv6)
    assert len(warnings) == 1 and "ip6 xgw6" in warnings[0]
    assert "tproxy" in no_ipv6.table  # IPv4 загружен отдельно, без таблицы IPv6

    class BadIpv4(FakeKernel):
        def _nft(self, argv, text):
            if "table ip xgw {" in text:
                raise CommandError("nft: Error: syntax error")
            return super()._nft(argv, text)

    broken = BadIpv4()
    with pytest.raises(CommandError, match="syntax error"):
        nft.apply(dataclasses.replace(rules, v6_guard=False), broken)
    assert "tproxy" not in broken.table  # ошибка в IPv4 — ничего не загружено


def _blocked(cfg: Config, uids=()) -> nft.Rules:
    rules, _warnings = nft.build_rules(cfg, capture=False, blocked=True, time_uids=uids)
    return rules


def test_blocked_mode_lets_only_xray_and_service_traffic_out():
    """Нет нужного inbound'а в Xray, hold = "block": мимо VPN не уходит ничего, кроме
    сокетов Xray (метка 2), служебного (DHCP, время) и связи с самим шлюзом и LAN."""
    rules = _blocked(_cfg(), uids=(104,))
    text = nft.render(rules)
    assert text.startswith("table ip xgw\ndelete table ip xgw\ntable ip xgw {\n")
    for chain in ("prerouting", "output", "loopback_guard", "containers"):
        assert f"chain {chain} {{" not in text  # перехвата нет — и TPROXY тоже
    assert "tproxy" not in text and "meta mark set" not in text
    assert _chain(text, "block_output") == [
        "meta mark 0x2 ip daddr 127.0.0.0/8 counter reject",
        'oifname "lo" accept',
        "meta mark 0x2 accept",
        "ct direction reply accept",
        "fib daddr type local accept",
        "ip daddr @reserved4 meta l4proto != { tcp, udp } accept",
        "ip daddr @reserved4 th dport != 53 accept",
        "udp sport 68 udp dport 67 accept",
        "meta skuid 104 udp dport 123 accept",
        "meta skuid 104 tcp dport 4460 accept",
        "meta l4proto tcp counter reject with tcp reset",
        "counter reject with icmp type admin-prohibited",
    ]
    forward = _chain(text, "forward")
    assert "type filter hook forward priority filter; policy drop;" in text
    assert forward[-1] == 'iifname "lan0" counter reject with icmp type admin-prohibited'
    assert ('iifname "lan0" oifname != "lan0" ip saddr @bypass4 counter '
            'ct mark set ct mark or 0x20000000 accept') in forward
    assert forward[-2] == 'iifname "lan0" meta l4proto tcp counter reject with tcp reset'
    assert "masquerade" in _chain(text, "postrouting")[-1]  # обход VPN по-прежнему работает


def test_blocked_keeps_established_only_for_bypass_devices():
    """Сессии, открытые в режиме «снят», в blocked не доживают по записи conntrack."""
    forward = _chain(nft.render(_blocked(_cfg())), "forward")
    assert "ct state established,related accept" not in forward
    assert ('iifname "lan0" ip saddr @bypass4 ct state established,related '
            'ct mark set ct mark or 0x20000000 accept') in forward
    assert 'oifname "lan0" ip daddr @bypass4 ct state established,related accept' in forward


def test_blocked_rejects_containers_except_bypass_subnets():
    """Без цепочки containers мосты Docker прошли бы правилом «чужой форвардинг»."""
    text = nft.render(_blocked(_cfg()))
    forward = _chain(text, "forward")
    rejects = [rule for rule in forward if "reject" in rule and (
        rule.startswith('iifname "docker0"') or rule.startswith('iifname "br-*"'))]
    assert len(rejects) == 2
    for rule in rejects:
        assert 'oifname != "docker0" oifname != "br-*"' in rule  # между мостами — можно
        assert "ct direction original" in rule  # ответы опубликованных портов идут
        assert "ip daddr != @reserved4" in rule and "ip saddr != @bypass_containers" in rule
        assert rule.endswith("counter reject with icmp type admin-prohibited")
    # Отказ — раньше, чем «чужой форвардинг» успел бы их пропустить.
    assert forward.index(rejects[-1]) < forward.index('iifname != "lan0" oifname != "lan0" accept')
    assert "set bypass_containers {" in text
    cfg = _cfg()
    cfg.capture.containers = False  # контейнеры и в режиме on идут напрямую — не трогаем
    assert 'iifname "docker0"' not in nft.render(_blocked(cfg))


def test_blocked_without_lan_closes_the_machine_only():
    rules = _blocked(Config())
    assert not rules.empty
    text = nft.render(rules)
    assert "chain block_output {" in text and "chain forward {" in text  # контейнеры
    assert "lan0" not in text and "chain postrouting {" not in text


def test_v6_guard_with_ipv6_off_regardless_of_networkmanager():
    """network.ipv6 = off: IPv6 машины держит фаервол, а не только настройка NetworkManager
    (её нет, если WAN не под NetworkManager)."""
    for capture in (True, False):  # и при включённом перехвате, и при снятом
        rules, _ = nft.build_rules(_cfg(), capture=capture, time_uids=())
        assert rules.v6_guard
        guard = _chain(nft.render6(rules), "v6_guard")
        assert guard[-2:] == ["meta l4proto tcp counter reject with tcp reset",
                              "counter reject with icmpv6 type admin-prohibited"]
    only_machine, _ = nft.build_rules(Config(), capture=True, time_uids=())
    assert "chain v6_guard {" in nft.render6(only_machine)  # таблица нужна и без LAN
    rules, _ = nft.build_rules(_proxy6(), capture=True, time_uids=())
    assert not rules.v6_guard and "v6_guard" not in nft.render6(rules)  # IPv6 через Xray
    rules, _ = nft.build_rules(_proxy6(), capture=False, blocked=True, time_uids=())
    assert rules.v6_guard  # proxy, но перехват невозможен — IPv6 закрыт
    lan_only = _cfg()
    lan_only.capture.local = False  # машина не перехватывается — её IPv6 не наше дело
    assert not nft.build_rules(lan_only, capture=True, time_uids=())[0].v6_guard


def test_v6_guard_lets_xray_sockets_out():
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    guard = _chain(nft.render6(rules), "v6_guard")
    assert guard[:3] == ["meta mark 0x2 ip6 daddr ::1 counter reject",
                         'oifname "lo" accept', "meta mark 0x2 accept"]
    assert "ip6 daddr { fe80::/10, ff00::/8 } accept" in guard
    assert "ct direction reply accept" in guard


def test_v6_guard_keeps_kernel_icmpv6():
    """ND и ошибки ICMPv6 шлёт само ядро: без метки и бывает на глобальный адрес."""
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    guard = _chain(nft.render6(rules), "v6_guard")
    icmp = [rule for rule in guard if rule.startswith("icmpv6 type")]
    assert len(icmp) == 1 and icmp[0].endswith(" accept")
    for kind in ("packet-too-big", "destination-unreachable", "nd-neighbor-solicit",
                 "nd-neighbor-advert", "nd-router-advert"):
        assert kind in icmp[0]
    assert guard.index(icmp[0]) < guard.index("meta l4proto tcp counter reject with tcp reset")


def test_both_families_load_in_one_transaction():
    rules = _blocked(_cfg())
    kernel = FakeKernel()
    assert nft.apply(rules, kernel) == []
    assert len(kernel.commands("nft", "-f", "-")) == 1
    assert "block_output" in kernel.table and "v6_guard" in kernel.table6
    assert kernel.loads[0].index("table ip xgw") < kernel.loads[0].index("table ip6 xgw6")


def test_v6_guard_that_cannot_be_loaded_is_an_error():
    """Без v6_guard IPv6 машины ушёл бы мимо VPN: ошибка, а не предупреждение."""
    kernel = FakeKernel()
    kernel.refuse_ip6 = True
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    with pytest.raises(CommandError):
        nft.apply(rules, kernel)
    assert kernel.tables == {}  # и таблица IPv4 не загружена: транзакция одна


def test_rejected_rules_are_not_loaded():
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    kernel = FakeKernel()
    kernel.refuse = "nft -f"
    with pytest.raises(CommandError):
        nft.apply(rules, kernel)
    assert kernel.tables == {}


def test_loaded_chains_distinguishes_absent_from_unknown():
    kernel = FakeKernel()
    assert nft.loaded_chains(kernel) == set()  # таблицы нет
    kernel.forbidden = True
    assert nft.loaded_chains(kernel) is None  # без root узнать нельзя


# --- настоящий nft: проверка синтаксиса без загрузки ---------------------------

_NFT = shutil.which("nft")
_ROOT = sys.platform.startswith("linux") and hasattr(os, "geteuid") and os.geteuid() == 0


def _variants():
    full = _cfg(
        wan_if="wan0",
        static_leases=["aa:bb:cc:dd:ee:ff,192.168.50.20,tv"],
        bypass_hosts=["aa:bb:cc:dd:ee:ff", "192.168.50.64/28"],
    )
    full.capture.exclude_cidrs = ["203.0.113.0/24"]
    full.dns.direct_servers = ["203.0.113.53:5353"]
    lan_only = _cfg()
    lan_only.capture.local = False
    ipv6 = _proxy6(wan_if="wan0")
    ipv6.capture.exclude_cidrs = ["2001:db8:77::/48"]
    tun = _tun(wan_if="wan0")
    tun_only = Config(network=Network(ipv6="proxy"))
    tun_only.capture.method = "tun"
    strict = _cfg(bypass_hosts=["192.168.50.20"])
    strict.dns.protection = "strict"
    return {
        "DNS strict": (strict, True),
        "DNS strict без перехвата": (strict, False),
        "TUN": (tun, True),
        "TUN без LAN, с IPv6": (tun_only, True),
        "IPv6 машины": (ipv6, True),
        "IPv6 без LAN": (Config(network=Network(ipv6="proxy")), True),
        "шлюз": (_cfg(), True),
        "всё сразу": (full, True),
        "только эта машина": (Config(), True),
        "LAN без своей машины": (lan_only, True),
        "перехват снят": (_cfg(), False),
    }


@pytest.mark.skipif(not (_NFT and _ROOT), reason="нужны nft и root")
@pytest.mark.parametrize("name", list(_variants()))
def test_real_nft_accepts_rules(name):
    cfg, capture = _variants()[name]
    rules, _ = nft.build_rules(cfg, capture=capture, time_uids=(0,))
    for text in (nft.render(rules), nft.render6(rules), nft.render_guard(rules)):
        if not text:
            continue
        done = subprocess.run(
            ["nft", "-c", "-f", "-"], input=text, capture_output=True, text=True, timeout=30
        )
        assert done.returncode == 0, f"{done.stderr}\n{text}"


def _blocked_variants():
    full = _cfg(wan_if="wan0", bypass_hosts=["192.168.50.64/28"])
    strict = _cfg()
    strict.dns.protection = "strict"
    lan_only = _cfg()
    lan_only.capture.local = False
    return {
        "blocked: шлюз": _cfg(),
        "blocked: DNS strict": strict,
        "blocked: всё сразу": full,
        "blocked: только эта машина": Config(),
        "blocked: LAN без своей машины": lan_only,
        "blocked: IPv6 машины": _proxy6(),
    }


@pytest.mark.skipif(not (_NFT and _ROOT), reason="нужны nft и root")
@pytest.mark.parametrize("name", list(_blocked_variants()))
def test_real_nft_accepts_blocked_rules_in_one_transaction(name):
    rules = _blocked(_blocked_variants()[name], uids=(0,))
    text = nft.render(rules) + nft.render6(rules) + nft.render_guard(rules)
    done = subprocess.run(
        ["nft", "-c", "-f", "-"], input=text, capture_output=True, text=True, timeout=30
    )
    assert done.returncode == 0, f"{done.stderr}\n{text}"


# Чужой `nft flush table ip xgw`: цепочки на месте, правил нет (вывод `nft list table`).
FLUSHED = """table ip xgw {
	set bypass4 {
		type ipv4_addr
		flags interval
		elements = { 10.0.0.0/8, 100.64.0.0/10,
				127.0.0.0/8 }
	}

	chain output {
		type route hook output priority mangle; policy accept;
	}

	chain forward {
		type filter hook forward priority filter; policy drop;
		ct state established,related accept
	}
}
"""


def test_flushed_chains_are_told_from_loaded():
    chains = nft.chain_rules(lambda argv, **kwargs: FLUSHED)
    assert chains == {"output": False, "forward": True}
    assert nft.loaded_chains(lambda argv, **kwargs: FLUSHED) == {"output", "forward"}


@pytest.mark.parametrize("method", ["tproxy", "tun"])
@pytest.mark.parametrize("ipv6", ["off", "proxy", "direct"])
@pytest.mark.parametrize("mode", ["on", "off", "blocked"])
def test_rendered_chains_are_never_empty(method, ipv6, mode):
    """Пустую цепочку Capture.loaded() принимает за опустошённую чужим flush и загружает
    правила заново — значит, своих пустых цепочек быть не должно, иначе загрузка шла бы на
    каждом шаге демона."""
    for local, lan, containers in ((True, True, True), (True, False, False), (False, True, False)):
        cfg = _cfg(ipv6=ipv6)
        cfg.capture.method, cfg.capture.local, cfg.capture.lan = method, local, lan
        cfg.capture.containers = containers
        rules, _warnings = nft.build_rules(
            cfg, capture=mode == "on", blocked=mode == "blocked", time_uids=(123,)
        )
        for text, family, table in (
            (nft.render(rules), "ip", nft.TABLE), (nft.render6(rules), "ip6", nft.TABLE6)
        ):
            if not text:
                continue
            chains = nft.chain_rules(lambda argv, text=text, **kwargs: text, family, table)
            assert chains and all(chains.values()), (local, lan, containers, family, chains)


def test_quic_is_refused_for_the_network_and_the_machine_but_not_for_servers():
    """ТЗ R2 (0.1.18): QUIC (UDP/443) устройств сети и самой машины отбивается ICMP «порт
    недоступен» — браузер сразу уходит на TCP/443, где действует дробление. Не трогаются:
    сокеты Xray и sing-box (mark_bypass, в том числе серверы hysteria2 на UDP/443), устройства
    мимо VPN (bypass4), частные сети и tailnet, сам шлюз. network.block_quic = false — правил
    нет."""
    text = _render(_cfg())
    guard = _chain(text, "loopback_guard")
    assert any("meta mark 0x1 udp dport 443" in rule for rule in guard)
    assert not any("meta mark 0x2 udp" in rule for rule in guard)  # сокеты Xray — мимо
    forward = _chain(text, "forward")
    quic = [rule for rule in forward if "udp dport 443" in rule]
    assert quic == [
        'iifname "lan0" udp dport 443 ip daddr != @reserved4 ip saddr != @bypass4 '
        "counter reject with icmp type port-unreachable"
    ]
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    assert rules.quic and nft.quic_loaded(text)
    cfg = _cfg()
    cfg.network.block_quic = False
    off = _render(cfg)
    assert "udp dport 443" not in off and not nft.quic_loaded(off)
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
    assert not rules.quic
    # Перехват снят — снимается и запрет QUIC: сеть работает как обычный роутер.
    assert "udp dport 443" not in _render(_cfg(), capture=False)


def test_quic_rule_is_found_in_what_nft_prints():
    """Вывод `nft list table` (испытание 25.10.2026): отказ по умолчанию — просто «reject», со
    счётчиками. Правило prerouting с return и отказ для 127.0.0.0/8 — не правило против QUIC."""
    listed = (
        "table ip xgw {\n"
        "\tchain prerouting {\n"
        "\t\tudp dport 443 ip daddr != @reserved4 return\n"
        "\t}\n"
        "\tchain loopback_guard {\n"
        "\t\ttype filter hook output priority filter; policy accept;\n"
        "\t\tmeta mark 0x00000002 ip daddr 127.0.0.0/8 counter packets 0 bytes 0 reject\n"
        "\t\tmeta mark 0x00000001 udp dport 443 ip daddr != @reserved4 counter packets 0 "
        "bytes 0 reject\n"
        "\t}\n"
        "}\n"
    )
    assert nft.quic_loaded(listed)
    without = "\n".join(line for line in listed.splitlines() if "mark 0x00000001" not in line)
    assert not nft.quic_loaded(without)
    # В ip6 nft так же сокращает «reject with icmpv6 type port-unreachable».
    assert nft.quic_loaded("meta mark 0x00000001 udp dport 443 ip6 daddr != @reserved6 reject")


def test_quic_rules_pass_nft_check(tmp_path):
    """Текст с правилами QUIC (и без них) принимает сам nft (`nft -c`, нужен root)."""
    if shutil.which("nft") is None or not hasattr(os, "geteuid") or os.geteuid() != 0:
        pytest.skip("nft -c нужен root и nftables")
    for block in (True, False):
        cfg = _cfg()
        cfg.network.block_quic = block
        rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
        for text in (nft.render(rules), nft.render6(dataclasses.replace(rules, capture6=True))):
            if not text:
                continue
            result = subprocess.run(
                ["nft", "-c", "-f", "-"], input=text, capture_output=True, text=True, check=False,
            )
            assert result.returncode == 0, result.stderr


def test_russian_addresses_go_past_xray_in_the_kernel(tmp_path):
    """Ф6: сети direct_ips — в наборе direct4; к ним идут ядром мимо Xray, с QUIC, устройства
    сети, у которых это включено (набор direct_lan4: пожелание заказчика — по устройству), и
    сама машина с контейнерами (routing.kernel_direct); DNS — по-прежнему в Xray. Ядру уходит
    только то, что Xray и так отправил бы напрямую. Не действует при proxy_domains, без
    перехвата и в blocked."""
    from test_geodat import write_geoip

    geoip = write_geoip(tmp_path / "geoip.dat", {"RU": [("5.8.0.0", 13), ("5.16.0.0", 14)]})
    cfg = _cfg(wan_if="wan0")
    cfg.routing.direct_ips = [
        "geoip:ru", "203.0.113.0/24", "2001:db8::/32", "geoip:!ru", "geoip:private"]

    def build(**kwargs):
        return nft.build_rules(cfg, **{"capture": True, "time_uids": (), "geoip": geoip, **kwargs})

    assert build()[0].direct4 == ()  # выключено по умолчанию
    cfg.managed.kernel_devices = ["192.168.50.20"]
    rules, warnings = build()
    assert rules.direct4 == ("5.8.0.0/13", "5.16.0.0/14", "203.0.113.0/24")
    assert rules.direct_lan == ("192.168.50.20",) and not rules.direct_local
    assert len(warnings) == 1 and "geoip:!ru" in warnings[0]  # остаётся в Xray
    text = nft.render(rules)
    assert "elements = { 5.8.0.0/13, 5.16.0.0/14, 203.0.113.0/24 }" in text
    assert nft.set_elements(text, nft.DIRECT_LAN_SET) == {"192.168.50.20"}
    direct = "ip daddr @direct4 th dport != 53 ct mark set ct mark or 0x20000000 return"
    assert f'iifname "lan0" ip saddr @direct_lan4 {direct}' in _chain(text, "prerouting")
    assert direct not in _chain(text, "output") and direct not in _chain(text, "containers")
    forward = _chain(text, "forward")
    device = 'iifname "lan0" oifname "wan0" ip saddr @direct_lan4 ip daddr @direct4'
    assert f"{device} counter ct mark set ct mark or 0x20000000 accept" in forward
    assert forward[:2] == [  # QUIC устройства к российским адресам не отбивается, прочий — да
        f"{device} udp dport 443 counter ct mark set ct mark or 0x20000000 accept",
        'iifname "lan0" udp dport 443 ip daddr != @reserved4 ip saddr != @bypass4 '
        "counter reject with icmp type port-unreachable",
    ]
    # Сама машина с контейнерами — своим переключателем.
    cfg.managed.kernel_devices = []
    cfg.routing.kernel_direct = True
    local = build()[0]
    assert local.direct4 == rules.direct4 and local.direct_lan == () and local.direct_local
    text_local = nft.render(local)
    assert direct in _chain(text_local, "output") and direct in _chain(text_local, "containers")
    assert "@direct_lan4" not in text_local and not nft.has_set(text_local, nft.DIRECT_LAN_SET)
    assert nft.has_set(text, nft.DIRECT_SET) and not nft.has_set(_render(_cfg()), nft.DIRECT_SET)
    assert nft.direct_digest(rules.direct4) != nft.direct_digest(rules.direct4, local=True)
    assert nft.direct_digest(rules.direct4) != nft.direct_digest(rules.direct4[:2])
    cfg.managed.kernel_devices = ["192.168.50.20"]
    text = nft.render(build()[0])  # и то и другое — его проверяет nft -c ниже
    # Домен из proxy_domains с российским адресом ушёл бы мимо VPN — разгрузки нет.
    cfg.routing.proxy_domains = ["domain:example.ru"]
    assert nft.kernel_direct_reason(cfg) and build()[0].direct4 == ()
    cfg.routing.proxy_domains = []
    assert build(capture=False)[0].direct4 == () and build(blocked=True)[0].direct4 == ()
    # Полинтернета «напрямую» не бывает: geoip.dat испорчен или вписано лишнее.
    cfg.routing.direct_ips = ["0.0.0.0/1"]
    rules_all, warnings = build()
    assert rules_all.direct4 == () and "четверти" in warnings[0]
    if shutil.which("nft") is not None and hasattr(os, "geteuid") and os.geteuid() == 0:
        result = subprocess.run(
            ["nft", "-c", "-f", "-"], input=text, capture_output=True, text=True, check=False,
        )
        assert result.returncode == 0, result.stderr


# --- поколение правил ядра (отчёт 0.2.0) -------------------------------------------------------


def test_generation_is_parsed_from_a_netlink_reply():
    import struct

    kind = (nft.NFNL_SUBSYS_NFTABLES << 8) | nft.NFT_MSG_NEWGEN
    attrs = struct.pack("=HH", 8, nft.NFTA_GEN_ID) + struct.pack(">I", 42)
    attrs += struct.pack("=HH", 8, 2) + struct.pack(">I", 1234)  # NFTA_GEN_PROC_PID
    body = struct.pack("=BBH", 0, 0, 0) + attrs
    reply = struct.pack("=IHHII", 16 + len(body), kind, 0, 1, 0) + body
    assert nft.parse_generation(reply) == 42
    error = struct.pack("=IHHII", 36, nft.NLMSG_ERROR, 0, 1, 0) + struct.pack("=i", -1) + bytes(16)
    assert nft.parse_generation(error) is None  # EPERM: нет CAP_NET_ADMIN
    assert nft.parse_generation(reply[:10]) is None


def test_listings_run_nft_again_only_when_the_generation_changes():
    gen: list[int | None] = [7]
    calls: list[list[str]] = []

    def runner(argv, **kwargs):
        calls.append(list(argv))
        if argv[-1] == "missing":
            raise CommandError("Error: No such file or directory")
        return f"text {len(calls)}"

    lister = nft.Listings(runner, lambda: gen[0])
    table = ["nft", "-t", "list", "table", "ip", "xgw"]
    first = lister(table)
    assert lister(table) == first and len(calls) == 1
    assert lister(["nft", "list", "set", "ip", "xgw", "ts_direct"]) == "text 2"
    assert lister(["nft", "-f", "-"], input="table ip xgw {}") == "text 3"  # не чтение
    assert lister(table) == first and len(calls) == 3
    gen[0] = 8  # правку приняло ядро
    assert lister(table) == "text 4"
    for _ in range(2):  # ошибка не запоминается
        with pytest.raises(CommandError):
            lister(["nft", "list", "table", "ip", "missing"])
    assert len(calls) == 6
    gen[0] = None  # поколение не узнать — nft каждый раз, как раньше
    assert lister(table) == "text 7" and lister(table) == "text 8"
    assert lister.runs == 7  # запусков nft для чтения, с неудачными; nft -f сюда не входит


def test_generation_reply_cut_or_not_ours_is_none():
    """Пятый аудит: атрибут длиннее ответа (обрезан) или чужой номер запроса — None, а не
    struct.error: проверка правил тогда запускает nft, как без поколения."""
    import struct

    kind = (nft.NFNL_SUBSYS_NFTABLES << 8) | nft.NFT_MSG_NEWGEN
    cut = struct.pack("=BBH", 0, 0, 0) + struct.pack("=HH", 8, nft.NFTA_GEN_ID)
    assert nft.parse_generation(struct.pack("=IHHII", 16 + len(cut), kind, 0, 1, 0) + cut) is None
    body = cut + struct.pack(">I", 42)
    reply = struct.pack("=IHHII", 16 + len(body), kind, 0, 7, 0) + body
    assert nft.parse_generation(reply) == 42
    assert nft.parse_generation(reply, seq=7) == 42
    assert nft.parse_generation(reply, seq=1) is None


# --- эталон таблиц (кросс-аудит 4cc96b9, N01 и N02) ---------------------------------------

LOADED = """table ip xgw
delete table ip xgw
table ip xgw {
    set reserved4 {
        type ipv4_addr
        flags interval
        elements = { 10.0.0.0/8, 192.168.0.0/16 }
    }
    set bypass4 {
        type ipv4_addr
        flags interval
    }
    chain output {
        type route hook output priority mangle; policy accept;
        ip daddr @reserved4 return
        meta mark set 0x1 accept
    }
}
"""
# Та же таблица так, как её печатает nft: табуляция, счётчики, соседние сети и диапазон.
LISTED = """table ip xgw {
\tset reserved4 {
\t\ttype ipv4_addr
\t\tflags interval
\t\telements = { 10.0.0.0/9, 10.128.0.0/9,
\t\t\t     192.168.0.0-192.168.255.255 }
\t}
\tset bypass4 {
\t\ttype ipv4_addr
\t\tflags interval
\t}
\tchain output {
\t\ttype route hook output priority mangle; policy accept;
\t\tip daddr @reserved4 return
\t\tmeta mark set 0x00000001 counter packets 3 bytes 180 accept
\t}
}
"""


def test_manifest_of_the_rules_text_matches_what_nft_prints():
    """Эталон — из текста загрузки, а не из того, что ядро показало после неё (N01): цепочки
    (тип, hook, policy, число правил) и наборы сравниваются с выводом nft, а элементы наборов
    политики — как адреса, которые они покрывают, а не строками (N02)."""
    expected = nft.manifest(LOADED, "ip", nft.TABLE)
    assert expected == nft.manifest(LISTED, "ip", nft.TABLE) == {
        "chain output": ("route", "output", "accept", 2),
        "set reserved4": ("ipv4_addr", "interval"), "set bypass4": ("ipv4_addr", "interval"),
    }
    assert nft.manifest_problem(expected, nft.manifest(LISTED, "ip", nft.TABLE), "ip xgw") == ""
    assert nft.set_problem(LOADED, LISTED, "ip") == ""
    assert nft.manifest("", "ip", nft.TABLE) is None


def test_changed_chains_sets_and_policy_elements_are_named():
    expected = nft.manifest(LOADED, "ip", nft.TABLE)
    one_rule_less = LISTED.replace("\t\tip daddr @reserved4 return\n", "")
    assert nft.manifest_problem(expected, nft.manifest(one_rule_less, "ip", nft.TABLE),
                                "ip xgw") == (
        "таблица ip xgw: chain output: ('route', 'output', 'accept', 1) вместо "
        "('route', 'output', 'accept', 2)")
    no_set = LISTED.replace("\tset bypass4 {\n\t\ttype ipv4_addr\n\t\tflags interval\n\t}\n", "")
    assert "нет set bypass4" in nft.manifest_problem(
        expected, nft.manifest(no_set, "ip", nft.TABLE), "ip xgw")
    assert nft.manifest_problem(expected, None, "ip xgw") == "нет таблицы ip xgw"
    assert nft.manifest_problem(None, expected, "ip xgw") == "таблица ip xgw есть, хотя не нужна"
    # Устройство bypass_hosts на весь интернет — мимо Xray ушло бы всё: элементы не те.
    wide = LISTED.replace("\t\tflags interval\n\t}\n\tchain",
                          "\t\tflags interval\n\t\telements = { 0.0.0.0/1 }\n\t}\n\tchain")
    assert nft.manifest_problem(expected, nft.manifest(wide, "ip", nft.TABLE), "ip xgw") == ""
    assert nft.set_problem(LOADED, wide, "ip") == "другие элементы в наборах: bypass4"
    assert nft.set_problem(LOADED, LISTED.replace("10.128.0.0/9", "10.128.0.0/10"), "ip") == (
        "другие элементы в наборах: reserved4")
    assert nft.intervals("10.0.0.0/8, мусор") is None


def test_interval_fast_path_matches_all_ipv4_prefixes_with_host_bits():
    for address in ("0.0.0.0", "10.20.30.40", "203.0.113.5", "255.255.255.255"):
        for prefix in range(33):
            item = f"{address}/{prefix}"
            network = ipaddress.ip_network(item, strict=False)
            expected = ((int(network.network_address), int(network.broadcast_address)),)
            assert nft.intervals(item) == expected


@pytest.mark.parametrize("item", ["192.0.2.1", "192.0.2.1/024", "192.0.2.1/255.255.255.0",
                                  "192.0.2.1/0.0.0.255", "2001:db8::1/64", "::1"])
def test_interval_noncanonical_and_ipv6_forms_keep_stdlib_semantics(item):
    network = ipaddress.ip_network(item, strict=False)
    assert nft.intervals(item) == ((int(network.network_address), int(network.broadcast_address)),)


@pytest.mark.parametrize("item", ["192.0.2.1/33", "01.2.3.4/24", "192.0.2.1/-1",
                                  "192.0.2.1/", "bad", "2001:db8::1/129"])
def test_interval_malformed_input_remains_unverifiable(item):
    assert nft.intervals(item) is None


def test_interval_equivalent_cidr_host_range_and_changed_large_set():
    expected = "set direct4 {\n type ipv4_addr\n flags interval\n elements = { 192.0.2.0/24 }\n}\n"
    same = expected.replace("192.0.2.0/24", "192.0.2.0-192.0.2.255")
    changed = expected.replace("192.0.2.0/24", "192.0.2.0-192.0.2.254")
    assert nft.set_problem(expected, same, "ip") == ""
    assert nft.set_problem(expected, changed, "ip") == "другие элементы в наборах: direct4"


def test_guard_never_approves_flows_and_only_scopes_managed_ingress():
    cfg = _cfg()
    cfg.free_pool.mode = "test"
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=(104,), tailnet=True)
    guard = nft.render_guard(rules)
    assert guard.startswith("table inet xgw_guard\ndelete table inet xgw_guard\n")
    assert "ct mark set" not in guard and "meta mark set" not in guard
    assert "ct mark and 0x20000000 != 0 accept" in guard
    assert "ct state established,related accept" not in guard
    forward = _chain(guard, "forward")
    assert forward == [
        'iifname "lan0" goto transit', 'iifname "docker0" goto transit',
        'iifname "br-*" goto transit', 'iifname "tailscale0" goto transit',
        'iifname "fpv*" goto transit', 'return',
    ]
    assert 'iifname "virbr*"' not in guard
    assert _chain(guard, "transit")[-2:] == [
        "meta l4proto tcp counter reject with tcp reset",
        "counter reject with icmpx type admin-prohibited",
    ]
    assert "meta l4proto != { tcp, udp } accept" in guard.split("chain pass {", 1)[1]
    # This barrier carries no broad country/set direct permission of its own.
    assert "@direct4" not in guard and "@bypass4" not in guard
    assert "meta skuid 104 udp dport 123 accept" in guard
    assert nft.render_guard(nft.build_rules(cfg, capture=False, time_uids=())[0]) == ""
    assert nft.render_guard(_blocked(cfg))


@pytest.mark.parametrize("method", ["tproxy", "tun"])
@pytest.mark.parametrize("ipv6", ["off", "proxy"])
def test_host_guard_uses_actual_egress_after_reroute_without_proxy_mark_permission(method, ipv6):
    cfg = _cfg()
    cfg.capture.method = method
    cfg.network.ipv6 = ipv6
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
    text = nft.render_guard(rules)
    assert "type filter hook postrouting priority 10; policy accept;" in text
    assert "type filter hook output priority 10" not in text
    output = _chain(text, "output")
    assert output[0] == "meta iif != 0 return"  # scoped forward barrier remains separate
    assert output[-1] == "counter drop"
    assert not any("reject" in rule for rule in output)  # invalid at POSTROUTING
    assert not any(f"meta mark {rules.mark_proxy:#x} accept" in rule for rule in output)
    assert "ct mark set" not in text
    assert "type filter hook forward priority 10; policy accept;" in text
    assert _chain(text, "transit")[-2:] == [
        "meta l4proto tcp counter reject with tcp reset",
        "counter reject with icmpx type admin-prohibited",
    ]


def test_capture_approves_only_explicit_direct_paths():
    cfg = _cfg(wan_if="wan0")
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=(), tailnet=True)
    rules = dataclasses.replace(
        rules, direct4=("203.0.113.0/24",), direct_lan=("192.168.50.20",),
        direct_local=True, free_pool=True, fp_peers=("198.51.100.10 . tcp . 443",),
    )
    text = nft.render(rules)
    approved = [line for line in text.splitlines() if "ct mark set" in line]
    assert approved
    assert all("ct mark set ct mark or 0x20000000" in line for line in approved)
    assert all(any(key in line for key in (
        "@direct4", "@bypass4", "@ts_exit_direct", "@fp_peers")) for line in approved)
    assert not any("tproxy" in line or "meta mark set" in line for line in approved)
    assert "ct mark set meta mark" not in text
    # Neither a foreign established flow nor the broad libvirt accept gains authorization.
    assert "ct state established,related accept" in _chain(text, "forward")
    assert 'iifname != "lan0" oifname != "lan0" accept' in _chain(text, "forward")


def test_dedicated_singbox_uid_has_bypass_and_loopback_refusal(monkeypatch):
    monkeypatch.setattr(nft, "singbox_user_uid", lambda: 27123)
    for cfg, blocked in ((_cfg(), False), (_cfg(), True), (_proxy6(), False)):
        rules, _ = nft.build_rules(cfg, capture=not blocked, blocked=blocked, time_uids=())
        assert rules.singbox_uid == 27123
        text = nft.render(rules)
        assert ("meta skuid 27123 accept" if blocked else "meta skuid 27123 return") in text
        assert "meta skuid 27123 ct direction original ip daddr 127.0.0.0/8 counter reject" in text
        text6 = nft.render6(rules)
        assert "meta skuid 27123 ct direction original ip6 daddr ::1 counter reject" in text6
        assert "meta skuid 27123 accept" in nft.render_guard(rules)
        if rules.v6_guard:
            guard = _chain(text6, "v6_guard")
            assert guard.index("meta skuid 27123 ct direction original ip6 daddr ::1 "
                               "counter reject") < guard.index('oifname "lo" accept')
        if blocked:
            guard = _chain(text, "block_output")
            assert guard.index("meta skuid 27123 ct direction original ip daddr 127.0.0.0/8 "
                               "counter reject") < guard.index('oifname "lo" accept')


def test_singbox_close_only_restores_header_only_ack_of_local_tun_flow():
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    rules = dataclasses.replace(rules, tun=True, singbox_uid=27123, mark_bypass=17)
    text = nft.render(rules)
    output = _chain(text, "output")
    name = nft.SINGBOX_CLOSE_SET
    arm, restore = [line for line in output if "@" + name in line]
    assert "meta skuid 27123 meta mark 0 ct direction original ct state established" in arm
    assert "== (fin | ack) fib daddr type unicast update" in arm
    assert "ip saddr . ip daddr . tcp sport . tcp dport }" in arm
    bit = nft.SINGBOX_CLOSE_CT
    assert arm.endswith(f"ct mark set ct mark or {bit:#x} counter return")
    assert "tcp flags == ack ip frag-off & 0x3fff == 0 ip hdrlength 5" in restore
    assert f"fib daddr type unicast ct mark & {bit:#x} != 0 ip saddr" in restore
    assert restore.endswith(f"@{name} jump {nft.SINGBOX_ACK_CHAIN}")
    ack_body = text.split(f"chain {nft.SINGBOX_ACK_CHAIN} {{", 1)[1].split("}", 1)[0]
    assert [line.strip() for line in ack_body.splitlines() if line.strip()] == [
        f"tcp doff {words} ip length {20 + 4 * words} counter meta mark set 0x11 accept"
        for words in range(5, 16)
    ]
    assert output.index(arm) < output.index("meta skuid 27123 return") < output.index(restore)
    assert output.index(restore) < len(output) - 1
    for other in (dataclasses.replace(rules, tun=False),
                  dataclasses.replace(rules, singbox_uid=None),
                  dataclasses.replace(rules, capture_local=False)):
        assert name not in nft.render(other)
        assert nft.SINGBOX_ACK_CHAIN not in nft.render(other)
    assert name not in nft.render_guard(rules)
    assert f"{bit:#x}" not in nft.render_guard(rules)
    assert name not in nft.render6(dataclasses.replace(rules, capture6=True))


def test_singbox_close_set_keeps_rule_integrity_while_connections_expire():
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    text = nft.render(dataclasses.replace(rules, tun=True, singbox_uid=27123))
    listing = text
    populated = listing.replace("size 4096", "size 4096\t# count 12\n        elements = { "
                                "198.51.100.1 . 198.51.100.2 . 40960 . 443 expires 42s }")
    assert nft.manifest(text, "ip", nft.TABLE) == nft.manifest(populated, "ip", nft.TABLE)
    digest = nft.structure(populated, "ip", nft.TABLE)
    assert digest == nft.structure(listing, "ip", nft.TABLE)
    assert digest != nft.structure(populated.replace("size 4096", "size 64"), "ip", nft.TABLE)


def test_guard_manifest_counts_wrapped_anonymous_set_as_one_rule():
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    text = nft.render_guard(rules)
    actual = text.replace(", 100.64.0.0/10", ",\n            100.64.0.0/10").replace(
        " } th dport != 53", "\n        } th dport != 53")
    assert actual != text
    assert nft.manifest(text, "inet", nft.GUARD) == nft.manifest(actual, "inet", nft.GUARD)


def test_guard_failure_never_falls_back_to_unguarded_capture():
    kernel = FakeKernel()
    rules, _ = nft.build_rules(_cfg(), capture=True, time_uids=())
    nft.apply(rules, kernel)
    before = dict(kernel.tables)
    calls = []

    def unsupported(argv, **kwargs):
        calls.append(kwargs.get("input", ""))
        if "table inet xgw_guard {" in kwargs.get("input", ""):
            raise CommandError("guard expression unsupported")
        return kernel(argv, **kwargs)

    with pytest.raises(CommandError, match="guard expression unsupported"):
        nft.apply(dataclasses.replace(rules, bypass=("192.168.50.21",)), unsupported)
    assert kernel.tables == before
    assert calls and all("table inet xgw_guard {" in text for text in calls)


def test_explicit_off_and_delete_remove_guard_without_touching_foreign_tables():
    kernel = FakeKernel()
    kernel.tables[("inet", "foreign")] = "keep"
    cfg = _cfg()
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
    nft.apply(rules, kernel)
    assert ("inet", nft.GUARD) in kernel.tables
    nft.apply(nft.build_rules(cfg, capture=False, time_uids=())[0], kernel)
    assert ("inet", nft.GUARD) not in kernel.tables
    nft.apply(rules, kernel)
    nft.delete(kernel)
    assert kernel.tables == {("inet", "foreign"): "keep"}


def test_guard_lets_only_root_reach_the_os_connectivity_check():
    """Значок «ограниченное подключение» (отчёт g1-c06): сокет проверки связности
    NetworkManager привязан к WAN и уходит мимо перехвата. Барьер пропускает только root, только
    TCP на порт проверки и только к её адресам — и до общего drop."""
    cfg = _cfg()
    rules, _ = nft.build_rules(cfg, capture=True, time_uids=(),
                               conncheck=(("198.51.100.7", "198.51.100.8"), 80))
    output = _chain(nft.render_guard(rules), "output")
    rule = "meta skuid 0 ip daddr { 198.51.100.7, 198.51.100.8 } tcp dport 80 accept"
    assert rule in output and output.index(rule) < output.index("counter drop")
    plain, _ = nft.build_rules(cfg, capture=True, time_uids=())
    assert "skuid 0" not in nft.render_guard(plain)
    off, _ = nft.build_rules(cfg, capture=False, time_uids=(), conncheck=(("198.51.100.7",), 80))
    assert off.conncheck4 == ()


def test_rustdesk_kernel_offload_keeps_both_transports_in_capture(tmp_path):
    cfg = _cfg(wan_if="wan0")
    cfg.routing.kernel_direct = True
    cfg.managed.kernel_devices = ["192.168.50.20"]
    cfg.routing.direct_ips = ["5.5.5.0/24"]
    cfg.zapret2.mode = "selective"
    ports = ("tcp dport != { 53, 21115-21119 }", "udp dport != { 53, 21116 }")
    mark = "ct mark set ct mark or 0x20000000"
    local = [f"ip daddr @direct4 {port} {mark} return" for port in ports]
    device = 'iifname "lan0" oifname "wan0" ip saddr @direct_lan4 ip daddr @direct4'
    for mode in ("reject", "proxy"):
        cfg.network.quic_mode = mode
        rules, _ = nft.build_rules(cfg, capture=True, time_uids=(), geoip=tmp_path / "geoip.dat")
        text = nft.render(rules)
        assert rules.rustdesk_capture
        digest = nft.direct_digest(rules.direct4, True, True)
        assert digest != nft.direct_digest(rules.direct4, True)
        # Only forward has a separate QUIC allowance, restricted to UDP/443.
        quic = [f"{device} udp dport 443 counter {mark} accept"] if mode == "reject" else []
        expected = {
            "output": local,
            "containers": local,
            "prerouting": [f'iifname "lan0" ip saddr @direct_lan4 {rule}' for rule in local],
            "forward": quic + [f"{device} {port} counter {mark} accept" for port in ports],
        }
        for name, entries in expected.items():
            assert [line for line in _chain(text, name) if "@direct4" in line] == entries, name
        if _ROOT and _NFT:
            result = subprocess.run(
                ["nft", "-c", "-f", "-"], input=text, capture_output=True, text=True, timeout=30
            )
            assert not result.returncode, result.stderr
    cfg.zapret2.mode = "off"
    assert "21115" not in _render(cfg)
