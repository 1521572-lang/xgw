# ThinkCentre · P2 · причина ожидания WAN при замерах скорости

На `22ef65f6` принято ожидание WAN при замерах скорости. Все 189 проверок прошли без пропусков. Подтверждены сохранение заявок и прогресса при обрыве, продолжение общего круга и приоритет отдельного замера после восстановления. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/f646d819f4fa8061796bf9b80fc4aa556e4e49d3/docs/reports/2026-12-10T0809Z_p2-speed-wan-pause.md)

Если общий или отдельный ручной замер ждёт восстановления WAN, причина появляется в Web, Qt, ответе API и `xgw status`. При восстановлении связи причина исчезает. Очередь фоновых замеров сама по себе сообщения не вызывает.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-wan-status-2026-12-10-3c486e68` |
| Кандидат | `3c486e68870e3868ab3764d5b3771e3ae41fb341` |
| Родитель и предок бандла | `c5a2a5771d9d086802d864168a7cd8a3bab3bc33` |
| Ветка бандла | `refs/heads/test/p2-speed-wan-status-20261210` |
| SHA-256 бандла | `e61bf64130f2e3fdd414f53fca2186cfc4dfebef28a7f122093ab4a1deb708ca` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и локальные фикстуры. Для Web нужен Node.js 18+, для Qt — PyQt6, QtSvg и режим `offscreen`.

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
parent=c5a2a5771d9d086802d864168a7cd8a3bab3bc33
candidate=3c486e68870e3868ab3764d5b3771e3ae41fb341
ref=refs/heads/test/p2-speed-wan-status-20261210
card=docs/handoff/P2-SPEED-WAN-STATUS-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-wan-status.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-wan-status.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' e61bf64130f2e3fdd414f53fca2186cfc4dfebef28a7f122093ab4a1deb708ca \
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

## B. Показ причины ожидания

Выполните доступные фазы и сохраните первую ошибку. Для Python используются отдельные временные каталоги и отчёты JUnit.

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        QT_QPA_PLATFORM=offscreen timeout -k 5s "$limit" \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase DAEMON 360s tests/test_daemon_main.py \
    -k 'test_speed_wait_reports_manual or test_speed_requests_wait_for_wan or test_bulk_speed_repeats'
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase APP 180s tests/test_appapi.py -k 'paired_phone_reads or phone_speed or actions_are_the_panel_buttons'
phase CLI 180s tests/test_cli_commands.py -k test_status_reads_wait_only_from_a_fresh_daemon_snapshot
if node -e 'process.exit(Number(process.versions.node.split(".")[0]) < 18 ? 1 : 0)'; then
    web_rc=0
    timeout -k 5s 90s node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
        >"$work/WEB.log" 2>&1 || web_rc=$?
    cat "$work/WEB.log"
    printf 'WEB RC=%s\n' "$web_rc"
else
    printf 'WEB=BLOCKED (Node.js 18+ unavailable)\n'
fi
if QT_QPA_PLATFORM=offscreen "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 240s tests/test_gui_qt.py -k 'servers_page or subscription'
else
    printf 'QT=BLOCKED (PyQt6 Widgets or QtSvg unavailable)\n'
fi
~~~

- **DAEMON.** Сверьте причину при обрыве WAN для общего и отдельного ручного замера, отсутствие причины для очереди только из фоновых задач и исчезновение причины после восстановления. Повторите сохранение прогресса и приоритет отдельного замера.
- **PANEL и APP.** Сверьте поле `speed_wait`, прежние поля занятости и состояние, в котором ждёт только один сервер. Кнопка общего замера сохраняет прежний признак занятости.
- **CLI.** Сверьте текст и JSON со свежим, устаревшим и датированным будущим снимком. Причина видна только для свежего снимка. Чтение сохраняет байты файла.
- **WEB и QT.** Сверьте показ причины для общего и отдельного замера, скрытие после завершения или восстановления WAN и совместимость со старым ответом без новой причины.

Оформите один обезличенный отчёт `<UTC>_p2-speed-wan-status.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
