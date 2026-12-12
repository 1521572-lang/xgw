# ThinkCentre · P2 · чтение сохранённой диагностики

Flash, выполните один изолированный проход. Запуск проверки сети принят по [отчёту ThinkCentre](https://github.com/1521572-lang/xgw/blob/19d3a8c59197dc7f7e215b4f7da16a303a2cb32e/docs/reports/2026-12-12T2247Z_p2-panel-netcheck.md). В этом задании используйте временные каталоги, локальный HTTP, тестовую SQLite и подмену сетевых проверок. Используются только тестовые сокеты и данные. Внешние пробы, установка и изменение шлюза за рамками задания. При любом результате опубликуйте один обезличенный отчёт.

## Контракт

- GET /api/state с действующей cookie возвращает прежний ответ HTTP 200 и карточку netcheck. При ошибке чтения сохранённого результата в карточке появляется read_failed=true. Отсутствие файла или таблицы meta в старой схеме считается отсутствием результата. Ошибка чтения обязательной таблицы в текущей схеме считается отказом. Одноразовый код входа действует 60 секунд, Max-Age cookie составляет 365 дней.
- Панель и `xgw diag --saved-netcheck` используют один разбор сохранённого результата. Панель читает журнал и результат в одной транзакции. При отказе чтения результата доступные события сохраняются в ответе. Старый CLI выводит сообщение об ошибке в stderr и код 1. Чтение выполняется без создания файла, миграции и запуска диагностических проб.
- Web и Qt показывают сбой чтения в карточке и восстанавливают отображение при следующем успешном чтении. Состояние запущенной проверки, сообщение об ошибке записи и кнопка повторного запуска сохраняют прежнее поведение.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-saved-diag-read-2026-12-13-f4210514` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/f421051468bdf96ebcbf25bbcc5b6412ee04d8f9) | `f421051468bdf96ebcbf25bbcc5b6412ee04d8f9` |
| Родитель и предок бандла | `077e2d542069025428d27a2efb30b625769e0ba2` |
| Ветка бандла | `refs/heads/test/p2-saved-diag-read-20261213` |
| SHA-256 бандла | `fe4a62de7457dade22ad9c391533ceff3e154dda1e24c2c7478650199750bc33` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=f421051468bdf96ebcbf25bbcc5b6412ee04d8f9
parent=077e2d542069025428d27a2efb30b625769e0ba2
ref=refs/heads/test/p2-saved-diag-read-20261213
card=docs/handoff/P2-SAVED-DIAG-READ-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-saved-diag-read.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-saved-diag-read.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' fe4a62de7457dade22ad9c391533ceff3e154dda1e24c2c7478650199750bc33 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(src/xgw/gui/operations.py src/xgw/netcheck.py src/xgw/ui/app.js src/xgw/watch/panel_netcheck.py tests/test_gui_qt.py tests/test_netcheck.py tests/test_panel_reads_web.cjs)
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
read_tests='panel_saved_diagnostics or panel_keeps_the_available_half'
suite READ tests/test_netcheck.py -k "$read_tests"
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
# Отдельная копия кода родителя с тестом диагностики из кандидата.
mkdir "$work/replay"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/replay"
cp tests/test_netcheck.py "$work/replay/tests/"
(cd "$work/replay" && suite BEFORE tests/test_netcheck.py -k "$read_tests")
~~~

## C. Критерии

1. В BEFORE ожидаются три расхождения и два успеха. Родитель показывает пустую карточку при повреждённой базе, ошибке чтения meta и отсутствии meta в текущей схеме. Старую схему без meta и частично доступный снимок без таблицы событий код обрабатывает в обоих деревьях. В READ ожидается 5/5. Сверьте причины по каждому nodeid. Тайм-аут, сбой импорта или неполный сбор не считаются подтверждением.
2. Проверьте прежний HTTP 200 и read_failed=true на поломке. При ошибке чтения meta доступное событие остаётся. После восстановления CLI и панель выдают тот же сохранённый результат. Проверьте сохранность байтов базы до и после чтения, одинаковый результат для базы без файла и старой схемы, отсутствие миграции. READ входит в DIAG. BEFORE считайте отдельно.
3. В DIAG проверьте общую транзакцию диагностики и журнала при параллельной записи, корректные строки из частично повреждённого сохранённого JSON, отсутствие доверия к подложенному полю read_failed и ранее принятые четыре случая запуска проверки. В PANEL проверьте прежние права панели и телефонного API. Возможен штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN. QUEUE 54/54 входит в PANEL.
4. В WEB проверьте TAP и новый случай a diagnostic read error is visible until the next successful snapshot. В QT проверьте сообщение об ошибке чтения, сохранение журнала, доступность кнопки и возврат строк после следующего снимка. В PACKAGE проверьте комплектность. Для Ruff сравните пять изменённых файлов Python. Прежнее I001 в порядке импортов panel_netcheck.py должно исчезнуть.
5. При неожиданном сбое повторите точный nodeid отдельно и в исходнике родителя при наличии этого теста. Для общих сценариев, добавленных в кандидате, используйте дерево replay. Назначайте отдельное имя каждому повтору. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-saved-diag-read.md`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла. Укажите версии и исходы PIN, Ruff, BEFORE, READ, DIAG, QUEUE, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите сравнение BEFORE и READ и первое расхождение при неуспехе. Отметьте, какие системы подменялись. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
