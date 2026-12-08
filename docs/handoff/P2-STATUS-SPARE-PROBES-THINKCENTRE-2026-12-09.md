# ThinkCentre · P2 · замеры запасных серверов в снимке демона

Бюджет проверок и журнал трафика приняты на `d36a15af`. Все 387 тестов прошли с первого прогона без пропусков. Подтверждены отдельное чтение прогноза и журнала и совместимость со старой записью без разбивки. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/3d017d86e369c0e5769adcd3b3a0ff2b7184cfd3/docs/reports/2026-12-08T2349Z_p2-status-budget.md)

LAN-страница могла прервать вывод запасного с вердиктом, если в старой записи не было объёма или длительности. Кандидат использует для CLI и LAN общий вывод загрузки при наличии обоих значений. Чтение снимка отбрасывает повреждённые поля замера, сохраняя строку сервера и исправные поля. Нулевые измерения, исходный порядок и старые неполные записи сохраняются.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-spare-probes-2026-12-09-749c2527` |
| Кандидат | `749c2527e2ae931b4c9af4995707eae0ae3f9752` |
| Родитель и предок бандла | `0d4607a0b9d59c976319a7e693b76f9db6c0d559` |
| Ветка бандла | `refs/heads/test/p2-status-spare-probes-20261209` |
| SHA-256 бандла | `823afa069f6dcb358229fbe562333e88cc284c01398a53db7b0b4b43c4e44c65` |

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
parent=0d4607a0b9d59c976319a7e693b76f9db6c0d559
candidate=749c2527e2ae931b4c9af4995707eae0ae3f9752
ref=refs/heads/test/p2-status-spare-probes-20261209
card=docs/handoff/P2-STATUS-SPARE-PROBES-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-spare-probes.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-spare-probes.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 823afa069f6dcb358229fbe562333e88cc284c01398a53db7b0b4b43c4e44c65 \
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

- `STATUS`. Сверьте неполную строку, нулевые значения, `null`, неверные типы объёма и вердикта, бесконечную длительность, отрицательное время отклика и недопустимую дату. Подтвердите сохранение тегов, порядка и корректных полей при обычном и неограниченном возрасте, сравните байты файла.
- `CLI`. Проверьте текст и JSON команды `status` для старого неполного замера и повреждённых полей у строки с корректным вердиктом. Убедитесь, что вердикт виден, загрузка выводится только для полной пары и состояние демона доступно.
- `LAN`. Проверьте авторизованные HTML и `/status.json`: для старой строки вердикт виден, вместо отсутствующих загрузки и времени стоят прочерки, полные нулевые значения показаны. Повторите авторизацию и GET/HEAD.
- `PANEL`. Проверьте, что при повреждении вердикта, даты и задержки строка запасного доступна. Сверьте время действительного снимка и контроль байтов.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите проверки ожидания скана, восстановления и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-spare-probes.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
