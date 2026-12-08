# ThinkCentre · P2 · бюджет проверок и журнал трафика в снимке демона

Ошибки обновления подписок приняты на `7471578a`. Все 395 тестов прошли с первого прогона без пропусков. Подтверждены штатные ответы при повреждённых записях и отображение старых причин без времени. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/43d7a5469d6a90bb1bb85cd3b0427d11178b362e/docs/reports/2026-12-08T2320Z_p2-status-subscriptions.md)

Кандидат отдельно проверяет прогноз расхода и фактический журнал проверок за 24 часа. При повреждении одной части интерфейсы сохраняют исправную часть и статус демона. Старый журнал с байтами и числом попыток читается даже при отсутствии разбивки по квотам и видам проверок. Неполный прогноз не мешает показывать фактический расход.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-budget-2026-12-09-d36a15af` |
| Кандидат | `d36a15af1132f42400ae999ad2402ac9877bf787` |
| Родитель и предок бандла | `083654fc28bf7906f51a5f6ed886b8cab25a0879` |
| Ветка бандла | `refs/heads/test/p2-status-budget-20261209` |
| SHA-256 бандла | `699da224e4084f38840e77050fc64437e41e48f80fc14330d1ca69d6cef5cef2` |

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
parent=083654fc28bf7906f51a5f6ed886b8cab25a0879
candidate=d36a15af1132f42400ae999ad2402ac9877bf787
ref=refs/heads/test/p2-status-budget-20261209
card=docs/handoff/P2-STATUS-BUDGET-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-budget.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-budget.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 699da224e4084f38840e77050fc64437e41e48f80fc14330d1ca69d6cef5cef2 \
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

- `STATUS`. Сверьте обе стороны отказа: сохранение действительного прогноза при повреждённом журнале и сохранение действительного журнала при повреждённом прогнозе. Повторите случаи неверных счётчиков, разбивки, предупреждений и старых записей без разбивки. Сравните результаты при обычном и неограниченном возрасте и байты файла.
- `CLI`. Проверьте текст и JSON команды `status` при неполном прогнозе и старом журнале. Должны сохраниться статус, фактические байты и число попыток.
- `LAN` и `PANEL`. Проверьте штатные авторизованные ответы в обе стороны повреждения. Сверьте отображение прогноза в HTML, данные журнала в API панели, сохранение статуса и неизменность файла. Повторите авторизацию и GET/HEAD.
- `WEB`. Проверьте вывод фактического расхода при неполном прогнозе, переход к полному прогнозу и отсутствие `NaN` или `undefined` в тексте.
- `SCAN`, `MODEL` и `QT`. Повторите проверки ожидания скана, восстановления и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-budget.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
