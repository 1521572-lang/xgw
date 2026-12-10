# ThinkCentre · P2 · ожидание WAN при замерах скорости

На `b9b755c3` приняты повторы общего замера скорости. Все 187 проверок прошли без пропусков. Подтверждены один замер каждого сервера за круг, продолжение после перечитывания и отдельный круг по следующему запросу. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/3381fc0e4317dec4049b526ceb094e95840303b1/docs/reports/2026-12-10T0718Z_p2-speed-round-repeat.md)

При подтверждённом `WAN_DOWN` общий замер и запросы по отдельным серверам ждут восстановления связи. Уже записанные результаты, остаток очереди и счётчики прогресса сохраняются. После восстановления отдельный запрос сохраняет приоритет, а общий круг продолжается по оставшимся пригодным серверам.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-wan-pause-2026-12-10-22ef65f6` |
| Кандидат | `22ef65f6b8f5207132be8b874d3203805297baa6` |
| Родитель и предок бандла | `795e4a5dbe2cea666b7a486f65fa41bb4b23a870` |
| Ветка бандла | `refs/heads/test/p2-speed-wan-pause-20261210` |
| SHA-256 бандла | `995cb129e08288066389659c33394e43b922121f12ad8f9ad14e7d950d88988c` |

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
parent=795e4a5dbe2cea666b7a486f65fa41bb4b23a870
candidate=22ef65f6b8f5207132be8b874d3203805297baa6
ref=refs/heads/test/p2-speed-wan-pause-20261210
card=docs/handoff/P2-SPEED-WAN-PAUSE-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-wan-pause.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-wan-pause.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 995cb129e08288066389659c33394e43b922121f12ad8f9ad14e7d950d88988c \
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

## B. Пауза замеров при обрыве связи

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
phase WAN 180s tests/test_daemon.py \
    -k 'test_wan_down_keeps_quiet or test_manual_refresh_waits_for_wan_and_runs_on_recovery or test_watchdog_schedule_wan_down_keeps_pause_after_work'
phase GUARD 360s tests/test_guard.py
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase APP 180s tests/test_appapi.py -k 'phone_speed or actions_are_the_panel_buttons'
~~~

- **ROUND.** Начните общий круг и замерьте один сервер. Затем два шага держите `WAN_DOWN`, повторите общий запрос и закажите один из оставшихся серверов отдельно. Сверьте занятость обеих команд, сохранность очереди, счётчиков и записей замеров. После восстановления сначала должен измериться запрошенный сервер, затем оставшиеся пригодные серверы. Каждый измеряется один раз за круг.
- **ROUND.** Повторите обрыв до запуска общего круга. Оба запроса должны дождаться возврата связи и завершиться в одном круге с тем же приоритетом отдельного замера.
- **WAN и GUARD.** Повторите контракты поведения watchdog при отказе WAN, ручного обновления подписок после восстановления, фоновых замеров и коротких проверок скорости.
- **PANEL и APP.** Сверьте прежние ответы команд общего и отдельного замера, допуск по настройкам и подписанный запрос приложения.

Оформите один обезличенный отчёт `<UTC>_p2-speed-wan-pause.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
