"""Состояние XGW: SQLite (известные узлы, события, мета) и кэш подписок."""

from __future__ import annotations

import hashlib
import json
import logging
import math
import os
import re
import sqlite3
import time
from collections.abc import Iterable, Iterator
from contextlib import closing, contextmanager
from dataclasses import dataclass, field
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from typing import NamedTuple
from uuid import uuid4

from . import cost
from .paths import LockTimeout, atomic_write_bytes, atomic_write_json, file_lock, sync_directory

SCHEMA_VERSION = 1
SCAN_BODY_TIMEOUT = 0.25
SCAN_BODY_WINDOW = 86400
SCAN_BODY_REPLAY_BATCH = 128
MAX_USAGE_COUNTER = 2**63 - 1
LOG = logging.getLogger(__name__)
SCHEMA = (
    "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)",
    """CREATE TABLE IF NOT EXISTS nodes (
        fingerprint TEXT PRIMARY KEY,
        tag TEXT,
        role TEXT,
        name TEXT,
        source TEXT,
        address TEXT,
        port INTEGER,
        updated INTEGER
    )""",
    "CREATE INDEX IF NOT EXISTS nodes_tag ON nodes(tag)",
    """CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts REAL,
        kind TEXT,
        detail TEXT
    )""",
    "CREATE INDEX IF NOT EXISTS events_kind_id ON events(kind, id)",
    """CREATE TABLE IF NOT EXISTS scans (
        probe_tag TEXT PRIMARY KEY,
        verdict TEXT,
        bytes INTEGER,
        seconds REAL,
        error TEXT,
        ts REAL
    )""",
    """CREATE TABLE IF NOT EXISTS scan_bodies (
        ts REAL NOT NULL, origin TEXT NOT NULL, bytes INTEGER NOT NULL,
        source TEXT, quota_bytes INTEGER, purpose TEXT
    )""",
    "CREATE INDEX IF NOT EXISTS scan_bodies_ts ON scan_bodies(ts)",
    """CREATE TABLE IF NOT EXISTS usage (
        day TEXT,
        kind TEXT,
        key TEXT,
        up INTEGER NOT NULL DEFAULT 0,
        down INTEGER NOT NULL DEFAULT 0,
        billed INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY (day, kind, key)
    )""",
)


class _ScanBody(NamedTuple):
    ts: float
    origin: str
    size: int
    source: str | None
    quota_bytes: int | None
    purpose: str | None


def _scan_charge(
    db: sqlite3.Connection, tag: str, size: int, pattern: str | None,
) -> tuple[str | None, int | None]:
    rows = db.execute("SELECT source, name FROM nodes WHERE tag=? LIMIT 2", (tag,)).fetchall()
    if len(rows) != 1:
        return None, None
    source, name = rows[0]
    quota = db.execute("SELECT value FROM meta WHERE key='quota'").fetchone()
    try:
        if quota and source in cost.limited_sources(json.loads(quota[0])):
            return source, round(size * cost.multiplier(name or "", pattern))
    except (ValueError, TypeError, AttributeError, OverflowError, re.error):
        pass  # Байты остаются известны и при неполных метаданных.
    return source, None


def _insert_scan_body(db: sqlite3.Connection, item: _ScanBody) -> None:
    db.execute("INSERT INTO scan_bodies (ts, origin, bytes, source, quota_bytes, purpose) "
               "VALUES (?, ?, ?, ?, ?, ?)", item)


def _sqlite_busy(error: sqlite3.Error) -> bool:
    primary = getattr(error, "sqlite_errorcode", 0) & 0xFF
    return primary in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)


def _valid_pending_scan(item: _ScanBody) -> bool:
    return (type(item.ts) in (float, int) and math.isfinite(item.ts)
            and isinstance(item.origin, str) and type(item.size) is int
            and -(2**63) <= item.size < 2**63
            and isinstance(item.source, (str, type(None)))
            and (item.quota_bytes is None or (
                type(item.quota_bytes) is int and -(2**63) <= item.quota_bytes < 2**63
            ))
            and isinstance(item.purpose, (str, type(None))))


