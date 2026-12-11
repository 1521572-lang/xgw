"""Метрики Xray: GET /debug/vars → observatory и счётчики.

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

import http.client
import json
import math
import re
import socket
from collections.abc import Mapping
from pathlib import Path

from .. import fetch
from ..paths import Paths

TAG = "metrics"
INBOUND_TAG = "xgw-metrics-in"
SOCKET_MODE = "0660"


def socket_listen(config: dict) -> str | None:
    inbounds = config.get("inbounds")
    if isinstance(inbounds, list):
        for inbound in inbounds:
            if isinstance(inbound, dict) and inbound.get("tag") == INBOUND_TAG:
                listen = inbound.get("listen")
                return listen if isinstance(listen, str) else ""
    return None


def applied_endpoint(config: object, socket_path: Path) -> int | Path:
    """Выбрать транспорт из применённого конфига, в том числе после отката."""
    section = config.get("metrics") if isinstance(config, dict) else None
    if not isinstance(section, dict):
        raise ValueError("нет применённой конфигурации метрик Xray")
    listen = socket_listen(config)
    if listen is not None:
        if (section.get("tag") == TAG and "listen" not in section
                and listen == f"{socket_path},{SOCKET_MODE}"):
            return socket_path
        raise ValueError("недопустимая конфигурация сокета метрик Xray")
    address = section.get("listen")
    legacy = (
        re.fullmatch(r"127\.0\.0\.1:([0-9]{1,5})", address) if isinstance(address, str) else None
    )
    if legacy and 1 <= (port := int(legacy[1])) <= 65535:
        return port
    raise ValueError("нет локального адреса метрик Xray")


def fetch_applied(paths: Paths, *, timeout: float = 5.0) -> dict:
    if paths.api_dirty_file.exists():
        raise RuntimeError("применение конфигурации Xray не подтверждено")
    config = json.loads(paths.xray_config_file.read_text(encoding="utf-8"))
    return fetch_metrics(applied_endpoint(config, paths.xray_metrics_socket), timeout=timeout)


def _read_socket(path: Path, timeout: float) -> tuple[int, bytes]:
    with socket.socket(socket.AF_UNIX) as connection:
        connection.settimeout(timeout)
        connection.connect(str(path))
        connection.sendall(
            b"GET /debug/vars HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n"
        )
        try:
            with http.client.HTTPResponse(connection) as response:
                response.begin()
                body = response.read(fetch.MAX_BODY + 1) if response.status == 200 else b""
                if len(body) > fetch.MAX_BODY:
                    raise ValueError("/debug/vars: превышен предел размера ответа")
                return response.status, body
        except http.client.HTTPException as exc:
            raise RuntimeError("некорректный ответ HTTP от сокета метрик Xray") from exc


def fetch_metrics(port: int | Path, *, timeout: float = 5.0) -> dict:
    """Прочитать сокет метрик или явно заданный порт прежнего конфига."""
    if isinstance(port, Path):
        status, body = _read_socket(port, timeout)
    else:
        result = fetch.fetch_url(
            f"http://127.0.0.1:{port}/debug/vars",
            timeout=timeout, retries=0, follow_redirects=False,
        )
        status, body = result.status, result.body
    if status != 200:
        raise RuntimeError(f"/debug/vars: HTTP {status}")
    snapshot = json.loads(body.decode("utf-8"))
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


def outbound_stats(metrics: object) -> Mapping | None:
    """Вернуть карту счётчиков. Пустая карта — действующий снимок, None — нет данных."""
    section = metrics.get("stats") if isinstance(metrics, Mapping) else None
    outbound = section.get("outbound") if isinstance(section, Mapping) else None
    return outbound if isinstance(outbound, Mapping) else None


def byte_counter(value: object) -> int | None:
    """Проверить значение счётчика байтов, сохраняя различие между нулём и пропуском."""
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    return None


def proxy_traffic(metrics: dict) -> int | None:
    """Сколько байт прошло через серверы в работе (outbound «proxy-*») с запуска Xray.

    Формат Xray 26.10.10 (проверено на живом процессе): "stats": {"outbound": {"proxy-a":
    {"downlink": 3000205, "uplink": 102}, …}, "inbound": {…}, "user": {…}} — счётчики есть,
    пока в конфиге включены stats и policy.system.statsOutbound*. None — счётчиков нет."""
    if outbound_stats(metrics) is None:
        return None
    return sum(outbound_totals(metrics).values())


def outbound_totals(metrics: dict) -> dict[str, int]:
    """Счётчики серверов в работе (outbound «proxy-*»): тег → байт uplink + downlink с запуска
    Xray. По ним демон считает скорость реального трафика каждого участника (0.1.18, ТЗ R5)."""
    result: dict[str, int] = {}
    for tag, counters in (outbound_stats(metrics) or {}).items():
        if str(tag).startswith("proxy-") and isinstance(counters, dict):
            uplink = byte_counter(counters.get("uplink"))
            downlink = byte_counter(counters.get("downlink"))
            if uplink is not None or downlink is not None:
                result[str(tag)] = (uplink or 0) + (downlink or 0)
    return result


def outbound_downlinks(metrics: dict) -> dict[str, int]:
    """Счётчики downlink серверов в работе (outbound «proxy-*»): тег → байт с запуска Xray.
    Нет счётчиков — пустой словарь (формат — как у proxy_traffic)."""
    result: dict[str, int] = {}
    for tag, counters in (outbound_stats(metrics) or {}).items():
        if str(tag).startswith("proxy-") and isinstance(counters, dict):
            downlink = byte_counter(counters.get("downlink"))
            if downlink is not None:
                result[str(tag)] = downlink
    return result
