"""Обновление ядер Xray и sing-box из панели: проверка выпусков на GitHub, обновление с
проверкой на этом шлюзе и возврат к прежней версии (ASSUMPTIONS, п. 234).

XGW проверен на одной версии каждого ядра (config.XRAY_VERSION, config.SINGBOX_VERSION): их
ставит установка. Более новый выпуск с GitHub ставится только кнопкой в панели (или
`xgw cores update`) и только если прошёл проверку на этом шлюзе: версия, `xray run -test`
(`sing-box check`) на рабочем конфиге, запуск, ответ ядра и запрос в интернет через серверы. Не
прошёл — прежний бинарник возвращается сам. Прошёл — версия записывается как «принятая шлюзом»:
`xgw diag` её не считает ошибкой, переустановка XGW её не откатывает. Прежний бинарник остаётся
рядом (/opt/xgw/xray.prev) — для кнопки «Вернуть прежнюю версию»; сутки после обновления демон
следит за ядром и, если оно перестало отвечать, а откат конфига на last-good не помог, сам
запускает возврат.

Каталоги ядер в /opt/xgw демону только для чтения (ProtectSystem=strict в xgw.service), поэтому
обновление и возврат выполняет отдельная служба xgw-core.service (Type=oneshot): демон кладёт
задание в /run/xgw/core-request.json и запускает её. Итог, принятые версии и наблюдение пишет
только задание — в /var/lib/xgw/cores.json; что нашлось на GitHub, пишет демон — в
cores-check.json.
"""

from __future__ import annotations

import contextlib
import ctypes
import errno
import http.client
import json
import os
import re
import shutil
import time
import urllib.parse
from collections.abc import Callable, Iterator, Sequence
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from . import engine, fetch, log
from .config import SINGBOX_VERSION, XRAY_VERSION, Config
from .generator import singbox as singboxing
from .net import cmd
from .paths import LockTimeout, Paths, atomic_write_json, file_lock, sync_directory
from .sbcore import binary as sbbinary
from .store import Store
from .watch import checks, scan
from .watch.status_snapshot import load_json_object
from .xraycore import binary
from .xraycore.binary import BinaryError

CORES = ("xray", "sing-box")
TITLES = {"xray": "Xray", "sing-box": "sing-box"}
ACTIONS = ("update", "rollback")
UNIT = "xgw-core.service"
BOOT_UNIT = "xgw-core-recover@.service"
CHECK_EVERY = 24 * 3600.0  # проверка выпусков на GitHub — раз в сутки
CHECK_RETRY = 3 * 3600.0  # не удалась — повтор через 3 часа
WATCH_SECONDS = 24 * 3600.0  # сколько демон следит за ядром после обновления
JOB_STALE = 30 * 60.0  # срок ожидания службы и устаревания оборванного задания
SERVICE_START_TIMEOUT = 30.0
JOB_BUSY = "уже идёт обновление или возврат ядра — дождитесь итога"
ROLLBACK_CHANGED = "прежняя версия ядра изменилась — обновите карточку «Ядра» и повторите возврат"
E2E_WAIT = 45.0  # сколько ждать, пока запрос через серверы пройдёт с новым ядром
E2E_PAUSE = 5.0
PER_PAGE = 30  # выпусков в одном ответе GitHub: новейшие идут первыми
DELAY_TAGS = 6  # сколько серверов sing-box проверять через его Clash API
REMEMBER = 20  # о скольких версиях помнить, что о них уже сообщали
HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "xgw-updater"}
_TAG = re.compile(r"[vV]?\d+\.\d+\.\d+")


class JobError(Exception):
    """Задание не выполнено; текст — для события и панели."""


class ReleaseCheckBusy(Exception):
    """Выпуски уже проверяет другой процесс."""


class CoreUpdateBusy(Exception):
    """Общая очередь или блокировка обновления ядер занята."""


# --- версии и каталоги ------------------------------------------------------------


def version_text(version: tuple[int, int, int] | None) -> str:
    return ".".join(map(str, version)) if version else ""


def parse(text: object) -> tuple[int, int, int] | None:
    """Версия из «26.10.21» или тега «v26.10.21»; None — не три числа через точку."""
    if not isinstance(text, str) or not _TAG.fullmatch(text.strip()):
        return None
    try:
        return binary.parse_version(text)
    except ValueError:
        return None


def baseline(core: str) -> str:
    """Версия, на которой проверен XGW: её ставит установка."""
    return XRAY_VERSION if core == "xray" else SINGBOX_VERSION


def core_dir(paths: Paths, core: str) -> Path:
    return paths.xray_dir if core == "xray" else paths.singbox_dir


def core_bin(paths: Paths, core: str) -> Path:
    return paths.xray_bin if core == "xray" else paths.singbox_bin


def prev_dir(paths: Paths, core: str) -> Path:
    """Каталог прежней рабочей версии: /opt/xgw/xray.prev, /opt/xgw/sing-box.prev."""
    directory = core_dir(paths, core)
    return directory.with_name(directory.name + ".prev")


def _pending_update(paths: Paths, core: str) -> Path:
    directory = core_dir(paths, core)
    return directory.with_name(directory.name + ".pending.json")


def pending_updates(paths: Paths) -> tuple[str, ...]:
    return tuple(core for core in CORES if _pending_update(paths, core).exists())


def boot_unit(core: str) -> str:
    return BOOT_UNIT.replace("@.", f"@{core}.")


def read_version(core: str, path: Path) -> tuple[int, int, int] | None:
    if not path.exists():
        return None
    if core == "xray":
        return binary.installed_version(path)
    return singboxing.installed_version(path)


# --- файлы состояния ---------------------------------------------------------------


def _read(path: Path) -> dict:
    return load_json_object(path) or {}


def load_state(paths: Paths) -> dict:
    return _read(paths.cores_state_file)


def save_state(paths: Paths, state: dict) -> None:
    atomic_write_json(paths.cores_state_file, state, mode=0o644, strict_sync=True)


def load_check(paths: Paths) -> dict:
    return _read(paths.cores_check_file)


def _core_state(state: dict, core: str) -> dict:
    entry = state.get(core)
    return entry if isinstance(entry, dict) else {}


def accepted(paths: Paths, core: str) -> tuple[int, int, int] | None:
    """Версия, которую шлюз принял после обновления из панели; None — такой нет."""
    return parse(str(_core_state(load_state(paths), core).get("accepted") or ""))


def allowed(paths: Paths, core: str, version: tuple[int, int, int] | None) -> bool:
    """Годится ли установленная версия: проверенная XGW либо принятая шлюзом."""
    if version is None:
        return False
    return version == parse(baseline(core)) or version == accepted(paths, core)


