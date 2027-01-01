"""Выбранные HTTPS-домены через nfqws2; отказ возвращает новые соединения в VPN.

XGW не запускает install_easy и не меняет sysctl. Два собственных SO_MARK не
пересекаются с bypass/TPROXY/Tailscale. Разрешение WAN имеет срок жизни в nft;
без слушателя NFQUEUE пакеты не проходят (нет queue bypass).
"""

from __future__ import annotations

import copy
import ipaddress
import json
import re
import sqlite3
import time
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING
from urllib.parse import urljoin, urlsplit

from .desync import flowseal, h05, preflight, worker
from .desync.schema import (
    MAX_REPLY_PACKETS,
    SELECTED_PROFILES,
    valid_youtube_cdn_host,
    valid_youtube_transport,
    youtube_cdn_expiry,
)
from .net import cmd
from .net.sysctl import CONNTRACK_ACCT as CONNTRACK_ACCT

if TYPE_CHECKING:
    from .config import Config, Zapret2
    from .watch.checks import DownloadResult

MARK = 0x10000000
FAKE_BIT = 0x40000000
FAKE_MARK = MARK | FAKE_BIT
MARKS = f"{{ {MARK:#x}, {FAKE_MARK:#x} }}"
# This conntrack bit is independent of skb marks and nft.GUARD_CT.
SYNACK_CT = 0x10000000
REPLY_CT = 0x08000000
TCP_HANDSHAKE_FLAGS = "(fin | syn | rst | ack)"
OUT = "xgw-zapret2"
DIRECT = "xgw-standalone-direct"
PROBE = "xgw-zapret2-probe"
UNIT = worker.SELECTED_UNIT
LIVE = "zapret2_live"
BUDGET = "zapret2_probe_budget"
PROBE_BYTES = 64 * 1024
YOUTUBE_TRANSPORT_MAX_SECONDS = 12
YOUTUBE_TRANSPORT_TLS_SECONDS = 10
YOUTUBE_PAGE_SILENCE_SECONDS = 6
CDN_EXPIRED = "youtube_cdn_expired"
# Резерв на тело, TLS и заголовки; списывается до запроса, включая прерванный.
PROBE_CHARGE = 256 * 1024
PROBE_DAY_SECONDS = 86400
VPN_CONTROL_SECONDS = 8
VPN_CDN_RETRY_DELAY = 30
VPN_CDN_RETRY_KINDS = frozenset({"connect", "timeout", "reset", "stall", "io"})
REDIRECT_LIMIT = 5
REDIRECT_CODES = frozenset({301, 302, 303, 307, 308})
START_WAIT = 20
START_POLL = 2
STANDALONE_LEASE = 60
STANDALONE_PREPARING_REASONS = frozenset({"xray_down", "capture_not_ready", "vpn_stopping"})
TRACED = ("multisplit", "multidisorder")
_FAKE = "fake:blob=fake_default_tls:{}:repeats=2:tls_mod=rnd,dupsid"
STRATEGIES = {
    "multisplit": ("multisplit:pos=1,midsld",),
    "multidisorder": ("multidisorder:pos=1,midsld",),
    "fake_md5": (_FAKE.format("tcp_md5"), "multidisorder:pos=1,midsld"),
    "fake_seq": (_FAKE.format("tcp_seq=-10000"), "multidisorder:pos=1,midsld"),
    "fake_md5_split": (_FAKE.format("tcp_md5"), "multisplit:pos=1,midsld"),
    "fake_seq_split": (_FAKE.format("tcp_seq=-10000"), "multisplit:pos=1,midsld"),
    "fake_ts": (_FAKE.format("tcp_ts=-600000"), "multisplit:pos=1,midsld"),
    "fakedsplit_md5": ("fakedsplit:pos=midsld:tcp_md5",),
    "hostfakesplit_md5": ("hostfakesplit:midhost=midsld:tcp_md5",),
    "seqovl": ("multisplit:pos=1:seqovl=681:seqovl_pattern=fake_default_tls",),
}
_DOMAIN = re.compile(r"(?:domain|full):[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?")


def matches(host: str, domains: list[str]) -> bool:
    for item in domains:
        kind, _, name = item.partition(":")
        if host == name or (kind == "domain" and host.endswith("." + name)):
            return True
    return False


def validate(cfg: Config) -> list[str]:
    z = cfg.zapret2
    problems = []
    if z.mode not in ("off", "standalone", "selective", "compare"):
        problems.append("mode: ожидается off, standalone, selective или compare")
    if not z.domains or any(not _DOMAIN.fullmatch(d) for d in z.domains):
        problems.append("domains: нужны domain:имя или full:имя")
    # Keep dormant preferences intact; off never executes a selected strategy.
    # Enabling a profile still requires support in this controller, not just in the schema.
    strategies = TRACED if z.mode == "compare" else SELECTED_PROFILES
    if z.strategy not in strategies:
        problems.append("strategy: неизвестная или неподдерживаемая в выбранном режиме")
    if not flowseal.valid_exclusions(z.flowseal_exclude_domains):
        problems.append("flowseal_exclude_domains: нужны имена внутри области YouTube")
    if z.strategy == flowseal.LIVE_STRATEGY and not flowseal.valid_live_scope(
        z.mode, z.domains, z.flowseal_exclude_domains,
    ):
        problems.append("Flowseal ALT9 требует Standalone и непустой области YouTube")
    if z.youtube_transport_probe and not valid_youtube_transport(z.mode, z.domains, z.probe_urls):
        problems.append("youtube_transport_probe требует Selective, страницу YouTube и CDN")
    if not 1 <= z.queue_num <= 65535 or not 1024 <= z.probe_port <= 65535:
        problems.append("queue_num или probe_port вне допустимого диапазона")
    if z.probe_port in (cfg.capture.tproxy_port, cfg.xray.metrics_port, cfg.xray.socks_port,
                        cfg.xray.http_port, cfg.panel.port, cfg.panel.app_port, cfg.core.api_port):
        problems.append("probe_port занят другой службой XGW")
    if not 60 <= z.check_seconds <= 900 or not 60 <= z.retry_seconds <= 3600:
        problems.append("check_seconds: 60–900; retry_seconds: 60–3600")
    if not 1 <= z.daily_probe_mb <= 1024:
        problems.append("daily_probe_mb: ожидается 1–1024")
    if not 0 <= z.observe_reply_packets <= MAX_REPLY_PACKETS:
        problems.append(f"observe_reply_packets: ожидается 0–{MAX_REPLY_PACKETS}")
    if z.observe_reply_packets and not z.observe_synack:
        problems.append("observe_reply_packets требует observe_synack")
    for value in (z.binary, z.lua_dir):
        if not value.startswith("/") or any(c in value for c in "\r\n\x00"):
            problems.append("пути binary и lua_dir должны быть абсолютными Linux-путями")
    if len(z.probe_urls) > 4:
        problems.append("probe_urls: не больше четырёх адресов")
    if z.mode == "compare" and len(z.probe_urls) != 2:
        problems.append("compare требует ровно два HTTPS-адреса")
    for value in z.probe_urls:
        try:
            u = urlsplit(value)
            ok = (u.scheme == "https" and u.port in (None, 443) and not u.username
                  and not u.password and not u.fragment and matches(u.hostname or "", z.domains)
                  and not any(ord(c) < 33 or ord(c) > 126 for c in value))
        except ValueError:
            ok = False
        if not ok:
            problems.append("probe_urls: нужны HTTPS-адреса выбранных доменов, порт 443")
            break
    # В первой версии YouTube нельзя разделить: страница и видеосеть меняют выход вместе.
    if (any("youtube" in d or "googlevideo" in d for d in z.domains)
            and not {"domain:youtube.com", "domain:googlevideo.com"} <= set(z.domains)):
        problems.append("для YouTube нужны вместе youtube.com и googlevideo.com")
    if z.probe_enabled and cfg.routing.proxy_domains:
        problems.append("первая версия требует общего маршрута через VPN (proxy_domains пуст)")
    if z.selected_enabled and cfg.network.effective_quic_mode != "reject":
        problems.append("для общего выхода страницы и видео требуется network.quic_mode = reject")
    if z.mode == "standalone":
        if not cfg.capture.hold_blocks or cfg.capture.fail_mode != "closed":
            problems.append("standalone требует capture.fail_mode = closed и capture.hold = block")
        if not (cfg.capture.local or cfg.capture.lan):
            problems.append("standalone требует настроенного перехвата")
    for mark in (cfg.capture.mark_proxy, cfg.capture.mark_bypass, cfg.capture.mark_containers):
        if mark & (MARK | FAKE_BIT):
            problems.append("метки capture пересекаются с зарезервированными битами zapret2")
            break
    if problems:
        z.mode = "off"
    return [f"zapret2 выключен: {p}" for p in problems]


