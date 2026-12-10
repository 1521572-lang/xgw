# ThinkCentre · P2 · перенос ручного обновления при смене источников

На `a52a73cd` принято объединение повторных запросов ручной проверки запасных. Прошло 183 проверки, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены один круг при повторах до завершения и новый круг по запросу после завершения. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/cd55c53f26b0cd0b67aa7d6057994c7b5a8a86b7/docs/reports/2026-12-10T0527Z_p2-manual-scan-repeat.md)

Если смена источников отменяет фоновый опрос, принятая ручная заявка переходит в очередь нового демона. Новый опрос использует актуальные источники. Отметка ручного запроса позволяет сразу учесть полученные серверы.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-manual-refresh-source-change-2026-12-10-185772aa` |
| Кандидат | `185772aa3f9a48858c590d12cd37d5d7c3e21bbc` |
| Родитель и предок бандла | `96700118c09b2e8ccf4e1a7caf082ae3632ee2e5` |
| Ветка бандла | `refs/heads/test/p2-manual-refresh-source-change-20261210` |
| SHA-256 бандла | `c64c1a2145a2a73c881b68535055b32db5755d1b7ef9e0eecbf253433baff6fb` |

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
parent=96700118c09b2e8ccf4e1a7caf082ae3632ee2e5
candidate=185772aa3f9a48858c590d12cd37d5d7c3e21bbc
ref=refs/heads/test/p2-manual-refresh-source-change-20261210
card=docs/handoff/P2-MANUAL-REFRESH-SOURCE-CHANGE-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-manual-refresh-source-change.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-manual-refresh-source-change.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' c64c1a2145a2a73c881b68535055b32db5755d1b7ef9e0eecbf253433baff6fb \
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

## B. Передача ручного обновления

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
    -k 'test_manual_refresh or test_refresh or test_settings_change_during_a_subscription_poll or test_queued_server_request_waits_for_the_vpn_path or test_manual_requests_are_kept or test_new_subscription_is_fetched_at_once'
phase APP 480s tests/test_appapi.py
~~~

- `DAEMON`. Начните ручной опрос и смените список источников. Повторите смену после завершения фонового опроса, пока его результат ещё ждёт применения. В обоих случаях сверьте отмену прежнего задания, сохранение занятости, один новый опрос до наступления планового срока и применение результата нового опроса с отметкой ручного запроса.
- `DAEMON`. Повторите прежние сценарии перечитывания с теми же источниками, отмены планового опроса при смене источников, очереди при занятом такте и ожидания VPN.
- `PANEL` и `APP`. Сверьте совместимость ручных команд и отображение занятости. При средовом пропуске проверки Xray укажите причину.

Оформите один обезличенный отчёт `<UTC>_p2-manual-refresh-source-change.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
