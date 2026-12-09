# ThinkCentre · P2 · модуль чтения и записи снимка демона

Перехват и маршруты LAN приняты на `7f12779c`. Зачётный прогон с dnsmasq дал 528 тестов без пропусков. Подтверждены отдельное чтение неповреждённых данных и метки маршрутов на LAN-странице. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/d6ed8a7012df330c601ad4b857b8570f1c292b8a/docs/reports/2026-12-09T0225Z_p2-status-capture-details.md)

В кандидате чтение, проверка и атомарная запись снимка выделены в `xgw.watch.status_snapshot`. Входы `status.read_status`, `status.write_status` и `status.set_watchdog_failure` сохранены для демона и клиентов. Новый модуль внесён в манифест Linux-архива.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-snapshot-module-2026-12-09-4a711df2` |
| Кандидат | `4a711df2d53b92f83789f1abac245b32013f0b31` |
| Родитель и предок бандла | `38369b3789ec9ab83a8ef3e1abef14ce7f4e77e9` |
| Ветка бандла | `refs/heads/test/p2-status-snapshot-module-20261209` |
| SHA-256 бандла | `aafe0fa515e38d5769aacb17ae20bcc66a4f1eab8755cc606528050bbf8c1c27` |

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
parent=38369b3789ec9ab83a8ef3e1abef14ce7f4e77e9
candidate=4a711df2d53b92f83789f1abac245b32013f0b31
ref=refs/heads/test/p2-status-snapshot-module-20261209
card=docs/handoff/P2-STATUS-SNAPSHOT-MODULE-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-snapshot-module.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-snapshot-module.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' aafe0fa515e38d5769aacb17ae20bcc66a4f1eab8755cc606528050bbf8c1c27 \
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

Используйте Node.js 18 или новее и dnsmasq для проверки конфигурации в фазе NET. Выполните доступные фазы и сохраните первую ошибку. Для Qt используется демонстрационная панель и режим `offscreen`.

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
phase RELEASE 420s tests/test_build_release.py
phase WATCHDOG 180s tests/test_daemon.py::test_watchdog_failure_preserves_last_snapshot_until_tick_recovers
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

- `RELEASE`. Проверьте упаковку объявленных файлов и запуск CLI из распакованного архива тестовой сборки. Сверьте наличие `src/xgw/watch/status_snapshot.py` в манифесте, исходы обеих сборок (с Git и без Git) и загрузку демона в изолированном интерпретаторе. Проверка использует штатный тест сборки с подменённой компиляцией C-кода.
- `STATUS` и `WATCHDOG`. Повторите запись и чтение через прежние входы, штатный ответ для повреждённых снимков и сохранение последнего снимка при сбое такта. Подтвердите восстановление такта с ранее записанным снимком и без него.
- `CLI`, `PANEL` и `LAN`. Повторите штатные чтения, старые форматы и обработку повреждённых данных. Сверьте авторизацию, смежные GET/HEAD и чтение файла без записи.
- `NET`, `SCAN`, `WEB`, `MODEL` и `QT`. Повторите проверки сетевых фикстур и dnsmasq, ожидания скана, восстановления и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-snapshot-module.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
