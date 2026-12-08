# ThinkCentre · P2 · перехват и sing-box в снимке демона

Данные Xray и серверов приняты на `ca4420a2`. В одноразовой VM прошли 290 тестов без пропусков. Подтверждены штатные ответы при повреждении секций и вывод старых записей. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e90ee0f0e751621c914cbf9de01e25c06376f7c4/docs/reports/2026-12-08T1811Z_p2-status-server-shape.md)

Следующий кандидат проверяет тип секций перехвата и sing-box. Если секция содержит значение другого типа, CLI, панель и LAN-страница используют свой ответ для отсутствующего снимка. Отсутствующие секции и `null` допустимы. CLI добавляет сводку поколений sing-box к ответу, сохраняя поля ядра из корректной секции. Чтение не меняет файл демона.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-runtime-sections-2026-12-08-2b6c8483` |
| Кандидат | `2b6c84830a1ed99cac67775a9b44e29403ee6be8` |
| Родитель и предок бандла | `efb22669d755c00e6f559a080f953fe15ffb645c` |
| Ветка бандла | `refs/heads/test/p2-status-runtime-sections-20261208` |
| SHA-256 бандла | `5d7bcf9f8c4e3961490b208b9d9ee172c3e8f64140a611133cf192811d6476d5` |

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
parent=efb22669d755c00e6f559a080f953fe15ffb645c
candidate=2b6c84830a1ed99cac67775a9b44e29403ee6be8
ref=refs/heads/test/p2-status-runtime-sections-20261208
card=docs/handoff/P2-STATUS-RUNTIME-SECTIONS-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-status-runtime-sections.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-runtime-sections.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 5d7bcf9f8c4e3961490b208b9d9ee172c3e8f64140a611133cf192811d6476d5 \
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

- `STATUS`. Проверьте неправильные типы `capture` и `singbox` (списки, строка и логическое значение) при обычном и неограниченном возрасте. Сверьте чтение объектов, отсутствующих секций и `null`, сохранение байтов файла и прежний контракт валидации снимка.
- `CLI`. Проверьте разовый снимок, если повреждена одна секция. Для корректных снимков проверьте текстовый статус, JSON со сводкой поколений при `singbox: null` и добавление сводки к существующим полям ядра. Сравните байты файла до и после команд.
- `PANEL`. Проверьте авторизованный GET при повреждении каждой секции и при обеих секциях со значением `null`. Сверьте штатный ответ без снимка либо время действительного снимка, пустую секцию sing-box и неизменность файла. Повторите смежные проверки чтения и авторизации.
- `LAN`. Пройдите штатный вход. Сверьте HTML и `/status.json` при повреждённых секциях и при `null`, HEAD без тела и байты снимка. Подтвердите сохранение прежнего ответа для корректных снимков и отказ без авторизации.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите показ причины ожидания и прочие проверки прежнего ответа.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-runtime-sections.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя, SHA-256 бандла, исходы всех фаз, версии среды, числа тестов и первую ошибку. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
