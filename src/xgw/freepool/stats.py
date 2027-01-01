"""Дневник бесплатного пула (веха М3, сутки наблюдения): сколько времени трафик шёл через пул и
сколько было закрыто, сколько раз и почему сменился ведущий сервер, средняя скорость ведущего,
замеры и пробы ядра, опоздавшие под нагрузкой, — по дням. По нему решается, нужны ли формула
рейтинга R32 и правила смены по качеству R35 (FREEPOOL-PLAN, «Что остаётся на М3»: «если
испытания покажут нужду»).

С восстановлением пула (М3) — и сколько молчащих серверов «pool» перепроверено вне очереди
(rechecked), сколько выбыло из состава (dropped) и сколько раз списки обновлялись вне расписания
из-за закрытого пула (refreshed). С проверкой YouTube (М3, watch/youtube.py) — сколько раз YouTube
проверялся через серверы «pool» (youtube_checked), сколько раз сервер его не пропускал
(youtube_blocked), тормозил (youtube_slow) или не дал замерить скорость — файлы Google через него
не скачались (youtube_unknown) — и сколько смен было из-за этого (switch_youtube).

Счётчики копит демон (Daemon._pool_step, _pool_spared, _pool_speed_step, _pool_silence,
_pool_due, _youtube_step) и пишет в meta
STATS_META не чаще раза в SAVE_EVERY; `xgw pool stats` печатает их вместе с трафиком пула и
подписки за те же дни (usage.py). Имён серверов здесь нет — только числа."""

from __future__ import annotations

import datetime
import json
import math
import sqlite3
import time
from collections.abc import Callable
from contextlib import closing

from ..config import Config
from ..net import lan
from ..paths import Paths
from ..store import Store
from ..usage import size
from ..watch.speed import mbps_text
from .traffic import pool_active

STATS_META = "pool_stats"
KEEP_DAYS = 30
SAVE_EVERY = 60.0
# Шаг демона — раз в watchdog.interval_s (20 с) плюс работа шага; промежуток длиннее — сон
# машины или остановка демона, а не время работы пула.
STEP_CAP = 120.0
# Почему сменился ведущий: первый выбор (или после «закрыто»), на более быстрый по замеру,
# прежний не отвечал, прежнего нет в составе «pool», выбран вручную, через прежний плох YouTube.
REASONS = ("first", "speed", "dead", "left", "manual", "youtube")
DIARY_FIELDS = (
    "active_s", "closed_s", "speed_s", "speed_dt", "closures", "measured", "failed", "spared",
    "rechecked", "dropped", "refreshed", "youtube_checked", "youtube_blocked", "youtube_slow",
    "youtube_unknown", *(f"switch_{reason}" for reason in REASONS),
)
TRAFFIC_FIELDS = ("pool_up", "pool_down", "sub_up", "sub_down")
STATUS_MAX_AGE = 180.0
ROUTE_REASONS = (
    "ready", "status_unavailable", "status_stale", "pool_status_unavailable", "pool_off",
    "traffic_unassigned", "capture_unready", "xray_unready", "no_live_exit",
)


def day_of(ts: float) -> str:
    return datetime.date.fromtimestamp(ts).isoformat()


def load(store) -> dict[str, dict[str, float]]:
    try:
        loaded = json.loads(store.get_meta(STATS_META) or "{}")
    except (ValueError, RecursionError):
        return {}
    if not isinstance(loaded, dict):
        return {}
    return {
        str(day): {str(key): value for key, value in values.items()
                   if type(value) is int or (type(value) is float and math.isfinite(value))}
        for day, values in loaded.items() if isinstance(values, dict)
    }


class Diary:
    """Счётчики пула за день; store — база демона (get_meta, set_meta)."""

    def __init__(self, store, *, clock: Callable[[], float] = time.time) -> None:
        self.store = store
        self.clock = clock
        self._days: dict[str, dict[str, float]] | None = None
        self._last: float | None = None
        self._saved_at = 0.0
        self._dirty = False

    def days(self) -> dict[str, dict[str, float]]:
        if self._days is None:
            self._days = load(self.store)
        return self._days

    def _add(self, field: str, amount: float, *, day: str | None = None) -> None:
        row = self.days().setdefault(day or day_of(self.clock()), {})
        row[field] = row.get(field, 0.0) + amount
        self._dirty = True

    def count(self, field: str, amount: float = 1.0) -> None:
        self._add(field, amount)
        self.flush()

    def tick(self, *, closed: bool, mbps: float | None) -> None:
        """Шаг пула с трафиком через него: время с прошлого шага — в «через пул», при закрытом —
        и в «закрыто», скорость ведущего (если замерен) — во взвешенную по времени среднюю."""
        now = self.clock()
        last, self._last = self._last, now
        if last is None or not 0 < now - last <= STEP_CAP:
            return
        today, previous = day_of(now), day_of(last)
        portions = [(today, now - last)]
        if previous != today:
            midnight = datetime.datetime.combine(
                datetime.date.fromtimestamp(now), datetime.time.min,
            ).timestamp()
            portions = [(previous, midnight - last), (today, now - midnight)]
        for day, spent in portions:
            if spent <= 0:
                continue
            self._add("active_s", spent, day=day)
            if closed:
                self._add("closed_s", spent, day=day)
            elif mbps is not None:
                self._add("speed_s", mbps * spent, day=day)
                self._add("speed_dt", spent, day=day)
        self.flush()

    def idle(self) -> None:
        """Через пул никто не идёт: следующий шаг с трафиком начнёт новый отрезок."""
        self._last = None

    def flush(self, *, force: bool = False) -> bool:
        """Return false if saving failed and the pending data remains dirty."""
        now = self.clock()
        if not self._dirty or (not force and 0 <= now - self._saved_at < SAVE_EVERY):
            return True
        oldest = (datetime.date.fromtimestamp(now) - datetime.timedelta(days=KEEP_DAYS)).isoformat()
        retained = {day: values for day, values in self.days().items() if day >= oldest}
        data = {day: {key: round(value, 1) for key, value in values.items()}
                for day, values in retained.items()}
        try:
            self.store.set_meta(STATS_META, json.dumps(data, sort_keys=True))
        except sqlite3.Error:
            return False  # запишется следующим разом
        self._days = retained
        self._saved_at, self._dirty = now, False
        return True


