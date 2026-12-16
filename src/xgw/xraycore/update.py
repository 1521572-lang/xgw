"""`xgw update-xray` — обновление Xray-core с проверкой SHA-256 и `xray run -test`.

Новая версия скачивается в соседний каталог и проверяется рабочим конфигом ещё
до замены; прежняя остаётся рядом, пока новая не поднимется. Если Xray после
замены не отвечает — возвращается прежний бинарник.

Ставит только проверенную версию (config.XRAY_VERSION) — в том числе поверх более
новой, принятой шлюзом после обновления из панели (cores.py): после этого принятая и
прежняя версии забываются.
"""

from __future__ import annotations

import base64
import contextlib
import hashlib
import json
import os
import shutil
import stat
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from .. import cores, engine, fetch, log
from ..config import XRAY_VERSION, Config
from ..generator import validate
from ..generator.builder import BALANCER_TAG
from ..parsers import convert
from ..paths import Paths, atomic_write_bytes, file_lock
from . import binary
from .api import ApiError
from .service import XrayServiceError

WAIT_SECONDS = 15.0


def _version_text(version: tuple[int, int, int] | None) -> str:
    return ".".join(map(str, version)) if version else "не установлен"


def update_xray(
    cfg: Config,
    paths: Paths,
    *,
    out: Callable[[str], None] = print,
    logger=None,
    get_release=None,
    download=None,
    wait: float = WAIT_SECONDS,
) -> int:
    return cores.run_pinned_update(
        paths,
        lambda: _update_xray(cfg, paths, out=out, logger=logger, get_release=get_release,
                             download=download, wait=wait),
        out=out,
    )


def _update_xray(
    cfg: Config,
    paths: Paths,
    *,
    out: Callable[[str], None],
    logger,
    get_release,
    download,
    wait: float,
) -> int:
    if "xray" in cores.pending_updates(paths):
        out("ошибка: сначала восстановите прерванное обновление xray")
        return 1
    logger = logger or log.get_logger("update")
    get_release = get_release or binary.get_release
    download = download or binary.download_release
    target = paths.xray_dir
    current = binary.installed_version(paths.xray_bin) if paths.xray_bin.exists() else None
    mark = engine.bypass_mark(cfg, logger)
    route = {"mark": mark, "bootstrap": cfg.dns.resolvers if mark is not None else None}
    try:
        release = get_release(XRAY_VERSION, **route)  # другую версию XGW не ставит
        wanted = binary.parse_version(release.tag)
    except (binary.BinaryError, fetch.FetchError) as exc:
        out(f"ошибка: не удалось узнать версию Xray на GitHub: {exc}")
        return 1
    if current == wanted:
        out(f"Xray {_version_text(current)} — уже нужная версия")
        return 0

    staging = target.with_name(target.name + ".new")
    previous = target.with_name(target.name + ".prev")
    shutil.rmtree(staging, ignore_errors=True)
    try:
        tag, new_bin = download(staging, XRAY_VERSION, release=release, **route)
    except (binary.BinaryError, fetch.FetchError) as exc:
        shutil.rmtree(staging, ignore_errors=True)
        out(f"ошибка: Xray {release.tag} не загружен: {exc}")
        return 1

    problem = check_new(new_bin, engine.read_json(paths.xray_config_file))
    if problem:
        shutil.rmtree(staging, ignore_errors=True)
        out(f"ошибка: Xray {tag} не подходит — {problem}. Установленная версия не тронута.")
        return 1

    with file_lock(paths.lock_file):
        service = engine.make_service(paths, paths.xray_bin)
        api = engine.make_api(paths, paths.xray_bin)
        configured = paths.xray_config_file.exists()
        shutil.rmtree(previous, ignore_errors=True)
        try:
            # Работающее ядро продолжает работать на прежнем файле до перезапуска.
            if target.exists():
                os.replace(target, previous)
            os.replace(staging, target)
        except (OSError, XrayServiceError) as exc:
            if not target.exists() and previous.exists():
                os.replace(previous, target)
            shutil.rmtree(staging, ignore_errors=True)
            out(f"ошибка: файлы Xray не заменены ({exc}). Установленная версия не тронута")
            return 1
        with contextlib.suppress(OSError):
            os.chmod(target, 0o755)
        if not configured:
            shutil.rmtree(previous, ignore_errors=True)
            cores.forget(paths, "xray")
            out(f"Xray обновлён: {_version_text(current)} → {tag.lstrip('v')}")
            return 0
        error = restart_and_wait(service, api, wait)
        if error is None:
            shutil.rmtree(previous, ignore_errors=True)
            cores.forget(paths, "xray")
            out(f"Xray обновлён и перезапущен: {_version_text(current)} → {tag.lstrip('v')}")
            return 0
        # Новая версия не поднялась — возвращаем прежнюю.
        logger.error("Xray %s после обновления не поднялся: %s", tag, error)
        if previous.exists():
            shutil.rmtree(staging, ignore_errors=True)
            os.replace(target, staging)
            os.replace(previous, target)
            shutil.rmtree(staging, ignore_errors=True)
            again = restart_and_wait(service, api, wait)
            out(
                f"ошибка: Xray {tag} не поднялся ({error}) — возвращена версия "
                f"{_version_text(current)}"
                + ("" if again is None else f", но и она не отвечает: {again}")
            )
        else:
            out(f"ошибка: Xray {tag} не поднялся: {error}")
        return 1


