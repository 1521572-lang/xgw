# ThinkCentre · P2 · повреждённые подписи и квоты в отчёте о трафике

Чтение сохранённой диагностики из CLI принято на `be0b15ce`. В итоговом прогоне прошли все 335 проверок. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/04732f8484dd93920bec46bcec0023f9c8c03861/docs/reports/2026-12-09T0906Z_p2-netcheck-saved-cli.md)

Сводка трафика читает подписи устройств и квоты независимо. При повреждении квоты отдельной подписки CLI и API продолжают выдавать учтённые байты. Если недействителен только срок квоты, расход и лимит квоты остаются в отчёте. Изменения касаются чтения и отображения.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-traffic-report-metadata-2026-12-09-a1a0637` |
| Кандидат | `a1a063755eb303719479d7fff62d3a27139c90bb` |
| Родитель и предок бандла | `2d3059d55a77256f7452ff27549d0ad54d28c69b` |
| Ветка бандла | `refs/heads/test/p2-traffic-report-metadata-20261209` |
| SHA-256 бандла | `d418067d7f5a2682b62da8fc6f66c90fcc3793f677a4104b383db29c1d713ab7` |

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
parent=2d3059d55a77256f7452ff27549d0ad54d28c69b
candidate=a1a063755eb303719479d7fff62d3a27139c90bb
ref=refs/heads/test/p2-traffic-report-metadata-20261209
card=docs/handoff/P2-TRAFFIC-REPORT-METADATA-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-traffic-report-metadata.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-traffic-report-metadata.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' d418067d7f5a2682b62da8fc6f66c90fcc3793f677a4104b383db29c1d713ab7 \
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

## B. Проверка показаний при повреждении сопутствующих данных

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
phase USAGE 240s tests/test_usage.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
phase CLI 420s tests/test_cli.py tests/test_cli_commands.py
~~~

- `USAGE`. Проверьте два независимых отказа чтения JSON. Глубоко вложенная запись подписей не скрывает квоту, а повреждённая запись квот не скрывает имя устройства. Счётчики остаются одинаковыми, числа из прежнего строкового формата читаются. Сверьте сохранность записей и одновременное чтение счётчиков и квот из одной транзакции.
- `PANEL`. При повреждении отдельной подписи и квоты `/api/traffic` возвращает 200 с исправными байтами и именами. Для повреждённого лимита ожидается `quota: null`, у действительной квоты с недопустимым сроком остаются расход и лимит.
- `CLI`. Проверьте, что `xgw traffic` печатает байты при неверном счётчике квоты подписки, возвращает 0 и не изменяет базу.
- `WEB` и `QT`. Повторите отображение трафика и чтение после ошибки без сброса выбранного периода.

Опубликуйте один обезличенный отчёт `<UTC>_p2-traffic-report-metadata.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
