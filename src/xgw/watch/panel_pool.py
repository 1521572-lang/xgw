"""Чтение локального списка FreePool для панели без очереди и сохранения результатов."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from copy import copy, deepcopy

from ..config import Config
from ..freepool import pool
from ..freepool.store import PoolStore
from ..paths import Paths


class PanelPool:
    """Два чтения на экземпляр панели независимо от отчётов о трафике."""

    def __init__(self, paths: Paths, logger: logging.Logger, config: Callable[[], Config]) -> None:
        self._paths = paths
        self._log = logger
        self._config = config
        self._slots = threading.BoundedSemaphore(2)

    def read(self) -> dict | None:
        """None означает временный отказ. Пустой исправный каталог даёт servers=[]."""
        if not self._slots.acquire(blocking=False):
            return None
        try:
            # Правила отбора и источник геоданных могут смениться во время чтения.
            cfg = copy(self._config())
            cfg.free_pool = deepcopy(cfg.free_pool)
            cfg.probe = copy(cfg.probe)
            rows = pool.server_rows(
                cfg, self._paths, time.time(), store=PoolStore(self._paths, strict_reads=True),
            )
            current = self._config()
            if (cfg.free_pool != current.free_pool
                    or cfg.probe.trace_url != current.probe.trace_url):
                return None
            return {"mode": cfg.free_pool.mode, "region": cfg.free_pool.region, "servers": rows}
        except (OSError, ValueError, RecursionError) as exc:
            self._log.error("серверы бесплатного пула не прочитаны: %s", exc)
            return None
        finally:
            self._slots.release()
