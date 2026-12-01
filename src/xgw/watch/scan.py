"""Скан запасных серверов: probe.url через probe-inbound каждого spare-*.

Классы (раздел 6.8): OK, SLOW, FROZEN (часть тела, затем тишина — фиксируем
число байт), BODY_RESET (ответ начался, затем обрыв соединения — C02 кросс-аудита 4cc96b9:
раньше это был CONNECT_FAIL без байт), STALL_BEFORE_BODY, CONNECT_FAIL, TIMEOUT. Служебный
CANCELLED — проба прервана остановкой демона; в базу он не попадает.

Запасные лимитированных подписок проверяются дешёвым запросом (cheap_url, обычно
probe.trace_url — сотни байт вместо 57 КБ): каждый байт через такой сервер тратит квоту,
да ещё с множителем (cost.py). «Заморозку» такой запрос не ловит — её поймает первая
проверка сервера, когда он станет участником (daemon.Daemon._queue_members).
"""

from __future__ import annotations

import random
import threading
import time
from collections import deque
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass
from urllib.parse import urlsplit

from ..config import Config, probe_bytes
from ..generator.builder import PROBE_USER, NodeInfo
from .checks import DownloadResult, TLSWait, http_get_via_proxy

SLOW_SECONDS = 3.0  # эмпирический порог «медленно, но живо»
# Сколько трафика уходит на одну дешёвую проверку: ответ trace_url — несколько сотен
# байт, остальное — рукопожатие TLS (цепочка сертификатов) и заголовки. Оценка сверху.
CHEAP_SCAN_BYTES = 8_000
# Резервный выход балансировщика и лучшие кандидаты на его место (запасные лимитированных
# подписок классом хуже участников) проверяются дешёвым запросом раз в RESERVE_RECHECK —
# по RESERVE_CANDIDATES лучших (daemon.Daemon._reserve_step).
RESERVE_RECHECK = 6 * 3600.0
RESERVE_CANDIDATES = 3
# Свой сервер устройства — запасной — проверяется дешёвым запросом раз в DEVICE_CHECK, а RTT
# участников — раз в RTT_EVERY (daemon.Daemon._device_step, _rtt_step; 0.2.0). Здесь — чтобы
# их учитывал и бюджет проверок (status.probe_budget).
DEVICE_CHECK = 30.0
RTT_EVERY = 600.0
# Пробы без шаблона (анти-ТСПУ 2.0): собственная проба статическим файлом известного размера
# просит случайную его часть (Range) — от RANDOM_MIN байт до целого. Снаружи туннеля видна
# только длина всплеска, а одинаковые всплески по 57 КБ раз в несколько минут — заметный шаблон.
# RANDOM_MIN больше двух записей TLS (~32,7 КБ): «заморозка» по объёму на 16–32 КБ ловится и
# так (стенд phase_lab: обрыв видится кратно ~16,3 КБ).
RANDOM_MIN = 40_000
# Предел тела скана, если размер адреса неизвестен (C06 кросс-аудита 4cc96b9): Range — только
# просьба к серверу, ответ 200 с целым файлом читается не дальше запрошенного или известного
# размера, а незнакомый адрес — не дальше SCAN_CAP_BYTES.
SCAN_CAP_BYTES = 2_000_000


def planned_spares(
    view: list[NodeInfo],
    known: Collection[str],
    score: Callable[[NodeInfo], float],
    *,
    alternatives: set[str],
    everything: bool,
    tie_break: Callable[[], float],
) -> list[str]:
    """Вернуть теги запасных в порядке рейтинга, другого пути и случайного выбора."""
    shuffle = {info.probe_tag: tie_break() for info in view}
    spares = sorted(
        (info for info in view if info.role == "spare"),
        key=lambda info: (-score(info), info.fingerprint not in alternatives,
                          shuffle[info.probe_tag]),
    )
    return [
        info.probe_tag for info in spares
        if everything or (info.fingerprint in known and score(info) > 0)
    ]


def merge_queue(queue: deque[str], wanted: list[str], *, reorder: bool = False) -> deque[str]:
    """Добавить новые теги или поставить выбранные в конец в обновлённом порядке."""
    if reorder:
        selected = set(wanted)
        return deque([tag for tag in queue if tag not in selected] + wanted)
    queued = set(queue)
    queue.extend(tag for tag in wanted if tag not in queued)
    return queue


def watchdog_slot_limited(
    queue: Iterable[str],
    nodes: Mapping[str, NodeInfo],
    *,
    urgent: Collection[str],
    elapsed: float | None,
    interval: float,
    min_window: float,
) -> bool:
    """Откладывать плановые пробы при нехватке времени и без приоритетных тегов."""
    return (
        elapsed is not None
        and interval > 0
        and elapsed + min_window > interval
        and not urgent
        and not any(nodes[tag].role == "proxy" for tag in queue if tag in nodes)
    )


