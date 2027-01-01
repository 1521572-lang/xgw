"""Exercise the authenticated panel GET and its SQLite readers in an offline VM."""

from __future__ import annotations

import argparse
import http.client
import json
import os
import secrets
import shutil
import sqlite3
import tempfile
import threading
import time
from collections import Counter
from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

from docs.helpers.panel_sqlite_profile import (
    IDLE_READERS,
    WARMUP,
    ReusedReaders,
    Sample,
    check_environment,
    latency,
    measure_http,
)
from docs.helpers.state_db_live_audit import MAX_SNAPSHOT_BYTES, export_snapshot, inspect_snapshot
from xgw import engine, pin, zapret2
from xgw.paths import Paths, atomic_write_json
from xgw.store import Store, _sqlite_busy
from xgw.watch.panel import COOKIE, EVENTS, Panel, _STATE_META_READ
from xgw.watch.status_snapshot import write_status

SERVERS = 128
HISTORY = 3200
READERS = ("combined", "reused")


def mark_database(db: Path, version: int) -> int:
    day = int(time.time() // zapret2.PROBE_DAY_SECONDS)
    with closing(Store(db)) as store:
        store.set_meta(pin.META, json.dumps({"tag": f"proxy-test-{version}"}))
        budget = json.dumps({"day": day, "bytes": 128 * version})
        store.set_meta_with_event(zapret2.BUDGET, budget, "fixture", f"version-{version}")
    return day


def prepare_seed(db: Path, snapshot: Path | None) -> int:
    from xgw import netcheck

    if db.exists() or db.is_symlink():
        raise ValueError("fixture path already exists")
    if snapshot is not None:
        if (not snapshot.is_file() or snapshot.is_symlink()
                or not (os.statvfs(snapshot).f_flag & os.ST_RDONLY)
                or any(Path(str(snapshot) + ext).exists() for ext in ("-wal", "-shm", "-journal"))
                or snapshot.stat().st_size > MAX_SNAPSHOT_BYTES):
            raise ValueError("expected a portable snapshot on a read-only disk")
        shutil.copyfile(snapshot, db)
        inspect_snapshot(db)
        with closing(sqlite3.connect(db)) as conn:
            if conn.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                raise ValueError("use a portable DELETE backup")
    # Only the size and layout of an optional copy matter. Keep user events,
    # diagnostics and metadata out of the measured response.
    with closing(Store(db)) as store:
        store.set_meta(netcheck.META, json.dumps({"took": 0.125}))
        count = HISTORY if snapshot is None else EVENTS
        with store.conn:
            store.conn.executemany(
                "INSERT INTO events (ts, kind, detail) VALUES (?, ?, ?)",
                ((time.time(), "fixture", f"sample-{i}") for i in range(count)),
            )
    day = mark_database(db, 1)
    inspect_snapshot(db)
    return day


def fixture(root: Path, seed: Path, journal: str) -> Paths:
    if journal not in ("delete", "wal"):
        raise ValueError("unknown journal mode")
    paths = Paths(root)
    paths.ensure()
    if paths.db_file.exists() or paths.db_file.is_symlink():
        raise ValueError("fixture path already exists")
    shutil.copyfile(seed, paths.db_file)
    with closing(sqlite3.connect(paths.db_file)) as conn:
        actual = conn.execute(f"PRAGMA journal_mode={journal}").fetchone()[0]
        if actual != journal:
            raise RuntimeError("fixture journal mode mismatch")
    rows = [{"fingerprint": f"{i:016x}", "name": f"Test {i:03d}", "source": "fixture",
             "protocol": "vless"} for i in range(SERVERS)]
    atomic_write_json(engine.inventory_file(paths), {"servers": rows})
    write_status(paths, {"updated": time.time(), "state": "HEALTHY", "daemon": True,
                         "members": [{**rows[i], "tag": f"proxy-test-{i + 1}", "alive": True}
                                     for i in range(5)]})
    return paths


def failed_fields(payload: dict, version: int, day: int) -> tuple[str, ...]:
    """Return only fixed labels. Never retain response values or exception text."""
    if not isinstance(payload, dict):
        return ("payload",)
    failures = []
    try:
        spent = 128 * version if int(payload["now"] // zapret2.PROBE_DAY_SECONDS) == day else 0
    except (KeyError, TypeError, ValueError, OverflowError):
        failures.append("now")
        spent = -1
    selected = payload.get("pin")
    if not isinstance(selected, dict) or selected.get("tag") != f"proxy-test-{version}":
        failures.append("pin")
    card = payload.get("zapret2")
    budget = card.get("probe_budget") if isinstance(card, dict) else None
    if not isinstance(budget, dict) or budget.get("spent_bytes") != spent:
        failures.append("budget")
    events = payload.get("events")
    if payload.get("events_read_failed"):
        failures.append("events_read_failed")
    if (not isinstance(events, list) or len(events) != EVENTS
            or not all(isinstance(e, dict) and e.get("kind") == "fixture" for e in events)
            or events[0].get("detail") != f"version-{version}"):
        failures.append("events")
    check = payload.get("netcheck")
    if isinstance(check, dict) and check.get("read_failed"):
        failures.append("netcheck_read_failed")
    if not isinstance(check, dict) or check.get("took") != 0.125:
        failures.append("netcheck")
    for key, size in (("servers", SERVERS), ("members", 5)):
        if not isinstance(payload.get(key), list) or len(payload[key]) != size:
            failures.append(key)
    if payload.get("state") != "HEALTHY":
        failures.append("state")
    return tuple(failures)


def matches(payload: dict, version: int, day: int) -> bool:
    return not failed_fields(payload, version, day)


@dataclass
class ReadTrace:
    """One HTTP request, including unsuccessful SQL attempts."""

    attempts: int = 0
    meta: str = "missing"
    code: int | None = None
    elapsed_ns: int | None = None
    fields: tuple[str, ...] = ()
    outcome: str = "http_error"

    def finish(self, payload: dict, version: int, day: int) -> None:
        self.fields = failed_fields(payload, version, day)
        if self.attempts != 1:
            self.outcome = "mismatch"
        elif self.meta in ("busy", "sqlite_error"):
            self.outcome = self.meta
        else:
            self.outcome = "ok" if self.meta == "ok" and not self.fields else "mismatch"


def evidence(traces: list[ReadTrace]) -> dict:
    """Aggregate only allowlisted labels, SQLite codes and durations for this phase."""
    counts = Counter(t.meta for t in traces)
    return {
        "requests": len(traces),
        "meta": {k: counts[k] for k in ("ok", "busy", "sqlite_error", "missing", "multiple")},
        "sqlite_codes": dict(Counter(str(t.code) for t in traces if t.code is not None)),
        "incomplete_200": sum(bool(t.fields) for t in traces),
        "fields": dict(Counter(field for t in traces for field in t.fields)),
        "failures": [
            {"request": i, "outcome": t.outcome, "meta": t.meta, "attempts": t.attempts,
             "sqlite_code": t.code, "fields": t.fields,
             "meta_us": None if t.elapsed_ns is None else round(t.elapsed_ns / 1000, 3)}
            for i, t in enumerate(traces, 1) if t.outcome != "ok"
        ],
    }


class StatePanel(Panel):
    """Use the ordinary HTTP handler and state builder. Only the metadata reader varies."""

    def __init__(self, paths: Paths, reader: str, day: int) -> None:
        if reader not in (*READERS, "snapshot"):
            raise ValueError("unknown metadata reader")
        capture = SimpleNamespace(describe=lambda **kw: {"mode": "none", "lan_if": ""})
        token = secrets.token_hex(32)
        super().__init__(paths, paths.config_file, token, port=0, status_reader=dict,
                         which=lambda name: None, capture_factory=lambda *a, **kw: capture,
                         sys_net=paths.root / "sys", desync_jobs=SimpleNamespace(public=dict))
        self.cookie = f"{COOKIE}={self._cookie(token)}"
        self.version = 1
        self.day = day
        self.reader = reader
        self.reused = ReusedReaders(paths.db_file) if reader == "reused" else None
        self.traces: dict[str, ReadTrace] = {}
        self.worker = threading.local()
        self.read_lock = threading.Lock()
        self.read_count = 0

    def handle(self, handler, method: str) -> None:
        # A local client and its HTTP worker run in different threads. Match each
        # request before entering Panel.handle, without modifying the response.
        with self.read_lock:
            self.worker.trace = self.traces.get(handler.headers.get("X-Fixture-Request"))
        try:
            super().handle(handler, method)
        finally:
            self.worker.trace = None

    def _state_snapshot(self):
        if self.reader == "snapshot":
            return super()._state_snapshot()
        # R2 controls intentionally keep the old gap between the two readers.
        return (*self._netcheck.snapshot(EVENTS), self._db(*_STATE_META_READ))

    def _read_state_meta(self, conn):
        if self.reader != "snapshot" or not conn.in_transaction:
            raise RuntimeError("metadata outside the dashboard transaction")
        with self._trace_read():
            return super()._read_state_meta(conn)

    def _db_once(self, query, args):
        if self.reader == "snapshot" or (query, args) != _STATE_META_READ:
            raise RuntimeError("unexpected panel metadata query")
        with self._trace_read():
            if self.reused is None:
                return super()._db_once(query, args)
            with self.reused.connection() as conn, closing(conn.execute(query, args)) as cur:
                return cur.fetchall()

    @contextmanager
    def _trace_read(self):
        trace = getattr(self.worker, "trace", None)
        with self.read_lock:
            self.read_count += 1
        if trace is not None:
            trace.attempts += 1
        started = time.perf_counter_ns()
        try:
            yield
        except sqlite3.Error as exc:
            if trace is not None:
                trace.meta = "busy" if _sqlite_busy(exc) else "sqlite_error"
                code = getattr(exc, "sqlite_errorcode", None)
                trace.code = code if type(code) is int else None
            raise
        else:
            if trace is not None:
                trace.meta = "ok"
        finally:
            if trace is not None:
                trace.elapsed_ns = time.perf_counter_ns() - started
                if trace.attempts > 1:
                    trace.meta = "multiple"

    def stop(self) -> None:
        try:
            super().stop()
        finally:
            if self.reused is not None:
                self.reused.close()

    def get_state(self, cookie: str, request_id: str = "") -> tuple[int, bytes]:
        headers = {"Cookie": cookie} if cookie else {}
        if request_id:
            headers["X-Fixture-Request"] = request_id
        with closing(http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)) as client:
            client.request("GET", "/api/state", headers=headers)
            with client.getresponse() as response:
                data = response.read()
                if (response.version != 10 or not response.will_close
                        or len(data) != int(response.headers["Content-Length"])
                        or response.getheader("Cache-Control") != "no-store"
                        or (response.status == 200
                            and response.headers.get_content_type() != "application/json")):
                    raise ValueError("invalid state response")
                return response.status, data

    def sample(self) -> Sample:
        trace = ReadTrace()
        with self.read_lock:
            request_id = str(len(self.traces) + 1)
            self.traces[request_id] = trace
        started = time.perf_counter_ns()
        try:
            status, data = self.get_state(self.cookie, request_id)
            elapsed = time.perf_counter_ns() - started
            if status == 200:
                trace.finish(json.loads(data), self.version, self.day)
                return Sample(trace.outcome, elapsed, trace.elapsed_ns)
        except (OSError, http.client.HTTPException, TypeError, ValueError):
            pass
        return Sample("http_error", time.perf_counter_ns() - started, None)


def restore_probe(paths: Paths, journal: str, day: int, *, reader: str = "reused") -> bool:
    """Back up a warm fixture, commit a change, close every handle and restore."""
    db = paths.db_file
    backup = db.with_name("restore.db")
    before = len(os.listdir("/proc/self/fd"))
    panel = StatePanel(paths, reader, day)
    try:
        panel.start()
        denied = panel.get_state("")[0] == 401 and not panel.read_count
        initial = panel.sample().outcome == "ok"
        with backup.open("xb") as stream:
            export_snapshot(db, stream)
        panel.day = mark_database(db, 2)
        panel.version = 2
        fresh = panel.sample().outcome == "ok" and panel.read_count == 2
        if panel.reused is not None:
            fresh = fresh and panel.reused.stats()["hits"] == 1
    finally:
        panel.stop()
    closed = len(os.listdir("/proc/self/fd")) == before
    if panel.reused is not None:
        stats = panel.reused.stats()
        closed = closed and stats["idle"] == stats["leased"] == 0
    if not closed:
        raise RuntimeError("fixture handles still open")
    # The last read-only WAL connection need not remove sidecars. Let SQLite
    # checkpoint the disposable copy and release the journal before replacement.
    with closing(sqlite3.connect(db)) as conn:
        if conn.execute("PRAGMA journal_mode=delete").fetchone()[0] != "delete":
            raise RuntimeError("cannot close fixture journal")
    if any(Path(str(db) + ext).exists() for ext in ("-wal", "-shm", "-journal")):
        raise RuntimeError("refusing to replace a fixture with open handles or sidecars")
    inspect_snapshot(backup)
    backup.replace(db)
    inspect_snapshot(db)
    with closing(sqlite3.connect(db)) as conn:
        portable = conn.execute("PRAGMA journal_mode").fetchone()[0] == "delete"
    restored = StatePanel(paths, reader, day)
    try:
        restored.start()
        recovered = restored.sample().outcome == "ok"
    finally:
        restored.stop()
    checks = {"denied": denied, "initial": initial, "fresh": fresh, "closed": closed,
              "portable": portable, "restored": recovered,
              "cleanup": len(os.listdir("/proc/self/fd")) == before}
    print("STATE_RESTORE " + json.dumps({"journal": journal, **checks}), flush=True)
    return all(checks.values())


def measure_state(paths: Paths, day: int, *, reader: str, requests: int, workers: int,
                  write: bool) -> dict:
    panel = StatePanel(paths, reader, day)
    row, _ = measure_http(panel, reader=reader, requests=requests, workers=workers, write=write)
    # For snapshot, meta_latency covers just the query. HTTP also includes opening the store.
    traces = list(panel.traces.values())
    measured = traces[WARMUP:]
    reads = [t.elapsed_ns for t in measured if t.meta == "ok" and t.elapsed_ns is not None]
    warmup = evidence(traces[:WARMUP])
    timed = evidence(measured)
    # Keep the original aggregate error counts, including the four warmups.
    row.update(meta_reads=len(reads), meta_latency=latency(reads),
               meta_busy=sum(t.meta == "busy" for t in traces),
               meta_errors=sum(t.meta == "sqlite_error" for t in traces),
               warmup_evidence=warmup, evidence=timed)
    stats = row.get("reuse_stats")
    row["ok"] = (row["outcomes"]["ok"] == requests and not row["warmup_failures"]
                 and not warmup["failures"] and not timed["failures"]
                 and panel.read_count == WARMUP + requests and len(reads) == requests
                 and not row["fd_delta_after_stop"] and not row["writer_busy"]
                 and (not write or row["writer_commits"] > 1)
                 and (reader != "reused" or (
                     stats["idle"] == stats["leased"] == 0 and stats["idle_peak"] <= IDLE_READERS
                     and stats["opened"] + stats["hits"] == WARMUP + requests
                     and stats["hits"] > WARMUP - 1)))
    return row


class LockedStatePanel(StatePanel):
    """Lock only the metadata stage of a serial control request on a DELETE fixture."""

    block_meta = False

    def _db_once(self, query, args):
        if not self.block_meta:
            return super()._db_once(query, args)
        # The independent events transaction has already ended. Keep the lock
        # until the real reader returns or times out, without timing a sleep.
        with closing(sqlite3.connect(self.paths.db_file, timeout=2)) as writer:
            writer.execute("BEGIN EXCLUSIVE")
            try:
                return super()._db_once(query, args)
            finally:
                writer.rollback()


def state_lock_probe(paths: Paths, reader: str, day: int) -> bool:
    before = len(os.listdir("/proc/self/fd"))
    panel = LockedStatePanel(paths, reader, day)
    try:
        panel.start()
        initial = panel.sample()
        panel.block_meta = True
        locked = panel.sample()
        panel.block_meta = False
        recovered = panel.sample()
    finally:
        panel.stop()
    traces = list(panel.traces.values())
    detail = evidence(traces)
    blocked = traces[1]
    reopened = True
    stats = None
    if panel.reused is not None:
        stats = panel.reused.stats()
        reopened = (stats["opened"] == 2 and stats["hits"] == 1
                    and stats["idle"] == stats["leased"] == 0)
    ok = (initial.outcome == recovered.outcome == "ok" and locked.outcome == "busy"
          and blocked.fields == ("pin", "budget") and blocked.code is not None
          and (blocked.code & 0xFF) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
          and detail["incomplete_200"] == 1 and panel.read_count == 3 and reopened
          and len(os.listdir("/proc/self/fd")) == before)
    print("STATE_LOCK " + json.dumps({"reader": reader, "ok": ok, "reuse_stats": stats,
                                     **detail}), flush=True)
    return ok


def compare_orders(rows: list[dict]) -> dict:
    """Keep the two orders separate. Negative deltas favour cached reads."""
    expected = [(1, "combined"), (1, "reused"), (2, "reused"), (2, "combined")]
    settings = ("journal", "writer", "source", "workers", "requests")
    if ([(r["batch"], r["reader"]) for r in rows] != expected
            or any(r[k] != rows[0][k] for r in rows for k in settings)
            or any(not r["ok"] for r in rows)):
        return {"result": "invalid"}
    deltas = []
    for fresh, cached in ((rows[0], rows[1]), (rows[3], rows[2])):
        deltas.append({
            key: round(cached["http_ok"][key] - fresh["http_ok"][key], 3)
            for key in ("median_us", "p95_us")
        })
    lower = all(value < 0 for pair in deltas for value in pair.values())
    return {"result": "both_lower" if lower else "inconclusive", "http_delta_us": deltas}


def profile(root: Path, snapshot: Path | None, requests: int, workers: int,
            *, single_snapshot: bool = False) -> bool:
    seed = root / "input.db"
    day = prepare_seed(seed, snapshot)
    passed = True
    for reader in READERS:
        paths = fixture(root / f"lock-{reader}", seed, "delete")
        if not state_lock_probe(paths, reader, day):
            passed = False
    orders = (("snapshot",),) * 4 if single_snapshot else (READERS, READERS[::-1])
    restore_reader = "snapshot" if single_snapshot else "reused"
    for journal in ("delete", "wal"):
        paths = fixture(root / f"restore-{journal}", seed, journal)
        if not restore_probe(paths, journal, day, reader=restore_reader):
            passed = False
        for write in (False, True):
            rows = []
            for batch, readers in enumerate(orders, 1):
                for reader in readers:
                    with tempfile.TemporaryDirectory(dir=root) as work:
                        paths = fixture(Path(work), seed, journal)
                        row = measure_state(paths, day, reader=reader, requests=requests,
                                            workers=workers, write=write)
                        inspect_snapshot(paths.db_file)
                    row.update(journal=journal, batch=batch,
                               source="snapshot" if snapshot else "synthetic")
                    print("STATE_PROFILE " + json.dumps(row), flush=True)
                    rows.append(row)
            if single_snapshot:
                if not all(row["ok"] for row in rows):
                    passed = False
                continue
            comparison = compare_orders(rows)
            comparison.update(journal=journal, writer=write)
            print("STATE_COMPARE " + json.dumps(comparison), flush=True)
            if comparison["result"] == "invalid":
                passed = False
    return passed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--synthetic", action="store_true")
    source.add_argument("--snapshot", type=Path)
    parser.add_argument("--requests", type=int, default=128)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--single-snapshot", action="store_true",
                        help="exercise the production reader in four batches per setting")
    args = parser.parse_args()
    check_environment(parser, args, reuse=True)
    with tempfile.TemporaryDirectory(prefix="xgw-panel-state-") as work:
        passed = profile(Path(work), args.snapshot, args.requests, args.workers,
                         single_snapshot=args.single_snapshot)
    print("CLEANUP=PASS", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
