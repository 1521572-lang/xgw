# ThinkCentre · P2 · замер скорости одного сервера

Flash, выполните один изолированный проход. Общий замер принят по [отчёту R2](https://github.com/1521572-lang/xgw/blob/7bec87a99b9435c2e4ab3f39b8c368bc72eda128/docs/reports/2026-12-12T2149Z_p2-panel-speed-r2.md). Используйте временные каталоги, локальный HTTP, тестовый клиент телефона и подмену демона. Для тестов очереди используйте существующие фикстуры watchdog. Опрос реальных серверов, изменение служб и установка на шлюз за рамками этого ТЗ. При любом результате опубликуйте один обезличенный отчёт.

## Контракт

- POST /api/speed/one принимает объект JSON с тегом сервера. Действуют прежние проверки Host, cookie, заголовка X-XGW-Panel, Origin и Sec-Fetch-Site. Срок кода входа 60 секунд, Max-Age cookie 365 дней. После получения блокировки и перед передачей заявки панель сверяет адрес и сессию. При отзыве токена ожидается 401, при отключении адреса Serve ожидается 403.
- Сервер ищется среди участников и запасных. Перестановка между ролями сохраняет идентичность. Демон получает отпечаток, а для старой записи без отпечатка используется тег. Пустой и неизвестный тег, цена x100 и режим standalone дают отказ. Одиночный замер доступен при отключённом общем расписании.
- После чтения состояния проверяется применённый режим и выбирается текущий демон. Ошибка передачи возвращает прежний HTTP 200 и поля ok, text, notes с ok=false. Повтор выполняет пользователь. Очередью, объединением запросов и ожиданием WAN, VPN, Xray и адреса пробы владеет демон. Подписанный API телефона принимает вложенный и прежний плоский запрос.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-speed-one-2026-12-13-548d6e2f` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/548d6e2f35e1b36832fa3d15660339d059386f0a) | `548d6e2f35e1b36832fa3d15660339d059386f0a` |
| Родитель и предок бандла | `ea92dedaddb63da71a730fd0458023e73e3ef71e` |
| Ветка бандла | `refs/heads/test/p2-panel-speed-one-20261213` |
| SHA-256 бандла | `82e2b8373f130605bb352a6f1e561b28efc1f7a01554f5ad16777354f0d994d4` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=548d6e2f35e1b36832fa3d15660339d059386f0a
parent=ea92dedaddb63da71a730fd0458023e73e3ef71e
ref=refs/heads/test/p2-panel-speed-one-20261213
card=docs/handoff/P2-PANEL-SPEED-ONE-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-speed-one.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-speed-one.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 82e2b8373f130605bb352a6f1e561b28efc1f7a01554f5ad16777354f0d994d4 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(src/xgw/watch/panel.py src/xgw/watch/panel_server_requests.py tests/test_appapi.py tests/test_panel.py)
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
# Отдельная копия кода родителя с двумя модулями тестов из кандидата.
mkdir "$work/replay"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/replay"
cp tests/test_panel.py tests/test_appapi.py "$work/replay/tests/"
(cd "$work/replay" && suite BEFORE tests/test_panel.py tests/test_appapi.py -k "$single_tests")
~~~

## C. Критерии

1. В BEFORE ожидаются четыре успеха и десять расхождений. Совместимость включает POST с тегом, перезапуск и оба формата команды телефона. Расхождения включают четыре сценария отзыва доступа, три сценария смены демона, ошибку передачи и два сценария смены демона или применённого режима при чтении строки. Тайм-аут, сбой импорта или неполный сбор не считаются подтверждением.
2. У кандидата SINGLE 14/14 и QUEUE 40/40 без пропусков. Повторы SINGLE и QUEUE входят в PANEL, BEFORE считайте отдельно. После 401 и 403 заявка отсутствует. После восстановления доступа повтор передаёт один отпечаток. При смене режима в момент чтения строки заявка отклоняется. При смене демона отпечаток передаётся актуальному получателю.
3. В PANEL проверьте смену роли, x100, неизвестный тег, выбор участника и запасного и одиночный замер без общего расписания. В DAEMON проверьте ожидание WAN, VPN, Xray и адреса пробы, раздельную очередь и объединение повторов. Для телефона сверьте ответ и ровно одно событие на запрос. Возможен штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN.
4. В WEB и QT проверьте отображение ожидания одиночного замера и доступность кнопки общего замера при отдельной заявке. Для Web приведите конкретный случай ожидания одного сервера из TAP. В PACKAGE проверьте состав поставки. Сравните Ruff для четырёх изменённых файлов.
5. При неожиданном сбое повторите точный nodeid отдельно и в исходнике родителя при наличии этого теста. Для общих сценариев, добавленных в кандидате, используйте дерево replay. Назначайте отдельное имя каждому повтору. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-speed-one.md`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла. Укажите версии и исходы PIN, Ruff, BEFORE, SINGLE, QUEUE, DAEMON, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите сравнение BEFORE и SINGLE и первое расхождение при неуспехе. Отметьте, какие системы подменялись. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
