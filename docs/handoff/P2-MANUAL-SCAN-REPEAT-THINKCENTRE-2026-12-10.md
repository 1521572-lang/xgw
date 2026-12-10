# ThinkCentre · P2 · повторные запросы ручной проверки запасных

На `b380f601` принято продолжение ручной проверки после восстановления адреса проб. Прошло 182 проверки, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены сохранение очереди, причина ожидания и продолжение с оставшихся проб. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/28070456c0e054cf0a5bcdcde5678a62b049e41d/docs/reports/2026-12-10T0507Z_p2-manual-scan-probe-wait.md)

Повторные запросы до завершения ручной проверки относятся к текущему кругу. После завершения можно запросить новый круг. При перечитывании настроек заявка по-прежнему переходит следующему экземпляру демона.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-manual-scan-repeat-2026-12-10-a52a73cd` |
| Кандидат | `a52a73cd18ed380181d367741e6c378e49d7724c` |
| Родитель и предок бандла | `90786cc6fd81098bbd0c4c0d484b1424bed48a63` |
| Ветка бандла | `refs/heads/test/p2-manual-scan-repeat-20261210` |
| SHA-256 бандла | `53323c8ffbd71ff39377e0034051193bbb8d74afb9e72c3793446565725be9a4` |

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
parent=90786cc6fd81098bbd0c4c0d484b1424bed48a63
candidate=a52a73cd18ed380181d367741e6c378e49d7724c
ref=refs/heads/test/p2-manual-scan-repeat-20261210
card=docs/handoff/P2-MANUAL-SCAN-REPEAT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-manual-scan-repeat.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-manual-scan-repeat.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 53323c8ffbd71ff39377e0034051193bbb8d74afb9e72c3793446565725be9a4 \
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

## B. Повторы до и после завершения проверки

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

- `DAEMON`. Начните ручную проверку и исчерпайте бюджет шага после первой пробы. Повторите команду во время работы первой и последней проб и между шагами. Сверьте занятость до завершения последней пробы, одну пробу на каждого запасного и отсутствие дополнительного круга на следующем такте.
- `DAEMON`. Запросите проверку после завершения. Сверьте новый полный круг. Повторите перенос очереди при перечитывании настроек, ожидание WAN и VPN и продолжение после восстановления адреса проб.
- `PANEL` и `APP`. Сверьте совместимость ручных команд и отображение ожидания. При средовом пропуске проверки Xray укажите причину.

Оформите один обезличенный отчёт `<UTC>_p2-manual-scan-repeat.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
