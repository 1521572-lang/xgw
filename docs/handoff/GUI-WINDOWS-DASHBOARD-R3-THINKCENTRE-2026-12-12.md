# ThinkCentre · GUI XGW в стиле Proton VPN для Windows · R3

Flash, выполните короткую изолированную проверку на Ubuntu 24.04. Нужен один обезличенный отчёт при любом исходе. Рабочее окно, шлюз, службы, настройки и `/opt/xgw` оставьте без изменений. Установка и слияние в задание не входят.

В [отчёте R2](https://github.com/1521572-lang/xgw/blob/50e3beedcfe547e71b2224c9f17e11c4716cf118/docs/reports/2026-12-12T1633Z_gui-windows-dashboard-r2.md) на `3556dfed` прошли 472 из 473 проверок. В семи запусках ожидание сортировки пропускало резервный сервер с измеренной скоростью. Для R3 изменён только тест. При успешном PIN сохраняются результаты R2 для HOME, TRAY, API, PACKAGE, девяти снимков и сборки. Повторять их не требуется.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `gui-windows-dashboard-r3-2026-12-12-ac728721` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/ac7287214a6224d935ace6f2803d83956e84ae0f) | `ac7287214a6224d935ace6f2803d83956e84ae0f` |
| Родитель и предок бандла | `64916cad9f6765f60485fe19340fee1e7a966106` |
| Ссылка внутри бандла | `refs/heads/test/gui-windows-dashboard-r3-20261212` |
| SHA-256 бандла | `d6f865504852d25985dde31e76db7205442329d1dcae9149ac6758dcfe66096d` |

## A. Проверка поставки

В Bash из имеющегося клона укажите в `TASK_SHA` полный SHA публикации этой карточки из NEXT_STEP. Запускайте от обычного пользователя без sudo. Используйте окружение Python с PyQt6, QtSvg, pytest и зависимостями из принятого прогона P1. При необходимости укажите абсолютный путь в `TEST_PY`. Все фазы выполняются в одной оболочке.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=ac7287214a6224d935ace6f2803d83956e84ae0f
parent=64916cad9f6765f60485fe19340fee1e7a966106
ref=refs/heads/test/gui-windows-dashboard-r3-20261212
card=docs/handoff/GUI-WINDOWS-DASHBOARD-R3-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-gui-windows-dashboard-r3.bundle
r2=3556dfed162307c648d193df145d2386276a10a4
suite=tests/test_vpn_ui_dashboard.py
repo=$(git rev-parse --show-toplevel)
run=$(mktemp -d /var/tmp/xgw-gui.XXXXXXXX)
mkdir "$run"/{checkout,config}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$r2"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$run/code.bundle"
printf '%s  %s\n' d6f865504852d25985dde31e76db7205442329d1dcae9149ac6758dcfe66096d \
    "$run/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$run/code.bundle"
test "$(git bundle list-heads "$run/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$run/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --check "$parent" "$code"
git -C "$repo" archive "$code" | tar -xf - -C "$run/checkout"
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$suite"
git -C "$repo" diff --exit-code --quiet "$r2" "$code" -- . \
    ":(exclude)$suite" ':(exclude)docs/handoff/NEXT_STEP.md' \
    ':(exclude)docs/plans/ROADMAP.md' ':(exclude)docs/plans/STATUS-INDEX.md'
cd "$run/checkout"
py=${TEST_PY:-python3}
export PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1 XGW_UI_QT=PyQt6
export XDG_CONFIG_HOME="$run/config"
unset XGW_DASHBOARD_SCREENSHOTS
printf 'PIN=PASS\n'
~~~

При ошибке закрепления остановитесь и укажите расхождение. После успешного закрепления продолжайте доступные фазы независимо от результата остальных.

## B. Статика, сортировка и главный экран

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
phase LINT ruff check --no-cache "$suite"
case_name=test_header_click_sorts_speed_and_keeps_selection
for n in 1 2 3; do
    qt_suite "SORT$n" "$suite::$case_name"
done
qt_suite DASHBOARD "$suite"
phase RESULTS "$py" -B - "$run" "$case_name" <<'PY'
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

folder, target = Path(sys.argv[1]), sys.argv[2]
required = {
    target,
    "test_enter_expands_country_and_opens_server_details",
    "test_compact_map_opens_other_country_without_switching",
    "test_minimize_discards_wan_samples_until_two_fresh_readings",
}
bad = False
for phase in ("SORT1", "SORT2", "SORT3", "DASHBOARD"):
    path = folder / f"{phase}.xml"
    expected = required if phase == "DASHBOARD" else {target}
    total = 10 if phase == "DASHBOARD" else 1
    try:
        cases = list(ET.parse(path).iter("testcase"))
    except (OSError, ET.ParseError):
        print(phase, "missing or invalid XML")
        bad = True
        continue
    names = [c.get("name") for c in cases]
    issues = [c.get("name") for c in cases
              if any(c.find(tag) is not None for tag in ("failure", "error", "skipped"))]
    ok = len(names) == len(set(names)) == total and expected.issubset(names) and not issues
    print(phase, len(names), "PASS" if ok else "CHECK", issues)
    bad |= not ok
sys.exit(int(bad))
PY
~~~

## C. Критерии и отчёт

- QT и LINT завершаются с RC=0. В SORT1–SORT3 один и тот же случай должен пройти трижды в отдельных процессах. В DASHBOARD ожидаются 10/10, включая все четыре действия из R2. У всех запусков и RESULTS нужен RC=0, без пропусков, ошибок и падений. Отсутствие PyQt6 означает BLOCKED.
- Первый клик даёт NL 87,3 → PL 63,4 → DE 41,0 Мбит/с, второй даёт DE → PL → NL. После обновления DE до 100 Мбит/с ожидается PL → NL → DE. Строки без замеров остаются в конце. Выделение остаётся на DE, активный сервер на NL, команды не отправляются.
- В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_gui-windows-dashboard-r3.md`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, версии Python, Qt и Ruff, исход каждой фазы, числа проверок и первую ошибку с воспроизведением. Повторы сортировки считайте отдельно. Не записывайте перенесённые результаты R2 как новые прогоны.
- Подтвердите отсутствие установки. Физическая активация трея и реальные счётчики WAN остаются для отдельной приёмки. Не публикуйте XML, полные журналы, рабочие адреса, данные сессий или пути пользователя. После сохранения результатов удалите только созданный временный каталог.
