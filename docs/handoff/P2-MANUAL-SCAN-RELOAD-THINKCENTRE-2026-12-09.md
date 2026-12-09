# ThinkCentre · P2 · ручная проверка запасных после перечитывания настроек

На `2214384b` принято ручное обновление по сохранённому списку источников. Прошла 171 проверка, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены постановка запроса для новых источников, отказ при пустом списке или Standalone и передача заявки при перечитывании настроек. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/a2adda139a36492e32c54f948e442b6a2b1bd9e5/docs/reports/2026-12-09T2316Z_p2-refresh-saved-sources.md)

Уже начатая ручная проверка запасных переходит новому экземпляру демона. При прежних источниках он продолжает с оставшихся проб. Если источники изменились, демону нужно заново построить список. При включении Standalone заявка ждёт возврата VPN.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-manual-scan-reload-2026-12-09-2591371b` |
| Кандидат | `2591371b058fa7ef633eace3a1351cc309f074d6` |
| Родитель и предок бандла | `599ab68daa0d85b3133eb8530411593bc5e3515d` |
| Ветка бандла | `refs/heads/test/p2-manual-scan-reload-20261209` |
| SHA-256 бандла | `6a13b424942a7c36154a332e55c7637fe617c88902e750aa0eeb3c6394349550` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и Python с pytest. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY`. Панель, демон и приложение используют локальные фикстуры, а настройки пишутся во временные каталоги.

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
parent=599ab68daa0d85b3133eb8530411593bc5e3515d
candidate=2591371b058fa7ef633eace3a1351cc309f074d6
ref=refs/heads/test/p2-manual-scan-reload-20261209
card=docs/handoff/P2-MANUAL-SCAN-RELOAD-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-manual-scan-reload.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-manual-scan-reload.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 6a13b424942a7c36154a332e55c7637fe617c88902e750aa0eeb3c6394349550 \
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

## B. Передача частично выполненной проверки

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

- `DAEMON`. Начните ручную проверку и исчерпайте бюджет шага после первой пробы. Измените настройки уведомлений. Сверьте сохранение очереди, занятости и срока плановой проверки, продолжение с оставшихся запасных и снятие занятости после завершения.
- `DAEMON`. Повторите с изменением источников, затем отдельно с переходом в Standalone. Сверьте сохранённую заявку и пустую старую очередь. В Standalone проверьте пояснение ожидания VPN. Повторите базовые сценарии ожидания WAN и VPN и ограничение длительности шага.
- `PANEL` и `APP`. Сверьте состояние проверки и совместимость ручных команд через панель. При средовом пропуске проверки Xray укажите причину.

Оформите один обезличенный отчёт `<UTC>_p2-manual-scan-reload.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
