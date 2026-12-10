# ThinkCentre · Proton · подготовка установки и отката

На `d7a6c071` прошли 346 уникальных проверок без пропусков. Подписи целиком видны при ширине панели 200 и 280 px, Qt Test подтвердил навигацию, Firefox проверил обе темы, фокус и консоль. В отчёте осталось наблюдение о перекрытии строк описания при 280 px. Сверьте его на синтетических данных до выпуска. [Отчёт R3](https://github.com/1521572-lang/xgw/blob/0b823790d47088a55dd0ae722c4f61b2bba7c374/docs/reports/2026-12-10T2155Z_proton-ui-rollout-r3.md)

Эта карточка проверяет установку и возврат в префиксе VM и собирает данные о рабочем шлюзе для этапа 4. Синтетическая база отката `c1900dc8` соответствует рабочей линии разработки перед переносом Proton. Для установки на шлюз нужен комплект его фактической исходной версии. [План внедрения](https://github.com/1521572-lang/xgw/blob/0fc205fb92afdd62ec47b83016cbc1e36729a255/docs/handoff/PROTON-WINDOWS-UI-ROLLOUT-2026-12-10.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-ui-install-preflight-2026-12-11-d7a6c071` |
| Кандидат | `d7a6c07129da375c8a7202b927a72c8a30e3cb2b` |
| Родитель и предок бандла | `d25e7d9bf35f1d1f7f4ff1ed249390c552519d39` |
| Ветка бандла | `refs/heads/test/proton-ui-rollout-r3-20261211` |
| SHA-256 бандла | `383777dcf283e0c6592bf976b867519599ed4ba59aaa643840e000e8cb652f6e` |
| SHA-256 архива в R3 | `2b4b1ec29679c3ed013c23e484858b159313fe58b8b3aff32d006bb48056ad58` |
| База отката в VM | `c1900dc8fe0f7188be139e105c0a58c6f50fdc4c` |

## A. Закрепление в VM

Запустите A и B в одном сеансе Bash в одноразовой Ubuntu 24.04 amd64 от обычного пользователя. Укажите полный `TASK_SHA` коммита публикации этой карточки и абсолютный `TEST_PY` с pytest. Сборку выполняйте с теми же инструментами, что в R3. При наличии сохранённой копии архива R3 задайте её абсолютный путь в `R3_ARCHIVE`.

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
parent=d25e7d9bf35f1d1f7f4ff1ed249390c552519d39
candidate=d7a6c07129da375c8a7202b927a72c8a30e3cb2b
ref=refs/heads/test/proton-ui-rollout-r3-20261211
card=docs/handoff/PROTON-UI-INSTALL-PREFLIGHT-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-proton-ui-rollout-r3.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-ui-rollout-r3.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
r3_task=8f9b235e77b7082474478eacc148e6a62f7e955a
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$r3_task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$r3_task"
git -C "$repo" show "$r3_task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 383777dcf283e0c6592bf976b867519599ed4ba59aaa643840e000e8cb652f6e \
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

## B. Установка комплекта и возврат в префиксе VM

Установщик заменит файлы программы в новом префиксе. Тесты установки дополнительно проверят сценарии файловых ошибок.

~~~bash
export PYTHONPATH="$PWD/src:$PWD"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    timeout -k 5s "$limit" "$@" >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
    return "$rc"
}

phase INSTALL_TESTS 600s env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN \
    XGW_ROOT="$work/root-tests" QT_QPA_PLATFORM=offscreen "$TEST_PY" -B -m pytest \
    -o addopts= -p no:cacheprovider -q -rs --tb=short --basetemp "$work/pytest" \
    --junitxml="$work/install-tests.xml" tests/test_install.py tests/test_build_release.py \
    tests/test_install_code_readiness.py tests/test_gui_qt.py || true

archive_name=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
r3_digest=2b4b1ec29679c3ed013c23e484858b159313fe58b8b3aff32d006bb48056ad58
if [[ -n ${R3_ARCHIVE:-} ]]; then
    [[ "$R3_ARCHIVE" = /* ]]
    printf '%s  %s\n' "$r3_digest" "$R3_ARCHIVE" | sha256sum --strict -c -
    archive=$R3_ARCHIVE
else
    phase ARCHIVE 600s "$TEST_PY" -B packaging/build_release.py --output "$work/dist"
    (cd "$work/dist" && phase SHA256 90s sha256sum --strict -c -- "$archive_name.sha256")
    archive="$work/dist/$archive_name"
fi
sha256sum -- "$archive" | tee "$work/archive-digest.log"
if printf '%s  %s\n' "$r3_digest" "$archive" | sha256sum -c --status; then
    printf 'R3_ARCHIVE=MATCH\n'
else
    printf 'R3_ARCHIVE=DIFFERS; release artifact still needs verification\n'
fi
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

## C. Чтение состояния рабочего шлюза

Исполнитель выполняет этот блок отдельно на ThinkCentre только для сверки. Используйте текущий графический сеанс пользователя для проверки установленного окна и запишите DPI или системный масштаб. Проверку перекрытия описания при 280 px проведите в изолированном окне на данных демо-панели. Сохраните два снимка после завершения отрисовки и при изменении ширины.

1. Зафиксируйте фактическую ревизию установленного XGW по последней записи установки. Сверьте её с установленными файлами. Если есть два временных дерева из проверенных архивов, используйте `docs/helpers/install_code_readiness.py <распакованная-база> <распакованный-кандидат> --root /`. Укажите категорию и счётчики, а также происхождение комплекта возврата. Базу VM используйте для репетиции.
2. Снимите локально контрольные хэши `/etc/xgw/config.toml` и `/etc/xgw/panel.json` через `sudo -n sha256sum`, состояние `xgw`, `xgw-xray` и активного юнита sing-box через `systemctl show`, и `PRAGMA quick_check` через SQLite в режиме чтения (`sqlite3 -readonly /var/lib/xgw/state.db 'PRAGMA quick_check;'`, с `sudo -n` при необходимости). Для юнитов сохраните `LoadState`, `ActiveState`, `SubState`, `MainPID` и `InvocationID` в частный файл.
3. Проверьте наличие локальной консоли и совместимых PyQt6/QtSvg для штатной команды `xgw gui`. Если рабочая база неопределённа, комплект возврата отсутствует или архив расходится с R3, укажите, какой именно допуск не пройден. Пробу рабочего развёртывания оформим по подтверждённым ревизиям и действующим службам.

## Отчёт

Опубликуйте `<UTC>_proton-ui-install-preflight.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA карточки, R3-бандла, кандидата, родителя и архивов, исходы установки и возврата в VM, первую ошибку, сверку подписей и описания, статус установленных служб, версию рабочего комплекта и состояние базы. Закрытые настройки, их хэши, PID, сеансы, снимки, сетевые журналы и пути резервных копий оставьте локально. Отдельно укажите готовность к рабочей установке. Эта карточка заканчивается сверкой и репетицией.
