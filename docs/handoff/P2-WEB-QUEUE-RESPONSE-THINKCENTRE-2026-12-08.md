# ThinkCentre · P2 · ожидание ответа на команды обновления и проверки серверов

Ответы команд Qt после повторного входа приняты на `3083d233`. В VM без SSH прошли 47 проверок Qt, включая три сценария сеанса, 80 проверок панели и 23 Web без пропусков. Подтверждены освобождение кнопки после запоздалого ответа и штатный 401 текущей команды. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b729f02ab259f392975c0384f2dc849bb944cd2a/docs/reports/2026-12-08T1148Z_p2-qt-action-session.md)

Новый кандидат ограничивает ожидание ответа на `POST /api/refresh` и `POST /api/scan` в Web-панели 15 секундами. Если подтверждение не пришло, панель сообщает, что результат неизвестен, освобождает клиентскую блокировку и запрашивает актуальное состояние. Индикаторы показывают штатный статус фоновых операций. Исполнитель задач остаётся в демоне. Автоматически повторяется только чтение состояния.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-web-queue-response-2026-12-08-a8d6032c` |
| Кандидат | `a8d6032c499766a3463c8ab42273e652a6122ff2` |
| Родитель и предок бандла | `17099b185dd326cb0ca3f4670052d12bb9d6548a` |
| Ветка бандла | `refs/heads/test/p2-web-queue-response-20261208` |
| SHA-256 бандла | `78f825fbe1c872745897a86187313115a47efe3ca1e05c41a9056d05902b0180` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Используйте демонстрационную панель на loopback гостя и фикстуры watchdog.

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
parent=17099b185dd326cb0ca3f4670052d12bb9d6548a
candidate=a8d6032c499766a3463c8ab42273e652a6122ff2
ref=refs/heads/test/p2-web-queue-response-20261208
card=docs/handoff/P2-WEB-QUEUE-RESPONSE-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-web-queue-response.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-web-queue.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 78f825fbe1c872745897a86187313115a47efe3ca1e05c41a9056d05902b0180 \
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

## B. Web, HTTP, демон и Qt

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
phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py
phase DAEMON 300s \
    tests/test_daemon.py::test_refresh_request_is_served_on_the_next_tick \
    tests/test_daemon.py::test_slow_subscription_poll_runs_outside_the_step \
    tests/test_daemon.py::test_scan_request_checks_the_spares_now \
    tests/test_daemon.py::test_scan_does_not_block_watchdog
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 240s \
        tests/test_gui_qt.py::test_client_polls_one_request_at_a_time_and_acts_once \
        tests/test_gui_qt.py::test_client_keeps_new_login_when_an_old_action_finishes \
        tests/test_gui_qt.py::test_current_action_with_expired_login_asks_to_sign_in
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `WEB`. Проверьте обе команды. До таймаута повторный щелчок не отправляет второй POST. После 15 секунд появляется сообщение о неизвестном результате, запрос отменяется, уходят только GET состояния. Проверьте, что при явном последующем действии приходит штатный ответ, а успешный POST и истёкший сеанс обрабатываются прежним образом.
- `PANEL` и `DAEMON`. Повторите прежний контракт GET/HEAD и POST, границу допуска, передачу обновления и проверки серверов демону, состояние занятости и продолжение такта при медленном обновлении подписок.
- `QT`. Повторите защиту от повторной команды, поздние ответы из прежнего сеанса и 401 текущего сеанса.

## C. Браузер

При доступном локальном браузере запустите демопанель в отдельном терминале VM из распакованного дерева.

~~~bash
PYTHONPATH="$PWD/src:$PWD/tests" "$TEST_PY" -B tests/panel_demo.py --scene work --port 0
~~~

Войдите по выведенной одноразовой ссылке. В браузерном инструменте с перехватом ответов задержите только ответ одного `POST /api/refresh` демонстрационной панели дольше 15 секунд, сохраняя обычные чтения `/api/state`. Нажмите «Обновить подписки» и дождитесь сообщения о неизвестном результате. Сверьте число POST и новый GET после отмены ожидания. Если прошёл следующий штатный опрос, запишите и его. Снимите перехват и остановите демопанель. При отсутствии инструмента перехвата укажите `BROWSER=NOT_RUN` и причину. Оба таймаута проверяются детерминированно в фазе Web.

Опубликуйте один обезличенный отчёт `<UTC>_p2-web-queue-response.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `WEB`, `PANEL`, `DAEMON`, `QT` и `BROWSER`, версии среды, числа тестов и первую ошибку. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
