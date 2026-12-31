"""Пути файловой системы XGW, атомарная запись и файловая блокировка.

Корень по умолчанию «/» (реальная система). В тестах и разработке корень
переопределяется переменной окружения XGW_ROOT, чтобы не трогать хост.
"""

from __future__ import annotations

import contextlib
import errno
import fcntl
import json
import os
import re
import stat
import time
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from .log import get_logger


class LockTimeout(Exception):
    """Блокировку держит другой процесс XGW дольше допустимого."""


@dataclass(frozen=True)
class Paths:
    root: Path

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> Paths:
        """XGW_ROOT — корень вместо «/» (тесты, стенд)."""
        source = dict(os.environ) if env is None else env
        return cls(root=Path(source.get("XGW_ROOT", "/")))

    @property
    def etc(self) -> Path:
        return self.root / "etc" / "xgw"

    @property
    def var(self) -> Path:
        return self.root / "var" / "lib" / "xgw"

    @property
    def run(self) -> Path:
        return self.root / "run" / "xgw"

    @property
    def xray_api_socket(self) -> Path:
        """Сокет API Xray (xgw-xray.service, RuntimeDirectory): подключаться к нему могут только
        пользователь и группа xray — в ней демон (ASSUMPTIONS п. 253)."""
        return self.root / "run" / "xgw-xray" / "api.sock"

    @property
    def xray_metrics_socket(self) -> Path:
        return self.xray_api_socket.with_name("metrics.sock")

    @property
    def opt(self) -> Path:
        return self.root / "opt" / "xgw"

    @property
    def config_file(self) -> Path:
        return self.etc / "config.toml"

    @property
    def xray_config_dir(self) -> Path:
        return self.etc / "xray"

    @property
    def xray_config_file(self) -> Path:
        return self.xray_config_dir / "config.json"

    @property
    def generated_config_file(self) -> Path:
        """Результат `xgw generate`: рядом с применённым конфигом, но не вместо него."""
        return self.xray_config_dir / "config.generated.json"

    @property
    def pending_config_file(self) -> Path:
        """Конфиг, ожидающий окна перезапуска."""
        return self.xray_config_dir / "config.pending.json"

    @property
    def last_good_file(self) -> Path:
        return self.var / "last-good.json"

    @property
    def cache_dir(self) -> Path:
        return self.var / "cache"

    @property
    def backup_dir(self) -> Path:
        return self.var / "backup"

    @property
    def db_file(self) -> Path:
        return self.var / "state.db"

    @property
    def lock_file(self) -> Path:
        return self.run / "apply.lock"

    @property
    def status_file(self) -> Path:
        return self.run / "status.json"

    @property
    def panel_ipc_dir(self) -> Path:
        return self.root / "run" / "xgw-panel-ipc"

    @property
    def panel_relay_socket(self) -> Path:
        return self.root / "run" / "xgw-panel-read.sock"

    @property
    def devices_down_file(self) -> Path:
        """Устройства, чей свой сервер (Ф4) сейчас не отвечает: их ведёт основной. Пишет
        демон (Daemon._device_step), читает сборка конфига (engine.devices_down); после
        перезагрузки файла нет — все свои серверы считаются живыми, пока проверка не скажет."""
        return self.run / "devices-down.json"

    @property
    def house_file(self) -> Path:
        """Метка «весь дом через пул (М2б.2) включён в этой загрузке»: ставит демон, пока режим
        on действует (Daemon._pool_step). /run очищается при перезагрузке, а при перезапуске
        службы — нет (RuntimeDirectoryPreserve): метки нет, а режим on — машина только что
        загрузилась, и `xgw run` возвращает режим подписок (actions.house_after_boot)."""
        return self.run / "house-on"

    @property
    def api_dirty_file(self) -> Path:
        """Незавершённое применение Xray. Хранится до подтверждения применения или возврата.

        Каталог /run очищается при перезагрузке вместе с состоянием ядра.
        """
        return self.run / "api-dirty"

    @property
    def dns_hosts_pending_file(self) -> Path:
        """Xray получил изменения через API, но ещё не перечитал dns.hosts с диска."""
        return self.run / "dns-hosts-pending"

    @property
    def xray_dir(self) -> Path:
        return self.opt / "xray"

    @property
    def xray_bin(self) -> Path:
        return self.xray_dir / "xray"

    # --- второе ядро: sing-box (generator/singbox.py) ----------------------------

    @property
    def singbox_dir(self) -> Path:
        return self.opt / "sing-box"

    @property
    def singbox_bin(self) -> Path:
        return self.singbox_dir / "sing-box"

    @property
    def singbox_config_dir(self) -> Path:
        return self.etc / "sing-box"

    @property
    def singbox_config_file(self) -> Path:
        return self.singbox_config_dir / "config.json"

    @property
    def singbox_pending_file(self) -> Path:
        """Конфиг sing-box, ждущий окна перезапуска: перечитывание рвёт его соединения."""
        return self.singbox_config_dir / "config.pending.json"

    @property
    def singbox_last_good_file(self) -> Path:
        return self.var / "sing-box.last-good.json"

    # --- обновление ядер из панели (cores.py) ------------------------------------

    @property
    def cores_state_file(self) -> Path:
        """Принятые шлюзом версии ядер, прежние версии для отката, наблюдение и итог задания.
        Пишет только задание (служба xgw-core): у демона /opt/xgw только для чтения."""
        return self.var / "cores.json"

    @property
    def cores_check_file(self) -> Path:
        """Что нашлось на GitHub при последней проверке из демона или CLI."""
        return self.var / "cores-check.json"

    @property
    def cores_request_file(self) -> Path:
        """Задание для службы xgw-core: какое ядро обновить или откатить."""
        return self.run / "core-request.json"

    # --- установка (этап 4) -------------------------------------------------------

    @property
    def lib_dir(self) -> Path:
        """Код XGW: /opt/xgw/lib/xgw."""
        return self.opt / "lib"

    @property
    def launcher(self) -> Path:
        return self.root / "usr" / "local" / "bin" / "xgw"

    @property
    def systemd_dir(self) -> Path:
        return self.root / "etc" / "systemd" / "system"

    @property
    def sysctl_file(self) -> Path:
        return self.root / "etc" / "sysctl.d" / "90-xgw.conf"

    @property
    def journal_file(self) -> Path:
        """Что установка изменила в системе и что было до неё — по нему работает uninstall."""
        return self.backup_dir / "install.json"

    @property
    def status_token_file(self) -> Path:
        """Токен страницы статуса, если он не задан в config.toml."""
        return self.var / "status-token"

    @property
    def panel_token_file(self) -> Path:
        """Токен панели управления."""
        return self.var / "panel-token"

    @property
    def records_dir(self) -> Path:
        """Записи трафика устройств (watch/record.py), 0700."""
        return self.var / "records"

    @property
    def desktop_file(self) -> Path:
        """Ярлык панели в меню приложений (каталог локально установленных программ)."""
        return self.root / "usr" / "local" / "share" / "applications" / "xgw-panel.desktop"

    def ensure(self) -> None:
        for directory in (
            self.etc,
            self.xray_config_dir,
            self.singbox_config_dir,
            self.var,
            self.cache_dir,
            self.backup_dir,
            self.run,
        ):
            directory.mkdir(parents=True, exist_ok=True)


