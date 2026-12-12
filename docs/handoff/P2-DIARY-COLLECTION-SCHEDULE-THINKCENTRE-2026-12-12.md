# ThinkCentre · P2 · расписание сборщика после медленного чтения

Сборщик FreePool рассчитывал следующую точку от начала предыдущего чтения. Если чтение занимало несколько интервалов, следующий запрос мог начаться сразу после него между плановыми точками. Кандидат сверяет расписание после завершения чтения и публикации снимка. Точка, наступившая ровно к завершению чтения, сохраняется. Если чтение закончилось после срока, сборщик берёт один заключительный снимок.

Сводка с неполными замерами скорости принята на `69b4e11c`. Все 74 проверки прошли на ThinkCentre. [Отчёт](https://github.com/1521572-lang/xgw/blob/364f317a2728b3525bb869faf698a51112780cfe/docs/reports/2026-12-12T0538Z_p2-diary-partial-speed.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-diary-collection-schedule-2026-12-12-5b71d98d` |
| Кандидат | `5b71d98d8e0ed208439b7941db8ddd397063feb7` |
| Родитель и предок бандла | `6785ec084ae90d1b286f2c3f20afac69e0a01d0f` |
| Ссылка внутри бандла | `refs/heads/test/p2-diary-collection-schedule-20261212` |
| SHA-256 бандла | `ea0faa9db22b845dcf2e3a46d3a4da4d5e730be322e8eedaa3b967bbb950436c` |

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
code=5b71d98d8e0ed208439b7941db8ddd397063feb7
parent=6785ec084ae90d1b286f2c3f20afac69e0a01d0f
ref=refs/heads/test/p2-diary-collection-schedule-20261212
card=docs/handoff/P2-DIARY-COLLECTION-SCHEDULE-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-diary-collection-schedule.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-diary-collection-schedule.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ea0faa9db22b845dcf2e3a46d3a4da4d5e730be322e8eedaa3b967bbb950436c \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Расписание и регрессия дневника

В `DIARY` проверьте три варианта `test_collector_schedules_after_slow_read` с интервалом 20 секунд и окном 95 секунд. При первом чтении за 40 секунд ожидаются точки 0, 40, 60, 80 и 95. При 45 секундах ожидаются 0, 60, 80 и 95. При 105 секундах ожидаются 0 и 105. Повторите прежние проверки опоздания пробуждения, сохранения заключительного снимка и отказа при недоступном первом снимке с `--require-ready`. Фикстуры управляют временем внутри процесса.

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
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `DIARY` и счётчики проверок. Отдельно укажите фактические последовательности точек, получение заключительного снимка и исход `--require-ready`. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения или перезапуска рабочего шлюза.
