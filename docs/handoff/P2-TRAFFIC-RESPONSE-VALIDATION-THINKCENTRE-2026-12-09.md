# ThinkCentre · P2 · неполный ответ при чтении отчёта о трафике

Быстрый возврат к прежнему периоду принят на `f698d17b`. Все 89 проверок прошли без пропусков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/aaf677afe9c4171a073f59e037c07947ab141d32/docs/reports/2026-12-09T1027Z_p2-traffic-period-requests.md)

Web и Qt проверяют структуру и счётчики отчёта перед показом. При неполном ответе HTTP 200 клиент показывает последний действительный отчёт выбранного периода с предупреждением и повторяет запрос через обычный интервал повтора.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-traffic-response-validation-2026-12-09-037fc4d` |
| Кандидат | `037fc4df3bcd726344e5e602a58c75d81f6afa2e` |
| Родитель и предок бандла | `ff81a44e7377d1d733d8498c5d6e90c077b30cfa` |
| Ветка бандла | `refs/heads/test/p2-traffic-response-validation-20261209` |
| SHA-256 бандла | `16ce680fd2999e33c16ee311bde773b640383975d1108a3f09dfe356a9ff4d4d` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback гостя.

~~~bash
#!/usr/bin/env bash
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
parent=ff81a44e7377d1d733d8498c5d6e90c077b30cfa
candidate=037fc4df3bcd726344e5e602a58c75d81f6afa2e
ref=refs/heads/test/p2-traffic-response-validation-20261209
card=docs/handoff/P2-TRAFFIC-RESPONSE-VALIDATION-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-traffic-response-validation.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-traffic-response-validation.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 16ce680fd2999e33c16ee311bde773b640383975d1108a3f09dfe356a9ff4d4d \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -c http.version=HTTP/1.1 -C "$work/git" fetch --depth=1 --no-tags "$origin" "$parent"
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

## B. Проверка неполного отчёта и восстановления

Используйте Node.js 18 или новее и Python с pytest, PyQt6 и QtSvg. Для Qt используется демонстрационная панель и режим `offscreen`. Выполните доступные фазы и сохраните первую ошибку.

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
phase TRAFFIC-API 180s tests/test_panel.py::test_traffic_reader_keeps_the_http_contract_after_database_failure \
    tests/test_panel.py::test_traffic_keeps_counters_when_individual_label_and_quota_fields_are_damaged \
    tests/test_usage.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `WEB`. После действительного отчёта за семь дней передайте HTTP 200 с объектом вместо списка устройств, с отсутствующей строкой шлюза при наличии WAN и со строковым счётчиком подписки. В каждом случае должны остаться прежние цифры и предупреждение. При действительном ответе следующего запроса цифры обновляются. Повторите смену периода и истечение сессии.
- `QT`. После действительного отчёта передайте HTTP 200 с булевым счётчиком WAN. Должны остаться прежние цифры и выбранный период. Проверьте прежний случай отказа от панели и повтор чтения с обновлением отчёта.
- `TRAFFIC-API`. Сверьте авторизацию, GET/HEAD, прежние ответы после ошибки SQLite и действительные строки при повреждённых сопутствующих данных.

Опубликуйте один обезличенный отчёт `<UTC>_p2-traffic-response-validation.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
