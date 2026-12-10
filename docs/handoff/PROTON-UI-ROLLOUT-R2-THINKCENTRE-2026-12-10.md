# ThinkCentre · интерфейс Proton · повтор приёмки

На `5861a2db` подтвердились DESKTOP, PACKAGE и сборка архива. WEB прошёл 263 из 264 проверок. Та же ошибка в фикстуре `test_panel_state_wires_card_to_real_response` воспроизвелась на родителе. Визуальные сценарии получили `NOT_RUN`, поскольку гостевой образ запускался без графического сеанса и браузера. [Первый отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/1d84bd983a95ea450dba009a9b3ca9480f41846e/docs/reports/2026-12-10T2011Z_proton-ui-rollout.md)

Новый кандидат исправляет только тест. Он собирает состояние настоящей панели без запуска HTTP-сервера, использует реальные чтение сводки диагностики и бюджет на временной SQLite и проверяет сериализацию полного ответа. В повторе нужен зелёный WEB и отдельный итог визуальных сценариев.

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-ui-rollout-r2-2026-12-10-0d6a39f0` |
| Кандидат | `0d6a39f05b781cc201d1d16b4f9aac98f8c8d558` |
| Родитель и предок бандла | `bdbedb508f996d15f005b0dbaa972af29c0a1feb` |
| Ветка бандла | `refs/heads/test/proton-ui-rollout-r2-20261210` |
| SHA-256 бандла | `97d1f8b793e19ca92b75c007bcc8bf70a49443c8b15dcba8ef85ee0d80c997b0` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и абсолютный `TEST_PY` с pytest, PyQt6 и QtSvg. Подготовьте ruff, браузер и зависимости сборки в госте до прогона. Укажите полный `TASK_SHA` коммита публикации карточки. [Зависимости сборки](https://github.com/1521572-lang/xgw/blob/0d6a39f05b781cc201d1d16b4f9aac98f8c8d558/packaging/README.md)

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
parent=bdbedb508f996d15f005b0dbaa972af29c0a1feb
candidate=0d6a39f05b781cc201d1d16b4f9aac98f8c8d558
ref=refs/heads/test/proton-ui-rollout-r2-20261210
card=docs/handoff/PROTON-UI-ROLLOUT-R2-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-proton-ui-rollout-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-ui-rollout-r2.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 97d1f8b793e19ca92b75c007bcc8bf70a49443c8b15dcba8ef85ee0d80c997b0 \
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

Выполните сразу после закрепления. FOCUSED повторяется в WEB, учтите это при подсчёте уникальных тестов. Для архива сохраните в отчёте имя файла и значение из `ARCHIVE_DIGEST.log`.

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
suite FOCUSED 120s tests/test_zapret2_panel.py::test_panel_state_wires_card_to_real_response
suite DESKTOP 480s tests/test_vpn_ui_window.py tests/test_vpn_ui_sidebar.py \
    tests/test_vpn_ui_map_visibility.py tests/test_gui_qt.py
suite WEB 600s tests/test_panel.py tests/test_zapret2_panel.py
suite PACKAGE 300s tests/test_build_release.py
phase ARCHIVE 600s "$TEST_PY" -B packaging/build_release.py --output "$work/dist"
if [[ -d "$work/dist" ]]; then
    (cd "$work/dist" && phase SHA256 90s sha256sum --strict -c -- ./*.tar.gz.sha256)
    (cd "$work/dist" && phase ARCHIVE_DIGEST 90s sha256sum -- ./*.tar.gz)
else
    printf 'SHA256 NOT_RUN (ARCHIVE)\n'
fi
~~~

## C. Графический сеанс в госте

Используйте графическую консоль гостя с оконным менеджером и браузером. Для серверного образа подойдёт X11 с Xvfb, оконным менеджером и доступом к просмотру локальных снимков или консоли гостя. Проверьте запуск браузера и доступность управления окнами до запуска стенда. Используйте синтетические данные `panel_demo` и новый профиль браузера. Сохраните checkout и переменную `work` из предыдущего блока для запуска из графического терминала, если он отдельный. При отсутствии графической среды завершите блок B и укажите недостающий компонент для соответствующих сценариев.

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

- **Desktop.** В каждом варианте подтвердите видимость элементов, читаемость и запуск. В тёмной и светлой темах проверьте кнопку подключения в разных состояниях, значок протокола, индикатор ожидания и копирование метрики. Откройте zapret2, «Устройства», «Трафик», «Диагностика», «Подписки», «Серверы» и «Ещё». Проверьте вложенные таблицы и диалоги, синхронную смену темы без перезапуска, возврат к карте и компактную рейку при ширине панели меньше 760 px. На синтетических данных проверьте смену маркера при смене выхода и обратном переходе. Закройте окно, чтобы перейти к следующему варианту запуска.
- **Web.** Откройте `/` в чистом профиле, чтобы проверить страницу входа. Затем используйте локальную одноразовую ссылку и проверьте `/` и `/zapret2` в двух темах. Сверьте системную тему, переключатель на `/zapret2`, фокус с клавиатуры и ошибки консоли.
- Зафиксируйте отдельные результаты **FOCUSED, WEB, DESKTOP, PACKAGE, ARCHIVE и SHA256** и каждого визуального сценария. Отчёт этого задания определяет допуск к этапу рабочей установки.

Опубликуйте один отчёт `<UTC>_proton-ui-rollout-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, версии Python, Qt, ruff, браузера и тип графического сеанса. Для каждого сбоя приведите первую ошибку. Одноразовую ссылку, cookies, файлы сеанса, сырые сетевые журналы и снимки входа оставьте внутри гостя.
