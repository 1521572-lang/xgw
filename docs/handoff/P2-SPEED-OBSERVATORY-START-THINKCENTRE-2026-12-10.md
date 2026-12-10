# ThinkCentre · P2 · запуск общего замера до первых проб Xray

На `da6e8179` принято ожидание результатов проб Xray в начатом общем круге. Прошли 214 уникальных проверок без пропусков. Подтверждены завершение после положительной или отрицательной пробы и ограничение срока ожидания. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/46c8aead654d6e1d8aa8a6dbe5484cf2780a5ae1/docs/reports/2026-12-10T1207Z_p2-speed-observatory-wait.md)

При запуске общего замера до первых проб Xray пригодные участники остаются в круге до двух интервалов. Готовые запасные измеряются в это время, если они есть. После положительных проб участники измеряются. При истечении срока ожидания снимается занятость.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-observatory-start-2026-12-10-2a77816d` |
| Кандидат | `2a77816d1e7bf05bae3f382959ba4637c53491db` |
| Родитель и предок бандла | `ca79ae00003b0e5a04089588f7ccdafc69a2d5ae` |
| Ветка бандла | `refs/heads/test/p2-speed-observatory-start-20261210` |
| SHA-256 бандла | `7c85beba10ca069aaff223750c956bffc20d17ae6c77ed1932446c2f4010cb40` |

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
parent=ca79ae00003b0e5a04089588f7ccdafc69a2d5ae
candidate=2a77816d1e7bf05bae3f382959ba4637c53491db
ref=refs/heads/test/p2-speed-observatory-start-20261210
card=docs/handoff/P2-SPEED-OBSERVATORY-START-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-observatory-start.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-observatory-start.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 7c85beba10ca069aaff223750c956bffc20d17ae6c77ed1932446c2f4010cb40 \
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

## B. Общий замер при пустом снимке проб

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
    -k test_bulk_speed_starts_before_xray_has_observed_members
phase ROUND 720s tests/test_daemon_main.py
phase GUARD 360s tests/test_guard.py
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase CLI 180s tests/test_cli_commands.py -k test_status_reads_wait_only_from_a_fresh_daemon_snapshot
phase APP 180s tests/test_appapi.py -k 'phone_speed or paired_phone_reads or actions_are_the_panel_buttons'
~~~

- **FOCUSED и ROUND.** Поставьте общий замер при пустом снимке проб. Проверьте отсутствие готовых целей и вариант с готовыми запасными. Участники остаются заняты, статус показывает ожидание проб, готовые запасные измеряются.
- **FOCUSED и ROUND.** После положительных проб сверьте по одному замеру каждого участника. Если за два интервала проба не появилась, ожидание завершается без замера. Повторите три исхода ожидания посреди круга.
- **ROUND и GUARD.** Повторите работу отдельного замера, паузу при отказе адреса проб и проверки плановых и контрольных замеров.
- **PANEL, CLI и APP.** Сверьте прежнюю форму состояния и передачу причины ожидания в клиентские интерфейсы.

Оформите один обезличенный отчёт `<UTC>_p2-speed-observatory-start.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
