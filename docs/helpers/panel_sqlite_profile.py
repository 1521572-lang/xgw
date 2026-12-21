"""Profile read-only SQLite access through the panel's HTTP thread lifecycle."""

from __future__ import annotations

import argparse
import http.client
import json
import math
import os
import shutil
import sqlite3
import subprocess
import tempfile
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing, contextmanager, nullcontext
from dataclasses import dataclass
from pathlib import Path
from statistics import median

from docs.helpers.state_db_live_audit import inspect_snapshot
from xgw import pin, zapret2
from xgw.paths import Paths
from xgw.store import Store, _sqlite_busy
from xgw.watch.panel import PANEL_CONNECTIONS, Panel, _STATE_META_READ

QUERIES = (
    ("SELECT value FROM meta WHERE key = ?", (pin.META,)),
    ("SELECT (SELECT value FROM meta WHERE key = ?) AS value", (zapret2.BUDGET,)),
)
WRITE_KEY = "_xgw_panel_profile"
STATUS = {"ok": 200, "busy": 503, "sqlite_error": 500, "mismatch": 500}
IDLE_READERS = 4
WARMUP = 4


@dataclass(frozen=True)
class Sample:
    outcome: str
    http_ns: int
    sqlite_ns: int | None


def select(read) -> tuple:
    def scalar(sql, args):
        rows = read(sql, args)
        return rows[0][0] if rows else None

    return tuple(scalar(sql, args) for sql, args in QUERIES)


class ReusedReaders:
    """Keep a small idle cache on a private fixture that stays in place during the run."""

    def __init__(self, path: Path) -> None:
        self.uri = f"{path.as_uri()}?mode=ro"
        self._lock = threading.Lock()
        self._idle: list[sqlite3.Connection] = []
        self._closed = False
        self._opened = self._hits = self._leased = self._idle_peak = 0

    @contextmanager
    def connection(self):
        with self._lock:
            if self._closed:
                raise RuntimeError("SQLite fixture readers are closed")
            if self._idle:
                conn = self._idle.pop()
                self._hits += 1
            else:
                conn = sqlite3.connect(self.uri, uri=True, timeout=2, check_same_thread=False)
                conn.row_factory = sqlite3.Row
                self._opened += 1
            self._leased += 1

        reusable = False
        try:
            yield conn
            reusable = not conn.in_transaction
        finally:
            with self._lock:
                self._leased -= 1
                if reusable and not self._closed and len(self._idle) < IDLE_READERS:
                    self._idle.append(conn)
                    self._idle_peak = max(self._idle_peak, len(self._idle))
                else:
                    conn.close()

    def stats(self) -> dict[str, int]:
        with self._lock:
            return {"opened": self._opened, "hits": self._hits, "leased": self._leased,
                    "idle": len(self._idle), "idle_peak": self._idle_peak}

    def close(self) -> None:
        with self._lock:
            self._closed = True
            for conn in self._idle:
                conn.close()
            self._idle.clear()


class ProfilePanel(Panel):
    def __init__(self, paths: Paths, *, reader: str) -> None:
        super().__init__(paths, paths.config_file, None, port=0,
                         status_reader=dict, desync_jobs=object())
        self.reader = reader
        with closing(self._open_db()) as conn:
            self.expected = select(lambda sql, args: conn.execute(sql, args).fetchall())
        self.reused = ReusedReaders(paths.db_file) if reader == "reused" else None

    def sample(self) -> Sample:
        return request(self.port)

    def read_pair(self) -> tuple:
        if self.reused is not None:
            with self.reused.connection() as conn:
                with closing(conn.execute(*_STATE_META_READ)) as cursor:
                    return tuple(cursor.fetchall()[0])
        if self.reader == "combined":
            return tuple(self._db_once(*_STATE_META_READ)[0])
        if self.reader == "per_query":
            return select(self._db_once)
        with closing(self._open_db()) as conn:
            return select(lambda sql, args: conn.execute(sql, args).fetchall())

    def stop(self) -> None:
        try:
            super().stop()
        finally:
            if self.reused is not None:
                self.reused.close()

    def handle(self, handler, method: str) -> None:
        if handler.cut:
            return
        handler.request_read()
        if method != "GET" or handler.path != "/sqlite-profile":
            handler.send_error(404)
            return
        started = time.perf_counter_ns()
        try:
            rows = self.read_pair()
        except sqlite3.Error as exc:
            outcome = "busy" if _sqlite_busy(exc) else "sqlite_error"
        else:
            outcome = "ok" if rows == self.expected else "mismatch"
        elapsed = time.perf_counter_ns() - started
        payload = outcome.encode("ascii")
        handler.send_response(STATUS[outcome])
        handler.send_header("Content-Length", str(len(payload)))
        handler.send_header("X-Fixture-Read-Ns", str(elapsed))
        handler.end_headers()
        handler.wfile.write(payload)


