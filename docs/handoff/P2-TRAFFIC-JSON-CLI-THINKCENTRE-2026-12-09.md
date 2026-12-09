# ThinkCentre · P2 · отчёт о трафике CLI в JSON

Чтение неполного ответа о трафике принято на `037fc4df`. Все 91 проверка прошла без пропусков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/1e1e174816ab057212eb4ea258b92187c1e28889/docs/reports/2026-12-09T1044Z_p2-traffic-response-validation.md)

`xgw traffic --json` выводит сводку в байтах в формате `/api/traffic`. Без флага команда печатает прежний текст. Период за пределами календаря даёт код 2, а невозможность прочитать SQLite даёт код 1. В обоих случаях диагностика выводится в stderr.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-traffic-json-cli-2026-12-09-e90f229` |
| Кандидат | `e90f22991ec2089b87234d161300e797f8423efe` |
| Родитель и предок бандла | `7eb88ada3d5e8c7398447a720f0f8fd1b7da2727` |
| Ветка бандла | `refs/heads/test/p2-traffic-json-cli-20261209` |
| SHA-256 бандла | `46c380cd61dbdf4a98326167fb8256c1f89d87d877dbdaf8ab25cf920dad18f8` |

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
parent=7eb88ada3d5e8c7398447a720f0f8fd1b7da2727
candidate=e90f22991ec2089b87234d161300e797f8423efe
ref=refs/heads/test/p2-traffic-json-cli-20261209
card=docs/handoff/P2-TRAFFIC-JSON-CLI-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-traffic-json-cli.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-traffic-json-cli.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 46c380cd61dbdf4a98326167fb8256c1f89d87d877dbdaf8ab25cf920dad18f8 \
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

## B. Проверка форматов и границ периода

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
phase TRAFFIC-API 180s tests/test_panel.py::test_traffic_reader_keeps_the_http_contract_after_database_failure \
    tests/test_panel.py::test_traffic_keeps_counters_when_individual_label_and_quota_fields_are_damaged \
    tests/test_panel.py::test_traffic_json_cli_matches_the_panel_for_each_period \
    tests/test_usage.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
phase CLI 420s tests/test_cli.py tests/test_cli_commands.py
~~~

- `TRAFFIC-API`. Сверьте полный JSON CLI и авторизованного `/api/traffic` за 1, 7 и 30 дней. В фикстуре ожидается 9000, 10000 и 13000 принятых байтов WAN соответственно. Сверьте сохранность байтов базы, прежние ответы после ошибок и независимое чтение подписей и квот.
- `CLI`. Проверьте прежний текстовый вывод. Для периода за пределами календаря ожидается код 2, для повреждённой базы код 1. Диагностика в stderr, stdout пустой, файл базы сохраняет прежние байты.
- `WEB` и `QT`. Повторите отображение, смену периода и сохранение последней действительной сводки при неполном ответе.

Опубликуйте один обезличенный отчёт `<UTC>_p2-traffic-json-cli.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
