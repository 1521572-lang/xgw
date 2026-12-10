# ThinkCentre · P2 · сохранность проверки запасного при замере скорости

На `f8601737` принято ожидание адреса проб при общем замере. Все 211 проверок прошли без пропусков. Подтверждены сохранение прогресса, отдельный замер во время паузы и продолжение круга по оставшимся серверам. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/6d559073d89209f16fc9228da19e968923496a4d/docs/reports/2026-12-10T1017Z_p2-speed-probe-wait.md)

Отдельный замер запасного записывает скорость при подтверждённом отказе адреса проб или незавершённой диагностике. Прежние вердикт проверки и RTT сохраняются. Следующий ручной замер после восстановления снова выполняет дополнительную пробу.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-spare-probe-guard-2026-12-10-f0b1ca15` |
| Кандидат | `f0b1ca150db2e1cef8f138f3330ece5d354da97f` |
| Родитель и предок бандла | `e1fc2bfcf0c988f78c68cec4391652d99f7105de` |
| Ветка бандла | `refs/heads/test/p2-speed-spare-probe-guard-20261210` |
| SHA-256 бандла | `7ab4af83294e90130df02cf54f92b40ffce30dc48aee48e83840d70498eafeb3` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и локальные фикстуры HTTP, приложения и демона.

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
parent=e1fc2bfcf0c988f78c68cec4391652d99f7105de
candidate=f0b1ca150db2e1cef8f138f3330ece5d354da97f
ref=refs/heads/test/p2-speed-spare-probe-guard-20261210
card=docs/handoff/P2-SPEED-SPARE-PROBE-GUARD-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-spare-probe-guard.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-spare-probe-guard.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 7ab4af83294e90130df02cf54f92b40ffce30dc48aee48e83840d70498eafeb3 \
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

## B. Отдельный замер запасного сервера

Выполните все фазы и сохраните первую ошибку. Для Python используются отдельные временные каталоги и отчёты JUnit.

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
phase ROUND 720s tests/test_daemon_main.py
phase PROBE 360s tests/test_daemon.py \
    -k 'test_started_manual_scan_waits_for_probe_target or test_manual_scan or test_wan_down_keeps_quiet'
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase APP 180s tests/test_appapi.py -k 'phone_speed or paired_phone_reads or actions_are_the_panel_buttons'
~~~

- **ROUND.** Сохраните исправный результат проверки запасного сервера и его RTT. В локальной фикстуре смоделируйте подтверждённый сбой адреса проб, затем повторите сценарий с незавершённой диагностикой. Ручной замер в обоих случаях записывает скорость и снимает занятость. Дополнительная проба отсутствует, прежняя запись проверки и RTT сохраняются.
- **ROUND.** В следующем ручном замере после восстановления дополнительная проба снова запускается, обновляет результат и RTT. Сверьте работу при нулевых плановых интервалах, паузу общего круга и объединение повторных запросов.
- **PROBE, PANEL и APP.** Повторите управление очередями проверок запасных, чтение состояния, форму ответа команды, допуск одного сервера и подписанный запрос приложения.

Оформите один обезличенный отчёт `<UTC>_p2-speed-spare-probe-guard.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
