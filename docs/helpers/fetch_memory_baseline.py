"""Измеряет пик выделений Python при загрузке синтетических ответов XGW."""

from __future__ import annotations

import gc
import json
import multiprocessing
import os
import ssl
import statistics
import subprocess
import tempfile
import tracemalloc
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from xgw.fetch import FetchError, fetch_subscription, fetch_url

MIB = 1024 * 1024
ARCHIVE = 32 * MIB
SUBSCRIPTION = 1 * MIB
TRACE = 8 * 1024
BLOCK = b"x" * (64 * 1024)
REPETITIONS = 5


class Origin(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def do_GET(self):
        size = {
            "/subscription": SUBSCRIPTION,
            "/archive": ARCHIVE,
            "/archive-chunked": ARCHIVE,
            "/trace": TRACE,
        }.get(self.path)
        if size is None:
            self.send_error(404)
            return
        chunked = self.path == "/archive-chunked"
        self.send_response(200)
        self.send_header("Connection", "close")
        if chunked:
            self.send_header("Transfer-Encoding", "chunked")
        else:
            self.send_header("Content-Length", str(size))
        self.end_headers()
        try:
            for start in range(0, size, len(BLOCK)):
                body = BLOCK[:min(size - start, len(BLOCK))]
                if chunked:
                    self.wfile.write(f"{len(body):X}\r\n".encode("ascii"))
                self.wfile.write(body)
                if chunked:
                    self.wfile.write(b"\r\n")
            if chunked:
                self.wfile.write(b"0\r\n\r\n")
        except (BrokenPipeError, ConnectionResetError, ssl.SSLError):
            pass  # Клиент закрывает соединение при достижении проверяемого лимита.


def serve(directory, ready):
    # Аллокации TLS-сервера и его журналы исключены из замера клиента.
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(directory / "cert.pem", directory / "key.pem")
    with HTTPServer(("127.0.0.1", 0), Origin) as server:
        server.socket = context.wrap_socket(server.socket, server_side=True)
        with ready:
            ready.send(server.server_port)
        server.serve_forever()


def measure(name, load, size):
    assert len(load().body) == size  # Прогрев резолвера, TLS и импортов.
    peaks = []
    for _ in range(REPETITIONS):
        gc.collect()
        tracemalloc.start()
        try:
            response = load()
            assert response.status == 200 and len(response.body) == size
            peaks.append(tracemalloc.get_traced_memory()[1])
        finally:
            tracemalloc.stop()
        del response
    print(json.dumps({
        "case": name, "body_bytes": size, "samples": REPETITIONS,
        "peak_bytes": peaks, "median_peak_bytes": statistics.median(peaks),
    }), flush=True)


def check_limit(url):
    try:
        fetch_url(url, max_body=TRACE - 1, timeout=15, retries=0)
    except FetchError as exc:
        assert f"больше {TRACE - 1} байт" in str(exc)
    else:
        raise AssertionError("ответ больше max_body принят")


def main():
    with tempfile.TemporaryDirectory(prefix="xgw-fetch-memory-") as directory:
        root = Path(directory)
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
             "-keyout", "key.pem", "-out", "cert.pem", "-subj", "/CN=fixture",
             "-addext", "subjectAltName=IP:127.0.0.1"],
            cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=30,
        )
        os.environ["SSL_CERT_FILE"] = str(root / "cert.pem")
        archive = root / "archive.bin"
        with archive.open("wb") as stream:
            for _ in range(ARCHIVE // len(BLOCK)):
                stream.write(BLOCK)
        context = multiprocessing.get_context("spawn")
        receive, send = context.Pipe(duplex=False)
        server = context.Process(target=serve, args=(root, send))
        server.start()
        send.close()
        try:
            with receive:
                if not receive.poll(10):
                    raise RuntimeError("тестовый TLS-сервер не запустился")
                port = receive.recv()
            base = f"https://127.0.0.1:{port}"
            measure("file_archive", lambda: fetch_url(archive.as_uri()), ARCHIVE)
            measure("https_subscription", lambda: fetch_subscription(
                base + "/subscription", allow_private=True, timeout=15, retries=0,
            ), SUBSCRIPTION)
            measure("https_archive_fixed", lambda: fetch_url(
                base + "/archive", timeout=15, retries=0,
            ), ARCHIVE)
            measure("https_archive_chunked", lambda: fetch_url(
                base + "/archive-chunked", timeout=15, retries=0,
            ), ARCHIVE)
            measure("https_trace_bounded", lambda: fetch_url(
                base + "/trace", max_body=TRACE, timeout=15, retries=0,
            ), TRACE)
            check_limit(base + "/trace")
            print(json.dumps({"limit": "PASS"}))
        finally:
            server.terminate()
            server.join(timeout=5)
            if server.is_alive():
                server.kill()
                server.join(timeout=5)


if __name__ == "__main__":
    main()
