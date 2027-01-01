"""Фоновая проверка сети и сохранённая диагностика панели."""

from __future__ import annotations

import contextlib
import logging
import sqlite3
import threading
import time
from collections.abc import Callable

from .. import actions
from ..config import Config
from ..net.capture import Capture
from ..net.cmd import Runner
from ..paths import Paths
from ..store import Store
from .status_snapshot import displayable_events


class PanelNetcheck:
    def __init__(self, paths: Paths, runner: Runner, logger: logging.Logger) -> None:
        self.paths = paths
        self.runner = runner
        self.log = logger
        self._thread: threading.Thread | None = None
        self._state_lock = threading.Lock()
        self._save_lock = threading.Lock()
        self._closed = False
        self._save_failed = False

    @property
    def closed(self) -> bool:
        with self._state_lock:
            return self._closed

    def close(self) -> None:
        # A transaction already in progress may finish before the panel stops.
        with self._save_lock, self._state_lock:
            self._closed = True
            self._save_failed = False

    def snapshot(self, event_limit: int) -> tuple[list[dict], dict, bool]:
        return self.snapshot_with_meta(event_limit)[:3]

    def snapshot_with_meta(
        self, event_limit: int,
        read_meta: Callable[[sqlite3.Connection], list[sqlite3.Row]] | None = None,
    ) -> tuple[list[dict], dict, bool, list[sqlite3.Row]]:
        from .. import netcheck  # diag imports the panel through install

        # A check may finish while reading SQLite. Keep that poll marked as running.
        with self._state_lock:
            running = not self._closed and self._thread is not None and self._thread.is_alive()
            save_failed = not running and self._save_failed
        events, saved = [], {}
        meta: list[sqlite3.Row] = []
        read_failed = events_read_failed = False
        try:
            self.paths.db_file.stat()
            with (
                contextlib.closing(Store(self.paths.db_file, read_only=True)) as store,
                store.read_transaction(),
            ):
                legacy = store.legacy_tables()
                if legacy is None or "events" in legacy:
                    try:
                        events = displayable_events(store.recent_events(event_limit))
                    except (OSError, sqlite3.Error):
                        events_read_failed = True
                try:
                    saved = netcheck.read_saved_from_store(store, legacy)
                except (OSError, sqlite3.Error):
                    read_failed = True
                # A second connection can be blocked by a pending writer or see
                # a newer version than the events. Read just the raw values here.
                if (read_meta is not None and store.conn.in_transaction
                        and (legacy is None or "meta" in legacy)):
                    with contextlib.suppress(sqlite3.Error):
                        meta = read_meta(store.conn)
        except FileNotFoundError:
            pass
        except (OSError, sqlite3.Error):
            read_failed = events_read_failed = True
        card = {**saved, "running": running}
        if read_failed:
            card["read_failed"] = True
        if save_failed:
            card["save_failed"] = True
        return events, card, events_read_failed, meta

    def start(self, cfg: Config, capture_factory: Callable[..., Capture]) -> actions.Outcome:
        with self._state_lock:
            if self._closed:
                return actions.Outcome(1, "Панель останавливается")
            if self._thread is not None and self._thread.is_alive():
                return actions.Outcome(0, "Проверка сети уже идёт…")
            job = threading.Thread(target=self._run, args=(cfg, capture_factory),
                                   name="xgw-netcheck", daemon=True)
            try:
                job.start()
            except (OSError, RuntimeError) as exc:
                self.log.error("проверка сети не запущена: %s", exc)
                return actions.Outcome(1, "Не удалось запустить проверку сети — повторите")
            self._thread = job
            self._save_failed = False
        return actions.Outcome(0, "Проверяю сеть — это займёт до 15 секунд…")

    def _run(self, cfg: Config, capture_factory: Callable[..., Capture]) -> None:
        from .. import netcheck

        started = time.time()
        try:
            capture = capture_factory(cfg, self.paths, logger=self.log)
            checks = netcheck.Netcheck(cfg, self.paths, runner=self.runner, logger=self.log,
                                       capture=capture).run()
        except Exception as exc:  # an unsuccessful check still has a result
            self.log.error("проверка сети: %s", exc)
            checks = [netcheck.Check("Проверка сети", netcheck.WARN, f"не выполнена: {exc}")]
        with self._save_lock:
            if self.closed:
                return
            try:
                with actions.open_store(self.paths) as store:
                    store.set_meta_with_event(
                        netcheck.META, netcheck.dumps(checks, started, time.time() - started),
                        "netcheck", "проверка сети: " + netcheck.summary(checks),
                    )
            except (OSError, sqlite3.Error) as exc:
                with self._state_lock:
                    self._save_failed = True
                self.log.error("итог проверки сети не записан: %s", exc)
