# ThinkCentre · P2 · ручная проверка запасных после восстановления · повтор

В первом кандидате `b28c76be` сценарий отказа WAN прошёл, а проверка восстановления `probe.url` упала в четырёх прогонах. Общий список проб содержит запасных и участников. Остальные фазы прошли. [Первый отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/229f87e016ec5e2fae600a2b5be20f04e0413d03/docs/reports/2026-12-08T1444Z_p2-spare-scan-after-recovery.md)

В повторном кандидате ручная заявка и наступивший плановый срок используют одну постановку запасных в очередь. Следующая плановая проверка переносится на штатный интервал. Watchdog по прежнему правилу добавляет участников, чьи прежние результаты утратили силу из-за отказа адреса проб. Проверка фиксирует очередь до добавления участников и отдельно проверяет, что их штатные пробы сохранились.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-spare-scan-after-recovery-r2-2026-12-08-784ec863` |
| Кандидат | `784ec863ca622c291ba6a32aeb059d39334a66c9` |
| Родитель и предок бандла | `0752e69b40d57595ee5c7320c741904b4430d26c` |
| Ветка бандла | `refs/heads/test/p2-spare-scan-after-recovery-r2-20261208` |
| SHA-256 бандла | `6777a1bcced1f6c6b2f7c79f4903e5c136b534fcd0a9cf3a59b92f9a47e383d2` |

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
parent=0752e69b40d57595ee5c7320c741904b4430d26c
candidate=784ec863ca622c291ba6a32aeb059d39334a66c9
ref=refs/heads/test/p2-spare-scan-after-recovery-r2-20261208
card=docs/handoff/P2-SPARE-SCAN-AFTER-RECOVERY-R2-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-spare-scan-after-recovery-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-scan-recovery-r2.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 6777a1bcced1f6c6b2f7c79f4903e5c136b534fcd0a9cf3a59b92f9a47e383d2 \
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

Используйте Node.js 18 или новее. Выполните доступные фазы и сохраните первую ошибку. Для Qt используется демонстрационная панель и режим `offscreen`. Повторите ранее падавший сценарий ещё дважды в отдельных временных каталогах.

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
phase SCAN_R2 180s -v tests/test_daemon.py::test_dead_probe_url_is_told_apart_from_dead_servers
phase SCAN_R3 180s -v tests/test_daemon.py::test_dead_probe_url_is_told_apart_from_dead_servers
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

- `SCAN`, `SCAN_R2` и `SCAN_R3`. После отказа `probe.url` заявка ждёт применения конфигурации с восстановленным адресом проб. На следующем пригодном такте список перед добавлением участников состоит из запасных. Вызов постановки запасных один, срок планового круга перенесён, заявка снята после выполнения. В общем списке отдельно остаются штатные пробы двух участников. При отказе WAN и повторной заявке сохраните проверку одного круга после восстановления.
- `DAEMON`. Повторите обычную проверку запасных, обе стадии возврата VPN, ожидание инвентаря, остановку и интервал watchdog. Повторите сохранение ручного обновления подписок при занятом такте.
- `PANEL`, `WEB` и `QT`. Повторите ответ и статус занятости, отказ при возврате VPN, прежний клиентский таймаут и поведение текущей сессии.

Опубликуйте один обезличенный отчёт `<UTC>_p2-spare-scan-after-recovery-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы всех фаз, версии среды, числа тестов и первую ошибку. Для восстановления адреса проб сообщите отдельно число постановок запасных, пробы по ролям и значение `scan_pending` после завершения. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
