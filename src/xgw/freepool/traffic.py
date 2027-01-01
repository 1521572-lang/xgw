"""Трафик устройств через бесплатный пул (веха М2б.1): кого из проверенных серверов пула
допустить к трафику и в каком порядке, какие устройства идут через пул.

Решение заказчика 29.10.2026: сначала одно устройство — у него в панели «Бесплатные серверы»
(managed.routes[адрес] = POOL_ROUTE), остальной дом идёт через подписку. Серверы пула ведёт
обычный движок XGW: балансировщик «pool» в рабочем конфиге Xray (generator/builder.py), пробы
ядра, закреплённый основной (демон). Пул пуст — у устройства закрыто (R05), а не подписка.

Допуск (часть R30): своя свежая проверка шлюзом — OK или SLOW не старше FRESH; страна по
фактическому выходу — в регионе пула (strict — только он); ядро — Xray или sing-box; адрес
сервера — IPv4 в ссылке, а не имя (до закрепления имён в работающем ядре). Туннели (SSTP
VPN Gate, до М2в — OpenVPN) — отдельным шагом М2б.3 (решение заказчика 29.10.2026). Показатели
каталога и имя сервера в
допуске и порядке не участвуют: порядок — OK раньше SLOW, затем скорость проверки шлюза."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import time
from collections import Counter, defaultdict
from collections.abc import Collection
from dataclasses import dataclass
from enum import StrEnum
from statistics import median

from .. import managed
from ..config import Config
from ..model import ServerNode
from ..parsers.common import SingboxSpec
from ..paths import Paths
from ..watch import speed
from . import regions
from .models import CHECK_PHASE_SCHEMA, Access, Backend, Variant
from .store import PoolStore, catalog_fresh

POOL_ROUTE = managed.POOL_ROUTE  # managed.routes[адрес] — устройство через бесплатные серверы
# Серверы списков перепроверяются раз в 2 часа (pool.LIST_CHECK_EVERY): час — запас на очередь.
FRESH = 3 * 3600.0
# Сервер балансировщика «pool» держит место со старой удачной проверкой до KEEP: его
# перепроверка — первой в очереди (pool.FreePool.next_checks), и после сна или выключения шлюза
# устройства не закрываются, пока проверки догоняют; живость тем временем видят пробы ядра.
# Молчит у проб ядра — перепроверяется вне очереди и с неудачей выбывает (М3, восстановление).
KEEP = 24 * 3600.0
MEMBERS = 8  # серверов пула в балансировщике «pool» (живых выбирают пробы ядра)
SOURCE_PREFIX = "pool:"  # ServerNode.source серверов пула: «pool:<источник>»


@dataclass(frozen=True)
class TrafficServer:
    """Допущенный к трафику сервер пула: узел для сборки, вариант (закрепление адреса —
    probe.server_hosts) и скорость последней проверки шлюза, байт/с."""

    node: ServerNode
    variant: Variant
    verdict: str
    speed: float


def pool_devices(cfg: Config) -> list[str]:
    """Адреса устройств, которые идут через бесплатные серверы."""
    return sorted(ip for ip, server in cfg.managed.routes.items() if server == POOL_ROUTE)


def whole_house(cfg: Config) -> bool:
    """Весь дом через бесплатные серверы (free_pool.mode = on, веха М2б.2): подписка — только
    несущий канал входов демона (generator/builder.py, pool_all)."""
    return cfg.free_pool.mode == "on"


def pool_active(cfg: Config) -> bool:
    """Через пул идёт трафик: весь дом или хотя бы одно устройство."""
    return whole_house(cfg) or bool(pool_devices(cfg))


def wanted_regions(cfg: Config) -> list[str]:
    """Регион пула и, при region_policy = preferred, запасные регионы."""
    pool = cfg.free_pool
    extra = pool.fallback_regions if pool.region_policy == "preferred" else []
    return [pool.region, *[item for item in extra if item != pool.region]]


def policy_identity(cfg: Config) -> str:
    """Эффективная политика допуска и область применения кеша скорости."""
    pool = cfg.free_pool
    if pool.mode == "off" or cfg.zapret2.mode == "standalone":
        fields = ("off",)
    else:
        scope = "house" if whole_house(cfg) else ("devices" if pool_devices(cfg) else "observe")
        fields = (scope, pool.region_policy, wanted_regions(cfg), sorted(set(pool.providers)),
                  pool.retain_active_on_catalog_stale, pool.geo_ttl_seconds,
                  geo_source(cfg), pool.wan_public_identity)
    return hashlib.sha256(json.dumps(fields, separators=(",", ":")).encode()).hexdigest()


def _node(variant: Variant, country: str) -> ServerNode:
    singbox = None
    if variant.singbox is not None:
        singbox = SingboxSpec(
            main=copy.deepcopy(variant.singbox.get("main") or {}),
            endpoint=bool(variant.singbox.get("endpoint")),
            extra=copy.deepcopy(list(variant.singbox.get("extra") or [])),
        )
    return ServerNode(
        # Отпечаток — id варианта (32 hex): с 8-значными отпечатками подписки не совпадает.
        fingerprint=variant.variant_id,
        name=variant.name or f"{variant.provider} {variant.host or variant.address}",
        country=country.lower() if len(country) == 2 and country.isalpha() else "xx",
        protocol=variant.protocol,
        address=variant.host or variant.address,
        port=variant.port,
        outbound=copy.deepcopy(variant.outbound) if variant.outbound is not None else {},
        source=f"{SOURCE_PREFIX}{variant.provider}",
        singbox=singbox,
    )


class Admission(StrEnum):
    ELIGIBLE = "eligible"
    POOL_OFF = "pool_off"
    BACKEND = "unsupported_backend"
    ADDRESS = "no_ipv4"
    UNCHECKED = "unchecked"
    CHECK_FAILED = "check_failed"
    STALE = "stale_check"
    CATALOG_STALE = "catalog_stale"
    CREDENTIAL_EXPIRED = "credentials_expired"
    CREDENTIAL_RECHECK = "credentials_recheck"
    CERTIFICATE_TIME = "certificate_time_invalid"
    EGRESS = "egress_unverified"
    EGRESS_EXPIRED = "region_evidence_expired"
    EGRESS_CONFLICT = "egress_conflict"
    REGION = "outside_region"


@dataclass
class AdmissionSnapshot:
    servers: list[TrafficServer]
    region_valid_until: float | None = None
    denied_region: Admission | None = None
    expired_region: bool = False


REGIONAL_REFUSALS = frozenset({
    Admission.EGRESS, Admission.EGRESS_EXPIRED, Admission.EGRESS_CONFLICT, Admission.REGION,
})


def country_code(value: object) -> str:
    country = str(value or "").strip().upper()
    return country if len(country) == 2 and country.isascii() and country.isalpha() else ""


def geo_source(cfg: Config) -> str:
    return hashlib.sha256(cfg.probe.trace_url.strip().encode("utf-8")).hexdigest()


def evidence_time(value: object) -> float:
    if isinstance(value, bool):
        return 0.0
    try:
        when = float(value or 0)
    except (TypeError, ValueError, OverflowError):
        return 0.0
    return when if math.isfinite(when) and when > 0 else 0.0


def check_time(record: dict, now: float | None) -> float:
    when = evidence_time(record.get("checked_at"))
    return when if now is None or when <= now else 0.0


def geo_checked_at(record: dict) -> float:
    if not country_code(record.get("egress_country")):
        return 0.0
    checked = evidence_time(record.get("checked_at"))
    when = evidence_time(record.get("geo_checked_at", checked))
    return when if when <= checked else 0.0


def egress_evidence(cfg: Config, record: object, now: float) -> tuple[str, Admission | None]:
    if not isinstance(record, dict):
        return "", Admission.EGRESS
    source = geo_source(cfg)
    if record.get("geo_source", source) != source:
        return "", Admission.EGRESS
    if record.get("geo_conflict") is True:
        return "", Admission.EGRESS_CONFLICT
    when = geo_checked_at(record)
    if not 0 < when <= now:
        return "", Admission.EGRESS
    if now - when >= cfg.free_pool.geo_ttl_seconds:
        return "", Admission.EGRESS_EXPIRED
    return country_code(record.get("egress_country")), None


def credentials_match(variant: Variant, record: dict) -> bool:
    return variant.credential_expires_at == record.get("credential_expires_at", 0)


def _admission(
    cfg: Config, variant: Variant, record: object, now: float, wanted: list[str],
    *, catalog_fresh: bool, member: bool = False,
) -> Admission:
    if variant.credentials_expired(now):
        return Admission.CREDENTIAL_EXPIRED
    checked_at = check_time(record, now) if isinstance(record, dict) else 0.0
    if checked_at and record.get("verdict") == "CERT_TIME_INVALID":
        return Admission.CERTIFICATE_TIME
    if variant.backend not in (Backend.XRAY, Backend.SINGBOX):
        return Admission.BACKEND
    # Только адрес-литерал (публичный IPv4 — разбор списка): сервер добавляется в работающий
    # Xray через API, а имя такого сервера Xray до перезапуска разрешает своим DNS, мимо
    # закрепления публичными адресами (generator/diff.py, dns.hosts). Серверы с именем —
    # следующим шагом.
    if not variant.address:
        return Admission.ADDRESS
    if not checked_at:
        return Admission.UNCHECKED
    assert isinstance(record, dict)
    if str(record.get("verdict") or "") not in ("OK", "SLOW"):
        return Admission.CHECK_FAILED
    if not credentials_match(variant, record):
        return Admission.CREDENTIAL_RECHECK
    limit = KEEP if member and catalog_fresh else FRESH
    if now - checked_at > limit:
        return Admission.STALE
    country, missing = egress_evidence(cfg, record, now)
    if missing is not None:
        return missing
    if not any(regions.allowed(country, region) for region in wanted):
        return Admission.REGION
    if not (catalog_fresh or (member and cfg.free_pool.retain_active_on_catalog_stale)):
        return Admission.CATALOG_STALE
    return Admission.ELIGIBLE


ADMISSION_TEXT = {
    Admission.ELIGIBLE: "пригодны к добавлению",
    Admission.POOL_OFF: "пул выключен",
    Admission.BACKEND: "туннели SSTP к трафику устройств — следующим шагом",
    Admission.ADDRESS: "адрес сервера — имя, а не IPv4: к трафику — следующим шагом",
    Admission.UNCHECKED: "ещё не проверялся",
    Admission.CHECK_FAILED: "последняя проверка не прошла",
    Admission.STALE: "ждёт новой проверки",
    Admission.CATALOG_STALE: "каталог устарел или его дата неизвестна",
    Admission.CREDENTIAL_EXPIRED: "объявленный срок учётных данных истёк",
    Admission.CREDENTIAL_RECHECK: "для нового срока учётных данных нужна проверка",
    Admission.CERTIFICATE_TIME: "срок действия сертификата выхода не подходит",
    Admission.EGRESS: "страна выхода не подтверждена",
    Admission.EGRESS_EXPIRED: "срок подтверждения страны выхода истёк",
    Admission.EGRESS_CONFLICT: "противоречивые сведения о стране или адресе выхода",
    Admission.REGION: "выход вне выбранных регионов",
}


def refusal(cfg: Config, variant: Variant, record: object, now: float, *,
            catalog_fresh: bool, member: bool = False) -> str:
    """Причина отказа. При старом каталоге даже участнику нужна свежая проверка."""
    wanted = wanted_regions(cfg)
    outcome = _admission(cfg, variant, record, now, wanted,
                         catalog_fresh=catalog_fresh, member=member)
    if outcome == Admission.ELIGIBLE:
        return ""
    if outcome == Admission.STALE:
        limit = KEEP if member and catalog_fresh else FRESH
        return f"проверка старше {int(limit // 3600)} ч — ждёт новой"
    if outcome == Admission.REGION:
        country, _ = egress_evidence(cfg, record, now)
        return f"выход {country or 'не определён'} — не в регионе {', '.join(wanted)}"
    return ADMISSION_TEXT[outcome]


FAILURE_VERDICTS = frozenset({
    "UNTESTED", "FROZEN", "BODY_RESET", "STALL_BEFORE_BODY", "CONNECT_FAIL", "TIMEOUT", "CANCELLED",
    "CERT_TIME_INVALID",
})
FAILURE_STAGES = frozenset({"endpoint_validation", "core_missing", "core_config", "core_start",
                            "core_stop", "download", "outbound_tls"})
PROBE_PHASES = frozenset({"connect", "proxy_connect", "tls", "request", "headers", "body"})
PROBE_KINDS = frozenset({
    "connect", "proxy", "tls", "http", "range", "stall", "truncated", "timeout",
    "reset", "io", "cancelled",
    "certificate_time",
})
POOL_PROTOCOLS = frozenset({
    "anytls", "hysteria2", "shadowsocks", "socks", "sstp", "trojan", "tuic", "vless", "vmess",
    "wireguard",
})
FAILURE_FIELDS = ("source", "backend", "verdict", "stage", "phase", "kind", "http_status", "stale")
TLS_LIMITS = frozenset({"before_handshake", "handshake", "total"})
TLS_TIMES = ("pre_tls_ms", "budget_ms", "wait_ms")


def _known(value: object, allowed: frozenset[str]) -> str:
    return value if isinstance(value, str) and value in allowed else "unknown"


def _failure_group(source: str, variant: Variant, record: dict, now: float) -> tuple:
    stage = _known(record.get("stage"), FAILURE_STAGES)
    phase = _known(record.get("probe_phase"), PROBE_PHASES)
    kind = _known(record.get("probe_kind"), PROBE_KINDS)
    status = record.get("http_status")
    http_status = status if type(status) is int and 100 <= status <= 599 else 0
    return (
        source, variant.backend, _known(record.get("verdict"), FAILURE_VERDICTS),
        stage, phase, kind, http_status, now - float(record["checked_at"]) > FRESH,
    )


def _endpoint_coverage(backend: str, endpoints: Collection[Counter[bool]], checked: int) -> dict:
    represented = sum(outcomes.total() for outcomes in endpoints)
    return {
        "backend": backend,
        "checked_endpoints": len(endpoints),
        "endpoints_with_timeout": sum(outcomes[True] > 0 for outcomes in endpoints),
        "endpoints_all_timeouts": sum(outcomes[False] == 0 for outcomes in endpoints),
        "checked_variants_without_endpoint": checked - represented,
    }


def _tls_timeout_summary(backend: str, records: list[dict]) -> dict:
    limits: Counter[str] = Counter()
    measurements: dict[str, list[int]] = {field: [] for field in TLS_TIMES}
    missing = invalid = observed = sent_no_receive = received = 0
    for record in records:
        if "tls_wait" not in record:
            missing += 1
            continue
        timing = record["tls_wait"]
        limit = _known(timing.get("limit"), TLS_LIMITS) if isinstance(timing, dict) else "unknown"
        if limit == "unknown" or any(
            type(timing.get(field)) is not int or not 0 <= timing[field] < 2**63
            for field in TLS_TIMES
        ):
            invalid += 1
            continue
        limits[limit] += 1
        for field, values in measurements.items():
            values.append(timing[field])
        sent, got = timing.get("tcp_sent_bytes"), timing.get("tcp_received_bytes")
        if limit != "before_handshake" and all(
            type(value) is int and 0 <= value < 2**64 for value in (sent, got)
        ):
            observed += 1
            sent_no_receive += sent > 0 and got == 0
            received += got > 0
    return {
        "backend": backend, "timeouts": len(records), "timing_records": limits.total(),
        "missing_timing": missing, "invalid_timing": invalid,
        "limits": dict(sorted(limits.items())),
        "milliseconds": {field: {"min": min(values), "median": median(values), "max": max(values)}
                         for field, values in measurements.items() if values},
        "tcp_observed": observed, "tcp_sent_no_receive": sent_no_receive, "tcp_received": received,
    }


def candidate_report(
    cfg: Config, paths: Paths, now: float, *, region: str | None = None, explain: bool = False,
    checked_since: int | None = None, tls_timing: bool = False,
    horizon_minutes: tuple[int, ...] = (),
) -> dict:
    """Диагностика допуска новых участников из сохранённых каталогов и проверок."""
    store = PoolStore(paths, strict_reads=True)
    records = store.candidates()
    mode = cfg.free_pool.mode
    wanted = [region] if region else wanted_regions(cfg)
    totals: Counter[Admission] = Counter()
    horizons: dict[int, Counter] = {minute: Counter() for minute in horizon_minutes}
    groups: Counter[tuple[str, Admission, str]] = Counter()
    failures: Counter[tuple] = Counter()
    checked: Counter[str] = Counter()
    schema_records: Counter[str] = Counter()
    timeouts: Counter[tuple[str, str, str]] = Counter()
    tls_timeouts: dict[str, list[dict]] = defaultdict(list)
    protocols: dict[tuple[str, str], Counter[bool]] = defaultdict(Counter)
    endpoints: dict[str, dict[tuple[str, int, str], Counter[bool]]] = defaultdict(
        lambda: defaultdict(Counter),
    )
    withdrawn = {source: len(store.withdrawn(source)) for source in cfg.free_pool.providers}
    seen: set[str] = set()
    for source in cfg.free_pool.providers:
        for variant, last_seen in store.catalog_evidence(source):
            if variant.access != Access.FREE:
                continue
            key = variant.variant_id
            if key in seen:
                continue
            seen.add(key)
            record = records.get(key)
            if checked_since is not None and isinstance(record, dict):
                when = check_time(record, now)
                if checked_since <= when <= now:
                    backend = variant.backend
                    timed_out = record.get("verdict") == "TIMEOUT"
                    checked[backend] += 1
                    protocols[backend, _known(variant.protocol, POOL_PROTOCOLS)][timed_out] += 1
                    # Entries with different keys or sources may share a network endpoint.
                    host = (variant.address or variant.host).lower().rstrip(".")
                    if host and 1 <= variant.port <= 65535 and variant.transport in ("tcp", "udp"):
                        endpoints[backend][host, variant.port, variant.transport][timed_out] += 1
                    schema = record.get("check_phase_schema")
                    if type(schema) is int and schema == CHECK_PHASE_SCHEMA:
                        schema_records[backend] += 1
                    if timed_out:
                        stage = _known(record.get("stage"), FAILURE_STAGES)
                        phase = _known(record.get("probe_phase"), PROBE_PHASES)
                        timeouts[backend, stage, phase] += 1
                        if tls_timing and phase == "tls":
                            tls_timeouts[backend].append(record)
            if mode == "off":
                outcome = Admission.POOL_OFF
            else:
                outcome = _admission(
                    cfg, variant, record, now, wanted, catalog_fresh=catalog_fresh(last_seen, now),
                )
            totals[outcome] += 1
            if outcome == Admission.ELIGIBLE:
                for minute, counts in horizons.items():
                    then = now + minute * 60
                    projected = _admission(
                        cfg, variant, record, then, wanted,
                        catalog_fresh=catalog_fresh(last_seen, then),
                    )
                    counts[projected] += 1
            if explain:
                country, _ = egress_evidence(cfg, record, now)
                groups[source, outcome, country] += 1
                if outcome in (Admission.CHECK_FAILED, Admission.CERTIFICATE_TIME):
                    assert isinstance(record, dict)
                    failures[_failure_group(source, variant, record, now)] += 1
    report = {
        "mode": mode, "region_policy": "strict" if region else cfg.free_pool.region_policy,
        "regions": wanted, "found": len(seen), "eligible": totals[Admission.ELIGIBLE],
        "by_reason": dict(sorted(totals.items())),
    }
    if any(withdrawn.values()):
        report["withdrawn"] = {source: count for source, count in withdrawn.items() if count}
    if horizons:
        report["admission_horizons"] = [
            {"minutes": minute, "eligible": counts[Admission.ELIGIBLE],
             "lost_by_reason": {reason: count for reason, count in sorted(counts.items())
                                if reason != Admission.ELIGIBLE}}
            for minute, counts in sorted(horizons.items())
        ]
    if explain:
        report["groups"] = [
            {"source": source, "reason": outcome, "country": country or None, "count": count}
            for (source, outcome, country), count in sorted(groups.items())
        ]
        report["failed_checks"] = [
            {**dict(zip(FAILURE_FIELDS, key, strict=True)), "count": count}
            for key, count in sorted(failures.items())
        ]
    if checked_since is not None:
        timeout_counts: Counter[str] = Counter()
        known_phases: Counter[str] = Counter()
        for (backend, _, phase), count in timeouts.items():
            timeout_counts[backend] += count
            if phase != "unknown":
                known_phases[backend] += count
        report["check_window"] = {
            "since": checked_since, "checked": sum(checked.values()),
            "timeouts": sum(timeout_counts.values()),
            "check_phase_schema": CHECK_PHASE_SCHEMA,
            "schema_records": sum(schema_records.values()),
            "by_backend": [
                {
                    "backend": backend,
                    "checked": checked[backend],
                    "timeouts": timeout_counts[backend],
                    "known_phase_timeouts": known_phases[backend],
                    "schema_records": schema_records[backend],
                }
                for backend in sorted(checked)
            ],
            "by_protocol": [
                {"backend": backend, "protocol": protocol,
                 "checked": outcomes.total(), "timeouts": outcomes[True]}
                for (backend, protocol), outcomes in sorted(protocols.items())
            ],
            "endpoints_by_backend": [
                _endpoint_coverage(backend, endpoints[backend].values(), checked[backend])
                for backend in sorted(checked)
            ],
            "timeout_groups": [
                {"backend": backend, "stage": stage, "phase": phase, "count": count}
                for (backend, stage, phase), count in sorted(timeouts.items())
            ],
        }
        if tls_timing:
            report["check_window"]["tls_timeouts"] = [
                _tls_timeout_summary(backend, per_backend)
                for backend, per_backend in sorted(tls_timeouts.items())
            ]
    return report


def render_candidate_report(report: dict) -> str:
    """Число и причины допуска без адресов, идентификаторов вариантов и сырых ошибок."""
    lines = [
        f"Пул {report['mode']}, регионы {', '.join(report['regions'])} "
        f"({report['region_policy']})",
        f"Бесплатных вариантов в каталогах {report['found']}, "
        f"пригодны к добавлению {report['eligible']}",
    ]
    for reason, count in report["by_reason"].items():
        lines.append(f"  {ADMISSION_TEXT[reason]} — {count}")
    for horizon in report.get("admission_horizons", []):
        lines.append(f"  Через {horizon['minutes']} мин без новых проверок и публикаций "
                     f"останутся пригодны {horizon['eligible']} из {report['eligible']}")
        for reason, count in horizon["lost_by_reason"].items():
            lines.append(f"    {ADMISSION_TEXT[reason]} — {count}")
    for source, count in report.get("withdrawn", {}).items():
        lines.append(f"  {source} · WITHDRAWN (сняты источником) — {count}")
    for group in report.get("groups", []):
        lines.append(
            f"  {group['source']} · {group['country'] or 'страна не определена'} · "
            f"{ADMISSION_TEXT[group['reason']]} — {group['count']}"
        )
    for group in report.get("failed_checks", []):
        age = " · старше 3 ч" if group["stale"] else ""
        status = f" · HTTP {group['http_status']}" if group["http_status"] else ""
        lines.append(
            f"  {group['source']} · {group['backend']} · {group['verdict']} · "
            f"{group['stage']}/{group['phase']}/{group['kind']}{status}{age} — {group['count']}"
        )
    if window := report.get("check_window"):
        since = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(window["since"]))
        lines.append(
            f"Последние проверки с {since} — {window['checked']}, таймаутов {window['timeouts']}"
        )
        lines.append(
            f"  Записей схемы {window['check_phase_schema']} — {window['schema_records']}"
        )
        for row in window["by_backend"]:
            lines.append(
                f"  {row['backend']} · таймаутов {row['timeouts']} из {row['checked']}, "
                f"с известной фазой {row['known_phase_timeouts']}"
            )
        for row in window.get("by_protocol", []):
            lines.append(f"  {row['backend']} · {row['protocol']} · "
                         f"таймаутов {row['timeouts']} из {row['checked']}")
        for row in window.get("endpoints_by_backend", []):
            lines.append(
                f"  {row['backend']} · адресов с таймаутом {row['endpoints_with_timeout']} "
                f"из {row['checked_endpoints']}, только таймауты у {row['endpoints_all_timeouts']}"
            )
        for group in window["timeout_groups"]:
            lines.append(f"  {group['backend']} · {group['stage']}/{group['phase']}"
                         f" — {group['count']}")
        for row in window.get("tls_timeouts", []):
            lines.append(
                f"  {row['backend']} · TLS: замеров {row['timing_records']} "
                f"из {row['timeouts']}, без замера {row['missing_timing']}, "
                f"повреждённых {row['invalid_timing']}"
            )
            if wait := row["milliseconds"].get("wait_ms"):
                lines.append(f"    ожидание TLS, мс · {wait['min']}–{wait['max']}, "
                             f"медиана {wait['median']}")
            lines.append(
                f"    TCP · замеров {row['tcp_observed']}, отправка без ответа "
                f"{row['tcp_sent_no_receive']}, получены данные {row['tcp_received']}"
            )
    return "\n".join(lines)


def admitted(cfg: Config, paths: Paths, now: float, *, store: PoolStore | None = None,
             members: Collection[str] = ()) -> list[TrafficServer]:
    """Допущенные к трафику серверы пула по порядку выбора (лучшие первыми). members — начала
    id серверов, уже стоящих в балансировщике «pool» (builder.applied_pool без узлов): их
    проверка годна KEEP при свежем каталоге. При устаревшем каталоге добавление запрещено.
    Сохранение применённых выходов требует свежей проверки и включённой политики."""
    return admission_snapshot(cfg, paths, now, store=store, members=members).servers


def admission_snapshot(cfg: Config, paths: Paths, now: float, *, store: PoolStore | None = None,
                       members: Collection[str] = ()) -> AdmissionSnapshot:
    """Допуск и ближайший срок страны действующего выхода из одного снимка проверок."""
    snapshot = AdmissionSnapshot([])
    if cfg.free_pool.mode == "off":
        return snapshot
    store = store or PoolStore(paths)
    records = store.candidates()
    wanted = wanted_regions(cfg)
    seen: set[str] = set()
    for provider in cfg.free_pool.providers:
        for variant, fresh in store.catalog(provider, now):
            if variant.access != Access.FREE:
                continue
            key = variant.variant_id
            record = records.get(key)
            member = any(key.startswith(prefix) for prefix in members)
            if key in seen:
                continue
            outcome = _admission(cfg, variant, record, now, wanted,
                                 catalog_fresh=fresh, member=member)
            if (member and outcome in REGIONAL_REFUSALS
                    and (snapshot.denied_region is None or outcome == Admission.EGRESS_EXPIRED)):
                snapshot.denied_region = outcome
            if (outcome == Admission.EGRESS_EXPIRED and isinstance(record, dict)
                    and (fresh or (member and cfg.free_pool.retain_active_on_catalog_stale))):
                country = country_code(record.get("egress_country"))
                if any(regions.allowed(country, region) for region in wanted):
                    snapshot.expired_region = True
            if outcome != Admission.ELIGIBLE:
                continue
            assert isinstance(record, dict)
            if member:
                until = geo_checked_at(record) + cfg.free_pool.geo_ttl_seconds
                if snapshot.region_valid_until is None or until < snapshot.region_valid_until:
                    snapshot.region_valid_until = until
            verdict = str(record.get("verdict") or "")
            country = country_code(record.get("egress_country"))
            seconds = float(record.get("seconds") or 0)
            speed = float(record.get("bytes") or 0) / seconds if seconds > 0 else 0.0
            seen.add(key)
            snapshot.servers.append(TrafficServer(_node(variant, country), variant, verdict, speed))
    snapshot.servers.sort(key=lambda item: (item.verdict != "OK", -item.speed))
    return snapshot


def pin_gone(cfg: Config, paths: Paths, pin: str, *,
             store: PoolStore | None = None, now: float | None = None) -> str:
    """Почему сервер пула, выбранный вручную (pin — id варианта), больше не допущен навсегда:
    его нет в списках источников, последняя проверка не прошла, выход вне региона; пусто — ещё
    допущен или его проверка лишь устарела (её освежит очередь). Как у подписки: сервер убран —
    выбор снимается (отчёт freepool-recovery, наблюдение 3: выбор держался на выбывшем)."""
    store = store or PoolStore(paths, strict_reads=True)
    variant = next((item for provider in cfg.free_pool.providers
                    for item in store.variants(provider) if item.variant_id == pin), None)
    if variant is None:
        if any(pin in store.withdrawn(provider) for provider in cfg.free_pool.providers):
            return "снятие подтверждено двумя полными каталогами"
        return "его больше нет в списках источников"
    if now is not None and variant.credentials_expired(now):
        return ADMISSION_TEXT[Admission.CREDENTIAL_EXPIRED]
    record = store.candidates().get(pin)
    checked = check_time(record, now) if isinstance(record, dict) else 0.0
    if not checked:
        return ""
    # Временное истечение каталога или проверки не сбрасывает предпочтение пользователя.
    why = refusal(cfg, variant, record, checked, catalog_fresh=True)
    temporary = (Admission.CREDENTIAL_RECHECK, Admission.EGRESS, Admission.EGRESS_EXPIRED,
                 Admission.EGRESS_CONFLICT)
    return "" if why in (ADMISSION_TEXT[item] for item in temporary) else why


def text(flow: dict) -> str:
    """Устройства через бесплатные серверы одной строкой (`xgw pool`, `xgw status`): flow —
    сводка демона free_pool.traffic (Daemon._pool_step)."""
    devices = ", ".join(str(item) for item in flow.get("devices") or [])
    head = ("Весь дом через бесплатные серверы" if flow.get("all")
            else f"Через бесплатные серверы: {devices}")
    if flow.get("closed"):
        why = ("допущенных серверов нет" if not flow.get("members")
               else "все серверы пула молчат")
        if flow.get("closed_reason") == Admission.EGRESS_EXPIRED:
            why = ADMISSION_TEXT[Admission.EGRESS_EXPIRED]
        return f"{head} — закрыто: {why}"
    country = f" ({flow['country']})" if flow.get("country") else ""
    mbps = flow.get("mbps")
    rate = f", {speed.mbps_text(float(mbps))}" if isinstance(mbps, (int, float)) else ""
    return (f"{head} — сервер «{flow.get('server') or '?'}»{country}{rate}, задержка "
            f"{flow.get('delay_ms', 0)} мс; живых {flow.get('alive', 0)} из "
            f"{flow.get('members', 0)}")


def choose(servers: list[TrafficServer], applied: set[str], *, exclude: set[str],
           limit: int = MEMBERS, prefer: str = "") -> list[TrafficServer]:
    """Состав балансировщика «pool»: сервер, выбранный вручную (prefer — id варианта), если он
    допущен; затем те, что уже в применённом конфиге (applied — их отпечатки), если ещё
    допущены, — состав не перетасовывается при каждой сборке; затем лучшие из остальных до
    limit. exclude — отпечатки серверов подписки в той же сборке."""
    usable = [item for item in servers if item.node.fingerprint not in exclude]
    first = [item for item in usable if prefer and item.node.fingerprint == prefer]
    others = [item for item in usable if not first or item.node.fingerprint != prefer]
    kept = [item for item in others if item.node.fingerprint in applied]
    rest = [item for item in others if item.node.fingerprint not in applied]
    return (first + kept + rest)[:limit]


def pinned(pool: list, pin: str) -> object | None:
    """Сервер «pool», выбранный вручную: pin — id варианта, у NodeInfo из применённого конфига
    отпечаток — полный или начало id из тега pool-<страна>-<начало>."""
    if not pin:
        return None
    return next((info for info in pool if info.fingerprint and pin.startswith(info.fingerprint)),
                None)
