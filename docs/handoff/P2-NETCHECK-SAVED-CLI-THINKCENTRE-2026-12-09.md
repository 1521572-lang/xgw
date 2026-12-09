# ThinkCentre · P2 · сохранённый результат диагностики в CLI

Фоновая проверка при перезапуске панели принята на `e574dd03`. Все 277 проверок прошли без пропусков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/bc978894dddc5eadc9ce99affc0919341407cc88/docs/reports/2026-12-09T0756Z_p2-panel-netcheck-lifecycle.md)

`xgw diag --saved-netcheck` читает последний результат панели без запуска проверки и без изменения базы. Текстовый и JSON-вывод используют те же сохранённые данные и маскирование, что и панель. При отсутствии результата JSON равен `{}`. При ошибке чтения базы команда завершается с кодом 1.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-netcheck-saved-cli-2026-12-09-be0b15c` |
| Кандидат | `be0b15ce0d5ab748ba408cc76ecf4b1e5bd6b583` |
| Родитель и предок бандла | `4fbfd1611693f517771d7dcc65541729a512fde4` |
| Ветка бандла | `refs/heads/test/p2-netcheck-saved-cli-20261209` |
| SHA-256 бандла | `8631817c5198ddded4d5ccf01a49fd42a79090aacbe0571d4d8feab3138ea8a3` |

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
parent=4fbfd1611693f517771d7dcc65541729a512fde4
candidate=be0b15ce0d5ab748ba408cc76ecf4b1e5bd6b583
ref=refs/heads/test/p2-netcheck-saved-cli-20261209
card=docs/handoff/P2-NETCHECK-SAVED-CLI-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-netcheck-saved-cli.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-netcheck-saved-cli.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 8631817c5198ddded4d5ccf01a49fd42a79090aacbe0571d4d8feab3138ea8a3 \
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

## B. Проверка CLI и совпадения результата с панелью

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
phase CLI 420s tests/test_cli.py tests/test_cli_commands.py
~~~

- `NETCHECK`. Сверьте сохранённые дату, длительность и строки JSON с ответом панели. Сверьте маскирование URL и текстовый вывод. Код возврата при успешном чтении равен 0, даже если в сохранённой проверке есть `FAIL`. Фикстура должна отклонить любую попытку запуска новой диагностики.
- `NETCHECK`. Повторите чтение до создания базы, на старой базе без таблицы `meta` и на недействительном файле SQLite. Ожидаются два пустых JSON с кодом 0 и ошибка чтения с кодом 1. Проверьте отсутствие новой базы и сохранение байтов существующей базы.
- `CLI`. Проверьте прежние входы командной строки и их коды возврата. `--netcheck` и `--saved-netcheck` нельзя выбрать вместе.
- `PANEL`, `WEB` и `QT`. Повторите чтение и отображение сохранённого результата в клиентах.

Опубликуйте один обезличенный отчёт `<UTC>_p2-netcheck-saved-cli.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
