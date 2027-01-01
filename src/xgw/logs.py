"""`xgw logs` — журнал служб XGW; `--export` — архив для разбора без секретов.

Всё, что попадает в архив, проходит через masking.mask_text: UUID остаются
последними четырьмя символами, пароли, ключи и токены превращаются в «***», от
URL подписок остаётся домен, от ссылок серверов — схема.
"""

from __future__ import annotations

import contextlib
import datetime
import errno
import io
import json
import math
import os
import platform
import subprocess
import sys
import tarfile
import time
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path

from . import __version__, cores, engine, masking
from .config import Config
from .generator import validate
from .install import UNITS
from .net import cmd, nft
from .paths import Paths
from .store import Store
from .xraycore import binary

EXPORT_LINES = 5000
TAIL_BYTES = 4 * 1024 * 1024  # сколько читать с конца файла журнала
SHUTDOWN_MAX_LINES = 1000
SHUTDOWN_QUERY_TIMEOUT = 15
SHUTDOWN_PHASES = (
    "finish_tick", "cancel_provider_dns", "retire_desync", "background", "usage", "diary", "store",
    "status_page", "final_desync", "net_events", "panel",
)


def journal_args(lines: int, *, follow: bool = False) -> list[str]:
    args = ["journalctl", "--no-pager", "-o", "short-iso", "-n", str(lines)]
    for unit in (*UNITS, cores.UNIT, *(cores.boot_unit(core) for core in cores.CORES)):
        args += ["-u", unit]
    if follow:
        args.append("-f")
    return args


