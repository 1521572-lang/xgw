# ThinkCentre · P2 · переключение между вкладками панели

На `42dc4293` чистый повтор подтвердил 25 проверок трея, 80 панели и три Qt без пропусков. По отчёту первоначальный прогон исключён из-за параллельного запуска в той же VM. Ключ доступа к гостю отозван, итоговые числа получены после чистого повтора. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/2f2367098a840eb4a16aaaddfde4681a9c00f8f5/docs/reports/2026-12-08T0823Z_p2-panel-tab-lifecycle.md)

В новом кандидате вкладка, уступившая более новой, больше не отправляет сигнал закрытия или скрытия. Запоздалый `401` у её запросов состояния и действий больше не перезагружает страницу. Проверки активной вкладки охватывают прежние сигналы и прежнюю обработку истёкшего входа.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-panel-tab-handoff-2026-12-08-3489330a` |
| Кандидат | `3489330ac8b57fcecca489c6a14170b330414918` |
| Родитель и предок бандла | `1090d0b9a68acfe22f130076e4869443013ca07b` |
| Ветка бандла | `refs/heads/test/p2-panel-tab-handoff-20261208` |
| SHA-256 бандла | `28c577be3f8a5168450e525643ee39040e60e5e4bce9037728bb21f8fc6c0cd7` |

## A. Стенд и закрепление

Используйте отдельную одноразовую VM Ubuntu 24.04 amd64 и обычного пользователя. Работайте через консоль гостя или отдельную учётную запись с доступом только у исполнителя. Храните временные ключи и журналы в закрытом каталоге вне общего рабочего дерева. При появлении постороннего прогона отметьте отклонение и повторите приёмку в чистом госте. Используйте демонстрационную панель на loopback. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest.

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
parent=1090d0b9a68acfe22f130076e4869443013ca07b
candidate=3489330ac8b57fcecca489c6a14170b330414918
ref=refs/heads/test/p2-panel-tab-handoff-20261208
card=docs/handoff/P2-PANEL-TAB-HANDOFF-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-panel-tab-handoff.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-tab-handoff.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 28c577be3f8a5168450e525643ee39040e60e5e4bce9037728bb21f8fc6c0cd7 \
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

В той же оболочке используйте Node.js 18 или новее. Выполните все доступные фазы и сохраните первую ошибку. Для Qt используется демонстрационная панель и `offscreen`.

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

- `WEB`. При получении сообщения новой вкладки старая запрашивает закрытие. Её последующие `pagehide`, потеря видимости и фокус не создают новых запросов. Задержанные `401` в GET состояния и POST действия не вызывают перезагрузку. У активной вкладки продолжают работать штатные сигналы и повторный вход. Дождитесь итогов обоих наборов Node.
- `TRAY` и `PANEL`. Повторите приоритет закрытия и скрытия над прежней отметкой опроса, открытие из трея и чтение GET/HEAD по прежнему контракту.
- `QT`. Повторите вход, получение состояния и паузу после разрыва связи со штатным API в демонстрационной сцене.

## C. Две вкладки в браузере

Если в госте доступен графический браузер, запустите демопанель в отдельном терминале VM из распакованного дерева.

~~~bash
PYTHONPATH="$PWD/src:$PWD/tests" "$TEST_PY" -B tests/panel_demo.py --scene work --port 0
~~~

1. Откройте выведенный адрес входа в локальном чистом профиле. Дождитесь данных в первой вкладке, включите сохранение журнала Network и фильтр `/api/state` в инструментах разработчика.
2. Откройте тот же адрес панели по его пути `/` во второй вкладке того же профиля. Убедитесь, что вторая вкладка получает состояние, а первая закрывается или показывает «Панель открыта в другой вкладке». Если первая осталась, вернитесь к ней и уйдите с неё на другую страницу. В её сохранённом журнале после уступки не должно появиться запроса с `X-XGW-Focus: closed`.
3. Проверьте штатное скрытие второй вкладки при переходе на соседнюю. Для штатного закрытия уйдите со второй вкладки на другую страницу при включённом сохранении журнала. По возможности сверяйте `X-XGW-Focus: hidden` и `X-XGW-Focus: closed`. Если локальный журнал исчез при автозакрытии первой вкладки, отметьте это и повторите с первой вкладкой, у которой уже есть история переходов.
4. Остановите демопанель через Ctrl+C. При отсутствии браузера укажите `BROWSER=NOT_RUN` и причину. При частичном наблюдении укажите, какие сигналы удалось увидеть.

Событие `pagehide` зависит от сценария навигации и браузера. Фаза `WEB` проверяет вызов обработчика отдельно от наблюдения в браузере. [MDN · pagehide](https://developer.mozilla.org/en-US/docs/Web/API/Window/pagehide_event)

Опубликуйте один обезличенный отчёт `<UTC>_p2-panel-tab-handoff.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `WEB`, `TRAY`, `PANEL`, `QT` и `BROWSER`, версии среды, числа тестов и первую ошибку. Для фазы браузера укажите результат каждой вкладки и наблюдённые значения заголовка. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
