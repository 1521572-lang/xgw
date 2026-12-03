"""Rehearse two identical bounded HTTP request schedules on IPv4 loopback."""

import json
import math
import statistics
import time
from contextlib import contextmanager
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

LOOPBACK = "127.0.0.1"
PAYLOADS = {"/small": b"a" * 4096, "/large": b"b" * 32768}
REPEATS = 20
INTERVAL_S = 0.025
TIMEOUT_S = 1.0


class FixtureHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        payload = PAYLOADS.get(self.path)
        if payload is None:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, _format, *_args):
        pass


def request(port, path, expected):
    client = HTTPConnection(LOOPBACK, port, timeout=TIMEOUT_S)
    try:
        client.request("GET", path)
        response = client.getresponse()
        return response.status == 200 and response.read(len(expected) + 1) == expected
    except (OSError, HTTPException):
        return False
    finally:
        client.close()


def summarize(samples, size):
    elapsed_ms = sorted(sample for sample in samples if sample is not None)
    count = len(elapsed_ms)
    return {
        "attempted": len(samples),
        "succeeded": count,
        "failed": len(samples) - count,
        "received_bytes": count * size,
        "p50_ms": round(statistics.median(elapsed_ms), 3) if count else None,
        "p95_ms": round(elapsed_ms[math.ceil(0.95 * count) - 1], 3) if count else None,
    }


def run_window(port):
    samples = {path: [] for path in PAYLOADS}
    schedule = tuple(PAYLOADS) * REPEATS
    start = time.perf_counter()
    max_start_lag_s = 0.0
    for index, path in enumerate(schedule):
        due = start + index * INTERVAL_S
        remaining = due - time.perf_counter()
        if remaining > 0:
            time.sleep(remaining)
        request_start = time.perf_counter()
        max_start_lag_s = max(max_start_lag_s, request_start - due)
        ok = request(port, path, PAYLOADS[path])
        elapsed_ms = (time.perf_counter() - request_start) * 1000
        samples[path].append(elapsed_ms if ok else None)
    return {
        "duration_s": round(time.perf_counter() - start, 3),
        "max_start_lag_ms": round(max_start_lag_s * 1000, 3),
        "objects": {path: summarize(samples[path], len(body)) for path, body in PAYLOADS.items()},
    }


@contextmanager
def running_server():
    with HTTPServer((LOOPBACK, 0), FixtureHandler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()


def main():
    with running_server() as port:
        windows = {name: run_window(port) for name in ("A", "B")}
    print(json.dumps({"interval_ms": INTERVAL_S * 1000, "windows": windows}, indent=2))
    return int(any(
        group["failed"] for window in windows.values() for group in window["objects"].values()
    ))


if __name__ == "__main__":
    raise SystemExit(main())
