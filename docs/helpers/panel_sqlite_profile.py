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
from contextlib import closing, nullcontext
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


class ProfilePanel(Panel):
    def __init__(self, paths: Paths, *, reader: str) -> None:
        super().__init__(paths, paths.config_file, None, port=0,
                         status_reader=dict, desync_jobs=object())
        self.reader = reader
        with closing(self._open_db()) as conn:
            self.expected = select(lambda sql, args: conn.execute(sql, args).fetchall())

    def read_pair(self) -> tuple:
        if self.reader == "combined":
            return tuple(self._db_once(*_STATE_META_READ)[0])
        if self.reader == "per_query":
            return select(self._db_once)
        with closing(self._open_db()) as conn:
            return select(lambda sql, args: conn.execute(sql, args).fetchall())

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
        with closing(sqlite3.connect(paths.db_file, timeout=2)) as writer:
            writer.execute("BEGIN EXCLUSIVE")
            locked = request(panel.port)
            writer.rollback()
        recovered = request(panel.port)
        passed = locked.outcome == "busy" and recovered.outcome == "ok"
        print(f"LOCK_PROBE={'PASS' if passed else 'FAIL'} "
              f"reader={reader} "
              f"locked={locked.outcome} recovered={recovered.outcome}", flush=True)
        return passed
    finally:
        panel.stop()


def measure(paths: Paths, *, reader: str, requests: int, workers: int, write: bool) -> dict:
    panel = ProfilePanel(paths, reader=reader)
    before_fds = len(os.listdir("/proc/self/fd"))
    stop, ready = threading.Event(), threading.Event()
    writer_timings, writer_busy = [], 0
    panel.start()
    try:
        # Validate the routes and warm filesystem caches before starting the timed workload.
        warmup = Counter(request(panel.port).outcome for _ in range(4))
        writer_pool = ThreadPoolExecutor(max_workers=1) if write else nullcontext()
        with writer_pool as pool:
            writer = pool.submit(writes, paths.db_file, stop, ready) if write else None
            try:
                if writer is not None and not ready.wait(timeout=12):
                    if writer.done():
                        writer.result()
                    raise RuntimeError("SQLite fixture writer did not start writing")
                started = time.perf_counter_ns()
                with ThreadPoolExecutor(max_workers=workers) as clients:
                    submitted = [clients.submit(request, panel.port) for _ in range(requests)]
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
    return {"requests": requests, "workers": workers,
            "reader": reader, "writer": write,
            "read_connections_per_request": len(QUERIES) if reader == "per_query" else 1,
            "sql_statements_per_request": 1 if reader == "combined" else len(QUERIES),
            "outcomes": {name: counts[name] for name in (*STATUS, "http_error")},
            "warmup_failures": 4 - warmup["ok"],
            "http_version": "1.0", "http_all": latency([sample.http_ns for sample in samples]),
            "http_ok": latency([sample.http_ns for sample in successful]),
            "sqlite_pair_ok": latency([sample.sqlite_ns for sample in successful
                                        if sample.sqlite_ns is not None]),
            "sqlite_pair_busy": latency([sample.sqlite_ns for sample in samples
                                          if sample.outcome == "busy" and sample.sqlite_ns is not None]),
            "batch_ms": round(elapsed / 1e6, 3), "writer_commits": len(writer_timings),
            "writer_busy": writer_busy, "writer_latency": latency(writer_timings),
            "fd_delta_after_stop": after_fds - before_fds}


def profile(source: Path, root: Path, requests: int, workers: int, *, combined: bool) -> bool:
    schema, _tables = inspect_snapshot(source)
    with closing(sqlite3.connect(f"{source.as_uri()}?mode=ro", uri=True, timeout=2)) as conn:
        mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        pages = conn.execute("PRAGMA page_count").fetchone()[0]
    print(f"SNAPSHOT_SCHEMA=PASS version={schema} journal_mode={mode} pages={pages}", flush=True)

    order = ("per_query", "per_request", "combined") if combined else ("per_query", "per_request")
    passed = True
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
        inspect_snapshot(paths.db_file)
    return passed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--snapshot", type=Path)
    source.add_argument("--synthetic", action="store_true")
    parser.add_argument("--combined", action="store_true",
                        help="also measure the dashboard's single statement for both keys")
    parser.add_argument("--requests", type=int, default=128)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    if not 16 <= args.requests <= 512 or not 1 <= args.workers <= PANEL_CONNECTIONS // 2:
        parser.error("keep request counts and client concurrency within fixture limits")
    if os.geteuid() == 0:
        parser.error("run as an ordinary account in a disposable VM")
    subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], check=True, timeout=8)
    if {path.name for path in Path("/sys/class/net").iterdir()} != {"lo"}:
        parser.error("start the VM without a network adapter")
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
        passed = profile(isolated_input, root, args.requests, args.workers, combined=args.combined)
    print("CLEANUP=PASS", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
