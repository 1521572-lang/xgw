# ThinkCentre · P2 · параллельная проверка выпусков ядер

На `757adb78` принята обработка повреждённого файла задания. Прошли 284 проверки. Четыре проверки systemd пропущены по условиям стенда, один тест с настоящим Xray исключён по ТЗ. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b888762564f2dcc6ec7a70a32a5fe79600f2fbeb/docs/reports/2026-12-09T1358Z_p2-core-job-request-read.md)

Проверки выпусков из демона и CLI используют одну блокировку `cores-check.lock`. Чтение истории, опрос и публикация нового кеша выполняются за один проход под блокировкой. Если выпуск уже проверяется, CLI сообщает об этом с кодом `1`, а демон оставляет текущий опрос выполняющему процессу. При ошибке записи блокировка освобождается, поэтому следующий вызов может повторить проверку.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-release-check-lock-2026-12-09-89c6eaa6` |
| Кандидат | `89c6eaa6315aaff56c63fa73781aa6f42e2cce2a` |
| Родитель и предок бандла | `2ec82c7562239468d1f69eb04bc8d752be965f66` |
| Ветка бандла | `refs/heads/test/p2-core-release-check-lock-20261209` |
| SHA-256 бандла | `24bab18ce9cd8a8b2ba572e80f51c48c1f70d2d642102ec897d79efbca56b1a9` |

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
parent=2ec82c7562239468d1f69eb04bc8d752be965f66
candidate=89c6eaa6315aaff56c63fa73781aa6f42e2cce2a
ref=refs/heads/test/p2-core-release-check-lock-20261209
card=docs/handoff/P2-CORE-RELEASE-CHECK-LOCK-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-core-release-check-lock.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-release-check-lock.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 24bab18ce9cd8a8b2ba572e80f51c48c1f70d2d642102ec897d79efbca56b1a9 \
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

## B. Параллельные команды и отказ записи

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

- `CORES`. Остановите фоновую проверку перед первым обращением к фикстуре GitHub. Пока она держит блокировку, `xgw cores check` и `xgw cores update xray` без `--version` возвращают `1` с сообщением о текущем опросе. Байты кеша сохраняются, вторых сетевых запросов нет. Завершите проверку, повторите `xgw cores check` и сверяйте одно сообщение о новой версии.
- `CORES`. Имитируйте ошибку записи кеша. Старая запись должна сохраниться побайтно. Следующая проверка должна записать новый выпуск и сформировать одно событие. Повторите прежние сценарии чтения, планового и ручного опроса. Четыре проверки ограниченных юнитов могут пропуститься с `XGW_R05_HOST_NETNS` в причине. Запуск настоящего Xray исключён командой.
- `PANEL`, `WEB` и `QT`. Повторите чтение карточки, сообщения о ходе задания и контракты вызова команд. При отсутствии PyQt6 укажите `QT=NOT_RUN`.

Оформите один обезличенный отчёт `<UTC>_p2-core-release-check-lock.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
