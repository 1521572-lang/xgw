"""Общий конвейер XGW: подписки → узлы → конфиг Xray → применение.

Им пользуются и команды CLI (`generate`, `apply`), и демон: получить серверы
(через Xray или напрямую, с кэшем), собрать конфиг с сохранением состава
участников, проверить его установленным Xray и отдать Applier.
"""

from __future__ import annotations

import functools
import ipaddress
import json
import logging
import os
import re
import socket
import threading
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from . import config, cost, fetch, geodat, log, marknet, masking, rating, reality
from . import pin as pinning
from .apply import singbox as singbox_apply
from .apply.applier import Applier, ApplyOutcome
from .freepool import probe as pool_probe
from .freepool import traffic
from .generator import builder, validate
from .generator import profiles as profiling
from .generator import singbox as singboxing
from .model import (
    ServerNode,
    blocked_server_name,
    country_from_name,
    needs_hysteria_migration,
    raw_to_node,
    remember_applied_hysteria,
    split_variants,
    xray_hysteria2,
)
from .net import cmd, lan, nft
from .parsers import xray_json
from .parsers.common import ParseError, RawServer, parse_body, parse_links_text
from .paths import Paths, atomic_write_json
from .store import (
    EXPIRED_REASON,
    HOST_CHECK_EVERY,
    HOST_CHECK_RETRY,
    HostCache,
    ServerHostAnswer,
    ServerHostCache,
    Store,
    SubscriptionCache,
    subscription_expired,
)
from .watch import target
from .xraycore import binary as xray_binary
from .xraycore.api import ApiClient, server_address
from .xraycore.service import PidfileXrayService, SystemdXrayService, XrayService, XrayServiceError


class EngineError(Exception):
    """Конфиг собрать не удалось: нет серверов или Xray его не принимает."""


@dataclass
class Inventory:
    """Все серверы, известные на момент последнего опроса подписок."""

    nodes: list[ServerNode] = field(default_factory=list)
    quotas: dict[str, dict[str, int]] = field(default_factory=dict)
    # False — хотя бы одна подписка не дала серверов даже из кэша: применять такой
    # список нельзя, из работающего конфига пропали бы её серверы.
    complete: bool = True
    # Подписки, которые сейчас получить не удалось: имя → причина (без секретов).
    errors: dict[str, str] = field(default_factory=dict)


@dataclass
class SingboxChange:
    """Что сборка требует от sing-box (apply/singbox.py)."""

    config: dict | None  # желаемый конфиг; None — вести через sing-box некого
    reload: bool  # совместимость первого запуска/стенда; рабочие изменения идут новым поколением
    bridged: int = 0  # сколько серверов в новом конфиге Xray ведёт sing-box
    verdict: bool | None = None  # итог sing-box check; None — проверка не выполнялась


@dataclass
class Assembly:
    result: builder.BuildResult
    selection: builder.Selection
    verdict: bool | None  # итог xray run -test; None — проверка не выполнялась
    invalid: int = 0  # сколько серверов отброшено: их конфиг установленный Xray не принимает
    singbox: SingboxChange | None = None
    # Настройки ядра, по которым собран конфиг (profiles.core_settings): persist пишет их в
    # базу, следующая сборка по ним отличает выученный обычный sing-box от закреплённого.
    core: dict = field(default_factory=dict)
    # Серверы бесплатного пула в сборке (freepool/traffic.TrafficServer), веха М2б.1.
    pool: list = field(default_factory=list)
    # Устройства через бесплатный пул: пул пуст — у них закрыто.
    pool_devices: list[str] = field(default_factory=list)


def bypass_mark(cfg: config.Config, logger) -> int | None:
    """Метка для прямых запросов. Без CAP_NET_ADMIN (запуск не от root) SO_MARK
    недоступен — работаем без метки и предупреждаем: при включённом перехвате
    такие запросы пойдут через Xray."""
    if not marknet.is_mark_supported():
        return None
    if marknet.mark_usable(cfg.capture.mark_bypass):
        return cfg.capture.mark_bypass
    logger.warning("нет прав на SO_MARK (нужен root) — прямые запросы идут без метки")
    return None


def healthy_http_in(cfg: config.Config) -> tuple[str, int] | None:
    """http-in работающего Xray: при здоровом ядре подписка запрашивается через него."""
    address = ("127.0.0.1", cfg.xray.http_port)
    try:
        with socket.create_connection(address, timeout=1.0):
            return address
    except OSError:
        return None


def has_sources(cfg: config.Config) -> bool:
    """Есть ли откуда брать серверы: хотя бы одна подписка или ссылка."""
    return any(sub.url for sub in cfg.subscriptions) or bool(cfg.manual.links)


def sources_key(cfg: config.Config) -> tuple:
    """Откуда берутся серверы: пока это не меняется, подписки заново не запрашиваются."""
    subs = tuple(
        (sub.name, sub.url, sub.user_agent, tuple(sorted(sub.headers.items())), sub.allow_http)
        for sub in cfg.subscriptions
    )
    return subs, tuple(cfg.manual.links)


def singbox_available(cfg: config.Config, paths: Paths) -> bool:
    """Можно ли вести серверы через sing-box: он включён настройками и установлен."""
    return cfg.core.mode != "xray" and singboxing.find_binary(None, paths) is not None


def inventory_file(paths: Paths) -> Path:
    return paths.var / "inventory.json"


def save_inventory(paths: Paths, cfg: config.Config, inventory: Inventory, *,
                   excluded_labels: set[str] | None = None) -> None:
    """Список всех серверов подписок — для панели: и тех, что в конфиг не попали.

    В нём только имя, протокол, источник и страна IP; адресов и ключей нет.
    """
    servers = []
    countries = geodat.countries(geodat.ui_asset(paths.xray_dir))
    served = {node.fingerprint for node in inventory.nodes if node.singbox is not None}
    if not singbox_available(cfg, paths):
        served = set()
    dead = quarantined()
    include_re = re.compile(cfg.filters.include_regex) if cfg.filters.include_regex else None
    exclude_re = re.compile(cfg.filters.exclude_regex) if cfg.filters.exclude_regex else None
    excluded = frozenset(cfg.managed.disabled) | frozenset(cfg.managed.removed)
    forbidden = builder.label_exclusions(inventory.nodes)
    forbidden.update(excluded_labels or ())
    current = {node.fingerprint for node in inventory.nodes if not node.retained}
    for node in inventory.nodes:
        if node.keep_tag or (node.retained and node.fingerprint in current):
            continue  # звенья цепочек — не самостоятельные серверы
        reason = builder.skip_reason(
            node, cfg, include_re, exclude_re, dead=dead, served=served, excluded=excluded,
        )
        mobile = node.fingerprint in forbidden
        if node.retained:
            reason = "retained"
        elif mobile and cfg.managed.mobile_lists is not True:
            reason = "label"
        row = {
            "fingerprint": node.fingerprint,
            "name": node.name,
            "source": node.source,
            "protocol": node.protocol,
            "core": node.capability,
            "skip": "" if reason == "excluded" else reason,
        }
        if mobile:
            row["mobile"] = True
        if not reason or reason == "excluded":
            code = countries.lookup(node.address)
            if code:
                row["endpoint_country"] = code
        servers.append(row)
    atomic_write_json(
        inventory_file(paths), {"saved": time.time(), "servers": servers,
                                "complete": inventory.complete}, mode=0o600
    )


def _read_inventory_rows(path: Path) -> tuple[tuple[dict, ...], bool]:
    data = read_json(path) or {}
    servers = data.get("servers")
    if not isinstance(servers, list):
        raise ValueError("Инвентарь не содержит список серверов")
    rows = tuple(dict(item) for item in servers if isinstance(item, dict))
    return rows, data.get("complete") is True


