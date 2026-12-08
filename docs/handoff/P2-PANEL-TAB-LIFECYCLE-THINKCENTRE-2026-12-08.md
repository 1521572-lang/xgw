# ThinkCentre · P2 · активность вкладки панели и открытие из трея

Проверка сети принята на `404c053f`. Прошли 39 проверок диагностики, 94 панели и одна Qt. В следующем кандидате активность вкладки обновляется по явному сигналу в авторизованном локальном GET. Обычные запросы состояния и HEAD получают прежний ответ. Для трея закрытие и скрытие имеют приоритет над более ранним опросом. [Отчёт проверки сети](https://github.com/1521572-lang/xgw/blob/6ca4c6c8c1ae2a0ee4413cc2eb2f397a7e93a6ec/docs/reports/2026-12-08T0745Z_p2-netcheck-event-snapshot.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-panel-tab-lifecycle-2026-12-08-42dc4293` |
| Кандидат | `42dc42932e81963691ab214a0d2f2282252aff71` |
| Родитель и предок бандла | `3003b9f2806c2f88307310da66b4dc90291c8b56` |
| Ветка бандла | `refs/heads/test/p2-panel-tab-lifecycle-20261208` |
| SHA-256 бандла | `debed46a77577c9a89a4c05b6db174b96bc8602c29fd6737151a2f366af7bd1f` |

## A. Закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и абсолютный `TEST_PY` с pytest. Укажите полный `TASK_SHA` новой карточки. Используются демонстрационная панель на loopback, подменённые часы и функции открытия окна и браузера. Для Qt используется демонстрационная панель и `offscreen`.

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
parent=3003b9f2806c2f88307310da66b4dc90291c8b56
candidate=42dc42932e81963691ab214a0d2f2282252aff71
ref=refs/heads/test/p2-panel-tab-lifecycle-20261208
card=docs/handoff/P2-PANEL-TAB-LIFECYCLE-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-panel-tab-lifecycle.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-panel-tab.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' debed46a77577c9a89a4c05b6db174b96bc8602c29fd6737151a2f366af7bd1f \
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

## B. Трей и клиенты панели

В той же оболочке прогоните фазы. После ошибки продолжайте остальные фазы и сохраните первый сбой.

~~~bash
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

- `TRAY`. Свежий сигнал закрытия выше прежней отметки опроса. После нового опроса вкладка снова доступна. Скрытая вкладка ждёт нового фокуса в пределах штатной задержки и при отсутствии ответа открывается новое окно. Проверьте прежний допуск по токену трея.
- `PANEL`. Авторизованные GET без сигнала и HEAD получают штатный ответ без новой отметки вкладки. Проверьте вход, обычное чтение и сохранение контракта GET/HEAD.
- `QT`. Повторите вход, получение состояния и паузу после разрыва связи со штатным API в демонстрационной сцене.

Опубликуйте один обезличенный отчёт `<UTC>_p2-panel-tab-lifecycle.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `TRAY`, `PANEL` и `QT`, версии среды, числа тестов и первую ошибку. Журналы оставьте в закрытой VM. При недоступной фазе укажите причину и результаты доступных фаз.
