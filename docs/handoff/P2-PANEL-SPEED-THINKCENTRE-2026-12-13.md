# ThinkCentre · P2 · общий замер скорости серверов

Flash, выполните один изолированный проход. Предыдущий этап принят по [отчёту о проверке запасных серверов](https://github.com/1521572-lang/xgw/blob/e679c6d34e0f3ee8f49ed313578ca1ef22c159d1/docs/reports/2026-12-12T2109Z_p2-panel-scan.md). Используйте временные каталоги, локальный HTTP, тестовый клиент телефона и подмену демона. Для тестов очереди используйте существующие фикстуры watchdog. Опрос реальных серверов, изменение служб и установка на шлюз за рамками этого ТЗ. При любом результате опубликуйте один обезличенный отчёт.

## Контракт

- POST /api/speed принимает прежний пустой запрос или объект JSON. Нужны разрешённый Host, действующая cookie панели и X-XGW-Panel со значением 1. Действуют прежние проверки Origin и Sec-Fetch-Site. Срок кода входа 60 секунд, Max-Age cookie 365 дней. После получения блокировки и перед передачей заявки сервер сверяет адрес и сессию. При отзыве токена ожидается 401, при отключении адреса Serve ожидается 403.
- Для общего замера проверяются сохранённые настройки и фактический режим и расписание демона, которому предназначена заявка. При отключённых замерах или до применения настроек ожидается HTTP 200 с ok=false. Ошибка передачи использует те же поля ok, text и notes. Явный повтор возможен после устранения причины. Очередью, объединением повторов и ожиданием WAN, VPN или адреса пробы владеет демон.
- Обновление подписок и проверка запасных используют общую подготовку заявки. Замер одного сервера сохраняет отдельный путь и может выполняться при отключённом общем расписании. Подписанный API телефона принимает оба формата команды. Отдельной команды CLI для общего замера панели нет.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-speed-2026-12-13-6210b487` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/6210b48740de908286a212a8265a22273ac4c1d6) | `6210b48740de908286a212a8265a22273ac4c1d6` |
| Родитель и предок бандла | `f774fd942c9f5f95acf502f53ec23aebc4649a49` |
| Ветка бандла | `refs/heads/test/p2-panel-speed-20261213` |
| SHA-256 бандла | `0f70cb06d9664941016c9c7c9558781d9f2490b5fbf766b8e797c13287868043` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=6210b48740de908286a212a8265a22273ac4c1d6
parent=f774fd942c9f5f95acf502f53ec23aebc4649a49
ref=refs/heads/test/p2-panel-speed-20261213
card=docs/handoff/P2-PANEL-SPEED-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-speed.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-speed.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 0f70cb06d9664941016c9c7c9558781d9f2490b5fbf766b8e797c13287868043 "$work/code.bundle" | sha256sum --strict -c -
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
# Отдельная копия кода родителя с двумя модулями тестов из кандидата.
mkdir "$work/replay"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/replay"
cp tests/test_panel.py tests/test_appapi.py "$work/replay/tests/"
(cd "$work/replay" && suite BEFORE tests/test_panel.py tests/test_appapi.py -k "$speed_tests")
~~~

## C. Критерии

1. В BEFORE ожидаются четыре успеха и десять расхождений. Совместимость включает пустой POST, перезапуск и оба формата команды телефона. На родителе ожидаются четыре расхождения при отзыве доступа, три при смене демона, одно при ошибке передачи, одно при выключенном расписании нового демона и одно при переходе применённого конфига в standalone во время чтения настроек. Сверьте причины по каждому nodeid. Тайм-аут, сбой импорта или неполный сбор не засчитываются. На кандидате SPEED 14/14 и QUEUE 26/26 без пропусков. Повторы SPEED и QUEUE входят в PANEL, BEFORE считайте отдельно.
2. Убедитесь, что после 401 и 403 заявка отсутствует. После возврата доступа повтор проходит один раз. При смене демона готовый преемник получает заявку, при выключенном расписании нового демона панель отклоняет заявку, а явный повтор после применения настроек проходит. При подставленном OSError проверьте прежний JSON, описание отказа и неизменность файла настроек.
3. В DAEMON проверьте повтор общего замера в текущем раунде, раздельную очередь замера одного сервера и ожидание WAN, VPN, Xray и адреса пробы. В PANEL проверьте сохранённое расписание, применённое расписание, отсутствие нужды в расписании для одиночного замера и ранее принятые контракты. Возможен штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN.
4. В WEB и QT проверьте состояние ожидания и возвращение кнопки при завершении. В PACKAGE проверьте обязательное наличие panel_server_requests.py в перечне поставки. Сравните Ruff для четырёх одинаковых путей. Прежнее I001 в panel_server_requests.py должно исчезнуть. При отличии сохраните результат машины, укажите версию Ruff и строку.
5. При неожиданном сбое повторите точный nodeid отдельно и в исходнике родителя при наличии этого теста. Для общих сценариев, добавленных в кандидате, используйте дерево replay. Назначайте отдельное имя каждому повтору. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-speed.md`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла. Укажите версии и исходы PIN, Ruff, BEFORE, SPEED, QUEUE, DAEMON, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите сравнение BEFORE и SPEED и первое расхождение при неуспехе. Отметьте, какие системы подменялись. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