@functools.lru_cache(maxsize=4)
def _read_inventory_cached(
    path: Path, _stamp: tuple[int, int, int],
) -> tuple[tuple[dict, ...], bool]:
    # Ошибка чтения не должна оставаться в кеше до следующей записи файла.
    return _read_inventory_rows(path)


def _inventory_snapshot(paths: Paths) -> tuple[tuple[dict, ...], bool] | None:
    path = inventory_file(paths)
    try:
        try:
            info = path.stat()
        except OSError:
            return _read_inventory_rows(path)
        return _read_inventory_cached(path, (info.st_ino, info.st_mtime_ns, info.st_size))
    except ValueError:
        return None


def load_inventory_snapshot(paths: Paths) -> tuple[list[dict], bool]:
    """Read completeness and rows from the same generation. Legacy files lack the marker."""
    rows, complete = _inventory_snapshot(paths) or ((), False)
    return [dict(item) for item in rows], complete


def load_inventory(paths: Paths) -> list[dict]:
    return load_inventory_snapshot(paths)[0]


def excluded_inventory_ids(rows: list[dict]) -> set[str]:
    """Also recognise inventory saved by older versions before the label policy."""
    return {row["fingerprint"] for row in rows
            if isinstance(row.get("fingerprint"), str) and row["fingerprint"]
            and (row.get("mobile") is True or row.get("skip") == "label"
                 or blocked_server_name(row.get("name")) or blocked_server_name(row.get("tag")))}


def mobile_only_inventory(rows: list[dict], complete: bool) -> bool:
    """A complete mobile-only refresh supersedes the whole old subscription roster."""
    if not complete:
        return False
    active = [row for row in rows if row.get("skip") != "retained"]
    blocked = excluded_inventory_ids(active)
    return bool(active) and all(row.get("fingerprint") in blocked for row in active)


def _inventory_core(cfg: config.Config, node: dict) -> str | None:
    kind, fingerprint = node.get("core"), node.get("fingerprint")
    if not isinstance(fingerprint, str):
        return None
    if kind == "xray":
        return kind
    if kind not in ("singbox", "dual"):
        return None
    if fingerprint in cfg.managed.disabled or fingerprint in cfg.managed.removed:
        return "disabled"
    if cfg.managed.core.get(fingerprint) == "xray":
        return "pinned_xray"
    return "filtered" if node.get("skip") else kind


def _singbox_inventory_counts(cfg: config.Config, rows: list[dict]) -> dict:
    counts = dict.fromkeys(("xray", "singbox", "dual", "disabled", "pinned_xray", "filtered"), 0)
    for node in rows:
        kind = _inventory_core(cfg, node)
        if kind is not None:
            counts[kind] += 1
    return counts


def _singbox_members(
    cfg: config.Config, rows: list[dict], xray: dict, singbox: dict,
) -> tuple[dict, list[str], dict[str, int]]:
    """Identify applied Xray members with an eligible, configured direct sing-box inbound."""
    ports = singboxing.bridge_ports(singbox)
    members = [node for node in builder.applied_nodes(xray) if node.role == "proxy"]
    prefix_counts = Counter(node.fingerprint for node in members)
    unresolved = dict.fromkeys(("duplicate_applied_prefix", "missing_inventory_match",
                                "ambiguous_inventory_prefix"), 0)
    counts = {"total": len(members), "eligible_dual": 0}
    prepared = []
    for member in members:
        prefix = member.fingerprint
        if prefix_counts[prefix] > 1:
            unresolved["duplicate_applied_prefix"] += 1
            continue
        matches = [row for row in rows if row["fingerprint"].startswith(prefix)]
        if not matches:
            unresolved["missing_inventory_match"] += 1
            continue
        if len(matches) > 1:
            # The tag builder uses the country inferred from the subscription name.
            # An unknown country cannot rule out a competing inventory entry.
            _, tag_country, _ = member.tag.split("-", 2)
            names = (row.get("name") for row in matches)
            countries = [country_from_name(name) if isinstance(name, str) else "xx"
                         for name in names]
            country_matches = [row for row, country in zip(matches, countries, strict=True)
                               if country == tag_country]
            if "xx" in countries or len(country_matches) != 1:
                unresolved["ambiguous_inventory_prefix"] += 1
                continue
            matches = country_matches
        row = matches[0]
        if cfg.core.mode != "xray" and _inventory_core(cfg, row) == "dual":
            counts["eligible_dual"] += 1
            if (row["fingerprint"], "d") in ports:
                prepared.append(row["fingerprint"])
    counts["unresolved"] = sum(unresolved.values())
    counts["prepared"] = len(prepared)
    return counts, prepared, unresolved


def _singbox_inventory(paths: Paths) -> list[dict] | None:
    snapshot = _inventory_snapshot(paths)
    if snapshot is None:
        return None
    rows, _ = snapshot
    return [
        dict(row) for row in rows
        if isinstance(row.get("fingerprint"), str)
    ]


def singbox_admission(
    cfg: config.Config, paths: Paths, xray: dict, singbox: dict, *,
    include_unresolved_reasons: bool = False,
) -> dict:
    """Summarize the cached inventory against the same configs the preview inspected."""
    result = {"core_mode": cfg.core.mode, "subscription_inventory": None, "bridge_admission": None}
    rows = _singbox_inventory(paths)
    unresolved = None
    if rows is not None:
        counts, _prepared, unresolved = _singbox_members(cfg, rows, xray, singbox)
        result.update(subscription_inventory=_singbox_inventory_counts(cfg, rows),
                      bridge_admission=counts)
    if include_unresolved_reasons:
        result["bridge_unresolved_reasons"] = unresolved
    return result


def singbox_direct_candidates(
    cfg: config.Config, paths: Paths, xray: dict, singbox: dict,
) -> list[str] | None:
    rows = _singbox_inventory(paths)
    return _singbox_members(cfg, rows, xray, singbox)[1] if rows is not None else None


# История выдачи отпечатков (model.split_variants): отпечаток → {сводка полей варианта →
# [выданный отпечаток, когда виден]}. Записи старше FINGERPRINTS_KEEP забываются. Ни адресов,
# ни ключей в ней нет — только хеши.
FINGERPRINTS_KEEP = 30 * 86400.0


def fingerprints_file(paths: Paths) -> Path:
    return paths.var / "fingerprints.json"


def _load_fingerprints(paths: Paths) -> dict[str, dict[str, list]]:
    loaded = read_json(fingerprints_file(paths)) or {}
    known = loaded.get("known") if isinstance(loaded, dict) else None
    if not isinstance(known, dict):
        return {}
    return {
        str(base): {
            str(digest): entry for digest, entry in entries.items()
            if isinstance(entry, list) and len(entry) == 2 and isinstance(entry[0], str)
        }
        for base, entries in known.items() if isinstance(entries, dict)
    }


def _save_fingerprints(paths: Paths, known: dict[str, dict[str, list]], now: float,
                       logger) -> None:
    fresh = {
        base: kept for base, entries in known.items()
        if (kept := {digest: entry for digest, entry in entries.items()
                     if now - float(entry[1] or 0) < FINGERPRINTS_KEEP})
    }
    try:
        atomic_write_json(fingerprints_file(paths), {"saved": now, "known": fresh}, mode=0o600)
    except OSError as exc:  # не root (xgw build) — история не пишется, отпечатки те же
        logger.debug("история отпечатков не записана: %s", exc)


