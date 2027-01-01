"""Правила nftables: собственная таблица `ip xgw` (и `ip6 xgw6`), раздел 6.3 ТЗ.

Основа — официальная инструкция TPROXY для Xray, адаптированная под шлюз с двумя
картами. Чужие таблицы не затрагиваются, `flush ruleset` не используется: таблица
заменяется целиком и атомарно одной транзакцией («создать, удалить, создать»).

Три вида набора правил:
  перехват включён — prerouting (TPROXY) и output (метка), loopback_guard (Xray не
                     ходит к службам шлюза), forward только для обхода и ICMP;
  перехват снят    — xgw disable или fail_mode = open: обычный роутер, форвардинг
                     LAN → WAN с маскарадингом;
  blocked          — перехват включить нельзя (в применённом конфиге Xray нет его
                     inbound'а), capture.hold = "block": перехвата нет, и мимо VPN не
                     уходит ничего, кроме сокетов Xray, служебного и обхода (bypass_hosts);
  без LAN и без перехвата — таблицы нет вовсе.

Контейнеры Docker (capture.containers): их трафик приходит с мостов docker0 и br-* и
уходит в интернет транзитом через машину — ни output, ни prerouting LAN его не видят.
TPROXY для него не годится: Docker включает br_netfilter, цепочка prerouting для пакетов
с моста вызывается ещё на уровне моста, и сокет, который назначил TPROXY, ядро затем
сбрасывает (ip_rcv) — соединение не устанавливается (проверено на стенде). Поэтому своя
цепочка containers только ставит метку mark_containers, а маршрут по метке (net/iprule.py)
ведёт пакеты в TUN-интерфейс XGW, откуда их читает Xray; метка переживает и br_netfilter.
Ответы опубликованных портов контейнеров (ct direction reply) и адреса самой машины
(маршрутом их в TUN не увести — таблица local главнее) в Xray не попадают.

IPv6: `ip6 xgw6` запрещает форвардинг IPv6 из LAN и в LAN. При network.ipv6 = "proxy"
в ней же перехватывается IPv6 самой машины — теми же цепочками, что и IPv4 (output
помечает, prerouting на lo отдаёт Xray через TPROXY); при "off" цепочка v6_guard не
выпускает IPv6 машины наружу. Обе таблицы загружаются одной транзакцией (apply).

Tailscale (Т1, tailscale.py): когда tailscaled работает, его помеченные сокеты (метка
0x80000 в маске 0xff0000) и всё, что уходит в интерфейс tailscale0, обходят перехват (К1,
К2), blocked (К3) и v6_guard (К4). Набор ts_direct решает, идут ли сокеты tailscaled мимо
Xray в режиме on: при tailscale.route = "direct" метка в нём всегда, при "vpn" — только
пока Xray не отвечает (её кладёт и убирает демон, `nft add element` / `flush set`). При
"direct" демон убирает метку и тогда, когда серверы DERP напрямую не отвечают (0.1.18, ТЗ
R4b): управление и DERP Tailscale временно идут через Xray. Петли «VPN внутри VPN» нет по
построению: сокеты Xray помечены mark_bypass и в перехват не попадают, а tailnet (tailscale0)
перехватом не трогается вовсе.

QUIC (0.1.18, ТЗ R2, network.block_quic): UDP/443 в интернет устройств сети и самой машины
отбивается сразу — ICMP «порт недоступен», и браузер уходит на TCP/443, где действует
дробление ClientHello. Устройства сети: prerouting не отдаёт такие пакеты в TPROXY, forward
их отбивает. Сама машина: цепочка loopback_guard отбивает UDP/443 с меткой перехвата
(mark_proxy) — её ставит цепочка output только трафику, который иначе ушёл бы в Xray, так что
соединения Xray и sing-box с серверами (mark_bypass), tailscaled и служба времени мимо неё.
Частные сети, tailnet и сам шлюз (fib local) не затрагиваются.

Шлюз — выходной узел tailnet (exit node, ASSUMPTIONS п. 230): интернет-трафик устройств
tailnet приходит из tailscale0 с адресов 100.64.0.0/10 и в режиме on идёт в Xray тем же
TPROXY, что и LAN; устройства из набора ts_exit_direct (панель, «напрямую») и ICMP —
форвардингом с маскарадингом, остальное в форвардинг не пускается. В blocked такой трафик
отбивается, кроме ts_exit_direct. IPv6 через выходной узел закрыт (LAN IPv6 тоже не
получает): иначе он ушёл бы мимо VPN.

Российские адреса мимо Xray (Ф6): сети из routing.direct_ips (geoip:ru — из geoip.dat самого
Xray) лежат в наборе direct4, и TCP/UDP к ним идёт напрямую ядром — как через обычный роутер, с
QUIC, — а не через Xray и его выход direct. Включается отдельно у самой машины с контейнерами
(routing.kernel_direct) и у каждого устройства сети (панель; их адреса — в наборе
direct_lan4). DNS (порт 53) по-прежнему перехватывается. В Xray доменные
правила проверяются раньше IP, поэтому при непустом proxy_domains разгрузка не включается:
домен из него с российским адресом ушёл бы мимо VPN. Режим blocked её не знает (DNS там
закрыт, и пользы нет), устройства tailnet идут через Xray, как раньше.
"""

from __future__ import annotations

import contextlib
import functools
import hashlib
import ipaddress
import re
import socket
import struct
import threading
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from .. import geodat, nfqws2, zapret2
from .. import tailscale as ts
from ..config import Config
from . import lan, sysctl
from .cmd import CommandError, Runner

TABLE = "xgw"
TABLE6 = "xgw6"
GUARD = "xgw_guard"
GUARD_TABLE = GUARD
# Connection approval is written only by the capture policy, never by the guard.
# It is independent of packet marks (Xray, containers and tailscaled).
GUARD_CT = 0x20000000
_GUARD_APPROVE = f"ct mark set ct mark or {GUARD_CT:#x}"
SINGBOX_CLOSE_SET = "singbox_tcp_close"
SINGBOX_ACK_CHAIN = "singbox_tail_ack"
# Local IPv4/TUN close only. A reused tuple still needs its own conntrack bit.
SINGBOX_CLOSE_CT = 0x04000000
_CLOSE_KEY = "ip saddr . ip daddr . tcp sport . tcp dport"
_CLOSE_TYPE = "ipv4_addr . ipv4_addr . inet_service . inet_service"
TS_SET = "ts_direct"  # метка tailscaled, которая идёт мимо Xray (Т1)
TS_EXIT_SET = "ts_exit_direct"  # устройства tailnet, выходящие через шлюз напрямую
TS_MARK = f"{ts.MARK:#x}"
TS_MASK = f"{ts.MARK_MASK:#x}"

# Диапазоны из инструкции Xray: частные, служебные и широковещательные адреса.
RESERVED4 = (
    "10.0.0.0/8",
    "100.64.0.0/10",
    "127.0.0.0/8",
    "169.254.0.0/16",
    "172.16.0.0/12",
    "192.0.0.0/24",
    "192.168.0.0/16",
    "224.0.0.0/4",
    "240.0.0.0/4",
    "255.255.255.255/32",
)
# То же для IPv6: нулевой и loopback-адрес, ULA (в т.ч. локальные сети), link-local, multicast.
RESERVED6 = ("::/128", "::1/128", "fc00::/7", "fe80::/10", "ff00::/8")
# Служба времени идёт мимо перехвата: без точного времени не поднимется Reality.
TIME_USERS = ("_chrony", "systemd-timesync")
# Мосты Docker: docker0 и сети `docker network create` (br-<id>). Звёздочка — шаблон
# имени nftables; в правилах ufw (iptables) ей соответствует «+».
CONTAINER_IFS = ("docker0", "br-*")
NTS_KE_PORT = 4460  # chrony с NTS сначала получает ключи по TCP
DIRECT_SET = "direct4"  # сети, куда трафик идёт ядром мимо Xray (Ф6)
DIRECT_LAN_SET = "direct_lan4"  # устройства сети, чьи соединения с ними идут ядром
# Больше этого (четверть IPv4) «напрямую» не бывает: geoip.dat испорчен или в direct_ips
# вписано лишнее — разгрузка не включается, иначе мимо VPN ушла бы большая часть интернета.
DIRECT_MAX = 1 << 30


@dataclass(frozen=True)
class Rules:
    """Всё, от чего зависит текст правил."""

    lan_if: str  # "" — только эта машина
    wan_if: str  # "" — «любой интерфейс, кроме LAN»
    capture_lan: bool
    capture_local: bool
    tproxy_port: int
    mark_proxy: int
    mark_bypass: int
    reserved: tuple[str, ...]
    bypass: tuple[str, ...]
    forward_icmp: bool
    dns_direct: str  # куда уходит DNS мимо Xray: «адрес» или «адрес:порт»; "" — никуда
    time_uids: tuple[int, ...]
    strict_lan_dns: bool = False
    # IPv6 самой машины идёт через Xray (network.ipv6 = "proxy"); LAN IPv6 не получает.
    capture6: bool = False
    reserved6: tuple[str, ...] = ()
    # Трафик самой машины попадает в Xray не через TPROXY на lo, а маршрутом в
    # TUN-интерфейс tun_name (capture.method = "tun"); сеть LAN по-прежнему через TPROXY.
    tun: bool = False
    tun_name: str = ""
    # Интерфейсы контейнеров (шаблоны имён), чей трафик тоже идёт в Xray; пусто — нет.
    containers: tuple[str, ...] = ()
    mark_containers: int = 3
    # Режим blocked (capture.hold = "block", а перехват включить нельзя): перехвата нет,
    # и мимо VPN не уходит ничего — ни из LAN, ни с машины, ни из контейнеров.
    blocked: bool = False
    block_lan: bool = False
    block_local: bool = False
    block_containers: tuple[str, ...] = ()
    # IPv6 машины закрыт фаерволом (network.ipv6 = "off" или перехват невозможен), а не
    # только настройкой NetworkManager, которой может и не быть.
    v6_guard: bool = False
    # tailscaled работает: его сокеты и интерфейс tailscale0 — мимо перехвата и блокировок
    # (Т1). ts_direct — метка tailscaled лежит в наборе ts_direct: сокеты идут мимо Xray и
    # в режиме on (tailscale.route = "direct" либо Xray не отвечает).
    tailscale: bool = False
    ts_direct: bool = True
    # Выходной узел: трафик устройств tailnet из tailscale0 — в Xray (ts_exit, режим on) или
    # отбивается (ts_block, blocked); ts_exit_direct — их адреса 100.x, что идут напрямую.
    ts_exit: bool = False
    ts_block: bool = False
    ts_exit_direct: tuple[str, ...] = ()
    # QUIC (UDP/443) в интернет отбивается (network.block_quic): браузер уходит на TCP.
    block_quic: bool = False
    # Сети, куда ходят ядром мимо Xray (Ф6): устройства сети из direct_lan и (direct_local,
    # routing.kernel_direct) сама машина с контейнерами. Пусто — разгрузки нет ни у кого.
    direct4: tuple[str, ...] = ()
    direct_lan: tuple[str, ...] = ()
    direct_local: bool = False
    rustdesk_capture: bool = False
    # Бесплатный пул (free_pool.mode не off, docs/FREEPOOL-PLAN.md): из пространств имён
    # агентов туннелей (veth fpv*) в интернет — только к серверам из fp_peers («адрес . протокол
    # . порт»), с маскарадингом; остальное из fpv* и в fpv* закрыто.
    free_pool: bool = False
    fp_peers: tuple[str, ...] = ()
    singbox_uid: int | None = None
    # Проверка связности NetworkManager (net/conncheck.py): её сокет привязан к WAN и
    # уходит мимо перехвата; барьер пропускает только root к этим адресам и порту.
    conncheck4: tuple[str, ...] = ()
    conncheck_port: int = 80
    zapret2_queue: int | None = None
    zapret2_observe_synack: bool = False
    zapret2_reply_packets: int = 0
    # Универсальный L3/L4-движок: очередь с bypass и anti-loop по FAKE_MARK.
    engine_queue: int | None = None
    engine_xray_uid: int | None = None

    @property
    def ts4(self) -> bool:
        """В `ip xgw` есть исключения Tailscale: цепочка output или block_output."""
        return self.tailscale and (self.capture_local or self.block_local)

    @property
    def ts6(self) -> bool:
        """В `ip6 xgw6` есть исключения Tailscale (и набор ts_direct): output или v6_guard."""
        return self.tailscale and (self.capture6 or self.v6_guard)

    @property
    def capture(self) -> bool:
        return self.capture_lan or self.capture_local

    @property
    def quic(self) -> bool:
        """В таблице есть правило против QUIC: для машины, для LAN или для выходного узла."""
        return self.block_quic and (self.capture_local or self.capture_lan or self.ts_exit)

    @property
    def tproxy(self) -> bool:
        """TPROXY (и локальная доставка помеченных пакетов) нужен для LAN, для самой
        машины без TUN и для устройств tailnet, выходящих в интернет через шлюз."""
        return self.capture_lan or (self.capture_local and not self.tun) or self.ts_exit

    @property
    def ts_forward(self) -> bool:
        """Правила форвардинга выходного узла (tailscale0 → интернет)."""
        return self.ts_exit or self.ts_block

    @property
    def prerouting(self) -> bool:
        """Цепочка prerouting нужна для TPROXY и для метки контейнеров."""
        return self.tproxy or bool(self.containers)

    @property
    def prerouting6(self) -> bool:
        return self.capture6 and not self.tun

    @property
    def empty(self) -> bool:
        """Правил нет: ни LAN (форвардинг), ни перехвата, ни блокировки."""
        return (
            not self.lan_if and not self.capture
            and not self.block_local and not self.block_containers and not self.ts_forward
        )


