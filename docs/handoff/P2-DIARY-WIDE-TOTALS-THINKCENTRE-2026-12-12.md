# ThinkCentre · P2 · большие суммы трафика в сводке наблюдений FreePool

Дневник может отдавать целый расход, превышающий диапазон одного счётчика SQLite. Сводка `diary_window` отклоняла такой снимок. Кандидат принимает неотрицательные целые значения трафика и вычисляет разницы и итоги за дни с исходной точностью. Ограничения времени, замеров и остальных счётчиков проверяются отдельно.

Точное суммирование в общем отчёте и снимках дневника принято на `5477d2e1`. На ThinkCentre прошли 132 проверки. [Отчёт](https://github.com/1521572-lang/xgw/blob/1200f918814d8038c66c0a9ad85fa26f79322dc3/docs/reports/2026-12-12T0418Z_p2-usage-wide-totals.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-diary-wide-totals-2026-12-12-aa4ac322` |
| Кандидат | `aa4ac3225959c5bf4fd507dcd2cec570e98cbbcf` |
| Родитель и предок бандла | `76bdda1b4944d9113264a15646a7795fd656c904` |
| Ссылка внутри бандла | `refs/heads/test/p2-diary-wide-totals-20261212` |
| SHA-256 бандла | `aeb926a454b14be8e617e55153601b3fce12b7b755b7320ded58a12e5474e10b` |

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
code=aa4ac3225959c5bf4fd507dcd2cec570e98cbbcf
parent=76bdda1b4944d9113264a15646a7795fd656c904
ref=refs/heads/test/p2-diary-wide-totals-20261212
card=docs/handoff/P2-DIARY-WIDE-TOTALS-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-diary-wide-totals.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-diary-wide-totals.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' aeb926a454b14be8e617e55153601b3fce12b7b755b7320ded58a12e5474e10b \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Сводка наблюдений и исходные снимки

Запустите обе фазы из того же сеанса в VM. В `DIARY` проверьте `test_cli_sums_large_traffic_integers_across_midnight`. CLI должен завершиться с кодом 0 и `coverage=complete`. Сводка должна показать 5 байт до полуночи и `9223372036854775821` после, с точным целым итогом `9223372036854775826`. В `test_window_still_rejects_invalid_counters` проверьте отказ для отрицательного, дробного и логического расхода и для недопустимых показателей дневника. Повторите прежние сценарии смены дня, сброса счётчика и неполного окна. В `REPORT` подтвердите прежнюю точность JSON CLI и `/api/traffic` и чтение из SQLite.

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
check REPORT tests/test_store.py tests/test_usage.py \
    tests/test_panel.py::test_traffic_reports_exact_large_totals_in_cli_and_panel
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `DIARY`, `REPORT` и счётчики проверок по фазам. Отдельно укажите значения за оба дня, целый итог, вердикт о полноте и исходы проверок недопустимых значений. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения или перезапуска рабочего шлюза.