def check_new(new_bin, applied: dict | None) -> str:
    """Почему новый бинарник нельзя ставить; пусто — можно."""
    version = binary.installed_version(new_bin)
    if version is None:
        return "бинарник не запускается"
    if version < binary.MIN_VERSION:
        return f"версия ниже {binary.min_version_text()}"
    if not binary.has_string(new_bin, b"httpMethod"):
        return "в нём нет поля httpMethod (GET-проверки)"
    if applied is not None:
        verdict, output = validate.validate_config(applied, new_bin)
        if verdict is False:
            return f"рабочий конфиг не проходит xray run -test: {output}"
    return ""


def _stamp(path: Path) -> tuple[int, ...] | None:
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _preflight_verdict(config: dict, xray_bin: Path) -> str:
    # Проверка формата не должна создавать TUN или открывать рабочие файлы журнала.
    probe = {**config, "log": {"loglevel": "none"}}
    if isinstance(config.get("inbounds"), list):
        probe["inbounds"] = [item for item in config["inbounds"]
                             if not isinstance(item, dict) or item.get("protocol") != "tun"]
    try:
        valid, _detail = validate.validate_config(probe, xray_bin)
    except OSError:
        return "unavailable"
    return {True: "pass", False: "rejected", None: "unavailable"}[valid]


def _transition_paths(paths: Paths) -> dict[str, Path]:
    return {"applied": paths.xray_config_file, "last_good": paths.last_good_file,
            "pending": paths.pending_config_file}


@dataclass(frozen=True)
class ConfigChange:
    path: Path
    original: bytes
    projected: bytes
    mode: int
    owner: tuple[int, int]

    def journal(self) -> dict:
        return {"original": base64.b64encode(self.original).decode("ascii"),
                "original_sha256": hashlib.sha256(self.original).hexdigest(),
                "projected_sha256": hashlib.sha256(self.projected).hexdigest(),
                "mode": self.mode, "owner": list(self.owner)}


