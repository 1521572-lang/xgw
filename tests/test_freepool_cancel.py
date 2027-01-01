"""Отмена проверки FreePool и сохранение предыдущей оценки кандидата."""

import contextlib
import json
import os
import socket
import stat
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from xgw.config import Config
from xgw.freepool import pool, probe
from xgw.freepool.models import Backend, ProviderResult, Status, Variant
from xgw.paths import Paths


@pytest.mark.parametrize(("original", "status", "message", "expected"), [
    ("CONNECT_FAIL", 0, "tls: x509: certificate has expired or is not yet valid",
     "CERT_TIME_INVALID"),
    ("CONNECT_FAIL", 502, "tls: x509: certificate is not yet valid", "CERT_TIME_INVALID"),
    ("CONNECT_FAIL", 0, "tls: x509: certificate signed by unknown authority", "CONNECT_FAIL"),
    ("CONNECT_FAIL", 401, "tls: x509: certificate has expired", "CONNECT_FAIL"),
    ("CANCELLED", 0, "tls: x509: certificate has expired", "CANCELLED"),
    ("OK", 200, "tls: x509: certificate has expired", "OK"),
])
def test_outbound_certificate_time_requires_failed_probe_and_explicit_evidence(
    tmp_path, monkeypatch, original, status, message, expected,
):
    monkeypatch.setattr(probe.shadow.os, "geteuid", lambda: 1000)

    class Process:
        def poll(self):
            return None

        def terminate(self):
            pass

        def wait(self, *, timeout):
            pass

    def spawn(*args, stdout, **kwargs):
        stdout.write(f"{message}: private.example.test\n".encode())
        return Process()

    monkeypatch.setattr(probe.shadow, "_wait_port", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(
        probe, "_probe",
        lambda *_args, **_kwargs: probe.Outcome(original, stage="download", http_status=status),
    )
    result = probe._run_probe(
        Path("xray"), {}, 1, "", Config(), tmp_path, spawn, "Xray",
    )
    assert result.verdict == expected and "private.example.test" not in result.error
    if expected == "CERT_TIME_INVALID":
        assert (result.stage, result.probe_kind, result.probe_phase) == (
            "outbound_tls", "certificate_time", "tls",
        )
    assert not list(tmp_path.iterdir())


@pytest.fixture
def pool_probe(monkeypatch, backend):
    monkeypatch.setattr(probe, "_free_port", lambda: 18080)
    variant = Variant(
        provider="fixture", backend=backend, protocol="fixture", host="", address="",
        port=443, transport="tcp", name="fixture", country_hint="",
        outbound={"protocol": "freedom"}, singbox={"main": {"type": "direct"}},
    )
    check = probe.check_xray if backend == Backend.XRAY else probe.check_singbox
    return check, variant


@pytest.mark.parametrize("backend", [Backend.XRAY, Backend.SINGBOX])
@pytest.mark.parametrize(("case", "verdict", "stage", "used"), [
    ("ok", "OK", "download", 17),
    ("gone", "OK", "download", 17),
    ("pre_cancel", "CANCELLED", "", 0),
    ("cancel", "CANCELLED", "", 0),
    ("download_cancel", "CANCELLED", "download", 17),
    ("start_failed", "UNTESTED", "core_start", 0),
    ("start_timeout", "UNTESTED", "core_start", 0),
    ("port_failed", "UNTESTED", "core_start", 0),
    ("stop_failed", "UNTESTED", "core_stop", 17),
    ("stop_timeout", "UNTESTED", "core_stop", 17),
    ("tls_error", "CERT_TIME_INVALID", "outbound_tls", 0),
])
def test_root_pool_probe_isolated(
    tmp_path, monkeypatch, backend, pool_probe, case, verdict, stage, used,
):
    cfg = Config()
    cancel = threading.Event()
    secret = "synthetic-pool-password"
    core = tmp_path / backend.value
    calls = []
    scans = []
    log_path = None
    if case == "pre_cancel":
        cancel.set()

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected direct launch or connection")

    def systemd(argv, **kwargs):
        nonlocal log_path
        assert kwargs["timeout"] == probe.shadow.SYSTEMD_WAIT
        assert kwargs["stdout"] == kwargs["stderr"] == subprocess.DEVNULL
        assert secret not in " ".join(argv)
        calls.append(argv)
        if argv[0] == "/usr/bin/systemctl":
            if case == "stop_timeout":
                raise subprocess.TimeoutExpired(argv, kwargs["timeout"])
            rc = {"gone": 5, "stop_failed": 1}.get(case, 0)
            return subprocess.CompletedProcess(argv, rc)

        assert argv[0] == "/usr/bin/systemd-run"
        assert argv[-5:] == [
            "--", str(core.resolve()), "run", "-c", "${CREDENTIALS_DIRECTORY}/config.json",
        ]
        for option in (
            "--service-type=exec", "--collect", "--property=DynamicUser=yes",
            "--property=NoNewPrivileges=yes", "--property=ProtectSystem=strict",
            "--property=ProtectHome=yes", "--property=PrivateTmp=yes",
            "--property=PrivateDevices=yes", "--property=CapabilityBoundingSet=CAP_NET_RAW",
            "--property=AmbientCapabilities=CAP_NET_RAW", "--property=RuntimeMaxSec=45s",
            "--property=LimitCORE=0", "--property=LimitFSIZE=1M",
            "--property=StandardError=inherit",
        ):
            assert option in argv
        credential = Path(next(arg.split(":", 1)[1] for arg in argv
                               if arg.startswith("--property=LoadCredential=config.json:")))
        log_path = credential.with_name("core.log")
        assert f"--property=StandardOutput=append:{log_path}" in argv
        assert stat.S_IMODE(credential.parent.stat().st_mode) == 0o700
        assert stat.S_IMODE(credential.stat().st_mode) == 0o600
        assert stat.S_IMODE(log_path.stat().st_mode) == 0o600
        config = json.loads(credential.read_text(encoding="utf-8"))
        inbound, = config["inbounds"]
        outbound, = config["outbounds"]
        assert inbound["listen"] == "127.0.0.1"
        if backend == Backend.XRAY:
            assert inbound["settings"]["accounts"][0]["pass"] == secret
            assert outbound["streamSettings"]["sockopt"]["mark"] == cfg.capture.mark_bypass
        else:
            assert inbound["users"][0]["password"] == secret
            assert outbound["routing_mark"] == cfg.capture.mark_bypass
        if case == "start_timeout":
            raise subprocess.TimeoutExpired(argv, kwargs["timeout"])
        if case == "start_failed":
            log_path.write_text(f"Failed to start: main > invalid key: {secret}", encoding="utf-8")
        if case == "cancel":
            cancel.set()
        return subprocess.CompletedProcess(argv, int(case == "start_failed"))

    def wait(port, deadline, proc, *, cancel):
        assert port == 18080 and proc is None
        if cancel.is_set():
            raise probe.fetch.Cancelled
        if case == "port_failed":
            raise probe.shadow.ShadowError("порт не открылся")

    def scan(port, password, cfg, *, cancel):
        assert port == 18080 and password == secret and not cancel.is_set()
        scans.append(port)
        if case == "tls_error":
            log_path.write_text(
                "x509: certificate has expired or is not yet valid", encoding="utf-8",
            )
            return probe.Outcome("CONNECT_FAIL", stage="download", http_status=502)
        if case == "download_cancel":
            cancel.set()
            return probe.Outcome("CANCELLED", bytes_used=17, stage="download")
        return probe.Outcome("OK", bytes_used=17, stage="download")

    monkeypatch.setattr(probe.shadow.os, "geteuid", lambda: 0)
    monkeypatch.setattr(probe.shadow.subprocess, "run", systemd)
    monkeypatch.setattr(probe.shadow.socket, "create_connection", forbidden)
    monkeypatch.setattr(probe.secrets, "token_urlsafe", lambda _: secret)
    monkeypatch.setattr(probe.shadow, "_wait_port", wait)
    monkeypatch.setattr(probe, "_probe", scan)
    check, variant = pool_probe
    outcome = check(variant, cfg, core, tmp_path, spawn=forbidden, cancel=cancel)
    assert (outcome.verdict, outcome.stage, outcome.bytes_used) == (verdict, stage, used)
    assert secret not in outcome.error
    skipped = {"pre_cancel", "cancel", "start_failed", "start_timeout", "port_failed"}
    assert scans == ([] if case in skipped else [18080])
    assert not list(tmp_path.iterdir())
    if case == "pre_cancel":
        assert not calls
        return
    launch, stop = calls
    unit = next(arg.removeprefix("--unit=") for arg in launch if arg.startswith("--unit="))
    assert unit.startswith("xgw-pool-") and unit.endswith(".service")
    assert stop == ["/usr/bin/systemctl", "--no-ask-password", "stop", unit]


@pytest.mark.parametrize("backend", [Backend.XRAY, Backend.SINGBOX])
def test_unprivileged_probe_stops_stuck_process(tmp_path, monkeypatch, backend, pool_probe):
    calls = []
    core = tmp_path / backend.value

    class Process:
        def poll(self):
            return None

        def terminate(self):
            calls.append("terminate")

        def kill(self):
            calls.append("kill")

        def wait(self, *, timeout):
            calls.append("wait")
            if "kill" not in calls:
                raise subprocess.TimeoutExpired(str(core), timeout)

    def spawn(argv, **kwargs):
        assert argv[:3] == [str(core), "run", "-c"]
        assert Path(argv[-1]).name == "config.json"
        assert kwargs["stdout"].name.endswith("core.log") and kwargs["stderr"] == subprocess.STDOUT
        return Process()

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected systemd call")

    monkeypatch.setattr(probe.shadow.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(probe.shadow, "_systemd", forbidden)
    monkeypatch.setattr(probe.shadow, "_wait_port", lambda *args, **kwargs: None)
    monkeypatch.setattr(probe, "_probe", lambda *args, **kwargs: probe.Outcome("OK"))
    check, variant = pool_probe
    outcome = check(variant, Config(), core, tmp_path, spawn=spawn)
    assert outcome.verdict == "OK"
    assert calls == ["terminate", "wait", "kill", "wait"]
    assert not list(tmp_path.iterdir())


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


def test_cancelled_core_start_cleans_process_and_files(tmp_path, monkeypatch):
    monkeypatch.setattr(probe.shadow.os, "geteuid", lambda: 1000)
    cancel = threading.Event()
    cleaned = []

    class Process:
        def poll(self):
            return None

        def terminate(self):
            cleaned.append("terminate")

        def wait(self, *, timeout):
            cleaned.append("wait")

    def spawn(*args, **kwargs):
        cancel.set()
        return Process()

    outcome = probe._run_probe(
        Path("fixture"), {}, 1, "", Config(), tmp_path, spawn, "fixture", cancel=cancel,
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
