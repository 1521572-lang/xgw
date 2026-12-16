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
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, nullcontext
from pathlib import Path
from statistics import median

from docs.helpers.state_db_live_audit import inspect_snapshot
from xgw import pin, zapret2
from xgw.paths import Paths
from xgw.store import Store
from xgw.watch.panel import PANEL_CONNECTIONS, Panel

QUERIES = (
    ("SELECT value FROM meta WHERE key = ?", (pin.META,)),
    ("SELECT (SELECT value FROM meta WHERE key = ?) AS value", (zapret2.BUDGET,)),
)
WRITE_KEY = "_xgw_panel_profile"
PAYLOAD = b"ok"


def open_reader(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True, timeout=2)
    conn.row_factory = sqlite3.Row
    return conn


def select(read) -> tuple:
    return tuple(tuple(tuple(row) for row in read(sql, args)) for sql, args in QUERIES)


class ProfilePanel(Panel):
    def __init__(self, paths: Paths, *, reuse: bool) -> None:
        super().__init__(paths, paths.config_file, None, port=0,
                         status_reader=dict, desync_jobs=object())
        self.reuse = reuse
        with closing(open_reader(paths.db_file)) as conn:
            self.expected = select(lambda sql, args: conn.execute(sql, args).fetchall())

    def read_pair(self) -> tuple:
        if not self.reuse:
            return select(self._db)
        with closing(open_reader(self.paths.db_file)) as conn:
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
        except sqlite3.Error:
            handler.send_error(503)
            return
        elapsed = time.perf_counter_ns() - started
        if rows != self.expected:
            handler.send_error(503)
            return
        handler.send_response(200)
        handler.send_header("Content-Length", str(len(PAYLOAD)))
        handler.send_header("X-Fixture-Read-Ns", str(elapsed))
        handler.end_headers()
        handler.wfile.write(PAYLOAD)


def request(port: int) -> tuple[int, int]:
    with closing(http.client.HTTPConnection("127.0.0.1", port, timeout=6)) as client:
        started = time.perf_counter_ns()
        client.request("GET", "/sqlite-profile")
        with client.getresponse() as response:
            if response.status != 200 or response.read() != PAYLOAD:
                raise RuntimeError(f"profile request failed: HTTP {response.status}")
            if response.version != 10 or not response.will_close:
                raise RuntimeError("panel HTTP handling no longer closes after each response")
            end_to_end = time.perf_counter_ns() - started
            return end_to_end, int(response.headers["X-Fixture-Read-Ns"])


def writes(path: Path, stop: threading.Event, ready: threading.Event) -> list[int]:
    timings = []
    with closing(Store(path)) as store:
        while not stop.is_set():
            started = time.perf_counter_ns()
            store.set_meta(WRITE_KEY, str(len(timings)))
            timings.append(time.perf_counter_ns() - started)
            ready.set()
            stop.wait(0.01)
    return timings


def latency(samples: list[int]) -> dict[str, float]:
    p95 = sorted(samples)[math.ceil(len(samples) * 0.95) - 1]
    return {"median_us": round(median(samples) / 1000, 3), "p95_us": round(p95 / 1000, 3)}


def measure(paths: Paths, *, reuse: bool, requests: int, workers: int, write: bool) -> dict:
    panel = ProfilePanel(paths, reuse=reuse)
    before_fds = len(os.listdir("/proc/self/fd"))
    stop, ready = threading.Event(), threading.Event()
    writer_timings = []
    panel.start()
    try:
        # Validate the routes and warm filesystem caches before starting the timed workload.
        for _ in range(4):
            request(panel.port)
        writer_pool = ThreadPoolExecutor(max_workers=1) if write else nullcontext()
        with writer_pool as pool:
            writer = pool.submit(writes, paths.db_file, stop, ready) if write else None
            try:
                if writer is not None and not ready.wait(timeout=12):
                    if writer.done():
                        writer.result()
                    raise RuntimeError("SQLite fixture writer did not commit")
                started = time.perf_counter_ns()
                with ThreadPoolExecutor(max_workers=workers) as clients:
                    submitted = [clients.submit(request, panel.port) for _ in range(requests)]
                    samples = [future.result() for future in submitted]
                elapsed = time.perf_counter_ns() - started
            finally:
                stop.set()
                if writer is not None:
                    writer_timings = writer.result(timeout=12)
    finally:
        panel.stop()
    after_fds = len(os.listdir("/proc/self/fd"))
    http_times, sqlite_times = zip(*samples, strict=True)
    return {"requests": requests, "workers": workers,
            "reader": "per_request" if reuse else "per_query", "writer": write,
            "read_connections_per_request": 1 if reuse else len(QUERIES),
            "http_version": "1.0", "http": latency(list(http_times)),
            "sqlite_pair": latency(list(sqlite_times)),
            "batch_ms": round(elapsed / 1e6, 3), "writer_commits": len(writer_timings),
            "writer_latency": latency(writer_timings) if writer_timings else None,
            "fd_delta_after_stop": after_fds - before_fds}


def profile(source: Path, root: Path, requests: int, workers: int) -> None:
    schema, _tables = inspect_snapshot(source)
    with closing(open_reader(source)) as conn:
        mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        pages = conn.execute("PRAGMA page_count").fetchone()[0]
    print(f"SNAPSHOT_SCHEMA=PASS version={schema} journal_mode={mode} pages={pages}", flush=True)

    for journal in ("delete", "wal"):
        paths = Paths(root / journal)
        paths.ensure()
        shutil.copyfile(source, paths.db_file)
        with closing(sqlite3.connect(paths.db_file, timeout=2)) as conn:
            observed = conn.execute(f"PRAGMA journal_mode={journal}").fetchone()[0]
            if observed != journal:
                raise RuntimeError(f"fixture journal mode is {observed}, expected {journal}")
        # A missing SELECT result is also the panel's failure sentinel. Seed an absent
        # key only in the scratch database so a read error cannot look like success.
        with closing(Store(paths.db_file)) as store:
            for key in (pin.META, zapret2.BUDGET):
                if store.get_meta(key) is None:
                    store.set_meta(key, "{}")
        for write in (False, True):
            for batch, order in enumerate(((False, True), (True, False)), start=1):
                for reuse in order:
                    row = measure(paths, reuse=reuse, requests=requests, workers=workers, write=write)
                    row.update(journal=journal, batch=batch)
                    print("SQLITE_PROFILE " + json.dumps(row), flush=True)
        inspect_snapshot(paths.db_file)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--snapshot", type=Path)
    source.add_argument("--synthetic", action="store_true")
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
        profile(isolated_input, root, args.requests, args.workers)
    print("CLEANUP=PASS", flush=True)


if __name__ == "__main__":
    main()
