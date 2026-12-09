# ThinkCentre · P2 · перехват и маршруты устройств на LAN-странице

Выбор сервера в снимке принят на `93b8ed03`. Все 412 тестов прошли с первого прогона без пропусков. Подтверждены отдельное чтение сводок, текущее закрепление из базы и вывод автовыбора на LAN-странице. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/0d9a2a22c46c22953f1ca7af3f1780960bcebea8/docs/reports/2026-12-09T0122Z_p2-status-route-summaries.md)

Кандидат сохраняет статус демона, когда повреждены внутренние поля перехвата. CLI и LAN выводят старую запись о сети без имени интерфейса и ошибку восстановления без подробностей. LAN-таблица помечает маршрут как неизвестный, если нет актуальных сведений о перехвате или правилах. Исключения, подтверждённая блокировка и подтверждённый режим без VPN показываются по данным снимка.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-capture-details-2026-12-09-7f12779c` |
| Кандидат | `7f12779cce0b49dee8d5b1b5c0766dae8440b3ae` |
| Родитель и предок бандла | `147a2138b54e106b55e110ae944e906c7ed7ef2e` |
| Ветка бандла | `refs/heads/test/p2-status-capture-details-20261209` |
| SHA-256 бандла | `e1e6ff6af059d8be5a14519fd9171d01f58a01d0ddbd28ca10682356860c407e` |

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
parent=147a2138b54e106b55e110ae944e906c7ed7ef2e
candidate=7f12779cce0b49dee8d5b1b5c0766dae8440b3ae
ref=refs/heads/test/p2-status-capture-details-20261209
card=docs/handoff/P2-STATUS-CAPTURE-DETAILS-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-capture-details.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-capture-details.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' e1e6ff6af059d8be5a14519fd9171d01f58a01d0ddbd28ca10682356860c407e \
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
phase NET 420s tests/test_net.py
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

- `STATUS`. Сверьте сохранение действительного снимка при повреждённых режиме, признаке загрузки, списке исключений и тексте жизненного цикла. Проверьте прежний вывод ошибки без подробностей, старой строки о LAN без имени интерфейса, оба режима возраста и байты файла.
- `CLI` и `PANEL`. Проверьте сохранение статуса демона и штатное отсутствие повреждённых сведений о перехвате. Сверьте JSON команды, отсутствие ложных признаков загрузки и жизненного цикла в API панели, неизменность файла.
- `LAN`. Проверьте HTML и `/status.json` при повреждённых данных перехвата. Сверьте метки устройств для загруженных и неподтверждённых правил, отсутствующего списка исключений, устаревшего снимка, отключения и блокировки. Подтвердите показ маршрута при работе без VPN, истечении подтверждения и возврате к VPN. Повторите авторизацию и GET/HEAD.
- `NET`, `SCAN`, `WEB`, `MODEL` и `QT`. Повторите смежные проверки сетевых фикстур, восстановления скана и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-capture-details.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
