# ThinkCentre · P2 · выбор сервера в снимке демона

Замеры участников балансировщика приняты на `a7b16351`. Все 395 тестов прошли с первого прогона без пропусков. Подтверждены сохранение строк, исправных замеров и выбранных тегов. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/710dbd642f2975e97e4c8c583be9f6b0508149b1/docs/reports/2026-12-09T0049Z_p2-status-member-probes.md)

Кандидат отдельно обрабатывает сводки ручного закрепления, основного сервера и резерва. Некорректная запись не прерывает показ статуса и других сводок. У действительного основного сервера можно убрать испорченные время и скорость, сохранив тег. LAN-страница показывает работу автовыбора, если закреплённый сервер не отвечает. CLI и панель получают текущее закрепление из базы.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-route-summaries-2026-12-09-93b8ed03` |
| Кандидат | `93b8ed035ecb4ab73b3d1cc71df406417376905e` |
| Родитель и предок бандла | `a37a14d23d1b0fd8ec68ce558f1049cce938110c` |
| Ветка бандла | `refs/heads/test/p2-status-route-summaries-20261209` |
| SHA-256 бандла | `9aac22a12939f3b977eece853b3d15e82694580ac360a919d392b5b25071c3a5` |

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
parent=a37a14d23d1b0fd8ec68ce558f1049cce938110c
candidate=93b8ed035ecb4ab73b3d1cc71df406417376905e
ref=refs/heads/test/p2-status-route-summaries-20261209
card=docs/handoff/P2-STATUS-ROUTE-SUMMARIES-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-route-summaries.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-route-summaries.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 9aac22a12939f3b977eece853b3d15e82694580ac360a919d392b5b25071c3a5 \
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

## B. Чтение и совместимость снимка

Используйте Node.js 18 или новее. Выполните доступные фазы и сохраните первую ошибку. Для Qt используется демонстрационная панель и режим `offscreen`.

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
phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py
phase STATUS 420s tests/test_runtime.py
phase ROTATION 360s tests/test_rotation.py
phase LAN 180s tests/test_notify_page.py
phase CLI 420s tests/test_cli.py tests/test_cli_commands.py
phase SCAN 180s -v \
    tests/test_daemon.py::test_scan_request_waits_for_wan_and_runs_on_recovery \
    tests/test_daemon.py::test_dead_probe_url_is_told_apart_from_dead_servers \
    tests/test_daemon.py::test_queued_server_request_waits_for_the_vpn_path
phase MODEL 120s tests/test_gui_model.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `STATUS`. Сверьте независимое чтение ручного выбора, основного сервера и резерва. Проверьте неполную старую запись, отсутствие тега, неверный срок закрепления, повреждённые имя, время и скорость основного сервера и некорректную стоимость резерва. Сверьте оба режима возраста и байты файла.
- `CLI` и `PANEL`. Проверьте состояние демона и строку основного сервера при повреждении резерва. Сверьте получение действующего закрепления из SQLite, даже если его запись в файле повреждена, и чтение файла без записи.
- `LAN`. Проверьте три авторизованных ответа: бессрочное закрепление, недоступный закреплённый сервер с автовыбором и повреждённый срок с отсутствующей отметкой закрепления. Во всех трёх случаях сверяйте резерв, `/status.json` и исходные байты. Повторите авторизацию и GET/HEAD.
- `ROTATION`, `SCAN`, `WEB`, `MODEL` и `QT`. Повторите смежные проверки выбора и ротации серверов, восстановления скана и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-route-summaries.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
