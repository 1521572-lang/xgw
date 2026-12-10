# ThinkCentre · P2 · приём общего замера скорости

На `70ed8e8f` принято ожидание WAN при ручном обновлении подписок. Прошло 234 проверки, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены сохранение заявки, один опрос после восстановления и отображение причины ожидания. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/54796bfb003dfc17bda5644dec0d8c8e83c58cd9/docs/reports/2026-12-10T0618Z_p2-refresh-wan-wait.md)

Общий замер скорости проверяет сохранённые настройки и режим работающего демона. При выключенных интервалах, нечитаемом TOML или Standalone запрос отклоняется. После включения интервалов команда доступна, когда демон применил настройки. Браузер и приложение используют общий обработчик команды.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-saved-mode-2026-12-10-56599e3a` |
| Кандидат | `56599e3a06b01e3fe556c29c26822eae9b51d1d1` |
| Родитель и предок бандла | `f414c8118d6a6c5858b0039c1fc343ed6f4ffb3f` |
| Ветка бандла | `refs/heads/test/p2-speed-saved-mode-20261210` |
| SHA-256 бандла | `7e85f671b47219bb3a05cf26307ff3e89f805a5488f3cf3cec6c4ff72ae0b6c3` |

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
parent=f414c8118d6a6c5858b0039c1fc343ed6f4ffb3f
candidate=56599e3a06b01e3fe556c29c26822eae9b51d1d1
ref=refs/heads/test/p2-speed-saved-mode-20261210
card=docs/handoff/P2-SPEED-SAVED-MODE-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-saved-mode.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-saved-mode.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 7e85f671b47219bb3a05cf26307ff3e89f805a5488f3cf3cec6c4ff72ae0b6c3 \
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

## B. Приём общего замера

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
phase APP 480s tests/test_appapi.py
phase DAEMON 360s tests/test_daemon_main.py -k 'speed or measurement or the_button'
~~~

- **PANEL.** При активных замерах проверьте сохранённое отключение обоих интервалов, сохранённый Standalone и нечитаемый TOML. На отказе запрос не попадает в очередь и не будит демон. В рабочем режиме после исправления заявка передаётся один раз. Отдельно проверьте Standalone в применённой конфигурации Xray и в настройках работающего демона.
- **PANEL.** Сохраните один ненулевой интервал, оставив в демоне два нуля. Даже когда панель прочитала сохранённые настройки, общий замер ждёт их применения. После перечитывания демоном повтор принимается. Проверьте прежний вызов с пустым телом, общий замер при выключенном выборе основного сервера и замер одного сервера с обоими нулевыми интервалами.
- **APP.** С подписанным запросом проверьте отказ при сохранённых нулевых интервалах и успешный повтор после восстановления настроек. Сверьте результат в прежнем ответе API. При средовом пропуске проверки Xray укажите причину.
- **DAEMON.** Повторите контракт общего замера, замера при занятом канале и кнопки у одного сервера.

Оформите один обезличенный отчёт `<UTC>_p2-speed-saved-mode.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
