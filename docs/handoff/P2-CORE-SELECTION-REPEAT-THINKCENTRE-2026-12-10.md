# ThinkCentre · P2 · повтор выбора ядра сервера

Замеры после применения конфигурации Xray приняты на `e5029ad9`. Прошли 223 уникальные проверки без пропусков. Подтверждены сохранение заявок и прогресса и продолжение после свежего снимка. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/30e12afcbb488965e7c9ffb849c5f2745744a830/docs/reports/2026-12-10T1355Z_p2-speed-config-generation.md)

Владелец операции выбора ядра — `actions.set_core`. Он возвращает исход записи `panel.json` под существующей блокировкой. Панель перечитывает настройки после успешного запроса. Она будит демон и добавляет событие при фактической смене. Повтор возвращает прежний успешный ответ «уже». Ошибка чтения настроек оставляет файл в исходном виде и допускает повтор после восстановления.

Веб-запрос остаётся `POST /api/core` с действующей сессией панели, заголовком `X-XGW-Panel` и прежними проверками источника. Одноразовый код входа действует 60 секунд. Браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie. API телефона требует действующей привязки и подписи. CLI использует ту же операцию с прежними кодами возврата и правами пользователя на файл настроек.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-selection-repeat-2026-12-10-ea72860d` |
| Кандидат | `ea72860d42e708ccebda809eebb75405a470d7cd` |
| Родитель и предок бандла | `d5b55e399ca242ec7247fab80def92f468937ae9` |
| Ветка бандла | `refs/heads/test/p2-core-selection-repeat-20261210` |
| SHA-256 бандла | `394adf44294bbd601594bc4dad915473247a489c942c8a4c09814722ef74b56c` |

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
parent=d5b55e399ca242ec7247fab80def92f468937ae9
candidate=ea72860d42e708ccebda809eebb75405a470d7cd
ref=refs/heads/test/p2-core-selection-repeat-20261210
card=docs/handoff/P2-CORE-SELECTION-REPEAT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-core-selection-repeat.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-selection-repeat.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 394adf44294bbd601594bc4dad915473247a489c942c8a4c09814722ef74b56c \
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

## B. Первая смена, повтор и отказ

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
    -k 'test_server_core_repeat or test_server_core_can_retry or test_phone_core_repeat'
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
phase CLI 240s tests/test_cli_commands.py -k 'test_core_is_pinned or test_core_refuses'
phase MANAGED 240s tests/test_managed.py
~~~

- **FOCUSED и PANEL.** Сохраните выбор вне панели, затем повторите его через HTTP. Сверьте успешный ответ, обновление прочитанного выбора, сохранность файла, отсутствие нового события и пробуждения. После перезапуска HTTP-панели повтор той же сессии даёт тот же результат. При повреждённых настройках проверьте отказ, затем восстановите файл и повторите реальную смену.
- **APP.** Отправьте от привязанного телефона плоский запрос старого клиента. Сверьте запись и пробуждение при первой смене и отсутствие нового события и пробуждения при повторе. Проверка с настоящим Xray исключена командой, остальные сценарии приложения входят в прогон.
- **CLI и MANAGED.** Сверьте выбор по тегу, повтор, возврат к авто и отказ для несовместимого ядра. Повторите контракты хранения и блокировки настроек.

Оформите один обезличенный отчёт `<UTC>_p2-core-selection-repeat.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
