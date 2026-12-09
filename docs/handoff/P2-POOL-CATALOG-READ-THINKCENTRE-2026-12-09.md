# ThinkCentre · P2 · ошибки чтения каталога FreePool

Чтение списка LAN-устройств принято на `b875c6d8`. Все 392 проверки прошли без пропусков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e0c3a85a61cefd6c9c7cb0d6590471fe1d5f746d/docs/reports/2026-12-09T0523Z_p2-panel-device-read.md)

При временном сбое чтения каталога или файла замеров `/api/pool` отвечает HTTP 503. Web и Qt могут сохранить последний успешный список и повторить запрос для той же сводки. Повреждённые длительности отдельного замера пропускаются, остальные поля строки остаются доступны.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-pool-catalog-read-2026-12-09-d12818d` |
| Кандидат | `d12818dfa64acd13d5e7618ede129c4d23c036e2` |
| Родитель и предок бандла | `34b688f2b8542f970ffcda574d211bca083ea890` |
| Ветка бандла | `refs/heads/test/p2-pool-catalog-read-20261209` |
| SHA-256 бандла | `4e56c554d0e4bdaa312b8c5561af32a17bc4146f11939d0b5723ccaecfe33398` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback гостя.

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
parent=34b688f2b8542f970ffcda574d211bca083ea890
candidate=d12818dfa64acd13d5e7618ede129c4d23c036e2
ref=refs/heads/test/p2-pool-catalog-read-20261209
card=docs/handoff/P2-POOL-CATALOG-READ-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-pool-catalog-read.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-pool-catalog-read.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 4e56c554d0e4bdaa312b8c5561af32a17bc4146f11939d0b5723ccaecfe33398 \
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

## B. Проверка ответа API и повтора чтения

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
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase POOL 480s tests/test_freepool_traffic.py tests/test_freepool_sources.py tests/test_freepool_candidates.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `PANEL`. Сверьте 401 без входа, 200 с пустым списком до первой записи, 503 для GET и HEAD при повреждении каталога или файла замеров и 200 с сервером после восстановления файла. Проверьте прежний JSON при успешном чтении и сохранение байтов повреждённого файла.
- `WEB` и `QT`. Сначала получите список, затем при опросе новой сводки верните 503. Последний успешный список остаётся виден. В следующем запросе при той же сводке появляется восстановленный список. Qt сохраняет строку поиска.
- `POOL`. Сверьте, что переполнение задержки, неправильный тип и нечисловое значение убирают только невалидные замеры. Серверы, действительные замеры и прежние причины допуска остаются в ответе.

Опубликуйте один обезличенный отчёт `<UTC>_p2-pool-catalog-read.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