def report(store, days: int, *, clock: Callable[[], float] = time.time) -> list[dict]:
    """По строке на день за последние days дней, включая сегодня: счётчики дневника и трафик
    через пул и через подписку (usage.py)."""
    return _report(store, days, datetime.date.fromtimestamp(clock()))


def _report(store, days: int, today: datetime.date, *, legacy: bool = False) -> list[dict]:
    wanted = [(today - datetime.timedelta(days=offset)).isoformat()
              for offset in range(max(1, days) - 1, -1, -1)]
    tables = store.legacy_tables() if store is not None and legacy else None
    found = load(store) if store is not None and (tables is None or "meta" in tables) else {}
    usage = (store.usage_by_day(wanted[0], through=wanted[-1])
             if store is not None and (tables is None or "usage" in tables) else [])
    result = []
    for day in wanted:
        row: dict = {**found.get(day, {}), "day": day}
        for kind in ("pool", "sub"):
            rows = [item for item in usage if item["day"] == day and item["kind"] == kind]
            row[f"{kind}_down"] = sum(int(item["down"] or 0) for item in rows)
            row[f"{kind}_up"] = sum(int(item["up"] or 0) for item in rows)
        result.append(row)
    return result


def read_report(paths: Paths, days: int, *, clock: Callable[[], float] = time.time) -> list[dict]:
    """Текстовая сводка с пустыми строками для ещё не созданного дневника."""
    today = datetime.date.fromtimestamp(clock())
    try:
        paths.db_file.stat()
    except FileNotFoundError:
        return _report(None, days, today)
    with closing(Store(paths.db_file, read_only=True)) as store, store.read_transaction():
        return _report(store, days, today, legacy=True)


def snapshot(store, days: int, *, clock: Callable[[], float] = time.time) -> dict:
    """Снимок дневника с исходной точностью и только известными агрегатами."""
    observed_at = clock()
    rows = report(store, max(1, min(days, KEEP_DAYS)), clock=lambda: observed_at)
    return {
        "schema": 1,
        "observed_at_unix": observed_at,
        "days": [
            {"day": row["day"], **{key: row[key] for key in (*DIARY_FIELDS, *TRAFFIC_FIELDS)
                                   if key in row and row[key] >= 0}}
            for row in rows
        ],
    }


def read_snapshot(paths: Paths, days: int) -> dict:
    with closing(Store(paths.db_file, read_only=True)) as store, store.read_transaction():
        return snapshot(store, days)


def read_status(paths: Paths) -> object:
    try:
        return json.loads(paths.status_file.read_bytes())
    except (OSError, ValueError, RecursionError):
        return None


def _transport_problem(status: dict) -> str | None:
    capture = status.get("capture")
    if (not isinstance(capture, dict) or capture.get("mode") != "on"
            or capture.get("loaded") is not True or capture.get("blocked") is not False):
        return "capture_unready"
    xray = status.get("xray")
    if not isinstance(xray, dict) or xray.get("ok") is not True:
        return "xray_unready"
    return None


def readiness(status: object, now: float) -> dict:
    """Проверяет, готов ли штатный маршрут пула к наблюдению М3."""
    report = {"ready": False, "reason": "status_unavailable", "mode": "unknown",
              "scope": "none", "assigned_devices": 0, "live_exits": 0}
    if not isinstance(status, dict) or status.get("daemon") is not True:
        return report
    updated = status.get("updated")
    if type(updated) not in (int, float) or not 0 < updated <= now \
            or now - updated > STATUS_MAX_AGE:
        return {**report, "reason": "status_stale"}
    pool = status.get("free_pool")
    if not isinstance(pool, dict) or pool.get("mode") not in ("off", "observe", "on"):
        return {**report, "reason": "pool_status_unavailable"}
    report["mode"] = pool["mode"]
    flow = pool.get("traffic")
    flow = flow if isinstance(flow, dict) else {}
    devices = flow.get("devices")
    count = len(devices) if isinstance(devices, list) else 0
    scope = "house" if flow.get("all") is True else ("devices" if count else "none")
    live = flow.get("alive")
    report.update(scope=scope, assigned_devices=count,
                  live_exits=live if type(live) is int and live >= 0 else 0)
    if pool["mode"] == "off":
        return {**report, "reason": "pool_off"}
    if scope == "none":
        return {**report, "reason": "traffic_unassigned"}
    if problem := _transport_problem(status):
        return {**report, "reason": problem}
    if flow.get("closed") is not False or not report["live_exits"]:
        return {**report, "reason": "no_live_exit"}
    return {**report, "ready": True, "reason": "ready"}


