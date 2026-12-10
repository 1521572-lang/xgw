# ThinkCentre · P2 · ожидание адреса проб при общем замере

На `cd2dd68f` приняты причины ожидания VPN и Xray при замерах. Все 205 проверок прошли без пропусков. Подтверждены сообщения, сохранение ручных заявок и снятие причины после восстановления. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b7cbfdde167a8d9c8cf639ed3611089ffe55d9b1/docs/reports/2026-12-10T0944Z_p2-speed-route-wait.md)

При подтверждённом отказе адреса проб общий замер сохраняет очередь и прогресс. Отдельный замер остаётся доступен. Если его сервер входит в общий круг, замер учитывается один раз. После восстановления адреса проб общий круг продолжается по оставшимся пригодным серверам.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-probe-wait-2026-12-10-f8601737` |
| Кандидат | `f86017374883ed4331b453c213cb14e5856e4521` |
| Родитель и предок бандла | `cd6c7cd65483d79abc4094965f75553ac74f0d13` |
| Ветка бандла | `refs/heads/test/p2-speed-probe-wait-20261210` |
| SHA-256 бандла | `2826d3e4bc3eca0f290493b21ffdf027e81f5322653df6adf75bc55960c12cd7` |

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
parent=cd6c7cd65483d79abc4094965f75553ac74f0d13
candidate=f86017374883ed4331b453c213cb14e5856e4521
ref=refs/heads/test/p2-speed-probe-wait-20261210
card=docs/handoff/P2-SPEED-PROBE-WAIT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-probe-wait.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-probe-wait.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 2826d3e4bc3eca0f290493b21ffdf027e81f5322653df6adf75bc55960c12cd7 \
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

## B. Пауза общего замера при отказе адреса проб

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
phase GUARD 360s tests/test_guard.py
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase CLI 180s tests/test_cli_commands.py -k test_status_reads_wait_only_from_a_fresh_daemon_snapshot
phase APP 180s tests/test_appapi.py -k 'phone_speed or paired_phone_reads or actions_are_the_panel_buttons'
~~~

- **ROUND.** Начните общий круг с одним замером за первый шаг. Подтвердите отказ адреса проб в локальной фикстуре. Во время отказа повторите общий запрос и сверьте остаток очереди, занятость, счётчики прогресса и строку «Общий замер скорости ждёт восстановления адреса проб.».
- **ROUND.** Повторите сценарий с отдельным запросом для одного из оставшихся участников. Его замер выполняется во время паузы и увеличивает счётчик общего круга. После возврата адреса причина исчезает и каждый сервер из исходного круга имеет один замер.
- **ROUND, PROBE и GUARD.** Повторите проверки очередей при отказах WAN, Xray и адреса проб, отдельный замер с выключенными плановыми интервалами, а также короткие контрольные замеры.
- **PANEL, CLI и APP.** Сверьте прежние поля занятости, передачу причины через API и вывод CLI только по свежему снимку.

Оформите один обезличенный отчёт `<UTC>_p2-speed-probe-wait.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
