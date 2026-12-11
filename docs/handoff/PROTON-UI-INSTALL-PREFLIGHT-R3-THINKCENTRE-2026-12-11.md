# ThinkCentre · Proton · высота описания и репетиция выпуска

На `165b8091` текст FreePool визуально читался, но область подписи заходила на вкладки. Одна и та же проверка падала в X11 и offscreen. Установка прошла 141/141, упаковка — 28/28. Комплект фактически установленного пакета и прежний `xgw.service` сохранены, сравнение архива с файлами шлюза прошло. [Отчёт R2](https://github.com/1521572-lang/xgw/blob/bab493155839edbe1b79bef9848dca82a69e6e8e/docs/reports/2026-12-10T2356Z_proton-ui-install-preflight-r2.md)

При расчёте `heightForWidth()` Qt учитывает прежнюю минимальную высоту `QLabel`. Кандидат сбрасывает её перед измерением и задаёт высоту по текущим переносам. Проверка зазора до вкладок сохранена. Дополнительно тест возвращает ширину с 200 на 280 px и проверяет, что длинное и короткое описания занимают соответствующую высоту. [Исходный код QLabel](https://codebrowser.dev/qt6/qtbase/src/widgets/widgets/qlabel.cpp.html#_ZNK6QLabel14heightForWidthEi)

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-ui-install-preflight-r3-2026-12-11-fb0674ca` |
| Кандидат | `fb0674caa6aede84540bd91fc1261915e243e9f5` |
| Родитель и предок бандла | `be71aa4b1c2922d37a9bc09cf27d4fb9bae981f8` |
| Ветка бандла | `refs/heads/test/proton-ui-install-preflight-r3-20261211` |
| SHA-256 бандла | `c11da365089ffdb33f076f42591ab2b96269ff5aff86887571a824aaf0d8031d` |
| База отката в VM | `c1900dc8fe0f7188be139e105c0a58c6f50fdc4c` |

## A. Закрепление

Запустите A–C в одном сеансе Bash в одноразовой Ubuntu 24.04 amd64 от обычного пользователя. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest, PyQt6 и QtSvg. Подготовьте Xvfb с XCB и те же сборочные зависимости, что в R2.

~~~bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=be71aa4b1c2922d37a9bc09cf27d4fb9bae981f8
candidate=fb0674caa6aede84540bd91fc1261915e243e9f5
ref=refs/heads/test/proton-ui-install-preflight-r3-20261211
card=docs/handoff/PROTON-UI-INSTALL-PREFLIGHT-R3-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-proton-ui-install-preflight-r3.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-ui-preflight-r3.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' c11da365089ffdb33f076f42591ab2b96269ff5aff86887571a824aaf0d8031d \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -c http.version=HTTP/1.1 -C "$work/git" fetch --depth=1 --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Qt, установочные контракты и новый архив

Подтвердите обе темы, ширины 280 и 200 px, зазор перед вкладками и высоту после возврата к широкому или короткому описанию. Просмотрите `sidebar-note-*.png`. Сохраните логи и JUnit каждой фазы до перехода к репетиции. Четыре профильные проверки установки покрывают манифест Proton, отказ при повреждённом Python и порядок активации комплекта.

~~~bash
export PYTHONPATH="$PWD/src:$PWD"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    timeout -k 5s "$limit" "$@" >"$work/$label.log" 2>&1 || rc=$?
    tail -n 50 "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
suite() {
    local label=$1 limit=$2
    shift 2
    phase "$label" "$limit" env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN \
        XGW_ROOT="$work/root-$label" QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        "$TEST_PY" -B -m pytest -o addopts= -o faulthandler_timeout=90 -p no:cacheprovider \
        -vv -rs --tb=short --durations=25 --basetemp "$work/pytest-$label" \
        --junitxml="$work/$label.xml" "$@"
}
mkdir "$work/screens"
phase X11_DESKTOP 360s xvfb-run -a -s '-screen 0 1600x1000x24' \
    env QT_QPA_PLATFORM=xcb XGW_UI_QT=PyQt6 XGW_ROOT="$work/root-x11" \
    XGW_SIDEBAR_SCREENSHOTS="$work/screens" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
    --basetemp "$work/x11" --junitxml="$work/X11_DESKTOP.xml" \
    tests/test_vpn_ui_window.py -k 'test_sidebar or test_embedded_sections'
suite DESKTOP 480s tests/test_vpn_ui_window.py tests/test_vpn_ui_sidebar.py tests/test_gui_qt.py
suite INSTALL_GUI 360s tests/test_install.py \
    -k 'test_proton_update_uses_manifest or test_reinstall_rejects_invalid_python or test_reinstall_compiles_before_stopping'
suite PACKAGE 360s tests/test_build_release.py tests/test_install_code_readiness.py
phase ARCHIVE 600s "$TEST_PY" -B packaging/build_release.py --output "$work/dist"
if [[ -d "$work/dist" ]]; then
    (cd "$work/dist" && phase SHA256 90s sha256sum --strict -c -- ./*.tar.gz.sha256)
    (cd "$work/dist" && phase ARCHIVE_DIGEST 90s sha256sum -- ./*.tar.gz)
fi
~~~

## C. Повтор установки и отката из проверенного архива

В новом временном префиксе выполните установку с проверкой полного состава и возврат к `c1900dc8`. Сверьте настройки, SQLite, launcher, отпечаток кода и выбор запасного окна.

~~~bash
archive="$work/dist/xgw-0.2.0-linux-x86_64-zapret2.tar.gz"
test -f "$archive"
(cd "$work/dist" && sha256sum --strict -c -- "${archive##*/}.sha256")
mkdir "$work/archive"
tar -xf "$archive" -C "$work/archive"

rollback_vm=c1900dc8fe0f7188be139e105c0a58c6f50fdc4c
git -C "$work/git" -c http.version=HTTP/1.1 fetch --depth=1 --no-tags "$origin" "$rollback_vm"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$rollback_vm"
mkdir "$work/rollback-src"
git -C "$work/git" archive "$rollback_vm" | tar -xf - -C "$work/rollback-src"
"$TEST_PY" -I -B - "$work" <<'PYTHON'
import runpy
import sys
from pathlib import Path

directory = Path(sys.argv[1])
source = directory / "rollback-src"
runpy.run_path(str(source / "packaging/build_release.py"))["stage_sources"](
    source, directory / "rollback-payload",
)
PYTHON

cat >"$work/rehearse.py" <<'PYTHON'
import contextlib
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

from docs.helpers.install_code_readiness import readiness
from xgw.paths import Paths
from xgw.store import Store

work = Path(sys.argv[1])
candidate = work / "archive/xgw"
baseline = work / "rollback-payload"
prefix = work / "rehearsal-root"
paths = Paths(root=prefix)
paths.ensure()
settings = {paths.config_file: b"[free_pool]\nmode = \"observe\"\n", paths.etc / "panel.json": b"{}\n"}
for path, value in settings.items():
    path.write_bytes(value)
with contextlib.closing(Store(paths.db_file)) as store:
    store.set_meta("proton-rehearsal", "present")

installer = """
import sys
from pathlib import Path
from xgw.config import Config
from xgw.install import Installer
from xgw.paths import Paths

source, prefix = map(Path, sys.argv[1:])
assert prefix.is_absolute() and prefix != Path("/")
Installer(Config(), Paths(root=prefix), source_root=source)._code()
"""

def install(tree):
    env = {**os.environ, "PYTHONPATH": str(tree / "src"), "XGW_ROOT": str(prefix)}
    subprocess.run([sys.executable, "-B", "-P", "-c", installer, str(tree), str(prefix)],
                   env=env, cwd=work, timeout=130, check=True)

def assert_payload(state):
    result = readiness(baseline, candidate, prefix)
    assert result["state"] == state and not any(result[k] for k in ("missing", "extra", "drift")), result
    assert {path: path.read_bytes() for path in settings} == settings
    with contextlib.closing(sqlite3.connect(paths.db_file.as_uri() + "?mode=ro", uri=True)) as db:
        assert db.execute("PRAGMA quick_check").fetchall() == [("ok",)]
    with contextlib.closing(Store(paths.db_file, read_only=True)) as store:
        assert store.get_meta("proton-rehearsal") == "present"

def gui_stamp():
    script = """
import sys
sys.path.insert(0, sys.argv[1])
from xgw.gui.app import code_stamp
print(code_stamp())
"""
    return subprocess.check_output(
        [sys.executable, "-I", "-B", "-c", script, str(paths.lib_dir)], text=True, timeout=15,
    ).strip()

def gui_preference(value):
    config = work / "desktop-config"
    env = {**os.environ, "XDG_CONFIG_HOME": str(config), "XGW_ROOT": str(prefix)}
    subprocess.run([str(paths.launcher), "gui", "--set-default", value],
                   env=env, cwd=work, timeout=15, check=True)
    assert (config / "xgw/gui-backend").read_text().strip() == value

install(baseline)
assert_payload("BASELINE")
baseline_stamp = gui_stamp()
launcher = paths.launcher.read_bytes()
install(candidate)
assert_payload("CANDIDATE")
assert gui_stamp() != baseline_stamp and paths.launcher.read_bytes() == launcher
gui_preference("builtin")
gui_preference("proton")
print("INSTALL_AND_GUI_FALLBACK=PASS", flush=True)

install(baseline)
assert_payload("BASELINE")
assert gui_stamp() == baseline_stamp and paths.launcher.read_bytes() == launcher
print("ROLLBACK=PASS SETTINGS=MATCH DB=OK", flush=True)
PYTHON
phase REHEARSAL 600s env PYTHONPATH="$PWD:$PWD/src" "$TEST_PY" -B -P "$work/rehearse.py" "$work"
~~~


## Отчёт и рабочее окно

Опубликуйте `<UTC>_proton-ui-install-preflight-r3.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, SHA-256 собранного архива, число проверок и пропусков, результаты визуальной сверки и репетиции. Укажите, пригоден ли проверенный архив фактического пакета из R2 для восстановления прежних файлов и юнита. Если с момента его снятия рабочий состав изменился, отметьте это в отчёте. Хостовые файлы, скриншоты, хэши настроек и журналы оставьте внутри стенда. Рабочая установка и слияние выполняются по отдельному этапу после отчёта.
