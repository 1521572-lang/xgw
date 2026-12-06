"""Versioned read-only overview for a local panel client on Linux."""

from __future__ import annotations

import contextlib
import errno
import json
import os
import re
import secrets
import socket
import stat
import struct
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..desync.schema import MODES
from ..local_ipc import peer_uid
from .zapret2_control import TITLES

VERSION = 1
TICKET_VERSION = 2
TICKET = re.compile(r"[A-Za-z0-9_-]{43}")
OPERATION = "zapret2.overview"
MAX_REQUEST = 256
MAX_RESPONSE = 1024
MAX_CLIENTS = 4
TIMEOUT = 2.0
STATUS_FIELDS = ("mode", "engine_mode", "state", "fresh", "policy_matched")
ERRORS = frozenset({"invalid_request", "unsupported_version", "unsupported_operation",
                    "request_too_large", "unauthorized", "unavailable"})


class ProtocolError(ValueError):
    pass


class StatusTickets:
    """One-use grants held only by the trusted ingress and the IPC server."""

    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._active: dict[str, float] = {}

    @contextlib.contextmanager
    def issue(self):
        with self._lock:
            now = self._clock()
            self._active = {key: expires for key, expires in self._active.items() if expires > now}
            if len(self._active) >= 64:
                raise ProtocolError("unavailable")
            ticket = secrets.token_urlsafe(32)
            self._active[ticket] = now + 5.0
        try:
            yield ticket
        finally:
            with self._lock:
                self._active.pop(ticket, None)

    def consume(self, ticket: object) -> bool:
        if not isinstance(ticket, str) or TICKET.fullmatch(ticket) is None:
            return False
        with self._lock:
            expires = self._active.pop(ticket, None)
            return expires is not None and self._clock() < expires


def _unique_fields(pairs: list[tuple[str, object]]) -> dict:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ProtocolError("duplicate_fields")
    return fields


def project(card: object) -> dict:
    if not isinstance(card, dict):
        raise ProtocolError("invalid_status")
    mode, engine, state = (card.get(key) for key in STATUS_FIELDS[:3])
    if (not isinstance(mode, str) or mode not in MODES
            or not isinstance(engine, str) or engine not in ("off", "auto")
            or not isinstance(state, str) or state not in TITLES
            or any(type(card.get(key)) is not bool for key in STATUS_FIELDS[3:])):
        raise ProtocolError("invalid_status")
    return {key: card[key] for key in STATUS_FIELDS}


def reply(frame: bytes, overview: Callable[[], dict | None], *,
          tickets: StatusTickets | None = None) -> dict:
    version = TICKET_VERSION if tickets is not None else VERSION

    def error(code):
        return {"version": version, "ok": False, "error": code}

    if len(frame) > MAX_REQUEST:
        return error("request_too_large")
    try:
        request = json.loads(frame.decode("utf-8"), object_pairs_hook=_unique_fields)
    except (ValueError, RecursionError):
        return error("invalid_request")
    if not isinstance(request, dict) or "version" not in request or "op" not in request:
        return error("invalid_request")
    if tickets is None and set(request) != {"version", "op"}:
        return error("invalid_request")
    if type(request["version"]) is not int or request["version"] != version:
        return error("unsupported_version")
    fields = {"version", "op", "ticket"} if tickets is not None else {"version", "op"}
    if set(request) != fields:
        return error("invalid_request")
    if request["op"] != OPERATION:
        return error("unsupported_operation")
    if tickets is not None and not tickets.consume(request["ticket"]):
        return error("unauthorized")
    try:
        overview_result = overview()
        status = project(overview_result.get("zapret2")
                         if isinstance(overview_result, dict) else None)
    except (OSError, ValueError, RecursionError):
        return error("unavailable")
    return {"version": version, "ok": True, "status": status}


def _send(connection: socket.socket, payload: bytes) -> None:
    if connection.send(payload) != len(payload):
        raise ProtocolError("short_packet")


def _set_deadline(connection: socket.socket, deadline: float) -> None:
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError
    connection.settimeout(remaining)


def _serve_client(connection: socket.socket, deadline: float, overview: Callable[[], dict | None],
                  tickets: StatusTickets | None, slots: threading.BoundedSemaphore) -> None:
    try:
        with connection:
            _set_deadline(connection, deadline)
            frame = connection.recv(MAX_REQUEST + 1)
            if frame:
                payload = json.dumps(reply(frame, overview, tickets=tickets), separators=(",", ":"))
                _set_deadline(connection, deadline)
                _send(connection, payload.encode("ascii"))
    except (OSError, ProtocolError):
        pass
    finally:
        slots.release()


