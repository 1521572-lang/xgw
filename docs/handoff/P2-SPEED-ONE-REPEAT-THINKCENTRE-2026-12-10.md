# ThinkCentre · P2 · повторный запрос замера одного сервера

На `5b36aea7` принят допуск замера одного сервера. Прошло 189 проверок, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены отказ при Standalone или нечитаемых настройках и успешный повтор после возврата VPN. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/998678d2df69ed94f61b2d64b10bbfbe2ee70953/docs/reports/2026-12-10T0845Z_p2-speed-one-saved-mode.md)

Запрос по тегу или отпечатку относится к текущему замеру того же сервера до записи результата. В это время сервер остаётся в `busy.speed_one`. Запрос другого сервера сохраняется, а запрос после завершения запускает новый замер.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-one-repeat-2026-12-10-c7589c1f` |
| Кандидат | `c7589c1f104e8acc0af3fb1a5c4d01eb01dc9d53` |
| Родитель и предок бандла | `91e5e56f35ddf4b6760f3a7f642cb733b316d21e` |
| Ветка бандла | `refs/heads/test/p2-speed-one-repeat-20261210` |
| SHA-256 бандла | `307853574b3b20430fb217c6ae9ed1381e77591ed9c5749b1e71e58687bc4bf4` |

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
parent=91e5e56f35ddf4b6760f3a7f642cb733b316d21e
candidate=c7589c1f104e8acc0af3fb1a5c4d01eb01dc9d53
ref=refs/heads/test/p2-speed-one-repeat-20261210
card=docs/handoff/P2-SPEED-ONE-REPEAT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-one-repeat.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-one-repeat.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 307853574b3b20430fb217c6ae9ed1381e77591ed9c5749b1e71e58687bc4bf4 \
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

## B. Один замер на повторные запросы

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
phase GUARD 360s tests/test_guard.py
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase APP 180s tests/test_appapi.py -k 'phone_speed or paired_phone_reads or actions_are_the_panel_buttons'
~~~

- **ROUND.** Проверьте два повтора для одного сервера. Первый поступает после передачи заявки в очередь замеров, второй до записи результата. Используйте тег и отпечаток. Сверьте один замер, непрерывную занятость во время работы и отдельный новый замер по запросу после завершения. Выполните сценарий с включёнными и выключенными плановыми замерами.
- **ROUND.** Вместе с повтором закажите другой сервер. Он должен пройти отдельным замером, а общий замер не становится занят из-за одиночной заявки. При ошибке записи занятость снимается и новый запрос принимается. При остановке в ходе замера сохраните цель и её ручной приоритет в очереди, сверьте прежние результаты.
- **ROUND и GUARD.** Повторите проверки общего круга, ожидания WAN, фоновых и коротких контрольных замеров, учёта трафика клиента и смены основного сервера.
- **PANEL и APP.** Сверьте прежнюю форму команды и ответа, поля занятости, проверку режима VPN и подписанный запрос приложения.

Оформите один обезличенный отчёт `<UTC>_p2-speed-one-repeat.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
