# ThinkCentre · P2 · очередь серверных задач при возврате VPN

Ожидание ответа Web-панели принято на `a8d6032c`. В VM прошли 25 проверок Web, 80 панели, четыре демона и четыре Qt. В Chromium подтверждены 10 наблюдений, включая таймаут примерно через 15 секунд, один POST и новый GET состояния. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/d2f3481dc8ac28917692cde2574e5b4931d65fa1/docs/reports/2026-12-08T1255Z_p2-web-queue-response.md)

В новом кандидате заявки на обновление подписок и проверку запасных серверов, уже принятые до перехода, остаются в очереди до первого такта со штатным VPN. Если конфигурация запрашивает режим без VPN или этот режим ещё действует при возврате, панель отказывает в приёме новой заявки с объяснением. Сохраняется ответ с полями `ok`, `text` и `notes`.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-server-queue-vpn-return-2026-12-08-a6e9295d` |
| Кандидат | `a6e9295dce447b1d40fd857e5426e55a44b0407a` |
| Родитель и предок бандла | `5a4f4f52ee2652df7a7eb9ef8dc2e7671cf884a3` |
| Ветка бандла | `refs/heads/test/p2-server-queue-vpn-return-20261208` |
| SHA-256 бандла | `9febd4086931b7bfc026b7cfb8490c19d293193efcef342b4afefafdd0ce00c1` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Смена режима моделируется через фикстуры watchdog и временное дерево с демонстрационной панелью на loopback гостя. Для Git используется HTTP/1.1 после сетевого обрыва при загрузке предыдущего стенда.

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
parent=5a4f4f52ee2652df7a7eb9ef8dc2e7671cf884a3
candidate=a6e9295dce447b1d40fd857e5426e55a44b0407a
ref=refs/heads/test/p2-server-queue-vpn-return-20261208
card=docs/handoff/P2-SERVER-QUEUE-VPN-RETURN-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-server-queue-vpn-return.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-vpn-return.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 9febd4086931b7bfc026b7cfb8490c19d293193efcef342b4afefafdd0ce00c1 \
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

## B. Переход, демон, панель и клиенты

Выполните доступные фазы и сохраните первую ошибку. Для Web используйте Node.js 18 или новее. Для Qt используется демонстрационная панель и режим `offscreen`.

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
phase TRANSITION 180s -v \
    tests/test_panel.py::test_refresh_and_scan_are_refused_until_the_vpn_config_returns \
    tests/test_daemon.py::test_queued_server_request_waits_for_the_vpn_path
phase DAEMON 360s \
    tests/test_daemon.py::test_standalone_tick_closes_direct_route_until_xray_and_worker_recover \
    tests/test_daemon.py::test_standalone_exit_publishes_pending_route_until_the_next_normal_snapshot \
    tests/test_daemon.py::test_refresh_request_is_served_on_the_next_tick \
    tests/test_daemon.py::test_slow_subscription_poll_runs_outside_the_step \
    tests/test_daemon.py::test_scan_request_checks_the_spares_now \
    tests/test_daemon.py::test_scan_does_not_block_watchdog
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 240s \
        tests/test_gui_qt.py::test_client_polls_one_request_at_a_time_and_acts_once \
        tests/test_gui_qt.py::test_client_keeps_new_login_when_an_old_action_finishes \
        tests/test_gui_qt.py::test_current_action_with_expired_login_asks_to_sign_in
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `TRANSITION`. Проверьте два признака режима без VPN по отдельности. При смене настройки до применения новой конфигурации и при ещё активной конфигурации без VPN после смены настройки панель возвращает `ok: false` и оставляет очередь без новой заявки. После возврата заявки снова принимаются. Для уже принятых `refresh` и `scan` проверьте ожидание в обеих стадиях и выполнение на первом обычном такте. Этот набор включает один сценарий панели и два сценария демона.
- `PANEL` и `DAEMON`. Повторите авторизацию, прежние GET/HEAD и POST, обычное выполнение обновления и проверки, работу watchdog при медленном обновлении и штатный возврат VPN. Сценарий панели из `TRANSITION` также входит в полный `PANEL`.
- `WEB` и `QT`. Повторите ограниченное ожидание подтверждения в браузерном коде и статус команд Qt после повторного входа.

Опубликуйте один обезличенный отчёт `<UTC>_p2-server-queue-vpn-return.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `TRANSITION`, `WEB`, `PANEL`, `DAEMON` и `QT`, версии среды, числа тестов и первую ошибку. Для каждой заявки отметьте, на какой стадии она ожидала и на каком такте выполнена. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
