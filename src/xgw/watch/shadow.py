"""Теневая проба профиля (0.2.0, ДОП-3 рекомендаций к аудиту 0.1.18).

Сервер, который блокировка загнала на тяжёлый профиль обхода (дробление ClientHello,
sing-box), раз в fragment.calm_hours (профили sing-box — раз в сутки) пробуется на базовом
профиле. До 0.2.0 проба шла на месте: рабочий выход сервера в Xray переводился на базовый
профиль, и, если блокировка ещё действовала, трафик устройств через этот сервер (свой
сервер устройства, основной) висел до следующей проверки (STALL_BEFORE_BODY).

Теперь — отдельным коротким процессом Xray: один http-inbound на 127.0.0.1 с паролем и один
выход — тот же сервер на базовом профиле Xray (с меткой mark_bypass, мимо перехвата). Проба
— обычный скан через этот inbound (watch/scan.py); процесс сразу останавливается.
Рабочий Xray и его трафик не меняются, пока проба не прошла.
"""

from __future__ import annotations

import contextlib
import copy
import json
import os
import secrets
import socket
import subprocess
import tempfile
import threading
import time
import uuid
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

from .. import fetch
from ..config import Config
from ..generator import builder
from ..parsers import convert
from ..xraycore import binary
from .scan import ScanResult, scan_node

START_WAIT = 5.0  # столько ждать, пока теневой Xray откроет порт
STOP_WAIT = 3.0
SYSTEMD_WAIT = START_WAIT + STOP_WAIT + 2.0
SHADOW_USER = "xgw-shadow"


class ShadowError(Exception):
    """Теневой Xray не запустился — пробу сделать нельзя (это не вердикт о сервере)."""


@dataclass
class _Probe:
    """Что нужно scan_node от узла: тег (для журнала) и порт probe-inbound."""

    tag: str
    probe_port: int


def outbound_for(outbound: dict, cfg: Config) -> dict | None:
    """Выход сервера на базовом профиле Xray для теневого процесса; None — так нельзя:
    выход ссылается на другие (цепочка dialerProxy, proxySettings)."""
    result = copy.deepcopy(outbound)
    stream = result.get("streamSettings") or {}
    sockopt = stream.get("sockopt") or {}
    if result.get("proxySettings") or sockopt.get("dialerProxy"):
        return None
    result["tag"] = "shadow"
    builder._modernize(result)
    builder._apply_sockopt(result, cfg.capture.mark_bypass)
    return result


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_port(port: int, deadline: float, proc: subprocess.Popen | None, *, cancel=None) -> None:
    while time.monotonic() < deadline:
        if cancel is not None and cancel.is_set():
            raise fetch.Cancelled
        if proc is not None and proc.poll() is not None:
            raise ShadowError(f"теневой Xray завершился с кодом {proc.returncode}")
        with contextlib.suppress(OSError), socket.create_connection(("127.0.0.1", port), 0.2):
            return
        time.sleep(0.05)
    raise ShadowError("теневой Xray не открыл порт")


