# ThinkCentre · P2 · чтение отчёта о трафике под нагрузкой

Flash, выполните один изолированный проход. [Tailscale R2 принят](https://github.com/1521572-lang/xgw/blob/728627b94dc378db79ee8cb2aca5efe82ba4d41f/docs/reports/2026-12-12T1956Z_p2-tailscale-status-r2.md). В этом задании используйте обычного пользователя, временные каталоги, тестовые базы и локальные HTTP-фикстуры. Рабочий шлюз, реальные данные, Tailscale, службы, /opt/xgw, GUI владельца и телефон не трогать. Без sudo и установки. При любом результате нужен один обезличенный отчёт.

## Контракт

- Panel принимает прежние GET и HEAD /api/traffic. Доступ даёт текущая cookie панели. Одноразовый код входа действует 60 секунд, Max-Age cookie составляет 31 536 000 секунд. Сервер сверяет cookie с действующим токеном до чтения и при возврате отчёта. При отзыве сессии ожидается 401, при исчезновении разрешённого Host для Serve ожидается 403. Перезапуск с тем же токеном сохраняет вход. В IPC, отдельный HTTP-процесс и API телефона данные отчёта не передаются.
- PanelTraffic ограничивает число одновременных вызовов usage.report двумя на экземпляр панели. При занятости запрос не ждёт и не читает SQLite. Формат отказа прежний, HTTP 200 и JSON с days и error. База и алгоритм сводки остаются у usage.report и Store. Отчёт не кэшируется. В CLI используется тот же снимок без ограничения панели.
- Первое значение days определяет период 1, 7 или 30 дней. Пустое, пропущенное и неподдерживаемое значение дают сутки. HEAD возвращает длину без тела. Клиенты сохраняют период и повторяют чтение после ошибки.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-traffic-read-2026-12-12-e3848553` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/e38485530a90db8d1989478d2ad50f57dab1f9a6) | `e38485530a90db8d1989478d2ad50f57dab1f9a6` |
| Родитель и предок бандла | `4328335155104d10c853889b02cdd973eee35cfe` |
| Ветка бандла | `refs/heads/test/p2-panel-traffic-read-20261212` |
| SHA-256 бандла | `223a10b6694bcc0fef889a44fb38bf086f6d64d150bc080e8ccf807c993cea50` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=e38485530a90db8d1989478d2ad50f57dab1f9a6
parent=4328335155104d10c853889b02cdd973eee35cfe
ref=refs/heads/test/p2-panel-traffic-read-20261212
card=docs/handoff/P2-PANEL-TRAFFIC-READ-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-panel-traffic-read.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-traffic.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 223a10b6694bcc0fef889a44fb38bf086f6d64d150bc080e8ccf807c993cea50 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(packaging/release-files.txt src/xgw/watch/panel.py src/xgw/watch/panel_traffic.py tests/test_build_release.py tests/test_gui_qt.py tests/test_panel.py tests/test_panel_reads_web.cjs)
git -C "$repo" diff --name-only "$parent" "$candidate" >"$work/files"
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
suite READ tests/test_panel.py -k 'test_traffic_read_'
suite SNAPSHOT tests/test_usage.py tests/test_store.py
suite CLI tests/test_cli_commands.py -k traffic
suite PANEL tests/test_panel.py tests/test_appapi.py
suite QT tests/test_gui_qt.py tests/test_gui_listing.py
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
# Отдельная копия кода родителя с одним модулем тестов из кандидата.
mkdir "$work/replay"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/replay"
cp tests/test_panel.py "$work/replay/tests/test_panel.py"
(cd "$work/replay" && suite BEFORE tests/test_panel.py -k 'test_traffic_read_')
~~~

## C. Критерии

1. Сверьте JUnit. В BEFORE ожидаются пять успешных вариантов старого запроса и четыре расхождения с новым контрактом. Ранее третий запрос доходил до чтения, два запроса при смене токена (GET и HEAD) и один при отключении Serve получали 200. RC=1 допустим только с этими четырьмя падениями по результату. Тайм-аут, сбой импорта или неполный сбор не считаются подтверждением. В READ эти же девять случаев должны пройти без пропусков. Повторы READ входят в PANEL, BEFORE считайте отдельно.
2. Убедитесь, что после ошибки ввода-вывода обе позиции свободны, два чтения пересекаются, дополнительные GET и HEAD не вызывают usage.report, главная страница доступна. После освобождения возврат к 30 дням успешен. Сверьте отсутствие содержимого снимка в ответах 401 и 403, повторный вход и рестарт панели с прежним токеном.
3. В SNAPSHOT проверьте общую транзакцию трафика и квот при параллельной записи, чтение пустой и старой базы без миграции. В PANEL проверьте восстановление после повреждения БД и равенство с JSON CLI для 1, 7 и 30 дней. В CLI проверьте ошибочные периоды и повреждённые квоты. Допустим штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN.
4. В WEB проверьте TAP и новый случай busy traffic reader, повтор через 10 секунд и сохранение 30 дней. В QT нужен параметр busy в test_traffic_retries_the_selected_period_after_a_panel_error, сохранение последней таблицы, повтор после перезапуска и обновление с 9 до 12 КБ за 7 дней. В PACKAGE проверьте состав архива и обязательное наличие panel_traffic.py в манифесте. Для Ruff сравните четыре общих файла и отдельно новый panel_traffic.py.
5. При неожиданном сбое повторите точный nodeid отдельно и на родителе, если там есть этот тест. Используйте `(cd "$work/parent" && suite BASELINE '<nodeid>')` с отдельными именами для повторов. Не редактируйте исходники при повторе.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-traffic-read.md`. Укажите ID, полный SHA коммита ТЗ, кандидата, родителя, ветку и SHA-256 бандла. Укажите версии, исходы PIN, Ruff, BEFORE, READ, SNAPSHOT, CLI, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите сравнение BEFORE и READ, результаты независимых фаз и первого сбоя. Подтвердите изоляцию. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
