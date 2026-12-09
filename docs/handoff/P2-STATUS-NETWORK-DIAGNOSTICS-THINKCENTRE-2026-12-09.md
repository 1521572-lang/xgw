# ThinkCentre · P2 · проверки хостов и bootstrap-DNS в снимке демона

Модуль снимка принят на `4a711df2`. Все 551 тест прошли без пропусков. Подтверждены прежние входы, восстановление watchdog и загрузка из распакованного архива. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/0c3b67b808fbeb58d5fb78c5617270a974b78de5/docs/reports/2026-12-09T0303Z_p2-status-snapshot-module.md)

Кандидат сохраняет статус и исправные наблюдения, когда в списке проверок хостов или bootstrap-DNS есть повреждённые элементы. В число успешных и неуспешных DNS-проверок входят только записи с явным итогом. Старые строки проверочных хостов без URL остаются видны без отметки активного. CLI применяет ту же проверку к разовому снимку из SQLite. Web-панель обрабатывает неверные формы в ответах прежнего API.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-network-diagnostics-2026-12-09-1a2ce1e9` |
| Кандидат | `1a2ce1e9c887468abcee5b40c4defc85a8883d7a` |
| Родитель и предок бандла | `8148b79aeb28280fdc11b30db818428addab8f1d` |
| Ветка бандла | `refs/heads/test/p2-status-network-diagnostics-20261209` |
| SHA-256 бандла | `35ede2ea8a38665e9f31cade410e293a11363ca60cd81e311beb540485a10c40` |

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
parent=8148b79aeb28280fdc11b30db818428addab8f1d
candidate=1a2ce1e9c887468abcee5b40c4defc85a8883d7a
ref=refs/heads/test/p2-status-network-diagnostics-20261209
card=docs/handoff/P2-STATUS-NETWORK-DIAGNOSTICS-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-network-diagnostics.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-network-diagnostics.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 35ede2ea8a38665e9f31cade410e293a11363ca60cd81e311beb540485a10c40 \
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
phase PROBES 420s tests/test_tspu.py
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

- `STATUS`. Сверьте фильтрацию повреждённых элементов и неверных форм списков, сохранение действительных наблюдений, текущего хоста и времени проверки. Проверьте прежний формат без URL, оба режима возраста и неизменность файла.
- `CLI`. Проверьте текст и JSON со смешанным списком хостов и резолверов. Сверьте число действительных DNS-проверок, отсутствие отметки активного хоста при неизвестном URL и сохранение байтов. Повторите разовый статус с повреждённой записью bootstrap-DNS в SQLite.
- `PANEL` и `WEB`. Сверьте сохранение действительных строк в авторизованном API. В Web повторите обработку ответов со смешанными списками и с полями другого типа. Должны сохраниться статус и число подтверждённых проверок.
- `PROBES`, `LAN`, `SCAN`, `MODEL` и `QT`. Повторите наблюдение за хостами и резолверами на фикстурах, прежнее чтение статуса, ожидание скана и восстановление.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-network-diagnostics.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