def time_service_uids() -> tuple[int, ...]:
    """uid пользователей службы времени, которые есть в системе: nft не загрузит
    правило с именем несуществующего пользователя, поэтому в текст идут числа."""
    try:
        import pwd
    except ImportError:  # не POSIX: разработка и юнит-тесты
        return ()
    uids = []
    for name in TIME_USERS:
        try:
            uids.append(pwd.getpwnam(name).pw_uid)
        except KeyError:
            continue
    return tuple(uids)


def singbox_user_uid() -> int | None:
    """Dedicated, capability-free main sing-box service; absent on first install/tests."""
    try:
        import pwd

        return pwd.getpwnam("xgw-singbox").pw_uid
    except (ImportError, KeyError):
        return None


def _singbox_skip(rules: Rules, verdict: str) -> list[str]:
    return [] if rules.singbox_uid is None else [f"meta skuid {rules.singbox_uid} {verdict}"]


def _singbox_output4(rules: Rules) -> list[str]:
    normal = _singbox_skip(rules, "return")
    if not rules.tun or rules.singbox_uid is None:
        return normal
    # After close(), the kernel can send the last ACK without the socket's UID.
    # Only a FIN from the dedicated UID can insert this local flow into the set.
    flow = "meta mark 0 ct direction original ct state established"
    arm = (f"meta skuid {rules.singbox_uid} {flow} tcp flags & (fin | syn | rst | ack) "
           f"== (fin | ack) fib daddr type unicast update @{SINGBOX_CLOSE_SET} "
           f"{{ {_CLOSE_KEY} }} ct mark set ct mark or {SINGBOX_CLOSE_CT:#x} counter return")
    tail = (f"{flow} tcp flags == ack ip frag-off & 0x3fff == 0 ip hdrlength 5 "
            f"fib daddr type unicast ct mark & {SINGBOX_CLOSE_CT:#x} != 0 "
            f"{_CLOSE_KEY} @{SINGBOX_CLOSE_SET} "
            f"jump {SINGBOX_ACK_CHAIN}")
    return [arm, *normal, tail]


def _nfq_generated_skip(rules: Rules, verdict: str) -> list[str]:
    # nfqws2 adds its bit to the original mark. Exact mark_bypass no longer matches.
    # Preserve it before capture rewrites the mark and routes the copy back to Xray.
    return [] if rules.engine_queue is None else [
        f"meta mark & {nfqws2.FAKE_MARK:#x} == {nfqws2.FAKE_MARK:#x} {verdict}"
    ]


def _approve(rule: str) -> str:
    """Approve exactly this direct path, retaining every other conntrack mark bit."""
    predicate, verdict = rule.rsplit(" ", 1)
    return f"{predicate} {_GUARD_APPROVE} {verdict}"


def build_rules(
    cfg: Config, *, capture: bool, blocked: bool = False,
    time_uids: tuple[int, ...] | None = None,
    tailscale: bool = False, xray_down: bool = False, tailnet: bool = False,
    ts_fallback: bool = False, geoip: Path | None = None, fp_peers: tuple[str, ...] = (),
    conncheck: tuple[tuple[str, ...], int] = ((), 80),
    proc_sys: Path = sysctl.PROC_SYS,
    engine_selected: bool = True,
    engine_xray_uid: int | None = None,
) -> tuple[Rules, list[str]]:
    """Параметры правил из конфига. capture=False — перехват снят (обычный роутер);
    blocked=True — перехвата нет, и то, что он вёл бы в Xray, закрыто (режим blocked).
    tailscale — исключения Т1 для tailscaled (он работает, а машина перехватывается);
    xray_down — Xray не отвечает (для route = "vpn"); tailnet — tailscaled работает
    (выходной узел); ts_fallback — DERP напрямую не отвечает, и tailscaled идёт через Xray
    и при route = "direct" (ТЗ R4b); geoip — geoip.dat Xray для набора direct4 (Ф6; None —
    без разгрузки)."""
    capture = capture and not blocked
    warnings: list[str] = []
    name = cfg.network.lan_if.strip()
    lan_if = lan.lan_interface(cfg)
    direct: tuple[str, ...] = ()
    direct_lan: tuple[str, ...] = ()
    direct_local = False
    if capture and geoip is not None and not kernel_direct_reason(cfg):
        direct_lan = tuple(cfg.managed.kernel_devices) if lan_if and cfg.capture.lan else ()
        direct_local = cfg.routing.kernel_direct and (
            cfg.capture.local or containers_wanted(cfg))
        if direct_lan or direct_local:
            direct, direct_warnings = direct_networks(cfg, geoip)
            warnings.extend(direct_warnings)
        if not direct:
            direct_lan, direct_local = (), False
    if name and not lan_if:
        warnings.append(f"network.lan_if={name!r}: недопустимое имя интерфейса — LAN не настроен")
    wan_name = cfg.network.wan_if.strip()
    wan_if = lan.wan_interface(cfg)
    if wan_name and not wan_if:
        warnings.append(f"network.wan_if={wan_name!r}: недопустимое имя интерфейса — пропущено")

    networks: list[ipaddress.IPv4Network] = []
    networks6: list[ipaddress.IPv6Network] = []
    for item in [*cfg.capture.reserved_cidrs, "127.0.0.0/8", "::1/128"]:
        try:
            network = ipaddress.ip_network(item.strip(), strict=False)
        except ValueError:
            warnings.append(f"capture.reserved_cidrs: «{item}» — не сеть; пропущено")
            continue
        (networks if network.version == 4 else networks6).append(network)
    proxy6 = cfg.network.ipv6_proxy
    for item in cfg.capture.exclude_cidrs:
        try:
            network = ipaddress.ip_network(item.strip(), strict=False)
        except ValueError:
            warnings.append(f"capture.exclude_cidrs: «{item}» — не сеть; пропущено")
            continue
        if isinstance(network, ipaddress.IPv4Network):
            networks.append(network)
        elif proxy6:
            networks6.append(network)
        else:
            warnings.append(
                f"capture.exclude_cidrs: «{item}» — сеть IPv6, а IPv6 не проксируется "
                "(network.ipv6 = off); пропущено"
            )
    reserved = tuple(str(network) for network in ipaddress.collapse_addresses(networks))
    reserved6 = tuple(str(network) for network in ipaddress.collapse_addresses(networks6))

    bypass: list[str] = []
    if lan_if:
        bypass, bypass_warnings = lan.bypass_addresses(cfg)
        warnings.extend(bypass_warnings)

    strict_lan_dns = bool(lan_if) and cfg.dns.protection == "strict"
    dns_direct = _dns_direct(cfg) if lan_if and not strict_lan_dns else ""
    if lan_if and not strict_lan_dns and not dns_direct:
        warnings.append(
            "dns.direct_servers пуст: устройствам в обход VPN и всей сети после "
            "xgw disable некому отвечать на DNS-запросы к шлюзу"
        )
    observe_synack = cfg.zapret2.selected_enabled and cfg.zapret2.observe_synack
    reply_packets = cfg.zapret2.observe_reply_packets if capture and observe_synack else 0
    if reply_packets and not sysctl.conntrack_accounting(proc_sys):
        # An nft counter expression would enable accounting even on a check-only load.
        # Require existing accounting; the SYN/ACK-only path remains available.
        warnings.append("zapret2: входящий диапазон требует nf_conntrack_acct=1")
        reply_packets = 0
    engine_queue = None
    if (capture and engine_selected and nfqws2.enabled(cfg)
            and nfqws2.find_installation(cfg) is not None):
        if engine_xray_uid is None:
            engine_xray_uid = nfqws2.xray_user_uid()
        if engine_xray_uid is None:
            warnings.append("Engine: очередь отключена, требуется отдельная учётная запись xray")
        elif sysctl.conntrack_accounting(proc_sys):
            engine_queue = cfg.zapret2.engine_queue
        else:
            warnings.append("Engine: очередь отключена, требуется nf_conntrack_acct=1")
    return (
        Rules(
            lan_if=lan_if,
            wan_if=wan_if,
            capture_lan=capture and cfg.capture.lan and bool(lan_if),
            capture_local=capture and cfg.capture.local,
            tproxy_port=cfg.capture.tproxy_port,
            mark_proxy=cfg.capture.mark_proxy,
            mark_bypass=cfg.capture.mark_bypass,
            reserved=reserved,
            bypass=tuple(bypass),
            forward_icmp=cfg.capture.forward_icmp,
            dns_direct=dns_direct,
            strict_lan_dns=strict_lan_dns,
            time_uids=time_service_uids() if time_uids is None else time_uids,
            capture6=capture and cfg.capture.local and proxy6,
            reserved6=reserved6,
            tun=capture and cfg.capture.local and cfg.capture.tun,
            tun_name=cfg.capture.tun_name,
            containers=CONTAINER_IFS if capture and containers_wanted(cfg) else (),
            mark_containers=cfg.capture.mark_containers,
            blocked=blocked,
            block_lan=blocked and cfg.capture.lan and bool(lan_if),
            block_local=blocked and cfg.capture.local,
            block_containers=CONTAINER_IFS if blocked and containers_wanted(cfg) else (),
            v6_guard=cfg.capture.local and (blocked or not proxy6),
            tailscale=tailscale,
            # Без перехвата (снят, blocked) через Xray tailscaled идти некуда.
            ts_direct=(cfg.tailscale.route != "vpn" and not ts_fallback) or xray_down
            or not capture,
            ts_exit=tailnet and capture,
            ts_block=tailnet and blocked,
            ts_exit_direct=tuple(cfg.managed.tailscale_direct) if tailnet else (),
            block_quic=capture and cfg.network.effective_quic_mode == "reject",
            direct4=direct,
            direct_lan=direct_lan,
            direct_local=direct_local,
            rustdesk_capture=bool(direct) and cfg.zapret2.mode == "selective"
            and cfg.free_pool.mode != "on",
            free_pool=cfg.free_pool.mode != "off",
            fp_peers=fp_peers if cfg.free_pool.mode != "off" else (),
            singbox_uid=singbox_user_uid(),
            conncheck4=conncheck[0] if capture or blocked else (),
            conncheck_port=conncheck[1],
            zapret2_queue=(cfg.zapret2.queue_num
                           if cfg.zapret2.selected_enabled else None),
            zapret2_observe_synack=observe_synack,
            zapret2_reply_packets=reply_packets,
            engine_queue=engine_queue,
            engine_xray_uid=engine_xray_uid,
        ),
        warnings,
    )


