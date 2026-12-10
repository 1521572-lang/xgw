# ThinkCentre · P2 · причины ожидания VPN и Xray при замерах

На `c7589c1f` принято объединение запросов замера одного сервера. Все 200 проверок прошли без пропусков. Подтверждены занятость до записи результата, сохранение заявки другого сервера и повтор после завершения или ошибки. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/7eb033c9f86831a76ea04d6ace407b915943a4f3/docs/reports/2026-12-10T0916Z_p2-speed-one-repeat.md)

Уже принятый общий или отдельный ручной замер показывает причину ожидания Xray либо возврата VPN. При запросе возврата применяется фактический признак прямого конфига Xray, поэтому причина видна и до успешной остановки обработчика. Тот же признак уточняет ожидание обновления подписок и проверки запасных. Прежняя причина обрыва WAN сохраняется.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-route-wait-2026-12-10-cd2dd68f` |
| Кандидат | `cd2dd68fbf7522333236dfa799107dac7c084377` |
| Родитель и предок бандла | `4d65004b9774bc37b1eede2aa6f1a8dad6b68658` |
| Ветка бандла | `refs/heads/test/p2-speed-route-wait-20261210` |
| SHA-256 бандла | `f0db23b5c9c6c36c3264fa5505aaa1a4a7aafbaf69764c025126690ef41b7455` |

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
parent=4d65004b9774bc37b1eede2aa6f1a8dad6b68658
candidate=cd2dd68fbf7522333236dfa799107dac7c084377
ref=refs/heads/test/p2-speed-route-wait-20261210
card=docs/handoff/P2-SPEED-ROUTE-WAIT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-route-wait.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-route-wait.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' f0db23b5c9c6c36c3264fa5505aaa1a4a7aafbaf69764c025126690ef41b7455 \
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

## B. Ожидание рабочего маршрута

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
phase ROUTE 360s tests/test_daemon.py \
    -k 'test_queued_server_request_waits_for_the_vpn_path or test_standalone_exit_publishes_pending_route or test_standalone_tick_closes_direct_route or test_xray_down_waits or test_xray_down_restarts or test_wan_down_keeps_quiet'
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase CLI 180s tests/test_cli_commands.py -k test_status_reads_wait_only_from_a_fresh_daemon_snapshot
phase APP 180s tests/test_appapi.py -k 'phone_speed or paired_phone_reads or actions_are_the_panel_buttons'
~~~

- **ROUND.** Примите общий замер и отдельно повторите сценарий с заявкой на один сервер. При недоступном Xray ожидайте сообщение «Замер скорости ждёт восстановления Xray.». Во время перехода от ещё применённого Standalone ожидайте «Замер скорости ждёт возврата VPN.», в том числе если обработчик пока не останавливается.
- **ROUND.** Сверьте занятость и сохранность записанных результатов во время ожидания. После первого нормального шага причина исчезает и принятая заявка обслуживается. Повторите обрыв WAN, фоновый и общий замеры, а также объединение повторных запросов.
- **ROUTE.** При оставшемся прямом конфиге проверьте ожидание VPN у обновления подписок и проверки запасных. После возврата заявки исполняются. Повторите прежние сценарии статуса Standalone и восстановления Xray.
- **PANEL, CLI и APP.** Сверьте прежние поля занятости, передачу причин через API и вывод CLI только по свежему снимку.

Оформите один обезличенный отчёт `<UTC>_p2-speed-route-wait.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
