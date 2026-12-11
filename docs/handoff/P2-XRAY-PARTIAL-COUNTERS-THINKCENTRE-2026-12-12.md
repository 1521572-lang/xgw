# ThinkCentre · P2 · неполные счётчики Xray в учёте трафика

Отсутствующее или повреждённое поле счётчика Xray могло сбросить последнее значение в учёте байтов. Следующий снимок повторно прибавлял уже учтённый расход. Кандидат хранит последний достоверный отсчёт по каждому направлению отдельно. Для направления, по которому ещё нет достоверных данных, первое корректное значение задаёт базу. Исправное направление продолжает учитываться на каждом шаге.

Срок хранения трафика и дневника принят на `93d45d34`. На ThinkCentre прошли 100 проверок. [Отчёт с уточнёнными датами фикстуры](https://github.com/1521572-lang/xgw/blob/a74b6d76e4132f86fc99e081dd8c81dcbbfbd85f/docs/reports/2026-12-11T2230Z_p2-usage-retention.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-xray-partial-counters-2026-12-12-d703b2b9` |
| Кандидат | `d703b2b9319fd6618a4798d958f2f455a33e1473` |
| Родитель и предок бандла | `509a8213138004ce94064b39337ec5f9b573cb1d` |
| Ссылка внутри бандла | `refs/heads/test/p2-xray-partial-counters-20261212` |
| SHA-256 бандла | `11504a23f3ca45e89a71fed9b159ca1a8ce1287c4814e2d5381e6ffe2f9baefc` |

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
code=d703b2b9319fd6618a4798d958f2f455a33e1473
parent=509a8213138004ce94064b39337ec5f9b573cb1d
ref=refs/heads/test/p2-xray-partial-counters-20261212
card=docs/handoff/P2-XRAY-PARTIAL-COUNTERS-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-xray-partial-counters.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-xray-partial-counters.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 11504a23f3ca45e89a71fed9b159ca1a8ce1287c4814e2d5381e6ffe2f9baefc \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Учёт и метрики

Запустите обе фазы из того же сеанса в VM. В `USAGE` проверьте пять вариантов `test_meter_keeps_last_counter_when_one_reading_is_unavailable`. При пропуске, строке, отрицательном или логическом значении в одном направлении и при нечитаемой записи всего выхода исправленный итог должен составить 5 байт отправки и 25 байт приёма. Для первых четырёх случаев исправное направление должно учесть 2 байта отправки уже в промежуточном снимке. В `test_meter_uses_first_valid_reading_as_baseline_for_an_unavailable_direction` первое корректное значение после недоступного начального отсчёта должно задать базу. Проверьте прежние сценарии пропуска снимка, исчезновения выхода, сброса счётчика и записи SQLite после отказа. В `METRICS` повторите локальные контракты разбора метрик Xray.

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
check METRICS tests/test_metrics.py
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `METRICS` и счётчики проверок по фазам. Отдельно укажите промежуточные и итоговые суммы по направлениям, поведение первого корректного отсчёта и результаты проверок настоящего сброса и исчезновения выхода в фикстурах. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения рабочего шлюза.
