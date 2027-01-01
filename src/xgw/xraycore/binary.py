"""Загрузка официального Xray-core с GitHub и проверка установленной версии.

Версия не ниже 25.7.23 (поле httpMethod и дочитывание тела при GET);
SHA-256 сверяется с .dgst, хешем из GitHub API при наличии и закреплённым
хешем для проверенных выпусков на Linux.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
import zlib
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from .. import fetch
from ..config import XRAY_VERSION as PINNED_VERSION

RELEASES_API = "https://api.github.com/repos/XTLS/Xray-core/releases"
MIN_VERSION = (25, 7, 23)
_MAX_EXTRACTED_BYTES = 128 * 1024 * 1024
# Ошибка Xray #7599, добавленная после удаления вложенных выходов в #7505.
_FLAT_SETTINGS_MARKER = b'SOCKS outbound "settings.servers"'
PINNED_SHA256 = {
    ("linux", "x86_64"): "b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82",
    ("linux", "aarch64"): "64ed6858982a7f5eb85d88b811089063bd4f17561f4c8f44e0f1dc8e6f6430be",
}

REVIEWED_SHA256 = {
    PINNED_VERSION: PINNED_SHA256,
    "26.10.21": {
        ("linux", "x86_64"): "0eec3ed4163c273d8c8bf821f7d219e257921cf584aa3fb970715e458e631978",
        ("linux", "aarch64"): "d1304946c486d98e6b886e9b931eaaaebb23835b30e217638037b7f2721d4e9c",
    },
}

_ASSETS = {
    ("linux", "x86_64"): ("xray-linux-64.zip", "x-ray-linux-64.zip"),
    ("linux", "aarch64"): ("xray-linux-arm64-v8a.zip",),
}


class BinaryError(Exception):
    pass


@dataclass
class Release:
    tag: str
    assets: dict[str, str]
    digests: dict[str, str] = field(default_factory=dict)


def parse_version(text: str) -> tuple[int, int, int]:
    clean = text.strip().lstrip("vV")
    numbers: list[int] = []
    for part in clean.split(".")[:3]:
        match = re.match(r"\d+", part)
        if not match:
            raise BinaryError(f"не разобрать версию: {text}")
        numbers.append(int(match.group(0)))
    while len(numbers) < 3:
        numbers.append(0)
    return (numbers[0], numbers[1], numbers[2])


def require_release_version(version: str, tag: str) -> None:
    """Не начинать загрузку файлов, если метаданные относятся к другому выпуску."""
    expected = version.strip().lower().removeprefix("v")
    actual = tag.strip().lower().removeprefix("v")
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,2}", expected) is None or actual != expected:
        raise BinaryError("тег GitHub не совпал с запрошенной версией")


def version_ok(text: str) -> bool:
    try:
        return parse_version(text) >= MIN_VERSION
    except BinaryError:
        return False


def min_version_text() -> str:
    return ".".join(map(str, MIN_VERSION))


def installed_version(
    bin_path: Path | str, *, timeout: float = 15.0
) -> tuple[int, int, int] | None:
    """Версия установленного бинарника по `xray version`; None — узнать не удалось.

    Нужна до любой проверки конфига: Xray старше 25.7.23 не знает поля
    httpMethod, молча его игнорирует и проверяет серверы HEAD-запросом —
    `xray run -test` при этом проходит, а «заморозку» шлюз перестаёт видеть.
    """
    try:
        proc = subprocess.run(
            [str(bin_path), "version"], capture_output=True, text=True, timeout=timeout
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    match = re.search(r"\bXray\s+v?(\d+\.\d+(?:\.\d+)?)", proc.stdout or "")
    if not match:
        return None
    try:
        return parse_version(match.group(1))
    except BinaryError:
        return None


def has_string(bin_path: Path | str, needle: bytes, *, chunk: int = 1 << 20) -> bool:
    """Есть ли в бинарнике строка — например, имя поля конфига.

    Xray молча игнорирует незнакомые поля, и `xray run -test` такой конфиг
    принимает; имена полей при этом лежат в бинарнике открытым текстом.
    """
    try:
        return _contains_string(bin_path, needle, chunk=chunk)
    except OSError:
        return False


def _contains_string(bin_path: Path | str, needle: bytes, *, chunk: int = 1 << 20) -> bool:
    tail = b""
    with open(bin_path, "rb") as handle:
        while block := handle.read(chunk):
            window = tail + block
            if needle in window:
                return True
            # Хвост — на случай, если строка легла на границу двух блоков.
            tail = window[-(len(needle) - 1):] if len(needle) > 1 else b""
    return False


@lru_cache(maxsize=8)
def _requires_flat_settings(bin_path: Path, _stamp: tuple[int, ...]) -> bool:
    return _contains_string(bin_path, _FLAT_SETTINGS_MARKER)


def requires_flat_settings(bin_path: Path | None) -> bool:
    """Выбирает формат по бинарнику, включая сборки с прежней строкой версии."""
    if bin_path is None:
        return False
    try:
        info = bin_path.stat()
        return _requires_flat_settings(
            bin_path, (info.st_dev, info.st_ino, info.st_ctime_ns, info.st_mtime_ns, info.st_size),
        )
    except OSError:
        return False


def platform_pair() -> tuple[str, str]:
    if sys.platform == "darwin":
        goos = "darwin"
    else:
        goos = "linux"
    machine = platform.machine().lower() or "x86_64"
    if machine in ("amd64", "x64"):
        machine = "x86_64"
    elif machine == "arm64":
        machine = "aarch64"
    return goos, machine


def pick_asset(release: Release, goos: str, machine: str) -> str | None:
    wanted = _ASSETS.get((goos, machine), ())
    lowered = {name.lower(): name for name in release.assets}
    for candidate in wanted:
        if candidate in lowered:
            return lowered[candidate]
    return None


def get_release(
    version: str,
    *,
    timeout: float = 20.0,
    mark: int | None = None,
    bootstrap: Sequence[str] | None = None,
    proxy: tuple[str, int] | None = None,
) -> Release:
    """Релиз этой версии: config.XRAY_VERSION либо выпуск, который предложила проверка
    обновлений (cores.py). «Последнего» нет: на GitHub это старый стабильный выпуск."""
    if not re.fullmatch(r"[vV]?\d+(\.\d+){0,2}", version.strip()):
        raise BinaryError(f"версия Xray — цифрами, например 26.10.10, а не «{version}»")
    url = f"{RELEASES_API}/tags/v{version.strip().lstrip('vV')}"
    result = fetch.fetch_url(
        url,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "xgw-updater"},
        timeout=timeout,
        retries=1,
        mark=mark,
        bootstrap=bootstrap,
        proxy=proxy,
    )
    if result.status != 200:
        raise BinaryError(f"GitHub API вернул HTTP {result.status}")
    try:
        data = json.loads(result.body.decode("utf-8"))
    except (ValueError, RecursionError) as exc:
        raise BinaryError("GitHub API вернул не JSON") from exc
    if not isinstance(data, dict):
        raise BinaryError("GitHub API вернул неожиданный ответ")
    return release_from_api(data)


def release_assets(data: dict) -> Iterator[tuple[str, str, str]]:
    """Вернуть имя, адрес и digest для файлов из ответа GitHub."""
    assets = data.get("assets")
    if not isinstance(assets, list):
        return
    for asset in assets:
        if not isinstance(asset, dict):
            continue
        name = asset.get("name")
        url = asset.get("browser_download_url")
        digest = asset.get("digest")
        if (
            not isinstance(name, str) or not name.strip()
            or not isinstance(url, str) or not url.strip()
        ):
            continue
        if digest is not None and not isinstance(digest, str):
            continue
        yield name, url, digest or ""


def release_from_api(data: dict) -> Release:
    """Release из одного выпуска в ответе API GitHub (и /tags/…, и списка /releases)."""
    tag = data.get("tag_name")
    assets, digests = {}, {}
    for name, url, digest in release_assets(data):
        assets[name] = url
        digests[name] = digest
    if not isinstance(tag, str) or not tag.strip() or not assets:
        raise BinaryError("в релизе нет тега или файлов")
    return Release(tag=tag, assets=assets, digests=digests)


def expected_sha256(release: Release, name: str, goos: str, machine: str) -> str:
    """Сверить метаданные выпуска с хешем, закреплённым при приёмке Linux-архива."""
    version = release.tag.strip().lower().removeprefix("v")
    pinned = REVIEWED_SHA256.get(version, {}).get((goos, machine), "")
    digest = release.digests.get(name, "")
    if not digest:
        return pinned
    match = re.fullmatch(r"sha256:([0-9a-fA-F]{64})", digest)
    if match is None:
        raise BinaryError("GitHub API вернул неверный формат SHA-256 архива")
    published = match[1].lower()
    if pinned and pinned != published:
        raise BinaryError("SHA-256 архива в GitHub API не совпал с закреплённым в XGW")
    return published


def verify_sha256(data: bytes, dgst_text: str) -> bool:
    """Сверяет SHA-256 со строкой «SHA2-256= …» файла .dgst.

    Берётся именно эта строка: в .dgst есть и SHA2-512, а любые 64 hex-символа
    подряд совпали бы и с половиной чужого хеша.
    """
    digest = hashlib.sha256(data).hexdigest()
    declared = re.findall(
        r"(?im)^\s*SHA(?:2-)?256\s*=\s*([0-9a-f]{64})\s*$", dgst_text
    )
    return {value.lower() for value in declared} == {digest}


def download_release(
    dest_dir: Path,
    version: str,
    *,
    mark: int | None = None,
    bootstrap: Sequence[str] | None = None,
    enforce_min: bool = True,
    release: Release | None = None,
    proxy: tuple[str, int] | None = None,
) -> tuple[str, Path]:
    """Скачивает zip + .dgst, проверяет SHA-256, распаковывает в dest_dir.

    Возвращает (тег релиза, путь к бинарнику). Файлы заменяются переименованием
    в пределах одной файловой системы: работающий xray при этом не мешает
    (запись поверх исполняемого файла дала бы ETXTBSY), а недокачанный
    бинарник на месте рабочего не окажется.
    """
    if release is None:
        release = get_release(version, mark=mark, bootstrap=bootstrap, proxy=proxy)
    if enforce_min and not version_ok(release.tag):
        raise BinaryError(f"версия {release.tag} ниже требуемой v{min_version_text()}")
    require_release_version(version, release.tag)
    goos, machine = platform_pair()
    asset = pick_asset(release, goos, machine)
    if asset is None:
        raise BinaryError(f"для {goos}/{machine} нет подходящего файла в релизе {release.tag}")
    wanted = expected_sha256(release, asset, goos, machine)
    dgst_url = release.assets.get(asset + ".dgst") or release.assets[asset] + ".dgst"

    zip_result = fetch.fetch_url(
        release.assets[asset], mark=mark, bootstrap=bootstrap, timeout=180, retries=1, proxy=proxy
    )
    dgst_result = fetch.fetch_url(
        dgst_url, mark=mark, bootstrap=bootstrap, timeout=30, retries=1, proxy=proxy
    )
    if zip_result.status != 200 or dgst_result.status != 200:
        raise BinaryError(
            f"GitHub не отдал файлы релиза (HTTP {zip_result.status}/{dgst_result.status})"
        )
    if not verify_sha256(zip_result.body, dgst_result.body.decode("utf-8", "replace")):
        raise BinaryError("SHA-256 архива не совпал с .dgst релиза")
    if wanted and hashlib.sha256(zip_result.body).hexdigest() != wanted:
        raise BinaryError("SHA-256 архива не совпал с ожидаемым из XGW или GitHub API")

    dest_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".xgw-xray-", dir=dest_dir) as tmp_dir:
        staging = Path(tmp_dir)
        files = _extract_release(zip_result.body, staging)
        # Бинарник переносится последним: geo-файлы к этому моменту уже на месте.
        try:
            executable = staging / "xray"
            executable.chmod(executable.stat().st_mode | 0o111)
            for name in files:
                os.replace(staging / name, dest_dir / name)
        except OSError as exc:
            raise BinaryError(f"не удалось разместить файлы Xray: {exc}") from exc
    return release.tag, dest_dir / "xray"


def _extract_release(payload: bytes, staging: Path) -> list[str]:
    """Распаковывает известные файлы верхнего уровня в отдельный каталог."""
    required = ("geoip.dat", "geosite.dat", "xray")
    order = ("LICENSE", "README.md", *required)
    members: dict[str, zipfile.ZipInfo] = {}
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            for entry in archive.infolist():
                name = entry.orig_filename
                if name not in order:
                    raise BinaryError(f"неожиданная запись в архиве Xray: {name!r}")
                if name in members:
                    raise BinaryError(f"повтор файла {name} в архиве Xray")
                mode = stat.S_IFMT(entry.external_attr >> 16)
                if mode not in (0, stat.S_IFREG) or entry.external_attr & 0x10:
                    raise BinaryError(f"недопустимый тип файла {name} в архиве Xray")
                members[name] = entry
            missing = [name for name in required if name not in members]
            if missing:
                raise BinaryError(f"в архиве Xray отсутствуют: {', '.join(missing)}")
            if sum(entry.file_size for entry in members.values()) > _MAX_EXTRACTED_BYTES:
                raise BinaryError("превышен допустимый размер распакованного архива Xray")
            files = [name for name in order if name in members]
            for name in files:
                with archive.open(members[name]) as source, (staging / name).open("wb") as target:
                    shutil.copyfileobj(source, target)
    except (OSError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error) as exc:
        raise BinaryError(f"не удалось распаковать архив Xray: {exc}") from exc
    return files