def _same_bound_socket(path: Path, bound: os.stat_result) -> bool:
    try:
        current = path.lstat()
    except FileNotFoundError:
        return False
    return (current.st_dev, current.st_ino) == (bound.st_dev, bound.st_ino)


def _dispatch(listener: socket.socket, path: Path, bound: os.stat_result,
              uid: int, overview: Callable[[], dict | None],
              tickets: StatusTickets | None, stop: threading.Event) -> None:
    slots = threading.BoundedSemaphore(MAX_CLIENTS)
    with ThreadPoolExecutor(max_workers=MAX_CLIENTS, thread_name_prefix="xgw-panel-ipc") as pool:
        while not stop.is_set():
            if not _same_bound_socket(path, bound):
                raise OSError(errno.ESTALE, "bound_socket_path_lost")
            try:
                connection, _ = listener.accept()
            except TimeoutError:
                continue
            deadline = time.monotonic() + TIMEOUT
            try:
                authorized = peer_uid(connection) == uid
            except (OSError, struct.error):
                authorized = False
            # Admit only one connection per worker, including submissions awaiting dispatch.
            if not authorized or not slots.acquire(blocking=False):
                connection.close()
                continue
            try:
                pool.submit(_serve_client, connection, deadline, overview, tickets, slots)
            except RuntimeError:
                connection.close()
                slots.release()
                raise


def _clear_stale(path: Path, owner: int) -> None:
    try:
        previous = path.lstat()
    except FileNotFoundError:
        return
    if not stat.S_ISSOCK(previous.st_mode) or previous.st_uid != owner:
        raise OSError(errno.EADDRINUSE, "unexpected_socket_path")
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as probe:
        probe.settimeout(0.25)
        try:
            probe.connect(str(path))
        except ConnectionRefusedError:
            pass
        else:
            raise OSError(errno.EADDRINUSE, "listener_already_active")
    try:
        current = path.lstat()
    except FileNotFoundError:
        return
    if (current.st_dev, current.st_ino) != (previous.st_dev, previous.st_ino):
        raise OSError(errno.EADDRINUSE, "socket_path_changed")
    path.unlink()


def serve(path: Path, uid: int, gid: int, overview: Callable[[], dict | None],
          stop: threading.Event, *, tickets: StatusTickets | None = None,
          recover_stale: bool = False, on_ready: Callable[[], None] | None = None) -> None:
    """Admit one configured UID. The group grants access to the socket path."""
    owner = os.geteuid()
    parent = path.parent.lstat()
    if (path.parent.resolve() != path.parent or not stat.S_ISDIR(parent.st_mode)
            or parent.st_uid != owner or parent.st_mode & 0o022):
        raise ValueError("trusted_socket_directory_required")
    if recover_stale:
        _clear_stale(path, owner)
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as listener:
        listener.bind(str(path))
        info = path.lstat()
        try:
            os.chown(path, -1, gid)
            path.chmod(0o660)
            listener.listen(MAX_CLIENTS)
            listener.settimeout(0.25)
            if on_ready is not None:
                on_ready()
            _dispatch(listener, path, info, uid, overview, tickets, stop)
        finally:
            with contextlib.suppress(FileNotFoundError):
                if _same_bound_socket(path, info):
                    path.unlink()


def read_overview(path: Path, *, server_uid: int, ticket: str | None = None) -> dict:
    version = TICKET_VERSION if ticket is not None else VERSION
    request = {"version": version, "op": OPERATION}
    if ticket is not None:
        request["ticket"] = ticket
    deadline = time.monotonic() + TIMEOUT
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as client:
        _set_deadline(client, deadline)
        client.connect(str(path))
        if peer_uid(client) != server_uid:
            raise ProtocolError("unexpected_server_uid")
        _set_deadline(client, deadline)
        _send(client, json.dumps(request, separators=(",", ":")).encode("ascii"))
        _set_deadline(client, deadline)
        frame = client.recv(MAX_RESPONSE + 1)
    if not frame or len(frame) > MAX_RESPONSE:
        raise ProtocolError("invalid_response")
    try:
        data = json.loads(frame.decode("utf-8"), object_pairs_hook=_unique_fields)
    except (ValueError, RecursionError) as exc:
        raise ProtocolError("invalid_response") from exc
    if (not isinstance(data, dict) or type(data.get("version")) is not int
            or data["version"] != version):
        raise ProtocolError("invalid_response")
    if data.get("ok") is False and set(data) == {"version", "ok", "error"}:
        error = data["error"]
        if isinstance(error, str) and error in ERRORS:
            raise ProtocolError(error)
    if (data.get("ok") is not True or set(data) != {"version", "ok", "status"}
            or not isinstance(data["status"], dict) or set(data["status"]) != set(STATUS_FIELDS)):
        raise ProtocolError("invalid_response")
    return project(data["status"])