def request(port: int) -> Sample:
    started = time.perf_counter_ns()
    try:
        with closing(http.client.HTTPConnection("127.0.0.1", port, timeout=6)) as client:
            client.request("GET", "/sqlite-profile")
            with client.getresponse() as response:
                outcome = response.read(32).decode("ascii")
                if (STATUS.get(outcome) == response.status and response.version == 10
                        and response.will_close):
                    sqlite_ns = int(response.headers["X-Fixture-Read-Ns"])
                    return Sample(outcome, time.perf_counter_ns() - started, sqlite_ns)
    except (OSError, http.client.HTTPException, TypeError, ValueError):
        pass
    return Sample("http_error", time.perf_counter_ns() - started, None)


def writes(path: Path, stop: threading.Event, ready: threading.Event) -> tuple[list[int], int]:
    timings = []
    busy = 0
    with closing(Store(path)) as store:
        while not stop.is_set():
            started = time.perf_counter_ns()
            try:
                store.set_meta(WRITE_KEY, str(len(timings)))
            except sqlite3.Error as exc:
                if not _sqlite_busy(exc):
                    raise
                busy += 1
            else:
                timings.append(time.perf_counter_ns() - started)
            ready.set()
            stop.wait(0.01)
    return timings, busy


def latency(samples: list[int]) -> dict[str, float] | None:
    if not samples:
        return None
    p95 = sorted(samples)[math.ceil(len(samples) * 0.95) - 1]
    return {"median_us": round(median(samples) / 1000, 3), "p95_us": round(p95 / 1000, 3)}


def lock_probe(paths: Paths, *, reader: str) -> bool:
    panel = ProfilePanel(paths, reader=reader)
    try:
        panel.start()
        if panel.reused is not None and request(panel.port).outcome != "ok":
            print("LOCK_PROBE=FAIL reader=reused warmup=failed", flush=True)
            return False
        with closing(sqlite3.connect(paths.db_file, timeout=2)) as writer:
            writer.execute("BEGIN EXCLUSIVE")
            locked = request(panel.port)
            writer.rollback()
        recovered = request(panel.port)
        passed = locked.outcome == "busy" and recovered.outcome == "ok"
        if panel.reused is not None:
            stats = panel.reused.stats()
            passed = passed and stats["hits"] == 1 and stats["opened"] == 2
        print(f"LOCK_PROBE={'PASS' if passed else 'FAIL'} "
              f"reader={reader} "
              f"locked={locked.outcome} recovered={recovered.outcome}", flush=True)
        return passed
    finally:
        panel.stop()


