# ThinkCentre · P2 · фоновая проверка сети при перезапуске панели

Чтение сохранённой диагностики принято на `16a26fcf`. Все 254 проверки прошли без пропусков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/fd3f7f765c856ca277141520a4c81f21d94adba1/docs/reports/2026-12-09T0709Z_p2-netcheck-saved-result.md)

Модуль `panel_netcheck.py` управляет фоновой проверкой, её результатом и связанным событием. Если панель остановилась, пока шла проверка, результат этой проверки больше не записывается. После запуска панели можно начать новую проверку. Сценарий приёмки использует задержку на фикстуре и проверяет, что старый поток не перезаписывает новый результат.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-panel-netcheck-lifecycle-2026-12-09-e574dd0` |
| Кандидат | `e574dd032b0ab65c986cc0812a4f0c2307b4bb71` |
| Родитель и предок бандла | `39a7491940d0032df03b9da66394ccb4f34a8edf` |
| Ветка бандла | `refs/heads/test/p2-panel-netcheck-lifecycle-20261209` |
| SHA-256 бандла | `bf6114a2cb739a3c39e82d7e26d102d48ac7072527268378d50eea0b3204b0b0` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback гостя.

~~~bash
#!/usr/bin/env bash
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
parent=39a7491940d0032df03b9da66394ccb4f34a8edf
candidate=e574dd032b0ab65c986cc0812a4f0c2307b4bb71
ref=refs/heads/test/p2-panel-netcheck-lifecycle-20261209
card=docs/handoff/P2-PANEL-NETCHECK-LIFECYCLE-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-panel-netcheck-lifecycle.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-panel-netcheck-lifecycle.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' bf6114a2cb739a3c39e82d7e26d102d48ac7072527268378d50eea0b3204b0b0 \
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

## B. Проверка перезапуска, записи и состава архива

Используйте Node.js 18 или новее и Python с pytest, PyQt6 и QtSvg. Для Qt используется демонстрационная панель и режим `offscreen`. Выполните доступные фазы и сохраните первую ошибку.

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
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase NETCHECK 420s tests/test_netcheck.py tests/test_diag.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
phase RELEASE 480s tests/test_build_release.py
~~~

- `NETCHECK`. Остановите демонстрационную панель, пока первая проверка ждёт сигнала фикстуры. Запустите панель снова, выполните вторую проверку и дождитесь её записи. Освободите первую проверку и подтвердите, что в SQLite остались результат второй проверки и одно соответствующее событие. Повторите прежние сценарии повторного нажатия, отказа SQLite и чтения сохранённого результата.
- `PANEL`, `WEB` и `QT`. Сверьте прежние команды, авторизованное чтение и вид карточки во время проверки, после успеха и после отказа записи.
- `RELEASE`. Проверьте, что архив включает `src/xgw/watch/panel_netcheck.py`, а удаление файла из манифеста останавливает подготовку архива.

Опубликуйте один обезличенный отчёт `<UTC>_p2-panel-netcheck-lifecycle.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