def keeps(paths: Paths, core: str, version: tuple[int, int, int] | None) -> bool:
    """Оставить ли установке лежащее ядро: проверенная версия либо принятая шлюзом, если она не
    старше проверенной (новый выпуск XGW со свежей проверенной версией ставит её)."""
    wanted = parse(baseline(core))
    if version is None or wanted is None:
        return False
    return version == wanted or (version == accepted(paths, core) and version > wanted)


def forget(paths: Paths, core: str) -> None:
    """Установка или `xgw update-xray` поставили проверенную версию: принятая, прежняя и
    наблюдение больше ни к чему."""
    state = load_state(paths)
    if core in state:
        state.pop(core, None)
        with contextlib.suppress(OSError):
            save_state(paths, state)
    shutil.rmtree(prev_dir(paths, core), ignore_errors=True)


def previous(paths: Paths, core: str) -> str:
    """Прежняя рабочая версия, к которой можно вернуться; пусто — её нет."""
    return _previous(paths, core, _core_state(load_state(paths), core))


def _previous(paths: Paths, core: str, entry: dict) -> str:
    if _pending_update(paths, core).exists():
        return ""
    text = entry.get("previous")
    binary_name = core_bin(paths, core).name
    return (
        text if parse(text) is not None and (prev_dir(paths, core) / binary_name).exists()
        else ""
    )


def _core_time(value: object) -> float | None:
    if type(value) not in (int, float, str):
        return None
    try:
        timestamp = float(value)
        datetime.fromtimestamp(timestamp)
    except (ValueError, OverflowError, OSError):
        return None
    return timestamp if timestamp > 0 else None


def watching(paths: Paths, core: str, now: float) -> bool:
    """Идут ли сутки наблюдения после обновления — и есть ли к чему вернуться."""
    entry = _core_state(load_state(paths), core)
    return (_core_time(entry.get("watch_until")) or 0) > now and bool(_previous(paths, core, entry))


def job_active(paths: Paths, now: float) -> bool:
    """Задание ждёт службу или выполняется: ядро сейчас перезапускается — демон не трогает его."""
    return _job_queued(paths, now) or _job_running(paths, load_state(paths).get("job"), now)


def _job_queued(paths: Paths, now: float) -> bool:
    with contextlib.suppress(OSError):
        return now - paths.cores_request_file.stat().st_mtime < JOB_STALE
    return False


def _job_running(paths: Paths, job: object, now: float) -> bool:
    if not isinstance(job, dict) or job.get("state") != "running":
        return False
    started = _core_time(job.get("started"))
    if started is None:
        # A recent state file can still belong to an updating service.
        with contextlib.suppress(OSError):
            return now - paths.cores_state_file.stat().st_mtime < JOB_STALE
        return False
    return now - started < JOB_STALE


# --- задание для службы xgw-core -------------------------------------------------


def _job_lock(paths: Paths) -> Path:
    return paths.cores_state_file.with_suffix(".lock")


@contextlib.contextmanager
def core_changes(paths: Paths) -> Iterator[None]:
    """Защитить каталоги ядер общей блокировкой и пропустить уже принятое задание."""
    with contextlib.ExitStack() as locks:
        try:
            locks.enter_context(file_lock(_job_lock(paths), timeout=0, mode=0o600))
        except LockTimeout as exc:
            raise CoreUpdateBusy(JOB_BUSY) from exc
        if _job_queued(paths, time.time()):
            raise CoreUpdateBusy(JOB_BUSY)
        yield


def run_pinned_update(
    paths: Paths, update: Callable[[], int], *, out: Callable[[str], None],
) -> int:
    """Защитить каталоги ядер при `update-xray` и `update-singbox`."""
    try:
        with core_changes(paths):
            return update()
    except CoreUpdateBusy as exc:
        out(f"ошибка: {exc}")
        return 1


def start(
    paths: Paths,
    core: str,
    action: str,
    *,
    version: str = "",
    reason: str = "panel",
    runner: Callable[..., str] = cmd.run,
    now: Callable[[], float] = time.time,
) -> str:
    """Кладёт задание и запускает службу xgw-core. Пусто — запущено, иначе почему нет."""
    if core not in CORES or action not in ACTIONS:
        return "ожидается ядро xray или sing-box и действие update или rollback"
    requested_version = parse(version)
    if (action == "update" or version) and requested_version is None:
        return f"версия {TITLES[core]} — три числа через точку, а не «{version}»"
    try:
        with file_lock(_job_lock(paths), timeout=0, mode=0o600):
            requested_at = now()
            if job_active(paths, requested_at):
                return JOB_BUSY
            if (
                action == "rollback" and version
                and parse(previous(paths, core)) != requested_version
            ):
                return ROLLBACK_CHANGED
            request = {
                "core": core, "action": action, "version": version,
                "reason": reason, "at": requested_at,
            }
            atomic_write_json(paths.cores_request_file, request, mode=0o600)
            try:
                runner(["systemctl", "start", "--no-block", UNIT], timeout=SERVICE_START_TIMEOUT)
            except (cmd.CommandError, OSError) as exc:
                paths.cores_request_file.unlink(missing_ok=True)
                return f"служба {UNIT} не запустилась: {exc}"
    except LockTimeout:
        return JOB_BUSY
    return ""


def take_request(paths: Paths) -> dict | None:
    """Прочитать очередь. Job удаляет корректный запрос после записи состояния «идёт»."""
    try:
        request = json.loads(paths.cores_request_file.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError, RecursionError):
        request = None
    if not isinstance(request, dict):
        paths.cores_request_file.unlink(missing_ok=True)
        return {}
    return request


# --- проверка выпусков на GitHub ---------------------------------------------------


@dataclass
class Offer:
    version: str
    prerelease: bool
    published: str  # дата выпуска, как её отдаёт GitHub (ISO 8601)


def _saved_offer(entry: dict) -> Offer | None:
    latest = _core_state(entry, "latest")
    version = latest.get("version")
    if parse(version) is None:
        return None
    published = latest.get("published")
    return Offer(version, latest.get("prerelease") is True,
                 published if isinstance(published, str) else "")


def saved_offer(paths: Paths, core: str) -> Offer | None:
    """Последний выпуск из сохранённой проверки для команды панели."""
    return _saved_offer(_core_state(load_check(paths), core))


def _api(core: str) -> str:
    return binary.RELEASES_API if core == "xray" else sbbinary.RELEASES_API