def _preflight_file(name: str, path: Path, current: Path, candidate: Path, *, flat: bool,
                    changes: dict[str, ConfigChange] | None) -> dict:
    try:
        info = path.stat()
        if not stat.S_ISREG(info.st_mode):
            return {"state": "invalid"}
        original = path.read_bytes()
        config = json.loads(original)
    except (OSError, ValueError):
        return {"state": "unreadable"}
    outbounds = config.get("outbounds") if isinstance(config, dict) else None
    if not isinstance(outbounds, list) or not all(isinstance(item, dict) for item in outbounds):
        return {"state": "invalid"}
    try:
        projected = [convert.xray_flat_outbound(item) for item in outbounds] if flat else outbounds
    except convert.Unsupported:
        return {"state": "unsupported_layout"}
    changed = sum(before != after for before, after in zip(outbounds, projected, strict=True))
    shared = {**config, "outbounds": projected} if changed else config
    checks = {
        "current": _preflight_verdict(shared, current),
        "candidate": _preflight_verdict(shared, candidate),
    }
    if name == "applied":
        checks["original"] = _preflight_verdict(config, current) if changed else checks["current"]
    ready = all(item == "pass" for item in checks.values())
    if ready and changed and changes is not None:
        mode = stat.S_IMODE(info.st_mode)
        if mode > 0o777:
            return {"state": "invalid_permissions"}
        data = (json.dumps(shared, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        changes[name] = ConfigChange(path, original, data, mode, (info.st_uid, info.st_gid))
    return {"state": "pass" if ready else "blocked", "converted": changed, **checks}


def preflight_transition(paths: Paths, candidate: Path) -> dict:
    """Проверяет общую форму применённого, резервного и отложенного конфига на двух ядрах."""
    return _inspect_transition(paths, candidate, changes=None)


def prepare_transition(paths: Paths, candidate: Path) -> dict[str, ConfigChange]:
    """Возвращает только проверенные изменения. Вызывается под блокировкой применения."""
    changes: dict[str, ConfigChange] = {}
    report = _inspect_transition(paths, candidate, changes=changes)
    if not report["ready"]:
        reason = report["reason"]
        raise cores.JobError(f"Xray: нет проверенного общего конфига для смены ядра ({reason})")
    return changes


def _inspect_transition(paths: Paths, candidate: Path, *,
                        changes: dict[str, ConfigChange] | None) -> dict:
    current, candidate = paths.xray_bin.absolute(), candidate.absolute()
    configs = _transition_paths(paths)
    watched = (*configs.values(), paths.api_dirty_file, current, candidate)
    files = {}
    try:
        if "xray" in cores.pending_updates(paths):
            return {"ready": False, "reason": "core_update_pending", "files": files}
        before = {path: _stamp(path) for path in watched}
        if before[paths.api_dirty_file] is not None:
            return {"ready": False, "reason": "api_dirty", "files": files}
        for role, kernel in (("current", current), ("candidate", candidate)):
            if before[kernel] is None or check_new(kernel, None):
                return {"ready": False, "reason": f"{role}_binary_unavailable", "files": files}
        flat = binary.requires_flat_settings(current) or binary.requires_flat_settings(candidate)
        for name, path in configs.items():
            if before[path] is None:
                files[name] = {"state": "missing" if name == "applied" else "absent"}
            else:
                files[name] = _preflight_file(name, path, current, candidate, flat=flat,
                                              changes=changes)
        after = {path: _stamp(path) for path in watched}
        if before != after or "xray" in cores.pending_updates(paths):
            return {"ready": False, "reason": "state_changed", "files": files}
    except OSError:
        return {"ready": False, "reason": "paths_unavailable", "files": files}
    ready = all(item["state"] in ("pass", "absent") for item in files.values())
    return {"ready": ready, "reason": "" if ready else "config_incompatible", "files": files}


def apply_transition(changes: dict[str, ConfigChange]) -> None:
    if any(item.path.read_bytes() != item.original for item in changes.values()):
        raise OSError("конфиг Xray изменился после проверки совместимости")
    for item in changes.values():
        atomic_write_bytes(item.path, item.projected, mode=item.mode, owner=item.owner,
                           strict_sync=True)


def restore_transition(paths: Paths, records: dict) -> None:
    config_paths = _transition_paths(paths)
    if not isinstance(records, dict) or records.keys() - config_paths.keys():
        raise cores.JobError("Xray: неизвестные записи конфигурации в журнале обновления")
    restore = []
    for name, record in records.items():
        path = config_paths[name]
        try:
            original = base64.b64decode(record["original"], validate=True)
            owner = tuple(record["owner"])
            mode = record["mode"]
            original_sha = record["original_sha256"]
            digest = record["projected_sha256"]
        except (KeyError, TypeError, ValueError):
            raise cores.JobError("Xray: повреждена запись конфига в журнале обновления") from None
        if (len(owner) != 2 or any(type(value) is not int or value < 0 for value in owner)
                or type(mode) is not int or not 0 <= mode <= 0o777):
            raise cores.JobError("Xray: неверные права конфигурации в журнале обновления")
        if hashlib.sha256(original).hexdigest() != original_sha:
            raise cores.JobError("Xray: хеш исходной конфигурации в журнале не совпал")
        current = path.read_bytes()
        if current == original:
            continue
        if hashlib.sha256(current).hexdigest() != digest:
            raise cores.JobError("Xray: конфиг изменился после начала обновления. Журнал сохранён.")
        restore.append((path, original, mode, owner))
    for path, original, mode, owner in restore:
        atomic_write_bytes(path, original, mode=mode, owner=owner, strict_sync=True)


def restart_and_wait(service, api, wait: float) -> str | None:
    try:
        service.restart()
    except XrayServiceError as exc:
        return str(exc)
    deadline = time.monotonic() + wait
    while True:
        try:
            api.balancer_info(BALANCER_TAG)
            return None
        except ApiError as exc:
            if time.monotonic() >= deadline:
                return f"API не отвечает {wait:.0f} с ({exc})"
            time.sleep(0.5)
