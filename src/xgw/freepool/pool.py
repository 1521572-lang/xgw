"""Бесплатный пул в режиме наблюдения (веха М1): сбор каталогов через несущий канал, проверки
кандидатов, сводка для состояния и панели. Трафик пользователей идёт через подписку.

Несущий канал — http-in работающего Xray (engine.healthy_http_in): серверы подписки. Сайты со
списками бесплатных серверов доступны только через VPN (решение заказчика 28.10.2026). Xray не
отвечает — запрос напрямую (сокетом с меткой обхода и своими резолверами), источник может быть
закрыт — тогда UNAVAILABLE, прежний снимок остаётся.

Каждый ответ: хост после перенаправлений — из списка доверенных у источника (providers.ORIGINS),
тело — не больше 8 МиБ (R11), между запросами к источнику — не меньше 2 с. Интервалы опроса —
free_pool.*_refresh_min со сдвигом ±20 % (R12); после ошибки — пауза 1, 2, 4… 60 минут.

Списки GitHub (providers.LIST_PROVIDERS) — так же через несущий канал (файлы — десятки КБ, раз в
free_pool.lists_refresh_min), а проверки их серверов — без бюджета трафика суток, своим числом
за шаг (free_pool.list_checks_per_step) и чаще (LIST_CHECK_EVERY): решение заказчика 28.10.2026.

Туннели — с вехи М2в серверы SSTP VPN Gate (OpenVPN убран 29.10.2026 по решению заказчика):
пределы подключений R29 и порядок проверки — прежние, вход — общий «vpn»/«vpn».
"""

from __future__ import annotations

import math
import random
import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import asdict, replace
from pathlib import Path
from urllib.parse import urlsplit

from .. import fetch, log, masking
from ..config import Config
from ..net import cmd
from ..paths import LockTimeout, Paths
from . import backend as backending
from . import probe as probing
from . import providers, regions
from . import traffic as trafficking
from .models import CHECK_PHASE_SCHEMA, Access, Backend, ProviderResult, Status, Variant
from .store import PoolStore, catalog_fresh, catalog_retrieved_at

MAX_DOCUMENT = 8 * 1024 * 1024
REQUEST_SPACING = 2.0
BACKOFF_MAX = 3600.0
JITTER = 0.2
CHECK_EVERY = 6 * 3600.0  # проверенный вариант снова — не раньше
# Сервер списка GitHub — чаще: списки обновляются раз в 2–4 часа, серверы живут недолго, а
# трафик их проверок не бережётся (решение заказчика 28.10.2026).
LIST_CHECK_EVERY = 2 * 3600.0
# Сервер балансировщика «pool», который молчит у проб ядра, проверяется вне расписания, но не
# чаще (восстановление, М3: истёкший ключ или ушедший сервер выбывает с первой неудачей).
URGENT_GAP = 15 * 60.0
GEO_REFRESH_LEAD = 30 * 60.0
RECOVERY_STEPS = 7  # 1, 2, 4, 8, 16, 32, 60 минут
RECOVERY_KINDS = frozenset({"timeout", "reset", "stall", "truncated"})
DAY = 86400.0
HOUR = 3600.0

Fetcher = Callable[..., fetch.FetchResult]


def _regular_check_at(cfg: Config, record: dict, checked: float, every: float) -> float:
    geo_at = trafficking.geo_checked_at(record)
    regular = checked + every
    if not geo_at:
        return regular
    ttl = cfg.free_pool.geo_ttl_seconds
    refresh = geo_at + ttl - min(GEO_REFRESH_LEAD, ttl / 2)
    source = trafficking.geo_source(cfg)
    if record.get("geo_source", source) != source:
        refresh = checked
    return min(regular, max(checked + URGENT_GAP, refresh))


def _geo_record(cfg: Config, variant: Variant, old: dict, outcome: probing.Outcome,
                now: float) -> dict:
    source = trafficking.geo_source(cfg)
    country = trafficking.country_code(outcome.egress_country)
    geo = {"geo_source": source, "geo_checked_at": 0, "egress_country": ""}
    if outcome.verdict not in ("OK", "SLOW"):
        return geo
    prior_ip = old.get("egress_ip_key", "")
    ip_key = outcome.egress_ip_key
    same_source = (old.get("geo_source", source) == source
                   and trafficking.credentials_match(variant, old))
    if ip_key or (same_source and prior_ip):
        geo["egress_ip_key"] = ip_key or prior_ip
    if outcome.geo_conflict:
        geo["geo_conflict"] = True
    elif country:
        geo.update(egress_country=country, geo_checked_at=now)
    elif same_source and (not ip_key or ip_key == prior_ip):
        geo.update(egress_country=trafficking.country_code(old.get("egress_country")),
                   geo_checked_at=trafficking.geo_checked_at(old))
        if old.get("geo_conflict") is True:
            geo["geo_conflict"] = True
    return geo


class PoolError(Exception):
    """Ответ источника не принят (чужой хост, слишком большой)."""


def _due(seconds: float) -> float:
    return seconds * random.uniform(1.0 - JITTER, 1.0 + JITTER)


def _listed(key: str, prefixes: frozenset[str]) -> bool:
    """id варианта среди начал id (теги pool-<страна>-<начало> рабочего конфига)."""
    return any(key.startswith(prefix) for prefix in prefixes)


def _recovery(record: dict, wanted: list[str]) -> tuple[int, float, str] | None:
    state = record.get("recovery")
    if not isinstance(state, dict):
        return None
    count, due, country = state.get("failures"), state.get("until"), state.get("country")
    if (type(count) is not int or not 1 <= count <= RECOVERY_STEPS
            or type(due) not in (int, float) or not math.isfinite(due) or due <= 0
            or not isinstance(country, str)
            or not any(regions.allowed(country, region) for region in wanted)):
        return None
    return count, float(due), country


class _ExplorationCancel:
    """Отмена необязательной проверки остаётся в силе до её завершения."""

    def __init__(self, store: PoolStore, cancel) -> None:
        self.store, self.cancel = store, cancel
        self.paused = False

    def is_set(self) -> bool:
        self.paused = self.paused or self.store.background_paused()
        return self.paused or (self.cancel is not None and self.cancel.is_set())