def reuse_probe(root: Path) -> bool:
    """Check committed reads, exclusive leases and reopening after a closed restore."""
    paths = Paths(root)
    paths.ensure()
    before_fds = len(os.listdir("/proc/self/fd"))
    with closing(Store(paths.db_file)) as store:
        store.set_meta(pin.META, "initial pin")
        store.set_meta(zapret2.BUDGET, "initial budget")

    panel = ProfilePanel(paths, reader="reused")
    readers = panel.reused
    assert readers is not None
    try:
        initial = panel.read_pair() == ("initial pin", "initial budget")
        with closing(sqlite3.connect(paths.db_file, timeout=2)) as writer, writer:
            writer.execute("UPDATE meta SET value = ? WHERE key = ?", ("updated pin", pin.META))
            writer.execute("UPDATE meta SET value = ? WHERE key = ?",
                           ("updated budget", zapret2.BUDGET))
        fresh = (panel.read_pair() == ("updated pin", "updated budget")
                 and readers.stats()["hits"] == 1)
        with ExitStack() as held:
            leased = [held.enter_context(readers.connection()) for _ in range(IDLE_READERS + 2)]
            exclusive = len({id(conn) for conn in leased}) == len(leased)
        bounded = readers.stats()["idle"] == IDLE_READERS
        try:
            with readers.connection() as conn:
                conn.execute("CREATE TABLE should_not_exist (value TEXT)")
        except sqlite3.Error as exc:
            read_only = exc.sqlite_errorcode == sqlite3.SQLITE_READONLY
        else:
            read_only = False
        discarded = readers.stats()["idle"] == IDLE_READERS - 1
    finally:
        panel.stop()
    closed = readers.stats()["idle"] == readers.stats()["leased"] == 0
    closed &= len(os.listdir("/proc/self/fd")) == before_fds

    # All handles to the fixture are closed before replacing its file.
    replacement = paths.db_file.with_name("restored.db")
    with closing(Store(replacement)) as store:
        store.set_meta(pin.META, "restored pin")
        store.set_meta(zapret2.BUDGET, "restored budget")
    replacement.replace(paths.db_file)
    panel = ProfilePanel(paths, reader="reused")
    try:
        restored = panel.read_pair() == ("restored pin", "restored budget")
    finally:
        panel.stop()
    cleanup = len(os.listdir("/proc/self/fd")) == before_fds
    checks = {"initial": initial, "fresh": fresh, "exclusive": exclusive, "bounded": bounded,
              "read_only": read_only, "discarded": discarded, "closed": closed,
              "restored": restored, "cleanup": cleanup}
    print("REUSE_PROBE " + json.dumps(checks), flush=True)
    return all(checks.values())


def measure_http(panel, *, reader: str, requests: int, workers: int,
                 write: bool) -> tuple[dict, list[Sample]]:
    before_fds = len(os.listdir("/proc/self/fd"))
    stop, ready = threading.Event(), threading.Event()
    writer_timings, writer_busy = [], 0
    try:
        panel.start()
        # Validate the routes and warm filesystem caches before starting the timed workload.
        warmup = Counter(panel.sample().outcome for _ in range(WARMUP))
        writer_pool = ThreadPoolExecutor(max_workers=1) if write else nullcontext()
        with writer_pool as pool:
            writer = pool.submit(writes, panel.paths.db_file, stop, ready) if write else None
            try:
                if writer is not None and not ready.wait(timeout=12):
                    if writer.done():
                        writer.result()
                    raise RuntimeError("SQLite fixture writer did not start writing")
                started = time.perf_counter_ns()
                with ThreadPoolExecutor(max_workers=workers) as clients:
                    submitted = [clients.submit(panel.sample) for _ in range(requests)]
                    samples = [future.result() for future in submitted]
                elapsed = time.perf_counter_ns() - started
            finally:
                stop.set()
                if writer is not None:
                    writer_timings, writer_busy = writer.result(timeout=12)
    finally:
        panel.stop()
    after_fds = len(os.listdir("/proc/self/fd"))
    counts = Counter(sample.outcome for sample in samples)
    successful = [sample for sample in samples if sample.outcome == "ok"]
    result = {
        "requests": requests, "workers": workers, "reader": reader, "writer": write,
        "outcomes": {name: counts[name] for name in (*STATUS, "http_error")},
        "warmup_failures": WARMUP - warmup["ok"],
        "http_version": "1.0", "http_all": latency([sample.http_ns for sample in samples]),
        "http_ok": latency([sample.http_ns for sample in successful]),
        "batch_ms": round(elapsed / 1e6, 3), "writer_commits": len(writer_timings),
        "writer_busy": writer_busy, "writer_latency": latency(writer_timings),
        "fd_delta_after_stop": after_fds - before_fds,
    }
    if panel.reused is not None:
        result["reuse_stats"] = panel.reused.stats()
    return result, samples


