# ThinkCentre · P2 · ответы команд Qt после повторного входа

Чтение Web-панели принято на `756a65f9`. В VM без SSH прошли 23 проверки Web, 25 трея, 80 панели и три Qt. В Chromium подтверждены сохранение последних данных, показ сообщения при отказе и исчезновение сообщения после повтора. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/1335cdf26f25f64ef4c09f691d290b911b7129f3/docs/reports/2026-12-08T1118Z_p2-panel-state-retry.md)

Новый кандидат привязывает обработку результата POST в Qt к тому сеансу, в котором команда отправлена. После повторного входа завершение старого запроса освобождает кнопку. Оно больше не вызывает повторную авторизацию и не показывает итог старой команды. До завершения запроса прежняя блокировка повторной отправки действует и после входа. У текущего запроса сохраняется обработка успешного ответа и `401`.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-qt-action-session-2026-12-08-3083d233` |
| Кандидат | `3083d2331836c2b6d4cf9390a9d9be5a98149c2d` |
| Родитель и предок бандла | `60d2e6ed022547999e5e15caebb5e2387cc85701` |
| Ветка бандла | `refs/heads/test/p2-qt-action-session-20261208` |
| SHA-256 бандла | `30cda04468daf65aa6a70064e67acea6a527451d08b5c7edc1436beb655240f4` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Qt работает в `offscreen` с демонстрационной панелью на loopback гостя.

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
parent=60d2e6ed022547999e5e15caebb5e2387cc85701
candidate=3083d2331836c2b6d4cf9390a9d9be5a98149c2d
ref=refs/heads/test/p2-qt-action-session-20261208
card=docs/handoff/P2-QT-ACTION-SESSION-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-qt-action-session.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-qt-session.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 30cda04468daf65aa6a70064e67acea6a527451d08b5c7edc1436beb655240f4 \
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

## B. Qt, HTTP и Web

Выполните доступные фазы и сохраните первую ошибку. Для Web используйте Node.js 18 или новее. Точечные случаи повторного входа идут отдельной фазой с выводом имён, затем входит полный набор Qt.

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
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase SESSION 120s -v \
        tests/test_gui_qt.py::test_client_keeps_new_login_when_an_old_action_finishes \
        tests/test_gui_qt.py::test_current_action_with_expired_login_asks_to_sign_in
    phase QT 720s tests/test_gui_model.py tests/test_gui_qt.py
else
    printf 'SESSION=NOT_RUN pyqt6_required\nQT=NOT_RUN pyqt6_required\n'
fi
~~~

- `SESSION`. Задержите ответ на `POST /api/scan` на демонстрационной панели. Примите новый сеанс и дождитесь успешного чтения. Отпустите сначала вариант старого `401`, затем успешный ответ старой команды. В обоих случаях Qt сохраняет текущий сеанс и не показывает старый результат. До ответа повтор команды не уходит, после ответа кнопка доступна. Следующая явная команда выполняется один раз. Отдельно проверьте `401` текущей команды.
- `QT`. Проверьте прежние вход, одноразовый код, опрос состояния, отказ связи и защиту от повторного действия. Три случая `SESSION` входят в эти числа, укажите их отдельно без суммирования.
- `PANEL` и `WEB`. Повторите границу входа, GET/HEAD, действия по прежнему контракту, чтение состояния и восстановление Web-панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-qt-action-session.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `SESSION`, `QT`, `PANEL` и `WEB`, версии среды, числа тестов и первую ошибку. Для трёх случаев `SESSION` укажите реакцию клиента и количество POST. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
