# ThinkCentre · P2 · запуск проверки сети из панели

Flash, выполните один изолированный проход. Одиночный замер принят по [отчёту R2](https://github.com/1521572-lang/xgw/blob/b1b9b1c5c585633b44b9f28eabed518ed147abac/docs/reports/2026-12-12T2229Z_p2-panel-speed-one-r2.md). В этом задании используйте временные каталоги, локальный HTTP, тестовую базу и подмену сетевых проверок. Используются только тестовые сокеты и данные. Внешние пробы, установка и изменение шлюза за рамками задания. При любом результате опубликуйте один обезличенный отчёт.

## Контракт

- POST /api/netcheck принимает пустое тело или объект JSON. Нужны разрешённый Host, действующая cookie панели и заголовок X-XGW-Panel со значением 1. Действуют прежние проверки Origin и Sec-Fetch-Site. Срок кода входа 60 секунд, Max-Age cookie 365 дней. После получения блокировки панели повторно проверяются Host и сессия. При отзыве токена ожидается 401, при отключении адреса Serve ожидается 403.
- PanelNetcheck запускает максимум одну проверку одновременно и сохраняет результат с событием в одной транзакции. При отказе запуска потока ответ остаётся HTTP 200 с полями ok, text и notes, значение ok=false. Прежний сохранённый результат остаётся доступен, повтор выполняется действием пользователя.
- В Web и Qt остаются показ сохранённого результата и состояние выполнения. CLI `xgw diag --saved-netcheck --json` читает ту же сохранённую диагностику. Телефонный API отклоняет команду запуска.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-netcheck-2026-12-13-e4b7fcbc` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/e4b7fcbc35721b31aaf26b8094a87d01814893f3) | `e4b7fcbc35721b31aaf26b8094a87d01814893f3` |
| Родитель и предок бандла | `953eb75223fb4d6a7ce8f8311ff2859d89589d4f` |
| Ветка бандла | `refs/heads/test/p2-panel-netcheck-20261213` |
| SHA-256 бандла | `0e59699f508468aa4595ca907389c2e0d9c39087d6a5b20fb092a4fc8d2cbed0` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=e4b7fcbc35721b31aaf26b8094a87d01814893f3
parent=953eb75223fb4d6a7ce8f8311ff2859d89589d4f
ref=refs/heads/test/p2-panel-netcheck-20261213
card=docs/handoff/P2-PANEL-NETCHECK-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-netcheck.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-netcheck.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 0e59699f508468aa4595ca907389c2e0d9c39087d6a5b20fb092a4fc8d2cbed0 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(src/xgw/watch/panel.py src/xgw/watch/panel_netcheck.py tests/test_appapi.py tests/test_netcheck.py)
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
suite START tests/test_netcheck.py -k 'test_panel_netcheck_'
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
(cd "$work/replay" && suite BEFORE tests/test_netcheck.py -k 'test_panel_netcheck_')
~~~

## C. Критерии

1. В BEFORE ожидаются четыре расхождения. На родителе команда с отозванной cookie или отключённым адресом Serve запускала проверку после ожидания. При RuntimeError соединение завершалось без результата команды. При OSError выдавалось сообщение об ошибке записи настроек. Сверьте причины по каждому nodeid. Тайм-аут, сбой импорта или неполный сбор не считаются подтверждением.
2. У кандидата START 4/4. После 401 и 403 рабочий поток не создан, снимок и журнал совпадают с состоянием до запроса. После восстановления доступа запускается одна проверка. При подставленном отказе Thread.start проверьте прежний результат, прежнее событие и отсутствие состояния выполнения. Затем повтор должен сохранить новый итог и одно новое событие. Повторы START входят в DIAG.
3. В DIAG проверьте один фоновый поток при повторном нажатии, сохранение результата и события вместе, восстановление после ошибки записи, невозможность записи результата прежнего процесса панели, тот же результат в CLI и чтение частично повреждённого снимка. В PANEL проверьте отклонение netcheck у телефона при подписанном запросе и прежние права панели. Возможен штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN. QUEUE 54/54 входит в PANEL.
4. В WEB и QT проверьте сохранённый результат, показ состояния выполнения, восстановление интерфейса после ошибки записи и вызов существующего POST из Qt. В PACKAGE проверьте комплектность. Сравните Ruff для четырёх изменённых файлов.
5. При неожиданном сбое повторите точный nodeid отдельно и в исходнике родителя при наличии этого теста. Для общих сценариев, добавленных в кандидате, используйте дерево replay. Назначайте отдельное имя каждому повтору. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-netcheck.md`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла. Укажите версии и исходы PIN, Ruff, BEFORE, START, DIAG, QUEUE, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите сравнение BEFORE и START и первое расхождение при неуспехе. Отметьте, какие системы подменялись. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