def measure(paths: Paths, *, reader: str, requests: int, workers: int, write: bool) -> dict:
    panel = ProfilePanel(paths, reader=reader)
    result, samples = measure_http(panel, reader=reader, requests=requests, workers=workers,
                                   write=write)
    connections = len(QUERIES) if reader == "per_query" else 1
    result["read_connections_per_request"] = connections if panel.reused is None else None
    result["sql_statements_per_request"] = 1 if reader in ("combined", "reused") else len(QUERIES)
    for outcome in ("ok", "busy"):
        result[f"sqlite_pair_{outcome}"] = latency([
            s.sqlite_ns for s in samples if s.outcome == outcome and s.sqlite_ns is not None
        ])
    return result


def profile(source: Path, root: Path, requests: int, workers: int,
            *, combined: bool, reuse: bool = False) -> bool:
    schema, _tables = inspect_snapshot(source)
    with closing(sqlite3.connect(f"{source.as_uri()}?mode=ro", uri=True, timeout=2)) as conn:
        mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        pages = conn.execute("PRAGMA page_count").fetchone()[0]
    print(f"SNAPSHOT_SCHEMA=PASS version={schema} journal_mode={mode} pages={pages}", flush=True)

    order = ("per_query", "per_request")
    if combined:
        order += ("combined",)
    if reuse:
        order = ("combined", "reused")
    passed = not reuse or reuse_probe(root / "reuse-probe")
    for journal in ("delete", "wal"):
        paths = Paths(root / journal)
        paths.ensure()
        shutil.copyfile(source, paths.db_file)
        with closing(sqlite3.connect(paths.db_file, timeout=2)) as conn:
            observed = conn.execute(f"PRAGMA journal_mode={journal}").fetchone()[0]
            if observed != journal:
                raise RuntimeError(f"fixture journal mode is {observed}, expected {journal}")
        if journal == "delete":
            for reader in order:
                if not lock_probe(paths, reader=reader):
                    passed = False
        for write in (False, True):
            for batch, readers in enumerate((order, order[::-1]), start=1):
                for reader in readers:
                    row = measure(paths, reader=reader, requests=requests, workers=workers, write=write)
                    row.update(journal=journal, batch=batch)
                    print("SQLITE_PROFILE " + json.dumps(row), flush=True)
                    counts = row["outcomes"]
                    unexpected = counts["sqlite_error"] + counts["mismatch"] + counts["http_error"]
                    if unexpected or row["warmup_failures"] or (not write and counts["busy"]):
                        passed = False
                    if reuse and row["fd_delta_after_stop"] != 0:
                        passed = False
                    if reader == "reused":
                        stats = row["reuse_stats"]
                        if stats["leased"] or stats["idle"] or stats["hits"] == 0:
                            passed = False
        inspect_snapshot(paths.db_file)
    return passed


def check_environment(parser, args, *, reuse: bool) -> None:
    if not 16 <= args.requests <= 512 or not 1 <= args.workers <= PANEL_CONNECTIONS // 2:
        parser.error("keep request counts and client concurrency within fixture limits")
    if os.geteuid() == 0:
        parser.error("run as an ordinary account in a disposable VM")
    if reuse and sqlite3.threadsafety == 0:
        parser.error("connection reuse requires a thread-safe SQLite build")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True, timeout=8)
    if {path.name for path in Path("/sys/class/net").iterdir()} != {"lo"}:
        parser.error("start the VM without a network adapter")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--snapshot", type=Path)
    source.add_argument("--synthetic", action="store_true")
    comparison = parser.add_mutually_exclusive_group()
    comparison.add_argument("--combined", action="store_true",
                            help="also measure the dashboard's single statement for both keys")
    comparison.add_argument("--reuse", action="store_true",
                            help="compare the single statement with and without cached connections")
    parser.add_argument("--requests", type=int, default=128)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    check_environment(parser, args, reuse=args.reuse)
    with tempfile.TemporaryDirectory(prefix="xgw-panel-sqlite-") as work:
        root = Path(work)
        isolated_input = root / "input.db"
        if args.synthetic:
            with closing(Store(isolated_input)) as store:
                store.set_meta(pin.META, "{}")
                store.set_meta(zapret2.BUDGET, "{}")
        else:
            if not args.snapshot.is_file():
                parser.error("--snapshot must point to a complete SQLite backup")
            shutil.copyfile(args.snapshot, isolated_input)
        passed = profile(isolated_input, root, args.requests, args.workers,
                         combined=args.combined, reuse=args.reuse)
    print("CLEANUP=PASS", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
