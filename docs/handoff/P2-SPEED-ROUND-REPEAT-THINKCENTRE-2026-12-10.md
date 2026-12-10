# ThinkCentre · P2 · повторные запросы общего замера скорости

На `56599e3a` принят допуск общего замера скорости по сохранённым и применённым настройкам. Прошло 184 проверки, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены отказ при выключенных интервалах или Standalone, повтор после перечитывания и отдельный замер сервера. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/4fcef024ba65c836d113461f7d5321aa9890e5d8/docs/reports/2026-12-10T0649Z_p2-speed-saved-mode.md)

Повтор команды относится к уже начатому общему замеру. Перечитывание настроек переносит оставшиеся серверы и счётчик прогресса. После завершения следующий запрос начинает новый замер.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-round-repeat-2026-12-10-b9b755c3` |
| Кандидат | `b9b755c35b0fa712c4d7cb4e51d94ce4c3a46920` |
| Родитель и предок бандла | `f19c589be674d0030e3ae5221430363bdde879f0` |
| Ветка бандла | `refs/heads/test/p2-speed-round-repeat-20261210` |
| SHA-256 бандла | `aa517698e4b60fcc1c46dc8c7c282372496026eae402514bd689911439da55d0` |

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
parent=f19c589be674d0030e3ae5221430363bdde879f0
candidate=b9b755c35b0fa712c4d7cb4e51d94ce4c3a46920
ref=refs/heads/test/p2-speed-round-repeat-20261210
card=docs/handoff/P2-SPEED-ROUND-REPEAT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-round-repeat.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-round-repeat.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' aa517698e4b60fcc1c46dc8c7c282372496026eae402514bd689911439da55d0 \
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

## B. Активный круг замеров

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
phase HANDOFF 180s tests/test_daemon.py \
    -k 'test_manual_requests_are_kept_when_the_panel_still_calls_the_previous_daemon or test_queued_server_request_waits_for_the_vpn_path'
phase GUARD 360s tests/test_guard.py
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase APP 180s tests/test_appapi.py -k 'phone_speed or actions_are_the_panel_buttons'
~~~

- **ROUND.** Проверьте общий замер, растянутый на несколько шагов с одним сервером за шаг. Повторите команду между шагами и из выполняемого замера, включая последний сервер. Весь круг должен замерить каждый из выбранных серверов один раз. Снимок прогресса не сбрасывается, следующая заявка после завершения запускает отдельный круг.
- **ROUND и HANDOFF.** Повторите сценарий с перечитыванием настроек между шагами. Новый демон продолжает с оставшихся серверов. Запрос замера одного сервера сохраняет приоритет даже при повторе общей команды.
- **ROUND и GUARD.** Повторите проверки фонового замера, занятости канала, пустой очереди, режима со снятым выбором основного сервера и коротких контрольных замеров.
- **PANEL и APP.** Сверьте прежний ответ команды, занятость, сохранённый допуск общего замера и подписанный запрос приложения.

Оформите один обезличенный отчёт `<UTC>_p2-speed-round-repeat.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