def _restore_hysteria_ids(
    paths: Paths, nodes: list[ServerNode], known: dict[str, dict[str, list]],
    previous: set[str], now: float,
) -> None:
    """Recover old Xray assignments before splitting a formerly ambiguous group."""
    if not known and not previous:
        return
    bases = {node.fingerprint for node in nodes if needs_hysteria_migration(node, known)}
    if not bases:
        return
    outbounds = (read_json(paths.xray_config_file) or {}).get("outbounds")
    if not isinstance(outbounds, list):
        return
    for outbound in outbounds:
        if not isinstance(outbound, dict) or outbound.get("protocol") != "hysteria":
            continue
        tag = builder.TAG_RE.fullmatch(str(outbound.get("tag") or ""))
        if not tag or tag[1] not in ("proxy", "spare"):
            continue
        raws, _warnings = xray_json.parse_outbounds([outbound], "applied")
        if not raws:
            continue
        applied = raw_to_node(raws[0], "applied")
        if applied.fingerprint in bases and xray_hysteria2(applied):
            remember_applied_hysteria(applied, tag[3], known, previous, now)


def config_secrets(cfg: config.Config) -> list[str]:
    """Секреты из config.toml, которые регулярками не распознать."""
    values = [cfg.status.token]
    for sub in cfg.subscriptions:
        values.extend(sub.headers.values())
    return [value for value in values if value]


def collect(
    cfg: config.Config,
    paths: Paths,
    *,
    mark: int | None,
    logger,
    via_xray: bool = True,
    cancel: threading.Event | None = None,
) -> Inventory:
    """Опрос всех подписок и ручных ссылок.

    via_xray=False — запрашивать только напрямую (внеочередное обновление в
    ALL_DEAD: через мёртвые серверы подписку не получить).
    cancel — демон останавливается: опрос прерывается (fetch.Cancelled) перед следующей
    подпиской, маршрутом и попыткой и посреди ожидания сети. Кэш подписок прерванный
    опрос не трогает, а неполного списка вызывающий не получает.
    """
    if cfg.zapret2.mode == "standalone":
        return Inventory()
    remote = any(sub.url and not sub.url.startswith("file://") for sub in cfg.subscriptions)
    proxy = healthy_http_in(cfg) if via_xray and remote else None
    cache = SubscriptionCache(paths.cache_dir)
    hosts = HostCache(paths.cache_dir)
    inventory = Inventory()
    for sub in cfg.subscriptions:
        if not sub.url:
            continue
        if cancel is not None and cancel.is_set():
            raise fetch.Cancelled
        raws, userinfo, error = _load_subscription(
            sub, cfg, cache, mark, proxy, logger, cancel, hosts=hosts,
        )
        # Истёкшая подписка не считается временным сбоем: иначе она навсегда остановила бы
        # применение серверов остальных подписок (п. 343).
        if not raws and not subscription_expired(userinfo, time.time()):
            inventory.complete = False
        if error:
            inventory.errors[sub.name] = error
        if userinfo:
            inventory.quotas[sub.name] = userinfo
        inventory.nodes.extend(raw_to_node(raw, sub.name) for raw in raws)
    if cfg.manual.links:
        raws, _meta, manual_warnings = parse_links_text("\n".join(cfg.manual.links), "manual")
        for warning in manual_warnings:
            logger.warning("%s", warning)
        inventory.nodes.extend(raw_to_node(raw, "manual") for raw in raws)
    now = time.time()
    # SNI и short_id REALITY, которые подписка меняет при каждом скачивании, — прежние
    # (reality.py: «карусель» поколений sing-box, отчёт tspu-audit). До split_variants.
    pairs = reality.load(reality.reality_file(paths), read_json)
    kept, tracked = reality.stabilize(
        inventory.nodes, pairs, now=now,
        dead=reality.dead_fingerprints(read_json(paths.status_file)))
    if kept.held:
        logger.info("REALITY: у %d серверов подписка сменила SNI или short_id — оставлены "
                    "прежние (до суток; в группах одной точки входа — %d)",
                    kept.held, kept.grouped)
    if kept.renewed:
        logger.info("REALITY: свежие SNI и short_id у %d серверов — срок прежних вышел, "
                    "сервер мёртв или новая запись в группе без свободной прежней пары",
                    kept.renewed)
    if kept.vanished or kept.returned or kept.copies:
        logger.info("REALITY: записей групп пропало %d, вернулось с прежней парой %d, "
                    "держится копиями %d", kept.vanished, kept.returned, kept.copies)
    # Пропавшие места групп — копиями соседней записи: размер группы в sing-box прежний.
    inventory.nodes.extend(reality.copies(tracked))
    # Отпечаток варианта — по истории выдачи, а не по соседям в списке (R01 кросс-аудита).
    known = _load_fingerprints(paths)
    previous = set() if known else {
        item["fingerprint"] for item in load_inventory(paths)
        if isinstance(item.get("fingerprint"), str)
    }
    _restore_hysteria_ids(paths, inventory.nodes, known, previous, now)
    split = split_variants(inventory.nodes, known, previous=previous, now=now)
    _save_fingerprints(paths, known, now, logger)
    reality.remember(pairs, tracked, now)
    reality.save(reality.reality_file(paths), pairs, now, logger)
    if split:
        logger.info("серверов с отдельным отпечатком варианта подключения: %d", split)
    log.add_secrets(masking.collect_secrets([node.outbound for node in inventory.nodes]))
    return inventory


# Имя сервера подписки → когда (time.time()) его прямой адрес не удалось проверить: следующая
# попытка — не раньше HOST_CHECK_RETRY (в памяти процесса; новый демон пробует сразу).
_direct_failed: dict[str, float] = {}


