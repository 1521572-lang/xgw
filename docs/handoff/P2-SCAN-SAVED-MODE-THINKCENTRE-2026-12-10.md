# ThinkCentre · P2 · приём ручной проверки запасных по сохранённому режиму

На `2591371b` принят перенос очереди ручной проверки запасных при перечитывании настроек. Прошло 176 проверок, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены продолжение оставшихся проб, сохранение заявки при смене источников и ожидание VPN в Standalone. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/0c8ee185ba5443cc821436ca13e65e7521385c14/docs/reports/2026-12-09T2336Z_p2-manual-scan-reload.md)

Перед постановкой проверки запасных в очередь панель сверяет действующий и сохранённый режимы. Если в настройках уже выбран Standalone, панель сообщает, что проверка доступна после возврата VPN. При ошибке чтения настроек панель сообщает о ней. После исправления настроек повторная команда может использовать уже применённый список серверов.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-scan-saved-mode-2026-12-10-c735347a` |
| Кандидат | `c735347a3cc9bb53d832b01476826abc7efc5ea5` |
| Родитель и предок бандла | `235dbfaad4ce72ad5d08794e02f611df339e40c5` |
| Ветка бандла | `refs/heads/test/p2-scan-saved-mode-20261210` |
| SHA-256 бандла | `15d480779ada4c85bacbc9854705d33eb0ae93ac77f35ca0fef5cbf0ce448a27` |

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
parent=235dbfaad4ce72ad5d08794e02f611df339e40c5
candidate=c735347a3cc9bb53d832b01476826abc7efc5ea5
ref=refs/heads/test/p2-scan-saved-mode-20261210
card=docs/handoff/P2-SCAN-SAVED-MODE-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-scan-saved-mode.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-scan-saved-mode.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 15d480779ada4c85bacbc9854705d33eb0ae93ac77f35ca0fef5cbf0ce448a27 \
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

## B. Отказ и повтор ручной проверки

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
    -k 'test_started_manual_scan_survives_reload or test_scan_request or test_scan_does_not_block_watchdog or test_queued_server_request_waits_for_the_vpn_path or test_manual_requests_are_kept'
phase APP 480s tests/test_appapi.py
~~~

- `PANEL`. При действующем VPN сохраните Standalone и вызовите `scan` до перечитывания демоном. Проверьте прежнее сообщение об ожидании VPN и пустую очередь. Повторите с нечитаемым TOML, ожидайте сообщение об ошибке чтения и пустую очередь.
- `PANEL`. После каждого отказа сохраните читаемые настройки VPN и повторите запрос. Сверьте одну заявку, сохранность применённого конфига и ответ прежнему клиенту. При пустом списке сохранённых источников панель должна принять проверку уже применённого списка. Прогоните прежние проверки `refresh`, включая пустой список и незапущенный демон.
- `DAEMON`. Проверьте перенос оставшихся проб, ожидание WAN и VPN и ограничение длительности шага.
- `APP`. Сверьте совместимость ручных команд. При средовом пропуске проверки Xray укажите причину.

Оформите один обезличенный отчёт `<UTC>_p2-scan-saved-mode.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