def routes(cfg: Config, mark: int | None) -> list[dict]:
    """Как ходить на GitHub: напрямую (сокетом с меткой мимо перехвата, как `xgw update-xray`),
    а если не вышло — через http-вход Xray, то есть через серверы VPN."""
    direct = {"mark": mark, "bootstrap": cfg.dns.resolvers if mark is not None else None}
    return [direct, {"proxy": ("127.0.0.1", cfg.xray.http_port)}]


def try_routes(attempt: Callable[[dict], object], ways: Sequence[dict]):
    """Первый удавшийся путь: (результат, путь). Не удалось ни одним — ошибка последнего."""
    errors: list[str] = []
    for way in ways:
        try:
            return attempt(way), way
        except (BinaryError, fetch.FetchError, OSError) as exc:
            errors.append(str(exc))
    raise BinaryError("; ".join(dict.fromkeys(errors)) or "некуда обращаться")


def fetch_releases(core: str, route: dict, *, timeout: float = 20.0) -> list[dict]:
    result = fetch.fetch_url(
        f"{_api(core)}?per_page={PER_PAGE}", headers=HEADERS, timeout=timeout, retries=1, **route,
    )
    if result.status != 200:
        raise BinaryError(f"GitHub API вернул HTTP {result.status}")
    try:
        data = json.loads(result.body.decode("utf-8"))
    except (ValueError, RecursionError) as exc:
        raise BinaryError("GitHub API вернул не JSON") from exc
    if not isinstance(data, list):
        raise BinaryError("GitHub API вернул неожиданный ответ")
    return [item for item in data if isinstance(item, dict)]


def tag_present(core: str, version: str, route: dict) -> bool:
    """Запросить наличие опубликованного выпуска. Остальные ответы требуют другого маршрута."""
    result = fetch.fetch_url(
        f"{_api(core)}/tags/v{version}", headers=HEADERS, timeout=20.0, retries=1, **route,
    )
    if result.status == 200:
        return True
    if result.status == 404:
        return False
    raise BinaryError(f"GitHub API вернул HTTP {result.status}")


def _downloadable(core: str, item: dict, platform: tuple[str, str]) -> bool:
    """Есть ли в выпуске файл для этой машины и чем сверить его SHA-256."""
    goos, machine = platform
    try:
        if core == "xray":
            release = binary.release_from_api(item)
            asset = binary.pick_asset(release, goos, machine)
            if asset is None or asset + ".dgst" not in release.assets:
                return False
            binary.expected_sha256(release, asset, goos, machine)
            return True
        sb_release = sbbinary.release_from_api(item)
        name = sbbinary.asset_name(sb_release.tag, goos, machine)
        if name is None or name not in sb_release.assets:
            return False
        sbbinary.expected_sha256(sb_release, name, goos, machine)
    except BinaryError:
        return False
    return True


def pick_offer(
    core: str,
    releases: Sequence[dict],
    installed: tuple[int, int, int] | None,
    platform: tuple[str, str],
) -> Offer | None:
    """Новейший выпуск новее установленного. Для Xray доступны предварительные выпуски,
    для sing-box — стабильные: его предварительные — альфы и беты, где
    меняются поля конфига (решение заказчика 24.10.2026). Черновики не в счёт."""
    best: tuple[tuple[int, int, int], Offer] | None = None
    for item in releases:
        prerelease = bool(item.get("prerelease"))
        if item.get("draft") or (core == "sing-box" and prerelease):
            continue
        version = parse(item.get("tag_name"))
        if version is None or (core == "xray" and version < binary.MIN_VERSION):
            continue
        if installed is not None and version <= installed:
            continue
        if not _downloadable(core, item, platform):
            continue
        if best is None or version > best[0]:
            offer = Offer(version_text(version), prerelease, str(item.get("published_at") or ""))
            best = (version, offer)
    return best[1] if best else None


def _checked_at(record: dict, now: float) -> float | None:
    checked = _core_time(record.get("at"))
    return checked if checked is not None and checked <= now else None


def _check_error(record: dict) -> str:
    error = record.get("error")
    return error if isinstance(error, str) else ""


def check_due(paths: Paths, now: float) -> bool:
    record = load_check(paths)
    checked = _checked_at(record, now)
    wait = CHECK_RETRY if _check_error(record) else CHECK_EVERY
    return checked is None or now - checked >= wait


def _check_history(record: dict, key: str) -> list[str]:
    values = record.get(key)
    if not isinstance(values, list):
        return []
    return [value for value in values if isinstance(value, str) and value]


def check(
    cfg: Config,
    paths: Paths,
    installed: dict[str, tuple[int, int, int] | None],
    *,
    mark: int | None = None,
    platform: tuple[str, str] | None = None,
    now: Callable[[], float] = time.time,
) -> tuple[dict, list[tuple[str, bool]]]:
    """Смотрит выпуски на GitHub и пишет cores-check.json. Возвращает запись и события
    (текст, уведомлять ли): о новом выпуске — один раз на версию, об убранной с GitHub
    установленной версии — один раз на версию и с уведомлением."""
    lock = paths.cores_check_file.with_suffix(".lock")
    try:
        with file_lock(lock, timeout=0, mode=0o600):
            return _check_releases(paths, installed, routes(cfg, mark),
                                   platform or binary.platform_pair(), now)
    except LockTimeout as exc:
        raise ReleaseCheckBusy("проверка выпусков ядер уже идёт — дождитесь результата") from exc


