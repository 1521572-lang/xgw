# ThinkCentre · P2 · запись учёта после коррекции часов

После перевода системных часов назад периодическая запись трафика и дневника могла ждать возвращения прежнего времени. Кандидат распознаёт отрицательный интервал и возобновляет запись в первый подходящий цикл. Накопленное сохраняет даты отсчётов. Дальнейшие записи снова идут по штатному минутному интервалу.

Приёмка больших целых в сводке наблюдений FreePool завершена на `aa4ac322`. На ThinkCentre прошли 132 проверки. [Отчёт](https://github.com/1521572-lang/xgw/blob/d09bb5cf3cd1aacb75117b4162f48efba3bb0017/docs/reports/2026-12-12T0447Z_p2-diary-wide-totals.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-usage-clock-correction-2026-12-12-17e31730` |
| Кандидат | `17e317300f53f6874c1d9e1e6d74421c98136d1c` |
| Родитель и предок бандла | `abc8f28390667b86e48697580693f8c10b66968d` |
| Ссылка внутри бандла | `refs/heads/test/p2-usage-clock-correction-20261212` |
| SHA-256 бандла | `2e459bae441b73e68851d13dfbd8661a890a2631ce05317bd098a04ee41bfbbf` |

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
code=17e317300f53f6874c1d9e1e6d74421c98136d1c
parent=abc8f28390667b86e48697580693f8c10b66968d
ref=refs/heads/test/p2-usage-clock-correction-20261212
card=docs/handoff/P2-USAGE-CLOCK-CORRECTION-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-usage-clock-correction.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-usage-clock-correction.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 2e459bae441b73e68851d13dfbd8661a890a2631ce05317bd098a04ee41bfbbf \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Учёт и дневник

Запустите обе фазы из того же сеанса в VM. В `USAGE` проверьте `test_meter_resumes_writing_after_the_wall_clock_moves_back`. Первый цикл после коррекции должен записать 15 байт за 12 декабря и 5 байт за 13 декабря. Через 10 секунд итоги должны остаться прежними. Через минуту расход за 12 декабря должен вырасти до 20 байт. В `DIARY` проверьте `test_diary_resumes_saving_after_the_wall_clock_moves_back`. Первая запись после коррекции должна сохранить накопленные счётчики за обе даты. Запись после следующей минуты должна поднять `failed` с 1 до 2. Повторите прежние проверки календарных границ, отказов записи и наблюдения через полночь. Фикстуры управляют временем внутри процесса.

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
check DIARY tests/test_freepool_stats.py tests/test_freepool_diary_collect.py \
    tests/test_freepool_diary_window.py
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `DIARY` и счётчики проверок по фазам. Отдельно укажите суммы при коррекции, через 10 секунд и через минуту, включая сохранение исходных дат. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения или перезапуска рабочего шлюза.