def pilot_readiness(cfg: Config, status: object, now: float, eligible: int) -> dict:
    """Допуск к согласованной пробе одного устройства по сохранённым данным."""
    route = readiness(status, now)
    result = {"ready_for_device": False, "cached_eligible": eligible, "route": route}
    reason = route["reason"]
    if reason in ("status_unavailable", "status_stale", "pool_status_unavailable"):
        return {**result, "reason": reason}
    if cfg.free_pool.mode != "observe" or route["mode"] != "observe":
        return {**result, "reason": "observe_required"}
    if pool_active(cfg) or route["scope"] != "none":
        return {**result, "reason": "pool_route_present"}
    if not lan.lan_interface(cfg) or lan.gateway(cfg) is None:
        return {**result, "reason": "lan_unconfigured"}
    if cfg.zapret2.mode == "standalone":
        return {**result, "reason": "standalone_active"}
    assert isinstance(status, dict)
    if problem := _transport_problem(status):
        return {**result, "reason": problem}
    if not eligible:
        return {**result, "reason": "no_cached_candidate"}
    return {**result, "ready_for_device": True, "reason": "ready_for_device"}


def duration(seconds: float) -> str:
    """3 мин; 5 ч 12 мин; меньше минуты — в секундах."""
    if seconds < 60:
        return f"{int(seconds)} с"
    hours, minutes = divmod(round(seconds / 60), 60)
    return f"{hours} ч {minutes} мин" if hours else f"{minutes} мин"


def times(count: int) -> str:
    """1 раз, 2 раза, 5 раз."""
    if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        return f"{count} раза"
    return f"{count} раз"


def average_speed(row: dict) -> float | None:
    """Средняя скорость по взвешенной сумме и длительности замера."""
    weighted_sum = row.get("speed_s")
    measured_seconds = row.get("speed_dt")
    if (
        weighted_sum is None or weighted_sum < 0
        or measured_seconds is None or measured_seconds <= 0
    ):
        return None
    try:
        speed = weighted_sum / measured_seconds
    except OverflowError:
        return None
    return speed if math.isfinite(speed) else None


def text(rows: list[dict]) -> str:
    lines = ["Бесплатный пул по дням (трафик через пул — весь дом или устройства):"]
    for row in rows:
        active = row.get("active_s", 0.0)
        traffic = (f"трафик через пул ↓ {size(row['pool_down'])} ↑ {size(row['pool_up'])}, через "
                   f"подписку ↓ {size(row['sub_down'])} ↑ {size(row['sub_up'])}")
        if not active:
            lines.append(f"{row['day']}: через пул никто не шёл; {traffic}")
            continue
        switches = {reason: int(row.get(f"switch_{reason}", 0)) for reason in REASONS}
        closures = int(row.get("closures", 0))
        speed = average_speed(row)
        lines.append(f"{row['day']}: через пул {duration(active)}, закрыто "
                     f"{duration(row.get('closed_s', 0.0))}"
                     + (f" ({times(closures)})" if closures else ""))
        lines.append(f"  смен сервера {sum(switches.values())}: первый выбор {switches['first']}, "
                     f"на более быстрый {switches['speed']}, прежний не отвечал "
                     f"{switches['dead']}, прежний вне состава {switches['left']}, вручную "
                     f"{switches['manual']}, через прежний плох YouTube {switches['youtube']}")
        lines.append(f"  средняя скорость ведущего "
                     f"{mbps_text(speed) if speed is not None else '— (не замерялся)'}; замеров "
                     f"{int(row.get('measured', 0))}, не удались {int(row.get('failed', 0))}; "
                     f"проба ядра опоздала под нагрузкой: {int(row.get('spared', 0))}")
        lines.append(f"  восстановление: молчащих перепроверено вне очереди "
                     f"{int(row.get('rechecked', 0))}, выбыло из состава "
                     f"{int(row.get('dropped', 0))}, списки обновлены при закрытом пуле "
                     f"{int(row.get('refreshed', 0))}")
        lines.append(f"  YouTube: проверок {int(row.get('youtube_checked', 0))}, не пропускал "
                     f"{int(row.get('youtube_blocked', 0))}, тормозил "
                     f"{int(row.get('youtube_slow', 0))}, скорость не узнать "
                     f"{int(row.get('youtube_unknown', 0))}")
        lines.append(f"  {traffic}")
    return "\n".join(lines)