def _check_direct(
    url: str,
    result: fetch.FetchResult,
    cfg: config.Config,
    hosts: HostCache,
    mark: int,
    label: str,
    logger,
    cancel: threading.Event | None,
) -> None:
    """Прямой адрес сервера подписки — в кэш адресов (store.HostCache), если подписка пришла
    без прямого соединения с ним: через Xray (при живом Xray так всегда, и без этого кэш не
    появился бы никогда — отчёт 0.2.0, дефект 1) или через перенаправление с другого имени.
    Не чаще раза в сутки на имя; без метки (не root) прямой путь не проверить — соединение
    ушло бы в перехват, и такой проверки нет вовсе."""
    now = time.time()
    names: list[tuple[str, int]] = []
    for address in (url, result.url):
        parts = urlsplit(address)
        host = parts.hostname or ""
        if parts.scheme != "https" or not host or _is_ip(host):
            continue
        if host == result.host and result.address:
            continue  # только что подтверждён прямым запросом
        if (host, parts.port or 443) not in names:
            names.append((host, parts.port or 443))
    for host, port in names:
        age = hosts.age(host)
        if age is not None and age < HOST_CHECK_EVERY:
            continue
        if now - _direct_failed.get(host, -HOST_CHECK_RETRY) < HOST_CHECK_RETRY:
            continue
        try:
            address = fetch.check_direct(
                host, port, bootstrap=cfg.dns.resolvers, mark=mark, cancel=cancel)
        except fetch.Cancelled:
            raise
        except (fetch.ResolveError, OSError, ValueError) as exc:
            _direct_failed[host] = now
            logger.warning(
                "подписка %s: прямой путь к её серверу не проверен (%s) — если Xray перестанет "
                "отвечать, а шифрованные резолверы будут недоступны, подписку напрямую получить "
                "не удастся; следующая проверка — через %d ч",
                label, masking.mask_text(str(exc))[:200], int(HOST_CHECK_RETRY // 3600),
            )
            continue
        _direct_failed.pop(host, None)
        try:
            hosts.remember(host, address)
        except OSError as exc:
            logger.error("подписка %s: адрес не записан в %s: %s", label, hosts.path, exc)
            continue
        logger.info(
            "подписка %s: прямой адрес её сервера проверен (TLS) и записан в кэш адресов",
            label,
        )


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


def body_problem(body: bytes) -> str:
    """Почему ответ подписки — не список серверов, по самому телу; пусто — похоже на подписку
    (дальше решает разбор). Политика одна (п. 342): ни пустой ответ, ни страница HTML (вход,
    капча, заглушка провайдера), ни ошибка сети пригодный набор не затирают — в работе остаётся
    последняя удачная версия из кэша, а причина видна в панели и статусе."""
    text = body.decode("utf-8", "replace").lstrip(chr(0xFEFF)).strip()
    if not text:
        return "пустой ответ (серверов нет)"
    head = text[:512].lower()
    if head.startswith(("<!doctype", "<html", "<?xml", "<head", "<body")) or "<html" in head:
        return "вместо подписки пришла страница HTML"
    return ""


def _drop_junk(raws: list[RawServer]) -> list[RawServer]:
    """Без служебных, локальных адресов и цепочек, ведущих к ним.

    Провайдеры отмечают заглушку («Приложение не поддерживается!») сервером
    0.0.0.0:1: без отсева такой ответ выглядит удачным и затирает кэш."""
    allowed = [
        raw for raw in raws
        if (raw.keep_tag and raw.protocol == "freedom" and not raw.address)
        or not builder.is_junk(raw.address, raw.port)
    ]
    if not any(raw.keep_tag for raw in raws):
        return allowed
    return xray_json.complete_chains(allowed)


def _load_subscription(
    sub: config.Subscription,
    cfg: config.Config,
    cache: SubscriptionCache,
    mark: int | None,
    proxy: tuple[str, int] | None,
    logger,
    cancel: threading.Event | None = None,
    *,
    hosts: HostCache | None = None,
) -> tuple[list[RawServer], dict[str, int], str]:
    """Серверы подписки, её квота и причина сбоя (пустая, если запрос удался).
    Ответ без серверов считается сбоем — в том числе заглушка из одних служебных
    адресов: тогда берётся последняя удачная версия из кэша, а кэш не перезаписывается.

    hosts — адреса доменов подписок (store.HostCache). Удачный HTTPS-запрос записывает
    подтверждённый IP напрямую или через туннель. При отказе резолверов следующий запрос
    использует этот адрес с обычной проверкой сертификата."""
    label = f"{sub.name} ({masking.mask_url(sub.url)})"
    error = ""
    routes: list[tuple[str, tuple[str, int] | None]] = [("напрямую", None)]
    if proxy is not None and not sub.url.startswith("file://"):
        routes.insert(0, ("через Xray", proxy))
    for route, via in routes:
        if cancel is not None and cancel.is_set():
            raise fetch.Cancelled
        try:
            result = fetch.fetch_subscription(
                sub.url, user_agent=sub.user_agent, headers=sub.headers, proxy=via,
                # Напрямую — меткой мимо перехвата и со своим резолвером: системный
                # DNS при упавшем Xray не отвечает. Через Xray хватит одного повтора:
                # если серверы мертвы, быстрее перейти к прямому запросу.
                mark=None if via else mark,
                # Через Xray резолверы спрашиваются по тому же туннелю: в CONNECT идёт
                # проверенный адрес, а не имя (п. 347, fetch._tunnel_target).
                bootstrap=cfg.dns.resolvers if via or mark is not None else None,
                retries=1 if via else 3,
                cancel=cancel,
                fallback=hosts.addresses() if hosts is not None else None,
                allow_private=sub.allow_private, allow_http=sub.allow_http,
            )
            problem = body_problem(result.body)
            if problem:
                raise ParseError(problem)
            raws, meta, sub_warnings = parse_body(result.body, sub.name)
            parsed = len(raws)
            raws = _drop_junk(raws)
            if not raws:
                raise ParseError("в ответе только служебные адреса (заглушка)" if parsed
                                 else "в ответе нет серверов")
        except (fetch.FetchError, ParseError) as exc:
            logger.error("подписка %s, запрос %s: %s", label, route, exc)
            error = masking.mask_text(str(exc))[:300]
            continue
        if result.from_fallback:
            logger.warning(
                "подписка %s: резолверы не ответили — получена по прежнему адресу %s",
                label, result.address,
            )
        # После разбора подписки сохраняем только адрес, подтверждённый HTTPS.
        location = urlsplit(result.url)
        cache_host = location.hostname if result.tunnel_address else result.host
        cache_address = result.tunnel_address or result.address
        if hosts is not None and location.scheme == "https" and cache_host and cache_address:
            try:
                if hosts.remember(cache_host, cache_address):
                    # Новый адрес (или имя) — одна строка; тот же адрес каждый час — молча.
                    logger.info(
                        "подписка %s: получена %s, адрес её сервера записан в кэш адресов",
                        label, route,
                    )
            except OSError as exc:
                logger.error("подписка %s: адрес не записан в %s: %s", label, hosts.path, exc)
        if hosts is not None and mark is not None:
            _check_direct(sub.url, result, cfg, hosts, mark, label, logger, cancel)
        for warning in sub_warnings:
            logger.warning("%s", warning)
        userinfo = fetch.parse_userinfo(
            result.headers.get("subscription-userinfo") or meta.get("subscription-userinfo", "")
        )
        try:
            cache.save(sub.name, result.body, userinfo)
        except OSError as exc:
            logger.error("подписка %s: кэш не записан: %s", label, exc)
        return raws, userinfo, ""

    error = error or "получить не удалось"
    cached = cache.load(sub.name)
    if cached is None:
        logger.error("подписка %s: получить не удалось, кэша нет", label)
        return [], {}, error
    if subscription_expired(cached.userinfo, time.time()):
        # Старый набор не продлевает подписку (п. 343): данные о сроке остаются для окна и панели.
        logger.error("подписка %s: %s: %s", label, EXPIRED_REASON, error)
        return [], cached.userinfo, f"{EXPIRED_REASON} ({error})"[:300]
    try:
        raws, _meta, _warnings = parse_body(cached.body, sub.name)
    except ParseError as exc:
        logger.error("подписка %s: кэш не читается: %s", label, exc)
        return [], {}, error
    raws = _drop_junk(raws)
    if not raws:
        logger.error("подписка %s: в кэше только служебные адреса", label)
        return [], {}, error
    age_min = max(0, int((time.time() - cached.saved_at) // 60)) if cached.saved_at else 0
    logger.warning(
        "подписка %s: используется кэш (%d серверов, сохранён %d мин назад): %s",
        label, len(raws), age_min, error,
    )
    return raws, cached.userinfo, error


def containers_tun(cfg: config.Config) -> bool:
    """Нужен ли в конфиге Xray inbound TUN для контейнеров Docker: их перехват включён, и
    Docker на машине есть (его мост уже создан). Без Docker интерфейса TUN не будет вовсе."""
    return nft.containers_wanted(cfg) and bool(lan.container_links(nft.CONTAINER_IFS))


def devices_down(paths: Paths) -> frozenset[str]:
    """Адреса устройств, чей свой сервер сейчас не отвечает (Daemon._device_step): их ведёт
    основной. Файла нет или он битый — таких нет."""
    loaded = read_json(paths.devices_down_file) or {}
    ips = loaded.get("ips")
    return frozenset(str(ip) for ip in ips) if isinstance(ips, list) else frozenset()


def read_json(path: Path) -> dict | None:
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return loaded if isinstance(loaded, dict) else None


def media_file(paths: Paths) -> Path:
    """Выход для видео, выбранный демоном (п. 348): отдельным файлом, как devices_down, — чтобы
    его учитывали сборки всех команд, а сборка со старым выбором не применилась."""
    return paths.var / "youtube-media.json"


def media_tags(paths: Paths) -> tuple[str, ...]:
    data = read_json(media_file(paths))
    tags = data.get("tags") if data is not None else None
    return tuple(tag for tag in tags if isinstance(tag, str)) if isinstance(tags, list) else ()


def save_media(paths: Paths, tags: tuple[str, ...]) -> None:
    atomic_write_json(media_file(paths), {"tags": list(tags)}, mode=0o644)


def assemble(
    cfg: config.Config,
    paths: Paths,
    inventory: Inventory,
    *,
    mark: int | None,
    logger,
    xray_bin: Path | None,
    check: bool = True,
    prefer: list[str] | None = None,
    scores: dict[str, float] | None = None,
    reserve: str | None = None,
    fragment: set[str] | None = None,
    profiles: dict[str, str] | None = None,
    singbox_ok: bool | None = None,
    reload_singbox: bool | None = None,
) -> Assembly:
    """Конфиг Xray и конфиг sing-box из известных серверов.

    Состав участников, резервный выход, порты и пароль проб берутся из применённого
    конфига: обновление подписки не должно перетасовывать то, что уже работает в ядре.
    prefer — явный состав участников (замена «мёртвого» при ротации).
    scores — рейтинг серверов (rating.py); по умолчанию — последний, что записал демон
    (meta «rating», load_scores): обновление подписки и `xgw generate` отбирают участников
    так же, как демон.
    reserve — отпечаток резервного выхода (его выбирает демон по дешёвой проверке).
    profiles — решения демона о профилях обхода (generator/profiles.py): отпечаток →
    профиль. У остальных серверов профиль — как в применённом конфиге, если сервер обучен
    блокировкой (дробление, sing-box; обычный sing-box у сервера с базой Xray — если его ядро
    в настройках не менялось с прошлой сборки), иначе по настройкам. fragment — то же для дробления
    ClientHello (xray:fragment) в прежней записи: набор отпечатков.
    singbox_ok — доступен ли sing-box (по умолчанию: включён в [core] и установлен).
    reload_singbox — перечитать ли конфиг sing-box сейчас. Перечитывание рвёт все
    соединения через sing-box, поэтому по умолчанию (None) оно сейчас, только если через
    него никто не идёт; иначе конфиг откладывается (SingboxChange.reload = False), а Xray
    собирается по тому, что sing-box уже ведёт.
    Сервер, конфиг которого установленный Xray или sing-box не принимает, отбрасывается.
    """
    if cfg.zapret2.mode == "standalone":
        selection = builder.Selection()
        result = builder.build(cfg, selection, hosts={}, containers_tun=containers_tun(cfg),
                               api_listen=str(paths.xray_api_socket),
                               metrics_socket=paths.xray_metrics_socket)
        verdict, detail = validate.validate_config(result.config, xray_bin) if check else (None, "")
        if verdict is False:
            raise EngineError(detail or "Xray отклонил конфиг без VPN")
        return Assembly(result, selection, verdict)
    applied = read_json(paths.xray_config_file)
    applied_sb = read_json(paths.singbox_config_file)
    probe_password, probe_ports = builder.probe_state(applied)
    pool_devs = traffic.pool_devices(cfg)
    pool_all = traffic.whole_house(cfg)
    pool_ready, pool_hosts = _pool_servers(cfg, paths, inventory, applied, mark, logger,
                                           bool(pool_devs) or pool_all)
    prices = node_costs(cfg, inventory)
    if prefer is None:
        prefer = builder.member_fingerprints(applied, inventory.nodes)
    if scores is None:
        scores = load_scores(paths)
    low = low_quota(inventory)
    if reserve is None:
        reserve = builder.reserve_fingerprint(applied, inventory.nodes)
    current = builder.applied_profiles(applied, inventory.nodes)
    saved_core = _saved_core(paths)
    decided = dict(profiles or {})
    for fingerprint in fragment or ():
        decided.setdefault(fingerprint, profiling.XRAY_FRAGMENT)

    enabled = singbox_available(cfg, paths) if singbox_ok is None else (
        singbox_ok and cfg.core.mode != "xray"
    )
    sb_bin = singboxing.find_binary(None, paths) if check and enabled else None
    applied_ports = singboxing.bridge_ports(applied_sb)
    # Состав меняется отдельным поколением, а не SIGHUP; трафик больше не требует окна.
    reload_now = True
    if not enabled:
        served: set[str] = set()
    elif reload_now:
        served = {node.fingerprint for node in inventory.nodes if node.singbox is not None}
    else:
        served = {fingerprint for fingerprint, _letter in applied_ports}

    rejected: set[str] = set()
    nosb: set[str] = set()
    dead = quarantined()
    tunnel_hosts = ServerHostCache(paths.cache_dir).records()
    flat_settings = xray_binary.requires_flat_settings(xray_bin)
    first = True
    while True:
        usable = [node for node in inventory.nodes if node.fingerprint not in rejected]
        selection = builder.select_nodes(
            usable, cfg, prefer=prefer, dead=dead, scores=scores, costs=prices,
            reserve=reserve, served=served, quota_low=low,
        )
        if first:
            first = False
            for warning in selection.warnings:
                logger.warning("%s", warning)
            if selection.stats.get("core"):
                logger.warning(
                    "серверов, которые умеет только sing-box, отложено: %d — %s",
                    selection.stats["core"],
                    "sing-box выключен или не установлен" if not enabled
                    else "они ещё не заведены в работающий sing-box",
                )
        if not selection.members:
            if selection.stats.get("dns") and not any(
                selection.stats.get(key) for key in ("junk", "ipv6", "filter", "excluded")
            ):
                raise EngineError(
                    "ни один сервер не подходит: домены серверов не разрешаются "
                    "(проверьте подписку и dns.bootstrap)"
                )
            raise EngineError("после фильтров не осталось серверов")
        hosts, gone = _resolve_hosts(selection, cfg, mark, logger, tunnel_hosts)
        if gone:
            # Домена нет в DNS — серверы с ним из конфига убираются, а на их место в
            # балансировщике встают следующие: собираем состав заново.
            dead = dead | gone
            continue
        ordered = [*selection.members, *selection.spares]
        pool_nodes = [item.node for item in pool_ready if item.node.fingerprint not in rejected]
        # Имя сервера пула закреплено только публичными адресами (_pool_servers); то же имя у
        # подписки — её адреса.
        hosts = {**pool_hosts, **hosts}
        plan = None
        if enabled:
            try:
                plan = singboxing.build(
                    cfg, [*ordered, *pool_nodes], hosts, previous=applied_sb, skip=nosb,
                    avoid=set(probe_ports.values()),
                )
            except ValueError as exc:
                raise EngineError(str(exc)) from exc
        # Xray ссылается только на то, что sing-box уже ведёт: пока новый конфиг отложен, это
        # варианты из работающего sing-box.
        effective = None
        if plan is not None and reload_now:
            effective = plan
        elif plan is not None and applied_ports:
            effective = singboxing.Plan(
                config=applied_sb or {}, ports=applied_ports,
                password=singboxing.bridge_password(applied_sb),
            )
        # Сервер пула, которого умеет только sing-box, — только если его мост уже есть: иначе
        # сборка упала бы целиком (нет входа sing-box), а пока sing-box не перечитан, его
        # место в «pool» займут остальные.
        pool_nodes = [node for node in pool_nodes if node.outbound or (
            effective is not None and effective.letters(node.fingerprint))]
        profile_of = {
            node.fingerprint: profiling.resolve(
                node, cfg, effective.letters(node.fingerprint) if effective else (),
                current=current.get(node.fingerprint), override=decided.get(node.fingerprint),
                same_pin=profiling.pin_unchanged(cfg, saved_core, node.fingerprint),
            )
            for node in [*ordered, *pool_nodes]
        }
        try:
            result = builder.build(
                cfg, selection, hosts=hosts,
                probe_password=probe_password, probe_ports=probe_ports,
                probe_url=target.observatory_url(cfg, paths),
                containers_tun=containers_tun(cfg),
                profile_of=profile_of, bridge=effective,
                devices_down=devices_down(paths),
                # Входы sing-box — и работающего, и новой сборки, если её перезапуск отложен.
                avoid_ports={*(plan.ports.values() if plan is not None else ()),
                             *(applied_ports or {}).values()},
                api_listen=str(paths.xray_api_socket),
                metrics_socket=paths.xray_metrics_socket,
                flat_settings=flat_settings,
                pool=pool_nodes, pool_devices=pool_devs, pool_all=pool_all,
                media=None if cfg.media.youtube_mode == "off" else builder.MediaPlan(
                    media_tags(paths), tuple(cfg.media.youtube_domains)),
            )
        except builder.BuildError as exc:
            raise EngineError(str(exc)) from exc
        in_pool = {info.fingerprint for info in result.pool}
        pooled = [item for item in pool_ready if item.node.fingerprint in in_pool]
        change = SingboxChange(
            config=plan.config if plan is not None else None, reload=reload_now,
            bridged=sum(
                1 for info in [*result.nodes, *result.pool]
                if profiling.core_of(info.profile) == "sing-box"
            ),
        )
        core = profiling.core_settings(cfg)
        if not check:
            return Assembly(result, selection, None, len(rejected), change, core, pooled,
                            pool_devs)
        if plan is not None and sb_bin is not None:
            change.verdict, sb_output = singboxing.validate_config(plan.config, sb_bin)
            if change.verdict is False:
                # Конфиг sing-box не прошёл: ищем серверы, которые он не принимает, и
                # собираем без них. Умеющие Xray остаются в нём, остальные отбрасываются.
                bad = singboxing.find_invalid(ordered, cfg, sb_bin)
                newly_bad = set(bad) - nosb - rejected
                if not newly_bad:
                    raise EngineError(f"конфиг не прошёл sing-box check:\n{sb_output}")
                by_fingerprint = {node.fingerprint: node for node in ordered}
                for fingerprint in newly_bad:
                    logger.warning(
                        "узел %s отброшен: sing-box не принимает его конфиг (%s)",
                        by_fingerprint[fingerprint].name, bad[fingerprint],
                    )
                    if by_fingerprint[fingerprint].outbound:
                        nosb.add(fingerprint)
                    else:
                        rejected.add(fingerprint)
                continue
        verdict, output = validate.validate_config(result.config, xray_bin)
        if verdict is not False:
            return Assembly(result, selection, verdict, len(rejected), change, core, pooled,
                            pool_devs)
        # Конфиг не прошёл: ищем серверы, которые установленный Xray не принимает
        # (снятый транспорт, неизвестный шифр), и собираем конфиг без них.
        newly = _reject_invalid(result, xray_bin, logger) - rejected
        if not newly:
            raise EngineError(f"конфиг не прошёл xray run -test:\n{output}")
        rejected |= newly


def _carrying_tags(paths: Paths, applied: dict | None) -> set[str]:
    """Теги серверов, через которые сейчас идёт настоящий трафик: участники балансировщика,
    серверы бесплатного пула (М2б.1), резервный выход и выбранный вручную сервер. Запасные
    его не несут (только короткие пробы), поэтому перечитывание sing-box им не мешает."""
    tags = {
        str(outbound.get("tag")) for outbound in (applied or {}).get("outbounds") or []
        if isinstance(outbound, dict)
        and str(outbound.get("tag", "")).startswith(("proxy-", builder.POOL_PREFIX))
    }
    tags.add(builder.reserve_tag(applied))
    try:
        store = Store(paths.db_file)
        try:
            chosen = pinning.read(store.get_meta(pinning.META), time.time())
        finally:
            store.close()
    except Exception:  # базы нет или она не читается — выбор вручную неизвестен
        chosen = None
    if chosen:
        # Роль в теге меняется (запасной стал участником), страна и отпечаток — нет.
        tags.update(
            str(outbound.get("tag")) for outbound in (applied or {}).get("outbounds") or []
            if isinstance(outbound, dict)
            and pinning.same_server(str(outbound.get("tag") or ""), str(chosen.get("tag") or ""))
        )
    return {tag for tag in tags if tag}


def _saved_core(paths: Paths) -> dict | None:
    """Настройки ядра, по которым собран применённый конфиг (persist); None — их нет."""
    try:
        store = Store(paths.db_file)
        try:
            raw = store.get_meta(profiling.CORE_META)
        finally:
            store.close()
    except Exception:  # базы нет или она не читается — считаем, что настройки сменились
        return None
    try:
        saved = json.loads(raw) if raw else None
    except ValueError:
        return None
    return saved if isinstance(saved, dict) else None


RATING_META = "rating"  # рейтинг серверов (rating.py): отпечаток → число; пишет демон


def load_scores(paths: Paths) -> dict[str, float]:
    """Последний рейтинг серверов, что записал демон; базы нет — пусто (тогда рейтинг —
    по приоритету и стоимости, rating.static)."""
    if not paths.db_file.exists():
        return {}
    try:
        store = Store(paths.db_file)
    except Exception:  # без базы рейтинг — по приоритету и стоимости (rating.static)
        return {}
    try:
        loaded = json.loads(store.get_meta(RATING_META) or "{}")
    except ValueError:
        return {}
    finally:
        store.close()
    if not isinstance(loaded, dict):
        return {}
    return {str(key): float(value) for key, value in loaded.items()
            if isinstance(value, (int, float))}


def low_quota(inventory: Inventory) -> set[str]:
    """Отпечатки серверов подписок, чья квота на исходе (rating.quota_low)."""
    low = {name for name, quota in inventory.quotas.items() if rating.quota_low(quota)}
    return {node.fingerprint for node in inventory.nodes if node.source in low}


def node_costs(cfg: config.Config, inventory: Inventory) -> dict[str, float]:
    """Стоимость серверов: 0 — безлимитная подписка, иначе множитель из имени (cost.py)."""
    return cost.costs(inventory.nodes, inventory.quotas, cfg.filters.multiplier_regex)


def _pool_servers(
    cfg: config.Config, paths: Paths, inventory: Inventory, applied: dict | None, mark,
    logger, active: bool,
) -> tuple[list[traffic.TrafficServer], dict[str, list[str]]]:
    """Серверы бесплатного пула для сборки (М2б.1): допущенные (traffic.admitted), состав —
    как в применённом конфиге, пока они допущены (traffic.choose), и только те, чьё имя
    разрешается в публичные адреса (probe.server_hosts — как у проверок пула: список не
    направит трафик устройства в домашнюю сеть). Через пул никто не идёт (active — ни
    устройств, ни всего дома, traffic.pool_active) — пусто. Серверы, уже стоящие в «pool»,
    допускаются со старой удачной проверкой до traffic.KEEP (восстановление, М3)."""
    if not active:
        return [], {}
    members = {info.fingerprint for info in builder.applied_pool(applied)}
    found = traffic.admitted(cfg, paths, time.time(), members=members)
    kept = {info.fingerprint for info in builder.applied_pool(applied, [s.node for s in found])}
    chosen = traffic.choose(found, kept, exclude={node.fingerprint for node in inventory.nodes},
                            prefer=cfg.managed.free_pool_pin)
    ready: list[traffic.TrafficServer] = []
    hosts: dict[str, list[str]] = {}
    for item in chosen:
        pinned, why = pool_probe.server_hosts(item.variant, cfg, mark)
        if why:
            logger.info("сервер пула %s не в сборке: %s", item.node.name, why)
            continue
        hosts.update(pinned)
        ready.append(item)
    return ready, hosts


def _reject_invalid(result: builder.BuildResult, xray_bin: Path | None, logger) -> set[str]:
    """Отпечатки серверов, чьи outbounds установленный Xray не принимает (и серверов пула)."""
    if xray_bin is None:
        return set()
    by_tag = {info.tag: info.fingerprint for info in [*result.nodes, *result.pool]}
    candidates = [o for o in result.config["outbounds"] if o.get("tag") in by_tag]
    invalid = validate.find_invalid_outbounds(candidates, xray_bin)
    for tag, reason in invalid.items():
        logger.warning("узел %s отброшен: Xray не принимает его конфиг (%s)", tag, reason)
    return {by_tag[tag] for tag in invalid if tag in by_tag}


# Домены серверов меняют адреса редко, а резолвить их приходится при каждой
# сборке: держим ответы в памяти процесса (демона) четверть часа.
_HOSTS_TTL = 900.0
_hosts_cache: dict[str, ServerHostAnswer] = {}
# Карантин: домены, про которые резолвер ответил определённо «такого имени нет».
# Серверы с такими адресами в конфиг Xray не попадают — иначе они занимали бы места в
# запасных и тратили пробы впустую. Повторная проверка — раз в шесть часов: владелец
# подписки мог вернуть домен. Сбой самих резолверов (нет сети, таймаут) в карантин не
# отправляет никого: иначе при отключении интернета из конфига пропали бы все серверы.
_DEAD_TTL = 6 * 3600.0
_dead_hosts: dict[str, tuple[float, str]] = {}
_hosts_lock = threading.Lock()
_host_requests: dict[str, object] = {}
_quarantine_revision = 0


def resolve_domain(name: str, bootstrap: list[str], mark: int | None) -> list[str]:
    """Отдельная функция, чтобы тесты не ходили в настоящий DNS."""
    return fetch.resolve_domain(name, bootstrap, mark=mark, public_only=True)


def forget_quarantine() -> None:
    """Проверить отложенные домены заново при ближайшей сборке (кнопка «Обновить»)."""
    global _quarantine_revision
    with _hosts_lock:
        _dead_hosts.clear()
        _host_requests.clear()
        _quarantine_revision += 1


def quarantine_revision() -> int:
    """Revision of the manual reset, including resets of an already empty quarantine."""
    with _hosts_lock:
        return _quarantine_revision


def quarantined() -> frozenset[str]:
    """Домены в карантине на этот момент (срок не вышел)."""
    now = time.monotonic()
    with _hosts_lock:
        expired = [name for name, (since, _why) in _dead_hosts.items() if now - since >= _DEAD_TTL]
        for name in expired:
            del _dead_hosts[name]
        return frozenset(_dead_hosts)


def _public_host_ips(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return list(dict.fromkeys(
        ip for ip in value if isinstance(ip, str) and not fetch.is_bogon(ip)
    ))


def _resolve_host_via_tunnel(name: str, cfg: config.Config) -> list[str] | None:
    resolvers = fetch.encrypted(cfg.dns.resolvers)
    proxy = healthy_http_in(cfg) if resolvers else None
    if proxy is None:
        return None
    try:
        answer = fetch.resolve_domain(name, resolvers, public_only=True, proxy=proxy)
    except fetch.NoSuchDomain:
        raise
    except fetch.ResolveError:
        return None
    return _public_host_ips(answer) or None


def _server_fallback(
    cached: ServerHostAnswer | None, tunnel: ServerHostAnswer | None,
) -> tuple[list[str] | None, str, float | None]:
    # dns.hosts не хранит время ответа. Перезапись конфига не подтверждает адрес.
    wall, mono = time.time(), time.monotonic()
    candidates = []
    if tunnel and tunnel.fresh(wall):
        candidates.append((wall - tunnel.observed_at, "tunnel-cache", tunnel.ips))
    if cached and cached.fresh(mono):
        candidates.append((mono - cached.observed_at, "memory", cached.ips))
    if not candidates:
        return None, "none", None
    age, source, ips = min(candidates, key=lambda item: item[0])
    return list(ips), source, age


def _lookup_host(
    name: str, keep_tag: str | None, cfg: config.Config, mark: int | None, logger: logging.Logger,
    *, tunnel: ServerHostAnswer | None,
) -> tuple[list[str] | None, bool]:
    started = time.monotonic()
    with _hosts_lock:
        cached = _hosts_cache.get(name)
        if cached and cached.fresh(started, _HOSTS_TTL):
            return list(cached.ips), False
        if cached and not cached.fresh(started):
            del _hosts_cache[name]
            cached = None
        token = _host_requests[name] = object()

    answer, missing, failure = None, None, None
    published_missing = negative = False
    source, age = "direct", None
    try:
        answer = _public_host_ips(resolve_domain(name, cfg.dns.resolvers, mark)) or None
        if answer is None:
            raise fetch.ResolveError("нет пригодных публичных IPv4")
    except fetch.NoSuchDomain as exc:
        negative = True
        if keep_tag:
            # Связанный сервер останется в конфиге, имя попробует разрешить сам Xray.
            logger.warning("домен %s не разрешён: %s", name, exc)
        else:
            missing = str(exc)
    except fetch.ResolveError as exc:
        failure = exc
        if not tunnel or not tunnel.fresh(time.time()):
            source = "tunnel"
            try:
                answer = _resolve_host_via_tunnel(name, cfg)
            except fetch.NoSuchDomain as absent:
                # Через туннель не устанавливаем карантин для прямого пути.
                negative = True
                failure = absent
    finally:
        with _hosts_lock:
            if _host_requests.get(name) is not token:
                # После нового запроса или ручного сброса не возвращаем старый резерв.
                latest = _hosts_cache.get(name)
                answer = (list(latest.ips) if latest and latest.fresh(time.monotonic(), _HOSTS_TTL)
                          else None)
                newest_missing = _dead_hosts.get(name)
                missing = newest_missing[1] if newest_missing and not keep_tag else None
                source = "superseded"
            else:
                del _host_requests[name]
                if negative:
                    _hosts_cache.pop(name, None)
                    if missing is not None:
                        _dead_hosts[name] = (started, missing)
                        published_missing = True
                elif answer is not None:
                    _hosts_cache[name] = ServerHostAnswer(time.monotonic(), tuple(answer))
                    _dead_hosts.pop(name, None)
                elif failure is not None:
                    answer, source, age = _server_fallback(cached, tunnel)
    if published_missing:
        logger.warning("%s — серверы с этим адресом отложены, повторная проверка через %d ч",
                       missing, int(_DEAD_TTL // 3600))
    elif failure is not None and source != "superseded":
        if answer is None:
            logger.warning("домен %s не разрешён: %s", name, failure)
        elif age is not None:
            logger.warning("домен %s: резерв DNS source=%s age_s=%.3f", name, source, age)
    if answer and source in ("direct", "tunnel"):
        logger.debug("домен %s: DNS source=%s age_s=0", name, source)
    return answer, missing is not None


def _resolve_hosts(
    selection: builder.Selection, cfg: config.Config, mark, logger,
    tunnel_hosts: dict[str, ServerHostAnswer],
) -> tuple[dict, frozenset[str]]:
    """Домены серверов разрешаются через bootstrap-резолверы и попадают в dns.hosts.
    Второе значение — домены, которых в DNS нет: они только что ушли в карантин."""
    hosts: dict[str, list[str]] = {}
    failed: set[str] = set()
    gone: set[str] = set()
    for node in [*selection.members, *selection.spares, *selection.chains]:
        if not node.address or node.address in hosts or node.address in failed:
            continue
        try:
            ipaddress.ip_address(node.address)
            continue
        except ValueError:
            pass
        ips, missing = _lookup_host(
            node.address, node.keep_tag, cfg, mark, logger,
            tunnel=tunnel_hosts.get(node.address),
        )
        if ips is None:
            failed.add(node.address)
        else:
            hosts[node.address] = ips
        if missing:
            gone.add(node.address)
    return hosts, frozenset(gone)


def summary(assembly: Assembly) -> dict[str, int]:
    """Сводка разбора подписок: сколько серверов в работе и сколько отброшено."""
    stats = assembly.selection.stats
    return {
        "members": len(assembly.selection.members),
        "spares": len(assembly.selection.spares),
        # недоступные и служебные: служебные адреса, IPv6 при ipv6 = off, отсеянные
        # фильтром имён, домены без адреса и серверы, чей конфиг Xray не принимает
        "dropped": sum(stats.get(key, 0) for key in ("junk", "ipv6", "filter", "dns", "core"))
        + assembly.invalid,
        "duplicates": stats.get("duplicates", 0),
        "excluded": stats.get("excluded", 0),
        "dns": stats.get("dns", 0),
    }


def persist(
    paths: Paths,
    assembly: Assembly,
    quotas: dict[str, dict[str, int]],
    *,
    record_event: bool = True,
    applied: bool = True,
) -> None:
    """Записывает в SQLite состав узлов последней сборки и квоты подписок. applied — конфиг
    стал рабочим: тогда и снимок настроек ядра, по которым он собран (`xgw generate` пишет
    конфиг в отдельный файл — снимок у него не пишется)."""
    result = assembly.result
    nodes = [*assembly.selection.members, *assembly.selection.spares]
    by_fingerprint = {node.fingerprint: node for node in nodes}
    now = int(time.time())
    entries = []
    for info in result.nodes:
        node = by_fingerprint[info.fingerprint]
        entries.append(
            {
                "fingerprint": info.fingerprint,
                "tag": info.tag,
                "role": info.role,
                "name": node.name,
                "source": node.source,
                "address": node.address,
                "port": node.port,
                "updated": now,
            }
        )
    members = sum(1 for info in result.nodes if info.role == "proxy")
    try:
        store = Store(paths.db_file)
        try:
            store.replace_nodes(entries)
            store.prune_scans({info.probe_tag for info in [*result.nodes, *result.pool]})
            store.set_meta("quota", json.dumps(quotas, ensure_ascii=False))
            store.set_meta("nodes_summary", json.dumps(summary(assembly)))
            if applied and assembly.core:
                store.set_meta(profiling.CORE_META, json.dumps(assembly.core))
            if record_event:
                store.add_event(
                    "generate", f"участников: {members}, запасных: {len(entries) - members}"
                )
        finally:
            store.close()
    except Exception as exc:  # состояние не критично для генерации
        log.get_logger("engine").error("не удалось записать состояние: %s", exc)


# --- доступ к работающему ядру -------------------------------------------------


def make_api(paths: Paths, xray_bin: Path) -> ApiClient:
    """Клиент API Xray: адрес — из применённого конфига (ApiClient.address), до первого конфига —
    сокет paths.xray_api_socket."""
    return ApiClient(
        xray_bin, server=server_address(str(paths.xray_api_socket)),
        config_file=paths.xray_config_file,
    )


def make_service(paths: Paths, xray_bin: Path | None) -> XrayService:
    """systemd-юнит xgw-xray.service; там, где юнита нет (стенд до этапа 4 —
    XGW_XRAY_SERVICE=process), — обычный процесс с pid-файлом."""
    if os.environ.get("XGW_XRAY_SERVICE") == "process":
        return PidfileXrayService(
            xray_bin or paths.xray_bin, paths.xray_config_file, paths.run / "xray.pid"
        )
    return SystemdXrayService()


def make_applier(cfg: config.Config, paths: Paths, xray_bin: Path) -> Applier:
    return Applier(
        cfg, paths, make_api(paths, xray_bin), make_service(paths, xray_bin), xray_bin=xray_bin
    )


def make_singbox(cfg: config.Config, paths: Paths) -> singbox_apply.SingboxCore:
    """Применение и слежение за sing-box (второе ядро, apply/singbox.py)."""
    bin_path = singboxing.find_binary(None, paths)
    return singbox_apply.SingboxCore(
        cfg, paths, singbox_apply.make_service(paths, bin_path), bin_path=bin_path,
    )


def describe_singbox(outcome: singbox_apply.SingboxOutcome) -> str:
    """Итог применения конфига sing-box одной строкой — для вывода команд."""
    text = {
        "unchanged": "sing-box: изменений нет",
        "deferred": "sing-box: перечитывание отложено — через него идёт трафик, и оно оборвало "
                    "бы соединения (применить сейчас: xgw apply --now)",
        "started": "sing-box запущен",
        "reloaded": "конфиг sing-box перечитан",
        "generation": "sing-box: новое поколение выбрано через API; прежнее завершает соединения",
        "removed": "sing-box остановлен: серверов для него нет",
        "rejected": "конфиг sing-box отклонён, sing-box работает на прежнем",
        "rollback": "sing-box не принял новый конфиг — выполнен откат на last-good",
        "failed": "sing-box не поднялся, откат на last-good не помог",
    }.get(outcome.mode, outcome.mode)
    if outcome.detail and outcome.mode not in ("unchanged", "deferred"):
        text += f" ({outcome.detail})"
    return text


def apply_all(
    cfg: config.Config, paths: Paths, assembly: Assembly, applier: Applier, *,
    force_now: bool = False,
    singbox_core: singbox_apply.SingboxCore | None = None,
) -> tuple[ApplyOutcome | None, singbox_apply.SingboxOutcome | None]:
    """Применяет сборку: сначала sing-box (мосты должны слушать), затем Xray. Если sing-box
    конфиг не принял, Xray не применяется (он собран под него): вернётся только итог sing-box."""
    from .apply import singbox_generation as generations

    outcome = None
    if assembly.singbox is not None:
        core = singbox_core if singbox_core is not None else make_singbox(cfg, paths)
        if assembly.singbox.config is None and core.read() is not None:
            result = applier.apply(assembly.result.config, force_now=force_now)
            if result.mode in ("api", "restart", "unchanged"):
                generations.retire(core)
            return result, singbox_apply.SingboxOutcome(
                "deferred", "старое поколение завершает соединения")
        if generations.needed(core, assembly.singbox.config):
            try:
                prepared = generations.prepare(
                    core, assembly.singbox.config, assembly.result.config)
                result = generations.finish(core, applier, prepared)
            except (ValueError, OSError, XrayServiceError, cmd.CommandError) as exc:
                return None, singbox_apply.SingboxOutcome("rejected", str(exc))
            if result.mode == "api":
                assembly.result.config.clear()
                assembly.result.config.update(prepared.xray)
            return result, singbox_apply.SingboxOutcome(
                "generation" if result.mode == "api" else "rejected", result.detail)
        outcome = core.apply(
            assembly.singbox.config, reload=assembly.singbox.reload,
        )
        if outcome.mode in ("rejected", "rollback", "failed", "deferred"):
            return None, outcome
    return applier.apply(assembly.result.config, force_now=force_now), outcome


def describe(outcome: ApplyOutcome) -> str:
    """Итог применения одной строкой — для лога и вывода команд."""
    text = {
        "api": "применено через API без перезапуска",
        "restart": "применено с перезапуском Xray",
        "restart_deferred": "нужен перезапуск Xray — отложен",
        "unchanged": "изменений нет",
        "rejected": "конфиг отклонён, Xray работает на прежнем",
        "rollback": "Xray не поднялся с новым конфигом — выполнен откат на last-good",
        "failed": "Xray не поднялся, откат на last-good не помог",
    }.get(outcome.mode, outcome.mode)
    if outcome.ops:
        text += ": " + "; ".join(outcome.ops)
    if outcome.detail:
        text += f" ({outcome.detail})"
    return text