def secret_tempdir() -> str | None:
    """Каталог для временных файлов с ключами серверов (проверка конфига ядром, запросы к API
    Xray): /run/xgw — он в памяти (tmpfs), а /tmp в Ubuntu — на диске, и стёртый файл
    остался бы в его блоках. Нет каталога или нет прав (не root) — None: системный каталог
    временных файлов (аудит, F-03)."""
    run = Paths.from_env().run
    try:
        if run.is_dir() and not run.is_symlink() and os.access(run, os.W_OK | os.X_OK):
            return str(run)
    except OSError:
        pass
    return None


def atomic_write_bytes(
    path: Path, data: bytes, *, mode: int = 0o640, strict_sync: bool = False,
    owner: tuple[int, int] | None = None,
) -> None:
    """Атомарная запись: временный файл рядом, fsync, os.replace, fsync каталога.

    Файл сразу создаётся с нужными правами — содержимое с секретами ни на
    мгновение не оказывается доступным на чтение остальным. Временный файл у каждого
    потока свой: два потока демона, пишущие один файл, иначе писали бы в общий
    временный и могли оставить смесь обеих записей. fsync каталога — чтобы после
    сбоя питания на месте файла не оказалось прежнего содержимого.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{uuid4().hex}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), mode)
    try:
        with os.fdopen(fd, "wb") as handle:
            if owner is not None:
                os.fchmod(fd, mode)
                info = os.fstat(fd)
                if owner != (info.st_uid, info.st_gid):
                    os.fchown(fd, *owner)
            handle.write(data)
            handle.flush()
            if owner is None:
                with contextlib.suppress(OSError):
                    os.fchmod(fd, mode)  # явный mode важнее umask после публикации
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise
    if strict_sync:
        sync_directory(path.parent)
    else:
        with contextlib.suppress(OSError):
            sync_directory(path.parent)


def sync_directory(directory: Path) -> None:
    """Записать изменения имён в каталоге на диск или вернуть ошибку ОС."""
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic_write_text(
    path: Path, text: str, *, mode: int = 0o640, strict_sync: bool = False,
) -> None:
    atomic_write_bytes(path, text.encode("utf-8"), mode=mode, strict_sync=strict_sync)


def atomic_write_json(
    path: Path, payload: object, *, mode: int = 0o640, strict_sync: bool = False,
) -> None:
    atomic_write_text(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                      mode=mode, strict_sync=strict_sync)


def _process_exited(pid: str) -> bool:
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return True
    except (OSError, OverflowError):
        pass  # если владелец не проверен, оставляем файл
    return False


def cleanup_apply_temps(paths: Paths) -> None:
    """После аварийного выхода убрать временные файлы известных конфигов применения."""
    targets: dict[Path, set[str]] = {}
    for path in (paths.xray_config_file, paths.pending_config_file, paths.last_good_file,
                 paths.api_dirty_file, paths.dns_hosts_pending_file, paths.singbox_config_file,
                 paths.singbox_pending_file,
                 paths.singbox_last_good_file):
        targets.setdefault(path.parent, set()).add(path.name)
    uid = os.geteuid()
    logger = get_logger("paths")
    for directory, names in targets.items():
        try:
            for entry in directory.iterdir():
                if not entry.name.startswith("."):
                    continue
                parts = entry.name[1:].rsplit(".", 3)
                if len(parts) != 4:
                    continue
                name, pid, serial, suffix = parts
                # Прежний формат содержал ID потока, новый — UUID без дефисов.
                if (name not in names or suffix != "tmp"
                        or not re.fullmatch(r"[1-9][0-9]{0,9}", pid)
                        or not re.fullmatch(r"(?:[0-9]{1,24}|[0-9a-f]{32})", serial)
                        or not _process_exited(pid)):
                    continue
                try:
                    info = entry.lstat()
                    if info.st_uid == uid and stat.S_ISREG(info.st_mode):
                        entry.unlink(missing_ok=True)
                except FileNotFoundError:
                    continue
                except OSError as exc:
                    logger.debug("временный файл %s сохранён: %s", entry.name, exc)
        except FileNotFoundError:
            continue
        except OSError as exc:
            logger.debug("временные файлы в %s не проверены: %s", directory.name, exc)


def _try_lock(handle) -> None:
    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def _unlock(handle) -> None:
    fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


class InstanceLock:
    """Блокировка на всё время жизни процесса: второй демон рядом не запустится.
    Система снимает её сама, когда процесс завершается — как бы он ни завершился."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._handle = None

    def acquire(self) -> bool:
        """False — блокировку держит другой процесс."""
        if self._handle is not None:
            return True
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle = open(self.path, "a+b")  # noqa: SIM115 — живёт, пока жив процесс
        try:
            _try_lock(handle)
        except OSError:
            handle.close()
            return False
        self._handle = handle
        return True

    def release(self) -> None:
        if self._handle is None:
            return
        with contextlib.suppress(OSError):
            _unlock(self._handle)
        self._handle.close()
        self._handle = None


@contextlib.contextmanager
def file_lock(
    path: Path, *, timeout: float = 60.0, poll: float = 0.1, mode: int = 0o666,
) -> Iterator[None]:
    """Межпроцессная блокировка: применение конфига и вызовы API не пересекаются.
    Потоки одного процесса она тоже разводит: каждый вызов открывает файл заново.
    mode — права файла блокировки, если его ещё нет (минус umask)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    deadline = started + timeout
    waited = False
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_APPEND, mode)
    with os.fdopen(fd, "a+b") as handle:
        while True:
            try:
                _try_lock(handle)
                break
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN):
                    raise
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise LockTimeout(f"блокировка {path} занята дольше {timeout:g} с") from exc
                waited = True
                time.sleep(min(poll, remaining))
        try:
            if waited:
                get_logger("paths").debug("ожидание блокировки %s: %.3f с", path.name,
                                          time.monotonic() - started)
            yield
        finally:
            with contextlib.suppress(OSError):
                _unlock(handle)
