# ThinkCentre · P2 · причина ожидания ручной проверки запасных

Повторная приёмка `784ec863` завершилась без ошибок. Ранее падавший сценарий прошёл три раза. При совпадении ручной заявки и планового срока запасные добавляются один раз, штатные пробы участников продолжаются. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/a03f519218571cbaac7e6385dcc339b18ba587f8/docs/reports/2026-12-08T1516Z_p2-spare-scan-after-recovery-r2.md)

В новом кандидате авторизованный `GET /api/state` возвращает строку `scan_wait` для принятой заявки, которая ждёт передачи в работу. Web и Qt показывают её рядом со списком серверов. Когда скан начал выполняться или заявки нет, строка пустая. В состоянии занятости остаётся прежнее поле `busy.scan`. Ответы прежних версий панели, в которых нет `scan_wait`, обрабатываются штатно.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-spare-scan-wait-status-2026-12-08-aa76cceb` |
| Кандидат | `aa76cceb4d35e49a9a8e8c02726c7afec0422073` |
| Родитель и предок бандла | `731d351746343caa78678bb9c216d0417e824e02` |
| Ветка бандла | `refs/heads/test/p2-spare-scan-wait-status-20261208` |
| SHA-256 бандла | `8d2078a249bf34864e6568a1a0126822ac4edd1825a2c9d9869ca6305c62a53b` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии демона выполняются на фикстурах. Демонстрационная панель слушает loopback гостя.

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
parent=731d351746343caa78678bb9c216d0417e824e02
candidate=aa76cceb4d35e49a9a8e8c02726c7afec0422073
ref=refs/heads/test/p2-spare-scan-wait-status-20261208
card=docs/handoff/P2-SPARE-SCAN-WAIT-STATUS-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-spare-scan-wait-status.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-scan-wait.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 8d2078a249bf34864e6568a1a0126822ac4edd1825a2c9d9869ca6305c62a53b \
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

## B. Статус демона, API, Web и Qt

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

- `SCAN`. До восстановления WAN и адреса проб заявка ждёт. В обоих случаях причина доступна в демоне. После передачи в скан она исчезает. Сверьте штатный выход из режима без VPN и порядок проб из предыдущего отчёта.
- `PANEL`. Сверьте прежнюю границу GET/HEAD и авторизации. При ожидании `scan_wait` содержит причину и `busy.scan` истинно. Когда идёт проверка, `scan_wait` пусто, индикатор занятости по-прежнему работает.
- `WEB`, `MODEL` и `QT`. Проверьте прежний ответ без поля, отображение непустой строки в состоянии ожидания и исчезновение сообщения после снятия занятости. Сохраните проверки действий, сессии и восстановления читающего клиента.

Опубликуйте один обезличенный отчёт `<UTC>_p2-spare-scan-wait-status.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `SCAN`, `PANEL`, `WEB`, `MODEL` и `QT`, версии среды, числа тестов и первую ошибку. Приведите значения `scan_wait` и `busy.scan` в штатных сценариях ожидания и восстановления. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
