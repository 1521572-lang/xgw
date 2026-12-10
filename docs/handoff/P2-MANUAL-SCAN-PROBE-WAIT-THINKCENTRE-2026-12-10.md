# ThinkCentre · P2 · продолжение ручной проверки после восстановления адреса проб

На `c735347a` принят приём ручной проверки запасных по сохранённому режиму. Прошло 178 проверок, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены отказ при Standalone или нечитаемых настройках и успешный повтор. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/53399e0eb7c56f6cfd70a1b7aa5a3cad834a1ff1/docs/reports/2026-12-10T0447Z_p2-scan-saved-mode.md)

При отказе адреса проб начатая проверка запасных остаётся в работе и сообщает причину ожидания. После восстановления демон продолжает с оставшихся проб. Штатный интервал watchdog действует, пока адрес недоступен.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-manual-scan-probe-wait-2026-12-10-b380f601` |
| Кандидат | `b380f601fb9726bfab3a28a0d2bfda968541bf4e` |
| Родитель и предок бандла | `b1005df4a79594ec3eae444c580fceee56905eb9` |
| Ветка бандла | `refs/heads/test/p2-manual-scan-probe-wait-20261210` |
| SHA-256 бандла | `e700589b751745058e411f1439c9151d95b8ab36e841ded8fa3db28da60af116` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и локальные фикстуры панели, демона и приложения.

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
parent=b1005df4a79594ec3eae444c580fceee56905eb9
candidate=b380f601fb9726bfab3a28a0d2bfda968541bf4e
ref=refs/heads/test/p2-manual-scan-probe-wait-20261210
card=docs/handoff/P2-MANUAL-SCAN-PROBE-WAIT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-manual-scan-probe-wait.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-manual-scan-probe-wait.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' e700589b751745058e411f1439c9151d95b8ab36e841ded8fa3db28da60af116 \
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

## B. Пауза и продолжение проверки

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
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase DAEMON 360s tests/test_daemon.py \
    -k 'test_started_manual_scan or test_watchdog_schedule_manual_scan or test_dead_probe_url_is_told_apart or test_scan_request or test_scan_does_not_block_watchdog or test_queued_server_request_waits_for_the_vpn_path or test_manual_requests_are_kept'
phase APP 480s tests/test_appapi.py
~~~

- `DAEMON`. Исчерпайте бюджет шага после первой ручной пробы. Смоделируйте недоступность проверочного адреса. Сверьте сохранение очереди, занятости и причины ожидания в снимке. После восстановления сверяйте по одной пробе на каждого оставшегося запасного и снятие занятости после завершения последней пробы.
- `DAEMON`. Сверьте нормальный интервал watchdog во время ожидания и короткую паузу при доступном адресе. Повторите базовые сценарии переноса очереди, ожидания WAN и VPN и различения отказа проверочного адреса и серверов.
- `PANEL` и `APP`. Сверьте передачу причины ожидания и совместимость ручных команд. При средовом пропуске проверки Xray укажите причину.

Оформите один обезличенный отчёт `<UTC>_p2-manual-scan-probe-wait.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
