# ThinkCentre · P2 · ручное обновление подписок при занятом такте демона

Очередь серверных задач при возврате VPN принята на `a6e9295d`. В VM прошли 120 уникальных тестов без пропусков. Подтверждены отказ в создании новых заявок и сохранение двух уже принятых заявок при смене режима. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/a57c2b5ba1df1b4e1139f875e4ab2858336373b9/docs/reports/2026-12-08T1342Z_p2-server-queue-vpn-return.md)

Новый кандидат снимает ручную заявку обновления с очереди, когда она передана опросу подписок. Если текущий такт занят изменением конфигурации или обработкой завершённого опроса, заявка ждёт. В штатном такте выполняющийся опрос может принять заявку без запуска второго потока. Повторные запросы до передачи в опрос объединяются.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-refresh-queue-busy-tick-2026-12-08-80865b70` |
| Кандидат | `80865b70b02b4be943204047dc1b799ba6e3b445` |
| Родитель и предок бандла | `e0a3836b356745228bb108f11e0f5c30dad62c5c` |
| Ветка бандла | `refs/heads/test/p2-refresh-queue-busy-tick-20261208` |
| SHA-256 бандла | `5d7f9e5c1e26e04ea2f1976625bb14be9f96def2a22a26dce2e67124238e9fca` |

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
parent=e0a3836b356745228bb108f11e0f5c30dad62c5c
candidate=80865b70b02b4be943204047dc1b799ba6e3b445
ref=refs/heads/test/p2-refresh-queue-busy-tick-20261208
card=docs/handoff/P2-REFRESH-QUEUE-BUSY-TICK-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-refresh-queue-busy-tick.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-refresh-busy.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 5d7f9e5c1e26e04ea2f1976625bb14be9f96def2a22a26dce2e67124238e9fca \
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

## B. Очередь, демон и панель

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
phase QUEUE 180s -v \
    tests/test_daemon.py::test_refresh_waits_through_a_tick_that_applies_a_config \
    tests/test_daemon.py::test_refresh_waits_for_the_previous_completed_poll_to_be_applied
phase DAEMON 420s \
    tests/test_daemon.py::test_first_tick_builds_and_starts \
    tests/test_daemon.py::test_refresh_request_is_served_on_the_next_tick \
    tests/test_daemon.py::test_slow_subscription_poll_runs_outside_the_step \
    tests/test_daemon.py::test_settings_change_during_a_subscription_poll \
    tests/test_daemon.py::test_subscription_change_is_applied_on_refresh \
    tests/test_daemon.py::test_all_dead_refreshes_directly_and_rotates_at_once \
    tests/test_daemon.py::test_brief_reserve_does_not_bring_in_new_members \
    tests/test_daemon.py::test_incomplete_subscription_is_not_applied \
    tests/test_daemon.py::test_failed_subscription_is_retried_sooner_but_not_every_tick \
    tests/test_daemon.py::test_stop_during_a_refresh_does_not_start_an_apply \
    tests/test_daemon.py::test_stop_during_a_subscription_poll_ends_it_at_once \
    tests/test_daemon.py::test_queued_server_request_waits_for_the_vpn_path \
    tests/test_daemon.py::test_standalone_exit_publishes_pending_route_until_the_next_normal_snapshot \
    tests/test_daemon.py::test_scan_request_checks_the_spares_now
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 240s \
        tests/test_gui_qt.py::test_client_polls_one_request_at_a_time_and_acts_once \
        tests/test_gui_qt.py::test_client_keeps_new_login_when_an_old_action_finishes \
        tests/test_gui_qt.py::test_current_action_with_expired_login_asks_to_sign_in
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `QUEUE`. Во время приоритетного применения конфига ручная заявка остаётся в очереди, опрос не запускается. Повтор той же заявки до свободного такта приводит к одному опросу. Если старый фоновый опрос завершился до такта, демон применяет его итог и сохраняет новую заявку до нового чтения. Укажите число запусков, последовательность `refresh_pending` и первый сбой.
- `DAEMON`. Сверьте первый запуск, объединение с выполняющимся опросом, работу при отказе, остановку и перечитывание настроек. Повторите обе стадии возврата VPN и запрос проверки запасных. Отдельно укажите, если есть пропуски нативных зависимостей.
- `PANEL`, `WEB` и `QT`. Сверьте обычный ответ обновления и статус занятости, отказ при возврате VPN, прежний клиентский таймаут и поведение текущей сессии.

Опубликуйте один обезличенный отчёт `<UTC>_p2-refresh-queue-busy-tick.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `QUEUE`, `DAEMON`, `PANEL`, `WEB` и `QT`, версии среды и числа тестов. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