def kernel_direct_reason(cfg: Config) -> str:
    """Почему российские адреса не идут ядром мимо Xray ни у кого; пусто — у кого включено,
    у того идут."""
    if not cfg.routing.kernel_direct and not cfg.managed.kernel_devices:
        return "выключено"
    return kernel_direct_blocker(cfg)


def kernel_direct_blocker(cfg: Config) -> str:
    """Что мешает разгрузке, даже если её включить (панель отказывает с этим текстом);
    пусто — ничего."""
    if cfg.routing.proxy_domains:
        return ("в routing.proxy_domains есть домены — с российским адресом они ушли бы мимо "
                "VPN")
    if not cfg.routing.direct_ips:
        return "routing.direct_ips пуст"
    return ""


def direct_networks(cfg: Config, geoip: Path) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Сети IPv4 из routing.direct_ips для набора direct4 и предупреждения. geoip:<страна> —
    из geoip.dat Xray, адреса и сети — как есть. Чего ядру не передать (geoip:private —
    частные сети и так мимо Xray; IPv6; geoip:!…, ext:…), остаётся в Xray: в ядро идёт только
    то, что Xray и так отправил бы напрямую. Правила собираются на каждом шаге демона, а
    geoip.dat меняется редко — итог помнится до смены файла или списка."""
    try:
        info = geoip.stat()
        stamp: tuple[int, int] | None = (info.st_mtime_ns, info.st_size)
    except OSError:
        stamp = None
    return _direct_networks(tuple(cfg.routing.direct_ips), str(geoip), stamp)


@functools.lru_cache(maxsize=4)
def _direct_networks(
    entries: tuple[str, ...], geoip: str, _stamp: tuple[int, int] | None,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    networks: list[ipaddress.IPv4Network] = []
    warnings: list[str] = []
    for entry in entries:
        item = entry.strip()
        kept = f"«{item}» остаётся в Xray"
        if item.lower().startswith("geoip:"):
            code = item[len("geoip:"):]
            if code.lower() == "private":
                continue
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", code):
                warnings.append(f"routing.direct_ips: ядру не передать — {kept}")
                continue
            try:
                found = geodat.cidrs(Path(geoip), code)
            except geodat.GeoError as exc:
                warnings.append(f"российские адреса мимо Xray: {exc} — {kept}")
                continue
            if not found:
                warnings.append(f"routing.direct_ips: такой страны в geoip.dat нет — {kept}")
            networks.extend(found)
            continue
        try:
            network = ipaddress.ip_network(item, strict=False)
        except ValueError:
            warnings.append(f"routing.direct_ips: ядру не передать — {kept}")
            continue
        if isinstance(network, ipaddress.IPv4Network):
            networks.append(network)
    collapsed = list(ipaddress.collapse_addresses(networks))
    total = sum(network.num_addresses for network in collapsed)
    if total > DIRECT_MAX:
        return (), (f"российские адреса мимо Xray не включены: в routing.direct_ips {total} "
                    "адресов — больше четверти IPv4",)
    return tuple(str(network) for network in collapsed), tuple(warnings)


def direct_digest(networks: tuple[str, ...], local: bool = False,
                  rustdesk: bool = False) -> str:
    """Отпечаток набора direct4 и разгрузки самой машины (local): по нему сверка
    (Capture.loaded) видит, что загружено не то (сменились geoip.dat или direct_ips,
    переключили машину), не разбирая тысячи сетей вывода nft."""
    text = "\n".join(networks) + ("\nlocal" if local else "")
    if rustdesk:
        text += f"\nrustdesk:{zapret2.RUSTDESK_TCP}:{zapret2.RUSTDESK_UDP}"
    return hashlib.sha256(text.encode("ascii")).hexdigest()[:16]


def has_set(text: str, name: str) -> bool:
    """В тексте `nft list table` есть набор name."""
    return re.search(rf"^\s*set {name} \{{", text, flags=re.MULTILINE) is not None


def containers_wanted(cfg: Config) -> bool:
    """Перехват контейнеров включён в конфиге (сам перехват — тоже)."""
    return cfg.capture.containers and (cfg.capture.lan or cfg.capture.local)


def _dns_direct(cfg: Config) -> str:
    """Первый из direct_servers, записанный адресом IPv4 (с портом или без). Запись DoH
    («https://77.88.8.8/dns-query») даёт его адрес и порт 53: правило DNAT шлёт туда обычный
    DNS тех, кого Xray не обслуживает (bypass_hosts, сеть после xgw disable)."""
    for entry in cfg.dns.direct_servers:
        entry = entry.strip()
        if "://" in entry:
            entry = urlsplit(entry).hostname or ""
        address, sep, port = entry.rpartition(":")
        if not (sep and port.isdigit()):
            address, port = entry.strip(), ""
        try:
            ipaddress.IPv4Address(address)
        except ValueError:
            continue
        return f"{address}:{port}" if port and port != "53" else address
    return ""


# --- текст правил ---------------------------------------------------------------


def _set(
    name: str, elements: tuple[str, ...], kind: str = "ipv4_addr", *, interval: bool = True,
) -> list[str]:
    """Набор адресов. interval — для сетей; набор отдельных адресов — без него: nft склеил бы
    соседние адреса в диапазон, и сверка с загруженным (set_elements) не сошлась бы."""
    lines = [f"set {name} {{", f"    type {kind}", *(["    flags interval"] if interval else [])]
    if elements:
        lines.append("    elements = { " + ", ".join(elements) + " }")
    lines.append("}")
    return lines


FP_SET = "fp_peers"
FP_IFS = "fpv*"
FP_NET = "10.250.0.0/16"


def _fp_set(rules: Rules) -> list[str]:
    """Набор серверов бесплатного пула: «адрес . протокол . порт» (элементы кладёт демон —
    `nft add element`, и они же — из /run/xgw/fp/peers.json при полной перезагрузке)."""
    lines = [f"set {FP_SET} {{", "    type ipv4_addr . inet_proto . inet_service"]
    if rules.fp_peers:
        lines.append("    elements = { " + ", ".join(rules.fp_peers) + " }")
    lines.append("}")
    return lines


def _fp_forward() -> list[str]:
    """Форвардинг из пространств имён агентов туннелей — первым в цепочке, раньше правила
    «чужой форвардинг» (иначе fpv* → WAN прошёл бы им): только к серверу из fp_peers и ответы
    обратно; остальное из fpv* и в fpv* — сброс."""
    return [
        _approve(f'iifname "{FP_IFS}" ip daddr . meta l4proto . th dport @{FP_SET} counter accept'),
        f'iifname "{FP_IFS}" counter drop',
        f'oifname "{FP_IFS}" ct state established,related accept',
        f'oifname "{FP_IFS}" counter drop',
    ]


def _fp_masquerade() -> str:
    return f'ip saddr {FP_NET} oifname != "{FP_IFS}" counter masquerade'


def _ts_set(rules: Rules) -> list[str]:
    """Набор ts_direct: метка tailscaled в нём — его сокеты идут мимо Xray."""
    lines = [f"set {TS_SET} {{", "    type mark"]
    if rules.ts_direct:
        lines.append(f"    elements = {{ {TS_MARK} }}")
    lines.append("}")
    return lines


def _ts_skip(verdict: str) -> list[str]:
    """Сокеты tailscaled из набора ts_direct (К1) и всё, что уходит в tailscale0, — в том
    числе DNS к MagicDNS 100.100.100.100 (К2): мимо перехвата."""
    return [
        f"meta mark and {TS_MASK} @{TS_SET} {verdict}",
        f'oifname "{ts.INTERFACE}" {verdict}',
    ]


def _ts_exit_forward(rules: Rules, reject: str) -> list[str]:
    """Форвардинг выходного узла: в частные сети (LAN по маршрутам подсети) и устройства
    «напрямую» — можно, ICMP — как у LAN; остальное (в режиме on сюда доходит только то, что
    не TCP и не UDP; в blocked — всё) — отбивается."""
    lines = [
        f'iifname "{ts.INTERFACE}" ip daddr @reserved4 accept',
        _approve(f'iifname "{ts.INTERFACE}" ip saddr @{TS_EXIT_SET} counter accept'),
    ]
    if rules.forward_icmp and rules.ts_exit:
        lines.append(f'iifname "{ts.INTERFACE}" meta l4proto icmp counter accept')
    lines.append(f'iifname "{ts.INTERFACE}" {reject}')
    return lines


def _ts_exit_masquerade() -> str:
    """Устройства «напрямую» выходят адресом шлюза: маскарадинг tailscaled (netfilter) может
    быть выключен кнопкой К5."""
    return (f'iifname "{ts.INTERFACE}" oifname != "{ts.INTERFACE}" ip saddr @{TS_EXIT_SET} '
            "ip daddr != @reserved4 counter masquerade")


# QUIC (HTTP/3) в интернет: UDP на порт 443 не в частные сети. Правило отбивает его ICMP «порт
# недоступен» (ТЗ R2: icmpx port-unreachable; в таблице семейства ip — icmp).
QUIC_MATCH = "udp dport 443 ip daddr != @reserved4"
QUIC_REJECT = "counter reject with icmp type port-unreachable"


def quic_loaded(text: str) -> bool:
    """В загруженной таблице есть правило против QUIC (вывод `nft list table`): строка, где
    UDP/443 отбивается. nft печатает отказ, принятый для семейства по умолчанию, коротко —
    «reject with icmp type port-unreachable» в таблице ip (и «…icmpv6…» в ip6) выводится как
    «reject». Испытание 25.10.2026: проверка искала «port-unreachable», не находила его, и
    демон перезагружал правила каждые 30–40 с."""
    return any(
        "udp dport 443" in line and re.search(r"\breject\b", line)
        for line in text.splitlines()
    )


def _chain(name: str, header: str, rules: list[str]) -> list[str]:
    return [f"chain {name} {{", f"    {header}", *(f"    {rule}" for rule in rules), "}"]


def _lan_dns_match(rules: Rules) -> str:
    return f'iifname "{rules.lan_if}" meta l4proto {{ tcp, udp }} th dport 53'


def _dns_closed(rules: Rules) -> list[list[str]]:
    """Строгий режим сохраняет запрет открытого DNS для LAN и при выключении Xray."""
    if not rules.strict_lan_dns or rules.capture_lan:
        return []
    return [_chain("dns_closed", "type filter hook prerouting priority mangle; policy accept;",
                   [f"{_lan_dns_match(rules)} counter drop"])]


def render(rules: Rules) -> str:
    """Текст для `nft -f`: полная замена таблицы `ip xgw`. Пусто — таблица не нужна."""
    if rules.empty:
        return ""
    if rules.blocked:
        return _table("ip", TABLE, _blocked_blocks(rules))
    lan_if, proxy, bypass = rules.lan_if, f"{rules.mark_proxy:#x}", f"{rules.mark_bypass:#x}"
    out = f'oifname "{rules.wan_if}"' if rules.wan_if else f'oifname != "{lan_if}"'
    blocks: list[list[str]] = [_set("reserved4", rules.reserved), *_dns_closed(rules)]
    if lan_if:
        blocks.append(_set("bypass4", rules.bypass))
    if rules.ts4:
        blocks.append(_ts_set(rules))
    if rules.ts_forward:
        blocks.append(_set(TS_EXIT_SET, rules.ts_exit_direct, interval=False))
    if rules.direct4:
        blocks.append(_set(DIRECT_SET, rules.direct4))
    if rules.direct_lan:
        blocks.append(_set(DIRECT_LAN_SET, rules.direct_lan, interval=False))
    if rules.free_pool:
        blocks.append(_fp_set(rules))
    # Российские адреса (Ф6) — мимо Xray; DNS к ним перехватывается, как всякий.
    # Offloading GeoIP networks must not split RustDesk TCP and UDP across
    # the ISP and the VPN. Let Xray enforce the same policy for host and LAN.
    ports = (f"tcp dport != {{ 53, {zapret2.RUSTDESK_TCP} }}",
             f"udp dport != {{ 53, {zapret2.RUSTDESK_UDP} }}") if rules.rustdesk_capture else (
        "th dport != 53",)
    to_direct = [_approve(f"ip daddr @{DIRECT_SET} {match} return") for match in ports]
    direct = to_direct if rules.direct_local else []
    from_direct = f"ip saddr @{DIRECT_LAN_SET} ip daddr @{DIRECT_SET}"

    tproxy = (
        "meta l4proto { tcp, udp } counter "
        f"tproxy to 127.0.0.1:{rules.tproxy_port} meta mark set {proxy} accept"
    )
    if rules.prerouting:
        if rules.containers:
            # Обычная цепочка (без hook) — раньше prerouting, который в неё переходит.
            blocks.append([
                "chain containers {",
                "    meta l4proto != { tcp, udp } return",
                # Ответы опубликованных портов контейнеров (docker run -p) — не в Xray.
                "    ct direction reply return",
                "    fib daddr type local return",
                "    ip daddr @reserved4 th dport != 53 return",
                *(f"    {rule}" for rule in direct),
                f"    meta l4proto {{ tcp, udp }} counter meta mark set {rules.mark_containers:#x}",
                "}",
            ])
        sources = ([f'"{lan_if}"'] if rules.capture_lan else []) + (
            ['"lo"'] if rules.capture_local and not rules.tun else []
        ) + ([f'"{ts.INTERFACE}"'] if rules.ts_exit else [])
        prerouting = [f'iifname "{name}" goto containers' for name in rules.containers]
        if sources:
            only = sources[0] if len(sources) == 1 else "{ " + ", ".join(sources) + " }"
            prerouting += [
                f"iifname != {only} return",  # входящие из интернета в Xray не попадают
                "meta l4proto != { tcp, udp } return",
            ]
            if rules.capture_local and not rules.tun:
                # На lo перехватывается только то, что пометила цепочка output.
                prerouting.append(f'iifname "lo" meta mark != {proxy} return')
            if rules.capture_lan:
                if rules.strict_lan_dns:
                    # До bypass4. Если у TPROXY нет сокета, nft продолжит со следующего
                    # правила. Закрываем этот случай до DNAT и разрешений для обхода.
                    dns = _lan_dns_match(rules)
                    prerouting += [
                        f"{dns} counter tproxy to 127.0.0.1:{rules.tproxy_port} "
                        f"meta mark set {proxy} accept",
                        f"{dns} counter drop",
                    ]
                prerouting.append("ip saddr @bypass4 return")
            if rules.ts_exit:
                # Из tailnet — только интернет-трафик устройств, выбравших шлюз выходным узлом.
                prerouting += [
                    f'iifname "{ts.INTERFACE}" ip saddr != {ts.CGNAT} return',
                    f'iifname "{ts.INTERFACE}" ip saddr @{TS_EXIT_SET} return',
                ]
            prerouting += [
                # Сам шлюз и частные сети — мимо Xray; DNS (порт 53) перехватывается всегда.
                "fib daddr type local th dport != 53 return",
                "ip daddr @reserved4 th dport != 53 return",
            ]
            if rules.capture_lan and rules.direct_lan:
                # Устройства с разгрузкой — к российским адресам напрямую: их пропустит forward.
                # Машина сюда с ними не доходит (output их не метит), tailnet — через Xray.
                prerouting.extend(f'iifname "{lan_if}" ip saddr @{DIRECT_LAN_SET} {rule}'
                                  for rule in to_direct)
            if rules.block_quic and (rules.capture_lan or rules.ts_exit):
                # QUIC устройств — не в Xray: его отобьёт forward (reject в prerouting нельзя).
                # QUIC самой машины сюда не доходит: его отбивает loopback_guard ещё на выходе.
                prerouting.append(f"{QUIC_MATCH} return")
            prerouting.append(tproxy)
        blocks.append(
            _chain(
                "prerouting",
                "type filter hook prerouting priority mangle; policy accept;",
                prerouting,
            )
        )
    if rules.capture_local:
        if rules.tun and rules.singbox_uid is not None:
            blocks.append([f"set {SINGBOX_CLOSE_SET} {{", f"    type {_CLOSE_TYPE}",
                           "    flags dynamic,timeout", "    timeout 2m", "    size 4096", "}"])
            # A fixed IPv4 header plus the TCP header must account for the entire packet.
            # Use scalar matches so listing the rule needs no anonymous concatenation.
            blocks.append(_chain(SINGBOX_ACK_CHAIN, "", [
                f"tcp doff {words} ip length {20 + 4 * words} "
                f"counter meta mark set {bypass} accept"
                for words in range(5, 16)
            ]))
        output = [
            *_nfq_generated_skip(rules, "return"),
            f"meta mark {bypass} return",  # сокеты Xray и прямые запросы XGW
            *_singbox_output4(rules),
            *(_ts_skip("return") if rules.ts4 else []),
            "ct direction reply return",  # ответы на входящие соединения (SSH на шлюз)
            f"meta mark {zapret2.MARKS} return",  # отдельный барьер в xgw_guard
            "meta l4proto != { tcp, udp } return",
            "fib daddr type local return",
            "ip daddr @reserved4 th dport != 53 return",
            *direct,
            "udp sport 68 return",  # DHCP-клиент WAN
        ]
        for uid in rules.time_uids:
            output.append(f"meta skuid {uid} udp dport 123 return")
            output.append(f"meta skuid {uid} tcp dport {NTS_KE_PORT} return")
        output.append(f"meta l4proto {{ tcp, udp }} counter meta mark set {proxy}")
        blocks.append(
            _chain("output", "type route hook output priority mangle; policy accept;", output)
        )

    if rules.capture:
        # Сниффинг подставляет в соединение имя из запроса, а outbound direct
        # разрешает его сам: имя из direct_domains, указывающее на 127.0.0.1, привело
        # бы Xray к службам самого шлюза. Сокеты direct помечены mark_bypass —
        # к loopback с этой меткой не пускаем. Свои запросы к loopback XGW шлёт без
        # метки (marknet.connect_marked), остальные сокеты Xray к нему не ходят.
        guard = [f"meta mark {bypass} ip daddr 127.0.0.0/8 counter reject"]
        if rules.singbox_uid is not None:
            guard.append(f"meta skuid {rules.singbox_uid} ct direction original "
                         "ip daddr 127.0.0.0/8 counter reject")
        if rules.block_quic and rules.capture_local:
            # QUIC самой машины: метку перехвата цепочка output ставит только тому, что ушло
            # бы в Xray, — соединения Xray, sing-box и tailscaled здесь не встречаются.
            guard.append(f"meta mark {proxy} {QUIC_MATCH} {QUIC_REJECT}")
        blocks.append(
            _chain(
                "loopback_guard",
                "type filter hook output priority filter; policy accept;",
                guard,
            )
        )

    ts_reject = "counter reject with icmp type admin-prohibited"
    if rules.ts_exit and not lan_if:
        quic = [
            f'iifname "{ts.INTERFACE}" {QUIC_MATCH} ip saddr != @{TS_EXIT_SET} {QUIC_REJECT}'
        ] if rules.block_quic else []
        blocks.append(_chain(
            "forward", "type filter hook forward priority filter; policy accept;",
            [*(_fp_forward() if rules.free_pool else []), *quic,
             *_ts_exit_forward(rules, ts_reject)],
        ))
        blocks.append(_chain(
            "postrouting", "type nat hook postrouting priority srcnat; policy accept;",
            [_ts_exit_masquerade(), *([_fp_masquerade()] if rules.free_pool else [])],
        ))
    elif rules.free_pool and not lan_if:
        # Только эта машина, без выходного узла: своей цепочки форвардинга иначе нет.
        blocks.append(_chain(
            "forward", "type filter hook forward priority filter; policy accept;",
            _fp_forward(),
        ))
        blocks.append(_chain(
            "postrouting", "type nat hook postrouting priority srcnat; policy accept;",
            [_fp_masquerade()],
        ))
    if lan_if:
        if rules.dns_direct:
            # DNS-запрос к самому шлюзу от тех, кого Xray не обслуживает, уходит на
            # прямой резолвер: dnsmasq DNS не отвечает (port=0).
            who = "ip saddr @bypass4 " if rules.capture_lan else ""
            blocks.append(
                _chain(
                    "dns_direct",
                    "type nat hook prerouting priority dstnat; policy accept;",
                    [
                        f'iifname "{lan_if}" {who}meta l4proto {{ tcp, udp }} th dport 53 '
                        f"fib daddr type local counter dnat to {rules.dns_direct}"
                    ],
                )
            )
        quic: list[str] = []
        if rules.block_quic and rules.capture_lan:
            if rules.direct_lan:
                # QUIC устройств с разгрузкой к российским адресам (Ф6) идёт напрямую, как
                # через обычный роутер: отбой нужен только трафику через Xray (дробление
                # ClientHello). Одним правилом отбоя «кроме устройства и сети» не сказать.
                quic.append(_approve(
                    f'iifname "{lan_if}" {out} {from_direct} udp dport 443 counter accept'))
            quic.append(f'iifname "{lan_if}" {QUIC_MATCH} ip saddr != @bypass4 {QUIC_REJECT}')
        if rules.block_quic and rules.ts_exit:
            quic.append(
                f'iifname "{ts.INTERFACE}" {QUIC_MATCH} ip saddr != @{TS_EXIT_SET} {QUIC_REJECT}'
            )
        forward = [
            # Бесплатный пул: агенты туннелей — только к своим серверам (раньше «чужого»).
            *(_fp_forward() if rules.free_pool else []),
            # QUIC устройств сети и tailnet — отбить сразу: браузер уйдёт на TCP/443.
            *quic,
            # Выходной узел tailnet — раньше «чужого форвардинга» (tailscale0 — не LAN).
            *(_ts_exit_forward(rules, ts_reject) if rules.ts_exit else []),
            # Контейнеры → TUN: MSS по MTU маршрута в TUN — до правила «чужой форвардинг»,
            # иначе их SYN туда не дошёл бы (п. 1.3 рекомендаций к аудиту 0.1.18). При MTU TUN
            # 1500 (net/tun.py) MSS не меняется; правило — на случай другого MTU.
            *([f'oifname "{rules.tun_name}" tcp flags syn tcp option maxseg size set rt mtu']
              if rules.containers and rules.tun_name else []),
            # Чужой форвардинг (Docker, libvirt) — не наше дело.
            f'iifname != "{lan_if}" oifname != "{lan_if}" accept',
            "tcp flags syn tcp option maxseg size set rt mtu",  # PPPoE у провайдера
            "ct state established,related accept",
        ]
        if rules.capture_lan:
            forward.append(_approve(f'iifname "{lan_if}" {out} ip saddr @bypass4 counter accept'))
            if rules.direct_lan:
                prefix = f'iifname "{lan_if}" {out} {from_direct}'
                if rules.rustdesk_capture:
                    forward.extend(_approve(f"{prefix} {match} counter accept") for match in ports)
                else:
                    forward.append(_approve(f"{prefix} counter accept"))
            if rules.forward_icmp:
                forward.append(f'iifname "{lan_if}" {out} meta l4proto icmp counter accept')
        else:
            forward.append(f'iifname "{lan_if}" {out} counter accept')
        blocks.append(
            _chain("forward", "type filter hook forward priority filter; policy drop;", forward)
        )
        blocks.append(
            _chain(
                "postrouting",
                "type nat hook postrouting priority srcnat; policy accept;",
                [f'iifname "{lan_if}" {out} counter masquerade',
                 *([_ts_exit_masquerade()] if rules.ts_exit else []),
                 *([_fp_masquerade()] if rules.free_pool else [])],
            )
        )

    return _table("ip", TABLE, blocks)


def _table(family: str, name: str, blocks: list[list[str]]) -> str:
    """Полная замена таблицы одной транзакцией: «создать, удалить, создать»."""
    lines = [f"table {family} {name}", f"delete table {family} {name}", f"table {family} {name} {{"]
    for index, block in enumerate(blocks):
        if index:
            lines.append("")
        lines.extend(f"    {line}" for line in block)
    lines.append("}")
    return "\n".join(lines) + "\n"


def _blocked_blocks(rules: Rules) -> list[list[str]]:
    """`ip xgw` в режиме blocked: перехвата нет, и мимо VPN уходит только то, что ушло бы
    мимо него и при включённом перехвате, — сокеты Xray (метка mark_bypass), служебное
    машины (DHCP-клиент, время), связь с самим шлюзом и LAN, устройства из bypass_hosts.
    Остальное отбивается сразу (reject), а не висит до таймаута."""
    lan_if, bypass = rules.lan_if, f"{rules.mark_bypass:#x}"
    out = f'oifname "{rules.wan_if}"' if rules.wan_if else f'oifname != "{lan_if}"'
    reject = "counter reject with icmp type admin-prohibited"
    blocks: list[list[str]] = [_set("reserved4", rules.reserved), *_dns_closed(rules)]
    if lan_if:
        blocks.append(_set("bypass4", rules.bypass))
    if rules.block_containers:
        blocks.append(_set("bypass_containers", ()))  # [capture] containers_bypass — Ф4
    if rules.ts_block:
        blocks.append(_set(TS_EXIT_SET, rules.ts_exit_direct, interval=False))
    if rules.free_pool:
        blocks.append(_fp_set(rules))
    if rules.block_local:
        output = [
            f"meta mark {bypass} ip daddr 127.0.0.0/8 counter reject",
            *([f"meta skuid {rules.singbox_uid} ct direction original "
               "ip daddr 127.0.0.0/8 counter reject"]
              if rules.singbox_uid is not None else []),
            'oifname "lo" accept',
            f"meta mark {bypass} accept",  # сокеты Xray/sing-box и прямые запросы XGW
            *_singbox_skip(rules, "accept"),
            # tailscaled — всегда, а не по набору ts_direct (К3): при route = "vpn" и
            # здоровом Xray перехвата в blocked нет, и Tailscale не ходил бы никуда.
            *([f"meta mark and {TS_MASK} == {TS_MARK} accept",
               f'oifname "{ts.INTERFACE}" accept'] if rules.ts4 else []),
            "ct direction reply accept",  # ответы на входящие (SSH на шлюз, панель)
            "fib daddr type local accept",
            "ip daddr @reserved4 meta l4proto != { tcp, udp } accept",  # ping в LAN и т. п.
            "ip daddr @reserved4 th dport != 53 accept",  # LAN, link-local, multicast
            "udp sport 68 udp dport 67 accept",  # DHCP-клиент WAN
        ]
        for uid in rules.time_uids:
            output.append(f"meta skuid {uid} udp dport 123 accept")
            output.append(f"meta skuid {uid} tcp dport {NTS_KE_PORT} accept")
        output += ["meta l4proto tcp counter reject with tcp reset", reject]
        blocks.append(_chain(
            "block_output", "type filter hook output priority filter; policy accept;", output
        ))
    forward: list[str] = _fp_forward() if rules.free_pool else []
    if rules.ts_block:
        # Выходной узел: перехвата нет — в интернет только устройства «напрямую».
        forward += _ts_exit_forward(rules, reject)
    # Контейнеры: в режиме on их уводит в TUN цепочка containers, а здесь её нет — без этих
    # правил мост → WAN прошёл бы правилом «чужой форвардинг» ниже. Между мостами, в частные
    # сети (как и в режиме on) и ответы опубликованных портов (ct reply) — можно.
    bridges = " ".join(f'oifname != "{name}"' for name in rules.block_containers)
    for name in rules.block_containers:
        forward.append(_approve(
            f'iifname "{name}" {bridges} ip saddr @bypass_containers counter accept'))
        forward.append(
            f'iifname "{name}" {bridges} ct direction original ip daddr != @reserved4 '
            f"ip saddr != @bypass_containers {reject}"
        )
    if lan_if:
        forward += [
            f'iifname != "{lan_if}" oifname != "{lan_if}" accept',  # libvirt и т. п.
            "tcp flags syn tcp option maxseg size set rt mtu",
        ]
        if rules.block_lan:
            forward += [
                # Установленные соединения — только у тех, кому обход разрешён: сессии,
                # открытые при снятом перехвате, по записи conntrack не доживают.
                _approve(f'iifname "{lan_if}" ip saddr @bypass4 '
                         'ct state established,related accept'),
                f'oifname "{lan_if}" ip daddr @bypass4 ct state established,related accept',
                _approve(f'iifname "{lan_if}" {out} ip saddr @bypass4 counter accept'),
                # TCP — сбросом: и открытая раньше сессия обрывается сразу, а не висит.
                f'iifname "{lan_if}" meta l4proto tcp counter reject with tcp reset',
                f'iifname "{lan_if}" {reject}',
            ]
        else:  # LAN в конфиге не перехватывается — и в режиме on он ходит напрямую
            forward += [
                "ct state established,related accept",
                f'iifname "{lan_if}" {out} counter accept',
            ]
    if forward:
        policy = "drop" if lan_if else "accept"
        blocks.append(_chain(
            "forward", f"type filter hook forward priority filter; policy {policy};", forward
        ))
    if (rules.ts_block or rules.free_pool) and not lan_if:
        blocks.append(_chain(
            "postrouting", "type nat hook postrouting priority srcnat; policy accept;",
            [*([_ts_exit_masquerade()] if rules.ts_block else []),
             *([_fp_masquerade()] if rules.free_pool else [])],
        ))
    if lan_if:
        if rules.dns_direct:
            who = "ip saddr @bypass4 " if rules.block_lan else ""
            blocks.append(_chain(
                "dns_direct",
                "type nat hook prerouting priority dstnat; policy accept;",
                [f'iifname "{lan_if}" {who}meta l4proto {{ tcp, udp }} th dport 53 '
                 f"fib daddr type local counter dnat to {rules.dns_direct}"],
            ))
        blocks.append(_chain(
            "postrouting",
            "type nat hook postrouting priority srcnat; policy accept;",
            [f'iifname "{lan_if}" {out} counter masquerade',
             *([_ts_exit_masquerade()] if rules.ts_block else []),
             *([_fp_masquerade()] if rules.free_pool else [])],
        ))
    return blocks


def render6(rules: Rules) -> str:
    """`ip6 xgw6`: IPv6 из LAN и в LAN не форвардится; при ipv6 = "proxy" ещё и
    перехват IPv6 самой машины, при ipv6 = "off" — v6_guard: IPv6 машины наружу закрыт.
    Пусто — без LAN, без перехвата IPv6 и без v6_guard."""
    if not rules.lan_if and not rules.capture6 and not rules.v6_guard and not rules.ts_forward:
        return ""
    blocks: list[list[str]] = []
    if rules.ts6:
        blocks.append(_ts_set(rules))
    if rules.capture6:
        proxy, bypass = f"{rules.mark_proxy:#x}", f"{rules.mark_bypass:#x}"
        blocks.append(_set("reserved6", rules.reserved6, "ipv6_addr"))
        if rules.prerouting6:
            blocks.append(
                _chain(
                    "prerouting",
                    "type filter hook prerouting priority mangle; policy accept;",
                    [
                        'iifname != "lo" return',  # из интернета в Xray не попадает ничто
                        "meta l4proto != { tcp, udp } return",
                        f"meta mark != {proxy} return",  # на lo — только пометка из output
                        "fib daddr type local th dport != 53 return",
                        "ip6 daddr @reserved6 th dport != 53 return",
                        "meta l4proto { tcp, udp } counter "
                        f"tproxy ip6 to [::1]:{rules.tproxy_port} meta mark set {proxy} accept",
                    ],
                )
            )
        output = [
            *_nfq_generated_skip(rules, "return"),
            f"meta mark {bypass} return",  # сокеты Xray и прямые запросы XGW
            *_singbox_skip(rules, "return"),
            *(_ts_skip("return") if rules.ts6 else []),
            "ct direction reply return",  # ответы на входящие соединения (SSH на шлюз)
            *([f"meta mark {zapret2.MARKS} return"] if rules.zapret2_queue is not None else []),
            "meta l4proto != { tcp, udp } return",
            "fib daddr type local return",
            "ip6 daddr @reserved6 th dport != 53 return",
            "udp sport 546 return",  # DHCPv6-клиент
        ]
        for uid in rules.time_uids:
            output.append(f"meta skuid {uid} udp dport 123 return")
            output.append(f"meta skuid {uid} tcp dport {NTS_KE_PORT} return")
        output.append(f"meta l4proto {{ tcp, udp }} counter meta mark set {proxy}")
        blocks.append(
            _chain("output", "type route hook output priority mangle; policy accept;", output)
        )
        # То же, что loopback_guard в `ip xgw`: прямой запрос Xray не должен попасть
        # на службы самого шлюза, если имя разрешилось в ::1. И QUIC машины по IPv6.
        guard6 = [f"meta mark {bypass} ip6 daddr ::1 counter reject"]
        if rules.singbox_uid is not None:
            guard6.append(f"meta skuid {rules.singbox_uid} ct direction original "
                          "ip6 daddr ::1 counter reject")
        if rules.block_quic:
            guard6.append(
                f"meta mark {proxy} udp dport 443 ip6 daddr != @reserved6 "
                "counter reject with icmpv6 type port-unreachable"
            )
        blocks.append(
            _chain(
                "loopback_guard",
                "type filter hook output priority filter; policy accept;",
                guard6,
            )
        )
    if rules.v6_guard:
        # IPv6 машины наружу закрыт: при network.ipv6 = "off" его иначе держала бы только
        # настройка NetworkManager, а WAN может быть и не под ним. Сокеты Xray (метка),
        # служебный ICMPv6 самого ядра (ответы ND, ошибки — без метки и бывает на
        # глобальный адрес), link-local и multicast (ND, RA, DHCPv6-клиент) — можно.
        # Tailscale (К4): tailnet через tailscale0 — всегда, сокеты tailscaled — по набору
        # ts_direct: при route = "vpn" и здоровом Xray они идут по IPv4 через Xray.
        blocks.append(
            _chain(
                "v6_guard",
                "type filter hook output priority filter; policy accept;",
                [
                    f"meta mark {rules.mark_bypass:#x} ip6 daddr ::1 counter reject",
                    *([f"meta skuid {rules.singbox_uid} ct direction original "
                       "ip6 daddr ::1 counter reject"]
                      if rules.singbox_uid is not None else []),
                    'oifname "lo" accept',
                    f"meta mark {rules.mark_bypass:#x} accept",
                    *_nfq_generated_skip(rules, "accept"),
                    *_singbox_skip(rules, "accept"),
                    *(_ts_skip("accept") if rules.ts6 else []),
                    "icmpv6 type { destination-unreachable, packet-too-big, time-exceeded, "
                    "parameter-problem, nd-router-solicit, nd-router-advert, "
                    "nd-neighbor-solicit, nd-neighbor-advert } accept",
                    "ip6 daddr { fe80::/10, ff00::/8 } accept",
                    "ct direction reply accept",
                    "meta l4proto tcp counter reject with tcp reset",
                    "counter reject with icmpv6 type admin-prohibited",
                ],
            )
        )
    forward6 = [f'iifname "{rules.lan_if}" drop', f'oifname "{rules.lan_if}" drop'] if (
        rules.lan_if) else []
    if rules.ts_forward:
        # Выходной узел и IPv6: перехвата IPv6 для чужих устройств нет — отбить сразу, чтобы
        # устройство tailnet ушло на IPv4 (через Xray), а не мимо VPN.
        forward6.append(
            f'iifname "{ts.INTERFACE}" ip6 daddr != {ts.TAILNET6} '
            "counter reject with icmpv6 type admin-prohibited"
        )
    if forward6:
        blocks.append(
            _chain("forward", "type filter hook forward priority filter; policy accept;", forward6)
        )
    return _table("ip6", TABLE6, blocks)


def _nfq_blocks(rules: Rules) -> list[list[str]]:
    if rules.engine_queue is None or rules.engine_xray_uid is None:
        return []
    queue = f"counter queue num {rules.engine_queue} bypass"
    common = [
        "ct state invalid return",
        "ct direction != original return",
        f"meta mark & {nfqws2.FAKE_MARK:#x} == {nfqws2.FAKE_MARK:#x} return",
        "meta l4proto != { tcp, udp } return",
        'oifname "lo" return',
        "fib daddr type local return",
    ]
    if rules.reserved:
        common.append("ip daddr { " + ", ".join(rules.reserved) + " } return")
    if rules.reserved6:
        common.append("ip6 daddr { " + ", ".join(rules.reserved6) + " } return")
    xray = f"meta skuid {rules.engine_xray_uid} meta mark {rules.mark_bypass:#x}"
    output = [
        *common,
        # Engine profiles are selected on Xray outbounds. The dedicated sing-box
        # service has its own egress path even when a socket carries mark_bypass.
        *_singbox_skip(rules, "return"),
        f"{xray} meta l4proto tcp ct original packets 1-8 {queue}",
        f"{xray} meta l4proto udp ct original packets 1-4 {queue}",
    ]
    return [_chain(
        "nfq_output", "type filter hook output priority 90; policy accept;", output
    )]


def render_guard(rules: Rules) -> str:
    """Independent TCP/UDP egress barrier for protected paths, never an authorizer.

    A scoped capture-table/routing failure leaves this table in place. Explicit
    off/open removes it. Other forwarded networks and non-TCP/UDP keep their policy.
    Only capture rules write GUARD_CT. The optional SYN/ACK tap uses a separate ct bit.

    Host egress is checked in POSTROUTING: an OUTPUT route-chain can reroute to lo
    while the same hook's nf_hook_state.out still names the original WAN device.
    The late hook sees the actual output device. It uses drop (reject is not valid
    in POSTROUTING), and ignores forwarded packets already scoped by forward.
    """
    if not (rules.capture or rules.blocked or rules.containers or rules.ts_exit
            or rules.zapret2_queue is not None or rules.engine_queue is not None):
        return ""
    reject = ["meta l4proto tcp counter reject with tcp reset",
              "counter reject with icmpx type admin-prohibited"]
    interfaces = ['"lo"', f'"{ts.INTERFACE}"']
    if rules.tun_name:
        interfaces.append(f'"{rules.tun_name}"')
    common = [
        "meta l4proto != { tcp, udp } accept",
        "ct direction reply accept",
        'oifname { ' + ", ".join(interfaces) + ' } accept',
        "fib daddr type local accept",
    ]
    if rules.reserved:
        common.append("ip daddr { " + ", ".join(rules.reserved) + " } th dport != 53 accept")
    if rules.reserved6:
        common.append("ip6 daddr { " + ", ".join(rules.reserved6) + " } th dport != 53 accept")
    common.append(f"ct mark and {GUARD_CT:#x} != 0 accept")
    reserved_marks = not any(mark in (zapret2.MARK, zapret2.FAKE_MARK) for mark in (
        rules.mark_proxy, rules.mark_bypass, rules.mark_containers))
    output = ["meta iif != 0 return",
              *(zapret2.guard_rules(rules.zapret2_queue) if reserved_marks else []),
              f"meta mark {rules.mark_bypass:#x} ip daddr 127.0.0.0/8 counter drop",
              f"meta mark {rules.mark_bypass:#x} ip6 daddr ::1 counter drop"]
    if rules.singbox_uid is not None:
        output += [f"meta skuid {rules.singbox_uid} ct direction original "
                   "ip daddr 127.0.0.0/8 counter drop",
                   f"meta skuid {rules.singbox_uid} ct direction original "
                   "ip6 daddr ::1 counter drop"]
    if rules.engine_queue is not None:
        output.append(
            f"meta mark & {nfqws2.FAKE_MARK:#x} == {nfqws2.FAKE_MARK:#x} accept"
        )
    if not (rules.capture_local or rules.block_local):
        output.append("meta nfproto ipv4 return")
    if not (rules.capture6 or rules.v6_guard):
        output.append("meta nfproto ipv6 return")
    # This rejection precedes the loopback exception, including during a lost
    # capture table: the dedicated backend must not reach local gateway services.
    output += ["jump pass", f"meta mark {rules.mark_bypass:#x} accept",
               *_singbox_skip(rules, "accept")]
    if rules.tailscale:
        output.append(f"meta mark and {TS_MASK} == {TS_MARK} accept")
    output += ["udp sport 68 udp dport 67 accept", "udp sport 546 udp dport 547 accept"]
    for uid in rules.time_uids:
        output += [f"meta skuid {uid} udp dport 123 accept",
                   f"meta skuid {uid} tcp dport {NTS_KE_PORT} accept"]
    if rules.conncheck4:
        output.append("meta skuid 0 ip daddr { " + ", ".join(rules.conncheck4)
                      + f" }} tcp dport {rules.conncheck_port} accept")
    output += ["counter drop"]
    ingress = []
    if rules.capture_lan or rules.block_lan:
        ingress.append(rules.lan_if)
    ingress += list(rules.containers or rules.block_containers)
    if rules.ts_forward:
        ingress.append(ts.INTERFACE)
    if rules.free_pool:
        ingress.append(FP_IFS)
    forward = [f'iifname "{name}" goto transit' for name in dict.fromkeys(ingress)]
    if rules.strict_lan_dns:
        # Ранее разрешённая запись conntrack не даёт обойти потерю локальной доставки.
        forward.insert(0, f"{_lan_dns_match(rules)} counter drop")
    forward.append("return")
    return _table("inet", GUARD, [
        *zapret2.guard_blocks(rules.zapret2_queue,
                              observe_synack=rules.zapret2_observe_synack,
                              observe_reply_packets=rules.zapret2_reply_packets),
        *_nfq_blocks(rules),
        _chain("pass", "", common),
        _chain("transit", "", ["jump pass", *reject]),
        _chain("output", "type filter hook postrouting priority 10; policy accept;", output),
        _chain("forward", "type filter hook forward priority 10; policy accept;", forward),
    ])


def _delete_text(family: str, table: str) -> str:
    """Удаление таблицы, которое не падает, если её нет."""
    return f"table {family} {table}\ndelete table {family} {table}\n"


# --- загрузка в ядро ------------------------------------------------------------


def apply_guard(rules: Rules, runner: Runner) -> None:
    """Одна транзакция только для независимого барьера."""
    guard = render_guard(rules)
    if not guard:
        raise CommandError("для выбранного режима барьер не предусмотрен")
    runner(["nft", "-f", "-"], input=guard)


def apply(rules: Rules, runner: Runner) -> list[str]:
    """Загружает правила (или убирает таблицы, если правил нет) — обе таблицы одной
    транзакцией: между ними правила IPv4 и IPv6 не расходятся. Возвращает предупреждения:
    таблица IPv6 не обязательна — IPv6 в ядре может быть выключен; тогда IPv4 загружается
    отдельно. Обязательна она, когда IPv6 машины проксируется или закрыт (v6_guard).

    Отдельной проверки `nft -c` нет (третий аудит 0.2.0): транзакция `nft -f` и так
    проверяется ядром целиком и при ошибке не меняет ничего, а проверка разбирала 43 тысячи
    сетей direct4 второй раз — и только IPv4. Ошибка в IPv4 — та же ошибка и при загрузке
    одного IPv4 ниже: правила остаются прежними."""
    text = render(rules) or _delete_text("ip", TABLE)
    guard = render_guard(rules) or _delete_text("inet", GUARD)
    try:
        runner(["nft", "-f", "-"],
               input=text + (render6(rules) or _delete_text("ip6", TABLE6)) + guard)
    except CommandError as exc:
        if rules.capture6 or rules.v6_guard:
            raise  # без этих правил IPv6 машины ушёл бы мимо VPN
        # IPv6 may be optional, the barrier never is: no fallback without it.
        runner(["nft", "-f", "-"], input=text + guard)
        return [f"таблица ip6 {TABLE6} не загружена: {exc}"]
    return []


def delete(runner: Runner) -> None:
    """Убирает обе таблицы XGW; чужие таблицы не трогает."""
    runner(["nft", "-f", "-"], input=_delete_text("ip", TABLE) + _delete_text("inet", GUARD))
    with contextlib.suppress(CommandError):  # IPv6 в ядре выключен — таблицы и не было
        runner(["nft", "-f", "-"], input=_delete_text("ip6", TABLE6))


def ts_elements(rules: Rules) -> str:
    """Команды для `nft -f`: положить метку tailscaled в наборы ts_direct загруженных таблиц
    или убрать её (`flush set` не падает, если набор уже пуст)."""
    lines = []
    for family, table, wanted in (("ip", TABLE, rules.ts4 and rules.capture_local),
                                  ("ip6", TABLE6, rules.ts6)):
        if not wanted:
            continue
        if rules.ts_direct:
            lines.append(f"add element {family} {table} {TS_SET} {{ {TS_MARK} }}")
        else:
            lines.append(f"flush set {family} {table} {TS_SET}")
    return "".join(line + "\n" for line in lines)


# Наборы, элементы которых сверяет проверка правил (capture.loaded, tailscale_loaded): в них
# единицы адресов, и читаются они отдельно — таблица целиком читается коротко (listing terse).
CHECKED_SETS = (DIRECT_LAN_SET, TS_EXIT_SET, TS_SET)


def table_missing(error: CommandError) -> bool:
    message = str(error)
    return "No such file or directory" in message or "does not exist" in message


def listing(
    runner: Runner, family: str = "ip", table: str = TABLE, *, terse: bool = False,
    sets: tuple[str, ...] = (),
) -> str | None:
    """Текст `nft list table`; "" — таблицы нет, None — узнать не удалось (нет прав или nft).

    terse — без элементов именованных наборов (`nft -t`): в direct4 их десятки тысяч, и
    полный вывод — около 0,9 МБ текста (п. 2.1 рекомендаций к аудиту 0.1.18). Цепочки, правила
    и безымянные наборы внутри правил (`iifname { "docker0", "br-*" }`) вывод сохраняет —
    проверено на nft 1.1.6. Время это экономит только с nft 1.1.x (11 мс против 156 на 20 000
    сетей): nft 1.0.9 из Ubuntu 24.04 элементы из ядра всё равно забирает — 765 мс против 901
    (отчёт 0.2.0), — поэтому проверки демона ходят через Listings. sets — наборы, чьи элементы
    всё же нужны: их `nft list set` ставится перед текстом таблицы, и set_elements и ts_state
    находят полный набор первым."""
    argv = ["nft", *(["-t"] if terse else []), "list", "table", family, table]
    try:
        text = runner(argv)
    except CommandError as exc:
        return "" if table_missing(exc) else None
    if not (terse and text):
        return text
    full: list[str] = []
    for name in sets:
        if not has_set(text, name):
            continue
        try:
            full.append(runner(["nft", "list", "set", family, table, name]))
        except CommandError:
            return None  # набор пропал между двумя вызовами — проверка повторится
    return "".join(part if part.endswith("\n") else part + "\n" for part in full) + text


def singbox_output_exempt(runner: Runner, uid: int, proxy_mark: int) -> bool | None:
    """Read the unconditional UID return before the IPv4 capture mark is set."""
    try:
        text = runner(["nft", "-n", "list", "chain", "ip", TABLE, "output"], timeout=5)
    except CommandError:
        return None
    if not re.search(r"\btype route hook output\b", text):
        return None
    for line in text.splitlines():
        rule = line.split("#", 1)[0].strip().removesuffix(";")
        if re.fullmatch(rf'meta skuid (?:{uid}|"?xgw-singbox"?) return', rule):
            return True
        mark = re.search(r"\bmeta mark set (0x[0-9a-fA-F]+|[0-9]+)\b", rule)
        if mark and int(mark[1], 16 if mark[1].startswith("0x") else 10) == proxy_mark:
            return False
    return False


_COUNTER = re.compile(r"counter packets \d+ bytes \d+")


def structure(text: str, family: str, table: str) -> str:
    """Таблица из `nft -t list table` без того, что меняется само: значений счётчиков (элементов
    наборов в кратком выводе нет) и полных наборов, которые listing(sets=…) ставит перед ней."""
    start = text.rfind(f"table {family} {table} {{")
    result = _COUNTER.sub("counter", text[start:] if start >= 0 else text)
    dynamic = {("inet", GUARD): zapret2.LIVE, ("ip", TABLE): SINGBOX_CLOSE_SET}.get((family, table))
    if dynamic:
        # A full listing includes expiring elements. Keep the declaration and rules.
        def without_elements(match: re.Match) -> str:
            if match.group(1) != dynamic:
                return match.group(0)
            declaration = re.sub(r"^[ \t]*elements\s*=\s*\{[^}]*\}[ \t]*\n?", "",
                                 match.group(0), flags=re.MULTILINE)
            # Some nft versions append the live number of elements to the size limit.
            return re.sub(r"^([ \t]*size[ \t]+\d+)[ \t]+# count[ \t]+\d+[ \t]*$", r"\1",
                          declaration, flags=re.MULTILINE)

        result = _SET.sub(without_elements, result)
    return result


def tables_digest(*structures: str) -> str:
    """Отпечаток цепочек и правил таблиц XGW (structure каждой): Capture запоминает его после
    загрузки, а loaded() сверяет — так видна пропажа и одного правила, например метки в
    output, хотя цепочка не пуста (четвёртый аудит 0.2.0, ASSUMPTIONS п. 253)."""
    return hashlib.sha256("\n\0".join(structures).encode("utf-8")).hexdigest()[:24]


def ts_state(text: str) -> tuple[bool, bool | None]:
    """Исключения Tailscale в загруженной таблице: (есть ли правила с tailscale0, лежит ли
    метка в наборе ts_direct — None, если набора нет)."""
    has = f'oifname "{ts.INTERFACE}"' in text  # исключения Т1; iifname — выходной узел
    match = re.search(
        rf"^\s*set {TS_SET} \{{\n(.*?)^\s*\}}", text, flags=re.MULTILINE | re.DOTALL
    )
    return has, None if match is None else "elements" in match.group(1)


def set_elements(text: str, name: str) -> set[str]:
    """Элементы набора из текста `nft list table` (адреса, без масок /32)."""
    match = re.search(rf"^\s*set {name} \{{\n(.*?)^\s*\}}", text, flags=re.MULTILINE | re.DOTALL)
    if match is None:
        return set()
    found = re.search(r"elements\s*=\s*\{(.*?)\}", match.group(1), flags=re.DOTALL)
    if found is None:
        return set()
    return {item.strip().removesuffix("/32") for item in found.group(1).split(",") if item.strip()}


# --- эталон таблиц: текст правил, а не то, что ядро показало после загрузки -----------------

# Наборы политики (кросс-аудит 4cc96b9, N02): от их элементов зависит, что идёт мимо Xray, —
# частные сети (reserved4, reserved6), устройства bypass_hosts (bypass4) и российские сети
# (direct4). Их элементы сверяются с текстом правил (set_problem). Прочие наборы сверяются
# поштучно (CHECKED_SETS) или их элементы кладёт демон на ходу (fp_peers).
POLICY_SETS = {"ip": ("reserved4", "bypass4", DIRECT_SET), "ip6": ("reserved6",)}

_CHAIN = re.compile(r"^\s*chain (\w+) \{\n(.*?)^\s*\}\s*$", flags=re.MULTILINE | re.DOTALL)
_SET = re.compile(r"^\s*set (\w+) \{\n(.*?)^\s*\}", flags=re.MULTILINE | re.DOTALL)


def manifest(text: str, family: str, table: str) -> dict[str, tuple] | None:
    """Устройство таблицы из текста загрузки (render, render6) или из `nft list table`:
    «chain ИМЯ» → (тип, hook, policy, число правил), «set ИМЯ» → (тип, флаги). None — таблицы
    нет. Сами правила так не сравнить — nft печатает их по-своему; их стережёт отпечаток
    (tables_digest), снятый сразу после своей загрузки (Capture._baseline)."""
    start = text.rfind(f"table {family} {table} {{")
    if start < 0:
        return None
    found: dict[str, tuple] = {}
    for name, body in _CHAIN.findall(text[start:]):
        hook = re.search(r"\btype (\w+) hook (\w+)", body)
        policy = re.search(r"\bpolicy (\w+)", body)
        head = (*hook.groups(), policy.group(1) if policy else "accept") if hook else ("", "", "")
        # nft wraps long anonymous sets. Their continuation lines are part of
        # the same rule, including a closing brace followed by the verdict.
        rules = 0
        depth = 0
        for line in body.splitlines():
            if not depth and not _rule_line(line):
                continue
            depth += line.count("{") - line.count("}")
            if depth <= 0:
                rules += 1
                depth = 0
        # Одно имя дважды бывает только в подставленном тексте: правила считаются вместе.
        before = found.get(f"chain {name}", ("", "", "", 0))
        found[f"chain {name}"] = (*(head if hook else before[:3]), before[3] + rules)
    for name, body in _SET.findall(text[start:]):
        kind = re.search(r"^\s*type (.+?);?\s*$", body, flags=re.MULTILINE)
        flags = re.search(r"^\s*flags (.+?);?\s*$", body, flags=re.MULTILINE)
        found[f"set {name}"] = (kind.group(1) if kind else "", flags.group(1) if flags else "")
    return found


def manifest_problem(expected: dict | None, actual: dict | None, name: str) -> str:
    """Чем загруженная таблица name (actual) расходится с текстом правил (expected); "" —
    ничем."""
    if expected is None or actual is None:
        if expected is actual:
            return ""
        return f"таблица {name} есть, хотя не нужна" if expected is None else f"нет таблицы {name}"
    problems = []
    for key in sorted(expected.keys() | actual.keys()):
        if key not in actual:
            problems.append(f"нет {key}")
        elif key not in expected:
            problems.append(f"лишний {key}")
        elif expected[key] != actual[key]:
            problems.append(f"{key}: {actual[key]} вместо {expected[key]}")
    return f"таблица {name}: " + "; ".join(problems) if problems else ""


def _elements(text: str, name: str) -> str:
    """Текст элементов набора name — первого в тексте (listing(sets=…) ставит полный набор
    перед таблицей)."""
    match = re.search(rf"^\s*set {name} \{{\n(.*?)^\s*\}}", text, flags=re.MULTILINE | re.DOTALL)
    if match is None:
        return ""
    found = re.search(r"elements\s*=\s*\{(.*?)\}", match.group(1), flags=re.DOTALL)
    return found.group(1) if found else ""


_IPV4_HOST_MASKS = {str(prefix): (1 << (32 - prefix)) - 1 for prefix in range(33)}


def _network_span(item: str) -> tuple[int, int]:
    """Canonical IPv4 prefix/host without per-element Network/cached-property objects.

    IPv4Address still validates the address. Other masks and IPv6 retain the
    standard-library parser and its accepted/rejected input forms.
    """
    address, slash, prefix = item.partition("/")
    if ":" not in address and (not slash or prefix in _IPV4_HOST_MASKS):
        value = int(ipaddress.IPv4Address(address))
        host_mask = _IPV4_HOST_MASKS[prefix] if slash else 0
        start = value & ~host_mask
        return start, start | host_mask
    network = ipaddress.ip_network(item, strict=False)
    return int(network.network_address), int(network.broadcast_address)


@functools.lru_cache(maxsize=8)
def intervals(elements: str) -> tuple[tuple[int, int], ...] | None:
    """Элементы набора адресов (текст между фигурными скобками) как объединение интервалов:
    сети, адреса и диапазоны «a-b» — nft печатает соседние сети и диапазоны по-своему, а
    покрывают они то же самое. None — элемент не разобрать. Кэш: в direct4 десятки тысяч сетей,
    а проверка правил идёт на каждом шаге демона."""
    spans = []
    for item in elements.split(","):
        item = item.strip()
        if not item:
            continue
        first, sep, last = item.partition("-")
        try:
            if sep:
                spans.append((int(ipaddress.ip_address(first.strip())),
                              int(ipaddress.ip_address(last.strip()))))
            else:
                spans.append(_network_span(item))
        except ValueError:
            return None
    merged: list[tuple[int, int]] = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return tuple(merged)


def set_problem(expected: str, actual: str, family: str) -> str:
    """Наборы политики (POLICY_SETS) загруженной таблицы против текста правил: покрывают ли их
    элементы то же самое. actual — с полными наборами (listing(sets=…) или полный вывод);
    "" — покрывают."""
    wrong = []
    for name in POLICY_SETS[family]:
        if not has_set(expected, name):
            continue
        wanted = intervals(_elements(expected, name))
        if wanted is None or wanted != intervals(_elements(actual, name)):
            wrong.append(name)
    return "другие элементы в наборах: " + ", ".join(wrong) if wrong else ""


# --- поколение правил ядра -------------------------------------------------------------

NETLINK_NETFILTER = 12
NFNL_SUBSYS_NFTABLES = 10
NFT_MSG_NEWGEN = 15
NFT_MSG_GETGEN = 16
NFTA_GEN_ID = 1
NLMSG_ERROR = 2
NLM_F_REQUEST = 1
_NLMSG = struct.Struct("=IHHII")  # nlmsghdr: длина, тип, флаги, номер, порт
_NFGEN = struct.Struct("=BBH")  # nfgenmsg: семейство, версия, res_id


def generation(*, timeout: float = 1.0) -> int | None:
    """Номер поколения правил nftables своего сетевого пространства (NFT_MSG_GETGEN по
    netlink, как `nft list ruleset` спрашивает его сам). Ядро увеличивает его на каждой
    принятой правке — своей, Docker, Tailscale, ufw, чужом `flush ruleset`, добавлении или
    удалении элемента набора, — а чтение (`nft list`) его не меняет (проверено на Ubuntu 26.04:
    ядро 6.x, nft 1.1.6, 26.10.2026). Это один короткий запрос (~0,1 мс), а не запуск nft.
    None — узнать нельзя: нет CAP_NET_ADMIN (EPERM), нет netlink или ответ не разобрать;
    тогда Listings запускает nft каждый раз, как раньше."""
    kind = (NFNL_SUBSYS_NFTABLES << 8) | NFT_MSG_GETGEN
    body = _NFGEN.pack(socket.AF_UNSPEC, 0, 0)
    try:
        with socket.socket(socket.AF_NETLINK, socket.SOCK_RAW, NETLINK_NETFILTER) as sock:
            sock.settimeout(timeout)
            sock.bind((0, 0))
            sock.send(_NLMSG.pack(_NLMSG.size + len(body), kind, NLM_F_REQUEST, 1, 0) + body)
            data, sender = sock.recvfrom(65536)
    except (OSError, AttributeError):  # AttributeError: нет AF_NETLINK (не Linux)
        return None
    if not isinstance(sender, tuple) or not sender or sender[0] != 0:
        return None  # ответ не от ядра (порт отправителя ядра — 0)
    return parse_generation(data, seq=1)


def parse_generation(data: bytes, seq: int | None = None) -> int | None:
    """NFTA_GEN_ID из ответа NFT_MSG_NEWGEN; None — ошибка netlink, чужой ответ (seq — номер
    своего запроса) или обрезанный ответ (пятый аудит)."""
    if len(data) < _NLMSG.size + _NFGEN.size:
        return None
    length, kind, _flags, number, _port = _NLMSG.unpack_from(data)
    if kind != (NFNL_SUBSYS_NFTABLES << 8) | NFT_MSG_NEWGEN:
        return None  # NLMSG_ERROR (нет прав) или не тот ответ
    if seq is not None and number != seq:
        return None
    offset = _NLMSG.size + _NFGEN.size
    end = min(length, len(data))
    while offset + 4 <= end:
        size, attr = struct.unpack_from("=HH", data, offset)
        if size < 4:
            return None
        if offset + size > end:
            return None  # атрибут длиннее сообщения — ответ обрезан
        if attr & 0x3FFF == NFTA_GEN_ID and size >= 8:
            return int(struct.unpack_from(">I", data, offset + 4)[0])
        offset += (size + 3) & ~3
    return None


def _is_listing(argv: Sequence[str]) -> bool:
    """`nft list …` или `nft -t list …` — чтение правил."""
    words = list(argv)
    if not words or words[0] != "nft":
        return False
    rest = words[1:]
    if rest[:1] == ["-t"]:
        rest = rest[1:]
    return rest[:1] == ["list"]


class Listings:
    """Runner для проверок правил (Capture.loaded): тексты `nft list …` запоминаются вместе с
    поколением правил ядра (generation) и, пока оно то же, отдаются без нового запуска nft —
    правила с тех пор никто не менял, и текст был бы тем же. Остальные команды идут в runner
    как есть.

    Отчёт 0.2.0 (Ubuntu 24.04, nft 1.0.9): каждая проверка демона — раз в шаг watchdog (20 с)
    — запускала nft несколько раз и шла 3,5 с, а `nft -t` там времени не экономит (listing).
    Событийная проверка (тезис А3 аудита 0.1.18) без постоянного `nft monitor`: правила
    перечитываются только после правки. Поколение читается до запуска nft: правка между
    чтением и запуском даёт текст новее поколения, и следующая проверка перечитает его снова;
    наоборот было бы опасно — устаревший текст под новым поколением."""

    def __init__(self, runner: Runner, generation: Callable[[], int | None]) -> None:
        self.runner = runner
        self.generation = generation
        self._lock = threading.Lock()
        self._gen: int | None = None
        self._texts: dict[tuple[str, ...], str] = {}
        self.runs = 0  # сколько раз nft запускался на самом деле (для проверок и ТЗ)

    def __call__(self, argv: Sequence[str], **kwargs) -> str:
        if kwargs or not _is_listing(argv):
            return self.runner(argv, **kwargs)
        key = tuple(argv)
        gen = self.generation()
        with self._lock:
            if gen is None or gen != self._gen:
                self._texts.clear()
                self._gen = gen
            elif key in self._texts:
                return self._texts[key]
        with self._lock:
            self.runs += 1
        text = self.runner(list(argv))  # CommandError не запоминается: проверка повторится
        with self._lock:
            if gen is not None and gen == self._gen:
                self._texts[key] = text
        return text


def ts_exit_state(text: str) -> bool:
    """В загруженной таблице есть правила выходного узла (tailscale0 на входе)."""
    return f'iifname "{ts.INTERFACE}"' in text


def loaded_chains(
    runner: Runner, family: str = "ip", table: str = TABLE
) -> set[str] | None:
    """Имена цепочек загруженной таблицы (`ip xgw` или `ip6 xgw6`); пустое множество —
    таблицы нет, None — узнать не удалось (нет прав или nft)."""
    chains = chain_rules(runner, family, table)
    return None if chains is None else set(chains)


def chain_rules(
    runner: Runner, family: str = "ip", table: str = TABLE
) -> dict[str, bool] | None:
    """Цепочки загруженной таблицы: имя → есть ли в ней хоть одно правило. Пустыми свои
    цепочки XGW не бывают (test_rendered_chains_are_never_empty) — такую оставляет чужой
    `nft flush table ip xgw` или `flush chain`: имена на месте, а перехвата нет. {} —
    таблицы нет, None — узнать не удалось (нет прав или nft)."""
    text = listing(runner, family, table, terse=True)
    return None if text is None else parse_chains(text)


def parse_chains(text: str) -> dict[str, bool]:
    """Цепочки из текста `nft list table`: имя → есть ли в ней правила."""
    chains: dict[str, bool] = {}
    for name, body in re.findall(
        r"^\s*chain (\w+) \{\n(.*?)^\s*\}", text, flags=re.MULTILINE | re.DOTALL
    ):
        chains[name] = chains.get(name, False) or _has_rules(body)
    return chains


def _has_rules(body: str) -> bool:
    """Есть ли в теле цепочки (вывод `nft list`) хоть одно правило, кроме строки hook."""
    return any(_rule_line(line) for line in body.splitlines())


def _rule_line(line: str) -> bool:
    """Строка тела цепочки — правило, а не строка hook, policy или комментарий."""
    line = line.strip()
    return bool(line) and not line.startswith(("type ", "policy ", "comment ", "#"))