class FreePool:
    """Состояние наблюдения: расписание опросов и проверок (в памяти), снимки и итоги
    проверок — в PoolStore."""

    def __init__(self, cfg: Config, paths: Paths, *, logger=None, clock=time.time,
                 fetcher: Fetcher = fetch.fetch_url, sleep=time.sleep,
                 runtime: backending.Backend | None = None,
                 runner: cmd.Runner = cmd.run) -> None:
        self.cfg = cfg
        self.paths = paths
        self.store = PoolStore(paths)
        self.runner = runner
        self.runtime = runtime or backending.Backend(paths, runner=runner, logger=logger)
        self.backend_problem = "ещё не проверялся"
        self._reconciled = False
        self.resolve: probing.Resolver = fetch.resolve_domain  # имена серверов (server_hosts)
        self.log = logger or log.get_logger("freepool")
        self.clock = clock
        self.fetcher = fetcher
        self.sleep = sleep
        self.next_refresh: dict[str, float] = {}
        self.failures: dict[str, int] = {}
        self._restore_refresh_schedule()
        # Серверы балансировщика «pool» (начала id вариантов) и те из них, что молчат у проб
        # ядра: их проверки — раньше прочих (next_checks). Ставит демон (Daemon._pool_silence).
        self.members: frozenset[str] = frozenset()
        self.urgent: frozenset[str] = frozenset()
        self._lock = threading.Lock()
        self._summary_lock = threading.Lock()
        self._summary_revision = 0
        self._summary_snapshot: dict | None = None
        self._prune_retired()

    def _prune_retired(self) -> None:
        """Снимки источников, которых в XGW больше нет (VPNJantit убран 28.10.2026 по отчёту
        вехи М1), удаляются с диска."""
        try:
            removed = self.store.prune(providers.PROVIDERS)
        except OSError as exc:
            self.log.warning("бесплатный пул: снимки убранных источников не удалены: %s", exc)
            return
        if removed:
            self.log.info("бесплатный пул: удалены снимки убранных источников — %s",
                          ", ".join(removed))
        try:
            retired = self.store.retire_openvpn()
        except OSError as exc:
            self.log.warning("бесплатный пул: остатки OpenVPN не удалены: %s", exc)
            return
        if retired:
            self.log.info("бесплатный пул: OpenVPN убран (веха М2в) — удалены %s",
                          ", ".join(retired))

    # --- источники ------------------------------------------------------------------------

    def _get(self, provider: str, url: str, via, mark: int | None) -> fetch.FetchResult:
        result = self.fetcher(
            url, headers={"User-Agent": self.cfg.probe.user_agent}, timeout=30.0, retries=1,
            proxy=via, mark=None if via else mark,
            bootstrap=None if via or mark is None else self.cfg.dns.resolvers,
        )
        host = (urlsplit(result.url or url).hostname or "").lower()
        if host not in providers.ORIGINS[provider]:
            raise PoolError(f"ответ с чужого хоста {host}")
        if len(result.body) > MAX_DOCUMENT:
            raise PoolError("ответ больше 8 МиБ")
        return result

    def _fetch_text(
        self, provider: str, url: str, via, mark,
    ) -> tuple[str | None, Status, str, int]:
        try:
            result = self._get(provider, url, via, mark)
        except fetch.FetchError as exc:
            return None, Status.UNAVAILABLE, masking.mask_text(str(exc))[:200], 0
        except PoolError as exc:
            return None, Status.SCHEMA_CHANGED, str(exc), 0
        if result.status == 429:
            return None, Status.RATE_LIMITED, "429 — источник просит реже", 0
        if result.status != 200:
            return None, Status.UNAVAILABLE, f"HTTP {result.status}", 0
        userinfo = fetch.parse_userinfo(result.headers.get("subscription-userinfo", ""))
        expiry = max(0, userinfo.get("expire", 0))
        return result.body.decode("utf-8", "replace"), Status.SUCCESS, "", expiry

    def poll(self, provider: str, *, via, mark: int | None) -> ProviderResult:
        """Один опрос источника (без учёта расписания)."""
        now = self.clock()
        if provider in (providers.VPNGATE, providers.VPNBOOK):
            # С вехи М2в — только ключи Outline (страница OpenVPN и её учётка не нужны).
            gate = provider == providers.VPNGATE
            url = providers.VPNGATE_URL if gate else providers.VPNBOOK_OUTLINE_URL
            parse = providers.parse_vpngate if gate else providers.parse_vpnbook_outline
            text, status, detail, expiry = self._fetch_text(provider, url, via, mark)
            if text is None:
                return ProviderResult(provider, status, retrieved_at=now, detail=detail)
            result = parse(text, now=now)
            if expiry:
                result.variants = [
                    replace(variant, credential_expires_at=expiry) for variant in result.variants
                ]
            return result
        if provider in providers.LIST_URLS:
            return self._poll_list(provider, via=via, mark=mark, now=now)
        return ProviderResult(provider, Status.DISABLED, retrieved_at=now)

    def _poll_list(self, provider: str, *, via, mark: int | None, now: float) -> ProviderResult:
        """Список GitHub: все его файлы (через несущий канал, как каталоги); не скачался
        один — PARTIAL, ни одного — итог первой ошибки (прежний снимок остаётся)."""
        documents: list[tuple[str, str]] = []
        problems: list[tuple[Status, str]] = []
        expiries: dict[str, int] = {}
        for index, url in enumerate(providers.LIST_URLS[provider]):
            if index:
                self.sleep(REQUEST_SPACING)
            text, status, detail, expiry = self._fetch_text(provider, url, via, mark)
            if text is None:
                problems.append((status, detail))
            else:
                documents.append((url, text))
                if expiry:
                    expiries[url] = expiry
        if not documents:
            status, detail = problems[0]
            return ProviderResult(provider, status, retrieved_at=now, detail=detail)
        result = providers.parse_link_list(provider, documents, now=now, expiries=expiries)
        if problems and result.status is Status.SUCCESS:
            result.status = Status.PARTIAL
            result.complete_response = False
            result.detail = f"файл списка не скачан: {problems[0][0]} {problems[0][1]}".strip()
        return result

    def _interval(self, provider: str) -> float:
        if provider in providers.LIST_PROVIDERS:
            return self.cfg.free_pool.lists_refresh_min * 60.0
        minutes = {
            providers.VPNGATE: self.cfg.free_pool.vpngate_refresh_min,
            providers.VPNBOOK: self.cfg.free_pool.vpnbook_refresh_min,
        }[provider]
        return minutes * 60.0

    def _restore_refresh_schedule(self) -> None:
        for provider in self.cfg.free_pool.providers:
            attempt = self.store.snapshot(provider).get("last_attempt")
            if not isinstance(attempt, dict):
                continue
            until = attempt.get("next_refresh_at")
            failures = attempt.get("failures")
            if type(until) in (int, float) and 0 < until < math.inf:
                self.next_refresh[provider] = until
            if type(failures) is int and failures > 0:
                self.failures[provider] = failures

    def refresh_requests(self) -> tuple[str, ...]:
        try:
            pending = self.store.refresh_requests()
        except (OSError, ValueError):
            self.log.warning("бесплатный пул: очередь запросов опроса не читается")
            return ()
        return tuple(provider for provider in pending if provider in self.cfg.free_pool.providers)

    def refresh_due(self, *, via, mark: int | None, force: bool = False) -> list[ProviderResult]:
        """Опросить источники, которым пора; между ними — REQUEST_SPACING."""
        results: list[ProviderResult] = []
        now = self.clock()
        way = "через подписку" if via else "напрямую"
        requested = self.refresh_requests()
        first = next((name for name in requested if now >= self.next_refresh.get(name, 0)), None)
        sources = (first,) if first else self.cfg.free_pool.providers
        for provider in sources:
            if self.store.background_paused():
                break
            regular = not force or provider in requested or provider in self.failures
            if regular and now < self.next_refresh.get(provider, 0.0):
                continue
            if results:
                self.sleep(REQUEST_SPACING)
                if self.store.background_paused():
                    break
            result = self.poll(provider, via=via, mark=mark)
            checked_at = self.clock()
            if result.status in (Status.SUCCESS, Status.PARTIAL):
                due = checked_at + _due(self._interval(provider))
                self.next_refresh[provider] = due
                self.failures.pop(provider, None)
                accepted = self.store.commit(result, next_refresh_at=due)
                self.log.info("бесплатный пул: %s — %s (%s), вариантов %d, отклонено %d%s",
                              provider, result.status, way, len(result.variants),
                              result.rejected, "" if accepted else " (снимок не заменён)")
            else:
                failures = self.failures.get(provider, 0) + 1
                pause = min(BACKOFF_MAX, 60.0 * 2 ** min(failures - 1, 6))
                due = checked_at + _due(pause)
                self.failures[provider] = failures
                self.next_refresh[provider] = due
                self.store.commit(result, next_refresh_at=due, failures=failures)
                self.log.warning("бесплатный пул: %s — %s (%s): %s; прежний снимок остаётся, "
                                 "следующая попытка через %d мин", provider, result.status, way,
                                 result.detail or "-", int(pause // 60))
            if provider in requested:
                try:
                    self.store.set_refresh_requested(provider, False)
                except (OSError, ValueError, LockTimeout):
                    self.log.warning("бесплатный пул: не удалось снять запрос опроса %s", provider)
            results.append(result)
        if any(result.status in (Status.SUCCESS, Status.PARTIAL) for result in results):
            self._prune_candidates()
        return results

    def _prune_candidates(self) -> None:
        """Итоги проверок вариантов, которых нет ни в одном снимке, — убрать: списки GitHub
        меняются каждые несколько часов, и candidates.json рос бы без конца."""
        current = {variant.variant_id for variant in self.variants()}
        self.store.discard_candidates(
            lambda key, _record: not key.startswith("_") and key not in current,
        )

    # --- кандидаты и проверки -------------------------------------------------------------

    def _catalog(self, now: float) -> Iterator[tuple[Variant, bool]]:
        for provider in self.cfg.free_pool.providers:
            for variant, fresh in self.store.catalog(provider, now):
                if variant.access == Access.FREE:
                    yield variant, fresh

    def variants(self) -> list[Variant]:
        return [variant for variant, _fresh in self._catalog(self.clock())]

    def wanted_regions(self) -> list[str]:
        return trafficking.wanted_regions(self.cfg)

    def _in_region(self, country: str) -> bool:
        return any(regions.allowed(country, region) for region in self.wanted_regions())

    def test_request(self) -> str | None:
        try:
            return self.store.test_request()
        except (OSError, ValueError):
            self.log.warning("бесплатный пул: запрос проверки кандидата не читается")
            return None

    def _finish_test(self, variant_id: str) -> None:
        try:
            self.store.finish_test(variant_id)
        except (OSError, ValueError, LockTimeout):
            self.log.warning("бесплатный пул: не удалось снять запрос проверки кандидата")

    def next_checks(
        self, limit: int | None, *, tunnels: bool = False, requested: str | None = None,
        spread_exploration: bool = True,
    ) -> list[Variant]:
        """Кого проверить сейчас (None — всех по порядку). Первыми — серверы «pool», которые
        молчат у проб ядра (urgent): вне расписания, но не чаще URGENT_GAP. Затем, когда им пора,
        остальные серверы «pool» (members) и прежде пригодные (OK или SLOW в регионе): после сна
        или выключения шлюза допуск восстанавливается с них, а не с сотен непроверенных (М3).
        Запрошенная проверка после действующих участников, с обычным сроком допуска в очередь.
        Затем прочие: с подсказкой нужного региона, ещё не проверенные и давно проверенные.
        Ранее пригодные после временного сбоя снова допускаются к проверке по сроку recovery.
        Для действующего участника сохраняется минимальный промежуток URGENT_GAP.
        Сервер SSTP, у которого проверяли только адрес (REACHABLE, без бэкенда), туннелем
        проверяется сразу, а не через 6 часов. При поиске новых серверов из списков GitHub
        учитывается срок каждой строки на начало планирования. В каждой группе подсказок региона
        сначала идут разные IPv4:порт Xray/TCP, затем повторные варианты тех же адресов.
        Отключение перестановки нужно для сравнения очередей."""
        now = self.clock()
        state = self.store.candidates()
        members, urgent_ids = self.members, self.urgent
        wanted = self.wanted_regions()
        ready: list[tuple[tuple, Variant]] = []
        request_present = False
        for variant, fresh in self._catalog(now):
            if variant.credentials_expired(now):
                continue
            key = variant.variant_id
            selected = key == requested
            request_present |= selected
            record = state.get(key, {})
            checked = (trafficking.check_time(record, now)
                       if trafficking.credentials_match(variant, record) else 0.0)
            if not checked:
                record = {}
            if tunnels and variant.backend == Backend.SSTP \
                    and record.get("verdict") == "REACHABLE":
                checked = 0.0
            every = LIST_CHECK_EVERY if variant.provider in providers.LIST_PROVIDERS \
                else CHECK_EVERY
            member = _listed(key, members)
            urgent = _listed(key, urgent_ids) and now - checked >= URGENT_GAP
            recovery = _recovery(record, wanted)
            if recovery:
                due = max(recovery[1], checked + URGENT_GAP) if member else recovery[1]
                if now < due:
                    continue
            elif (checked and not urgent
                  and now < _regular_check_at(self.cfg, record, checked, every)):
                continue
            # Последняя подтверждённая страна сохраняет приоритет повторной пробы даже
            # после истечения допуска. Свежесть страны для маршрута проверяется отдельно.
            country, _ = trafficking.egress_evidence(self.cfg, record, checked)
            good = record.get("verdict") in ("OK", "SLOW") and self._in_region(country)
            tier = 0 if urgent else 1 if member else 2 if selected else 3 if good or recovery else 4
            if tier == 4 and not fresh and variant.provider in providers.LIST_PROVIDERS:
                continue
            hint_ok = self._in_region(variant.country_hint)
            ready.append(((tier, not hint_ok, checked, variant.backend != Backend.XRAY, key),
                          variant))
        if requested and not request_present:
            self._finish_test(requested)
        ready.sort(key=lambda item: item[0])
        queued = [variant for _key, variant in ready]
        if spread_exploration:
            seen: set[tuple[bool, str, int]] = set()
            deferred: set[int] = set()
            for index, (rank, variant) in enumerate(ready):
                if (rank[0] != 4 or variant.provider not in providers.LIST_PROVIDERS
                        or variant.backend != Backend.XRAY or variant.transport != "tcp"
                        or variant.host or not variant.address):
                    continue
                endpoint = (rank[1], variant.address, variant.port)
                if endpoint in seen:
                    deferred.add(index)
                seen.add(endpoint)
            if deferred:
                order = sorted(range(len(ready)), key=lambda i: (*ready[i][0][:2], i in deferred))
                queued = [ready[i][1] for i in order]
        return queued[:limit]

    def spent_today(self) -> int:
        return self._spent(self.store.candidates(), "_ledger", self.clock())

    def refresh_backend(self) -> str:
        """Годится ли бэкенд туннелей сейчас (backend.unavailable); при первой проверке —
        убрать следы поколений прошлого запуска демона."""
        self.backend_problem = backending.unavailable(self.paths, self.runner)
        if not self.backend_problem and not self._reconciled:
            removed = self.runtime.reconcile()
            self._reconciled = True
            if removed:
                self.log.info("бесплатный пул: убраны поколения прошлого запуска — %d", removed)
        return self.backend_problem

    def handshakes(self) -> list[list]:
        return self._handshakes(self.store.candidates(), self.clock())

    @staticmethod
    def _handshakes(state: dict, now: float) -> list[list]:
        data = state.get("_handshakes") or {}
        return [item for item in data.get("items", [])
                if isinstance(item, list) and len(item) == 2 and now - float(item[0]) < DAY]

    def handshake_allowed(self, provider: str) -> bool:
        """Пределы новых подключений туннелей (R29): в час, в сутки, в час на источник."""
        pool = self.cfg.free_pool
        now = self.clock()
        items = self.handshakes()
        hour = [item for item in items if now - float(item[0]) < HOUR]
        return (len(hour) < pool.handshakes_per_hour and len(items) < pool.handshakes_per_day
                and len([item for item in hour if item[1] == provider])
                < pool.provider_handshakes_per_hour)

    def _note_handshake(self, provider: str) -> None:
        with self.store.edit_candidates() as state:
            now = self.clock()
            state["_handshakes"] = {"items": [*self._handshakes(state, now), [now, provider]]}

    def _lan(self) -> tuple[str, ...]:
        from ..net import lan

        gateway = lan.gateway(self.cfg)
        return (str(gateway.network),) if gateway is not None else ()

    def check_some(self, *, mark: int | None, xray_bin: Path | None, via=None,
                   cancel=None) -> int:
        """Проверить до free_pool.checks_per_step вариантов каталогов в пределах бюджета
        суток (_ceiling); туннелем SSTP — не больше одного за шаг и в пределах рукопожатий (R26,
        R29). Серверы списков GitHub — сверх этого, до free_pool.list_checks_per_step за шаг и
        без бюджета (решение заказчика 28.10.2026: экономия трафика для них не нужна)."""
        limits = {
            "catalog": self.cfg.free_pool.checks_per_step,
            "list": self.cfg.free_pool.list_checks_per_step,
        }
        if not any(limits.values()):
            return 0
        if not self.members and self.store.background_paused():
            return 0
        spent = self.spent_today()
        tunnels = not self.refresh_backend() and xray_bin is not None
        done = {"catalog": 0, "list": 0}
        completed = 0
        tunnel_checks = 0
        # Все кандидаты по порядку: у источника исчерпан предел подключений — проверяются
        # следующие, а не только первые несколько.
        requested = None if self.store.background_paused() else self.test_request()
        for variant in self.next_checks(None, tunnels=tunnels, requested=requested):
            if all(done[kind] >= limits[kind] for kind in done):
                break
            if cancel is not None and cancel.is_set():
                break
            if variant.credentials_expired(self.clock()):
                continue
            key = variant.variant_id
            member = _listed(key, self.members)
            if not member and self.store.background_paused():
                continue
            kind = "list" if variant.provider in providers.LIST_PROVIDERS else "catalog"
            if done[kind] >= limits[kind]:
                continue
            if kind == "catalog" and spent >= self._ceiling(key):
                continue
            tunnel = False
            probe_cancel = cancel if member else _ExplorationCancel(self.store, cancel)
            if probe_cancel is not None and probe_cancel.is_set():
                continue
            if variant.backend in (Backend.XRAY, Backend.SINGBOX):
                proxied = self._check_proxy(
                    variant, mark=mark, xray_bin=xray_bin, cancel=probe_cancel,
                )
                if proxied is None:
                    continue
                outcome = proxied
            elif not tunnels:
                outcome = probing.check_tunnel_reach(variant, mark)
            else:
                if tunnel_checks or not self.handshake_allowed(variant.provider):
                    continue
                if not probing.tunnel_peer(variant):
                    # Без публичного IPv4 подключаться не к чему — и предел не тратится.
                    outcome = probing.Outcome("UNTESTED", error="у сервера нет публичного IPv4")
                else:
                    self._note_handshake(variant.provider)
                    tunnel_checks += 1
                    tunnel = True
                    assert xray_bin is not None
                    outcome = probing.check_tunnel(
                        variant, runtime=self.runtime, cfg=self.cfg, xray_bin=xray_bin,
                        run_dir=self.paths.run / "freepool", user=providers.VPNGATE_USER,
                        password=providers.VPNGATE_PASSWORD, lan=self._lan(), cancel=probe_cancel,
                    )
            if probe_cancel is not None and probe_cancel.is_set():
                outcome.verdict = "CANCELLED"
            self._record(variant, outcome, tunnel=tunnel)
            done[kind] += 1
            if kind == "catalog":
                spent += outcome.bytes_used
            if outcome.verdict == "CANCELLED":
                if cancel is not None and cancel.is_set():
                    break
                continue
            if key == requested and not self.store.background_paused():
                self._finish_test(key)
            completed += 1
        return completed

    def _ceiling(self, key: str) -> float:
        """Сколько байт проверок каталогов за сутки можно истратить к проверке этого варианта
        (R28): прочим — бюджет без защищённого резерва здоровья, серверу «pool» — с резервом,
        молчащему серверу «pool» — и аварийный запас сверху (восстановление, М3: иначе при
        исчерпанном бюджете ключ Outline в работе не перепроверялся бы вовсе)."""
        pool = self.cfg.free_pool
        megabytes = pool.budget_mb - pool.health_reserved_mb
        if _listed(key, self.urgent):
            megabytes = pool.budget_mb + pool.emergency_mb
        elif _listed(key, self.members):
            megabytes = pool.budget_mb
        return megabytes * 1_048_576

    def _check_proxy(self, variant: Variant, *, mark: int | None,
                     xray_bin: Path | None, cancel=None) -> probing.Outcome | None:
        """Сервер Xray или sing-box временным процессом; адрес — только публичный
        (server_hosts). None — проверить сейчас нечем (нет Xray): вариант ждёт."""
        if variant.backend == Backend.XRAY and xray_bin is None:
            return None
        try:
            hosts, why = probing.server_hosts(
                variant, self.cfg, mark, resolve=self.resolve, cancel=cancel,
            )
        except fetch.Cancelled:
            return probing.Outcome("CANCELLED")
        if why:
            return probing.Outcome("UNTESTED", error=why[:160], stage="endpoint_validation")
        run = self.paths.run / "freepool"
        if variant.backend == Backend.XRAY:
            assert xray_bin is not None
            return probing.check_xray(variant, self.cfg, xray_bin, run, hosts=hosts, cancel=cancel)
        from ..generator import singbox

        singbox_bin = singbox.find_binary(paths=self.paths)
        if singbox_bin is None:
            return probing.Outcome("UNTESTED", error="нет sing-box (ставит xgw install)",
                                   stage="core_missing")
        return probing.check_singbox(
            variant, self.cfg, singbox_bin, run, hosts=hosts, cancel=cancel,
        )

    def _record(self, variant: Variant, outcome: probing.Outcome, *, tunnel: bool = False) -> None:
        """Итог проверки варианта. tunnel — это было подключение туннеля: оно идёт и в журнал
        туннелей за сутки (_tunnels), который, в отличие от итогов по вариантам, не теряет
        записи серверов, ушедших из списка VPN Gate (отчёт М2в.1: сводка показывала 2–3 попытки
        при 18 настоящих). Отмена сохраняет учёт уже прочитанных байтов и прежнюю пригодность."""
        if outcome.verdict == "CANCELLED" and not outcome.bytes_used:
            return
        with self.store.edit_candidates() as state:
            self._record_result(state, variant, outcome, tunnel=tunnel)
        if outcome.verdict == "CANCELLED":
            return
        self.log.info("бесплатный пул: проверка %s (%s, %s) — %s%s%s", variant.name[:48],
                      variant.backend, variant.transport, outcome.verdict,
                      f", выход {outcome.egress_country}" if outcome.egress_country else "",
                      f"; изнутри: {outcome.diagnosis}" if outcome.diagnosis else "")

    def _record_result(
        self, state: dict[str, dict], variant: Variant, outcome: probing.Outcome, *, tunnel: bool,
    ) -> None:
        now = self.clock()
        # Трафик проверок серверов списков — отдельно: в бюджет суток он не входит.
        key = "_list_ledger" if variant.provider in providers.LIST_PROVIDERS else "_ledger"
        ledger = state.get(key) or {"items": []}
        ledger["items"] = [item for item in ledger.get("items", [])
                           if isinstance(item, list) and now - float(item[0]) < DAY]
        if outcome.bytes_used:
            ledger["items"].append([now, outcome.bytes_used])
        state[key] = ledger
        if outcome.verdict == "CANCELLED":
            return
        if tunnel:
            state["_tunnels"] = {"items": [
                *self._tunnels(state, now), [now, outcome.verdict, 1 if outcome.tunnel_up else 0]]}
        old = state.get(variant.variant_id) or {}
        old_check = trafficking.check_time(old, now)
        if not old_check:
            old = {}
        record = {
            "checked_at": now, "verdict": outcome.verdict, "seconds": outcome.seconds,
            "error": outcome.error[:160],
            "provider": variant.provider, "backend": variant.backend,
            "connect_seconds": outcome.connect_seconds, "bytes": outcome.bytes_used,
            "tunnel_up": outcome.tunnel_up,
            "diagnosis": outcome.diagnosis[:probing.DIAGNOSIS_MAX],
            "check_phase_schema": CHECK_PHASE_SCHEMA,
            "stage": outcome.stage, "probe_kind": outcome.probe_kind,
            "probe_phase": outcome.probe_phase, "http_status": outcome.http_status,
            **_geo_record(self.cfg, variant, old, outcome, now),
        }
        if variant.credential_expires_at:
            record["credential_expires_at"] = variant.credential_expires_at
        if outcome.verdict == "TIMEOUT" and outcome.probe_phase == "tls" and outcome.tls_wait:
            record["tls_wait"] = asdict(outcome.tls_wait)
        if (variant.backend in (Backend.XRAY, Backend.SINGBOX) and outcome.stage == "download"
                and outcome.verdict not in ("OK", "SLOW") and outcome.probe_kind in RECOVERY_KINDS
                and outcome.probe_phase != "proxy_connect"
                and outcome.http_status < 400):
            # Расписание проверок опирается на здоровье. Срок каталога проверяется при допуске.
            previous = (_recovery(old, self.wanted_regions())
                        if trafficking.credentials_match(variant, old) else None)
            if previous:
                failures, _, country = previous
            elif (old_check and 0 <= now - old_check <= trafficking.KEEP
                  and not trafficking.refusal(
                      self.cfg, variant, old, old_check, catalog_fresh=True, member=True,
                  )):
                failures, country = 0, str(old["egress_country"]).strip().upper()
            else:
                failures, country = 0, ""
            if country:
                failures = min(failures + 1, RECOVERY_STEPS)
                interval = min(BACKOFF_MAX, 60.0 * 2 ** (failures - 1))
                delay = min(BACKOFF_MAX, _due(interval))
                record["recovery"] = {
                    "failures": failures, "until": now + delay, "country": country,
                }
        state[variant.variant_id] = record

    # --- сводка ---------------------------------------------------------------------------

    def reconfigure(self, cfg: Config) -> bool:
        """Keep the published summary only under equivalent summary settings."""
        with self._summary_lock:
            changed = (
                cfg.free_pool != self.cfg.free_pool
                or trafficking.geo_source(cfg) != trafficking.geo_source(self.cfg)
            )
            self.cfg = cfg
            if changed:
                self._summary_snapshot = None
                self._summary_revision += 1
            return changed

    def cached_summary(self) -> dict | None:
        with self._summary_lock:
            return self._summary_snapshot

    def refresh_summary(self) -> None:
        with self._summary_lock:
            cfg, revision = self.cfg, self._summary_revision
        if cfg.free_pool.mode == "off":
            return
        snapshot = self.summary(cfg=cfg)
        with self._summary_lock:
            if revision == self._summary_revision:
                self._summary_snapshot = snapshot

    def summary(self, *, cfg: Config | None = None) -> dict:
        """Для status.json и панели: «найдено / поддерживается / проверено / пригодно» (R51),
        по источникам — итог опроса и время, по регионам — пригодные."""
        cfg = self.cfg if cfg is None else cfg
        now = self.clock()
        state = self.store.candidates()
        wanted = trafficking.wanted_regions(cfg)
        entries = [
            (variant, fresh) for name in cfg.free_pool.providers
            for variant, fresh in self.store.catalog(name, now) if variant.access == Access.FREE
        ]
        variants = [variant for variant, _ in entries]
        sources = source_rows(cfg, self.store, now)
        checked = [record for v in variants if (record := state.get(v.variant_id))
                   and trafficking.check_time(record, now)]
        ready = []
        for variant, fresh in entries:
            record = state.get(variant.variant_id)
            if not (fresh and record and trafficking.check_time(record, now)
                    and not variant.credentials_expired(now)
                    and trafficking.credentials_match(variant, record)
                    and record.get("verdict") in ("OK", "SLOW")):
                continue
            country, _reason = trafficking.egress_evidence(cfg, record, now)
            if any(regions.allowed(country, region) for region in wanted):
                ready.append(record)
        by_region: dict[str, int] = {}
        for record in ready:  # Кипр — и EU, и ASIA: показываются только нужные группы
            for region in regions.regions_of(record.get("egress_country") or ""):
                if "auto" in wanted or region in wanted:
                    by_region[region] = by_region.get(region, 0) + 1
        # Подключения туннелей за сутки — по журналу, а не по итогам вариантов из снимков.
        tunnels = self._tunnels(state, now)
        failures: dict[str, int] = {}
        for _when, verdict, up in tunnels:
            if not up:
                failures[verdict] = failures.get(verdict, 0) + 1
        day_items = self._handshakes(state, now)
        day_limit = cfg.free_pool.handshakes_per_day
        hour = [item for item in day_items if now - float(item[0]) < HOUR]
        ready_by_source: dict[str, int] = {}
        for record in ready:
            source = str(record.get("provider") or "")
            ready_by_source[source] = ready_by_source.get(source, 0) + 1
        listed = [v for v in variants if v.provider in providers.LIST_PROVIDERS]
        return {
            # Когда сводка посчитана: по нему панель берёт заново список серверов (/api/pool).
            "computed_at": now,
            "check_phase_schema": CHECK_PHASE_SCHEMA,
            "background_paused": self.store.background_paused(),
            "refresh_pending": list(self.refresh_requests()),
            "test_pending": self.test_request() is not None,
            "tunnel_backend": self.backend_problem,
            "tunnel_attempts": len(tunnels),
            "tunnels_up": len([item for item in tunnels if item[2]]),
            "tunnel_failures": failures,
            "handshakes_hour": len(hour), "handshakes_day": len(day_items),
            "handshakes_day_limit": day_limit,
            # Суточный предел занят (отчёт М2а.3: ночное наблюдение исчерпало его к утру) —
            # когда освободится следующее подключение: окно скользящее, 24 ч от самого старого.
            "handshakes_free_at": (min(float(item[0]) for item in day_items) + DAY
                                   if day_items and len(day_items) >= day_limit else 0.0),
            "mode": cfg.free_pool.mode, "region": cfg.free_pool.region,
            "region_policy": cfg.free_pool.region_policy,
            "retain_active_on_catalog_stale": cfg.free_pool.retain_active_on_catalog_stale,
            "found": len(variants),
            "supported_now": len([v for v in variants
                                  if v.backend in (Backend.XRAY, Backend.SINGBOX)]),
            "lists": len(listed),
            "lists_singbox": len([v for v in listed if v.backend == Backend.SINGBOX]),
            "outline": len([v for v in variants if v.backend == Backend.XRAY
                            and v.provider not in providers.LIST_PROVIDERS]),
            "sstp": len([v for v in variants if v.backend == Backend.SSTP]),
            "checked": len(checked), "ready": len(ready), "by_region": by_region,
            "ready_by_source": ready_by_source,
            "reachable_tunnel": len([r for r in checked if r.get("verdict") == "REACHABLE"]),
            "closed": len([r for r in checked if r.get("verdict") == "CLOSED"]),
            "spent_mb": round(self._spent(state, "_ledger", now) / 1_048_576, 1),
            "budget_mb": cfg.free_pool.budget_mb,
            "lists_spent_mb": round(self._spent(state, "_list_ledger", now) / 1_048_576, 1),
            "sources": sources,
        }

    @staticmethod
    def _tunnels(state: dict, now: float) -> list[list]:
        """Подключения туннелей за сутки: [время, вердикт, 1 — туннель поднимался]."""
        return [item for item in (state.get("_tunnels") or {}).get("items", [])
                if isinstance(item, list) and len(item) == 3 and now - float(item[0]) < DAY]

    @staticmethod
    def _spent(state: dict, key: str, now: float) -> int:
        return sum(int(item[1]) for item in (state.get(key) or {}).get("items", [])
                   if isinstance(item, list) and now - float(item[0]) < DAY)


def source_rows(cfg: Config, store: PoolStore, now: float, *, leases: bool = False) -> list[dict]:
    """Последний принятый каталог и последняя попытка загрузки каждого источника."""
    rows = []
    for provider in cfg.free_pool.providers:
        try:
            snap = store.snapshot(provider, strict=True)
            entries = store.catalog_entries(snap, now) if leases else None
        except (OSError, ValueError):
            row = {"id": provider, "status": "CACHE_INVALID", "retrieved_at": None,
                   "attempted_at": None, "detail": "", "variants": 0, "stale": False}
            if leases:
                row["leases"] = None
            rows.append(row)
            continue
        attempt = snap.get("last_attempt")
        if not isinstance(attempt, dict):
            attempt = {}
        retrieved_at = catalog_retrieved_at(snap)
        count = len(snap.get("variants") or [])
        row = {
            "id": provider, "status": attempt.get("status") or "—",
            "retrieved_at": retrieved_at, "attempted_at": attempt.get("retrieved_at"),
            "detail": attempt.get("detail") or "",
            "variants": count,
            "stale": bool(count or retrieved_at) and not catalog_fresh(retrieved_at, now),
        }
        if entries is not None:
            free = [fresh for variant, fresh in entries if variant.access == Access.FREE]
            fresh = sum(free)
            row["leases"] = {"fresh": fresh, "stale": len(free) - fresh}
        rows.append(row)
    return rows


def sources(cfg: Config, paths: Paths, now: float, *, leases: bool = False) -> dict:
    """Инвентарь CLI без учётных данных, адресов и свободного текста источников."""
    fields = ("id", "status", "retrieved_at", "attempted_at", "variants", "stale")
    if leases:
        fields += ("leases",)
    store = PoolStore(paths, strict_reads=leases)
    return {
        "mode": cfg.free_pool.mode,
        "sources": [{key: row[key] for key in fields}
                    for row in source_rows(cfg, store, now, leases=leases)],
    }


def server_rows(cfg: Config, paths: Paths, now: float, *,
                store: PoolStore | None = None) -> list[dict]:
    """Серверы пула для панели — вкладка «Бесплатные серверы», как серверы подписок: по строке
    на вариант — страна, протокол, итог последней проверки шлюза, когда перепроверка и почему
    сервер не допущен к трафику устройств (traffic.refusal). Ссылки, ключи и outbound'ы сюда не
    попадают. Наблюдение выключено — пусто: пул тогда серверы не проверяет."""
    if cfg.free_pool.mode == "off":
        return []
    store = store or PoolStore(paths)
    records = store.candidates()
    wanted = trafficking.wanted_regions(cfg)
    rows: list[dict] = []
    seen: set[str] = set()
    for provider in cfg.free_pool.providers:
        every = LIST_CHECK_EVERY if provider in providers.LIST_PROVIDERS else CHECK_EVERY
        for variant, fresh in store.catalog(provider, now):
            key = variant.variant_id
            if variant.access != Access.FREE or key in seen:
                continue
            seen.add(key)
            found = records.get(key)
            record = found if isinstance(found, dict) else {}
            checked = trafficking.check_time(record, now)
            if not checked:
                record = {}
            verdict = str(record.get("verdict") or "") if checked else ""
            egress, _ = trafficking.egress_evidence(cfg, record, now)
            delay_ms = trafficking.evidence_time(record.get("seconds")) * 1000
            connect = trafficking.evidence_time(record.get("connect_seconds"))
            recovery = _recovery(record, wanted)
            rows.append({
                "id": key, "source": provider,
                "name": (variant.name or f"{variant.host or variant.address}:{variant.port}")[:80],
                "protocol": variant.protocol, "backend": variant.backend,
                # Страна выхода — по проверке шлюза; пока её нет — подсказка каталога.
                "country": egress or variant.country_hint.upper(), "egress": bool(egress),
                "verdict": verdict, "checked_at": checked or None,
                "next_at": (recovery[1] if recovery else
                            _regular_check_at(cfg, record, checked, every) if checked else None),
                # Проба целиком (рукопожатия и файл), как задержка запасных серверов подписки.
                "delay_ms": round(delay_ms) if verdict in ("OK", "SLOW") and 0 < delay_ms < math.inf
                else None,
                "tunnel_up": bool(record.get("tunnel_up")),
                "connect_s": round(connect, 1) if connect else None,
                "error": str(record.get("error") or "")[:160] if checked else "",
                "why": trafficking.refusal(cfg, variant, found, now, catalog_fresh=fresh),
            })
    return rows


POOL_SOURCES = {
    providers.VPNGATE: "VPN Gate", providers.VPNBOOK: "VPNBook",
    providers.IGARECK: "GitHub igareck (проверены в России)",
    providers.MAHDIBLAND: "GitHub mahdibland",
}
POOL_STATUS = {
    "SUCCESS": "ок", "PARTIAL": "частично", "UNAVAILABLE": "недоступен",
    "NOT_MODIFIED": "без изменений",
    "RATE_LIMITED": "просит реже", "SCHEMA_CHANGED": "формат изменился",
    "DISABLED": "выключен",
    "RESOURCE_LIMIT": "слишком большой ответ",
    "CACHE_INVALID": "кеш каталога повреждён или не читается",
}


def render_sources(summary: dict, now: float) -> str:
    """Статус последней загрузки и возраст принятого каталога в читаемом виде."""
    lines = []
    for source in summary.get("sources") or []:
        when = source.get("retrieved_at")
        age = f"список {int((now - float(when)) // 60)} мин назад" if when else "списка ещё нет"
        extra = [age]
        if source.get("variants"):
            extra.append(f"вариантов {source['variants']}")
        if source.get("stale"):
            extra.append("список устарел")
        if "leases" in source:
            leases = source["leases"]
            if leases is None:
                extra.append("сроки публикаций недоступны")
            else:
                extra.extend((f"свежих записей {leases['fresh']}",
                              f"просроченных записей {leases['stale']}"))
        if source.get("detail"):
            extra.append(str(source["detail"]))
        name = POOL_SOURCES.get(source.get("id"), source.get("id"))
        status_text = POOL_STATUS.get(source.get("status"), source.get("status"))
        lines.append(f"  {name}: {status_text} · " + " · ".join(extra))
    return "\n".join(lines)


def _quota_text(free_at: float) -> str:
    """Суточный предел подключений туннелей занят — с какого времени снова можно."""
    if not free_at:
        return ""
    return (" — суточный предел занят, следующее после "
            + time.strftime("%d.%m %H:%M", time.localtime(free_at)))


def render(summary: dict, now: float) -> str:
    """`xgw pool status`: сводка наблюдения текстом."""
    mode = {"off": "выключен", "observe": "наблюдение (трафик через подписку)",
            "on": "весь дом через бесплатные серверы (подписка — несущий канал)"}.get(
        str(summary.get("mode")), str(summary.get("mode")))
    lines = [f"Бесплатный пул: {mode}; регион {summary.get('region')} "
             f"({'строго' if summary.get('region_policy') == 'strict' else 'с запасными'})"]
    selection = summary.get("selection")
    if selection and (selection["region"], selection["policy"]) != (
        summary.get("region"), summary.get("region_policy"),
    ):
        lines.append(f"Сохранён выбор {selection['region']} ({selection['policy']})")
    if summary.get("background_paused"):
        lines.append("Поиск и фоновые замеры приостановлены")
    if summary.get("refresh_pending"):
        lines.append("Ожидают опроса: " + ", ".join(summary["refresh_pending"]))
    if summary.get("test_pending"):
        lines.append("Проверка выбранного кандидата ожидает очереди")
    regions_text = ", ".join(f"{name} {count}" for name, count in sorted(
        (summary.get("by_region") or {}).items()))
    problem = summary.get("tunnel_backend") or ""
    lines.append(
        f"Найдено {summary.get('found', 0)}: из списков GitHub {summary.get('lists', 0)}"
        f" (из них только sing-box {summary.get('lists_singbox', 0)}), Outline "
        f"{summary.get('outline', 0)}, SSTP (VPN Gate) {summary.get('sstp', 0)}"
        + (f" (проверка туннелем недоступна: {problem})" if problem else ""))
    if not problem:
        failures = ", ".join(f"{code} {count}" for code, count in sorted(
            (summary.get("tunnel_failures") or {}).items()))
        lines.append(
            f"SSTP туннелем за сутки: попыток {summary.get('tunnel_attempts', 0)}, поднялось "
            f"{summary.get('tunnels_up', 0)}"
            + (f", отказы: {failures}" if failures else "")
            + f"; подключений за час {summary.get('handshakes_hour', 0)}, за сутки "
            f"{summary.get('handshakes_day', 0)} из {summary.get('handshakes_day_limit', '?')}"
            + _quota_text(float(summary.get("handshakes_free_at") or 0)))
    lines.append(
        f"Проверено {summary.get('checked', 0)}, пригодно {summary.get('ready', 0)}"
        + (f" ({regions_text})" if regions_text else "")
        + f"; SSTP с открытым адресом {summary.get('reachable_tunnel', 0)}, адрес закрыт "
        f"{summary.get('closed', 0)}")
    by_source = ", ".join(f"{POOL_SOURCES.get(name, name)} {count}" for name, count in sorted(
        (summary.get("ready_by_source") or {}).items()))
    if by_source:
        lines.append(f"Пригодные по источникам: {by_source}")
    lines.append(f"Трафик проверок за сутки: {summary.get('spent_mb', 0)} из "
                 f"{summary.get('budget_mb', 0)} МБ; серверы списков GitHub — "
                 f"{summary.get('lists_spent_mb', 0)} МБ (без предела)")
    flow = summary.get("traffic")
    if isinstance(flow, dict):
        lines.append(trafficking.text(flow))
    if catalogs := render_sources(summary, now):
        lines.append(catalogs)
    return "\n".join(lines)


def run_dir(paths: Paths) -> Path:
    return paths.run / "freepool"
