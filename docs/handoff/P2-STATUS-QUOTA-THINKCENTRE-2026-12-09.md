# ThinkCentre · P2 · квоты подписок в снимке демона

Повтор проверки декодирования принят на `facaca67`. В VM с первого прогона прошли все 266 тестов четырёх наборов без пропусков. Подтверждены штатные ответы при отказе декодера, восстановление чтения и признак watchdog. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/58131ce280abb903a63f1a0aaf205a3b7dcd7a06/docs/reports/2026-12-08T2214Z_p2-status-json-decoder-r2.md)

Кандидат проверяет секцию квот в сохранённом снимке. Повреждённая квота даёт штатный ответ для отсутствующего снимка, чтобы интерфейс не использовал сомнительные значения для отображения и признака лимитированной подписки. При корректных квотах остаются доступны старые неполные записи, отсутствующая секция и `null`.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-quota-2026-12-09-b6f8eea6` |
| Кандидат | `b6f8eea636141ca2200ec927db660f0f77587e92` |
| Родитель и предок бандла | `f64145017e7a4d9928095273ead8bfe7528ea52b` |
| Ветка бандла | `refs/heads/test/p2-status-quota-20261209` |
| SHA-256 бандла | `430c865ca56da42f9eb0e444b7b7619bd4d4aebebc86e3df4600da3385133837` |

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
parent=f64145017e7a4d9928095273ead8bfe7528ea52b
candidate=b6f8eea636141ca2200ec927db660f0f77587e92
ref=refs/heads/test/p2-status-quota-20261209
card=docs/handoff/P2-STATUS-QUOTA-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-quota.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-quota.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 430c865ca56da42f9eb0e444b7b7619bd4d4aebebc86e3df4600da3385133837 \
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

- `STATUS`. Проверьте раздел квот и записи другого типа, строковые и логические счётчики, `NaN`, бесконечность, переполнение при переводе и сложении счётчиков, срок вне диапазона даты. Сверьте отказ при обычном и неограниченном возрасте, чтение старых неполных и корректных квот, сохранение байтов. Повторите проверку времён событий.
- `CLI`. Проверьте штатный разовый снимок при повреждённой квоте. Для старого снимка с частичной квотой сверьте текст, JSON с `daemon=true` и исходные байты.
- `LAN` и `PANEL`. Проверьте штатные авторизованные ответы при повреждённых квотах, показ исправных снимков и отсутствие записи в файл. Повторите авторизацию и GET/HEAD. Для панели проверьте прежний признак лимита у действительной подписки.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите смежные проверки причины ожидания скана, восстановления и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-quota.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