class ScanPacing:
    """История проб для status.json и счётчики пауз с запуска демона."""

    def __init__(self, gap: tuple[float, float], keep: int) -> None:
        self._gap = gap
        self._recent: deque[tuple[bool, float | None]] = deque(maxlen=keep)
        self._totals = {
            "planned": 0, "planned_min": None, "planned_max": None, "planned_outside": 0,
            "idle_max": None, "urgent": 0, "urgent_waited": 0,
        }

    def record(self, planned: bool, waited: float, *, idle: float | None) -> None:
        """Записать пробу. Для первой пробы шага промежуток и пауза не учитываются."""
        self._recent.append((planned, round(waited, 3) if idle is not None else None))
        if idle is None:
            return

        stats = self._totals
        waited = round(max(0.0, waited), 3)
        stats["idle_max"] = round(max(idle, stats["idle_max"] or 0.0), 3)
        if not planned:
            stats["urgent"] += 1
            stats["urgent_waited"] += waited > 0
            return
        stats["planned"] += 1
        stats["planned_max"] = max(waited, stats["planned_max"] or 0.0)
        low = stats["planned_min"]
        stats["planned_min"] = waited if low is None else min(low, waited)
        # Допуск 0,1 с сверху: ожидание события просыпается чуть позже срока.
        stats["planned_outside"] += not self._gap[0] - 0.01 <= waited <= self._gap[1] + 0.1

    def snapshot(self) -> dict:
        gaps = [round(gap, 2) for planned, gap in self._recent if planned and gap is not None]
        return {
            "gap_s": list(self._gap), "planned_gaps_s": gaps[-20:],
            "planned": sum(1 for planned, _ in self._recent if planned),
            "urgent": sum(1 for planned, _ in self._recent if not planned),
            "totals": dict(self._totals),
        }


def cheap_url(cfg: Config) -> str:
    """Адрес дешёвой проверки: probe.trace_url, а без него — probe.url."""
    return cfg.probe.trace_url.strip() or cfg.probe.url


@dataclass
class ScanResult:
    tag: str
    # OK | SLOW | FROZEN | BODY_RESET | STALL_BEFORE_BODY | CONNECT_FAIL | TIMEOUT
    verdict: str
    bytes_read: int       # байт тела до остановки
    seconds: float
    error: str = ""
    # Этап сбоя и код ответа HTTP (см. checks.DownloadResult): по ним отличают «не
    # отвечает сам адрес пробы» от «не работает сервер» (watch/target.py).
    kind: str = ""
    status: int = 0
    rtt_ms: float | None = None  # сетевая задержка (checks.DownloadResult.rtt_ms)
    phase: str = ""
    proxy_connect_timed_out: bool = False
    tls_wait: TLSWait | None = None


def classify(result: DownloadResult, seconds: float, slow: float = SLOW_SECONDS) -> str:
    if result.kind == "cancelled":
        return "CANCELLED"
    if result.ok:
        return "SLOW" if seconds > slow else "OK"
    if result.frozen:
        return "FROZEN"
    if result.kind == "reset" and (result.status or result.downloaded):
        return "BODY_RESET"  # ответ начался и оборвался: путь режет поток, как «заморозка»
    if result.stalled:  # тишина до первого байта тела
        return "STALL_BEFORE_BODY"
    if result.kind == "timeout":
        return "TIMEOUT"
    # Не открылся туннель, оборвалось соединение, сервер ответил ошибкой,
    # прокси отклонил запрос — узел для замены непригоден; причина — в error.
    return "CONNECT_FAIL"


def scan_node(
    node: NodeInfo,
    cfg: Config,
    *,
    probe_pass: str,
    probe_user: str = PROBE_USER,
    url: str | None = None,
    silence: float = 5.0,
    cancel: threading.Event | None = None,
    random_size: bool = False,
) -> ScanResult:
    """Проба одного узла через его probe-inbound (127.0.0.1:<probe_port>).

    random_size — для статического файла известного размера просить случайную его часть
    (range_size); у прочих адресов (trace, ?bytes=…) — как раньше, целиком.

    probe_pass — пароль из применённого конфига (builder.probe_state): у
    работающего Xray действует именно он. cancel — демон останавливается: проба
    прерывается, вердикт CANCELLED (о сервере он ничего не говорит, не записывается).
    """
    started = time.monotonic()
    target = url or cfg.probe.url
    ranged = range_size(target) if random_size else 0
    result = http_get_via_proxy(
        "127.0.0.1",
        node.probe_port,
        target,
        timeout=max(silence + 5.0, 15.0),
        silence=silence,
        proxy_user=probe_user,
        proxy_pass=probe_pass,
        user_agent=cfg.probe.user_agent,
        cancel=cancel,
        rtt=True,
        range_end=ranged,
        max_bytes=body_cap(target, ranged),
        min_body=1,  # ответ без тела (204) — не проба: файла нет
    )
    seconds = time.monotonic() - started
    return ScanResult(
        tag=node.tag,
        verdict=classify(result, seconds),
        bytes_read=result.downloaded,
        seconds=round(seconds, 2),
        error=result.error,
        kind=result.kind,
        status=result.status,
        rtt_ms=result.rtt_ms,
        phase=result.phase,
        proxy_connect_timed_out=result.proxy_connect_timed_out,
        tls_wait=result.tls_wait,
    )


def body_cap(url: str, ranged: int = 0) -> int:
    """Сколько байт тела читать самое большее: запрошенный Range, известный размер файла или
    SCAN_CAP_BYTES (C06)."""
    return ranged or probe_bytes(url) or SCAN_CAP_BYTES


def range_size(url: str) -> int:
    """Случайная длина тела пробы url: от RANDOM_MIN до размера файла; 0 — просить целиком
    (размер неизвестен, адрес с параметрами или файл меньше RANDOM_MIN)."""
    size = probe_bytes(url)
    if not size or size <= RANDOM_MIN or urlsplit(url).query:
        return 0
    return random.randint(RANDOM_MIN, size)


def scan_spares(
    spares: list[NodeInfo],
    cfg: Config,
    *,
    probe_pass: str,
    probe_user: str = PROBE_USER,
) -> list[ScanResult]:
    """Скан всех запасных подряд, в случайном порядке и со случайными паузами:
    строго периодические одинаковые серии запросов заметны со стороны."""
    order = list(spares)
    random.shuffle(order)
    results: list[ScanResult] = []
    for index, node in enumerate(order):
        if index:
            time.sleep(random.uniform(0.2, 1.5))
        results.append(scan_node(node, cfg, probe_pass=probe_pass, probe_user=probe_user))
    return results
