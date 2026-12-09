# ThinkCentre · P2 · быстрый возврат к прежнему периоду трафика

Чтение отчёта о трафике при повреждённых подписях и квотах принято на `a1a06375`. Все 268 проверок прошли без пропусков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/ae691fafdc7f31508eb208f6fb986862cec08fa8/docs/reports/2026-12-09T0949Z_p2-traffic-report-metadata.md)

Если пользователь переключит период со «Сегодня» на «7 дней» и вернётся к «Сегодня», Web и Qt игнорируют ещё не полученный ответ первого запроса. После его завершения клиент запрашивает отчёт для последнего выбора. Сохраняется ограничение в один запрос трафика одновременно.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-traffic-period-requests-2026-12-09-f698d17` |
| Кандидат | `f698d17bc0d77923cc51719b780b78041831e26e` |
| Родитель и предок бандла | `76db416076e3bbfe809c3a5ac0252f48e0f98d51` |
| Ветка бандла | `refs/heads/test/p2-traffic-period-requests-20261209` |
| SHA-256 бандла | `2c729dee6e85dc8e120157724b150145d9ffaf3487a318ab0fed4b311db5a0ea` |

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
parent=76db416076e3bbfe809c3a5ac0252f48e0f98d51
candidate=f698d17bc0d77923cc51719b780b78041831e26e
ref=refs/heads/test/p2-traffic-period-requests-20261209
card=docs/handoff/P2-TRAFFIC-PERIOD-REQUESTS-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-traffic-period-requests.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-traffic-period-requests.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 2c729dee6e85dc8e120157724b150145d9ffaf3487a318ab0fed4b311db5a0ea \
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

## B. Проверка смены периода и повторного чтения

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
    tests/test_usage.py
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    phase QT 480s tests/test_gui_qt.py tests/test_gui_listing.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
~~~

- `WEB`. Задержите первый отчёт за сегодня, переключите «7 дней» и вернитесь к «Сегодня». После ответа первого запроса таблица должна оставаться пустой, а следующий запрос должен снова идти за сегодняшним отчётом. Проверьте прежние сценарии перехода к другому периоду, повтор после ошибок и тайм-аута и восстановление выбора после перезагрузки.
- `QT`. Повторите смену периода в обоих вариантах, с возвратом к исходному периоду и с сохранением другого периода. Между старым ответом и новым отчётом таблица скрыта. Сверьте повтор после временной ошибки при сохранении выбранного периода.
- `TRAFFIC-API`. Сверьте авторизацию и GET/HEAD, прежние ответы после ошибки SQLite и действительные строки при повреждённых сопутствующих данных.

Опубликуйте один обезличенный отчёт `<UTC>_p2-traffic-period-requests.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
