# ThinkCentre · P2 · приём задания на обновление ядер · R2

На `a6d22431` прошли три новых сценария параллельной постановки и получения задания. `CORES` завершился с одним падением. Прежняя проверка перехватывала `Job.run`, хотя `xgw cores run-job` теперь забирает запрос и выполняет его под одной блокировкой. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/92b0ee770a5a7fd3b04838a0e38354af6d98e5f6/docs/reports/2026-12-09T1210Z_p2-core-job-admission.md)

R2 меняет проверку `tests/test_cores.py`, сохраняя блокировку первого кандидата. Проверка запускает `xgw cores run-job` с тестовым адаптером Xray и сверяет очередь, версию и записанный итог. Прямые команды CLI и аргументы восстановления проверяются как прежде.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-job-admission-r2-2026-12-09-c07ad2c5` |
| Кандидат | `c07ad2c507f768b30ea3700c1392e23290853e65` |
| Родитель и предок бандла | `2d9268115d06445ef15bf3051b5b7a00b36d1af8` |
| Ветка бандла | `refs/heads/test/p2-core-job-admission-r2-20261209` |
| SHA-256 бандла | `a2baa31a5f27ff7fc6368800270fd38b4277bd0918dae2c6d5b97b57d30928b4` |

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
parent=2d9268115d06445ef15bf3051b5b7a00b36d1af8
candidate=c07ad2c507f768b30ea3700c1392e23290853e65
ref=refs/heads/test/p2-core-job-admission-r2-20261209
card=docs/handoff/P2-CORE-JOB-ADMISSION-R2-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-core-job-admission-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-job-admission-r2.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' a2baa31a5f27ff7fc6368800270fd38b4277bd0918dae2c6d5b97b57d30928b4 \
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

## B. Возврат через CLI и параллельная постановка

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
phase CLI 120s tests/test_cores.py::test_cores_command_prints_the_card_and_runs_the_job
phase CORES 600s tests/test_cores.py \
    --deselect=tests/test_cores.py::test_xray_precheck_with_the_real_binary
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `CLI`. Требуется один успешный тест. Передайте `xgw cores run-job` запрос `xray rollback` без `reason` и `version`. Проверьте код `0`, возврат версии с `26.10.30` на `26.10.21`, удаление запроса и запись `core=xray`, `action=rollback`, `version=""`, `reason=panel`, `state=ok`. Повторный запуск с пустой очередью должен вернуть `0`, сохранить результат и не повторить перезапуск. Тест также сверяет аргументы прямого обновления, возврата версии и восстановления.
- `CORES`. Повторите полный набор и проверьте три сценария R1. Одновременные постановки сохраняют первый запрос и вызывают `systemctl --no-block` один раз. Прямой вызов получает код `1` и сохраняет запрос панели побайтно. Служба дожидается снятия блокировки и выполняет запрос один раз. Четыре проверки ограниченных юнитов могут пропуститься с `XGW_R05_HOST_NETNS` в причине. Запуск настоящего Xray исключён по карточке.
- `PANEL`, `WEB` и `QT`. Повторите регрессию. При отсутствии PyQt6 укажите `QT=NOT_RUN`.

Оформите один обезличенный отчёт `<UTC>_p2-core-job-admission-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Если даёте общий итог, учтите, что тест фазы `CLI` повторяется в `CORES`. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
