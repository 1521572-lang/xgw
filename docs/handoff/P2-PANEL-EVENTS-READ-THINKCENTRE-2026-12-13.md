# ThinkCentre · P2 · чтение журнала событий

Flash, выполните один изолированный проход. Чтение сохранённой диагностики принято по [отчёту ThinkCentre](https://github.com/1521572-lang/xgw/blob/141cbdd4945dee10c4bc9c7aaf61b656433bb7a7/docs/reports/2026-12-12T2307Z_p2-saved-diag-read.md). В этом задании используйте временные каталоги, локальный HTTP, тестовую SQLite и имитированные события. Используются только тестовые сокеты и данные. Внешние пробы, сборка APK, установка и изменение шлюза за рамками задания. При любом результате опубликуйте один обезличенный отчёт.

## Контракт

- GET /api/state с действующей cookie возвращает прежний HTTP 200 и массив events. При недоступности журнала добавляется events_read_failed=true. Отсутствие файла или таблицы events в старой схеме считается отсутствием событий. Ошибка чтения обязательной таблицы в текущей схеме считается отказом. Одноразовый код входа действует 60 секунд, Max-Age cookie составляет 365 дней.
- Панель читает журнал и диагностический итог в одной транзакции. При отказе одного чтения другая доступная часть сохраняется. При недоступности всей базы обе части сообщают об ошибке. Проверка строк журнала общая у снимка демона, панели и разового статуса CLI. Корректная старая строка без времени сохраняется. Значения базы и порядок записей при чтении не меняются.
- Web, Qt и Android различают пустой журнал и ошибку чтения. После восстановления показываются строки следующего снимка. Android проверяется как JS веб-интерфейса в тестовой среде.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-events-read-2026-12-13-d7ca851b` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/d7ca851bd73f3bfe941cd8c48e3c756922e81d15) | `d7ca851bd73f3bfe941cd8c48e3c756922e81d15` |
| Родитель и предок бандла | `739abf0c82396d3a8f825e51e90312842853c134` |
| Ветка бандла | `refs/heads/test/p2-panel-events-read-20261213` |
| SHA-256 бандла | `ba5c00e4186653066a02ea8d696c2c949d1a3a62667de7ae64b0e18983a64aaa` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=d7ca851bd73f3bfe941cd8c48e3c756922e81d15
parent=739abf0c82396d3a8f825e51e90312842853c134
ref=refs/heads/test/p2-panel-events-read-20261213
card=docs/handoff/P2-PANEL-EVENTS-READ-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-events-read.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-events-read.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ba5c00e4186653066a02ea8d696c2c949d1a3a62667de7ae64b0e18983a64aaa "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(android/app/src/main/assets/app.js src/xgw/gui/operations.py src/xgw/netcheck.py src/xgw/ui/app.js src/xgw/watch/panel.py src/xgw/watch/panel_netcheck.py src/xgw/watch/status.py src/xgw/watch/status_snapshot.py tests/test_cli_commands.py tests/test_gui_qt.py tests/test_netcheck.py tests/test_panel_reads_web.cjs)
git -C "$repo" diff --no-renames --name-only "$parent" "$candidate" >"$work/files"
printf '%s\n' "${files[@]}" | cmp - "$work/files"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/parent"
git -C "$repo" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Контракты клиента и интерфейсов

При недоступности фазы укажите причину и продолжите независимые проверки. Одинаковой версией Ruff сравните замечания по правилу, файлу и содержимому строки с учётом сдвигов. Исходники не исправляйте.

~~~bash
for tree in parent source; do
    python_files=()
    for f in "${files[@]}"; do
        if [[ "$f" == *.py && -f "$work/$tree/$f" ]]; then python_files+=("$f"); fi
    done
    rc=0
    (cd "$work/$tree" && ruff check --no-cache --output-format=json "${python_files[@]}") \
        >"$work/$tree-ruff.json" || rc=$?
    printf 'RUFF_%s RC=%s\n' "$tree" "$rc"
done
export QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 XDG_CONFIG_HOME="$work/config"
mkdir -p "$XDG_CONFIG_HOME"
suite() {
    local name=$1 rc=0
    shift
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        PYTEST_ADDOPTS= PYTHONPATH="$PWD:$PWD/src" XGW_ROOT="$work/root-$name" \
        timeout --kill-after=20s 900s "$TEST_PY" -B -m pytest -o addopts= \
        -p no:cacheprovider -q -rs --tb=short --basetemp "$work/tmp-$name" \
        --junitxml="$work/$name.xml" "$@" >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
    tail -n 10 "$work/$name.log"
}
read_tests='panel_events or panel_saved_diagnostics or panel_keeps_the_available_half'
suite READ tests/test_netcheck.py -k "$read_tests"
suite CLI tests/test_cli_commands.py -k status
suite DIAG tests/test_netcheck.py
suite QUEUE tests/test_panel.py tests/test_appapi.py -k 'panel_server_request or panel_scan or panel_speed'
suite PANEL tests/test_panel.py tests/test_appapi.py
suite QT tests/test_gui_qt.py tests/test_gui_poll.py
suite PACKAGE tests/test_build_release.py
if command -v node >/dev/null; then
    node --version
    rc=0
    node --test tests/test_panel_reads_web.cjs >"$work/web.log" 2>&1 || rc=$?
    printf 'WEB RC=%s\n' "$rc"
    tail -n 12 "$work/web.log"
else
    printf 'WEB=BLOCKED\n'
fi
# Отдельная копия кода родителя с тестами диагностики и CLI из кандидата.
mkdir "$work/replay"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/replay"
cp tests/test_netcheck.py tests/test_cli_commands.py "$work/replay/tests/"
(cd "$work/replay" && suite BEFORE tests/test_netcheck.py -k "$read_tests")
(cd "$work/replay" && suite CLI_BEFORE tests/test_cli_commands.py -k one_shot_filters_invalid_sqlite_events)
~~~

## C. Критерии

1. В BEFORE ожидаются четыре расхождения и три успеха. На родителе нет сообщения при повреждении базы, отсутствии таблицы events в текущей схеме или отказе чтения events. Строка SQLite с BLOB мешает формированию ответа. Старый формат без таблиц и ошибки только в meta обрабатываются в обоих деревьях. В CLI_BEFORE ожидается одно расхождение при формировании JSON с BLOB в журнале. Сверьте причины по каждому nodeid. Тайм-аут, сбой импорта или неполный сбор не считаются подтверждением.
2. У кандидата READ 7/7. Проверьте прежний HTTP 200, состояние журнала, доступный итог диагностики, восстановление чтения, сохранность порядка и байтов базы. Проверки CLI охватывают испорченные строки в сохранённом снимке watchdog и в разовом чтении. В журнале остаются корректные строки и запись без времени. Повторы READ входят в DIAG. BEFORE и CLI_BEFORE считайте отдельно.
3. В DIAG проверьте общую транзакцию при параллельной записи, чтение доступной половины снимка, прежние случаи запуска проверки и отказа записи. В PANEL проверьте прежние права панели и телефонного API. Возможен штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN. QUEUE 54/54 входит в PANEL.
4. В WEB проверьте TAP и два случая distinguishes a journal read error from an empty journal для Web и Android. Проверить возврат из ошибки в пустой журнал и затем к строкам. В QT проверьте ту же последовательность и доступность диагностики. В PACKAGE проверьте комплектность. Для Ruff сравните изменённые файлы Python. Прежнее E501 с длинным with в netcheck.py должно исчезнуть.
5. При неожиданном сбое повторите точный nodeid отдельно и в исходнике родителя при наличии этого теста. Для общих сценариев, добавленных в кандидате, используйте дерево replay. Назначайте отдельное имя каждому повтору. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-events-read.md`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла. Укажите версии и исходы PIN, Ruff, BEFORE, CLI_BEFORE, READ, CLI, DIAG, QUEUE, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите сравнение BEFORE и READ и первое расхождение при неуспехе. Отметьте, какие системы подменялись. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
