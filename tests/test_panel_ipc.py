"""Wire contract and local Unix-socket lifecycle for the panel overview."""

import json
import os
import queue
import socket
import stat
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from unittest.mock import Mock

import pytest

from xgw.watch import panel_ipc, panel_status_runtime

STATUS = {"mode": "off", "engine_mode": "off", "state": "off", "fresh": True,
          "policy_matched": True}
QUERY = b'{"version":1,"op":"zapret2.overview"}'


@pytest.mark.parametrize(("frame", "expected"), [
    (b'{"version":2,"op":"zapret2.overview"}', "unsupported_version"),
    (b'{"version":true,"op":"zapret2.overview"}', "unsupported_version"),
    (b'{"version":1,"op":"zapret2.mode"}', "unsupported_operation"),
    (b'{"version":1,"op":"zapret2.overview","path":"/etc"}', "invalid_request"),
    (b'{"version":2,"version":1,"op":"zapret2.overview"}', "invalid_request"),
    (b" " * (panel_ipc.MAX_REQUEST + 1), "request_too_large"),
])
def test_bad_request_does_not_reach_the_backend(frame, expected):
    def read():
        pytest.fail("unexpected backend read")

    assert panel_ipc.reply(frame, read) == {"version": 1, "ok": False, "error": expected}


def test_overview_projects_the_public_fields_and_validates_values():
    def read():
        return {"zapret2": {**STATUS, "probe": "private"}, "journal": {"secret": "private"}}

    assert panel_ipc.reply(QUERY, read) == {"version": 1, "ok": True, "status": STATUS}
    for read in (lambda: None, lambda: {"zapret2": {**STATUS, "fresh": 1}}):
        assert panel_ipc.reply(QUERY, read) == {"version": 1, "ok": False, "error": "unavailable"}


def test_scoped_ipc_consumes_valid_tickets_and_denies_legacy_requests():
    calls = []
    tickets = panel_ipc.StatusTickets()

    def overview():
        calls.append(True)
        return {"zapret2": STATUS}

    def reply(ticket, operation=panel_ipc.OPERATION):
        frame = json.dumps({"version": 2, "op": operation, "ticket": ticket}).encode()
        return panel_ipc.reply(frame, overview, tickets=tickets)

    assert panel_ipc.reply(QUERY, overview, tickets=tickets)["error"] == "unsupported_version"
    with tickets.issue() as ticket:
        assert reply(ticket, "zapret2.mode")["error"] == "unsupported_operation"
        assert reply(ticket) == {"version": 2, "ok": True, "status": STATUS}
        assert reply(ticket)["error"] == "unauthorized"
    assert calls == [True]


def test_scoped_tickets_expire_and_are_revoked_when_request_finishes():
    now = 0.0
    tickets = panel_ipc.StatusTickets(clock=lambda: now)
    with tickets.issue() as expired:
        now = 5.0
        assert not tickets.consume(expired)
    with tickets.issue() as revoked:
        assert revoked != expired
    assert not tickets.consume(revoked)


@pytest.mark.skipif(not hasattr(socket, "SO_PEERCRED"), reason="requires Linux Unix sockets")
def test_recovery_keeps_an_active_listener_and_foreign_files(tmp_path):
    path = tmp_path / "panel.sock"
    uid = os.geteuid()
    path.write_text("other", encoding="utf-8")
    with pytest.raises(OSError, match="unexpected_socket_path"):
        panel_ipc._clear_stale(path, uid)
    assert path.read_text(encoding="utf-8") == "other"
    path.unlink()
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as active:
        active.bind(str(path))
        active.listen(1)
        with pytest.raises(OSError, match="listener_already_active"):
            panel_ipc._clear_stale(path, uid)
        assert path.is_socket()
    panel_ipc._clear_stale(path, uid)
    assert not path.exists()


def status_runtime(tmp_path, logger=None):
    return panel_status_runtime.StatusRuntime(
        tmp_path / "status.sock", tmp_path / "relay.sock",
        os.geteuid(), os.getegid(), lambda: {"zapret2": STATUS}, logger or Mock(),
    )


def test_status_runtime_caps_retries_and_resets_after_readiness(tmp_path, monkeypatch):
    delays = []
    starts = []

    class Stop(threading.Event):
        def wait(self, timeout=None):
            delays.append(timeout)
            if len(delays) == 8:
                self.set()
            return self.is_set()

    def serve(*args, on_ready, **kwargs):
        starts.append(True)
        if len(starts) == 7:
            on_ready()
        raise OSError("listener unavailable")

    runtime = status_runtime(tmp_path)
    runtime._stop = Stop()
    monkeypatch.setattr(panel_ipc, "serve", serve)
    runtime._serve()

    assert delays == [0.5, 1, 2, 4, 8, 8, 0.5, 1]
    assert not runtime._ready.is_set()


