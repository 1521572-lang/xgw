# ThinkCentre · P2 · точные большие суммы в отчётах о трафике

Сумма нескольких допустимых счётчиков может превысить диапазон целого числа SQLite. После ошибки переполнения кандидат повторно читает поля того же периода и суммирует целые значения в Python без округления. Проверка допустимости каждого поля применяется в обоих запросах. [Агрегаты SQLite](https://www.sqlite.org/lang_aggfunc.html)

Обработка повреждённых счётчиков принята на `4e1e3f9f`. На ThinkCentre прошли 130 проверок. [Отчёт](https://github.com/1521572-lang/xgw/blob/f0acf82945b455d97d1bdb8933aba30474177e6c/docs/reports/2026-12-12T0108Z_p2-usage-counter-validation.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-usage-wide-totals-2026-12-12-5477d2e1` |
| Кандидат | `5477d2e157a3b48a82dfdca3da57eab81aca4d50` |
| Родитель и предок бандла | `fef99fc7ce34973a2323ae95cf9ffaf18c93e698` |
| Ссылка внутри бандла | `refs/heads/test/p2-usage-wide-totals-20261212` |
| SHA-256 бандла | `91603d5c32be1194a3f1f24f60c5dbd7b08a2010ea4e545295b54b22ec9312a5` |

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
code=5477d2e157a3b48a82dfdca3da57eab81aca4d50
parent=fef99fc7ce34973a2323ae95cf9ffaf18c93e698
ref=refs/heads/test/p2-usage-wide-totals-20261212
card=docs/handoff/P2-USAGE-WIDE-TOTALS-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-usage-wide-totals.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-usage-wide-totals.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 91603d5c32be1194a3f1f24f60c5dbd7b08a2010ea4e545295b54b22ec9312a5 \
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

Запустите три фазы из того же сеанса в VM. В `PANEL` проверьте `test_traffic_reports_exact_large_totals_in_cli_and_panel`. У подписки должно быть 15 байт отправки и ровно `9223372036854775820` байт приёма в JSON CLI и `/api/traffic`. Отрицательное значение и будущая строка должны быть исключены. В `DIARY` проверьте `test_diary_reports_exact_large_daily_totals`. В обоих форматах чтения дневника пул должен показать 13 байт отправки и тот же точный итог приёма. Подписка должна сохранить 3/50 байт. В обеих фазах проверьте побайтовую сохранность базы. В `USAGE` повторите контракты учёта, календарных границ и чтения старой базы.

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

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `PANEL`, `DIARY` и счётчики проверок по фазам. Отдельно укажите точные суммы, совпадение данных JSON, исключённые значения и результаты сверки базы. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения или перезапуска рабочего шлюза.