def _check_releases(
    paths: Paths,
    installed: dict[str, tuple[int, int, int] | None],
    ways: Sequence[dict],
    platform: tuple[str, str],
    now: Callable[[], float],
) -> tuple[dict, list[tuple[str, bool]]]:
    previous_record = load_check(paths)
    announced = _check_history(previous_record, "announced")
    warned = _check_history(previous_record, "warned")
    record: dict = {"at": now(), "error": ""}
    events: list[tuple[str, bool]] = []
    for core in CORES:
        current = installed.get(core)
        entry: dict = {
            "installed": version_text(current), "latest": None, "withdrawn": False, "error": "",
        }
        record[core] = entry
        if current is None:
            continue  # ядра нет: ставит его установка, а не проверка обновлений
        try:
            releases, way = try_routes(lambda route, core=core: fetch_releases(core, route), ways)
        except BinaryError as exc:
            entry["error"] = str(exc)
            continue
        offer = pick_offer(core, releases, current, platform)
        entry["latest"] = asdict(offer) if offer else None
        text = version_text(current)
        listed = any(parse(item.get("tag_name")) == current for item in releases)
        if not listed:
            # В последних выпусках установленной версии нет: старая — или убрана с GitHub,
            # как 26.10.10 (корневые сертификаты со взломанными ключами, п. 226).
            tag_ways = [way, *(candidate for candidate in ways if candidate != way)]
            try:
                present, _ = try_routes(
                    lambda route, core=core, text=text: tag_present(core, text, route), tag_ways
                )
                entry["withdrawn"] = not present
            except BinaryError as exc:
                entry["error"] = f"проверка тега v{text}: {exc}"
        title = TITLES[core]
        if offer and f"{core} {offer.version}" not in announced:
            announced.append(f"{core} {offer.version}")
            kind = " (предварительный выпуск)" if offer.prerelease else ""
            events.append((
                f"на GitHub вышел {title} {offer.version}{kind} — обновить можно в панели, "
                "карточка «Ядра»: шлюз проверит его и при сбое вернёт прежнюю версию", False,
            ))
        if entry["withdrawn"] and f"{core} {text}" not in warned:
            warned.append(f"{core} {text}")
            events.append((
                f"установленный {title} {text} убран с GitHub его разработчиками — так бывает, "
                "когда в выпуске находят опасную ошибку. Обновите ядро в панели, карточка "
                "«Ядра»", True,
            ))
    record["error"] = "; ".join(
        f"{TITLES[core]}: {record[core]['error']}" for core in CORES if record[core]["error"]
    )
    record["announced"] = announced[-REMEMBER:]
    record["warned"] = warned[-REMEMBER:]
    atomic_write_json(paths.cores_check_file, record, mode=0o644)
    return record, events


# --- для панели ----------------------------------------------------------------------


def _panel_details(
    item: object, text_fields: tuple[str, ...], time_fields: tuple[str, ...],
) -> dict | None:
    if not isinstance(item, dict):
        return None
    result = {key: item[key] for key in text_fields if isinstance(item.get(key), str)}
    result.update({key: _core_time(item[key]) for key in time_fields if key in item})
    return result or None


def panel_state(
    paths: Paths, installed: dict[str, str], *, singbox_shown: bool, now: float,
) -> dict:
    """Карточка «Ядра»: что стоит, что есть на GitHub, к чему можно вернуться, идёт ли
    задание и чем кончилось последнее."""
    # Служба пишет «идёт» перед удалением запроса. Читаем в обратном порядке,
    # чтобы во время передачи задания не показать кнопки доступными.
    request_waiting = _job_queued(paths, now)
    state, record = load_state(paths), load_check(paths)
    rows = []
    for core in CORES:
        if core == "sing-box" and not singbox_shown:
            continue
        entry = _core_state(state, core)
        found = _core_state(record, core)
        current = installed.get(core) or ""
        latest = _saved_offer(found)
        latest_version = parse(latest.version) if latest is not None else None
        if latest_version is not None and latest_version <= (parse(current) or (0, 0, 0)):
            latest = None
        old_version = _previous(paths, core, entry)
        watch_until = _core_time(entry.get("watch_until")) or 0
        rows.append({
            "core": core,
            "title": TITLES[core],
            "installed": current,
            "baseline": baseline(core),
            # Стоит версия новее проверенной, принятая шлюзом после обновления из панели.
            "accepted": bool(current) and current == entry.get("accepted")
            and current != baseline(core),
            "updated": _core_time(entry.get("updated")),
            "latest": asdict(latest) if latest is not None else None,
            "previous": old_version,
            "watch_until": watch_until if old_version and watch_until > now else 0,
            "withdrawn": found.get("withdrawn") is True and found.get("installed") == current,
            "rejected": _panel_details(
                entry.get("rejected"), ("version", "reason", "kind"), ("at",)
            ),
        })
    job = state.get("job")
    running = _job_running(paths, job, now)
    return {
        "rows": rows,
        "checked": _checked_at(record, now),
        "error": _check_error(record),
        "job": _panel_details(
            job, ("core", "action", "version", "reason", "state", "stage", "text"),
            ("started", "finished"),
        ),
        "active": request_waiting or running,
        "queued": request_waiting and not running,
    }


# --- обновление и возврат (служба xgw-core, `xgw cores update|rollback`) -------------


class Adapter:
    """Что задание делает с одним ядром; тесты подменяют его целиком."""

    core = ""

    def __init__(self, cfg: Config, paths: Paths) -> None:
        self.cfg = cfg
        self.paths = paths

    def version(self, path: Path) -> tuple[int, int, int] | None:
        return read_version(self.core, path)

    def release(self, version: str, route: dict):
        raise NotImplementedError

    def download(self, dest: Path, version: str, release, route: dict) -> tuple[str, Path]:
        raise NotImplementedError

    def precheck(self, new_bin: Path, expected: tuple[int, int, int]) -> str:
        """Почему этот бинарник нельзя ставить; пусто — можно."""
        raise NotImplementedError

    def configured(self) -> bool:
        """Работает ли ядро на шлюзе (конфиг применён) — тогда его перезапускают и проверяют."""
        raise NotImplementedError

    def restart(self) -> str | None:
        """Перезапуск и ожидание ответа; None — отвечает, иначе причина."""
        raise NotImplementedError

    def probe(self):
        """Сквозная проверка до замены: что прошло (None — ничего, сравнивать не с чем)."""
        raise NotImplementedError

    def verify(self, before) -> str:
        """Сквозная проверка после замены; пусто — прошла."""
        raise NotImplementedError


class XrayAdapter(Adapter):
    core = "xray"

    def release(self, version, route):
        return binary.get_release(version, **route)

    def download(self, dest, version, release, route):
        return binary.download_release(dest, version, release=release, **route)

    def precheck(self, new_bin, expected, *, check_applied=True):
        from .xraycore import update

        found = self.version(new_bin)
        if found is not None and found != expected:
            return f"это Xray {version_text(found)}, а не {version_text(expected)}"
        applied = engine.read_json(self.paths.xray_config_file) if check_applied else None
        return update.check_new(new_bin, applied)

    def configured(self):
        return self.paths.xray_config_file.exists()

    def restart(self):
        from .xraycore import update

        service = engine.make_service(self.paths, self.paths.xray_bin)
        api = engine.make_api(self.paths, self.paths.xray_bin)
        return update.restart_and_wait(service, api, update.WAIT_SECONDS)

    def _e2e(self) -> bool:
        result = checks.http_get_via_proxy(
            "127.0.0.1", self.cfg.xray.http_port, scan.cheap_url(self.cfg), silence=5.0,
            max_total=20.0, user_agent=self.cfg.probe.user_agent,
        )
        return result.ok

    def probe(self):
        return True if self._e2e() else None

    def verify(self, before):
        deadline = time.monotonic() + E2E_WAIT
        while True:
            if self._e2e():
                return ""
            if time.monotonic() >= deadline:
                return (f"запрос в интернет через серверы не проходит {E2E_WAIT:.0f} с, "
                        "а со прежней версией проходил")
            time.sleep(E2E_PAUSE)