class Store:
    def __init__(self, path: Path, *, read_only: bool = False) -> None:
        self.path = path
        self.scan_revision = 0  # номер изменения сканов на этом соединении
        self._read_only = read_only
        self._indexes_ensured = False
        self._scan_pending = path.with_name(f"{path.name}.scan-pending")
        if read_only:
            self.conn = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True, timeout=2)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            self.conn = sqlite3.connect(path, timeout=10)
        self.conn.row_factory = sqlite3.Row
        try:
            if self._schema_version() < SCHEMA_VERSION and not read_only:
                self._migrate()
        except BaseException:
            self.conn.close()
            raise

    def _schema_version(self) -> int:
        version = self.conn.execute("PRAGMA user_version").fetchone()[0]
        if not 0 <= version <= SCHEMA_VERSION:
            raise sqlite3.DatabaseError(
                f"Неподдерживаемая версия схемы state.db: {version} (XGW: {SCHEMA_VERSION})"
            )
        return version

    def _migrate(self) -> None:
        """Инициализация и переход с неверсионированного журнала — одна транзакция."""
        with self.conn:
            self.conn.execute("BEGIN IMMEDIATE")
            # Пока ожидали запись, другой процесс мог завершить переход.
            if self._schema_version() == SCHEMA_VERSION:
                return
            for statement in SCHEMA:
                self.conn.execute(statement)
            info = self.conn.execute("PRAGMA table_info(scan_bodies)")
            columns = {row[1].lower() for row in info}
            if "purpose" not in columns:
                self.conn.execute("ALTER TABLE scan_bodies ADD COLUMN purpose TEXT")
            self.conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
            self._indexes_ensured = True

    def _ensure_hot_indexes(self) -> None:
        if self._indexes_ensured or self._read_only or self.conn.in_transaction:
            return
        row = self.conn.execute(
            "SELECT COUNT(*) FROM sqlite_master "
            "WHERE type = 'index' AND name IN ('nodes_tag', 'events_kind_id')"
        ).fetchone()
        if row and row[0] == 2:
            self._indexes_ensured = True
            return
        with self.conn:
            self.conn.execute("CREATE INDEX IF NOT EXISTS nodes_tag ON nodes(tag)")
            self.conn.execute("CREATE INDEX IF NOT EXISTS events_kind_id ON events(kind, id)")
        self._indexes_ensured = True

    def close(self) -> None:
        self.conn.close()

    @contextmanager
    def read_transaction(self) -> Iterator[None]:
        """Зафиксировать снимок чтения или использовать уже открытую транзакцию."""
        if self.conn.in_transaction:
            yield
            return
        with self.conn:
            self.conn.execute("BEGIN")
            yield

    def legacy_tables(self) -> set[str] | None:
        """Таблицы до миграции. Версионированная схема имеет обязательный набор таблиц."""
        if self._schema_version() != 0:
            return None
        rows = self.conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        return {row[0].lower() for row in rows}

    def set_meta(self, key: str, value: str) -> None:
        with self.conn:
            self._write_meta(key, value)

    def set_meta_with_event(self, key: str, value: str, kind: str, detail: str) -> None:
        """Зафиксировать значение и соответствующее событие одной транзакцией."""
        self._ensure_hot_indexes()
        with self.conn:
            self._write_meta(key, value)
            self._insert_event(kind, detail)

    def _write_meta(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO meta (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )

    def get_meta(self, key: str) -> str | None:
        row = self.conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None

    def upsert_nodes(self, entries: list[dict]) -> None:
        self._ensure_hot_indexes()
        with self.conn:
            self.conn.executemany(
                "INSERT INTO nodes (fingerprint, tag, role, name, source, address, port, updated) "
                "VALUES (:fingerprint, :tag, :role, :name, :source, :address, :port, :updated) "
                "ON CONFLICT(fingerprint) DO UPDATE SET tag=excluded.tag, role=excluded.role, "
                "name=excluded.name, source=excluded.source, address=excluded.address, "
                "port=excluded.port, updated=excluded.updated",
                entries,
            )

    def replace_nodes(self, entries: list[dict]) -> None:
        """Таблица узлов отражает последний сгенерированный конфиг целиком:
        серверы, пропавшие из подписки, в ней не остаются."""
        self._ensure_hot_indexes()
        with self.conn:
            self.conn.execute("DELETE FROM nodes")
            self.conn.executemany(
                "INSERT INTO nodes (fingerprint, tag, role, name, source, address, port, updated) "
                "VALUES (:fingerprint, :tag, :role, :name, :source, :address, :port, :updated)",
                entries,
            )

    def all_nodes(self) -> list[dict]:
        rows = self.conn.execute("SELECT * FROM nodes ORDER BY role, tag").fetchall()
        return [dict(row) for row in rows]

    def add_event(self, kind: str, detail: str) -> None:
        self._ensure_hot_indexes()
        with self.conn:
            self._insert_event(kind, detail)

    def _insert_event(self, kind: str, detail: str) -> None:
        self.conn.execute(
            "INSERT INTO events (ts, kind, detail) VALUES (?, ?, ?)",
            (time.time(), kind, detail),
        )

    def recent_events(self, limit: int = 20) -> list[dict]:
        rows = self.conn.execute(
            "SELECT ts, kind, detail FROM events ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]

    def last_event_time(self, kind: str) -> float | None:
        row = self.conn.execute(
            "SELECT ts FROM events WHERE kind = ? ORDER BY id DESC LIMIT 1", (kind,)
        ).fetchone()
        return float(row["ts"]) if row else None

    def record_scan_body(
        self, tag: str, size: int, origin: str, pattern: str | None, ts: float,
        purpose: str = "scan",
    ) -> None:
        """Одна завершившаяся попытка, включая неполное тело. Диагностика демона многопоточна.
        purpose — scan (скан сервера), speed (замер скорости), e2e (сквозная проверка через
        основной). Байты — полезное тело после TLS, не трафик WAN."""
        if self._read_only:
            return
        charge = None
        try:
            with closing(sqlite3.connect(self.path, timeout=SCAN_BODY_TIMEOUT)) as db, db:
                db.execute("BEGIN IMMEDIATE")
                charge = _scan_charge(db, tag, size, pattern)
                db.execute("DELETE FROM scan_bodies WHERE ts <= ?", (ts - SCAN_BODY_WINDOW,))
                _insert_scan_body(db, _ScanBody(ts, origin, size, *charge, purpose))
        except sqlite3.Error as error:
            if not _sqlite_busy(error):
                LOG.warning("Не удалось записать расход скана в журнал: %s", error)
                return
            if charge is None:
                # Под блокировкой записи предыдущая подтверждённая квота ещё читается.
                try:
                    uri = f"{self.path.resolve().as_uri()}?mode=ro"
                    with closing(sqlite3.connect(uri, uri=True, timeout=0)) as reader:
                        reader.execute("BEGIN")
                        charge = _scan_charge(reader, tag, size, pattern)
                except sqlite3.Error:
                    charge = None
            item = _ScanBody(ts, origin, size, *(charge or (None, None)), purpose)
            try:
                self._scan_pending.mkdir(mode=0o700, exist_ok=True)
                atomic_write_json(self._scan_pending / f"{uuid4().hex}.json", item,
                                  mode=0o600, strict_sync=True)
                sync_directory(self._scan_pending.parent)
            except OSError as write_error:
                LOG.warning("Не удалось отложить запись расхода скана: %s", write_error)

    def _replay_scan_bodies(self, now: float) -> None:
        pending: list[tuple[Path, _ScanBody]] = []
        try:
            with os.scandir(self._scan_pending) as entries:
                for entry in entries:
                    if not re.fullmatch(r"[a-f0-9]{32}\.json", entry.name):
                        continue
                    path = Path(entry.path)
                    try:
                        item = _ScanBody(*json.loads(path.read_text(encoding="utf-8")))
                        if not _valid_pending_scan(item):
                            raise ValueError("недопустимые поля")
                    except FileNotFoundError:
                        continue  # Другой процесс уже перенёс запись.
                    except (OSError, ValueError, TypeError, OverflowError) as error:
                        LOG.warning("Не удалось прочитать отложенный расход скана %s: %s",
                                    path.name, error)
                        continue
                    pending.append((path, item))
                    if len(pending) >= SCAN_BODY_REPLAY_BATCH:
                        break
        except FileNotFoundError:
            return
        except OSError as error:
            LOG.warning("Не удалось прочитать каталог отложенного расхода сканов: %s", error)
            return
        if not pending:
            return

        cutoff = now - SCAN_BODY_WINDOW
        try:
            with closing(sqlite3.connect(self.path, timeout=SCAN_BODY_TIMEOUT)) as db, db:
                db.execute("BEGIN IMMEDIATE")
                # Квитанция и запись расхода фиксируются вместе. Старые клиенты
                # продолжат читать scan_bodies, таблица квитанций для них необязательна.
                db.execute("CREATE TABLE IF NOT EXISTS scan_body_receipts "
                           "(id TEXT PRIMARY KEY, ts REAL NOT NULL)")
                db.execute("DELETE FROM scan_body_receipts WHERE ts <= ?", (cutoff,))
                db.execute("DELETE FROM scan_bodies WHERE ts <= ?", (cutoff,))
                for path, item in pending:
                    if item.ts > cutoff and db.execute(
                        "INSERT INTO scan_body_receipts (id, ts) VALUES (?, ?) "
                        "ON CONFLICT(id) DO NOTHING", (path.stem, item.ts),
                    ).rowcount:
                        _insert_scan_body(db, item)
        except sqlite3.Error as error:
            if not _sqlite_busy(error):
                LOG.warning("Не удалось перенести отложенный расход сканов: %s", error)
            return

        for path, _item in pending:
            try:
                path.unlink(missing_ok=True)
            except OSError as error:
                LOG.warning("Не удалось убрать перенесённую запись скана %s: %s", path.name, error)

    def scan_bodies_24h(self, now: float) -> dict:
        if not self._read_only and not self.conn.in_transaction:
            self._replay_scan_bodies(now)
        purpose_expr = "COALESCE(purpose, 'scan')"
        if self._read_only and self._schema_version() == 0:
            columns = {
                row[1].lower() for row in self.conn.execute("PRAGMA table_info(scan_bodies)")
            }
            if "purpose" not in columns:
                purpose_expr = "'scan'"
        rows = self.conn.execute(
            f"SELECT source, {purpose_expr}, SUM(bytes), SUM(quota_bytes), COUNT(*) "
            "FROM scan_bodies WHERE ts > ? AND ts <= ? GROUP BY 1, 2",
            (now - SCAN_BODY_WINDOW, now),
        ).fetchall()
        quotas, purposes = {}, {}
        total, attempts = 0, 0
        for source, purpose, size, charged, count in rows:
            total += size
            attempts += count
            if source and charged is not None:
                quotas[source] = quotas.get(source, 0) + charged
            counters = purposes.setdefault(purpose, {"bytes": 0, "attempts": 0})
            counters["bytes"] += size
            counters["attempts"] += count
        return {"as_of": now, "bytes": total, "attempts": attempts,
                "quota_bytes": quotas, "by_purpose": purposes}

    def save_scan(
        self,
        probe_tag: str,
        verdict: str,
        bytes_read: int,
        seconds: float,
        error: str = "",
        ts: float | None = None,
    ) -> None:
        """Результат скана. Ключ — probe-тег: он не меняется, когда узел переходит
        из запасных в участники и обратно."""
        self.conn.execute(
            "INSERT INTO scans (probe_tag, verdict, bytes, seconds, error, ts) "
            "VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(probe_tag) DO UPDATE SET "
            "verdict=excluded.verdict, bytes=excluded.bytes, seconds=excluded.seconds, "
            "error=excluded.error, ts=excluded.ts",
            (probe_tag, verdict, bytes_read, seconds, error, time.time() if ts is None else ts),
        )
        self.conn.commit()
        self.scan_revision += 1

    def scans(self) -> dict[str, dict]:
        rows = self.conn.execute("SELECT * FROM scans").fetchall()
        return {row["probe_tag"]: dict(row) for row in rows}

    def add_usage(self, day: str, rows: list[tuple[str, str, int, int, int]]) -> None:
        """Прибавить расход к уже записанному за один день."""
        self.add_usage_batch((day, *row) for row in rows)

    def add_usage_batch(self, rows: Iterable[tuple[str, str, str, int, int, int]]) -> None:
        """Прибавить расход за все дни пачки в одной транзакции."""
        with self.conn:
            self.conn.executemany(
                "INSERT INTO usage (day, kind, key, up, down, billed) VALUES (?, ?, ?, ?, ?, ?) "
                "ON CONFLICT(day, kind, key) DO UPDATE SET up = up + excluded.up, "
                "down = down + excluded.down, billed = billed + excluded.billed",
                rows,
            )

    def _usage_groups(
        self, day: str, through: str | None, keys: tuple[str, ...], counters: tuple[str, ...],
    ) -> list[dict]:
        period, bounds = "day >= ?", (day,)
        if through is not None:
            period += " AND day <= ?"
            bounds += (through,)
        group_columns = ", ".join(keys)
        valid = {
            name: f"CASE WHEN {name} BETWEEN 0 AND {MAX_USAGE_COUNTER} THEN {name} END"
            for name in counters
        }
        totals = ", ".join(f"SUM({expr}) AS {name}" for name, expr in valid.items())
        try:
            rows = self.conn.execute(
                f"SELECT {group_columns}, {totals} FROM usage WHERE {period} "
                f"GROUP BY {group_columns}", bounds,
            ).fetchall()
        except sqlite3.OperationalError as exc:
            if str(exc) != "integer overflow":
                raise
        else:
            return [dict(row) for row in rows]

        # Целые суммы за период могут быть больше диапазона одного счётчика SQLite.
        fields = ", ".join(f"{expr} AS {name}" for name, expr in valid.items())
        rows = self.conn.execute(
            f"SELECT {group_columns}, {fields} FROM usage WHERE {period} "
            f"ORDER BY {group_columns}", bounds,
        )
        result = []
        for key_values, readings in groupby(rows, key=itemgetter(*keys)):
            summed: dict[str, int | float | None] = dict.fromkeys(counters)
            for row in readings:
                for name in counters:
                    value = row[name]
                    if value is not None:
                        summed[name] = (summed[name] or 0) + value
            result.append({**dict(zip(keys, key_values, strict=True)), **summed})
        return result

    def usage_since(self, day: str, *, through: str | None = None) -> list[dict]:
        """Суммы расхода с дня day, при указанном through — до него включительно."""
        return self._usage_groups(day, through, ("kind", "key"), ("up", "down", "billed"))

    def usage_snapshot(
        self, day: str, label_key: str, *, through: str | None = None,
    ) -> tuple[list[dict], str | None, str | None]:
        """Прочитать расход, подписи и квоты из одного снимка базы."""
        with self.read_transaction():
            tables = self.legacy_tables()
            rows = []
            if tables is None or "usage" in tables:
                rows = self.usage_since(day, through=through)
            if tables is not None and "meta" not in tables:
                return rows, None, None
            return rows, self.get_meta(label_key), self.get_meta("quota")

    def usage_by_day(self, day: str, *, through: str | None = None) -> list[dict]:
        """Суммы расхода по дню и виду в указанных календарных границах включительно."""
        return self._usage_groups(day, through, ("day", "kind"), ("up", "down"))

    def prune_usage(self, before: str) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM usage WHERE day < ?", (before,))

    def prune_scans(self, keep: set[str]) -> None:
        """Убирает сканы узлов, которых больше нет в конфиге."""
        # Для очистки нужны только ключи. Полная выборка повторила бы чтение watchdog.
        with self.conn:
            if keep:
                tags = self.conn.execute("SELECT probe_tag FROM scans")
                stale = [(row[0],) for row in tags if row[0] not in keep]
                if not stale:
                    return
                deleted = self.conn.executemany("DELETE FROM scans WHERE probe_tag = ?", stale)
            else:
                deleted = self.conn.execute("DELETE FROM scans")
        if deleted.rowcount:
            self.scan_revision += 1

    def dump_state(self) -> str:
        return json.dumps(
            {"meta": {r["key"]: r["value"] for r in self.conn.execute("SELECT * FROM meta")},
             "nodes": self.all_nodes(),
             "events": self.recent_events(10)},
            ensure_ascii=False,
            indent=2,
        )


@dataclass
class CachedSubscription:
    body: bytes
    userinfo: dict[str, int] = field(default_factory=dict)
    saved_at: float = 0.0


EXPIRED_REASON = "срок подписки истёк, сохранённый набор не используется"


def subscription_expired(userinfo: object, now: float) -> bool:
    """Срок подписки (expire заголовка subscription-userinfo) прошёл; 0 или нет поля — срока нет."""
    expire = userinfo.get("expire", 0) if isinstance(userinfo, dict) else 0
    return isinstance(expire, (int, float)) and 0 < expire <= now


# Сколько хранится адрес домена подписки (HostCache): неделю — дольше владелец подписки мог
# переехать, а сертификат прежнего адреса уже никто не продлевает.
HOST_CACHE_TTL = 7 * 86400.0
HOST_CACHE_FILE = "dns-cache.json"
HOST_CACHE_MAX = 4  # адресов на имя: последние удачные
# Подписка пришла через Xray (прямого запроса не было): прямой адрес её сервера проверяется не
# чаще раза в сутки (engine._check_direct), неудачная проверка повторяется через 6 часов.
HOST_CHECK_EVERY = 86400.0
HOST_CHECK_RETRY = 6 * 3600.0
SERVER_HOST_CACHE_TTL = 24 * 3600.0
SERVER_HOST_CACHE_FILE = "vpn-server-dns.json"


@contextmanager
def _cache_lock(path: Path) -> Iterator[None]:
    # Файл данных заменяется при записи. Блокировка должна пережить замену.
    try:
        with file_lock(path.with_suffix(".lock"), timeout=2, poll=0.02, mode=0o600):
            yield
    except LockTimeout as exc:
        raise OSError(str(exc)) from exc


class HostCache:
    """Адреса доменов подписок, с которыми запрос уже удался: `cache/dns-cache.json`.

    Запись подтверждает TLS по имени хоста. Адрес берётся из HTTPS-запроса, вернувшего
    пригодную подписку, включая CONNECT с явным IP, либо из отдельного прямого рукопожатия
    (fetch.check_direct). Служебные адреса (fetch.is_bogon) не записываются. При отказе
    шифрованных резолверов сохранённый адрес позволяет снова проверить сертификат и
    запросить подписку."""

    def __init__(self, directory: Path, *, clock=time.time) -> None:
        self.path = directory / HOST_CACHE_FILE
        self.clock = clock

    def _load(self) -> dict[str, dict]:
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        if not isinstance(loaded, dict):
            return {}
        return {
            str(host): entry for host, entry in loaded.items()
            if isinstance(entry, dict) and isinstance(entry.get("ips"), list)
        }

    @staticmethod
    def _fresh_ips(entry: dict, now: float) -> list[str]:
        """Адреса записи, каждый из которых сам подтверждался не раньше HOST_CACHE_TTL назад
        (seen — время по адресу; у записи прежней версии его нет — время всей записи). Раньше
        удачный запрос по новому адресу продлевал срок и старым, не проверенным месяцами
        (пятый аудит, D2)."""
        stamp = entry.get("ts")
        seen = entry.get("seen") if isinstance(entry.get("seen"), dict) else {}
        result = []
        for ip in entry.get("ips", []):
            if not isinstance(ip, str):
                continue
            when = seen.get(ip, stamp)
            if isinstance(when, (int, float)) and now - when <= HOST_CACHE_TTL:
                result.append(ip)
        return result

    def addresses(self) -> dict[str, list[str]]:
        """Имя → адреса, подтверждённые не раньше HOST_CACHE_TTL назад (новые первыми)."""
        now = self.clock()
        result: dict[str, list[str]] = {}
        for host, entry in self._load().items():
            ips = self._fresh_ips(entry, now)
            if ips:
                result[host] = ips
        return result

    def age(self, host: str) -> float | None:
        """Сколько секунд назад адрес host последний раз подтвердился; None — записи нет."""
        stamp = (self._load().get(host) or {}).get("ts")
        if not isinstance(stamp, (int, float)):
            return None
        return max(0.0, self.clock() - stamp)

    def remember(self, host: str, address: str) -> bool:
        """Адрес, с которым запрос к host только что удался. True — адреса в записи не было
        (новое имя, новый адрес или запись устарела): об этом стоит строка в журнале."""
        from .fetch import is_bogon

        if not host or not address or is_bogon(address):
            return False
        with _cache_lock(self.path):
            return self._remember(host, address)

    def _remember(self, host: str, address: str) -> bool:
        entries = self._load()
        now = self.clock()
        before = entries.get(host) or {}
        alive = self._fresh_ips(before, now)
        new = address not in alive
        old_seen = before.get("seen") if isinstance(before.get("seen"), dict) else {}
        known = [ip for ip in alive if ip != address]
        ips = [address, *known][:HOST_CACHE_MAX]
        seen = {ip: old_seen.get(ip, before.get("ts")) for ip in known}
        seen[address] = now
        entries[host] = {"ips": ips, "ts": now, "seen": {ip: seen[ip] for ip in ips}}
        fresh: dict[str, dict] = {}
        for name, entry in entries.items():
            kept = self._fresh_ips(entry, now)
            if kept:
                times = entry.get("seen") if isinstance(entry.get("seen"), dict) else {}
                fresh[name] = {"ips": kept, "ts": entry.get("ts"),
                               "seen": {ip: times.get(ip, entry.get("ts")) for ip in kept}}
        atomic_write_json(self.path, fresh, mode=0o600)
        return new


@dataclass(frozen=True)
class ServerHostAnswer:
    """Время получения в шкале источника. Повторное чтение срок не продлевает."""

    observed_at: float
    ips: tuple[str, ...]

    def fresh(self, now: float, ttl: float = SERVER_HOST_CACHE_TTL) -> bool:
        return now - ttl < self.observed_at <= now


class ServerHostCache:
    """Положительные ответы DNS через VPN для адресов серверов текущей сборки."""

    def __init__(self, directory: Path, *, clock=None) -> None:
        self.path = directory / SERVER_HOST_CACHE_FILE
        self.clock = time.time if clock is None else clock

    @staticmethod
    def _public(ips: object) -> list[str]:
        from .fetch import is_bogon

        if not isinstance(ips, list):
            return []
        return list(dict.fromkeys(ip for ip in ips if isinstance(ip, str)
                                  and not is_bogon(ip)))[:HOST_CACHE_MAX]

    def records(self) -> dict[str, ServerHostAnswer]:
        now = self.clock()
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError):
            return {}
        if not isinstance(loaded, dict):
            return {}
        fresh = {}
        for host, entry in loaded.items():
            if not isinstance(entry, dict):
                continue
            stamp = entry.get("ts")
            ips = self._public(entry.get("ips"))
            if type(stamp) not in (int, float) or not ips:
                continue
            answer = ServerHostAnswer(stamp, tuple(ips))
            if answer.fresh(now):
                fresh[host] = answer
        return fresh

    def addresses(self) -> dict[str, list[str]]:
        return {host: list(record.ips) for host, record in self.records().items()}

    def remember(self, host: str, ips: list[str], *, observed_at: float | None = None) -> None:
        public = self._public(ips)
        if not public:
            return
        answer = ServerHostAnswer(
            self.clock() if observed_at is None else observed_at, tuple(public),
        )
        with _cache_lock(self.path):
            self._remember(host, answer)

    def _remember(self, host: str, answer: ServerHostAnswer) -> None:
        if not answer.fresh(self.clock()):
            return
        entries = self.records()
        if host in entries and entries[host].observed_at > answer.observed_at:
            return
        entries[host] = answer
        payload = {name: {"ts": record.observed_at, "ips": list(record.ips)}
                   for name, record in entries.items()}
        atomic_write_json(self.path, payload, mode=0o600)


class SubscriptionCache:
    """Последняя удачная версия каждой подписки в /var/lib/xgw/cache.

    Тело содержит ссылки с секретами, поэтому файлы — 0600. Сохраняется только
    ответ, из которого удалось разобрать серверы: пустой или битый кэш не затирает.
    """

    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def _stem(self, name: str) -> str:
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("._") or "sub"
        digest = hashlib.sha256(name.encode("utf-8")).hexdigest()[:8]
        return f"{safe[:40]}-{digest}"

    def save(self, name: str, body: bytes, userinfo: dict[str, int] | None = None) -> None:
        stem = self._stem(name)
        data = self.directory / f"{stem}.body"
        with _cache_lock(data):
            try:
                previous = data.read_bytes()
            except FileNotFoundError:
                previous = None
            atomic_write_bytes(data, body, mode=0o600)
            try:
                atomic_write_json(
                    self.directory / f"{stem}.json",
                    {"name": name, "saved_at": time.time(), "userinfo": userinfo or {}},
                    mode=0o600,
                )
            except OSError:
                if previous is None:
                    data.unlink(missing_ok=True)
                else:
                    atomic_write_bytes(data, previous, mode=0o600)
                raise

    def saved_at(self, name: str) -> float:
        """Панель читает только атомарно заменяемый JSON, без создания файлов при GET."""
        try:
            loaded = json.loads(
                (self.directory / f"{self._stem(name)}.json").read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError):
            return 0.0
        value = loaded.get("saved_at") if isinstance(loaded, dict) else None
        return float(value) if isinstance(value, (int, float)) else 0.0

    def forget(self, name: str) -> None:
        """Убирает кэш удалённой подписки: в теле — ссылки с ключами."""
        stem = self._stem(name)
        data = self.directory / f"{stem}.body"
        with _cache_lock(data):
            data.unlink(missing_ok=True)
            (self.directory / f"{stem}.json").unlink(missing_ok=True)

    def load(self, name: str) -> CachedSubscription | None:
        stem = self._stem(name)
        data = self.directory / f"{stem}.body"
        if not data.exists():
            return None
        try:
            with _cache_lock(data):
                return self._load(stem)
        except OSError:
            return None

    def _load(self, stem: str) -> CachedSubscription:
        body = (self.directory / f"{stem}.body").read_bytes()
        meta: dict = {}
        try:
            loaded = json.loads((self.directory / f"{stem}.json").read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                meta = loaded
        except (OSError, json.JSONDecodeError):
            pass
        userinfo = meta.get("userinfo")
        saved_at = meta.get("saved_at")
        return CachedSubscription(
            body=body,
            userinfo=userinfo if isinstance(userinfo, dict) else {},
            saved_at=float(saved_at) if isinstance(saved_at, (int, float)) else 0.0,
        )