def configured(cfg: Config) -> bool:
    """Для YouTube нужны обе стороны; пустой адрес никогда не заменяется сторонним CDN."""
    z = cfg.zapret2
    if z.youtube_transport_probe:
        return z.probe_enabled and valid_youtube_transport(z.mode, z.domains, z.probe_urls)
    hosts = [urlsplit(url).hostname or "" for url in z.probe_urls]
    if not hosts:
        return False
    if "domain:youtube.com" in z.domains:
        return all(any(matches(host, [domain]) for host in hosts)
                   for domain in ("domain:youtube.com", "domain:googlevideo.com"))
    return True


def youtube_probe_page_kind(url: str) -> str:
    """Report a fixed category instead of publishing a configured URL."""
    path = urlsplit(url).path
    if path == "/t/terms":
        return "terms"
    if path == "/watch":
        return "watch"
    return "other"


def probe_expiry(settings) -> int | None:
    if settings.youtube_transport_probe and len(settings.probe_urls) == 2:
        return youtube_cdn_expiry(settings.probe_urls[1])
    return None


def probe_lease(seconds: int, expiry: _CdnExpiry | None) -> int:
    if expiry is not None:
        seconds = min(seconds, int(expiry.remaining()))
        if seconds < 1:
            raise ValueError(CDN_EXPIRED)
    return seconds


@dataclass
class _CdnExpiry:
    """A signed deadline that can move earlier but never later."""

    wall: int
    monotonic: float

    @classmethod
    def from_timestamp(cls, stamp: int | None) -> _CdnExpiry | None:
        if stamp is None:
            return None
        return cls(stamp, time.monotonic() + (stamp - time.time()))

    def remaining(self) -> float:
        now = time.monotonic()
        self.monotonic = min(self.monotonic, now + (self.wall - time.time()))
        return self.monotonic - now


def _redirect_target(url: str, location: str, domains: list[str]) -> str | None:
    if not location or any(ord(c) < 33 or ord(c) > 126 for c in location):
        return None
    try:
        target = urljoin(url, location)
        parts = urlsplit(target)
        host = parts.hostname or ""
        if (parts.scheme != "https" or parts.port not in (None, 443)
                or parts.username is not None or parts.password is not None
                or parts.fragment or not matches(host, domains)):
            return None
    except ValueError:
        return None
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return target
    return None


@dataclass(frozen=True)
class _CdnRedirect:
    http: int
    state: str
    host_changed: bool | None = None


@dataclass(frozen=True)
class _VpnControl:
    verdict: str
    reason: str
    result: DownloadResult | None = None
    redirect: _CdnRedirect | None = None


@dataclass(frozen=True)
class ProbeBudget:
    day: int
    spent_bytes: int
    limit_bytes: int

    @property
    def remaining_bytes(self) -> int:
        return max(0, self.limit_bytes - self.spent_bytes)

    def status(self) -> dict[str, int]:
        return {
            "spent_bytes": self.spent_bytes,
            "limit_bytes": self.limit_bytes,
            "remaining_bytes": self.remaining_bytes,
            "resets_at": (self.day + 1) * PROBE_DAY_SECONDS,
        }


