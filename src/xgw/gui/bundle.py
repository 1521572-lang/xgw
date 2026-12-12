"""Install the pinned Proton UI next to the XGW modules in the same staged release."""

from __future__ import annotations

import shutil
from pathlib import Path

MANIFEST = Path(__file__).with_name("proton-files.txt")
REQUIRED_FILES = {"main_xgw.py", "views/main_window.py", "qt.py", "xgw/backend.py",
                  "xgw/locations.py", "assets/LICENSE.txt", "assets/NOTICE.md"}


def source_files(source: Path) -> dict[Path, Path]:
    """Check the manifest and its files before touching the target."""
    if source.is_symlink() or not source.is_dir():
        raise OSError(f"Нет каталога комплекта Proton UI: {source}")
    names = MANIFEST.read_text(encoding="utf-8").splitlines()
    missing = REQUIRED_FILES.difference(names)
    if missing:
        raise OSError(f"Неполный манифест Proton UI: {', '.join(sorted(missing))}")
    root = source.resolve()
    files = {}
    for name in names:
        relative = Path(name)
        if (not name or relative.is_absolute() or relative.as_posix() != name
                or ".." in relative.parts or "\\" in name):
            raise OSError(f"Недопустимый путь в манифесте Proton UI: {name}")
        if relative in files:
            raise OSError(f"Повтор пути в манифесте Proton UI: {name}")
        origin = source / relative
        if origin.resolve() != root / relative or not origin.is_file():
            raise OSError(f"Отсутствует файл Proton UI или обнаружена ссылка: {origin}")
        files[relative] = origin
    return files


def copy_to_stage(source: Path, stage: Path) -> None:
    """Copy only declared regular files; fail before publication on incomplete input."""
    for relative, origin in source_files(source).items():
        target = stage / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin, target)


def import_root() -> Path | None:
    """A staged system installation or an unpacked src-layout checkout; wheels use sys.path."""
    package = Path(__file__).resolve().parents[1]
    installed = package / "_desktop"
    if installed.is_dir():
        return installed
    if package.parent.name == "src" and (package.parents[1] / "vpn_ui").is_dir():
        return package.parents[1]
    return None
