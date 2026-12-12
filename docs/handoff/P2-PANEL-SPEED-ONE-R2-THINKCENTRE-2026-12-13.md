# ThinkCentre · P2 · повтор проверки одиночного замера с телефона

Flash, выполните один изолированный повтор. [Первый отчёт](https://github.com/1521572-lang/xgw/blob/fb90d144cd34fbdfd70fdb3834b6c5355ed679ac/docs/reports/2026-12-12T2210Z_p2-panel-speed-one.md) подтвердил 12 из 14 сценариев одиночного замера. В двух тестах телефона запрос по тегу proxy-de-bbbb получил HTTP 200 и сообщение о сервере DE-1. Тест ожидал DE-2. Исправлен тестовый текст. Сначала проверяется единственная заявка с отпечатком bbbb2222, затем точные поля ответа и одно событие на запрос.

Используйте временные каталоги, локальный HTTP, тестовый клиент телефона и подмену демона. Для тестов очереди используйте существующие фикстуры watchdog. Опрос реальных серверов, изменение служб и установка на шлюз за рамками этого ТЗ. При любом результате опубликуйте один обезличенный отчёт.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-speed-one-r2-2026-12-13-91b1a0e5` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/91b1a0e54d966c43bbee83b8990398a2313b8e2a) | `91b1a0e54d966c43bbee83b8990398a2313b8e2a` |
| Родитель и предок бандла | `3da970a360a5a7807f20f7a15f10db7d57241a8e` |
| Ветка бандла | `refs/heads/test/p2-panel-speed-one-r2-20261213` |
| SHA-256 бандла | `a859fe8b5e902fe2add3cfc3e52f9ab0d335072daf3d5165d95d85b31d0e2328` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=91b1a0e54d966c43bbee83b8990398a2313b8e2a
parent=3da970a360a5a7807f20f7a15f10db7d57241a8e
ref=refs/heads/test/p2-panel-speed-one-r2-20261213
card=docs/handoff/P2-PANEL-SPEED-ONE-R2-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-speed-one-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-speed-one-r2.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' a859fe8b5e902fe2add3cfc3e52f9ab0d335072daf3d5165d95d85b31d0e2328 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
first=548d6e2f35e1b36832fa3d15660339d059386f0a
baseline=ea92dedaddb63da71a730fd0458023e73e3ef71e
test "$(git -C "$repo" rev-parse "$first^")" = "$baseline"
git -C "$repo" diff --exit-code "$parent" "$candidate" -- src android vpn_ui packaging
git -C "$repo" diff --exit-code "$first" "$candidate" -- src android vpn_ui packaging
files=(tests/test_appapi.py)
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
phone_tests='panel_server_request and phone and single'
(cd "$work/parent" && suite BEFORE tests/test_appapi.py -k "$phone_tests")
suite PHONE tests/test_appapi.py -k "$phone_tests"
single_tests='(panel_server_request and single) or panel_speed_one'
suite SINGLE tests/test_panel.py tests/test_appapi.py -k "$single_tests"
suite QUEUE tests/test_panel.py tests/test_appapi.py \
    -k '(panel_server_request and (scan or refresh or speed)) or panel_scan or panel_speed_waits'
suite DAEMON tests/test_daemon_main.py tests/test_daemon.py \
    -k 'speed or measurement or queued_server_request or manual_requests_are_kept'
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
# Исходники до доработки одиночного замера, тесты из R2.
mkdir "$work/replay"
git -C "$repo" archive "$baseline" | tar -xf - -C "$work/replay"
cp tests/test_panel.py tests/test_appapi.py "$work/replay/tests/"
(cd "$work/replay" && suite BASELINE tests/test_panel.py tests/test_appapi.py -k "$single_tests")
~~~

## C. Критерии

1. В BEFORE ожидаются два падения из-за имени DE-2 в старом тесте. В PHONE оба варианта команды должны пройти. Для каждого проверьте ровно одну заявку с отпечатком bbbb2222, HTTP 200, поля ok, text и notes, имя DE-1 и ровно одно событие. Ошибка импорта, отсутствие тестов и тайм-аут не подтверждают расхождение.
2. В BASELINE используйте исправленные тесты с кодом до доработки одиночного замера. Ожидаются 10 исходных расхождений и 4 успеха, включая оба формата команды телефона. На кандидате SINGLE 14/14 и QUEUE 40/40. Повторы PHONE, SINGLE и QUEUE входят в PANEL, BEFORE и BASELINE считайте отдельно.
3. Сверьте DAEMON, QT, WEB, PACKAGE и PANEL с первым отчётом с учётом исправленных тестов телефона. Возможен штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN. Для Web приведите конкретный случай ожидания одного сервера по TAP.
4. На обоих деревьях Ruff проверяет изменённый tests/test_appapi.py. Укажите версию Ruff и исходы. PIN должен подтвердить совпадение исходников приложения и поставки с кандидатом первого прохода.
5. При неожиданном сбое повторите точный nodeid в отдельном запуске и укажите первый сбой. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-speed-one-r2.md`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла. Укажите версии и исходы PIN, Ruff, BEFORE, PHONE, BASELINE, SINGLE, QUEUE, DAEMON, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите результат сравнения исходников и оба ответа на телефонную команду в обезличенном виде. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
