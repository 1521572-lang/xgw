# ThinkCentre · P2 · состояние проверки выпусков ядер в Web

На `89c6eaa6` принят общий опрос выпусков из демона и CLI. Прошли 286 проверок. Четыре проверки systemd пропущены по условиям стенда, один тест с настоящим Xray исключён по ТЗ. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/08ab983a7975b53ae44305eb4d95201cc41a5682/docs/reports/2026-12-09T1418Z_p2-core-release-check-lock.md)

Web использует состояние `busy.cores`, которое уже получает Qt. Во время опроса карточка показывает текст проверки и блокирует повторную проверку, обновление и возврат. Если проверка началась при открытом окне подтверждения, команда остаётся в браузере и появляется сообщение о занятой карточке. После завершения Web восстанавливает кнопки и вывод последнего результата. Прежний формат ответа без `busy.cores` поддерживается.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-web-core-check-status-2026-12-09-ee9060bb` |
| Кандидат | `ee9060bb1d26a5dcf7d4568ab972bf608d6146df` |
| Родитель и предок бандла | `c4861475f55f537aa9fbea79e8784f705b812c92` |
| Ветка бандла | `refs/heads/test/p2-web-core-check-status-20261209` |
| SHA-256 бандла | `4ae3bbe49fc5d0d4ce6d90e86cf4cffd6a53dbf5cc8e474e792c473f958e2be0` |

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
parent=c4861475f55f537aa9fbea79e8784f705b812c92
candidate=ee9060bb1d26a5dcf7d4568ab972bf608d6146df
ref=refs/heads/test/p2-web-core-check-status-20261209
card=docs/handoff/P2-WEB-CORE-CHECK-STATUS-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-web-core-check-status.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-web-core-check-status.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 4ae3bbe49fc5d0d4ce6d90e86cf4cffd6a53dbf5cc8e474e792c473f958e2be0 \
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

## B. Переход к проверке и возврат управления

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
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `WEB`. Проверьте прежний ответ без `busy.cores`. Откройте подтверждение обновления и измените в снимке только `busy.cores`. Строка проверки должна обновиться, три команды стать недоступными, а подтверждение не должно вызвать POST. Снимите `busy.cores` и сверьте восстановление кнопок и прежнего итога с ошибкой. Повторите прежние сценарии перехода задания к выполнению и подтверждения версии возврата.
- `CORES`. Повторите контракты CLI и демона, включая параллельный опрос, возврат версии и повреждённое задание. Четыре проверки ограниченных юнитов могут пропуститься с `XGW_R05_HOST_NETNS` в причине. Запуск настоящего Xray исключён командой.
- `PANEL` и `QT`. Повторите регрессию чтения карточки, вызова команд и переходов состояния. При отсутствии PyQt6 укажите `QT=NOT_RUN`.

Оформите один обезличенный отчёт `<UTC>_p2-web-core-check-status.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
