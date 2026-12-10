# ThinkCentre · интерфейс Proton · изолированная приёмка

Закрепление выхода FreePool принято на `d93ca804`. Прошли 224 уникальные проверки без пропусков. Подтверждены смена региона, отказ для неоднозначного префикса, отсутствие повторной записи и возврат к автовыбору через панель при нечитаемом TOML. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b5a6f2be8e8d3993da18c71961d1ba233942a209/docs/reports/2026-12-10T1937Z_p2-pool-pin-admission.md)

Кандидат переносит десять файлов интерфейса и тестов из `bf7e71a7` на рабочую линию с принятым блоком FreePool. Это проверка этапов 2 и 3 плана внедрения на интегрированной ревизии. Рабочая установка и откат рассматриваются после этого отчёта. [Исходный план](https://github.com/1521572-lang/xgw/blob/0fc205fb92afdd62ec47b83016cbc1e36729a255/docs/handoff/PROTON-WINDOWS-UI-ROLLOUT-2026-12-10.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-ui-rollout-2026-12-10-5861a2db` |
| Кандидат | `5861a2dbf115eb9fdd5805e25c5e1e8119e00858` |
| Родитель и предок бандла | `c1900dc8fe0f7188be139e105c0a58c6f50fdc4c` |
| Ветка бандла | `refs/heads/test/proton-ui-rollout-20261210` |
| SHA-256 бандла | `26ac71a6a84191a9249218b380ecafe937351c36c5ca6b61360869e34429bf42` |

## A. Стенд и закрепление

Выполните блоки в одном сеансе Bash в одноразовой VM Ubuntu 24.04 amd64 от обычного пользователя. Задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest, PyQt6 и QtSvg. Для сборки нужен комплект зависимостей из [инструкции упаковки](https://github.com/1521572-lang/xgw/blob/5861a2dbf115eb9fdd5805e25c5e1e8119e00858/packaging/README.md). Для графического этапа понадобится сеанс X11 или Wayland с браузером. Если графический сеанс недоступен, выполните автоматические фазы, а визуальные пометьте `NOT_RUN` с причиной.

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
parent=c1900dc8fe0f7188be139e105c0a58c6f50fdc4c
candidate=5861a2dbf115eb9fdd5805e25c5e1e8119e00858
ref=refs/heads/test/proton-ui-rollout-20261210
card=docs/handoff/PROTON-UI-ROLLOUT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-proton-ui-rollout.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-ui-rollout.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 26ac71a6a84191a9249218b380ecafe937351c36c5ca6b61360869e34429bf42 \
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

## B. Автопроверка и архив

~~~bash
export PYTHONPATH="$PWD/src:$PWD"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    timeout -k 5s "$limit" "$@" >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
suite() {
    local label=$1 limit=$2
    shift 2
    phase "$label" "$limit" env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN \
        XGW_ROOT="$work/root-$label" QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs --tb=short \
        --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@"
}
phase QT_DEPS 30s "$TEST_PY" -B -c 'from PyQt6 import QtCore, QtSvg, QtWidgets; print(QtCore.QT_VERSION_STR)'
phase LINT 90s ruff check \
    src/xgw/gui/theme.py vpn_ui/theme/qss_builder.py \
    vpn_ui/xgw/panels.py vpn_ui/xgw/sidebar.py vpn_ui/xgw/tools_window.py vpn_ui/xgw/window.py \
    tests/test_vpn_ui_window.py
suite DESKTOP 480s tests/test_vpn_ui_window.py tests/test_vpn_ui_sidebar.py \
    tests/test_vpn_ui_map_visibility.py tests/test_gui_qt.py
suite WEB 600s tests/test_panel.py tests/test_zapret2_panel.py
suite PACKAGE 300s tests/test_build_release.py
phase ARCHIVE 600s "$TEST_PY" -B packaging/build_release.py --output "$work/dist"
if [[ -d "$work/dist" ]]; then
    (cd "$work/dist" && phase SHA256 90s sha256sum --strict -c -- ./*.tar.gz.sha256)
else
    printf 'SHA256 NOT_RUN (ARCHIVE)\n'
fi
~~~

## C. Графическая проверка из checkout

~~~bash
env -u QT_QPA_PLATFORM PYTHONPATH="$PWD/tests:$PYTHONPATH" \
    "$TEST_PY" -B - "$work" <<'PYTHON'
import os
import subprocess
import sys
from pathlib import Path

import panel_demo
from xgw.gui import model

root = Path(sys.argv[1]) / "interactive"
root.mkdir()
panel_demo.netcheck.Netcheck.run = panel_demo.demo_netcheck
panel = panel_demo.build(root / "gateway", 8791, "work")
panel.start()
try:
    session = root / "gui-session.json"
    model.save_session(session, model.Session(panel.port, panel._cookie(panel_demo.TOKEN)))
    env = {
        **os.environ,
        model.SESSION_ENV: str(session),
        "XGW_GUI_INSTANCE": f"xgw-rollout-{os.getpid()}",
        "XDG_CONFIG_HOME": str(root / "qt-config"),
    }
    for flags in (("--theme", "dark"), ("--theme", "light"),
                  ("--theme", "dark", "--native-titlebar")):
        print("Desktop:", *flags, flush=True)
        print(f"Web: http://127.0.0.1:{panel.port}/", flush=True)
        code = panel_demo.new_login(panel.paths)
        print(f"Fresh local sign-in: http://127.0.0.1:{panel.port}/?login={code}", flush=True)
        result = subprocess.run([sys.executable, "-B", "vpn_ui/main_xgw.py", *flags], env=env)
        print("Desktop exit:", result.returncode, flush=True)
finally:
    panel.stop()
PYTHON
~~~

- **Desktop.** Закройте окно, чтобы перейти к следующему варианту запуска. Сверьте варианты кнопки подключения, значок протокола, индикатор ожидания и копирование метрик. Откройте zapret2, «Устройства», «Трафик», «Диагностика», «Подписки», «Серверы» и «Ещё». Проверьте вложенные таблицы и диалоги в обеих темах, смену темы без перезапуска, возврат к карте и компактную рейку при ширине панели меньше 760 px. На синтетических данных проверьте смену маркера при смене выхода и возврате.
- **Web.** Откройте корень в чистом профиле, чтобы проверить страницу входа. На этой ревизии вход показывается на `/` без cookie. Затем используйте локальную одноразовую ссылку и проверьте `/` и `/zapret2` в светлой и тёмной темах. Сверьте системную тему, переключатель на `/zapret2`, фокус с клавиатуры и ошибки консоли.
- **Поставка.** Зафиксируйте имя архива, SHA-256 и результат сверки манифеста. Для DESKTOP и WEB укажите число проверок, ошибки и пропуски по JUnit. Отдельно запишите исход каждого визуального сценария. Шлюз и установки в этой карточке не участвуют.

Опубликуйте один отчёт `<UTC>_proton-ui-rollout.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, версии Python, Qt, ruff, тип графического сеанса и первую ошибку каждой затронутой фазы. Одноразовую ссылку, cookies, файлы сеанса и сырые сетевые журналы оставьте внутри гостя.
