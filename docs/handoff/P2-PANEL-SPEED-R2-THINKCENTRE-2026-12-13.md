# ThinkCentre · P2 · общий замер скорости после выхода из standalone

Flash, выполните один изолированный повтор. [Отчёт первого прохода](https://github.com/1521572-lang/xgw/blob/3858267b0eb478a83888fe06c6627e47a4dea778/docs/reports/2026-12-12T2130Z_p2-panel-speed.md) подтвердил 13 из 14 сценариев общего замера. В упавшем сценарии тест менял настройки панели, а модель демона сохраняла standalone. В R2 зафиксированы два этапа. Панель может видеть новые настройки при прежнем режиме демона. Тогда общий замер отклоняется. Когда панель получает экземпляр с применёнными настройками VPN, явный повтор передаёт ему одну заявку. Такому переходу соответствует перечитывание настроек в _cmd_run.

Используйте временные каталоги, локальный HTTP, тестовый клиент телефона и подмену демона. Для тестов очереди используйте существующие фикстуры watchdog. Опрос реальных серверов, изменение служб и установка на шлюз за рамками этого ТЗ. При любом результате опубликуйте один обезличенный отчёт.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-speed-r2-2026-12-13-197bc3a1` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/197bc3a12fc3689d9459d7dc3c7e19ecb1b64577) | `197bc3a12fc3689d9459d7dc3c7e19ecb1b64577` |
| Родитель и предок бандла | `1994ee0b16bbeef3192578ecdbe31435c1f3fdc0` |
| Ветка бандла | `refs/heads/test/p2-panel-speed-r2-20261213` |
| SHA-256 бандла | `0ff8ba14b30652431341d8de89a31ad8fa02c7753d258e3d7b90566fc1c38bd1` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=197bc3a12fc3689d9459d7dc3c7e19ecb1b64577
parent=1994ee0b16bbeef3192578ecdbe31435c1f3fdc0
ref=refs/heads/test/p2-panel-speed-r2-20261213
card=docs/handoff/P2-PANEL-SPEED-R2-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-speed-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-speed-r2.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 0ff8ba14b30652431341d8de89a31ad8fa02c7753d258e3d7b90566fc1c38bd1 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
git -C "$repo" diff --exit-code "$parent" "$candidate" -- src android vpn_ui packaging
git -C "$repo" diff --exit-code 6210b48740de908286a212a8265a22273ac4c1d6 "$candidate" -- src android vpn_ui packaging
files=(tests/test_panel.py)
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
nodeid='tests/test_panel.py::test_panel_server_request_uses_current_daemon_after_reload[speed-standalone]'
(cd "$work/parent" && suite BEFORE "$nodeid")
suite AFTER "$nodeid"
suite RECOVERY tests/test_panel.py -k 'test_panel_server_request_uses_current_daemon_after_reload'
speed_tests='(panel_server_request and speed) or panel_speed'
suite SPEED tests/test_panel.py tests/test_appapi.py -k "$speed_tests"
suite QUEUE tests/test_panel.py tests/test_appapi.py \
    -k '(panel_server_request and (scan or refresh)) or panel_scan'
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
~~~

## C. Критерии

1. В BEFORE ожидается одно падение на явном повторе после отказа в standalone, как в отчёте первого прохода. В AFTER должен пройти тот же nodeid. Тайм-аут, сбой импорта или неполный сбор не считаются подтверждением.
2. Для общего замера сначала проверить промежуточный отказ, пока панель получила новый конфиг, а демон ещё в standalone. Затем включить в сценарии готовый новый экземпляр и подтвердить одну принятую заявку. Два старых объекта должны остаться без заявок. В RECOVERY ожидается 9/9. Во всех трёх командах проверяются готовый преемник, его отсутствие и standalone.
3. Ожидаются SPEED 14/14 и QUEUE 26/26 без пропусков. Повторы AFTER, RECOVERY, SPEED и QUEUE входят в PANEL, BEFORE считайте отдельно. В DAEMON, QT, WEB, PACKAGE и PANEL сверить результаты с первым отчётом, учитывая исправленный сценарий. Возможен штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN. Для Web назвать конкретный случай ожидания speed из TAP.
4. На обоих деревьях Ruff проверяет изменённый tests/test_panel.py. Укажите версию Ruff и исходы. PIN должен подтвердить совпадение исходников приложения и поставки с кандидатом первого прохода.
5. При неожиданном сбое повторите точный nodeid отдельно. Назначайте отдельное имя каждому повтору. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-speed-r2.md`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла. Укажите версии и исходы PIN, Ruff, BEFORE, AFTER, RECOVERY, SPEED, QUEUE, DAEMON, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Отдельно укажите результат каждой стадии отказа и восстановления. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
