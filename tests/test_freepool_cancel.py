"""Отмена проверки FreePool и сохранение предыдущей оценки кандидата."""

import contextlib
import os
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from xgw.config import Config
from xgw.freepool import pool, probe
from xgw.freepool.models import Backend, ProviderResult, Status, Variant
from xgw.paths import Paths


def test_cancelled_check_preserves_health_and_counts_bytes(tmp_path, monkeypatch):
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["mahdibland"]
    variant = Variant(
        provider="mahdibland", backend=Backend.XRAY, protocol="fixture", host="",
        address="198.51.100.10", port=443, transport="tcp", name="fixture", country_hint="DE",
    )
    now = 1_800_000_000.0
    runner = pool.FreePool(cfg, Paths(tmp_path), clock=lambda: now)
    runner.store.commit(ProviderResult("mahdibland", Status.SUCCESS, [variant], now))
    saved = {"checked_at": now - pool.LIST_CHECK_EVERY - 1, "verdict": "OK",
             "egress_country": "DE"}
    runner.store.save_candidates({variant.variant_id: saved})
    monkeypatch.setattr(runner, "refresh_backend", lambda: "fixture")
    stop = threading.Event()

    def check(current, cfg, xray_bin, run_dir, *, hosts, cancel):
        assert current == variant and hosts == {}
        stop.set()
        assert cancel.is_set()
        return probe.Outcome("CANCELLED", bytes_used=17)

    monkeypatch.setattr(probe, "check_xray", check)
    assert runner.check_some(mark=2, xray_bin=Path("/fixture/xray"), cancel=stop) == 0
    assert runner.store.candidates() == {
        variant.variant_id: saved, "_list_ledger": {"items": [[now, 17]]},
    }


def test_cancelled_core_start_cleans_process_and_files(tmp_path):
    cancel = threading.Event()
    cleaned = []

    class Process:
        def terminate(self):
            cleaned.append("terminate")

        def wait(self, *, timeout):
            cleaned.append("wait")

    def spawn(*args, **kwargs):
        cancel.set()
        return Process()

    outcome = probe._run_probe(
        lambda path: [str(path)], {}, 1, "", Config(), tmp_path, spawn, "fixture", cancel=cancel,
    )
    assert outcome.verdict == "CANCELLED" and outcome.bytes_used == 0
    assert cleaned == ["terminate", "wait"] and not list(tmp_path.iterdir())


@pytest.mark.parametrize("via_xray", [False, True], ids=["http-proxy", "xray"])
def test_cancelled_download_stops_real_loopback_socket(tmp_path, via_xray):
    cfg = Config()
    cfg.capture.mark_bypass = 0
    cancel = threading.Event()
    xray_bin = os.environ.get("XGW_TEST_FREEPOOL_XRAY")
    if via_xray and not xray_bin:
        pytest.skip("XGW_TEST_FREEPOOL_XRAY is required for the installed-core check")

    def respond(listener):
        with listener.accept()[0] as conn:
            conn.settimeout(3)
            wanted = b""
            while b"\r\n\r\n" not in wanted:
                part = conn.recv(4096)
                assert part
                wanted += part
            assert wanted.startswith(b"GET ") and b"/probe HTTP/" in wanted
            conn.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 100\r\n\r\nabc")
            cancel.set()
            with contextlib.suppress(ConnectionResetError):
                assert conn.recv(1) == b""

    with socket.socket() as listener, ThreadPoolExecutor(max_workers=1) as threads:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.settimeout(7)
        port = listener.getsockname()[1]
        cfg.probe.url = f"http://127.0.0.1:{port}/probe"
        server = threads.submit(respond, listener)
        started = time.monotonic()
        if via_xray:
            assert xray_bin is not None
            variant = Variant(
                provider="mahdibland", backend=Backend.XRAY, protocol="fixture", host="",
                address="127.0.0.1", port=port, transport="tcp", name="fixture", country_hint="",
                outbound={"protocol": "freedom"},
            )
            outcome = probe.check_xray(variant, cfg, Path(xray_bin), tmp_path, cancel=cancel)
            assert not list(tmp_path.iterdir())
        else:
            outcome = probe._probe(port, "", cfg, cancel=cancel)
        server.result(timeout=4)
    assert (outcome.verdict, outcome.stage, outcome.probe_kind) == (
        "CANCELLED", "download", "cancelled",
    )
    assert time.monotonic() - started < (8 if via_xray else 4)
