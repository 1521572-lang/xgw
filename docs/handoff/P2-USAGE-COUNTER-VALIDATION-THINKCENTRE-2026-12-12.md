# ThinkCentre · P2 · повреждённые значения в отчётах о трафике

Одиночное повреждённое значение в SQLite могло сорвать чтение расхода или исказить общий итог. Кандидат исключает недопустимое значение перед суммированием, отдельно для каждого счётчика. Корректные поля той же строки и остальные записи входят в отчёт. Правило применяется к общему отчёту CLI и панели и к дневнику FreePool.

Запись накопленного расхода при остановке принята на `25faca03`. На ThinkCentre прошли 90 проверок. [Уточнённый отчёт](https://github.com/1521572-lang/xgw/blob/13ab9509783c6513bb837655bba2f42b112e3d13/docs/reports/2026-12-12T0038Z_p2-usage-shutdown-flush.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-usage-counter-validation-2026-12-12-4e1e3f9f` |
| Кандидат | `4e1e3f9fda7529d6fb6c73204febe88535b6419b` |
| Родитель и предок бандла | `4be4175caca5d7c744f78761479d741461682464` |
| Ссылка внутри бандла | `refs/heads/test/p2-usage-counter-validation-20261212` |
| SHA-256 бандла | `a365d2e9d7a77bb4d51cc85babe7c6b9c8c272b3c0d8884eab48e7aaf43953a6` |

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
code=4e1e3f9fda7529d6fb6c73204febe88535b6419b
parent=4be4175caca5d7c744f78761479d741461682464
ref=refs/heads/test/p2-usage-counter-validation-20261212
card=docs/handoff/P2-USAGE-COUNTER-VALIDATION-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-usage-counter-validation.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-usage-counter-validation.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' a365d2e9d7a77bb4d51cc85babe7c6b9c8c272b3c0d8884eab48e7aaf43953a6 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. SQLite, панель и дневник

Запустите три фазы из того же сеанса в VM. В `PANEL` проверьте `test_traffic_keeps_valid_bytes_when_individual_counters_are_damaged`. Бесконечность, текст и отрицательный счётчик должны быть исключены. Исправные значения должны дать устройству 10/5 байт и подписке 10/28 байт с 30 учтёнными байтами. JSON CLI и панели должны совпасть. В `DIARY` проверьте `test_diary_ignores_only_damaged_values_in_a_daily_traffic_group`: общий расход пула должен составить 3/14 байт, а расход подписки с повреждёнными полями — 0/0. В обеих фазах проверьте побайтовую сохранность файла базы. В `USAGE` повторите контракты учёта, календарных границ и чтения старой базы.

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
check USAGE tests/test_store.py tests/test_usage.py
check PANEL tests/test_panel.py tests/test_cli_commands.py -k traffic
check DIARY tests/test_freepool_stats.py tests/test_freepool_diary_collect.py \
    tests/test_freepool_diary_window.py
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `PANEL`, `DIARY` и счётчики проверок по фазам. Отдельно укажите суммы после исключения отдельных значений, совпадение CLI и панели и результаты сверки базы. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения или перезапуска рабочего шлюза.
