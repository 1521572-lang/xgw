# ThinkCentre · P2 · ошибки обновления подписок в снимке демона

Квоты в снимке приняты на `b6f8eea6`. Все 362 теста прошли с первого прогона без пропусков. Подтверждены штатные ответы при повреждённых квотах и чтение старых неполных записей. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/a54dcdb7fccbb1e44469660fd75253f723554783/docs/reports/2026-12-08T2249Z_p2-status-quota.md)

Кандидат проверяет список подписок и секцию ошибок последнего обновления. Если запись повреждена, интерфейс получает обычный ответ для отсутствующего снимка. Неполные старые записи читаются. Причина отказа в CLI и панели продолжает отображаться, если в данных есть только её текст. Файл статуса при чтении остаётся доступен без записи.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-subscriptions-2026-12-09-7471578a` |
| Кандидат | `7471578a024680c40e2dff4b7a63c3b40c5176e4` |
| Родитель и предок бандла | `2e6433afa42c3a5e6fd51e523c74eb8357bc1bf7` |
| Ветка бандла | `refs/heads/test/p2-status-subscriptions-20261209` |
| SHA-256 бандла | `ed0ed654eea6bf9ce789f74decc177be38cf3cae81fe017dbd967c4ad7397802` |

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
parent=2e6433afa42c3a5e6fd51e523c74eb8357bc1bf7
candidate=7471578a024680c40e2dff4b7a63c3b40c5176e4
ref=refs/heads/test/p2-status-subscriptions-20261209
card=docs/handoff/P2-STATUS-SUBSCRIPTIONS-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-subscriptions.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-subscriptions.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ed0ed654eea6bf9ce789f74decc177be38cf3cae81fe017dbd967c4ad7397802 \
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
phase SUBS 360s tests/test_subscription_reasons.py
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

- `STATUS`. Проверьте раздел подписок или ошибок неверного типа, повреждённые записи, имя другого типа или отсутствующее имя, неверный признак лимита, повреждённый текст и время. Сверьте отказ при обычном и неограниченном возрасте, чтение старых записей, `null` и ранее допустимого пустого имени в TOML, сохранение байтов файла.
- `CLI`. Проверьте разовый снимок при недопустимой метке последнего успешного обновления. Для исправной старой записи с причиной и без времени проверьте текст «сохранённого набора нет», JSON и байты файла.
- `LAN` и `PANEL`. Проверьте штатные авторизованные ответы при повреждённых секциях и сохранение статуса для старых действительных записей. Сверьте отображение ошибки подписки и признака лимита в панели. Повторите авторизацию и GET/HEAD.
- `SUBS`. Повторите сценарии успешного опроса, отказов, сохранённого набора, истечения подписки и отсутствия ошибки.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите смежные проверки причины ожидания скана, восстановления и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-subscriptions.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
