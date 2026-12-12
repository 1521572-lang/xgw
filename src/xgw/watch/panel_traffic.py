"""Чтение отчётов панели. Сессией владеет Panel, снимок базы собирает usage.report."""

from __future__ import annotations

import logging
import sqlite3
import threading

from .. import usage
from ..config import Config
from ..paths import Paths


class PanelTraffic:
    """Два независимых чтения на панель для Web и Qt. Без очереди и кэша отчётов."""

    def __init__(self, paths: Paths, logger: logging.Logger) -> None:
        self._paths = paths
        self._log = logger
        self._slots = threading.BoundedSemaphore(2)

    def read(self, cfg: Config, days: str) -> dict:
        period = int(days) if days in ("1", "7", "30") else 1
        if not self._slots.acquire(blocking=False):
            return {"days": period, "error": "уже формируются другие отчёты о трафике"}
        try:
            return usage.report(cfg, self._paths, period)
        except (OSError, sqlite3.Error) as exc:
            self._log.error("учёт трафика не прочитан: %s", exc)
            return {"days": period, "error": "учёт трафика не прочитан"}
        finally:
            self._slots.release()
