# ThinkCentre · P2 · причина ожидания проверки запасных в CLI

Причина ожидания в API, Web и Qt принята на `aa76cceb`. В VM прошли 160 тестов без пропусков. Подтверждены показ причины при недоступном WAN или адресе проб, исчезновение сообщения после передачи заявки в работу и совместимость со старым ответом. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/042ac02cb298e043d0cf8d0487ab9e455b96c6b4/docs/reports/2026-12-08T1558Z_p2-spare-scan-wait-status.md)

В новом кандидате демон записывает непустую причину ожидания проверки запасных в свой снимок. `xgw status` показывает эту строку, а `xgw status --json` возвращает её как `scan_wait`. При отсутствии ожидающей заявки, старом формате снимка, устаревшем статусе и остановленной службе поле отсутствует. CLI читает снимок без изменений.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-cli-scan-wait-2026-12-08-c7a431a9` |
| Кандидат | `c7a431a9886b8f56cbeafc1ef6103154c214ff62` |
| Родитель и предок бандла | `d8da130ac3235f1f05014667acd3599950d782b6` |
| Ветка бандла | `refs/heads/test/p2-cli-scan-wait-20261208` |
| SHA-256 бандла | `6d126301d9a675e46678497274c436e8627ca05d47491fe1ab719b76aa83d9c2` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии CLI и демона используют временный префикс и фикстуры, панель слушает loopback гостя.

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
parent=d8da130ac3235f1f05014667acd3599950d782b6
candidate=c7a431a9886b8f56cbeafc1ef6103154c214ff62
ref=refs/heads/test/p2-cli-scan-wait-20261208
card=docs/handoff/P2-CLI-SCAN-WAIT-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-cli-scan-wait.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-cli-scan-wait.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 6d126301d9a675e46678497274c436e8627ca05d47491fe1ab719b76aa83d9c2 \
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

## B. CLI, демон, панель и клиенты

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

- `CLI`. Для свежего снимка сравните текст и поле `scan_wait` в JSON. При устаревшем снимке, остановленной службе и прежнем снимке без поля проверьте прежний результат. Сверьте байты снимка до и после чтения. Повторите контракты списка серверов, кодов завершения и чтения без записи.
- `SCAN`. При отказе WAN значение в сохранённом снимке совпадает с текущей причиной у демона. После восстановления заявка уходит в работу, поле исчезает из снимка. Повторите сценарии адреса проб и возврата VPN.
- `PANEL`, `WEB`, `MODEL` и `QT`. Повторите показ причины ожидания, прежнюю занятость, последующее исчезновение текста и совместимость со старым ответом панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-cli-scan-wait.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `CLI`, `SCAN`, `PANEL`, `WEB`, `MODEL` и `QT`, версии среды, числа тестов и первую ошибку. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
