# ThinkCentre · P2 · ручная проверка запасных серверов

Flash, выполните один изолированный проход. Предыдущий этап принят по [отчёту об обновлении подписок](https://github.com/1521572-lang/xgw/blob/c2936a7c7fb54c620a9ed0eb0a7fc06e1cb775fe/docs/reports/2026-12-12T2056Z_p2-panel-refresh.md). Используйте временные каталоги, локальный HTTP, тестовый клиент телефона и подмену демона. Для тестов очереди используйте существующие фикстуры watchdog. Опрос реальных серверов, изменение служб и установка на шлюз за рамками этого ТЗ. При любом результате опубликуйте один обезличенный отчёт.

## Контракт

- POST /api/scan принимает пустое тело или объект JSON. Нужны разрешённый Host, действующая cookie панели и X-XGW-Panel со значением 1. Действуют прежние проверки Origin и Sec-Fetch-Site. Срок кода входа 60 секунд, Max-Age cookie 365 дней. После получения блокировки и перед передачей заявки сервер сверяет адрес и сессию. При отзыве токена ожидается 401, при отключении адреса Serve ожидается 403.
- Панель передаёт заявку текущему демону. Настройки и применённый режим проверяются до передачи. При сохранённом или применённом standalone ожидается отказ до возврата VPN. При ошибке передачи HTTP 200 сохраняет поля ok, text и notes, значение ok=false. Повтор выполняет пользователь. Очередью, объединением повторов и ожиданием WAN, VPN и адреса пробы владеет демон.
- Обновление подписок использует общий код подготовки заявки и сохраняет свой контракт. Для телефона сохраняются оба формата подписанной команды и одно событие на принятую заявку. Отдельной команды CLI у ручной очереди панели нет. Версии формата состояния и IPC сохраняются.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-scan-2026-12-12-0ade42ee` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/0ade42ee332fad7bacfa9c8e1a31974e8efd74f8) | `0ade42ee332fad7bacfa9c8e1a31974e8efd74f8` |
| Родитель и предок бандла | `1fa81ffcb828670e69222d5844e50ef96d05e0fb` |
| Ветка бандла | `refs/heads/test/p2-panel-scan-20261212` |
| SHA-256 бандла | `20412b4e9fdef70131658d69da519f0254c7efc1d35c00f24df89188b746c905` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=0ade42ee332fad7bacfa9c8e1a31974e8efd74f8
parent=1fa81ffcb828670e69222d5844e50ef96d05e0fb
ref=refs/heads/test/p2-panel-scan-20261212
card=docs/handoff/P2-PANEL-SCAN-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-panel-scan.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-scan.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 20412b4e9fdef70131658d69da519f0254c7efc1d35c00f24df89188b746c905 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(packaging/release-files.txt src/xgw/watch/panel.py src/xgw/watch/panel_refresh.py src/xgw/watch/panel_server_requests.py tests/test_appapi.py tests/test_build_release.py tests/test_panel.py)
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
scan_tests='(panel_server_request and scan) or panel_scan'
suite SCAN tests/test_panel.py tests/test_appapi.py -k "$scan_tests"
suite REFRESH tests/test_panel.py tests/test_appapi.py -k 'panel_server_request and refresh'
suite DAEMON tests/test_daemon.py \
    -k 'scan_request or manual_scan or queued_server_request or manual_requests_are_kept or refresh_request or manual_refresh or refresh_waits or subscription_poll'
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
(cd "$work/replay" && suite BEFORE tests/test_panel.py tests/test_appapi.py -k "$scan_tests")
~~~

## C. Критерии

1. В BEFORE ожидаются пять успехов и девять расхождений. Совместимость включает пустой POST, перезапуск, оба формата команды телефона и приоритет применённого standalone при повреждённом TOML. На родителе ожидаются четыре расхождения при отзыве доступа, три при смене демона, одно при ошибке передачи и одно при переходе применённого конфига в standalone в момент чтения настроек. Сверьте причины по каждому nodeid. Тайм-аут, сбой импорта или неполный сбор не засчитываются. На кандидате SCAN 14/14 и REFRESH 12/12 без пропусков. Повторы SCAN и REFRESH входят в PANEL, BEFORE считайте отдельно.
2. Убедитесь, что после 401 и 403 заявка отсутствует. После возврата доступа повтор проходит один раз. При смене демона готовый преемник получает заявку, при отсутствии демона и в standalone результат сообщает причину отказа. При подставленном OSError проверьте прежний JSON, сообщение об ошибке передачи, неизменность файла настроек и возможность явного повтора.
3. В DAEMON проверьте ожидание WAN, VPN и адреса пробы, объединение повторов и сохранение начатой проверки при перечитывании настроек. В PANEL проверьте прежние контракты чтения трафика и FreePool, замеров скорости и сохранённых источников подписок. Возможен штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN.
4. В WEB проверьте TAP, состояние ожидания и отсутствие автоматического повтора POST при тайм-ауте. В QT проверьте показ причины ожидания проверки и возврат кнопки при завершении. В PACKAGE проверьте обязательное наличие panel_server_requests.py в архиве и перечне поставки. Сравните Ruff для четырёх одинаковых путей, а также для прежнего panel_refresh.py и нового panel_server_requests.py.
5. При неожиданном сбое повторите точный nodeid отдельно и в исходнике родителя при наличии этого теста. Для общих сценариев, добавленных в кандидате, используйте дерево replay. Назначайте отдельное имя каждому повтору. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-scan.md`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла. Укажите версии и исходы PIN, Ruff, BEFORE, SCAN, REFRESH, DAEMON, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите сравнение BEFORE и SCAN и первое расхождение при неуспехе. Отметьте, какие системы подменялись. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
