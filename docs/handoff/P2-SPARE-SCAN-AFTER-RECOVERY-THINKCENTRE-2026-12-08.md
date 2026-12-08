# ThinkCentre · P2 · ручная проверка запасных после восстановления связи

Очередь ручного обновления подписок принята на `80865b70`. В VM прошли 128 тестов без пропусков. Подтверждены сохранение заявки при применении конфигурации, объединение повторов и последовательное применение старого и нового опросов. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/eaa7bc28ef441b7e4b6cb121a0b723032faa48ec/docs/reports/2026-12-08T1407Z_p2-refresh-queue-busy-tick.md)

В новом кандидате ручная заявка проверки запасных остаётся в очереди до такта, в котором доступны подключение, Xray, инвентарь серверов и результаты диагностики адреса проб. Принятые до этого такта повторы объединяются. Если диагностика блокирует скан, причина записывается один раз до её изменения или передачи заявки в работу. Штатные пробы запускаются после восстановления.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-spare-scan-after-recovery-2026-12-08-b28c76be` |
| Кандидат | `b28c76beb198b8cfb2dbff27f267763c8c9339d8` |
| Родитель и предок бандла | `9ae5b9e7d18ac0567120c43fee7a8f081595f4f6` |
| Ветка бандла | `refs/heads/test/p2-spare-scan-after-recovery-20261208` |
| SHA-256 бандла | `b26d0353bdf1514215db535f5e378d918db60f6e049bd02990b7c50aa3549e57` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии демона выполняются на фикстурах. Демонстрационная панель слушает loopback гостя.

~~~bash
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
parent=9ae5b9e7d18ac0567120c43fee7a8f081595f4f6
candidate=b28c76beb198b8cfb2dbff27f267763c8c9339d8
ref=refs/heads/test/p2-spare-scan-after-recovery-20261208
card=docs/handoff/P2-SPARE-SCAN-AFTER-RECOVERY-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-spare-scan-after-recovery.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-scan-recovery.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' b26d0353bdf1514215db535f5e378d918db60f6e049bd02990b7c50aa3549e57 \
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

## B. Восстановление связи, демон, панель и клиенты

Используйте Node.js 18 или новее. Выполните доступные фазы и сохраните первую ошибку. Для Qt используется демонстрационная панель и режим `offscreen`.

~~~bash
web_rc=0
node --version
timeout -k 5s 120s node --test \
    tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
    >"$work/WEB.log" 2>&1 || web_rc=$?
cat "$work/WEB.log"
printf 'WEB RC=%s\n' "$web_rc"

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
phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py
phase SCAN 180s -v \
    tests/test_daemon.py::test_scan_request_waits_for_wan_and_runs_on_recovery \
    tests/test_daemon.py::test_dead_probe_url_is_told_apart_from_dead_servers
phase DAEMON 420s \
    tests/test_daemon.py::test_wan_down_keeps_quiet \
    tests/test_daemon.py::test_members_dead_during_the_outage_are_unknown_right_after_wan_returns \
    tests/test_daemon.py::test_leak_does_not_hide_a_dead_probe_url \
    tests/test_daemon.py::test_scan_request_checks_the_spares_now \
    tests/test_daemon.py::test_queued_server_request_waits_for_the_vpn_path \
    tests/test_daemon.py::test_spares_are_scanned_once_the_subscription_arrives_after_a_restart \
    tests/test_daemon.py::test_stop_during_scans_ends_the_step_at_once \
    tests/test_daemon.py::test_scan_does_not_block_watchdog \
    tests/test_daemon.py::test_watchdog_schedule_manual_scan_keeps_pause_after_work \
    tests/test_daemon.py::test_wake_after_resume_reloads_rules_and_scans \
    tests/test_daemon.py::test_refresh_waits_through_a_tick_that_applies_a_config \
    tests/test_daemon.py::test_refresh_waits_for_the_previous_completed_poll_to_be_applied
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 240s \
        tests/test_gui_qt.py::test_client_polls_one_request_at_a_time_and_acts_once \
        tests/test_gui_qt.py::test_client_keeps_new_login_when_an_old_action_finishes \
        tests/test_gui_qt.py::test_current_action_with_expired_login_asks_to_sign_in
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `SCAN`. При недоступном WAN запрос остаётся ожидающим и обычный скан не запускается. Повторный запрос при том же отказе не создаёт второй круг. После восстановления сверить один круг по запасным и снятие `scan_pending`. При отказе `probe.url` отдельно посчитать диагностические пробы и ручной скан после восстановления. Сверить одну запись с причиной ожидания при повторных тактах и двух заявках.
- `DAEMON`. Повторите штатную проверку запасных, обе стадии возврата VPN, ожидание инвентаря, остановку и интервал watchdog. Повторите сохранение ручного обновления подписок при занятом такте.
- `PANEL`, `WEB` и `QT`. Повторите ответ и статус занятости, отказ при возврате VPN, прежний клиентский таймаут и поведение текущей сессии.

Опубликуйте один обезличенный отчёт `<UTC>_p2-spare-scan-after-recovery.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `SCAN`, `DAEMON`, `PANEL`, `WEB` и `QT`, версии среды, числа тестов и первую ошибку. Для обоих сценариев `SCAN` сообщите последовательность `scan_pending`, количество обычных сканов и количество записей об ожидании. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
