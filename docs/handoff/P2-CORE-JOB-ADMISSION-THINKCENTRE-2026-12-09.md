# ThinkCentre · P2 · приём задания на обновление ядер

На `102e16fd` принято согласованное чтение карточки обновлений. Прошли 258 проверок. Четыре проверки systemd требуют отдельного стенда с `XGW_R05_HOST_NETNS`. Один сценарий с настоящим бинарником Xray исключён по ТЗ. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/fc1862de47992fa5c752d068d1297c304190147c/docs/reports/2026-12-09T1140Z_p2-cores-card-read.md)

Постановка запроса, синхронное обновление из CLI и чтение запроса службой используют одну блокировку. Постановщик держит её до возврата `systemctl --no-block`, включая удаление файла при ошибке запуска. Служба ждёт освобождения до 30 секунд, затем читает запрос и при необходимости восстанавливает журнал под той же блокировкой.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-job-admission-2026-12-09-a6d22431` |
| Кандидат | `a6d22431edebd677f44c41bc9cf094e853bdf5f5` |
| Родитель и предок бандла | `a63cfa2528bae3f92302f5159097d9a4249af3b9` |
| Ветка бандла | `refs/heads/test/p2-core-job-admission-20261209` |
| SHA-256 бандла | `9deb33f2806bea354f37f847a958164bd3a123565904cf9df8d0cbab3eaca480` |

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
parent=a63cfa2528bae3f92302f5159097d9a4249af3b9
candidate=a6d22431edebd677f44c41bc9cf094e853bdf5f5
ref=refs/heads/test/p2-core-job-admission-20261209
card=docs/handoff/P2-CORE-JOB-ADMISSION-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-core-job-admission.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-job-admission.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 9deb33f2806bea354f37f847a958164bd3a123565904cf9df8d0cbab3eaca480 \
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

## B. Параллельная постановка и получение задания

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

- `CORES`. В `test_parallel_core_requests_only_publish_the_first_one` задержите запись первого запроса. Второй запрос получает ответ о занятом задании, файл содержит параметры первого, `systemctl start --no-block` вызван один раз.
- `CORES`. В `test_direct_core_job_preserves_the_request_accepted_by_the_panel` прямой CLI-вызов получает код `1`, содержимое принятого запроса сохраняется побайтно. Служба забирает его и устанавливает заданную версию на фикстуре. В `test_core_service_waits_for_the_request_to_be_published` служба успевает начать ожидание, пока постановщик держит блокировку. После её освобождения запрос выполняется один раз.
- `CORES`. Повторите существующие сценарии очистки при ошибке `systemctl`, просроченного запроса и восстановления прерванного обновления. Обычная ошибка обновления сохраняется в состоянии с кодом службы `0`, неверное задание удаляется с кодом `2`. Реальный Xray исключён из фазы. Четыре проверки ограниченных юнитов могут пропуститься с `XGW_R05_HOST_NETNS` в причине. Укажите их отдельно и не меняйте гостевой стенд ради снятия пропуска.
- `PANEL`, `WEB` и `QT`. Повторите контракты авторизации, чтения состояния и отображения карточки, включая активное задание и прежнюю версию. При отсутствии PyQt6 укажите `QT=NOT_RUN`.

Оформите один обезличенный отчёт `<UTC>_p2-core-job-admission.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
