# ThinkCentre · P2 · события в снимке демона

Фикстуры замены файлов ядер R39 приняты на `d92e5c56`. Десять независимых запусков дали 50/50, полные наборы статуса, sing-box и трафика FreePool — 185/185. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/bddf1587d721d243bc333f13519f63b10aa1ba9a/docs/reports/2026-12-08T2035Z_p2-r39-core-fixtures.md)

Повреждённая строка событий могла прервать текстовый вывод CLI и LAN-страницы. Кандидат отбрасывает такие строки при чтении файла. Исправные события остаются в прежнем порядке, старые записи без времени читаются, сохранённый снимок остаётся доступен. HTTP-панель получает собственный журнал через прежнее чтение базы.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-events-2026-12-08-a8cb20f2` |
| Кандидат | `a8cb20f23047a365e39b964b20abe655668de9e2` |
| Родитель и предок бандла | `7a36738a35962d3c28c4e13c57b6ddd7507b8b6a` |
| Ветка бандла | `refs/heads/test/p2-status-events-20261208` |
| SHA-256 бандла | `d95b87faabe57bced40c2119a1d7192c9fcffe6a85b89968780f1dee075c0bbd` |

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
parent=7a36738a35962d3c28c4e13c57b6ddd7507b8b6a
candidate=a8cb20f23047a365e39b964b20abe655668de9e2
ref=refs/heads/test/p2-status-events-20261208
card=docs/handoff/P2-STATUS-EVENTS-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-status-events.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-events.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' d95b87faabe57bced40c2119a1d7192c9fcffe6a85b89968780f1dee075c0bbd \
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

- `STATUS`. Проверьте раздел событий другого типа, смешанный список, отсутствующее и пустое время, неверный тип времени, `NaN`, бесконечность и число вне диапазона даты. Сверьте результат при обычном и неограниченном возрасте, порядок исправных событий и байты файла.
- `CLI`. Проверьте текст и JSON команды `status` для смешанного журнала. Ожидается действительный снимок демона и исправные события в исходном порядке. В текстовом выводе запись без времени отображается с прочерком. Сравните байты файла до и после чтения.
- `LAN`. Проверьте авторизованные HTML и `/status.json` для смешанного журнала. Сверьте те же события и экранирование HTML. Повторите прежние проверки входа, GET/HEAD и неизменности файла.
- `PANEL`. Подтвердите время действительного снимка и события из SQLite при повреждённой секции событий файла. Повторите авторизацию и смежные проверки чтения панели.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите проверки причины ожидания скана, восстановления и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-events.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
