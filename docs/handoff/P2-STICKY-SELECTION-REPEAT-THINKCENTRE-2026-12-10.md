# ThinkCentre · P2 · повтор переключения основного сервера

Защита последнего включённого сервера принята на `ae124c58`. Прошли 225 уникальных проверок без пропусков. Подтверждены отказ при актуальных исключениях, сохранность параллельной записи и повтор после восстановления. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/455057768bf92aab9e5a241ed9da560155d32a69/docs/reports/2026-12-10T1517Z_p2-server-selection-state.md)

`managed.set_sticky` хранит выбор основного сервера в `panel.json` под общей блокировкой. Повтор перечитывает сохранённый режим и возвращает прежний ответ для запрошенного положения переключателя. Событие и пробуждение демона происходят при изменении сохранённого выбора. При отсутствии записи продолжает действовать `speed.sticky` из конфигурации.

Веб-запрос остаётся `POST /api/sticky` с действующей сессией панели, заголовком `X-XGW-Panel` и прежними проверками источника. Одноразовый код входа действует 60 секунд. Браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie. API телефона требует действующей привязки и подписи.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-sticky-selection-repeat-2026-12-10-a095c40d` |
| Кандидат | `a095c40df065672ca7ec03065f1c3a706b106bf5` |
| Родитель и предок бандла | `9c1d3016a84dbf7532f72208eed8c0991baed6f4` |
| Ветка бандла | `refs/heads/test/p2-sticky-selection-repeat-20261210` |
| SHA-256 бандла | `da4c66a087599a918db38e1d922c3496d5a932dddd4563f1121d95f5451d560c` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и локальные HTTP-фикстуры панели и приложения.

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
parent=9c1d3016a84dbf7532f72208eed8c0991baed6f4
candidate=a095c40df065672ca7ec03065f1c3a706b106bf5
ref=refs/heads/test/p2-sticky-selection-repeat-20261210
card=docs/handoff/P2-STICKY-SELECTION-REPEAT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-sticky-selection-repeat.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-sticky-selection-repeat.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' da4c66a087599a918db38e1d922c3496d5a932dddd4563f1121d95f5451d560c \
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

## B. Включение, выключение и повтор

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Три проверки FOCUSED повторяются в PANEL, одна в APP. При подсчёте уникальных проверок учтите эти повторы.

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
phase FOCUSED 240s tests/test_panel.py tests/test_appapi.py \
    -k 'test_sticky_repeat or test_phone_sticky_repeat'
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
phase MAIN 360s tests/test_daemon_main.py \
    -k 'sticky_off or status_without_sticky or test_speed_requests_wait_for_the_tick_after_xray_config_applies'
phase MANAGED 240s tests/test_managed.py
~~~

- **FOCUSED и PANEL.** Сохраните оба положения переключателя вне панели. Для каждого положения повторите запрос и сверьте ответ, новый режим в состоянии панели и отсутствие пробуждения, события и записи файла. Повторите после перезапуска HTTP-панели. Проверьте отказ при повреждённых настройках и успешную смену после их восстановления.
- **APP.** Отправьте от привязанного телефона плоский запрос старого клиента. Сверьте запись и пробуждение при первой смене и отсутствие нового события и пробуждения при повторе. Прогон APP исключает проверку с настоящим Xray.
- **MAIN и MANAGED.** Сверьте снятие прежнего закрепления при выключении, плановые замеры с выключенным основным сервером, сохранение заявок в такте применения Xray и контракты хранения переключателя.

Оформите один обезличенный отчёт `<UTC>_p2-sticky-selection-repeat.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