def _systemd(argv: list[str]) -> int:
    try:
        result = subprocess.run(
            argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=SYSTEMD_WAIT, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ShadowError(f"не удалось выполнить {Path(argv[0]).name} для временной пробы") from exc
    return result.returncode


@contextlib.contextmanager
def _isolated_core(
    core_bin: Path, config_path: Path, *, log_path: Path | None = None,
) -> Iterator[None]:
    # DynamicUser отделяет пробу и от демона, и от группы основного API Xray.
    # На ядрах Ubuntu 24.04 для SO_MARK хватает CAP_NET_RAW.
    prefix = "xgw-shadow" if log_path is None else "xgw-pool"
    unit = f"{prefix}-{uuid.uuid4().hex[:16]}.service"
    output = "null"
    error_output = "null"
    if log_path is not None:
        # PID 1 открывает файл до смены UID. Ядру доступен только дескриптор вывода.
        log_path.touch(mode=0o600, exist_ok=False)
        output = f"append:{log_path.resolve()}"
        error_output = "inherit"
    started = False
    try:
        started = _systemd([
            "/usr/bin/systemd-run", "--quiet", "--collect", f"--unit={unit}",
            "--service-type=exec",
            "--property=DynamicUser=yes",
            "--property=NoNewPrivileges=yes",
            "--property=ProtectSystem=strict",
            "--property=ProtectHome=yes",
            "--property=PrivateTmp=yes",
            "--property=PrivateDevices=yes",
            "--property=RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6 AF_NETLINK",
            "--property=CapabilityBoundingSet=CAP_NET_RAW",
            "--property=AmbientCapabilities=CAP_NET_RAW",
            f"--property=TimeoutStartSec={START_WAIT}s",
            f"--property=TimeoutStopSec={STOP_WAIT}s",
            "--property=RuntimeMaxSec=45s",
            "--property=LimitCORE=0",
            "--property=LimitFSIZE=1M",
            f"--property=StandardOutput={output}",
            f"--property=StandardError={error_output}",
            f"--property=LoadCredential=config.json:{config_path.resolve()}",
            "--", str(core_bin.resolve()), "run", "-c", "${CREDENTIALS_DIRECTORY}/config.json",
        ]) == 0
        if not started:
            raise ShadowError("изолированный процесс пробы не запущен")
        yield None
    finally:
        # При сбое запуска unit может успеть зарегистрироваться. RuntimeMaxSec
        # ограничивает его жизнь при сбое связи с PID 1.
        try:
            stopped = _systemd(["/usr/bin/systemctl", "--no-ask-password", "stop", unit])
        except ShadowError:
            if started:
                raise
        else:
            if started and stopped not in (0, 5):  # 5: transient unit уже выгружен
                raise ShadowError("не удалось остановить изолированный процесс пробы")


@contextlib.contextmanager
def _direct_core(
    core_bin: Path, path: Path, spawn: Callable[..., subprocess.Popen], *,
    log_path: Path | None = None,
) -> Iterator[subprocess.Popen]:
    try:
        output = (log_path.open("wb") if log_path is not None
                  else contextlib.nullcontext(subprocess.DEVNULL))
        with output as log:
            proc = spawn(
                [str(core_bin), "run", "-c", str(path)],
                stdin=subprocess.DEVNULL, stdout=log,
                stderr=subprocess.STDOUT if log_path is not None else subprocess.DEVNULL,
            )
    except OSError as exc:
        raise ShadowError(f"теневой Xray не запущен: {exc}") from exc
    try:
        yield proc
    finally:
        if proc.poll() is None:
            proc.terminate()
        try:
            proc.wait(timeout=STOP_WAIT)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=STOP_WAIT)


def probe_core(
    core_bin: Path, path: Path, spawn: Callable[..., subprocess.Popen], *,
    log_path: Path | None = None,
) -> contextlib.AbstractContextManager[subprocess.Popen | None]:
    """Запустить временное ядро. При отказе systemd запуск от root запрещён."""
    if os.geteuid() == 0:
        return _isolated_core(core_bin, path, log_path=log_path)
    return _direct_core(core_bin, path, spawn, log_path=log_path)


def probe(
    outbound: dict, cfg: Config, xray_bin: Path, *, url: str, run_dir: Path,
    cancel: threading.Event | None = None,
    spawn: Callable[..., subprocess.Popen] = subprocess.Popen,
) -> ScanResult:
    """Скан сервера на базовом профиле отдельным процессом Xray. outbound — уже из
    outbound_for. ShadowError — процесс не запустился."""
    if cancel is not None and cancel.is_set():
        return ScanResult("shadow", "CANCELLED", 0, 0.0, kind="cancelled")
    if binary.requires_flat_settings(xray_bin):
        try:
            outbound = convert.xray_flat_outbound(outbound)
        except convert.Unsupported as exc:
            raise ShadowError(str(exc)) from exc
    port = _free_port()
    password = secrets.token_urlsafe(16)
    config = {
        "log": {"loglevel": "warning"},
        "inbounds": [{
            "tag": "shadow-in", "protocol": "http", "listen": "127.0.0.1", "port": port,
            "settings": {"accounts": [{"user": SHADOW_USER, "pass": password}]},
        }],
        "outbounds": [outbound],
    }
    run_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="shadow-", dir=run_dir) as directory:
        path = Path(directory) / "config.json"
        path.write_text(json.dumps(config), encoding="utf-8")
        path.chmod(0o600)
        try:
            with probe_core(xray_bin, path, spawn) as proc:
                _wait_port(port, time.monotonic() + START_WAIT, proc, cancel=cancel)
                return scan_node(
                    _Probe(tag="shadow", probe_port=port), cfg,  # type: ignore[arg-type]
                    probe_pass=password, probe_user=SHADOW_USER, url=url, cancel=cancel,
                )
        except fetch.Cancelled:
            return ScanResult("shadow", "CANCELLED", 0, 0.0, kind="cancelled")
