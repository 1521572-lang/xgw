# ThinkCentre · P2 · ожидание WAN при ручном обновлении подписок

На `185772aa` принят перенос ручного обновления при смене источников. Прошло 179 проверок, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены отмена прежнего опроса и запуск одного ручного опроса для актуальных источников. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/3aff032fc6271fd7bf7bbc235a10b72b5159b58e/docs/reports/2026-12-10T0547Z_p2-manual-refresh-source-change.md)

При подтверждённом состоянии `WAN_DOWN` ручное обновление подписок ждёт восстановления связи в очереди. Веб-панель, Qt и CLI показывают причину ожидания. После восстановления watchdog обслуживает заявку до планового срока.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-refresh-wan-wait-2026-12-10-70ed8e8f` |
| Кандидат | `70ed8e8fc75b9035d8559989ec13f229247b0149` |
| Родитель и предок бандла | `4b779c1225caa88e3c9e40961cea7fcfe5747162` |
| Ветка бандла | `refs/heads/test/p2-refresh-wan-wait-20261210` |
| SHA-256 бандла | `886520ab7e5f0e6b5acee73ec5b5a47bda05328aeb91aaf8aa72ce6acbfdb7f5` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя, Node.js 18+ и Python с PyQt6 и QtSvg. Панель использует локальные фикстуры. Qt запускается в режиме `offscreen`.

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
parent=4b779c1225caa88e3c9e40961cea7fcfe5747162
candidate=70ed8e8fc75b9035d8559989ec13f229247b0149
ref=refs/heads/test/p2-refresh-wan-wait-20261210
card=docs/handoff/P2-REFRESH-WAN-WAIT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-refresh-wan-wait.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-refresh-wan-wait.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 886520ab7e5f0e6b5acee73ec5b5a47bda05328aeb91aaf8aa72ce6acbfdb7f5 \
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

## B. Очередь при обрыве WAN и статус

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
phase DAEMON 360s tests/test_daemon.py \
    -k 'test_manual_refresh or test_refresh or test_queued_server_request_waits_for_the_vpn_path or test_wan_down_keeps_quiet or test_settings_change_during_a_subscription_poll'
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase CLI 180s tests/test_cli_commands.py \
    -k test_status_reads_wait_only_from_a_fresh_daemon_snapshot
phase APP 480s tests/test_appapi.py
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
    phase QT 240s tests/test_gui_qt.py -k subscription
else
    printf 'QT=BLOCKED (PyQt6 Widgets or QtSvg unavailable)\n'
fi
~~~

- **DAEMON.** При подтверждённом обрыве WAN повторите ручной запрос. Сверьте, что заявка остаётся занятой, опрос не запускается и снимок объясняет ожидание. На первом шаге после восстановления должен пройти один ручной опрос до планового срока. После него отметка и причина ожидания исчезают, следующий шаг его не дублирует. Повторите прежние сценарии планового такта, смены источников, применения готового результата и ожидания возврата VPN.
- **PANEL и APP.** Сверьте поле причины и занятость ручной команды, прежний формат занятости и отсутствие изменений в доступе к командам. Укажите причину средового пропуска Xray, если он появится.
- **CLI.** Сверьте текст и JSON со свежим, устаревшим и датированным будущим снимком. Причина видна только для свежего снимка. Байты сохранённого файла остаются прежними.
- **WEB и QT.** Сверьте показ причины при занятой заявке, исчезновение текста после снятия занятости и совместимость со старым ответом без новой причины. Web также проверяет, как панель обрабатывает причину неподходящего типа.

Оформите один обезличенный отчёт `<UTC>_p2-refresh-wan-wait.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
