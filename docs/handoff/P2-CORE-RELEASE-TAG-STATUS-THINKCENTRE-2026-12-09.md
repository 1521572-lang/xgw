# ThinkCentre · P2 · наличие установленного выпуска ядер

На `dec63376` принята обработка метаданных выпусков ядер. Прошли 316 проверок. Четыре проверки systemd пропущены по условиям стенда, один тест с настоящим Xray исключён по ТЗ. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/eea0c339366e26df663f85840f6f839abb28b09a/docs/reports/2026-12-09T1458Z_p2-core-release-metadata.md)

Если установленного выпуска нет в списке, запрос по тегу сначала использует маршрут, с которого получен список. После сетевого отказа или временного HTTP-ответа проверка использует второй штатный маршрут. `200` подтверждает наличие опубликованного выпуска, а `404` — его отсутствие. Если оба маршрута недоступны, найденные выпуски остаются в кеше, ошибка помечает проверку для повтора через три часа. [GitHub REST API](https://docs.github.com/en/rest/releases/releases?apiVersion=latest#get-a-release-by-tag-name)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-release-tag-status-2026-12-09-bb2db984` |
| Кандидат | `bb2db984c170adfe5ccd36822890126328e94b1e` |
| Родитель и предок бандла | `615b9582694003841642903bfb048c5d5a6385c5` |
| Ветка бандла | `refs/heads/test/p2-core-release-tag-status-20261209` |
| SHA-256 бандла | `08be15a526ddb23087b31047be85e90a583c1b8610be2b64981e923935bab868` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64, вход через консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуру GitHub и демонстрационные HTTP-интерфейсы на loopback гостя.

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
parent=615b9582694003841642903bfb048c5d5a6385c5
candidate=bb2db984c170adfe5ccd36822890126328e94b1e
ref=refs/heads/test/p2-core-release-tag-status-20261209
card=docs/handoff/P2-CORE-RELEASE-TAG-STATUS-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-core-release-tag-status.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-release-tag-status.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 08be15a526ddb23087b31047be85e90a583c1b8610be2b64981e923935bab868 \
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

## B. Порядок маршрутов и частичный результат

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
phase CORES 600s tests/test_cores.py \
    --deselect=tests/test_cores.py::test_xray_precheck_with_the_real_binary
phase BINARY 240s tests/test_binary.py
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `CORES`. Подмените ответ запроса по тегу на первом маршруте кодом `429`. Сверьте, что второй маршрут запускается сразу после него. Вариант `200` сохраняет статус установленного выпуска. Вариант `404` даёт одно предупреждение. При получении списка через резервный маршрут запрос по тегу начинает с этого же маршрута.
- `CORES`. Проверьте два отказа запроса по тегу на фикстуре. Сохраните оба найденных обновления, ошибку и отсутствие предупреждения об отзыве. На границе трёх часов проверка должна стать доступна для повтора. После ответа `404` на повторе должно появиться одно предупреждение без повторных событий о новых выпусках. Четыре проверки ограниченных юнитов могут пропуститься с `XGW_R05_HOST_NETNS` в причине. Запуск настоящего Xray исключён командой.
- `BINARY`, `PANEL`, `WEB` и `QT`. Повторите разбор выпусков, чтение карточки, сообщения о ходе задания и контракты вызова команд. При отсутствии PyQt6 укажите `QT=NOT_RUN`.

Оформите один обезличенный отчёт `<UTC>_p2-core-release-tag-status.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
