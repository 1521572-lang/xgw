# ThinkCentre · P2 · повтор проверки журнала событий

Flash, выполните один изолированный повтор. [Первый отчёт](https://github.com/1521572-lang/xgw/blob/2f72307f5a039d73e8ac057e7df0269bdf2af64b/docs/reports/2026-12-12T2330Z_p2-panel-events-read.md) подтвердил семь сценариев панели, но выявил два сбоя в тестах. Тест CLI теперь сравнивает журнал с событиями, которые существовали до добавления проверочных строк. Android-заглушка теперь поддерживает текстовые узлы DOM. PIN сверяет исходники приложения с кандидатом первого прохода.

Используйте временные каталоги, локальный HTTP, тестовую SQLite и имитированные события. Используются только тестовые сокеты и данные. Внешние пробы, сборка APK, установка и изменение шлюза за рамками задания. При любом результате опубликуйте один обезличенный отчёт.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-events-read-r2-2026-12-13-0a02ca4b` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/0a02ca4b18b053c10374d036f83271131be94330) | `0a02ca4b18b053c10374d036f83271131be94330` |
| Родитель и предок бандла | `5372fa05a41cb62943284bbf27c4ff2b376af544` |
| Ветка бандла | `refs/heads/test/p2-panel-events-read-r2-20261213` |
| SHA-256 бандла | `ae26946087ddec2c015b80cfd2b27199adbd590c66b3ce4cc536633fe6f63aac` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=0a02ca4b18b053c10374d036f83271131be94330
parent=5372fa05a41cb62943284bbf27c4ff2b376af544
ref=refs/heads/test/p2-panel-events-read-r2-20261213
card=docs/handoff/P2-PANEL-EVENTS-READ-R2-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-events-read-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-events-read-r2.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ae26946087ddec2c015b80cfd2b27199adbd590c66b3ce4cc536633fe6f63aac "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
first=d7ca851bd73f3bfe941cd8c48e3c756922e81d15
baseline=739abf0c82396d3a8f825e51e90312842853c134
test "$(git -C "$repo" rev-parse "$first^")" = "$baseline"
git -C "$repo" diff --exit-code "$parent" "$candidate" -- src android vpn_ui packaging
git -C "$repo" diff --exit-code "$first" "$candidate" -- src android vpn_ui packaging
files=(tests/test_cli_commands.py tests/test_panel_reads_web.cjs)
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
cli_test='test_status_one_shot_filters_invalid_sqlite_events'
(cd "$work/parent" && suite CLI_BEFORE tests/test_cli_commands.py -k "$cli_test")
suite CLI_AFTER tests/test_cli_commands.py -k "$cli_test"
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
    for tree in parent source; do
        rc=0
        (cd "$work/$tree" && node --test --test-name-pattern='^Android distinguishes a journal' \
            tests/test_panel_reads_web.cjs) >"$work/$tree-android.log" 2>&1 || rc=$?
        printf 'ANDROID_%s RC=%s\n' "$tree" "$rc"
        tail -n 12 "$work/$tree-android.log"
    done
    rc=0
    node --test tests/test_panel_reads_web.cjs >"$work/web.log" 2>&1 || rc=$?
    printf 'WEB RC=%s\n' "$rc"
    tail -n 12 "$work/web.log"
else
    printf 'WEB=BLOCKED\n'
fi
# Исходники до доработки журнала, исправленные тесты из R2.
mkdir "$work/replay"
git -C "$repo" archive "$baseline" | tar -xf - -C "$work/replay"
cp tests/test_netcheck.py tests/test_cli_commands.py "$work/replay/tests/"
(cd "$work/replay" && suite READ_BASELINE tests/test_netcheck.py -k "$read_tests")
(cd "$work/replay" && suite CLI_BASELINE tests/test_cli_commands.py -k "$cli_test")
~~~

## C. Критерии

1. В CLI_BEFORE ожидается одно расхождение по списку событий. В CLI_AFTER тот же сценарий должен пройти. Сверьте, что сохранились два добавленных корректных события и исходный журнал в прежнем порядке. Строки с BLOB и недопустимым временем пропущены, байты базы совпадают. CLI_AFTER входит в полный CLI.
2. ANDROID_parent должен воспроизвести ошибку отсутствующего createTextNode. ANDROID_source должен пройти все шаги перехода от ошибки чтения к пустому журналу и затем к журналу с корректным событием. Сверьте точный случай и число выполненных тестов в TAP. Он входит в полный WEB. Ошибка импорта, отсутствие тестов и тайм-аут не подтверждают расхождение.
3. В READ_BASELINE ожидаются четыре прежних расхождения и три успеха. В CLI_BASELINE ожидается одно исходное расхождение с BLOB. На кандидате READ 7/7 входит в DIAG. QUEUE 54/54 входит в PANEL. Сверьте остальные фазы с первым проходом. Возможен штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN.
4. На обоих деревьях Ruff проверяет изменённый tests/test_cli_commands.py. Сравните результаты одним выпуском Ruff. PIN должен подтвердить совпадение исходников приложения и поставки с кандидатом первого прохода.
5. При неожиданном сбое повторите точный nodeid в отдельном запуске и укажите первый сбой. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-events-read-r2.md`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла. Укажите версии и исходы PIN, Ruff, CLI_BEFORE, CLI_AFTER, ANDROID_parent, ANDROID_source, READ_BASELINE, CLI_BASELINE, READ, CLI, DIAG, QUEUE, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите результат сравнения исходников и причины расхождений в обезличенном виде. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