@pytest.mark.skipif(not hasattr(socket, "SO_PEERCRED"), reason="requires Linux Unix sockets")
def test_status_runtime_recovers_after_a_busy_listener_is_released(tmp_path, monkeypatch):
    monkeypatch.setattr(panel_status_runtime, "RETRY_INITIAL_S", 0.05)
    unavailable = threading.Event()
    logger = Mock()
    logger.warning.side_effect = lambda *_args: unavailable.set()
    runtime = status_runtime(tmp_path, logger)
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as other:
        other.bind(str(runtime.ipc))
        other.listen(8)
        socket_identity = runtime.ipc.stat().st_ino
        runtime.start()
        try:
            assert unavailable.wait(3)
            assert runtime.ipc.stat().st_ino == socket_identity
            with pytest.raises(panel_ipc.ProtocolError, match=r"^unavailable$"):
                runtime.read()
            other.close()
            assert runtime._ready.wait(3)
            with runtime._tickets.issue() as ticket:
                assert panel_ipc.read_overview(
                    runtime.ipc, server_uid=os.geteuid(), ticket=ticket,
                ) == STATUS
        finally:
            runtime.close()
    assert not runtime.ipc.exists()
    assert not runtime._thread.is_alive()


def test_status_runtime_close_interrupts_retry_wait_and_preserves_a_file(tmp_path, monkeypatch):
    monkeypatch.setattr(panel_status_runtime, "RETRY_INITIAL_S", 60)
    waiting = threading.Event()

    class Stop(threading.Event):
        def wait(self, timeout=None):
            waiting.set()
            return super().wait(timeout)

    runtime = status_runtime(tmp_path)
    runtime._stop = Stop()
    runtime.ipc.write_text("foreign", encoding="utf-8")
    runtime.start()
    try:
        assert waiting.wait(3)
    finally:
        runtime.close()
    assert not runtime._thread.is_alive()
    assert runtime.ipc.read_text(encoding="utf-8") == "foreign"
    runtime._log.warning.assert_called_once()


@pytest.mark.skipif(not hasattr(socket, "SO_PEERCRED"), reason="requires Linux Unix sockets")
@pytest.mark.parametrize("replace_with_file", [False, True])
def test_status_runtime_rebinds_after_losing_the_bound_path(tmp_path, replace_with_file):
    unavailable = threading.Event()
    logger = Mock()
    logger.warning.side_effect = lambda *_args: unavailable.set()
    runtime = status_runtime(tmp_path, logger)
    previous_path = tmp_path / "previous.sock"
    replacement = tmp_path / "replacement"
    if replace_with_file:
        replacement.write_text("foreign", encoding="utf-8")
    runtime.start()
    try:
        assert runtime._ready.wait(3)
        os.link(runtime.ipc, previous_path)
        if replace_with_file:
            replacement.replace(runtime.ipc)
        else:
            runtime.ipc.unlink()
        assert unavailable.wait(3)
        if replace_with_file:
            assert runtime.ipc.read_text(encoding="utf-8") == "foreign"
            runtime.ipc.unlink()
        assert runtime._ready.wait(3)
        assert previous_path.is_socket()
        assert runtime.ipc.stat().st_ino != previous_path.stat().st_ino
        with runtime._tickets.issue() as ticket:
            assert panel_ipc.read_overview(
                runtime.ipc, server_uid=os.geteuid(), ticket=ticket,
            ) == STATUS
    finally:
        runtime.close()
    assert previous_path.is_socket()
    assert not runtime.ipc.exists()


@contextmanager
def running_ipc(path, overview, *, tickets=None):
    stop = threading.Event()
    uid = os.geteuid()
    thread = threading.Thread(target=panel_ipc.serve,
                              args=(path, uid, os.getegid(), overview, stop),
                              kwargs={"tickets": tickets}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            if path.is_socket() and stat.S_IMODE(path.stat().st_mode) == 0o660:
                with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as client:
                    try:
                        client.connect(str(path))
                    except ConnectionRefusedError:
                        pass
                    else:
                        break
            time.sleep(0.01)
        else:
            pytest.fail("IPC listener did not start")
        yield uid
    finally:
        stop.set()
        thread.join(timeout=3)
    assert not thread.is_alive() and not path.exists()


@pytest.mark.skipif(not hasattr(socket, "SO_PEERCRED"), reason="requires Linux Unix sockets")
def test_local_peer_and_shutdown(tmp_path):
    path = tmp_path / "panel.sock"
    calls = []

    def overview():
        calls.append(True)
        return {"zapret2": STATUS}

    with running_ipc(path, overview) as uid:
        with pytest.raises(panel_ipc.ProtocolError, match="unexpected_server_uid"):
            panel_ipc.read_overview(path, server_uid=uid + 1)
        assert panel_ipc.read_overview(path, server_uid=uid) == STATUS
        assert calls == [True]


@pytest.mark.skipif(not hasattr(socket, "SO_PEERCRED"), reason="requires Linux Unix sockets")
def test_scoped_requests_run_concurrently_with_bounded_admission(tmp_path, monkeypatch):
    monkeypatch.setattr(panel_ipc, "MAX_CLIENTS", 2)
    path = tmp_path / "panel.sock"
    tickets = panel_ipc.StatusTickets()
    entered = queue.Queue()
    release = threading.Event()

    def overview():
        entered.put(None)
        if not release.wait(timeout=2):
            raise TimeoutError
        return {"zapret2": STATUS}

    with running_ipc(path, overview, tickets=tickets) as uid, ThreadPoolExecutor(2) as clients:
        def request():
            with tickets.issue() as ticket:
                return panel_ipc.read_overview(path, server_uid=uid, ticket=ticket)

        try:
            first = clients.submit(request)
            entered.get(timeout=1)
            second = clients.submit(request)
            entered.get(timeout=1)
            with pytest.raises((OSError, panel_ipc.ProtocolError)):
                request()
            assert entered.empty()
        finally:
            release.set()
        assert first.result() == second.result() == STATUS
        assert request() == STATUS
