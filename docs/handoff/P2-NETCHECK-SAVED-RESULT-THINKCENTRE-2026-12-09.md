# ThinkCentre · P2 · чтение сохранённой проверки сети

Предупреждение об отказе сохранения принято на `aff51284`. Все 252 проверки прошли без пропусков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/63d9716a45a5c262d6abd06abbb3ca5395cdbb27/docs/reports/2026-12-09T0628Z_p2-netcheck-save-status.md)

Панель пропускает повреждённые строки результата из SQLite и сохраняет действительные в исходном порядке. Дата и длительность проверяются отдельно. Web и Qt показывают сохранённые строки без даты, а Web выводит длительность при наличии действительного значения.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-netcheck-saved-result-2026-12-09-16a26fc` |
| Кандидат | `16a26fcff9bba40f3bcc86171970cfd12c8b5bb0` |
| Родитель и предок бандла | `e408c8d0488e98875aa9e14278320ae9d037339a` |
| Ветка бандла | `refs/heads/test/p2-netcheck-saved-result-20261209` |
| SHA-256 бандла | `f0190dfc24a17faef506004c8d170c96fbef53be7bbe729aa3ddc873b3b75355` |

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
parent=e408c8d0488e98875aa9e14278320ae9d037339a
candidate=16a26fcff9bba40f3bcc86171970cfd12c8b5bb0
ref=refs/heads/test/p2-netcheck-saved-result-20261209
card=docs/handoff/P2-NETCHECK-SAVED-RESULT-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-netcheck-saved-result.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-netcheck-saved-result.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' f0190dfc24a17faef506004c8d170c96fbef53be7bbe729aa3ddc873b3b75355 \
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

## B. Проверка чтения старого и повреждённого результата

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
~~~

- `NETCHECK`. Сверьте смешанный список, повреждённые дату и длительность, неверную форму списка и слишком глубоко вложенный JSON. В состоянии остаются исправные строки и событие, записанные байты не меняются. Записанные поля `running` и `save_failed` не подменяют текущее состояние панели. Повторите прежние сценарии отката записи и успешного повтора.
- `PANEL`. Повторите авторизованное чтение статуса, старые форматы и раздельную доступность результата и события.
- `WEB`. Сверьте старый ответ с рабочей строкой без отметки времени. При действительной дате и недействительной длительности показывается только время. Повреждённые строки и неизвестный уровень события не мешают вывести действительные проверки.
- `QT`. Сверьте отображение сохранённых строк без отметки времени и прежний сценарий предупреждения об отказе сохранения.

Опубликуйте один обезличенный отчёт `<UTC>_p2-netcheck-saved-result.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