def show(lines: int, follow: bool, paths: Paths | None = None) -> int:
    """Печатает журнал как есть: секреты замаскированы ещё при записи."""
    try:
        return subprocess.call(journal_args(lines, follow=follow))
    except FileNotFoundError:
        print("ошибка: journalctl не найден — журнал ведёт systemd", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 0


def shutdown_journal_args(
    lines: int, *, since: str | None = None, invocation_id: str | None = None,
) -> list[str]:
    args = [
        "journalctl", "--no-pager", "--reverse", "--output=json",
        "--output-fields=MESSAGE,__REALTIME_TIMESTAMP", "--case-sensitive=yes",
        r"--grep=(^|[[:space:]])shutdown=\{",
        "--lines", str(min(max(1, lines), SHUTDOWN_MAX_LINES)),
    ]
    if since is not None:
        args.append(f"--since={since}")
    if invocation_id is not None:
        args.append(f"_SYSTEMD_INVOCATION_ID={invocation_id}")
    return [*args, "_SYSTEMD_UNIT=xgw.service"]


def _valid_seconds(value: object) -> bool:
    return (type(value) in (int, float) and 0 <= value <= sys.maxsize
            and math.isfinite(value))


def _shutdown_record(line: str) -> dict:
    row = json.loads(line)
    if not isinstance(row, dict):
        raise ValueError("journal entry is not an object")
    message = row.get("MESSAGE")
    stamp = row.get("__REALTIME_TIMESTAMP")
    if not isinstance(message, str) or not isinstance(stamp, str):
        raise ValueError("journal entry has no timestamp or message")
    prefix, separator, payload = message.partition("shutdown=")
    if not separator or (prefix and not prefix[-1].isspace()):
        raise ValueError("not a shutdown message")
    entry = json.loads(payload)
    if not isinstance(entry, dict):
        raise ValueError("shutdown entry is not an object")
    outcome, total, durations = entry.get("result"), entry.get("total_s"), entry.get("phases_s")
    if outcome not in ("complete", "error") or not _valid_seconds(total):
        raise ValueError("invalid shutdown result")
    if not isinstance(durations, dict):
        raise ValueError("invalid shutdown phases")
    phases = {name: durations[name] for name in SHUTDOWN_PHASES if name in durations}
    if not all(_valid_seconds(value) and value <= total for value in phases.values()):
        raise ValueError("invalid shutdown duration")
    failed = entry.get("failed_phases")
    if failed is not None and (
        not isinstance(failed, list)
        or any(not isinstance(name, str) or name not in phases for name in failed)
        or (failed and outcome == "complete")
    ):
        raise ValueError("invalid shutdown failures")
    seconds, micros = divmod(int(stamp), 1_000_000)
    at = datetime.datetime.fromtimestamp(seconds, datetime.UTC).replace(microsecond=micros)
    return {"at_utc": at.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "result": outcome, "total_s": total, "phases_s": phases, "failed_phases": failed}


def show_shutdown(
    lines: int, *, as_json: bool = False, since: str | None = None,
    invocation_id: str | None = None,
) -> int:
    """Show only structured shutdown entries from the XGW unit."""
    try:
        proc = subprocess.run(
            shutdown_journal_args(lines, since=since, invocation_id=invocation_id),
            capture_output=True, text=True, encoding="utf-8", check=False,
            timeout=SHUTDOWN_QUERY_TIMEOUT,
            env={**os.environ, "LC_ALL": "C"},
        )
    except subprocess.TimeoutExpired:
        print(f"ошибка: поиск в журнале превысил {SHUTDOWN_QUERY_TIMEOUT} с. "
              "Сузьте период параметром --since.", file=sys.stderr)
        return 1
    except FileNotFoundError:
        print("ошибка: journalctl не найден в PATH", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"ошибка: не удалось запустить journalctl (errno={exc.errno})", file=sys.stderr)
        return 1
    except UnicodeError:
        print("ошибка: вывод journalctl содержит некорректный UTF-8", file=sys.stderr)
        return 1
    no_entries = proc.stdout.strip() in ("", "-- No entries --")
    if (proc.returncode not in (0, 1) or (proc.returncode == 1 and not no_entries)
            or (no_entries and proc.stderr.strip())):
        print(f"ошибка: журнал остановок XGW не прочитан (код journalctl {proc.returncode}). "
              "Проверьте права чтения журнала и формат --since.", file=sys.stderr)
        return 1

    records, skipped = [], 0
    for line in proc.stdout.splitlines():
        if not line.strip() or line.strip() == "-- No entries --":
            continue
        try:
            records.append(_shutdown_record(line))
        except (ValueError, OSError, OverflowError, RecursionError):
            skipped += 1
    if as_json:
        print(json.dumps({"records": records, "skipped": skipped}, allow_nan=False))
        return 0
    if not records:
        print("В доступном журнале нет замеров остановки XGW.")
    for row in records:
        result = "завершено" if row["result"] == "complete" else "со сбоями"
        print(f"{row['at_utc']}  {result}  {row['total_s']:.3f} с")
        if row["phases_s"]:
            phases = (f"{name}={spent:.3f}" for name, spent in row["phases_s"].items())
            print("  " + "  ".join(phases))
        if row["failed_phases"]:
            print("  Сбои в фазах " + ", ".join(row["failed_phases"]))
    if skipped:
        print(f"Пропущено неподходящих записей: {skipped}", file=sys.stderr)
    return 0


def known_secrets(cfg: Config | None, paths: Paths) -> set[str]:
    """Секреты, которые регулярками не распознать: пароли серверов, токены, заголовки."""
    secrets: set[str] = set()
    if cfg is not None:
        secrets.update(engine.config_secrets(cfg))
    for path in (paths.xray_config_file, paths.last_good_file, paths.pending_config_file,
                 paths.generated_config_file, paths.singbox_config_file,
                 paths.singbox_last_good_file, paths.singbox_pending_file):
        loaded = engine.read_json(path)
        if loaded is not None:
            secrets.update(masking.collect_secrets(loaded))
    for token_file in (paths.status_token_file, paths.panel_token_file):
        with contextlib.suppress(OSError):
            secrets.add(token_file.read_text(encoding="ascii").strip())
    return {secret for secret in secrets if len(secret) >= 4}


def sudo_owner(environ: Mapping[str, str] | None = None) -> tuple[int, int] | None:
    """Кто запустил команду через sudo: (uid, gid) из SUDO_UID и SUDO_GID. None — запуск не
    от root или не через sudo. Без SUDO_GID группа не меняется (-1)."""
    environ = os.environ if environ is None else environ
    if not hasattr(os, "geteuid") or os.geteuid() != 0:
        return None
    uid, gid = environ.get("SUDO_UID", ""), environ.get("SUDO_GID", "")
    if not uid.isdigit() or int(uid) == 0:
        return None
    return int(uid), int(gid) if gid.isdigit() else -1


def export(
    cfg: Config | None,
    paths: Paths,
    out_path: Path,
    *,
    config_path: Path | None = None,
    runner: cmd.Runner = cmd.run,
    diag_text: Callable[[], str] | None = None,
    lines: int = EXPORT_LINES,
    owner: tuple[int, int] | None = None,
) -> list[str]:
    """Собирает архив; возвращает имена вложенных файлов. owner — (uid, gid) пользователя,
    которому отдать архив (sudo_owner): иначе под sudo он root'овский, с правами 0600, и
    пользователь без sudo его не прочитает. Существующий out_path — FileExistsError ещё до
    сбора: журнал и diag собираются не мгновенно (окончательно путь проверяет write_archive)."""
    if os.path.lexists(out_path):
        raise FileExistsError(errno.EEXIST, "файл уже существует", str(out_path))
    secrets = known_secrets(cfg, paths)

    def clean(text: str) -> str:
        return masking.mask_text(text, secrets)

    def command(argv: list[str]) -> str:
        try:
            return runner(argv, timeout=60.0)
        except cmd.CommandError as exc:
            return f"# {exc}\n"

    members: dict[str, str] = {}
    members["journal.txt"] = clean(command(journal_args(lines)))
    xray_bin = validate.find_xray(None, paths)
    version = binary.installed_version(xray_bin) if xray_bin else None
    members["versions.txt"] = "\n".join([
        f"xgw {__version__}",
        "xray " + (".".join(map(str, version)) if version else "не найден"),
        f"python {platform.python_version()}",
        f"система {platform.platform()}",
        f"собрано {time.strftime('%Y-%m-%d %H:%M:%S %z')}",
    ]) + "\n"
    try:
        members["config.toml"] = clean(
            (config_path or paths.config_file).read_text(encoding="utf-8", errors="replace")
        )
    except OSError as exc:
        members["config.toml"] = clean(f"# не прочитан: {exc}\n")
    for name, path in (
        ("status.json", paths.status_file),
        # Обновление ядер из панели: принятые версии, итог задания, что нашлось на GitHub.
        ("cores.json", paths.cores_state_file),
        ("cores-check.json", paths.cores_check_file),
    ):
        try:
            members[name] = clean(path.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
    applied = engine.read_json(paths.xray_config_file)
    if applied is not None:
        masked = masking.mask_obj(_mask_secret_fields(applied), secrets)
        members["xray-config.json"] = json.dumps(masked, ensure_ascii=False, indent=2) + "\n"
    applied_singbox = engine.read_json(paths.singbox_config_file)
    if applied_singbox is not None:
        masked = masking.mask_obj(_mask_secret_fields(applied_singbox), secrets)
        members["singbox-config.json"] = json.dumps(masked, ensure_ascii=False, indent=2) + "\n"
    if paths.db_file.exists():
        try:
            store = Store(paths.db_file, read_only=True)
            try:
                members["state.json"] = clean(store.dump_state()) + "\n"
            finally:
                store.close()
        except Exception as exc:
            members["state.json"] = clean(f"# состояние не прочитано: {exc}\n")
    members["network.txt"] = clean("".join(
        f"$ {' '.join(argv)}\n{command(argv)}\n"
        for argv in (
            ["ip", "-br", "addr"], ["ip", "rule", "show"],
            ["ip", "route", "show", "table", "all"],
            ["nft", "list", "table", "ip", nft.TABLE],
            ["nft", "list", "table", "ip6", nft.TABLE6],
            ["systemctl", "--no-pager", "status", *UNITS],
        )
    ))
    if diag_text is not None:
        try:
            members["diag.txt"] = clean(diag_text()) + "\n"
        except Exception as exc:
            members["diag.txt"] = clean(f"# diag не выполнен: {exc}\n")

    write_archive(out_path, members.items(), owner=owner)
    return sorted(members)


def _mask_secret_fields(obj: object) -> object:
    """Значения секретных полей конфига Xray — «***» целиком, а не только известные."""
    if isinstance(obj, dict):
        return {
            key: (masking.mask_uuid(value) if key == "id" and isinstance(value, str)
                  else "***" if key in masking.SECRET_KEYS and isinstance(value, str)
                  else _mask_secret_fields(value))
            for key, value in obj.items()
        }
    if isinstance(obj, list):
        return [_mask_secret_fields(item) for item in obj]
    return obj


def write_archive(
    out_path: Path, members: Iterable[tuple[str, str]], *, owner: tuple[int, int] | None = None,
) -> None:
    """tar.gz с правами 0600: в журнале остаются адреса серверов и имена устройств.

    owner — (uid, gid): архив отдаётся этому пользователю, и файлы в нём записаны на него же
    (распакованные root'ом, они тоже достанутся ему); права остаются 0600.

    Файл всегда создаётся новый: существующий путь или символическая ссылка — FileExistsError,
    и тот файл не меняется. Под sudo опечатка в --out иначе молча затёрла бы чужой файл, хоть
    /etc/xgw/config.toml, и отдала бы его пользователю. Недописанный архив удаляется."""
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_BINARY", 0)
    fd = os.open(out_path, flags, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            if owner is not None:
                os.fchown(handle.fileno(), *owner)
            with tarfile.open(fileobj=handle, mode="w:gz") as archive:
                now = time.time()
                for name, text in members:
                    data = text.encode("utf-8")
                    info = tarfile.TarInfo(f"xgw-logs/{name}")
                    info.size = len(data)
                    info.mtime = now
                    info.mode = 0o600
                    if owner is not None:
                        info.uid = owner[0]
                        info.gid = max(owner[1], 0)
                    archive.addfile(info, io.BytesIO(data))
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(out_path)  # создан здесь же (O_EXCL): чужого файла это не тронет
        raise