class SingboxAdapter(Adapter):
    core = "sing-box"

    def release(self, version, route):
        return sbbinary.get_release(version, **route)

    def download(self, dest, version, release, route):
        return sbbinary.download_release(dest, version, release=release, **route)

    def precheck(self, new_bin, expected):
        found = self.version(new_bin)
        if found is None:
            return "бинарник не запускается"
        if found != expected:
            return f"это sing-box {version_text(found)}, а не {version_text(expected)}"
        applied = engine.read_json(self.paths.singbox_config_file)
        if applied is not None:
            ok, output = singboxing.validate_config(applied, new_bin)
            if ok is False:
                return f"рабочий конфиг не проходит sing-box check: {output}"
        return ""

    def configured(self):
        return self.paths.singbox_config_file.exists()

    def restart(self):
        from .sbcore import update

        return update.restart_and_check(engine.make_singbox(self.cfg, self.paths))

    def _tags(self) -> list[str]:
        """Серверы, через которые sing-box носит трафик Xray (правила маршрута)."""
        config = engine.read_json(self.paths.singbox_config_file) or {}
        rules = (config.get("route") or {}).get("rules") or []
        tags = [
            str(rule["outbound"]) for rule in rules
            if isinstance(rule, dict) and isinstance(rule.get("outbound"), str)
        ]
        return list(dict.fromkeys(tags))[:DELAY_TAGS]

    def _delay(self, tag: str) -> bool:
        """Clash API sing-box: проверка задержки сервера запросом на probe.trace_url."""
        config = engine.read_json(self.paths.singbox_config_file)
        secret = singboxing.clash_secret(config)
        query = urllib.parse.urlencode({"url": scan.cheap_url(self.cfg), "timeout": 5000})
        path = f"/proxies/{urllib.parse.quote(tag, safe='')}/delay?{query}"
        try:
            conn = http.client.HTTPConnection(
                singboxing.LOCAL, singboxing.clash_port(config, self.cfg.core.api_port),
                timeout=8.0,
            )
            try:
                conn.request("GET", path, headers={"Authorization": f"Bearer {secret}"})
                response = conn.getresponse()
                body = response.read(4096)
            finally:
                conn.close()
        except (OSError, http.client.HTTPException):
            return False
        if response.status != 200:
            return False
        try:
            return isinstance(json.loads(body.decode("utf-8")).get("delay"), int)
        except (UnicodeDecodeError, ValueError, AttributeError):
            return False

    def probe(self):
        working = [tag for tag in self._tags() if self._delay(tag)]
        return working or None

    def verify(self, before):
        deadline = time.monotonic() + E2E_WAIT
        while True:
            if any(self._delay(tag) for tag in before):
                return ""
            if time.monotonic() >= deadline:
                return (f"ни один из серверов, что отвечали через прежнюю версию, не отвечает "
                        f"{E2E_WAIT:.0f} с")
            time.sleep(E2E_PAUSE)


def adapters(cfg: Config, paths: Paths) -> dict[str, Adapter]:
    return {"xray": XrayAdapter(cfg, paths), "sing-box": SingboxAdapter(cfg, paths)}


_AT_FDCWD = -100
_RENAME_EXCHANGE = 2


def _exchange_core_dirs(current: Path, previous: Path) -> None:
    """Обмен двух существующих каталогов одной операцией Linux renameat2."""
    try:
        exchange = ctypes.CDLL(None, use_errno=True).renameat2
    except AttributeError as exc:
        raise OSError(errno.ENOSYS, os.strerror(errno.ENOSYS)) from exc
    exchange.argtypes = (
        ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint,
    )
    exchange.restype = ctypes.c_int
    if exchange(_AT_FDCWD, os.fsencode(current), _AT_FDCWD, os.fsencode(previous),
                _RENAME_EXCHANGE) != 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))


def sync_bundle(directory: Path) -> None:
    """Записать файлы комплекта и изменения имён в его каталогах."""
    for path in directory.iterdir():
        if path.is_symlink():
            continue
        if path.is_dir():
            sync_bundle(path)
        elif path.is_file():
            with path.open("rb") as handle:
                os.fsync(handle.fileno())
    sync_directory(directory)


