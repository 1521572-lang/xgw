# ThinkCentre · P2 · календарные границы дневника FreePool

Текстовый и JSON-вывод `xgw pool stats` читают расход пула и подписок за последние локальные дни. Раньше SQLite группировал также расход из будущих дней, а дневник отбрасывал лишние дни после суммирования. Переполнение суммы в такой группе срывало чтение запрошенного периода. Кандидат применяет обе границы периода в запросе к базе. JSON-снимок сборщика наблюдений использует тот же запрос.

Общий отчёт о трафике принят на `b8b89104`, 296 проверок прошли без падений и пропусков. Новое задание проверяет дневник и повторяет связанные контракты общего отчёта. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/2c99a053d23405bdda968307c4d4cd92298dba6f/docs/reports/2026-12-11T2010Z_p2-traffic-window.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-pool-diary-window-2026-12-11-7bd5632e` |
| Кандидат | `7bd5632edcc8e881426c6de32ee834b10ec68ea0` |
| Родитель и предок бандла | `f3dae88b2082ab10c227254d073ff73df7f03e25` |
| Ссылка внутри бандла | `refs/heads/test/p2-pool-diary-window-20261211` |
| SHA-256 бандла | `c2791439397aeb6a0a031f1b460b82f9bf332c4321c679be7fcdf869b7c1af18` |

## A. Закрепление

В отдельной VM ThinkCentre с Ubuntu 24.04 amd64 за обычного пользователя задайте в клоне XGW `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` существующего тестового окружения. Сверьте все закреплённые значения перед тестами.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest}" = /* && -x "$TEST_PY" ]]
code=7bd5632edcc8e881426c6de32ee834b10ec68ea0
parent=f3dae88b2082ab10c227254d073ff73df7f03e25
ref=refs/heads/test/p2-pool-diary-window-20261211
card=docs/handoff/P2-POOL-DIARY-WINDOW-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-p2-pool-diary-window.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-pool-diary-window.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' c2791439397aeb6a0a031f1b460b82f9bf332c4321c679be7fcdf869b7c1af18 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Дневник и общий отчёт

Запустите обе фазы из того же сеанса в VM. Используйте временные базы и штатные фикстуры pytest. Проверьте два варианта `test_diary_aggregates_only_requested_local_days`. И текстовое чтение, и JSON-снимок должны вернуть запрошенные дни при наличии переполняющейся группы за их пределами. При переходе даты расход за новый день должен появиться, старый край периода должен выйти из отчёта, а файл базы должен остаться побайтно прежним. Дополнительно проверьте сохранность старых форматов базы для текстового чтения, согласованность счётчиков и расхода при конкурентной записи и точную сумму общего отчёта за 1, 7 и 30 дней.

~~~bash
cd "$work/source"
check() {
    local phase=$1
    shift
    if env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 12m "$TEST_PY" -u -B -P -m pytest -o addopts= -p no:cacheprovider \
        -v --tb=short --junitxml="$work/$phase.xml" "$@" >"$work/$phase.log" 2>&1; then
        printf '%s=PASS\n' "$phase"
    else
        printf '%s=FAIL RC=%s\n' "$phase" "$?"
    fi
}
check DIARY tests/test_freepool_stats.py tests/test_freepool_diary_collect.py \
    tests/test_freepool_diary_window.py
check TRAFFIC tests/test_store.py tests/test_usage.py \
    tests/test_panel.py::test_traffic_json_cli_matches_the_panel_for_each_period \
    tests/test_cli_commands.py::test_traffic_json_reports_invalid_period_and_database_errors
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `DIARY`, `TRAFFIC` и число успешных, пропущенных, упавших проверок и ошибок для каждой фазы. Отдельно запишите результаты текстового и JSON-снимков при смене дня и побайтовой сверки базы. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Проверка выполняется без sudo, установки XGW и изменения рабочего шлюза.
