# ThinkCentre · P2 · повтор выбора приоритета сервера

Повтор выбора ядра принят на `54f383ef`. Прошли 184 уникальные проверки без пропусков. Подтверждены повтор после перезапуска, восстановление после ошибки настроек и запрос старого клиента. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/929a6adce32c81680d2ba687c035b5da781fce60/docs/reports/2026-12-10T1437Z_p2-core-selection-repeat-r2.md)

Приоритет сервера хранится в `panel.json`. `managed.set_priority` записывает его под общей блокировкой по отпечатку. При повторе сохранённого выбора панель перечитывает настройки, чтобы отобразить изменение другого писателя, и возвращает прежний ответ «Ничего не изменилось». При первой смене остаются событие и пробуждение демона.

Веб-запрос остаётся `POST /api/priority` с действующей сессией панели, заголовком `X-XGW-Panel` и прежними проверками источника. Одноразовый код входа действует 60 секунд. Браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie. API телефона требует действующей привязки и подписи. CLI использует прежние права на файл настроек и прежние коды возврата.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-priority-selection-repeat-2026-12-10-47b0721d` |
| Кандидат | `47b0721d5b43bb8df3fbccd6efb15fe37e1556d2` |
| Родитель и предок бандла | `ed0b58cf6a3f7f92602615766992d364a6a441d4` |
| Ветка бандла | `refs/heads/test/p2-priority-selection-repeat-20261210` |
| SHA-256 бандла | `ab12412b1ee408c812b351e8a7441d0599519885f6bee669e36b03749ce0115f` |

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
parent=ed0b58cf6a3f7f92602615766992d364a6a441d4
candidate=47b0721d5b43bb8df3fbccd6efb15fe37e1556d2
ref=refs/heads/test/p2-priority-selection-repeat-20261210
card=docs/handoff/P2-PRIORITY-SELECTION-REPEAT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-priority-selection-repeat.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-priority-selection-repeat.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ab12412b1ee408c812b351e8a7441d0599519885f6bee669e36b03749ce0115f \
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
    -k 'test_server_priority_repeat or test_server_priority_can_retry or test_phone_priority_repeat'
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
phase CLI 240s tests/test_cli_commands.py -k 'test_priority_is_set_by_tag_fingerprint_or_name'
phase MANAGED 240s tests/test_managed.py
~~~

- **FOCUSED и PANEL.** Сохраните высокий приоритет вне панели, затем повторите его через HTTP. Повторите для возврата к среднему приоритету, который представлен отсутствующей записью. Сверьте ответ, значение в состоянии панели и отсутствие нового события, пробуждения и записи файла. Повторите после перезапуска HTTP-панели. Проверьте отказ при повреждённых настройках и успешную смену после восстановления.
- **APP.** Отправьте от привязанного телефона плоский запрос старого клиента. Сверьте запись и пробуждение при первой смене и отсутствие нового события и пробуждения при повторе. Прогон APP исключает проверку с настоящим Xray.
- **CLI и MANAGED.** Сверьте выбор по тегу, отпечатку и имени, повтор, возврат к среднему уровню и отказ для неизвестного сервера. Повторите контракты хранения и блокировки настроек.

Оформите один обезличенный отчёт `<UTC>_p2-priority-selection-repeat.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
