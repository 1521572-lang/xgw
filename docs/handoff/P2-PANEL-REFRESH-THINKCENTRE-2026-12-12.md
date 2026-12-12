# ThinkCentre · P2 · ручное обновление подписок

Flash, выполните один изолированный проход. [Чтение списка FreePool принято](https://github.com/1521572-lang/xgw/blob/1a57ce768be12e0a4d7d1ff6e0250562e852ec00/docs/reports/2026-12-12T2036Z_p2-panel-pool-read.md). В этом задании используйте обычного пользователя, временные каталоги, локальные HTTP-фикстуры, имитацию демона и тестовый клиент телефона. Без sudo, установки, доступа к реальным подпискам и изменения рабочего шлюза. Не трогайте службы, /opt/xgw, GUI владельца и телефон. При любом результате нужен один обезличенный отчёт.

## Контракт

- Прежний POST /api/refresh принимает пустое тело или объект JSON. Нужны разрешённый Host, текущая cookie и заголовок X-XGW-Panel со значением 1. Проверки Origin и Sec-Fetch-Site сохранены. Одноразовый код входа действует 60 секунд, Max-Age cookie составляет 31 536 000 секунд. После ожидания блокировки и перед передачей заявки повторно проверяются Host и сессия. При отзыве токена ожидается 401, при отключении адреса Serve ожидается 403.
- Panel сериализует команды. panel_refresh проверяет готовность, сохранённые источники и режим работы, затем передаёт заявку текущему демону. Очередь, объединение повторов и ожидание WAN остаются у демона. Прежний ответ HTTP 200 содержит ok, text и notes. Успех означает передачу заявки. Сбой передачи возвращает ok=false, без подробностей исключения и автоматического повтора.
- Команда телефона по-прежнему проходит через подписанный API приложения. Оба формата команды поддерживаются. Для CLI отдельная команда не добавлена. Проверить работу существующих Web и Qt на локальных данных. IPC и формат снимка не менялись.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-refresh-2026-12-12-f5f3ea65` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/f5f3ea6527bb2c5e00c4f21528854837bbf0e000) | `f5f3ea6527bb2c5e00c4f21528854837bbf0e000` |
| Родитель и предок бандла | `58262bde6b97d48133f5db0f18c1b57ecf43f9ca` |
| Ветка бандла | `refs/heads/test/p2-panel-refresh-20261212` |
| SHA-256 бандла | `5451f350c9af177d8d6f006364e575a3cf95af10f4afddb4174073c324b588e5` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=f5f3ea6527bb2c5e00c4f21528854837bbf0e000
parent=58262bde6b97d48133f5db0f18c1b57ecf43f9ca
ref=refs/heads/test/p2-panel-refresh-20261212
card=docs/handoff/P2-PANEL-REFRESH-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-panel-refresh.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-panel-refresh.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 5451f350c9af177d8d6f006364e575a3cf95af10f4afddb4174073c324b588e5 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(packaging/release-files.txt src/xgw/watch/panel.py src/xgw/watch/panel_refresh.py tests/test_appapi.py tests/test_build_release.py tests/test_panel.py)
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
suite REFRESH tests/test_panel.py tests/test_appapi.py -k 'test_panel_refresh_'
suite DAEMON tests/test_daemon.py \
    -k 'refresh_request or manual_refresh or refresh_waits or subscription_poll or queued_server_request or manual_requests_are_kept'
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
(cd "$work/replay" && suite BEFORE tests/test_panel.py tests/test_appapi.py -k 'test_panel_refresh_')
~~~

## C. Критерии

1. Сверьте JUnit. В BEFORE ожидаются четыре успеха и восемь расхождений. На родителе работают прежний POST, рестарт панели и оба формата команды телефона. При отзыве токена и отключении Serve во время ожидания и чтения конфигурации прежняя панель вызывает демон в четырёх случаях. При замене получателя в трёх случаях она вызывает прежний объект. При подставленной ошибке передачи возвращается сообщение об ошибке записи настроек. Сверьте причины по каждому nodeid. Тайм-аут, сбой импорта или неполный сбор не засчитываются. На кандидате REFRESH ожидается 12/12 без пропусков. Повтор REFRESH входит в PANEL, BEFORE считайте отдельно.
2. Убедитесь, что после отказов 401 и 403 демон не получил заявку, после повторного входа или возврата к локальному адресу команда проходит один раз. В случаях смены получателя проверьте готового преемника, отсутствие демона и переход в standalone. Проверка использует разные FakeDaemon. Сохранение очереди реального класса Daemon при перечитывании настроек проверяется в DAEMON на подменённой системе.
3. Проверьте прежний JSON, запрет запроса без заголовка и с чужим Origin, отказ для массива, отсутствие автоматической повторной отправки после OSError, неизменность файлов и успешный явный повтор. Рестарт панели не ставит заявку заново. Для запроса телефона проверить ровно один вызов и одно событие на каждую форму команды.
4. В DAEMON проверить ожидание WAN и возврата VPN, занятый шаг, завершение предыдущего опроса, объединение повторов и передачу очереди новому экземпляру. В PANEL проверить сохранённые источники, ошибку TOML, прежние 9 сценариев трафика и 11 списка FreePool. Возможен штатный пропуск живой проверки Xray в test_appapi без XGW_XRAY_BIN.
5. Сверьте TAP в WEB, ожидание обновления и отсутствие автоматического повтора POST при тайм-ауте. В QT проверьте текст ожидания и повторную доступность кнопки. В PACKAGE проверьте состав архива и обязательное наличие panel_refresh.py. Для Ruff сравните четыре общих файла и новый panel_refresh.py.
6. При неожиданном сбое повторите точный nodeid отдельно и на родителе, если там есть этот тест. Используйте `(cd "$work/parent" && suite BASELINE '<nodeid>')` с отдельными именами для повторов. Исходники при повторе не редактируйте.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-panel-refresh.md`. Укажите ID, полный SHA коммита ТЗ, кандидата, родителя, ветку и SHA-256 бандла. Укажите версии, исходы PIN, Ruff, BEFORE, REFRESH, DAEMON, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. Приведите сравнение BEFORE и REFRESH, результаты независимых фаз и первого сбоя. Подтвердите изоляцию и использование фикстур. Оставьте локально адреса, cookie, токены, имена устройств, пути, сырые JSON, XML и журналы. Удалите только свой временный каталог после сохранения результатов.
