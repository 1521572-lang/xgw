# ThinkCentre · P2 · ожидание службы обновления ядер

На `bcbf8b62` принято восстановление кеша выпусков ядер. Прошли 270 проверок, включая 10 повторённых в фазах `CACHE` и `CORES`. Четыре проверки systemd пропущены по условиям стенда, один тест с настоящим Xray исключён по ТЗ. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b0ef6e4f482ba6273c27a95c5ad1a3ed3cb39964/docs/reports/2026-12-09T1250Z_p2-core-release-cache.md)

Добавочное поле `cores.queued` описывает ожидание службы. `cores.active` действует в ожидании и во время выполнения. Чтение файла запроса перед состоянием задания сохраняет занятость, пока служба передаёт задание из очереди в выполнение. Web, Qt и CLI сообщают об ожидании, а после начала работы показывают ход задания или итог.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-job-queue-status-2026-12-09-a4806073` |
| Кандидат | `a4806073f229779664358c9bcf71d6b921a6390d` |
| Родитель и предок бандла | `995474719fc1d0b5f3e1911271416ad97c132dc0` |
| Ветка бандла | `refs/heads/test/p2-core-job-queue-status-20261209` |
| SHA-256 бандла | `5f973bebc922c7efc1dbd7c747808ca167eb52bc106cce0083698d3fce07c0f0` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64, вход через консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback гостя.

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
parent=995474719fc1d0b5f3e1911271416ad97c132dc0
candidate=a4806073f229779664358c9bcf71d6b921a6390d
ref=refs/heads/test/p2-core-job-queue-status-20261209
card=docs/handoff/P2-CORE-JOB-QUEUE-STATUS-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-core-job-queue-status.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-job-queue-status.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 5f973bebc922c7efc1dbd7c747808ca167eb52bc106cce0083698d3fce07c0f0 \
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

## B. Ожидание, выполнение и результат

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

- `CORES`. Сверьте отдачу `active=true` и `queued=true` после принятия запроса панелью. Проверьте переход, при котором служба записывает `running` и удаляет запрос во время чтения карточки. Первый ответ ещё показывает ожидание и занятость, следующий показывает выполнение с `queued=false` и текущим этапом. Просроченный файл снимает оба признака. CLI показывает «Задание ждёт запуска службы» вместо прежнего итога. После выполнения `run-job` CLI показывает новый результат. Четыре проверки ограниченных юнитов могут пропуститься с `XGW_R05_HOST_NETNS` в причине. Запуск настоящего Xray исключён командой.
- `WEB` и `QT`. Проверьте надпись ожидания и недоступность обновления, затем текущий этап и восстановление кнопок после завершения. На ответе прежнего формата с `active=true` сохраните прежнюю надпись и блокировку. При отсутствии PyQt6 укажите `QT=NOT_RUN`.
- `PANEL`. Повторите контракты авторизации, чтения состояния и вызова команд.

Оформите один обезличенный отчёт `<UTC>_p2-core-job-queue-status.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
