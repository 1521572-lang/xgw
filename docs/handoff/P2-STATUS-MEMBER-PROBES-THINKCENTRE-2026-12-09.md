# ThinkCentre · P2 · замеры участников балансировщика в снимке демона

Замеры запасных серверов приняты на `749c2527`. Все 391 тест прошли с первого прогона без пропусков. Подтверждены вывод старых неполных замеров, нулевые значения и сохранение строк при повреждении полей. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/1921ccfb2ba5a36a775a9ecc24761abf1cbb77aa/docs/reports/2026-12-09T0020Z_p2-status-spare-probes.md)

Кандидат сохраняет строку участника балансировщика при повреждении сведений о здоровье, задержке, скорости или времени. Допустимая числовая строка скорости остаётся совместимой со старым снимком. При неверной структуре списка выбранных серверов интерфейсы обходятся без отметки выбора. В смешанном списке остаются строковые теги.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-member-probes-2026-12-09-a7b16351` |
| Кандидат | `a7b16351d8cb67b5c6c18b1a90d258224ba4152c` |
| Родитель и предок бандла | `15ee9045c101ecab9278ea5a14c0b8b56ed1fd6f` |
| Ветка бандла | `refs/heads/test/p2-status-member-probes-20261209` |
| SHA-256 бандла | `756cebf680a7cb5bc82bd6199a4d228a79b894674b786a657a7c49dfbcd10d16` |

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
parent=15ee9045c101ecab9278ea5a14c0b8b56ed1fd6f
candidate=a7b16351d8cb67b5c6c18b1a90d258224ba4152c
ref=refs/heads/test/p2-status-member-probes-20261209
card=docs/handoff/P2-STATUS-MEMBER-PROBES-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-member-probes.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-member-probes.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 756cebf680a7cb5bc82bd6199a4d228a79b894674b786a657a7c49dfbcd10d16 \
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

- `STATUS`. Сверьте строки с отсутствующими полями, нулевой задержкой, допустимой строкой скорости и повреждёнными полями здоровья, задержки, скорости и времени. Сравните нормальный, смешанный, отсутствующий или неверный список выбранных тегов. Проверьте обычный и неограниченный возраст, порядок строк и байты файла.
- `CLI`. Проверьте текст и JSON команды `status` при недоступном участнике с повреждённым временем и замером скорости. Сверьте состояние живого участника, нулевую задержку, старую строку скорости и отметку выбранного тега.
- `LAN`. Проверьте авторизованные HTML и `/status.json` при некорректных полях и смешанном списке выбранных тегов. Должны остаться обе строки и отметка выбора для действительного тега. Повторите авторизацию и GET/HEAD.
- `PANEL`. Проверьте сохранение строки участника и штатное отсутствие отдельных повреждённых замеров. Сверьте выбранного через прежнее чтение балансировщика, действительное время снимка и байты файла.
- `SCAN`, `WEB`, `MODEL` и `QT`. Повторите смежные проверки причины ожидания скана, восстановления и прежних ответов панели.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-member-probes.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
