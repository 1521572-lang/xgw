# ThinkCentre · GUI XGW в стиле Proton VPN для Windows · R2

Flash, проверьте интерфейс на Ubuntu 24.04 отдельным проходом. В [первом отчёте](https://github.com/1521572-lang/xgw/blob/ad21727670f93b9dd687d4200b4cf9a19f106dc7/docs/reports/2026-12-12T1605Z_gui-windows-dashboard.md) прошли 469 проверок, просмотр девяти PNG, демонстрация и сборка. Остались 11 замечаний Ruff и четыре действия без однозначного подтверждения. В R2 для них добавлены события Qt на данных из фикстуры. Повторять ручной просмотр демонстрации и задание M2 не требуется. Нужен один отчёт по GUI при любом исходе. Рабочее окно, шлюз, службы, каталог `/opt/xgw` и настройки пользователя оставьте без изменений. Установка и слияние в этот проход не входят.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `gui-windows-dashboard-r2-2026-12-12-3556dfed` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/3556dfed162307c648d193df145d2386276a10a4) | `3556dfed162307c648d193df145d2386276a10a4` |
| Родитель и предок бандла | `1aee286017555cc0f1298f1239c6368bda4edb11` |
| Ссылка внутри бандла | `refs/heads/test/gui-windows-dashboard-r2-20261212` |
| SHA-256 бандла | `16eae81774e81f843010671585ffe5f887593f625e3bb15ce65fcef65056e21c` |

## A. Проверка поставки

В Bash из имеющегося клона укажите в `TASK_SHA` полный SHA публикации этой карточки из NEXT_STEP. Запускайте от обычного пользователя без sudo. Используйте окружение Python с PyQt6, QtSvg, pytest и зависимостями из принятого прогона P1. При необходимости укажите абсолютный путь в `TEST_PY`. Все фазы выполняются в одной оболочке.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=3556dfed162307c648d193df145d2386276a10a4
parent=1aee286017555cc0f1298f1239c6368bda4edb11
ref=refs/heads/test/gui-windows-dashboard-r2-20261212
card=docs/handoff/GUI-WINDOWS-DASHBOARD-R2-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-gui-windows-dashboard-r2.bundle
gui=84b7775b2d69ade14097a8f5f2e3e2ecad546c59
base=22e87113a6d381965020572ae96fbac5c4143921
repo=$(git rev-parse --show-toplevel)
run=$(mktemp -d /var/tmp/xgw-gui.XXXXXXXX)
mkdir "$run"/{checkout,shots,config}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$gui" "$base"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$run/code.bundle"
printf '%s  %s\n' 16eae81774e81f843010671585ffe5f887593f625e3bb15ce65fcef65056e21c \
    "$run/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$run/code.bundle"
test "$(git bundle list-heads "$run/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$run/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --check "$parent" "$code"
git -C "$repo" archive "$code" | tar -xf - -C "$run/checkout"
test "$(git -C "$repo" rev-parse "$gui^")" = "$base"
git -C "$repo" diff --name-only "$base" "$gui" -- '*.py' >"$run/gui-files"
git -C "$repo" diff --name-only "$parent" "$code" >"$run/r2-files"
test "$(wc -l <"$run/gui-files")" -eq 21
test "$(wc -l <"$run/r2-files")" -eq 6
while IFS= read -r path; do
    grep -Fxq "$path" "$run/gui-files"
done <"$run/r2-files"
mapfile -t changed <"$run/gui-files"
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
ruff --version || true
phase LINT ruff check --no-cache "${changed[@]}"
qt_suite DASHBOARD tests/test_vpn_ui_dashboard.py
qt_suite HOME tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py tests/test_vpn_ui_sidebar.py
qt_suite TRAY tests/test_gui_qt.py tests/test_tray.py
qt_suite API tests/test_panel.py tests/test_usage.py tests/test_zapret2_panel.py \
    tests/test_gui_server_data.py tests/test_gui_model.py tests/test_gui_listing.py tests/test_gui_poll.py
qt_suite PACKAGE tests/test_build_release.py tests/test_gui_home_install.py tests/test_proton_code_live.py
ls -1 "$run/shots"
~~~

Ожидаются DASHBOARD 10, HOME 20, TRAY 67, API 349, PACKAGE 27. Сверьте 473 результата в JUnit. Для LINT проверьте весь набор из 21 файла из первого отчёта, включая шесть изменённых в R2. Ожидается чистый Ruff без исключений. Сверьте восемь PNG главного окна и настроек в двух темах и `quick.png`. Пропуск всего Qt из-за отсутствия привязки означает `BLOCKED`.

## C. Четыре действия в DASHBOARD

Для каждого случая отдельно приведите результат. Список ниже читается из JUnit после фазы B. Отсутствие записи или пропуск не подтверждает действие.

~~~bash
phase ACTIONS "$py" -B - "$run/DASHBOARD.xml" <<'PY'
import sys
import xml.etree.ElementTree as ET

cases = list(ET.parse(sys.argv[1]).iter("testcase"))
passed = 0
for name in (
    "test_header_click_sorts_speed_and_keeps_selection",
    "test_enter_expands_country_and_opens_server_details",
    "test_compact_map_opens_other_country_without_switching",
    "test_minimize_discards_wan_samples_until_two_fresh_readings",
):
    hits = [c for c in cases if c.get("name") == name]
    ok = len(hits) == 1 and not any(
        hits[0].find(tag) is not None for tag in ("failure", "error", "skipped")
    )
    print(name, "PASS" if ok else "CHECK", len(hits))
    passed += int(ok)
sys.exit(0 if passed == 4 else 1)
PY
~~~

- Два клика по столбцу скорости меняют порядок строк. После обновления сохраняются выделение и активный сервер.
- Return раскрывает страну, Enter на сервере открывает сведения именно о нём.
- В компактном окне клик по доступной метке Германии открывает её список. Активным остаётся сервер в Нидерландах.
- Сворачивание очищает график WAN. Снимок, пришедший в свёрнутом состоянии, игнорируется. После восстановления скорость появляется только со вторым новым снимком.

Фикстура считает попытки отправки команд. Ошибка при завершении теста также означает FAIL. Физическую активацию трея и реальные счётчики WAN оставьте для отдельной приёмки установленной версии.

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

В ветке `docs/thinkcentre-updates` опубликуйте один обезличенный `docs/reports/<UTC>_gui-windows-dashboard-r2.md`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Для PIN, QT, LINT, DASHBOARD, HOME, TRAY, API, PACKAGE, визуальной сверки, ACTIONS и BUILD укажите `PASS`, `FAIL` или `BLOCKED`, числа тестов и пропусков, первую ошибку и шаг воспроизведения. Приведите версии Python, Ruff и Qt, хеш архива, подтвердите отсутствие установки. Отдельно укажите непроверенные действия. Снимки, XML, полные журналы, рабочие IP, имена узлов, пути пользователя, токены и содержимое сессий исключите. После сохранения результатов удалите только созданный временный каталог.
