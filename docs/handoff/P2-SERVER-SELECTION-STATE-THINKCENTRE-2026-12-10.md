# ThinkCentre · P2 · защита последнего включённого сервера

Повтор выбора приоритета принят на `47b0721d`. Прошли 220 уникальных проверок без пропусков. Подтверждены актуальность после внешней записи, повтор после перезапуска и восстановление после ошибки настроек. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b08d93f96804895133046b91696075b6f632c83e/docs/reports/2026-12-10T1457Z_p2-priority-selection-repeat.md)

Панель проверяет исключения по сохранённой конфигурации. `managed.set_servers` сравнивает наборы отключённых и убранных серверов под блокировкой `panel.json` перед записью. Если их изменил другой клиент, панель перечитывает настройки и предлагает повторить действие. Список из нескольких серверов по-прежнему сохраняет один активный сервер, если выбран весь пул. Повтор уже записанного выбора сохраняет ответ «Ничего не изменилось».

Веб-запрос остаётся `POST /api/servers` с действующей сессией панели, заголовком `X-XGW-Panel` и прежними проверками источника. Одноразовый код входа действует 60 секунд. Браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie. API телефона требует действующей привязки и подписи. CLI читает список через `xgw servers`.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-server-selection-state-2026-12-10-ae124c58` |
| Кандидат | `ae124c58aaeaa5ffd30eb30e6a6cf496114fa6f2` |
| Родитель и предок бандла | `72b7f8009461346b5dee8f83852ee2fdd0269098` |
| Ветка бандла | `refs/heads/test/p2-server-selection-state-20261210` |
| SHA-256 бандла | `62975a73515c43e4f5ae6b5b4f48d4e98d4ba174c918e9614e0fd82e911268b2` |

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
parent=72b7f8009461346b5dee8f83852ee2fdd0269098
candidate=ae124c58aaeaa5ffd30eb30e6a6cf496114fa6f2
ref=refs/heads/test/p2-server-selection-state-20261210
card=docs/handoff/P2-SERVER-SELECTION-STATE-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-server-selection-state.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-server-selection-state.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 62975a73515c43e4f5ae6b5b4f48d4e98d4ba174c918e9614e0fd82e911268b2 \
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

## B. Состояние до и во время запроса

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Две проверки FOCUSED повторяются в PANEL, одна в APP. При подсчёте уникальных проверок учтите эти повторы.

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
    -k 'test_last_enabled_server_uses_saved_exclusions or test_phone_server_selection_repeat'
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
phase CLI 240s tests/test_cli_commands.py -k 'test_servers_lists_members_and_spares or test_status_and_servers_do_not_create_state'
phase MANAGED 240s tests/test_managed.py
~~~

- **FOCUSED и PANEL.** Отключите остальные серверы до запроса и после чтения настроек во время запроса. В обоих случаях оставшийся сервер сохраняется, а запись другого клиента остаётся целой. Сверьте сообщения об отказе и конфликте. Повтор запроса продолжает защищать последний сервер. После включения другого сервера запрос проходит, повтор после перезапуска сохраняет результат. Сверьте сохранение одного активного сервера при групповом отключении.
- **APP.** Отправьте от привязанного телефона плоский запрос старого клиента. Сверьте запись и пробуждение при первой смене и отсутствие нового события и пробуждения при повторе. Прогон APP исключает проверку с настоящим Xray.
- **CLI и MANAGED.** Сверьте чтение списка серверов и состояния без записи и повторите контракты хранения и блокировки настроек.

Оформите один обезличенный отчёт `<UTC>_p2-server-selection-state.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
