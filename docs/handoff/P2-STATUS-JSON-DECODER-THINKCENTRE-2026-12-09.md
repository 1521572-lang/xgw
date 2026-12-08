# ThinkCentre · P2 · ошибки декодирования снимка демона

События в снимке приняты на `a8cb20f2`. Все восемь фаз прошли с первого прогона без пропусков. По строкам фаз прошли 340 тестов. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/d09ce9f1430adfa34e907400f201b578001515ee/docs/reports/2026-12-08T2109Z_p2-status-events.md)

Кандидат обрабатывает отказ JSON-декодера при чрезмерной вложенности и превышении штатного предела длины целого числа. Читатели используют обычный ответ для отсутствующего снимка и оставляют файл на месте. Watchdog по-прежнему может записать свой признак сбоя, если старый снимок прочитать нельзя.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-json-decoder-2026-12-09-5b4c9c1e` |
| Кандидат | `5b4c9c1e64282b552177ad0e9f14f86cc90d0d4e` |
| Родитель и предок бандла | `c6f5062eaac35dd2e4761701ee17b62db4da97a3` |
| Ветка бандла | `refs/heads/test/p2-status-json-decoder-20261209` |
| SHA-256 бандла | `2dc700f58395cce4ff9aa791b97741f8ad9bac8af4808a17a7f51fb50678801f` |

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
parent=c6f5062eaac35dd2e4761701ee17b62db4da97a3
candidate=5b4c9c1e64282b552177ad0e9f14f86cc90d0d4e
ref=refs/heads/test/p2-status-json-decoder-20261209
card=docs/handoff/P2-STATUS-JSON-DECODER-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-json-decoder.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-json-decoder.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 2dc700f58395cce4ff9aa791b97741f8ad9bac8af4808a17a7f51fb50678801f \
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

- `STATUS`. Проверьте вложенность за пределом декодера и число длиннее порога Python, заданного в тесте. Сверьте ответ при обычном и неограниченном возрасте и неизменность файла при чтении и снятии признака сбоя. Подтвердите возможность записи признака watchdog после повреждения.
- `CLI`. Проверьте `status --json` при ошибке декодирования вложенного JSON. Ожидается разовый снимок, код 0 и исходные байты повреждённого файла.
- `PANEL` и `LAN`. Проверьте штатные авторизованные ответы при ошибке декодирования. На LAN-странице сверка включает HTML, `status: null` в JSON и возврат корректных данных в том же сеансе после записи нового снимка. Повторите авторизацию, GET/HEAD и контроль байтов.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите проверки причины ожидания скана, восстановления и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-json-decoder.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
