# ThinkCentre · GUI XGW · временная установка, счётчики WAN и системный трей

Flash, выполните один проход на Ubuntu 24.04 обычным пользователем. [R3](https://github.com/1521572-lang/xgw/blob/aa4d5bd4dff27adc9bfffb59fb7c1219234f3cc3/docs/reports/2026-12-12T1652Z_gui-windows-dashboard-r3.md) принят изолированно. В этом проходе репетируем смену версии в одноразовом каталоге, сверяем показания реального интерфейса и открываем «Быстрый доступ» через временный значок. Поставляемые файлы R3 не менялись.

Рабочую установку, службы, основной значок, конфигурацию, сеансы, ядра и сеть оставьте как есть. Без sudo, запуска рабочего GUI, изменений пакетов, входа в панель и принудительного трафика. Не перезапускайте Plasma или KWin. При отсутствии рабочего стола выполните доступные фазы без трея. Опубликуйте один обезличенный отчёт при любом исходе.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `gui-dashboard-prefix-2026-12-12-de473522` |
| [Кандидат с помощниками](https://github.com/1521572-lang/xgw/commit/de473522f59512d99b77b74bf19296a06bace545) | `de473522f59512d99b77b74bf19296a06bace545` |
| Родитель и предок бандла | `31b1f6ac3d0b67866fa1873636ca35e8a8d7b90f` |
| Ветка бандла | `refs/heads/test/gui-dashboard-prefix-20261212` |
| SHA-256 бандла | `a2ea0c6593f8acae469a965384083845cb72b76136f9ace54878479091114082` |
| Принятый GUI R3 | `ac7287214a6224d935ace6f2803d83956e84ae0f` |
| Исходник предыдущей установки от 11 декабря | `1914cda32d140b71616a1557dafd83abffc46d3e` |

## A. Закрепление

В Bash из имеющегося клона задайте полный SHA публикации ТЗ из NEXT_STEP в `TASK_SHA`. Используйте Python с PyQt6, QtSvg и pytest из R3, при необходимости укажите абсолютный `TEST_PY`. Все шаги в одной оболочке.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=de473522f59512d99b77b74bf19296a06bace545
parent=31b1f6ac3d0b67866fa1873636ca35e8a8d7b90f
ref=refs/heads/test/gui-dashboard-prefix-20261212
card=docs/handoff/GUI-DASHBOARD-PREFIX-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-gui-dashboard-prefix.bundle
r3=ac7287214a6224d935ace6f2803d83956e84ae0f
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
repo=$(git rev-parse --show-toplevel)
run=$(mktemp -d /var/tmp/xgw-dashboard-prefix.XXXXXXXX)
mkdir "$run"/{checkout,baseline,tmp}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$r3" "$baseline"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$run/code.bundle"
printf '%s  %s\n' a2ea0c6593f8acae469a965384083845cb72b76136f9ace54878479091114082 \
    "$run/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$run/code.bundle"
test "$(git bundle list-heads "$run/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$run/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --check "$parent" "$code"
files=(docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py
       tests/test_gui_dashboard_prefix.py)
git -C "$repo" diff --name-only "$parent" "$code" >"$run/files"
printf '%s\n' "${files[@]}" | cmp - "$run/files"
git -C "$repo" diff --quiet "$r3" "$code" -- src vpn_ui packaging config.example.toml
git -C "$repo" archive "$baseline" src/xgw vpn_ui packaging config.example.toml \
    | tar -xf - -C "$run/baseline"
git -C "$repo" archive "$code" | tar -xf - -C "$run/checkout"
cd "$run/checkout"
py=${TEST_PY:-python3}
export PYTHONPATH="$PWD:$PWD/src" PYTHONDONTWRITEBYTECODE=1 TMPDIR="$run/tmp"
printf 'PIN=PASS\n'
~~~

При расхождении PIN остановитесь и опишите причину. После PIN сохраните результат каждой доступной фазы.

## B. Контракты и исходное состояние

~~~bash
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$run/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
    tail -n 10 "$run/$name.log"
}
phase QT "$py" -B -c 'from PyQt6 import QtCore, QtSvg, QtWidgets; print(QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR)'
phase LINT ruff check --no-cache "${files[@]}"
phase CONTRACTS "$py" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
    --junitxml="$run/contracts.xml" tests/test_gui_dashboard_prefix.py
phase HOST "$py" -B - "$run/baseline" <<'PY'
import sys
from pathlib import Path
from docs.helpers.install_code_readiness import readiness

info = readiness(Path(sys.argv[1]), Path.cwd(), Path("/"))
print("HOST", info["state"], "MISSING", info["missing"], "EXTRA", info["extra"],
      "DRIFT", info["drift"])
PY
~~~

Ожидаются 8/8 контрактов без пропусков и чистый Ruff. HOST читает только файлы поставки, сверяет их с двумя исходниками. Зафиксируйте фактическое состояние BASELINE, CANDIDATE, MIXED, DRIFT, INTERRUPTED либо BLOCKED при недоступности. Не исправляйте расхождения на машине. Состояние HOST не препятствует репетиции во временном каталоге.

## C. Репетиция с действующей областью уведомлений

До команды подготовьтесь открыть меню **фиолетового значка T** с подсказкой **XGW TEST**. В графическом сеансе при наличии доступа к области уведомлений оставьте `--tray`. Если рабочий стол недоступен для взаимодействия, уберите только этот флаг.

~~~bash
rc=0
env -u QT_QPA_PLATFORM "$py" -B -m docs.helpers.gui_dashboard_prefix \
    "$run/baseline" --tray 2>&1 | tee "$run/prefix.log" || rc=$?
printf 'REHEARSAL RC=%s\n' "$rc"
~~~

1. BASELINE и PREFIX должны дать PASS. Штатный метод `Installer._code()` ставит старую и новую версии в один временный каталог. Сверяются манифесты и пути импортов Qt. Полная системная установка не выполняется.
2. WAN работает без входа и без HTTP. На единственном интерфейсе маршрута IPv4 по умолчанию метод панели читает четыре снимка. Помощник сверяет ifindex и границы счётчиков с ядром, затем три скорости приёма и отдачи с точками графика. Остальные данные окна взяты из фикстуры. Требуются `COUNTERS=4 INTERVALS=3 ACTIVITY=YES` и WAN=PASS. Отсутствие активности, смена или неоднозначность маршрута дают BLOCKED. Не создавайте трафик ради результата.
3. После `TRAY_TEST_READY` в течение 150 секунд через меню **только тестового значка T** выберите «Быстрый доступ». Проверьте текст «ТЕСТ XGW», доступность всей карточки в пределах экрана и отключённые кнопки. Подождите `QUICK=VISIBLE`, закройте Esc. Если меню не поддерживается, попробуйте среднюю кнопку по T. Укажите способ, событие QUICK_MENU либо ACTIVATION, наличие QUICK=CLOSED и результат TRAY. Если значок нельзя надёжно отличить от рабочего, дождитесь тайм-аута. Не имитируйте результат прямым вызовом обработчика.
4. RESTORE должен дать PASS даже при блокировке WAN или трея. Помощник заново устанавливает базовую версию в том же каталоге, сравнивает содержимое и режимы файлов с исходными, затем удаляет временный префикс. Это репетиция возврата из исходников, без проверки аварийного восстановления рабочей машины.

RC 0 означает успех обеих фаз и возврата. RC 77 означает BLOCKED хотя бы в одной фазе. При другом коде или отсутствии RESTORE=PASS разберите первую ошибку. Не подменяйте отсутствие GUI реальным значком шлюза.

## D. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_gui-dashboard-prefix.md`. Укажите ID, SHA ТЗ, кандидата, родителя, R3, базы и SHA-256 бандла. Отдельно укажите PIN, QT, LINT, CONTRACTS, HOST, BASELINE, PREFIX, WAN, TRAY и RESTORE, версии ПО, счётчики тестов, RC и первую ошибку. Отметьте, что рабочее развёртывание и сквозной опрос работающей панели не выполнялись. Не публикуйте интерфейсы, адреса, абсолютные значения счётчиков, имена узлов, пути пользователя, снимки, XML или полные журналы. Удалите только собственный каталог прогона после сохранения результатов.
