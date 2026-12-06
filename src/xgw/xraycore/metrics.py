"""Метрики Xray: GET 127.0.0.1:<metrics_port>/debug/vars → observatory.

Фактический формат Xray 26.3.27 (проверено на живом процессе):
  "observatory": {
    "proxy-a": {"alive": true, "delay": 4, "outbound_tag": "proxy-a",
                 "health_ping": {"all": 2, "average": 4809600, ...}},
    "proxy-b": {"outbound_tag": "proxy-b", "health_ping": {"all": 2, "fail": 2}}
  }
`alive` отсутствует у мёртвых узлов; `delay` — миллисекунды,
`health_ping.average` — наносекунды. XGW только читает состояние
(переключает серверы сам Xray).
"""

from __future__ import annotations

import json
import math
import re

from .. import fetch


def fetch_metrics(port: int, *, timeout: float = 5.0) -> dict:
    result = fetch.fetch_url(
        f"http://127.0.0.1:{port}/debug/vars", timeout=timeout, retries=0, follow_redirects=False
    )
    if result.status != 200:
        raise RuntimeError(f"/debug/vars: HTTP {result.status}")
    snapshot = json.loads(result.body.decode("utf-8"))
    if not isinstance(snapshot, dict):
        raise ValueError("/debug/vars: expected a JSON object")
    return snapshot


def count_members(observatory: dict[str, dict], member_tags: list[str]) -> tuple[int, int, int]:
    """(живые, мёртвые, неизвестные) участники для watch.states.Signals.

    Тега нет в observatory — ядро ещё не завершило по нему ни одной пробы:
    это «неизвестно», а не «мёртв».
    """
    alive = sum(1 for tag in member_tags if tag in observatory and observatory[tag]["alive"])
    unknown = sum(1 for tag in member_tags if tag not in observatory)
    return alive, len(member_tags) - alive - unknown, unknown


def parse_duration(value: object, *, unit_ms: bool = True) -> float | None:
    """Значение → секунды. Число по умолчанию — миллисекунды (delay),
    unit_ms=False — наносекунды (health_ping.average)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        try:
            seconds = value / (1000.0 if unit_ms else 1e9)
        except OverflowError:
            return None
    elif isinstance(value, str):
        match = re.fullmatch(r"(\d+(?:\.\d*)?|\.\d+)\s*(ns|us|µs|ms|s|m|h)?", value.strip())
        if not match:
            return None
        factor = {
            "ns": 1e-9, "us": 1e-6, "µs": 1e-6, "ms": 1e-3, "s": 1.0, "m": 60.0, "h": 3600.0,
        }
        seconds = float(match.group(1)) * factor[match.group(2) or "ms"]
    else:
        return None
    return seconds if math.isfinite(seconds) and seconds >= 0 else None


def parse_observatory(metrics: dict) -> dict[str, dict]:
    """По каждому outbound-тегу — alive и delay (секунды)."""
    section = metrics.get("observatory")
    if isinstance(section, str):  # толерантность к JSON-строке
        try:
            section = json.loads(section)
        except json.JSONDecodeError:
            section = None
    if not isinstance(section, dict):
        return {}
    result: dict[str, dict] = {}
    for tag, entry in section.items():
        if not isinstance(entry, dict):
            continue
        delay: float | None = None
        if entry.get("delay") is not None:
            delay = parse_duration(entry["delay"], unit_ms=True)
        elif isinstance(entry.get("health_ping"), dict):
            average = entry["health_ping"].get("average")
            if average is not None:
                delay = parse_duration(average, unit_ms=False)
        result[str(tag)] = {"alive": entry.get("alive") is True, "delay": delay}
    return result


def _outbound_stats(metrics: dict) -> dict | None:
    section = metrics.get("stats") if isinstance(metrics, dict) else None
    outbound = section.get("outbound") if isinstance(section, dict) else None
    return outbound if isinstance(outbound, dict) else None


def _byte_counter(value: object) -> int | None:
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    return None


def proxy_traffic(metrics: dict) -> int | None:
    """Сколько байт прошло через серверы в работе (outbound «proxy-*») с запуска Xray.

    Формат Xray 26.10.10 (проверено на живом процессе): "stats": {"outbound": {"proxy-a":
    {"downlink": 3000205, "uplink": 102}, …}, "inbound": {…}, "user": {…}} — счётчики есть,
    пока в конфиге включены stats и policy.system.statsOutbound*. None — счётчиков нет."""
    if _outbound_stats(metrics) is None:
        return None
    return sum(outbound_totals(metrics).values())


def outbound_totals(metrics: dict) -> dict[str, int]:
    """Счётчики серверов в работе (outbound «proxy-*»): тег → байт uplink + downlink с запуска
    Xray. По ним демон считает скорость реального трафика каждого участника (0.1.18, ТЗ R5)."""
    result: dict[str, int] = {}
    for tag, counters in (_outbound_stats(metrics) or {}).items():
        if str(tag).startswith("proxy-") and isinstance(counters, dict):
            uplink = _byte_counter(counters.get("uplink"))
            downlink = _byte_counter(counters.get("downlink"))
            if uplink is not None or downlink is not None:
                result[str(tag)] = (uplink or 0) + (downlink or 0)
    return result


def outbound_downlinks(metrics: dict) -> dict[str, int]:
    """Счётчики downlink серверов в работе (outbound «proxy-*»): тег → байт с запуска Xray.
    Нет счётчиков — пустой словарь (формат — как у proxy_traffic)."""
    result: dict[str, int] = {}
    for tag, counters in (_outbound_stats(metrics) or {}).items():
        if str(tag).startswith("proxy-") and isinstance(counters, dict):
            downlink = _byte_counter(counters.get("downlink"))
            if downlink is not None:
                result[str(tag)] = downlink
    return result
