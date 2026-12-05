"""Проверка и установка готового nfqws2 из дистрибутива, без загрузок и запуска служб."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import stat
import tempfile
from pathlib import Path, PurePosixPath

VERSION = "1.0.8"
COMMIT = "93fbe9af8110107f44b70dba1ee956a0902f65b6"
RELATIVE = Path("zapret2") / VERSION
RUNTIME_PACKAGES = ("liblua5.4-0", "libnetfilter-queue1", "libnfnetlink0", "libmnl0", "zlib1g")


def validate(directory: Path) -> dict:
    """Манифест проверяет целостность комплекта; доверие к издателю — доверие дистрибутиву."""
    root_mode = directory.lstat().st_mode
    if stat.S_ISLNK(root_mode):
        raise ValueError("zapret2: ссылка вместо комплекта")
    if not stat.S_ISDIR(root_mode):
        raise ValueError("zapret2: комплект должен быть каталогом")
    manifest = directory / "bundle.json"
    manifest_mode = manifest.lstat().st_mode
    if stat.S_ISLNK(manifest_mode):
        raise ValueError("zapret2: ссылка вместо манифеста")
    if not stat.S_ISREG(manifest_mode):
        raise ValueError("zapret2: манифест должен быть обычным файлом")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or data.get("version") != VERSION or data.get("commit") != COMMIT
            or data.get("machine") != platform.machine()
            or data.get("system") != "Linux"):
        raise ValueError("zapret2: версия или архитектура комплекта не подходит")
    files = data.get("files", {})
    required = {"nfqws2", "lua/zapret-lib.lua", "lua/zapret-antidpi.lua", "LICENSE.txt"}
    if not isinstance(files, dict) or not required <= files.keys():
        raise ValueError("zapret2: неполный комплект")
    actual = set()
    for path in directory.rglob("*"):
        if path == manifest:
            continue
        mode = path.lstat().st_mode
        if stat.S_ISLNK(mode):
            raise ValueError("zapret2: ссылки в комплекте запрещены")
        if stat.S_ISREG(mode):
            actual.add(path.relative_to(directory).as_posix())
        elif not stat.S_ISDIR(mode):
            raise ValueError("zapret2: в комплекте допустимы только обычные файлы и каталоги")
    if actual != set(files):
        raise ValueError("zapret2: состав комплекта изменён")
    for name, digest in files.items():
        rel = PurePosixPath(name)
        if rel.is_absolute() or ".." in rel.parts or "\\" in name:
            raise ValueError("zapret2: недопустимый путь")
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != digest:
            raise ValueError("zapret2: контрольная сумма не совпала")
    return data


def check_install_target(opt: Path, manifest: dict) -> Path | None:
    """Проверить совместимость существующего места установки только чтением."""
    target = opt / RELATIVE
    if opt.is_symlink() or target.parent.is_symlink():
        raise ValueError("zapret2: каталог установки является ссылкой")
    if any(path.exists() and not path.is_dir() for path in (opt, target.parent)):
        raise ValueError("zapret2: место установки должно быть каталогом")
    if target.exists() or target.is_symlink():
        if validate(target) != manifest:
            raise ValueError("zapret2: установлен другой комплект этой версии")
        return target
    return None


def install(source: Path, opt: Path) -> Path:
    """Новая версия ставится атомарно; существующий отличный комплект не перезаписывается."""
    manifest = validate(source)
    installed = check_install_target(opt, manifest)
    if installed is not None:
        return installed
    target = opt / RELATIVE
    parent = target.parent
    parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".stage-", dir=parent))
    try:
        shutil.copytree(source, stage, dirs_exist_ok=True)
        validate(stage)
        for path in [stage, *stage.rglob("*")]:
            path.chmod(0o755 if path.is_dir() or path.name == "nfqws2" else 0o644)
        os.replace(stage, target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return target
