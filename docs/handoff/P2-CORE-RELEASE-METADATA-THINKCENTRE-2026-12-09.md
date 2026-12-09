# ThinkCentre · P2 · метаданные выпусков ядер

На `ee9060bb` принят показ проверки выпусков ядер в Web. Прошли 287 проверок. Четыре проверки systemd пропущены по условиям стенда, один тест с настоящим Xray исключён по ТЗ. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/8eb0a0d30a8e6277c77ad4f937ad5d924820644f/docs/reports/2026-12-09T1438Z_p2-web-core-check-status.md)

Проверка выпусков пропускает записи файлов с повреждёнными полями и использует исправные файлы того же или соседнего выпуска. Для предлагаемого архива sing-box опубликованный SHA-256 должен состоять из 64 шестнадцатеричных цифр. Если digest отсутствует, для проверенного выпуска применяется закреплённый хеш. Ошибка чтения списка выпусков одного ядра фиксируется отдельно, а проверка второго ядра продолжается. [GitHub REST API](https://docs.github.com/en/rest/releases/releases?apiVersion=latest)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-release-metadata-2026-12-09-dec63376` |
| Кандидат | `dec63376bacb55026109e601d7929fe4c562fd0f` |
| Родитель и предок бандла | `a92e2f9f4fea3a5c4b0678bccb8b3186d59cf6e6` |
| Ветка бандла | `refs/heads/test/p2-core-release-metadata-20261209` |
| SHA-256 бандла | `54f6846067aa30443bb819df5111e2e8536ad91cbbbb6bd13db617fc08825ba4` |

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
parent=a92e2f9f4fea3a5c4b0678bccb8b3186d59cf6e6
candidate=dec63376bacb55026109e601d7929fe4c562fd0f
ref=refs/heads/test/p2-core-release-metadata-20261209
card=docs/handoff/P2-CORE-RELEASE-METADATA-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-core-release-metadata.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-release-metadata.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 54f6846067aa30443bb819df5111e2e8536ad91cbbbb6bd13db617fc08825ba4 \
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

## B. Разбор файлов и продолжение опроса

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

- `CORES`. Добавьте в фикстуру разные записи о выпусках. Число вместо `assets`, потерянный адрес файла Xray и короткий digest sing-box пропускаются. Исправные предложения обоих ядер и события записываются в кеш. Для запроса по тегу с повреждённым списком файлов оба загрузчика должны вернуть `BinaryError`. Закреплённый хеш доступен для проверенной версии sing-box без поля `digest`.
- `CORES`. Имитируйте отказ JSON-декодера для Xray на обоих путях. Кеш должен содержать его ошибку и действительное предложение sing-box. Повторите прежние сценарии CLI, фонового опроса, возврата версии и очереди. Четыре проверки ограниченных юнитов могут пропуститься с `XGW_R05_HOST_NETNS` в причине. Запуск настоящего Xray исключён командой.
- `BINARY`. Повторите выбор файла Xray, сверку закреплённого SHA-256, отказ при повреждённом хеше и сохранность установленного комплекта на фикстуре архива.
- `PANEL`, `WEB` и `QT`. Повторите чтение карточки, сообщения о ходе задания и контракты вызова команд. При отсутствии PyQt6 укажите `QT=NOT_RUN`.

Оформите один обезличенный отчёт `<UTC>_p2-core-release-metadata.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
