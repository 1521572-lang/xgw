# ThinkCentre · GUI XGW в стиле Proton VPN для Windows

Flash, проверьте интерфейс на Ubuntu 24.04 отдельным проходом. Это параллельная задача к A2 по sing-box. Нужен один отчёт по GUI при любом исходе. Рабочее окно, шлюз, службы, каталог `/opt/xgw` и настройки пользователя оставьте без изменений. Установка и слияние в этот проход не входят.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `gui-windows-dashboard-2026-12-12-84b7775b` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/84b7775b2d69ade14097a8f5f2e3e2ecad546c59) | `84b7775b2d69ade14097a8f5f2e3e2ecad546c59` |
| Родитель и предок бандла | `22e87113a6d381965020572ae96fbac5c4143921` |
| Ссылка внутри бандла | `refs/heads/test/gui-windows-dashboard-20261212` |
| SHA-256 бандла | `deea78976ef734f78d337d077ac0872f3fb1767f592353eb621160b7494cfad3` |

## A. Проверка поставки

В Bash из имеющегося клона укажите в `TASK_SHA` полный SHA публикации этой карточки из NEXT_STEP. Запускайте от обычного пользователя без sudo. Используйте окружение Python с PyQt6, QtSvg, pytest и зависимостями из принятого прогона P1. При необходимости укажите абсолютный путь в `TEST_PY`. Все фазы выполняются в одной оболочке.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=84b7775b2d69ade14097a8f5f2e3e2ecad546c59
parent=22e87113a6d381965020572ae96fbac5c4143921
ref=refs/heads/test/gui-windows-dashboard-20261212
card=docs/handoff/GUI-WINDOWS-DASHBOARD-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-gui-windows-dashboard.bundle
repo=$(git rev-parse --show-toplevel)
run=$(mktemp -d /var/tmp/xgw-gui.XXXXXXXX)
mkdir "$run"/{checkout,shots,config}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$run/code.bundle"
printf '%s  %s\n' deea78976ef734f78d337d077ac0872f3fb1767f592353eb621160b7494cfad3 \
    "$run/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$run/code.bundle"
test "$(git bundle list-heads "$run/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$run/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --check "$parent" "$code"
git -C "$repo" archive "$code" | tar -xf - -C "$run/checkout"
mapfile -t changed < <(git -C "$repo" diff --name-only "$parent" "$code" -- '*.py')
cd "$run/checkout"
py=${TEST_PY:-python3}
export PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1 XGW_UI_QT=PyQt6
export XDG_CONFIG_HOME="$run/config" XGW_DASHBOARD_SCREENSHOTS="$run/shots"
printf 'PIN=PASS\n'
~~~

При ошибке закрепления остановитесь и укажите расхождение. После успешного закрепления продолжайте доступные фазы независимо от результата остальных.

## B. Статика, Qt и контракты

~~~bash
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$run/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
    tail -n 8 "$run/$name.log"
}
qt_suite() {
    local name=$1
    shift
    phase "$name" env QT_QPA_PLATFORM=offscreen "$py" -B -m pytest -o addopts= \
        -p no:cacheprovider -q -rs --junitxml="$run/$name.xml" "$@"
}
phase QT "$py" -B -c 'from PyQt6 import QtCore, QtSvg, QtWidgets; print(QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR)'
phase LINT ruff check --no-cache "${changed[@]}"
qt_suite DASHBOARD tests/test_vpn_ui_dashboard.py
qt_suite HOME tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py tests/test_vpn_ui_sidebar.py
qt_suite TRAY tests/test_gui_qt.py tests/test_tray.py
qt_suite API tests/test_panel.py tests/test_usage.py tests/test_zapret2_panel.py \
    tests/test_gui_server_data.py tests/test_gui_model.py tests/test_gui_listing.py tests/test_gui_poll.py
qt_suite PACKAGE tests/test_build_release.py tests/test_gui_home_install.py tests/test_proton_code_live.py
ls -1 "$run/shots"
~~~

Сверьте числа в JUnit. Пропуск всего Qt из-за отсутствия привязки означает `BLOCKED`. Для предупреждений Ruff укажите файл и строку, разделите новые и унаследованные. Проверьте восемь PNG главного окна и настроек в двух темах и `quick.png`. Не публикуйте снимки, XML или полные журналы.

## C. Интерактивный просмотр

В графической сессии из той же распаковки откройте по одному два окна. Завершайте каждое крестиком. Помощник использует рабочие виджеты с примером из `tests/fixtures/gui`, без входа, отправки команд и регистрации рабочего экземпляра. Для этой проверки не запускайте `xgw gui`, `main_xgw.py` и второй значок в трее.

~~~bash
env -u QT_QPA_PLATFORM "$py" -B docs/helpers/gui_dashboard_demo.py --theme dark
env -u QT_QPA_PLATFORM "$py" -B docs/helpers/gui_dashboard_demo.py --theme light --native-titlebar --quota
~~~

- Проверьте размеры 1002×650 и 720×650. Кнопки выбора и автовыбора доступны, поля читаются. В компактном режиме значки поиска и трёх списков раскрывают панель. Esc закрывает её.
- Ctrl+1 показывает недавние серверы текущего источника. Ctrl+2 открывает страны, Ctrl+3 открывает таблицу подписок. Проверьте поиск по стране, сортировку и показ сведений по Enter. Смена фильтра и нажатие метки карты открывают список без отправки команды. Подтверждение выбора закройте кнопкой «Отмена».
- У активного узла проверьте флаг, страну, название, источник, протокол и подсветку на карте. В первом окне проверьте динамику приёма и отдачи WAN, сброс после сворачивания и восстановление после двух снимков. Во втором окне вместо графика видна квота. Все значения в предпросмотре демонстрационные.
- Ctrl+, открывает настройки. Проверьте семь переходов с возвратом в главное окно, светлую, тёмную и системную темы. Встроенные разделы сохраняют читаемость. Проверьте отсутствие наложений и обрезанных подписей.
- Сверьте быстрый доступ по `quick.png` и результату `test_tray_quick_access_reuses_guarded_actions`. Физическую активацию из системного трея и показ реальных счётчиков оставьте до отдельной приёмки установленной версии.

Если нет графической сессии, зафиксируйте `INTERACTIVE=BLOCKED` и всё равно завершите проверку снимков и сборку.

## D. Сборка без установки

~~~bash
phase BUILD "$py" -B packaging/build_release.py --output "$run/dist"
if [[ -d "$run/dist" ]]; then
    (
        set -e
        cd "$run/dist"
        sha256sum --strict -c ./*.tar.gz.sha256
        tar -tzf ./*.tar.gz >"$run/files"
        grep -Fx xgw/vpn_ui/xgw/locations.py "$run/files"
        grep -Fx xgw/src/xgw/gui/proton-files.txt "$run/files"
        sha256sum ./*.tar.gz
    )
fi
~~~

## E. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте один обезличенный `docs/reports/<UTC>_gui-windows-dashboard.md`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Для PIN, QT, LINT, DASHBOARD, HOME, TRAY, API, PACKAGE, визуальной сверки, INTERACTIVE и BUILD укажите `PASS`, `FAIL` или `BLOCKED`, числа тестов и пропусков, первую ошибку и шаг воспроизведения. Приведите версии Python и Qt, размеры окон, хеш архива, подтвердите отсутствие установки. Отдельно укажите непроверенные действия. Рабочие IP, имена узлов, пути пользователя, токены и содержимое сессий исключите. После сохранения результатов удалите только созданный временный каталог.
