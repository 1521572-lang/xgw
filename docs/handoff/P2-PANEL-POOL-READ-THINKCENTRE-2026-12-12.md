# ThinkCentre · P2 · чтение списка серверов FreePool

Flash, выполните один изолированный проход. [Чтение отчёта о трафике принято](https://github.com/1521572-lang/xgw/blob/679a448ea628257492194a404b7ab3288c0e0b54/docs/reports/2026-12-12T2016Z_p2-panel-traffic-read.md). В этом задании используйте обычного пользователя, временные каталоги, локальные HTTP-фикстуры и синтетические записи пула. Без sudo, установки, запуска опросов внешних источников, реальных туннелей и изменения рабочего шлюза. Не трогайте службы, /opt/xgw, GUI владельца и телефон. При любом результате нужен один обезличенный отчёт.

## Контракт

- Прежние GET и HEAD /api/pool требуют тот же разрешённый Host и действующую cookie панели. Одноразовый код входа действует 60 секунд, Max-Age cookie составляет 31 536 000 секунд. Перед выдачей списка панель повторно проверяет адрес и сессию. При отзыве токена ожидается 401, при отключении разрешённого адреса Serve ожидается 403. Вход сохраняется после перезапуска с тем же токеном.
- PanelPool допускает два одновременных чтения на экземпляр панели. Лимит независим от PanelTraffic. Список собирает pool.server_rows по локальным данным PoolStore со строгой проверкой. При перегрузке, ошибке чтения и изменении настроек пула или адреса проверки геоданных во время сборки ожидается тот же общий ответ 503. Пустой исправный каталог даёт 200 и servers=[]. В успешном ответе сохранены только mode, region и servers на верхнем уровне. Другие маршруты и IPC не расширены.
- Web и Qt уже повторяют запрос списка после 503. Для CLI сравниваем режим, регион и числа найденных и допущенных вариантов с тем же локальным каталогом. При ошибке декодирования в pool candidates ожидается код 1 с сообщением в stderr без частичного JSON.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-pool-read-2026-12-12-396dfb7c` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/396dfb7c74ce926530945ce66fdd2ac9021bd2f0) | `396dfb7c74ce926530945ce66fdd2ac9021bd2f0` |
| Родитель и предок бандла | `63bb31dedb97fa75ab68ab9988bd6773ef4e851c` |
| Ветка бандла | `refs/heads/test/p2-panel-pool-read-20261212` |
| SHA-256 бандла | `83008273e131e53da58f2597dc13ce2d87873c509d397d8ba4acb7a2fcd2408e` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=396dfb7c74ce926530945ce66fdd2ac9021bd2f0
parent=63bb31dedb97fa75ab68ab9988bd6773ef4e851c
ref=refs/heads/test/p2-panel-pool-read-20261212
card=docs/handoff/P2-PANEL-POOL-READ-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-panel-pool-read.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-pool.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 83008273e131e53da58f2597dc13ce2d87873c509d397d8ba4acb7a2fcd2408e "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(packaging/release-files.txt src/xgw/cli.py src/xgw/watch/panel.py src/xgw/watch/panel_pool.py tests/test_build_release.py tests/test_panel.py)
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
suite READ tests/test_panel.py -k 'test_panel_pool_read_'
suite CATALOG tests/test_freepool_sources.py
suite ROWS tests/test_freepool_traffic.py -k 'panel_rows or region_evidence or catalog_lease'
suite CLI tests/test_freepool_candidates.py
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
(cd "$work/replay" && suite BEFORE tests/test_panel.py -k 'test_panel_pool_read_')
~~~

## C. Критерии

1. Сверьте JUnit. В BEFORE ожидаются один успех (сравнение с CLI на исправном кеше) и десять расхождений. На родителе третий запрос не ограничен, четыре смены настроек приводят к выдаче старых строк, четыре отзыва доступа во время чтения дают 200. В сценарии сбоя декодера прежний CLI пропускает наружу подставленный RecursionError. Подтвердите каждую причину отдельно. Тайм-аут, сбой импорта или неполный сбор не считаются подтверждением. В READ все 11 случаев должны пройти. Повтор READ входит в PANEL, BEFORE считайте отдельно.
2. Проверьте два одновременных чтения после ошибки ввода-вывода. Дополнительные GET и HEAD должны получить 503 без нового обращения к каталогу, пока отчёт о трафике за 7 дней доступен. Затем должен вернуться свежий список. Для HEAD проверьте длину и отсутствие тела. При замене режима, региона, списка источников и адреса проверки геоданных устаревшие строки не выдаются. Повтор читает текущие настройки.
3. Проверьте отсутствие содержимого списка в ответах 401 и 403, повторный вход и рестарт панели с прежним токеном. В PANEL проверьте пустой и повреждённый кеш, возврат после ремонта и прежние девять сценариев трафика. Возможен штатный пропуск живой проверки Xray в test_appapi без XGW_XRAY_BIN.
4. В READ сверьте ответ с CLI на двух синтетических записях, из которых одна подходит региону. Байты кеша не должны измениться. В CATALOG, ROWS и CLI проверьте контрольные суммы, причины отказа, срок геоданных, пустой и нечитаемый кеш. Укажите, что RecursionError имитируется в PoolStore. Проверьте повтор после восстановления.
5. В WEB и QT подтвердите сохранение последнего списка после 503, повтор с той же сводкой и отбрасывание ответа для прежнего региона. Проверьте сохранение запроса поиска в Qt. В PACKAGE проверьте состав архива и обязательное наличие panel_pool.py. Для Ruff сравните четыре общих файла и новый panel_pool.py.
6. При неожиданном сбое повторите точный nodeid отдельно и на родителе, если там есть этот тест. Используйте `(cd "$work/parent" && suite BASELINE '<nodeid>')` с отдельными именами для повторов. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-pool-read.md`. Укажите ID, полный SHA коммита ТЗ, кандидата, родителя, ветку и SHA-256 бандла. Укажите версии, исходы PIN, Ruff, BEFORE, READ, CATALOG, ROWS, CLI, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите сравнение BEFORE и READ, результаты независимых фаз и первого сбоя. Подтвердите изоляцию. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
