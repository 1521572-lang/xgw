# ThinkCentre · P2 · ожидание результатов проб Xray при общем замере

На `f819aef6` принята сохранность проверки запасного при замере скорости. Прошли 199 уникальных проверок без пропусков. Две целевые проверки дополнительно выполнены отдельной фазой. Подтверждены сохранность вердикта и RTT и обновление после восстановления адреса проб. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/94c50036f05c46f5cc49d892963714d141d6d5b2/docs/reports/2026-12-10T1138Z_p2-speed-spare-probe-guard-r2.md)

При восстановлении связи Xray может ещё не иметь результата пробы для участника, который остался в общем круге замеров. Такой сервер ждёт до двух интервалов проб Xray, а готовые участники и запасные продолжают измеряться. При положительной пробе участник измеряется один раз. Подтверждённый отказ или истечение ожидания снимают цель и уточняют общий счётчик.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-observatory-wait-2026-12-10-da6e8179` |
| Кандидат | `da6e8179f95b71dd5fea64d875d69090a9726cd1` |
| Родитель и предок бандла | `374d27c4ff7319c4455fa012158002cae286767d` |
| Ветка бандла | `refs/heads/test/p2-speed-observatory-wait-20261210` |
| SHA-256 бандла | `613f1b57fe754dd72d5325c05e17796fdb0c1848b00b2831ffe2f7cfb7c50043` |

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
parent=374d27c4ff7319c4455fa012158002cae286767d
candidate=da6e8179f95b71dd5fea64d875d69090a9726cd1
ref=refs/heads/test/p2-speed-observatory-wait-20261210
card=docs/handoff/P2-SPEED-OBSERVATORY-WAIT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-observatory-wait.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-observatory-wait.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 613f1b57fe754dd72d5325c05e17796fdb0c1848b00b2831ffe2f7cfb7c50043 \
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

## B. Восстановление общего круга

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Три целевых проверки повторяются в полном наборе ROUND. При подсчёте уникальных проверок учтите повтор.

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
phase FOCUSED 180s tests/test_daemon_main.py \
    -k test_bulk_speed_keeps_unknown_member_until_observatory_updates
phase ROUND 720s tests/test_daemon_main.py
phase GUARD 360s tests/test_guard.py
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase CLI 180s tests/test_cli_commands.py -k test_status_reads_wait_only_from_a_fresh_daemon_snapshot
phase APP 180s tests/test_appapi.py -k 'phone_speed or paired_phone_reads or actions_are_the_panel_buttons'
~~~

- **FOCUSED и ROUND.** Начните общий круг. Верните WAN с отсутствующей пробой одного ещё не измеренного участника. Сверьте сохранение цели и счётчика круга, отсутствие замера по неизвестному участнику, работу доступных серверов и сообщение об ожидании проб Xray.
- **FOCUSED и ROUND.** Проверьте три исхода. Положительная проба запускает один замер оставшегося участника. Отрицательная проба исключает его. Отсутствие пробы до границы двух интервалов завершает ожидание без замера. После завершения занятость и причина исчезают, прежние замеры не повторяются.
- **ROUND и GUARD.** Повторите работу отдельного замера, паузу при отказе адреса проб и проверки плановых и контрольных замеров.
- **PANEL, CLI и APP.** Сверьте прежнюю форму состояния и передачу причины ожидания в клиентские интерфейсы.

Оформите один обезличенный отчёт `<UTC>_p2-speed-observatory-wait.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