class Job:
    """Обновление или возврат одного ядра. Итог — событие «обновление ядер» и запись в
    cores.json, которую показывает панель."""

    def __init__(
        self,
        cfg: Config,
        paths: Paths,
        *,
        cores: dict[str, Adapter] | None = None,
        ways: Sequence[dict] | None = None,
        logger=None,
        out: Callable[[str], None] = print,
        now: Callable[[], float] = time.time,
    ) -> None:
        self.cfg = cfg
        self.paths = paths
        self.cores = cores if cores is not None else adapters(cfg, paths)
        self.log = logger or log.get_logger("cores")
        self._ways = ways
        self.out = out
        self.now = now

    def ways(self) -> Sequence[dict]:
        if self._ways is None:
            self._ways = routes(self.cfg, engine.bypass_mark(self.cfg, self.log))
        return self._ways

    def run(self, core: str, action: str, version: str = "", reason: str = "panel") -> int:
        if core not in self.cores or action not in ACTIONS:
            self.out("ошибка: ожидается ядро xray или sing-box и действие update или rollback")
            return 2
        try:
            with file_lock(_job_lock(self.paths), timeout=0, mode=0o600):
                # Прямой вызов мог пройти предварительную проверку CLI до постановки запроса.
                if _job_queued(self.paths, self.now()):
                    self.out(f"ошибка: {JOB_BUSY}")
                    return 1
                return self._run_locked(core, action, version, reason)
        except LockTimeout:
            self.out(f"ошибка: {JOB_BUSY}")
            return 1

    def run_request(self, out=print) -> int:
        """Принять задание службы после завершения его постановки."""
        try:
            with file_lock(_job_lock(self.paths), timeout=SERVICE_START_TIMEOUT, mode=0o600):
                request = take_request(self.paths)
                pending = pending_updates(self.paths)
                if pending:
                    result = self._recover_locked(pending, before_start=False)
                    if result or request is None:
                        return result
                if request is None:
                    out("заданий нет")
                    return 0
                core, action = request.get("core"), request.get("action")
                version, reason = request.get("version"), request.get("reason")
                if not request:
                    error = "не удалось прочитать задание обновления ядра"
                elif not isinstance(core, str) or core not in self.cores or action not in ACTIONS:
                    error = "ожидается ядро xray или sing-box и действие update или rollback"
                elif ((version is not None and not isinstance(version, str))
                      or ((action == "update" or version) and parse(version) is None)):
                    error = "версия ядра в задании должна состоять из трёх чисел через точку"
                elif reason is not None and not isinstance(reason, str):
                    error = "причина запуска в задании должна быть строкой"
                elif not _job_queued(self.paths, self.now()):
                    self.paths.cores_request_file.unlink(missing_ok=True)
                    out("срок ожидания задания обновления ядра истёк")
                    return 0
                else:
                    # Отказ обновления уже записан в состояние и журнал задания.
                    self._run_locked(core, action, version or "", reason or "panel")
                    return 0
                self.paths.cores_request_file.unlink(missing_ok=True)
                self.out(f"ошибка: {error}")
                return 2
        except LockTimeout:
            self.out(f"ошибка: {JOB_BUSY}")
            return 1

    def recover(self, core: str | None = None, *, before_start: bool = False) -> int:
        selected = (core,) if core is not None else self.cores
        if core is not None and core not in self.cores:
            self.out("ошибка: ожидается ядро xray или sing-box")
            return 2
        if not any(_pending_update(self.paths, name).exists() for name in selected):
            return 0
        try:
            # Загрузочные юниты обоих ядер могут стартовать одновременно.
            with file_lock(_job_lock(self.paths), timeout=60 if before_start else 0, mode=0o600):
                return self._recover_locked(selected, before_start=before_start)
        except LockTimeout:
            self.out(f"ошибка: {JOB_BUSY}")
            return 1

    def _recover_locked(self, selected: Sequence[str], *, before_start: bool) -> int:
        result = 0
        reason = "boot" if before_start else "recovery"
        for name in selected:
            if _pending_update(self.paths, name).exists():
                result |= self._run_locked(name, "recover", "", reason)
        return result

    def _run_locked(self, core: str, action: str, version: str, reason: str) -> int:
        state = load_state(self.paths)
        state["job"] = {
            "core": core, "action": action, "version": version, "reason": reason,
            "state": "running", "stage": "", "text": "", "started": self.now(), "finished": None,
        }
        self._save(state)
        if action != "recover":
            self.paths.cores_request_file.unlink(missing_ok=True)  # задание взято (take_request)
        ok, text = False, ""
        try:
            if action == "update":
                text = self.update(core, version, reason)
            elif action == "rollback":
                text = self.rollback(core, reason, expected_version=version)
            else:
                text = self._recover_update(core, before_start=reason == "boot")
            ok = True
        except JobError as exc:
            text = str(exc)
        except LockTimeout as exc:
            text = f"{TITLES[core]}: {exc} — идёт применение конфига, повторите позже"
        except Exception as exc:  # итог должен попасть в панель при любом сбое
            self.log.exception("задание %s %s оборвалось", action, core)
            text = f"{TITLES[core]}: задание оборвалось ({exc}) — подробности в журнале xgw-core"
        state = load_state(self.paths)
        job = dict(state.get("job") or {})
        job.update(state="ok" if ok else "failed", stage="", text=text, finished=self.now())
        state["job"] = job
        self._save(state)
        self._event(text)
        (self.log.info if ok else self.log.error)("%s", text)
        self.out(text if ok else f"ошибка: {text}")
        return 0 if ok else 1

    # --- шаги ----------------------------------------------------------------------

    def update(self, core: str, version: str, reason: str) -> str:
        from .xraycore import update as xray_update

        adapter, title = self.cores[core], TITLES[core]
        target = core_dir(self.paths, core)
        prev = prev_dir(self.paths, core)
        staging = target.with_name(target.name + ".new")
        pending = self._require_settled_update(core)
        name = core_bin(self.paths, core).name
        current = adapter.version(target / name)
        wanted = parse(version)
        if current is None:
            raise JobError(f"{title} не установлен — его ставит установка (sudo xgw install)")
        if wanted is None:
            raise JobError(f"версия {title} — три числа через точку, а не «{version}»")
        if wanted == current:
            return f"{title} {version} уже установлен"
        old = version_text(current)

        self._stage(f"скачиваю {title} {version} с GitHub")

        def fetch_new(route: dict) -> tuple[str, Path]:
            shutil.rmtree(staging, ignore_errors=True)
            release = adapter.release(version, route)
            return adapter.download(staging, version, release, route)

        try:
            (_tag, new_bin), _way = try_routes(fetch_new, self.ways())
        except BinaryError as exc:
            shutil.rmtree(staging, ignore_errors=True)
            raise JobError(f"{title} {version} не загружен: {exc}. Стоит прежний {old}") from exc

        self._stage(f"проверяю {title} {version} на рабочем конфиге")
        flat_transition = (
            isinstance(adapter, XrayAdapter) and binary.requires_flat_settings(new_bin)
        )
        problem = (adapter.precheck(new_bin, wanted, check_applied=False) if flat_transition
                   else adapter.precheck(new_bin, wanted))
        if problem:
            shutil.rmtree(staging, ignore_errors=True)
            self._reject(core, version, problem)
            raise JobError(f"{title} {version} не подходит — {problem}. Стоит прежний {old}")
        configured = adapter.configured()
        before = adapter.probe() if configured else None

        self._stage(f"ставлю {title} {version} и перезапускаю")
        os.chmod(new_bin, 0o755)
        sync_bundle(staging)
        with file_lock(self.paths.lock_file):
            changes = {}
            if flat_transition:
                try:
                    if adapter.configured() != configured:
                        raise JobError("Xray: применённый конфиг изменился перед обновлением")
                    if configured:
                        changes = xray_update.prepare_transition(self.paths, new_bin)
                except JobError:
                    shutil.rmtree(staging, ignore_errors=True)
                    raise
            # Прежний комплект мог быть установлен до появления журнала обновлений.
            sync_bundle(target)
            # Пока запись существует, .new может содержать последнее рабочее ядро.
            journal = {
                "from": old, "to": version_text(wanted), "phase": "activating",
                "old_inode": target.stat().st_ino, "new_inode": staging.stat().st_ino,
            }
            config_records = {name: change.journal() for name, change in changes.items()}
            if config_records:
                journal["xray_configs"] = config_records
            journal_mode = 0o600 if config_records else 0o644
            atomic_write_json(pending, journal, mode=journal_mode, strict_sync=True)
            try:
                xray_update.apply_transition(changes)
                _exchange_core_dirs(target, staging)
            except OSError as exc:
                xray_update.restore_transition(self.paths, config_records)
                self._finish_update(pending, staging)
                raise JobError(f"файлы {title} не заменены ({exc}). Стоит прежний {old}") from exc
            # После обмена ошибка fsync оставляет журнал и оба комплекта для восстановления.
            sync_directory(target.parent)
            error = self._restart_problem(adapter) if configured else None
        if error is None and before is not None:
            self._stage(f"проверяю запрос через серверы с {title} {version}")
            try:
                error = adapter.verify(before) or None
            except Exception as exc:
                self.log.exception("проверка нового ядра завершилась исключением")
                error = str(exc) or type(exc).__name__

        with file_lock(self.paths.lock_file):
            if error is None:
                journal.update(phase="verified", watch=configured)
                atomic_write_json(pending, journal, mode=journal_mode, strict_sync=True)
                try:
                    self._publish_previous(staging, prev)
                except OSError as exc:
                    journal["phase"] = "activating"
                    atomic_write_json(pending, journal, mode=journal_mode, strict_sync=True)
                    error = f"не удалось сохранить рабочую версию в .prev ({exc})"
            if error is not None:
                self._restore_after_update(core, adapter, configured, old, version, error,
                                           config_records=config_records)
            else:
                sync_directory(target.parent)
                self._accept_update(core, version, old, configured)
                self._finish_update(pending, staging)
        note = ""
        if configured and before is None:
            note = " (запрос через серверы не проверялся: он не проходил и до обновления)"
        elif not configured:
            note = f" ({title} сейчас не запущен: проверены только версия и конфиг)"
        watch = (f" Сутки шлюз следит за ним и вернёт {old} сам, если ядро перестанет отвечать."
                 if configured else "")
        return (f"{title} обновлён: {old} → {version}, проверки пройдены{note}.{watch} Вернуть "
                f"{old} — кнопка «Вернуть {old}» в панели")

    @staticmethod
    def _publish_previous(staging: Path, prev: Path) -> None:
        if prev.exists():
            _exchange_core_dirs(staging, prev)
        else:
            os.replace(staging, prev)

    def _accept_update(self, core: str, version: str, old: str, watch: bool) -> None:
        state = load_state(self.paths)
        state[core] = {
            "accepted": version, "previous": old, "updated": self.now(),
            "watch_until": self.now() + WATCH_SECONDS if watch else 0, "rejected": None,
        }
        save_state(self.paths, state)

    @staticmethod
    def _finish_update(pending: Path, staging: Path) -> None:
        # После записи состояния .new содержит только остаток, который можно убрать при повторе.
        pending.unlink()
        # К моменту уборки восстановление уже не должно ожидать комплект в .new.
        sync_directory(pending.parent)
        shutil.rmtree(staging, ignore_errors=True)

    def _recover_update(self, core: str, *, before_start: bool) -> str:
        from .xraycore import update as xray_update

        title, adapter = TITLES[core], self.cores[core]
        target = core_dir(self.paths, core)
        staging = target.with_name(target.name + ".new")
        pending = _pending_update(self.paths, core)
        name = core_bin(self.paths, core).name
        self._stage(f"восстанавливаю незавершённое обновление {title}")
        # Daemon apply can be waiting for PID1 to start a core under this lock.
        with file_lock(self.paths.lock_file, timeout=0 if before_start else 60):
            journal = _read(pending)
            old, wanted = parse(journal.get("from")), parse(journal.get("to"))
            phase = journal.get("phase", "activating")
            bad_layout = JobError(
                f"{title}: журнал или каталоги незавершённого обновления не совпадают. "
                "Комплекты сохранены, требуется сверка."
            )
            if (
                old is None or wanted is None or old == wanted
                or phase not in ("activating", "verified")
            ):
                raise bad_layout
            old_inode, new_inode = journal.get("old_inode"), journal.get("new_inode")
            config_records = journal.get("xray_configs", {})
            if not isinstance(config_records, dict) or (config_records and core != "xray"):
                raise bad_layout
            if "phase" in journal and any(
                type(inode) is not int or inode <= 0 for inode in (old_inode, new_inode)
            ):
                raise bad_layout
            if phase == "verified" and type(journal.get("watch")) is not bool:
                raise bad_layout

            def matches(directory: Path, version: tuple[int, int, int], inode: int | None) -> bool:
                return ((directory / name).is_file()
                        and (inode is None or directory.stat().st_ino == inode)
                        and adapter.version(directory / name) == version)

            old_text, wanted_text = version_text(old), version_text(wanted)
            if phase == "verified":
                prev = prev_dir(self.paths, core)
                if not matches(target, wanted, new_inode):
                    raise bad_layout
                self._precheck_recovery(adapter, target / name, wanted, title)
                if matches(staging, old, old_inode):
                    self._publish_previous(staging, prev)
                elif not matches(prev, old, old_inode):
                    raise bad_layout
                sync_directory(target.parent)
                self._accept_update(core, wanted_text, old_text, journal["watch"])
                self._finish_update(pending, staging)
                return f"{title}: завершено проверенное обновление {old_text} → {wanted_text}"

            if matches(target, wanted, new_inode) and matches(staging, old, old_inode):
                self._precheck_recovery(adapter, staging / name, old, title)
                _exchange_core_dirs(target, staging)
            elif matches(target, old, old_inode) and matches(staging, wanted, new_inode):
                self._precheck_recovery(adapter, target / name, old, title)
            else:
                raise bad_layout

            sync_directory(target.parent)
            xray_update.restore_transition(self.paths, config_records)
            error = (self._restart_problem(adapter)
                     if not before_start and adapter.configured() else None)
            if error is not None:
                raise JobError(f"{title} {old_text} на месте, но не поднимается ({error}). "
                               "Журнал и оба комплекта сохранены.")
            state = load_state(self.paths)
            entry = dict(_core_state(state, core))
            entry.update(accepted=old_text, rejected={
                "version": wanted_text, "reason": "обновление прервано", "at": self.now(),
                "kind": "check",
            })
            state[core] = entry
            save_state(self.paths, state)
            self._finish_update(pending, staging)
            return f"{title}: после прерывания обновления возвращён {old_text}"

    @staticmethod
    def _precheck_recovery(
        adapter: Adapter, binary_path: Path, version: tuple[int, int, int], title: str,
    ) -> None:
        problem = adapter.precheck(binary_path, version)
        if problem:
            raise JobError(f"{title}: восстановление не прошло проверку конфига ({problem}). "
                           "Журнал и оба комплекта сохранены.")

    def _restore_after_update(
        self, core: str, adapter: Adapter, configured: bool, old: str, version: str, error: str,
        *, config_records: dict,
    ) -> None:
        from .xraycore import update as xray_update

        title = TITLES[core]
        target = core_dir(self.paths, core)
        staging = target.with_name(target.name + ".new")
        self.log.error("%s %s не прошёл проверку: %s", title, version, error)
        self._stage(f"возвращаю {title} {old}")
        try:
            _exchange_core_dirs(target, staging)
        except OSError as exc:
            self._clear_rollback_state(core)
            raise JobError(
                f"{title} {version} не прошёл проверку ({error}). Обратный обмен не выполнен "
                f"({exc}). Оба комплекта сохранены: {version} в активном каталоге, {old} в "
                f"каталоге .new. Требуется сверить запущенное ядро."
            ) from exc
        sync_directory(target.parent)
        xray_update.restore_transition(self.paths, config_records)
        again = self._restart_problem(adapter) if configured else None
        self._reject(core, version, error, stop_watching=again is not None)
        if again is None:
            self._finish_update(_pending_update(self.paths, core), staging)
        raise JobError(
            f"{title} {version} не прошёл проверку: {error} — возвращён прежний {old}"
            + ("" if again is None else f", но и он не отвечает: {again}")
        )

    def _require_settled_update(self, core: str) -> Path:
        pending = _pending_update(self.paths, core)
        if pending.exists():
            raise JobError(
                f"есть незавершённое обновление {TITLES[core]} ({pending.name}). "
                "Комплекты сохранены, требуется сверка каталогов и запущенного ядра."
            )
        return pending

    def _clear_rollback_state(self, core: str) -> None:
        state = load_state(self.paths)
        entry = dict(_core_state(state, core))
        entry.update(accepted="", previous="", watch_until=0)
        state[core] = entry
        self._save(state)

    def rollback(self, core: str, reason: str, *, expected_version: str = "") -> str:
        adapter, title = self.cores[core], TITLES[core]
        target = core_dir(self.paths, core)
        prev = prev_dir(self.paths, core)
        rejected = target.with_name(target.name + ".new")
        name = core_bin(self.paths, core).name
        cleanup_error = None
        with file_lock(self.paths.lock_file):
            self._require_settled_update(core)
            if not (prev / name).exists():
                raise JobError(f"прежней версии {title} нет — возвращаться не к чему")
            back = adapter.version(prev / name)
            if back is None:
                raise JobError(f"прежний {title} в {prev} не запускается — оставлен текущий")
            if expected_version and parse(expected_version) != back:
                raise JobError(ROLLBACK_CHANGED)
            current = adapter.version(target / name)
            old, now_text = version_text(back), version_text(current) or "?"
            self._stage(f"проверяю прежний {title} {old} на рабочем конфиге")
            problem = adapter.precheck(prev / name, back)
            if problem:
                raise JobError(
                    f"прежний {title} {old} не подходит — {problem}. Оставлен {now_text}",
                )
            configured = adapter.configured()
            self._stage(f"возвращаю {title} {old}")
            try:
                _exchange_core_dirs(target, prev)
            except OSError as exc:
                raise JobError(
                    f"обмен каталогов {title} не выполнен ({exc}). Оставлен {now_text}"
                ) from exc
            error = self._restart_problem(adapter) if configured else None
            if error is not None:
                try:
                    _exchange_core_dirs(target, prev)
                except OSError as exc:
                    self._clear_rollback_state(core)
                    raise JobError(
                        f"прежний {title} {old} не поднялся ({error}). Обратный обмен не выполнен "
                        f"({exc}). Оба комплекта сохранены: {old} в активном каталоге, "
                        f"{now_text} в каталоге .prev. Требуется сверить запущенное ядро."
                    ) from exc
                again = self._restart_problem(adapter)
                raise JobError(
                    f"прежний {title} {old} не поднялся ({error}) — оставлен {now_text}"
                    + ("" if again is None else f", но и он не отвечает: {again}")
                )
            shutil.rmtree(rejected, ignore_errors=True)
            try:
                os.replace(prev, rejected)
            except OSError as exc:
                cleanup_error = exc
            else:
                shutil.rmtree(rejected, ignore_errors=True)
        why = ("новое ядро перестало отвечать во время наблюдения" if reason == "watch"
               else "возвращена прежняя версия")
        state = load_state(self.paths)
        state[core] = {
            "accepted": old, "previous": "", "updated": self.now(), "watch_until": 0,
            "rejected": {
                "version": now_text, "reason": why, "at": self.now(), "kind": "rollback",
            },
        }
        self._save(state)
        if cleanup_error is not None:
            raise JobError(
                f"возвращён {title} {old}, но комплект {now_text} остался "
                f"в каталоге .prev ({cleanup_error})"
            ) from cleanup_error
        if reason == "watch":
            return f"{title} {now_text} перестал отвечать — шлюз вернул прежний {old}"
        return f"{title} {now_text} убран, возвращён прежний {old}"

    def _restart_problem(self, adapter: Adapter) -> str | None:
        try:
            return adapter.restart()
        except Exception as exc:
            self.log.exception("перезапуск ядра завершился исключением")
            return str(exc) or type(exc).__name__

    # --- мелочи ------------------------------------------------------------------

    def _reject(self, core: str, version: str, reason: str, *, stop_watching: bool = False) -> None:
        """Этот выпуск не прошёл проверку на шлюзе — панель покажет почему."""
        state = load_state(self.paths)
        entry = dict(_core_state(state, core))
        entry["rejected"] = {
            "version": version, "reason": reason, "at": self.now(), "kind": "check",
        }
        if stop_watching:
            entry["watch_until"] = 0
        state[core] = entry
        save_state(self.paths, state)

    def _stage(self, text: str) -> None:
        self.log.info("%s", text)
        state = load_state(self.paths)
        job = state.get("job")
        if isinstance(job, dict):
            job["stage"] = text
            self._save(state)

    def _save(self, state: dict) -> None:
        try:
            save_state(self.paths, state)
        except OSError as exc:
            self.log.error("cores.json не записан: %s", exc)

    def _event(self, text: str) -> None:
        try:
            store = Store(self.paths.db_file)
            try:
                store.add_event("cores", text)
            finally:
                store.close()
        except Exception as exc:  # событие не важнее самого задания
            self.log.error("событие не записано: %s", exc)


def run_request(
    cfg: Config, paths: Paths, *, logger=None, out=print, job: Job | None = None,
) -> int:
    """`xgw cores run-job` — то, что выполняет служба xgw-core по заданию демона."""
    return (job or Job(cfg, paths, logger=logger, out=out)).run_request(out)