def read_probe_budget(raw: str | None, limit_mb: int, *, now: float) -> ProbeBudget | None:
    day = int(now // PROBE_DAY_SECONDS)
    used = 0
    if raw is not None:
        try:
            previous = json.loads(raw)
        except (TypeError, ValueError):
            return None
        if not isinstance(previous, dict):
            return None
        saved_day, saved_bytes = previous.get("day"), previous.get("bytes")
        if (type(saved_day) is not int or not 0 <= saved_day <= day
                or type(saved_bytes) is not int or not 0 <= saved_bytes <= 1024 ** 3):
            return None
        if saved_day == day:
            used = saved_bytes
    return ProbeBudget(day, used, limit_mb * 1024 * 1024)


def probe_charge(settings, *, single_probe: bool = False) -> int:
    count = 1 if single_probe else len(settings.probe_urls)
    if not single_probe and settings.mode == "compare":
        count *= REDIRECT_LIMIT + 2  # исходный GET, переходы VPN и один прямой GET
    return count * PROBE_CHARGE


def probe_admission(settings, remaining: int | None) -> str | None:
    """Read-only start/recheck gate; reserving traffic remains in Controller._budget."""
    if settings.mode != "selective":
        return None
    if type(remaining) is not int or remaining < 0:
        return "budget_unavailable"
    return "probe_budget" if remaining < probe_charge(settings) + PROBE_CHARGE else None


def active(config: dict) -> bool:
    return any(r.get("outboundTag") == OUT and r.get("inboundTag") != [PROBE]
               for r in config.get("routing", {}).get("rules", []))


def standalone(config: dict | None) -> bool:
    return any(o.get("tag") == DIRECT for o in (config or {}).get("outbounds", []))


def selected_outbound() -> dict:
    return {
        "tag": OUT, "protocol": "freedom", "settings": {"domainStrategy": "UseIPv4"},
        "streamSettings": {"sockopt": {"mark": MARK}},
    }


def standalone_route(config: dict, *, enabled: bool) -> dict:
    """The selected-domain block rule stays in place across open/close."""
    result = copy.deepcopy(config)
    rules = [r for r in result["routing"]["rules"] if r.get("outboundTag") != OUT]
    result["routing"]["rules"] = rules
    if enabled:
        index = next(i for i, rule in enumerate(rules) if rule.get("outboundTag") == "block")
        rules.insert(index, {**rules[index], "network": "tcp", "port": "443", "outboundTag": OUT})
    return result


_RUSTDESK_PREFIX = "xgw-rustdesk-"
RUSTDESK_TCP = "21115-21119"
RUSTDESK_UDP = "21116"


def _rustdesk_routes(rules: list[dict], cfg: Config, balancer: str) -> None:
    """Keep ID, NAT test and relay on the same policy even across GeoIP regions."""
    # The private-address boundary identifies the generated gateway layout. Do
    # not infer a place to insert exceptions in a partial or foreign ruleset.
    boundary = next((i for i, row in enumerate(rules)
                     if row.get("ip") == ["geoip:private"]
                     and row.get("outboundTag") == "direct"), None)
    if boundary is None:
        return
    # Preserve more specific device assignments ahead of this port policy.
    targets = [row for row in rules[boundary + 1:]
               if row.keys() in ({"type", "source", "outboundTag"},
                                 {"type", "source", "balancerTag"})]
    targets.append({"type": "field", **({"outboundTag": "direct"}
                    if cfg.routing.rustdesk_direct is True else {"balancerTag": balancer})})
    rules[boundary + 1:boundary + 1] = [
        {**target, "ruleTag": f"{_RUSTDESK_PREFIX}{index}-{network}",
         "inboundTag": ["tproxy-in", "tproxy-in6", "tun-in"],
         "network": network, "port": port}
        for index, target in enumerate(targets)
        for network, port in (("tcp", RUSTDESK_TCP), ("udp", RUSTDESK_UDP))
    ]


def patch(config: dict, cfg: Config, *, enabled: bool = False, probe: bool = True) -> dict:
    """Статические вход/выход и временное правило. Полная сборка всегда начинает с VPN."""
    from .generator import builder

    result = copy.deepcopy(config)
    rules = [r for r in result["routing"]["rules"]
             if r.get("outboundTag") != OUT and r.get("inboundTag") != [PROBE]
             and not re.fullmatch(_RUSTDESK_PREFIX + r"[0-9]+-(tcp|udp)",
                                  str(r.get("ruleTag", "")))]
    result["routing"]["rules"] = rules
    result["inbounds"] = [i for i in result["inbounds"] if i.get("tag") != PROBE]
    result["outbounds"] = [o for o in result["outbounds"] if o.get("tag") != OUT]
    selective = cfg.zapret2.mode == "selective" and not builder.applied_whole(config)
    if selective:
        _rustdesk_routes(rules, cfg, builder.BALANCER_TAG)
    if not probe or not cfg.zapret2.probe_enabled:
        return result
    password, _ = builder.probe_state(config)
    if not password or any(i.get("port") == cfg.zapret2.probe_port for i in result["inbounds"]):
        raise ValueError("служебный вход zapret2 недоступен")
    result["outbounds"].append(selected_outbound())
    result["inbounds"].append({
        "tag": PROBE, "protocol": "http", "listen": "127.0.0.1", "port": cfg.zapret2.probe_port,
        "settings": {"accounts": [{"user": builder.PROBE_USER, "pass": password}]},
    })
    # Даже с паролем этот вход не является общим прокси; private всегда закрыт.
    rules[:0] = [
        {"type": "field", "inboundTag": [PROBE], "ip": ["geoip:private"],
         "outboundTag": "block"},
        {"type": "field", "inboundTag": [PROBE], "domain": cfg.zapret2.domains,
         "network": "tcp", "port": "443", "outboundTag": OUT},
        {"type": "field", "inboundTag": [PROBE], "outboundTag": "block"},
    ]
    if enabled and selective:
        # У Xray выигрывает первое совпадение. Идём от общего выхода подписки назад
        # только по общим правилам builder.build. Дополнительные TCP-порты могут
        # включать 443 в диапазоне. Исключения и правила устройств остаются выше.
        at = len(rules) - 1
        default = {"type": "field", "network": "tcp,udp", "balancerTag": builder.BALANCER_TAG}
        if rules[at] != default:
            raise ValueError("нет общего правила маршрутизации")
        while at > 0:
            rule = rules[at - 1]
            media = (rule.keys() == {"type", "domain", "balancerTag"}
                     and rule["balancerTag"] == builder.YOUTUBE_BALANCER)
            proxy = (rule.keys() == {"type", "domain", "balancerTag"}
                     and rule["balancerTag"] == builder.BALANCER_TAG
                     and rule["domain"] == cfg.routing.proxy_domains)
            ports = (rule.keys() == {"type", "network", "port", "balancerTag"}
                     and rule["network"] == "tcp" and rule["balancerTag"] == builder.BALANCER_TAG)
            if not (media or proxy or ports):
                break
            at -= 1
        rules.insert(at, {
            "type": "field", "inboundTag": ["tproxy-in", "tproxy-in6", "tun-in"],
            "domain": list(cfg.zapret2.domains), "network": "tcp", "port": "443",
            "outboundTag": OUT,
        })
    return result


def guard_blocks(
    queue: int | None, *, observe_synack: bool = False, observe_reply_packets: int = 0,
) -> list[list[str]]:
    """Внутри xgw_guard: разрешение с TTL, NFQUEUE после NAT, notrack своих копий."""
    if queue is None:
        return []
    blocks = [
        [f"  set {LIVE} {{", "    type mark", "    flags timeout", "  }"],
        ["  chain zapret2_raw {", "    type filter hook output priority -401; policy accept;",
         f"    meta mark {FAKE_MARK:#x} notrack", "  }"],
    ]
    outgoing = ["  chain zapret2_queue {",
                "    type filter hook postrouting priority 101; policy accept;"]
    if observe_synack:
        # Only a new locally-originated SYN admitted by the live gate arms a reply.
        outgoing.append(
            f"    meta iif 0 meta nfproto ipv4 meta mark {MARK:#x} meta mark @{LIVE} "
            f"ct direction original ct state new tcp dport 443 "
            f"tcp flags & {TCP_HANDSHAKE_FLAGS} == syn "
            f"ct mark & {SYNACK_CT:#x} == 0 counter ct mark set ct mark | {SYNACK_CT:#x}"
        )
    outgoing.extend([f"    meta mark {MARK:#x} tcp dport 443 counter queue num {queue}", "  }"])
    blocks.append(outgoing)
    if observe_synack:
        blocks.append(_reply_block(queue, observe_reply_packets))
    return blocks


def _reply_block(queue: int, observe_reply_packets: int) -> list[str]:
    # INPUT follows conntrack and only covers replies delivered to this machine.
    bit = f"{SYNACK_CT:#x}"
    bits = SYNACK_CT | REPLY_CT
    qualifier = (f'iifname != "lo" meta nfproto ipv4 meta mark & {FAKE_BIT:#x} == 0 '
                 "ct direction reply ct state established tcp sport 443")
    live = f"ct mark & {bit} @{LIVE}"
    if observe_reply_packets:
        # Keep SYNACK_CT for the existing gate lookup. REPLY_CT records the observed SYN/ACK.
        synack_match = f"ct mark & {bits:#x} == {bit}"
        on_synack = f"ct mark set ct mark | {REPLY_CT:#x}"
    else:
        synack_match = f"ct mark & {bit} == {bit}"
        on_synack = f"ct mark set ct mark & {0xffffffff ^ SYNACK_CT:#x}"
    lines = [
        "  chain zapret2_reply {",
        "    type filter hook input priority -149; policy accept;",
        f"    {qualifier} tcp flags & {TCP_HANDSHAKE_FLAGS} == (syn | ack) "
        f"{synack_match} {live} limit rate 256/second burst 128 packets "
        f"counter {on_synack} queue num {queue}",
    ]
    if observe_reply_packets:
        # The counter includes SYN/ACK and any ACK/retransmit already seen by conntrack.
        match = f"{qualifier} ct mark & {bits:#x} == {bits:#x}"
        stop = 1 + observe_reply_packets
        lines += [
            f"    {match} {live} tcp flags & syn == 0 ct reply packets 2-{stop} "
            f"limit rate 128/second burst 64 packets counter queue num {queue}",
            f"    {match} ct reply packets > {stop} "
            f"ct mark set ct mark & {0xffffffff ^ bits:#x}",
        ]
    return [*lines, "  }"]


def guard_rules(queue: int | None) -> list[str]:
    lines = [f"meta mark {MARKS} ip daddr {{ 0.0.0.0/8, 10.0.0.0/8, 100.64.0.0/10, "
             "127.0.0.0/8, 169.254.0.0/16, 172.16.0.0/12, 192.0.0.0/24, 192.168.0.0/16, "
             "224.0.0.0/4, 240.0.0.0/4 } counter drop"]
    if queue is not None:
        lines.append(f"meta nfproto ipv4 meta mark {MARKS} meta mark @{LIVE} "
                     "tcp dport 443 counter accept")
    lines.append(f"meta mark {MARKS} counter drop")
    return lines


def arguments(cfg: Config) -> list[str]:
    from .zapret2_trace import LUA

    z = cfg.zapret2
    args = [z.binary, f"--qnum={z.queue_num}", f"--fwmark={FAKE_BIT:#x}",
            f"--lua-init=@{z.lua_dir}/zapret-lib.lua",
            f"--lua-init=@{z.lua_dir}/zapret-antidpi.lua"]
    if z.strategy == flowseal.LIVE_STRATEGY:
        if z.mode != "standalone":
            raise ValueError("flowseal_standalone_scope_required")
        return [*args, *flowseal.live_arguments(z.domains, exclusions=z.flowseal_exclude_domains)]
    if z.strategy in ("fake_static_md5", "fake_clone_md5"):
        source = "static" if z.strategy == "fake_static_md5" else "clone"
        return [*args, "--filter-tcp=443", "--filter-l7=tls", "--payload=tls_client_hello",
                *h05.arguments(source)]
    calls = STRATEGIES[z.strategy]
    if z.mode == "compare":
        args += ["--debug=0", "--lua-init=" + LUA]
        calls = (f"xgw_trace:strategy={z.strategy}:pos=1,midsld",)
    return [*args, "--filter-tcp=443", "--filter-l7=tls", "--payload=tls_client_hello",
            *(f"--lua-desync={call}" for call in calls)]


class Runtime:
    def __init__(self, runner=cmd.run, *, slot: worker.WorkerSlot | None = None):
        self.runner = runner
        self.evidence = None
        self.slot = slot if slot is not None else worker.WorkerSlot()
        self.lease: worker.Lease | None = None

    def gate(self, seconds: int = 0) -> None:
        from .net.capture import Capture

        script = f"flush set inet xgw_guard {LIVE}\n"
        if seconds:
            script += (f"add element inet xgw_guard {LIVE} {{ {MARK:#x} timeout {seconds}s, "
                       f"{FAKE_MARK:#x} timeout {seconds}s }}\n")
        with Capture.rules_update():
            self.runner(["nft", "-f", "-"], input=script, timeout=5)

    def alive(self, queue: int) -> bool:
        lease = self.lease
        if lease is None or self.slot.lease is not lease or lease.queue != queue:
            return False
        state = self.runner(["systemctl", "is-active", UNIT], check=False, timeout=5).strip()
        owner = worker.owner_sample(self.runner, UNIT, queue) if state == "active" else None
        verified = self.slot.observe_owner(lease, owner is not None, owner)
        if state in worker.STOPPED:
            self.slot.observe_stopped(lease, self.runner)
        return verified

    @staticmethod
    def occupied(queue: int) -> bool:
        return worker.occupied(queue)

    def start(self, cfg: Config) -> None:
        worker.require_stopped(self.runner, UNIT)
        if self.occupied(cfg.zapret2.queue_num):
            raise ValueError("queue_busy")
        args = preflight.check(arguments(cfg), self.runner)
        properties = [
            "Type=exec", "BindsTo=xgw.service", "After=xgw.service", "Restart=no",
            "ProtectSystem=strict", "ProtectHome=yes", "PrivateTmp=yes", "NoNewPrivileges=yes",
            "CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_RAW", "ProtectKernelTunables=yes",
            "ProtectKernelModules=yes",
            "RestrictAddressFamilies=AF_INET AF_INET6 AF_NETLINK AF_UNIX",
        ]
        worker.require_stopped(self.runner, worker.ENGINE_UNIT)
        self.lease = self.slot.reserve(UNIT, cfg.zapret2.queue_num,
                                       policy_key=worker.policy_revision(cfg.zapret2))
        properties.append(self.slot.log_property(self.lease))
        self.evidence = None
        # Даже при таймауте запуска systemd мог уже создать unit.
        self.runner(["systemd-run", "--quiet", "--collect", "--unit", UNIT,
                     *[arg for p in properties for arg in ("--property", p)], *args], timeout=15)
        if cfg.zapret2.mode == "compare":
            from .zapret2_trace import Evidence

            self.evidence = Evidence(self.runner, UNIT, cfg.zapret2.queue_num)
            self.evidence.begin()

    def sample_trace(self) -> None:
        if self.evidence is not None:
            self.evidence.sample()

    def finish_trace(self) -> dict:
        return self.evidence.finish() if self.evidence is not None else {}

    def stop(self) -> None:
        if self.lease is None or self.slot.lease is not self.lease:
            return
        self.runner(["systemctl", "stop", UNIT], check=False, timeout=10)
        state = self.runner(["systemctl", "is-active", UNIT], check=False, timeout=5).strip()
        if state not in worker.STOPPED:
            raise cmd.CommandError("zapret2: остановка не подтверждена")
        self.slot.release(self.lease)
        self.lease = None


class Controller:
    """Шаг выполняется в демоне перед выбором основного сервера (adrules снимает pin)."""

    def __init__(self, store, runtime=None):
        self.store = store
        self.runtime = runtime or Runtime()
        self.next_check = 0.0
        self.healthy = False
        self.ready = False
        self.cleanup_pending = False
        self.start_deadline: float | None = None
        self.cdn_expiry: _CdnExpiry | None = None
        self.cdn_gate_until: float | None = None
        self.vpn_cdn_retry: tuple[float, str] | None = None
        self.last_error = ""
        self.probe_failure = "probe_failed"
        self.last_transport_ok_at: float | None = None
        self.transport_probes: dict[str, dict] = {}
        self.comparison: list[dict] | None = None
        self.comparison_trace: dict | None = None
        self.view = {"state": "off", "reason": "off"}

    def _read_budget(self, cfg: Config) -> ProbeBudget | None:
        try:
            raw = self.store.get_meta(BUDGET)
        except sqlite3.Error:
            return None
        return read_probe_budget(raw, cfg.zapret2.daily_probe_mb, now=time.time())

    def _budget(self, cfg: Config, *, single_probe: bool = False, vpn: bool = False,
                preserve_admission: bool = False) -> bool:
        budget = self._read_budget(cfg)
        charge = probe_charge(cfg.zapret2, single_probe=single_probe)
        reserve = PROBE_CHARGE if cfg.zapret2.mode == "selective" and not vpn else 0
        if budget is None or budget.remaining_bytes < charge + reserve:
            return False
        if preserve_admission and probe_admission(cfg.zapret2, budget.remaining_bytes - charge):
            return False
        try:
            self.store.set_meta(BUDGET, json.dumps({
                "day": budget.day, "bytes": budget.spent_bytes + charge,
            }))
        except sqlite3.Error:
            return False
        return True

    @staticmethod
    def _request(url: str, port: int, password: str, user_agent: str, cancel,
                 *, max_total: float = VPN_CONTROL_SECONDS, silence: float = 4,
                 min_body: int = 16 * 1024, tls_timeout: float | None = None,
                 range_end: int = 0, require_exact_range: bool = False) -> DownloadResult:
        from .generator import builder
        from .watch import checks

        return checks.http_get_via_proxy(
            "127.0.0.1", port, url, proxy_user=builder.PROBE_USER,
            proxy_pass=password, timeout=5, tls_timeout=tls_timeout, silence=silence,
            max_total=max_total,
            max_bytes=PROBE_BYTES, min_body=min_body, range_end=range_end,
            require_exact_range=require_exact_range,
            user_agent=user_agent, cancel=cancel,
        )

    def _expiry_for(self, settings: Zapret2) -> _CdnExpiry | None:
        stamp = probe_expiry(settings)
        if stamp is None:
            return None
        if self.cdn_expiry is None or self.cdn_expiry.wall != stamp:
            self.cdn_expiry = _CdnExpiry.from_timestamp(stamp)
        return self.cdn_expiry

    def probe(self, cfg: Config, applied: dict, cancel) -> bool:
        from .generator import builder

        password, _ = builder.probe_state(applied)
        z = cfg.zapret2
        self.transport_probes = {}
        if z.youtube_transport_probe and (not configured(cfg) or not password):
            return False
        expiry = self._expiry_for(z)
        for index, url in enumerate(z.probe_urls):
            media_transport = z.youtube_transport_probe and index == 1
            media_file = media_transport and urlsplit(url).path == "/videoplayback"
            limit = YOUTUBE_TRANSPORT_MAX_SECONDS
            if expiry:
                limit = min(limit, expiry.remaining())
            if limit <= 0:
                self.probe_failure = CDN_EXPIRED
                return False
            options = {}
            if z.youtube_transport_probe:
                options = {"max_total": limit,
                           "tls_timeout": YOUTUBE_TRANSPORT_TLS_SECONDS}
                if media_transport:
                    options["min_body"] = 0
                    if media_file:
                        options["range_end"] = PROBE_BYTES
                        options["require_exact_range"] = True
                else:
                    options["silence"] = YOUTUBE_PAGE_SILENCE_SECONDS
            started = time.monotonic()
            started_at = time.time() if z.youtube_transport_probe else None
            verdict = self._request(url, z.probe_port, password or "",
                                    cfg.probe.user_agent, cancel, **options)
            first_tls_timeout_ms = None
            if expiry and expiry.remaining() <= 0:
                self.probe_failure = CDN_EXPIRED
                return False
            if (media_transport and not verdict.ok and verdict.phase == "tls"
                    and verdict.kind == "timeout" and (cancel is None or not cancel.is_set())
                    and self.runtime.alive(z.queue_num) and self._budget(cfg, single_probe=True)):
                first_tls_timeout_ms = round((time.monotonic() - started) * 1000)
                if expiry:
                    limit = min(YOUTUBE_TRANSPORT_MAX_SECONDS, expiry.remaining())
                    if limit <= 0:
                        self.probe_failure = CDN_EXPIRED
                        return False
                    options["max_total"] = limit
                verdict = self._request(url, z.probe_port, password, cfg.probe.user_agent,
                                        cancel, **options)
                if expiry and expiry.remaining() <= 0:
                    self.probe_failure = CDN_EXPIRED
                    return False
            ok = verdict.ok
            if media_transport:
                ok = ok and (verdict.range_verified if media_file else verdict.status in (200, 204))
            if z.youtube_transport_probe:
                row = {
                    "ok": ok, "phase": verdict.phase,
                    "kind": verdict.kind or ("ok" if ok else "range" if media_file else "http"),
                    "http": 0 if verdict.phase == "connect" else verdict.status,
                    "connect_http": verdict.status if verdict.phase == "connect" else 0,
                    "bytes": verdict.downloaded,
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                    "started_at": started_at,
                    **({} if media_transport else {"page_kind": youtube_probe_page_kind(url)}),
                }
                if verdict.tls_wait is not None:
                    row["tls_wait"] = asdict(verdict.tls_wait)
                if media_file:
                    row["range_verified"] = ok
                if first_tls_timeout_ms is not None:
                    row["first_tls_timeout_ms"] = first_tls_timeout_ms
                self.transport_probes["cdn" if media_transport else "page"] = row
            if not ok:
                if z.youtube_transport_probe:
                    self.probe_failure = ("youtube_cdn_probe_failed" if media_transport
                                          else "youtube_page_probe_failed")
                return False
        return True

    def _control(self, cfg: Config, url: str, port: int, password: str, agent: str, cancel):
        """До пяти разрешённых переходов VPN за общий срок 8 с; URL остаётся приватным."""
        from .watch.checks import DownloadResult

        deadline = time.monotonic() + 8
        seen = {url}
        hops, redirect = 0, "none"
        last_result, last_url, last_hops = None, url, 0
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                result = last_result or DownloadResult(False, kind="timeout", phase="connect")
                return result, last_url, last_hops, "time_limit"
            result = self._request(url, port, password, agent, cancel, max_total=remaining)
            last_result, last_url, last_hops = result, url, hops
            if not result.ok and time.monotonic() >= deadline:
                return result, url, hops, "time_limit"
            if result.phase == "connect" or result.status not in REDIRECT_CODES:
                return result, url, hops, redirect
            target = _redirect_target(url, result.location, cfg.zapret2.domains)
            if target is None:
                return result, url, hops, "blocked"
            if target in seen:
                return result, url, hops, "loop"
            if hops == REDIRECT_LIMIT:
                return result, url, hops, "hop_limit"
            seen.add(target)
            url, hops, redirect = target, hops + 1, "followed"

    def _compare(self, cfg: Config, applied: dict, vpn_port: int, cancel) -> list[dict]:
        from .generator import builder
        from .watch import checks

        password, _ = builder.probe_state(applied)
        if not password or not vpn_port:
            return []
        agent = checks.pick_agent(cfg.probe.user_agent)
        rows = []
        for index, url in enumerate(cfg.zapret2.probe_urls, 1):
            for path, port in (("vpn", vpn_port), ("zapret2", cfg.zapret2.probe_port)):
                if cancel is not None and cancel.is_set():
                    return rows
                if path == "vpn":
                    result, url, hops, redirect = self._control(
                        cfg, url, port, password, agent, cancel)
                else:
                    # Тот же конечный адрес, который запросил VPN; свой редирект не скрываем.
                    result = self._request(url, port, password, agent, cancel)
                    hops, redirect = 0, "none"
                connect = result.phase == "connect"
                rows.append({
                    "probe": index, "path": path, "phase": result.phase,
                    "kind": result.kind or "ok", "ok": result.ok,
                    "http": 0 if connect else result.status,
                    "connect_http": result.status if connect else 0,
                    "bytes": result.downloaded,
                    "redirects": hops, "redirect": redirect,
                })
        return rows

    def _fallback_vpn_control(
        self, cfg: Config, applied: dict, port: int, cancel, *,
        gate_closed: bool, routed_back: bool, stopped: bool, target: str, retry: bool = False,
    ) -> _VpnControl:
        from .generator import builder

        if not gate_closed:
            return _VpnControl("not_run", "gate_not_closed")
        if not routed_back:
            return _VpnControl("not_run", "route_not_restored")
        if not stopped:
            return _VpnControl("not_run", "worker_not_stopped")
        if cancel is not None and cancel.is_set():
            return _VpnControl("not_run", "cancelled")
        urls = cfg.zapret2.probe_urls
        index = 1 if target == "cdn" else 0
        if len(urls) <= index:
            return _VpnControl("not_run", "no_probe_url")
        if not port:
            return _VpnControl("not_run", "no_vpn_probe_port")
        password, _ = builder.probe_state(applied)
        if not password:
            return _VpnControl("not_run", "no_probe_credentials")
        expiry = self._expiry_for(cfg.zapret2) if target == "cdn" else None
        if expiry and expiry.remaining() <= 0:
            return _VpnControl("not_run", CDN_EXPIRED)
        if not self._budget(cfg, single_probe=True, vpn=True, preserve_admission=retry):
            return _VpnControl("not_run", "budget_unavailable")
        url = urls[index]
        media_range = target == "cdn" and urlsplit(url).path == "/videoplayback"
        options = {}
        if media_range:
            options = {"min_body": PROBE_BYTES, "range_end": PROBE_BYTES,
                       "require_exact_range": True}
        elif target == "cdn":
            options = {"min_body": 0}
        deadline = time.monotonic() + VPN_CONTROL_SECONDS
        if expiry:
            remaining = min(VPN_CONTROL_SECONDS, expiry.remaining())
            if remaining <= 0:
                return _VpnControl("not_run", CDN_EXPIRED)
            options["max_total"] = remaining
        result = self._request(url, port, password, cfg.probe.user_agent, cancel, **options)
        redirect = None
        if media_range and result.phase == "headers" and result.status in REDIRECT_CODES:
            result, redirect = self._follow_cdn_redirect(
                cfg, result, url, port, password, cancel, deadline, expiry,
            )
        if result.kind == "cancelled":
            return _VpnControl("not_run", "cancelled", result, redirect)
        if expiry and expiry.remaining() <= 0:
            return _VpnControl("not_run", CDN_EXPIRED, result, redirect)
        ok = result.ok
        if media_range:
            ok = ok and result.range_verified
        elif target == "cdn":
            ok = ok and result.status in (200, 204)
        if ok:
            return _VpnControl("pass", "ok", result, redirect)
        reason = ("cdn_redirect_unconfirmed" if redirect and result.status in REDIRECT_CODES
                  else "request_failed")
        return _VpnControl("fail", reason, result, redirect)

    def _follow_cdn_redirect(
        self, cfg: Config, first: DownloadResult, url: str, port: int, password: str, cancel,
        deadline: float, original_expiry: _CdnExpiry | None,
    ) -> tuple[DownloadResult, _CdnRedirect]:
        target = _redirect_target(url, first.location, cfg.zapret2.domains)
        if target is None:
            return first, _CdnRedirect(first.status, "blocked")
        parts = urlsplit(target)
        if parts.path != "/videoplayback" or not valid_youtube_cdn_host(parts.hostname or ""):
            return first, _CdnRedirect(first.status, "blocked")
        changed_host = parts.hostname != urlsplit(url).hostname
        if target == url:
            return first, _CdnRedirect(first.status, "loop", changed_host)
        target_expiry = _CdnExpiry.from_timestamp(youtube_cdn_expiry(target))
        expiries = [expiry for expiry in (original_expiry, target_expiry) if expiry is not None]
        if any(expiry.remaining() <= 0 for expiry in expiries):
            return first, _CdnRedirect(first.status, "expired", changed_host)
        if cancel is not None and cancel.is_set():
            return first, _CdnRedirect(first.status, "cancelled", changed_host)
        if time.monotonic() >= deadline:
            return first, _CdnRedirect(first.status, "time_limit", changed_host)
        if not self._budget(cfg, single_probe=True, vpn=True, preserve_admission=True):
            return first, _CdnRedirect(first.status, "budget_unavailable", changed_host)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return first, _CdnRedirect(first.status, "time_limit", changed_host)
        expiry_remaining = min((expiry.remaining() for expiry in expiries), default=remaining)
        remaining = min(remaining, expiry_remaining)
        if remaining <= 0:
            return first, _CdnRedirect(first.status, "expired", changed_host)
        result = self._request(target, port, password, cfg.probe.user_agent, cancel,
                               min_body=PROBE_BYTES, range_end=PROBE_BYTES,
                               require_exact_range=True, max_total=remaining)
        if any(expiry.remaining() <= 0 for expiry in expiries):
            return first, _CdnRedirect(first.status, "expired", changed_host)
        state = "hop_limit" if result.status in REDIRECT_CODES else "followed"
        return result, _CdnRedirect(first.status, state, changed_host)

    def _record_vpn_control(
        self, target: str, control: _VpnControl, *, retry: bool = False,
    ) -> None:
        verdict, reason, result = control.verdict, control.reason, control.result
        at = time.time()
        attempt = {"verdict": verdict, "reason": reason, "at": at}
        if result is not None:
            connect = result.phase == "connect"
            attempt.update(phase=result.phase, kind=result.kind or ("ok" if verdict == "pass"
                                                                    else "http"),
                           http=0 if connect else result.status, bytes=result.downloaded,
                           connect_http=result.status if connect else 0)
            if target == "cdn" and verdict == "pass" and result.range_verified:
                attempt["range_verified"] = True
        if control.redirect is not None:
            attempt["redirect"] = {
                "http": control.redirect.http, "state": control.redirect.state,
                "host_changed": control.redirect.host_changed,
            }
        attempts = self.view.get("vpn_control_attempts", []) if retry else []
        self.view["vpn_control_attempts"] = [*attempts, attempt]
        if not retry or verdict != "not_run":
            self.view.update(vpn_control=verdict, vpn_control_reason=reason,
                             vpn_control_target=target, vpn_control_at=at)

    def _retry_cdn_control(self, cfg: Config, applied: dict, port: int, cancel, now: float) -> None:
        if self.vpn_cdn_retry is None:
            return
        due, url = self.vpn_cdn_retry
        if now < due:
            return
        self.vpn_cdn_retry = None
        self.view["vpn_control_retry_pending"] = False
        if now + VPN_CONTROL_SECONDS >= self.next_check or cfg.zapret2.probe_urls[1] != url:
            return
        stopped = (not self.runtime.alive(cfg.zapret2.queue_num)
                   and not worker.runtime_stalled(self.runtime))
        control = self._fallback_vpn_control(
            cfg, applied, port, cancel, gate_closed=True, routed_back=True,
            stopped=stopped, target="cdn", retry=True,
        )
        self._record_vpn_control("cdn", control, retry=True)

    def step(self, cfg: Config, applied: dict, now: float, apply, *, allowed=True,
             vpn_probe_port: int = 0, cancel=None) -> bool:
        from .generator import builder

        step_started = time.monotonic()
        present = any(o.get("tag") == OUT for o in applied.get("outbounds", []))
        comparing = cfg.zapret2.mode == "compare"
        selective = cfg.zapret2.mode == "selective"
        finished = comparing and self.comparison is not None
        cancelled = cancel is not None and cancel.is_set()
        wanted = (cfg.zapret2.probe_enabled and allowed and not finished and not cancelled
                  and not self.cleanup_pending
                  and not builder.applied_whole(applied))
        if finished and not present and not self.ready and self.view["state"] == "compared":
            return False
        if (not finished and not wanted and not present and not self.ready
                and not self.cleanup_pending):
            self.start_deadline = None
            self.vpn_cdn_retry = None
            self.view = {"state": "off", "reason": "off"}
            return False
        reason = "off" if not wanted else "waiting_for_probe_urls"
        changed = False
        starting = False
        check_vpn = False
        try:
            if wanted and configured(cfg):
                expiry = self._expiry_for(cfg.zapret2)
                if expiry is not None and expiry.remaining() < 1:
                    if (not present and not self.ready and self.view.get("reason") == CDN_EXPIRED
                            and self.view.get("gate_closed") is True):
                        return False
                    raise ValueError(CDN_EXPIRED)
                if (selective and not self.ready and not active(applied)
                        and now < self.next_check and self.view.get("state") == "fallback"
                        and self.view.get("gate_closed") is True):
                    # During cooldown the optional control uses only the VPN probe inbound.
                    self._retry_cdn_control(cfg, applied, vpn_probe_port, cancel, now)
                    return False
                self.vpn_cdn_retry = None
                if selective and (not self.ready or now >= self.next_check):
                    budget = self._read_budget(cfg)
                    if probe_admission(cfg.zapret2, budget.remaining_bytes if budget else None):
                        if (not present and self.view.get("reason") == "probe_budget"
                                and self.view.get("gate_closed") is True):
                            return False
                        raise ValueError("probe_budget")
                keep_direct = self.ready and self.healthy and active(applied)
                scaffold = patch(applied, cfg, enabled=keep_direct)
                if scaffold != applied:
                    # До новой пробы оставляем только служебный маршрут. В применённом
                    # Xray может ещё быть клиентское правило от предыдущего контроллера.
                    self.cdn_gate_until = None
                    self.runtime.gate()
                    target = patch(applied, cfg) if keep_direct else scaffold
                    changed = apply(target, applied)
                    if not changed:
                        raise ValueError("apply_failed")
                    if self.healthy:
                        self.healthy = False
                        self.next_check = now
                    self.start_deadline = now + START_WAIT
                    self.view = {"state": "preparing", "reason": "probe_inbound"}
                    return changed
                if not self.ready and now >= self.next_check:
                    self.runtime.gate()
                    starting = True
                    self.runtime.start(cfg)
                    self.ready = True
                    self.start_deadline = now + START_WAIT
                    self.view = {"state": "preparing", "reason": "nfqueue"}
                    return False  # следующая итерация подтвердит живую очередь
                if self.ready:
                    if not self.runtime.alive(cfg.zapret2.queue_num):
                        if worker.runtime_stalled(self.runtime):
                            raise ValueError("queue_stalled")
                        if self.start_deadline is not None and now < self.start_deadline:
                            return False  # гейт остаётся закрыт до подтверждения очереди
                        raise ValueError("worker_start_timeout" if self.start_deadline is not None
                                         else "worker_down")
                    self.start_deadline = None
                if self.ready and now >= self.next_check:
                    self.healthy = False
                    if not self._budget(cfg):
                        raise ValueError("probe_budget")
                    if comparing:
                        self.runtime.gate(45)
                        self.comparison = self._compare(cfg, applied, vpn_probe_port, cancel)
                        self.runtime.sample_trace()
                    else:
                        self.runtime.gate(probe_lease(cfg.zapret2.check_seconds + 60, expiry))
                        self.probe_failure = "probe_failed"
                        if not self.probe(cfg, applied, cancel):
                            if worker.runtime_stalled(self.runtime):
                                raise ValueError("queue_stalled")
                            raise ValueError(self.probe_failure)
                        if cfg.zapret2.youtube_transport_probe:
                            self.last_transport_ok_at = time.time()
                        self.healthy = True
                        self.last_error = ""
                        self.next_check = now + cfg.zapret2.check_seconds
                if self.healthy and not comparing and (cancel is None or not cancel.is_set()):
                    if not self.runtime.alive(cfg.zapret2.queue_num):
                        raise ValueError("queue_stalled" if worker.runtime_stalled(self.runtime)
                                         else "worker_down")
                    # Старый удачный GET не продлевает разрешение бесконечно.
                    lease = max(1, int(self.next_check - now) + 60)
                    gate_started = time.monotonic()
                    lease = probe_lease(lease, expiry)
                    gate_until = gate_started + lease
                    self.runtime.gate(lease)
                    target = patch(applied, cfg, enabled=True)
                    changed = target != applied and apply(target, applied)
                    if target != applied and not changed:
                        raise ValueError("apply_failed")
                    self.cdn_gate_until = gate_until if expiry is not None else None
                    valid_until = time.time() + max(0, gate_until - time.monotonic())
                    if expiry is not None:
                        valid_until = min(valid_until, expiry.wall)
                    self.view = {"state": "active", "reason": (
                                     "youtube_transport_ok" if cfg.zapret2.youtube_transport_probe
                                     else "probes_ok"),
                                 "valid_until": valid_until}
                    if cfg.zapret2.youtube_transport_probe and self.transport_probes:
                        self.view["transport_probes"] = self.transport_probes
                    if self.last_transport_ok_at is not None:
                        self.view["last_transport_ok_at"] = self.last_transport_ok_at
                    return changed
                reason = self.last_error or "retry_wait"
        except (OSError, ValueError, cmd.CommandError) as exc:
            # Ни URL, ни argv/вывод nfqws2, ни пароль служебного входа не публикуются.
            probe_errors = {"probe_failed", "youtube_cdn_probe_failed",
                            "youtube_page_probe_failed"}
            codes = {"queue_busy", "unsafe_files", "unsafe_directory", "worker_down",
                     "queue_stalled",
                     "bundle_mismatch", "bad_worker_options", "lua_init_failed",
                     "probe_budget", "apply_failed", CDN_EXPIRED,
                     "worker_unit_busy", "worker_handoff_pending", "worker_start_timeout",
                     *probe_errors}
            reason = str(exc) if isinstance(exc, ValueError) and str(exc) in codes else (
                "dependency_missing" if isinstance(exc, FileNotFoundError) else "runtime_failed")
            self.last_error = reason
            self.next_check = (now if reason in (CDN_EXPIRED, "probe_budget")
                               else now + cfg.zapret2.retry_seconds)
            check_vpn = (reason in ("worker_down", "queue_stalled") or reason in probe_errors
                         or (reason == "probe_budget" and active(applied)))
        self.healthy = False
        self.cdn_gate_until = None
        gate_closed = True
        try:
            self.runtime.gate()
        except cmd.CommandError:
            gate_closed = False  # очередь всё ещё без bypass; lease сам истечёт
        try:
            finished = comparing and self.comparison is not None
            target = patch(applied, cfg, probe=not finished
                           and reason not in (CDN_EXPIRED, "probe_budget"))
            changed = target != applied and apply(target, applied)
            routed_back = (target == applied or changed) and reason != "apply_failed"
        except (ValueError, cmd.CommandError, OSError):
            routed_back = False
        stopped = True
        if self.ready or present or starting or self.cleanup_pending:
            try:
                self.runtime.stop()
            except (OSError, cmd.CommandError):
                reason = "stop_failed"
                stopped = False
        self.ready = False
        self.start_deadline = None
        self.vpn_cdn_retry = None
        self.cleanup_pending = not stopped
        if comparing and self.comparison is not None:
            if stopped and self.comparison_trace is None:
                self.comparison_trace = self.runtime.finish_trace()
            complete = len(self.comparison) == 4 and all(
                row["kind"] != "cancelled" for row in self.comparison)
            cleaned = routed_back and gate_closed and stopped
            self.view = {"state": "compared" if cleaned else "blocked",
                         "reason": ("comparison_done" if complete else "comparison_incomplete")
                         if cleaned else "comparison_cleanup_failed",
                         "gate_closed": gate_closed, "probes": self.comparison,
                         "trace": self.comparison_trace or {}}
            return changed
        self.view = {"state": "fallback" if routed_back and stopped else "blocked",
                     "reason": reason, "gate_closed": gate_closed}
        if self.last_transport_ok_at is not None:
            self.view["last_transport_ok_at"] = self.last_transport_ok_at
        if (reason in ("youtube_page_probe_failed", "youtube_cdn_probe_failed")
                and self.transport_probes):
            self.view["transport_probes"] = self.transport_probes
        if cfg.zapret2.mode == "selective" and check_vpn:
            cdn = self.transport_probes.get("cdn", {})
            cdn_tls_timeout = (reason == "youtube_cdn_probe_failed"
                               and cdn.get("phase") == "tls" and cdn.get("kind") == "timeout")
            cdn_range_failed = (reason == "youtube_cdn_probe_failed"
                                and urlsplit(cfg.zapret2.probe_urls[1]).path == "/videoplayback"
                                and (cdn.get("kind") == "range" or cdn.get("http") == 206))
            target = "cdn" if cdn_tls_timeout or cdn_range_failed else "page"
            control = self._fallback_vpn_control(
                cfg, applied, vpn_probe_port, cancel, gate_closed=gate_closed,
                routed_back=routed_back, stopped=stopped, target=target,
            )
            self._record_vpn_control(target, control)
            due = now + (time.monotonic() - step_started) + VPN_CDN_RETRY_DELAY
            if (target == "cdn" and control.verdict == "fail" and control.result is not None
                    and control.redirect is None and control.result.kind in VPN_CDN_RETRY_KINDS
                    and due + VPN_CONTROL_SECONDS < self.next_check):
                self.vpn_cdn_retry = (due, cfg.zapret2.probe_urls[1])
                self.view["vpn_control_retry_pending"] = True
        return changed

    def step_standalone(self, cfg: Config, applied: dict, now: float, apply,
                        *, allowed: bool, blocked_reason: str = "capture_not_ready",
                        cancel=None) -> None:
        """Keep selected domains blocked until both NFQUEUE and the route are ready."""
        reason = blocked_reason
        queue = cfg.zapret2.queue_num
        live_route = active(applied)
        try:
            if allowed and (cancel is None or not cancel.is_set()):
                if self.cleanup_pending:
                    self.close()
                if not self.ready and now >= self.next_check:
                    self.runtime.gate()
                    self.cleanup_pending = True
                    self.runtime.start(cfg)
                    self.cleanup_pending = False
                    self.ready = True
                    self.start_deadline = now + START_WAIT
                if self.ready and self.runtime.alive(queue):
                    if cancel is not None and cancel.is_set():
                        raise ValueError("stopping")
                    self.start_deadline = None
                    # Measure from the start of the nft request, never overstate its TTL.
                    valid_until = time.time() + STANDALONE_LEASE
                    self.runtime.gate(STANDALONE_LEASE)
                    if not live_route:
                        target = standalone_route(applied, enabled=True)
                        if not apply(target, applied):
                            raise ValueError("apply_failed")
                    self.view = {"state": "active", "reason": "worker_ready",
                                 "valid_until": valid_until, "without_vpn": True}
                    return
                if self.ready and worker.runtime_stalled(self.runtime):
                    raise ValueError("queue_stalled")
                if self.start_deadline is not None and now < self.start_deadline:
                    self.view = {"state": "preparing", "reason": "nfqueue"}
                    return
                if self.ready:
                    raise ValueError("worker_start_timeout" if self.start_deadline is not None
                                     else "worker_down")
                reason = self.last_error or "retry_wait"
        except (OSError, ValueError, cmd.CommandError) as exc:
            codes = {"queue_busy", "unsafe_files", "unsafe_directory", "worker_down",
                     "queue_stalled",
                     "bundle_mismatch", "bad_worker_options", "lua_init_failed",
                     "worker_start_timeout", "apply_failed", "worker_unit_busy",
                     "worker_handoff_pending", "stopping"}
            reason = (str(exc) if isinstance(exc, ValueError) and str(exc) in codes
                      else "dependency_missing" if isinstance(exc, FileNotFoundError)
                      else "runtime_failed")
            self.last_error = reason
            self.next_check = now + cfg.zapret2.retry_seconds
        closed = True
        try:
            self.close()  # Flush the TTL set before stopping the worker.
        except (OSError, cmd.CommandError):
            closed = False
            if self.cleanup_pending:
                reason = "stop_failed"
        if live_route:
            try:
                if not apply(standalone_route(applied, enabled=False), applied):
                    reason = "apply_failed"
            except (OSError, cmd.CommandError, ValueError):
                reason = "apply_failed"
        preparing = (closed and reason in STANDALONE_PREPARING_REASONS
                     and (cancel is None or not cancel.is_set()))
        self.view = {"state": "preparing" if preparing else "blocked",
                     "reason": reason, "gate_closed": closed}

    def close(self) -> None:
        self.cdn_gate_until = None
        if not self.ready and not self.cleanup_pending:
            return
        try:
            self.runtime.gate()
        finally:
            self.start_deadline = None
            self.cleanup_pending = True
            self.ready = self.healthy = False
            self.runtime.stop()
            self.cleanup_pending = False
            self.view = {"state": "off", "reason": "off"}
