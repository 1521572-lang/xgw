# ThinkCentre · P2 · повтор чтения состояния Web-панели

На `3489330a` переключение вкладок принято по чистому повтору в VM без SSH. Прошли 20 проверок Web, 25 трея, 80 панели и три Qt. В двух вкладках Chromium подтверждены отсутствие запросов после уступки и штатные сигналы активной вкладки. Первый прогон исключён из-за постороннего запуска. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/eb2dca73ddc3048c26c5f7ea9c27c8a7b4031224/docs/reports/2026-12-08T1030Z_p2-panel-tab-handoff.md)

В новом кандидате возврат фокуса и завершение действия начинают актуальное чтение `/api/state`. Если прежний запрос ещё выполняется, он отменяется. Применяется только ответ текущего запроса. При задержке 10 секунд панель оставляет последнее состояние, показывает существующее сообщение о сбое связи и повторяет чтение через штатный интервал 3 секунды, пока вкладка видима.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-panel-state-retry-2026-12-08-756a65f9` |
| Кандидат | `756a65f981516862e6b9d4746c9edecd9034d01a` |
| Родитель и предок бандла | `a824b067a2701692b9b91ce8b0c8c0c24d18f71a` |
| Ветка бандла | `refs/heads/test/p2-panel-state-retry-20261208` |
| SHA-256 бандла | `3dd949a9102cfb7612d0f323065e5e7558ff691809e2bbb7e20b328bd6640c7a` |

## A. Стенд и закрепление

Повторите схему успешной приёмки. Используйте отдельную одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Демонстрационная панель слушает loopback гостя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=a824b067a2701692b9b91ce8b0c8c0c24d18f71a
candidate=756a65f981516862e6b9d4746c9edecd9034d01a
ref=refs/heads/test/p2-panel-state-retry-20261208
card=docs/handoff/P2-PANEL-STATE-RETRY-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-panel-state-retry.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-state-retry.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 3dd949a9102cfb7612d0f323065e5e7558ff691809e2bbb7e20b328bd6640c7a \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Web, трей, HTTP и Qt

Используйте Node.js 18 или новее. Выполните доступные фазы и сохраните первую ошибку. Для Qt используется демонстрационная панель и режим `offscreen`.

~~~bash
web_rc=0
node --version
timeout -k 5s 120s node --test \
    tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
    >"$work/WEB.log" 2>&1 || web_rc=$?
cat "$work/WEB.log"
printf 'WEB RC=%s\n' "$web_rc"

export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        QT_QPA_PLATFORM=offscreen timeout -k 5s "$limit" \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase TRAY 240s tests/test_tray.py
phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 240s \
        tests/test_gui_qt.py::test_window_shows_real_state_and_keeps_working_when_resized \
        tests/test_gui_qt.py::test_login_code_becomes_the_panel_cookie_once \
        tests/test_gui_qt.py::test_lost_panel_backs_off_instead_of_storming
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `WEB`. Вернувшийся фокус инициирует новый GET, ожидающий прежний ответ отменяется, позднее тело не замещает новое состояние. Проверьте ровно один таймер опроса, сохранение последнего состояния после таймаута, повтор и снятие сообщения после восстановления. Проверьте новый GET после завершения POST, прежний 401 и передачу активности между вкладками. Отмена в браузере распространяется на чтение тела ответа. [MDN · AbortController](https://developer.mozilla.org/en-US/docs/Web/API/AbortController/abort)
- `TRAY` и `PANEL`. Повторите приоритет закрытия и скрытия над прежней отметкой, открытие из трея и прежний контракт GET/HEAD. Заголовок фокуса и управление сессией проверяются штатными тестами.
- `QT`. Повторите вход, получение состояния и паузу после разрыва связи со штатным API в демонстрационной сцене.

## C. Браузер

При доступном локальном браузере запустите демопанель в отдельном терминале VM из распакованного дерева.

~~~bash
PYTHONPATH="$PWD/src:$PWD/tests" "$TEST_PY" -B tests/panel_demo.py --scene work --port 0
~~~

Откройте панель по одноразовой ссылке в чистом профиле. Дождитесь состояния, включите сохранение журнала сети и фильтр `/api/state`. Используйте инструменты браузера для имитации отказа в локальной демопанели.

1. Временно заблокируйте запросы состояния в этом браузере. Проверьте, что при ошибке на странице остаются последние данные и появляется сообщение о потере связи. Снимите блокировку. После успешного опроса сообщение исчезает.
2. Переведите фокус на соседнюю вкладку и обратно. Снова откройте панель во второй вкладке того же профиля. Уступившая вкладка закрывается или показывает сообщение о переносе. Активная получает состояние. При необходимости повторите наблюдение через журнал вкладки с сохранённой историей.
3. Остановите демопанель. Опишите наблюдения и версию браузера. При его отсутствии укажите `BROWSER=NOT_RUN` и причину. Порядок запоздалого тела и десятисекундный таймаут проверяются детерминированно в фазе Web.

Опубликуйте один обезличенный отчёт `<UTC>_p2-panel-state-retry.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `WEB`, `TRAY`, `PANEL`, `QT` и `BROWSER`, версии среды, числа тестов и первую ошибку. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
