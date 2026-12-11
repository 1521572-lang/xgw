# ThinkCentre · P2 · календарные дни и повтор записи трафика

При очередной записи `usage.Meter` переносил накопленные байты на день записи и очищал очередь до подтверждения SQLite. После полуночи это смещало расход, а при отказе записи терялась вся пачка. Кандидат накапливает разницы по локальному дню отсчёта и записывает всю пачку одной транзакцией. После отказа следующий штатный цикл повторяет запись вместе с новыми разницами.

Текстовый дневник FreePool при неполном замере скорости принят на `036e7ef0`. Все 56 проверок прошли на ThinkCentre. [Отчёт](https://github.com/1521572-lang/xgw/blob/2e6980d6aafc52e682d077a2dc17422199eb4a36/docs/reports/2026-12-11T2110Z_p2-pool-diary-speed.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-usage-write-days-2026-12-12-c4d37cb5` |
| Кандидат | `c4d37cb553ef059740dc7557b51c1b17180da49b` |
| Родитель и предок бандла | `f8601002d8c6c5d9dbe1971ed28b0229d436821f` |
| Ссылка внутри бандла | `refs/heads/test/p2-usage-write-days-20261212` |
| SHA-256 бандла | `95725515458f579cd6aa6ab9597967e4ecefba0bbdd5662b305a76e876f95ecb` |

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
code=c4d37cb553ef059740dc7557b51c1b17180da49b
parent=f8601002d8c6c5d9dbe1971ed28b0229d436821f
ref=refs/heads/test/p2-usage-write-days-20261212
card=docs/handoff/P2-USAGE-WRITE-DAYS-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-usage-write-days.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-usage-write-days.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 95725515458f579cd6aa6ab9597967e4ecefba0bbdd5662b305a76e876f95ecb \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. SQLite, отчёт и дневник

Запустите три фазы из того же сеанса в VM. В `WRITE` проверьте `test_meter_retry_preserves_days_without_duplicate_traffic`. Временная база содержит 10 байт за предыдущий день. Отказ записи второго дня должен откатить и прибавление к первому. После удаления сбоя первая успешная запись должна дать 70 и 140 байт за два дня. Следующий шаг с теми же отсчётами сохраняет эти суммы. Проверьте прежние режимы учёта Xray, устройств и WAN, сброс счётчика и чтение старых баз. В `READ` проверьте общий отчёт панели и CLI. В `DIARY` повторите календарные границы и чтение снимков FreePool.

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
check WRITE tests/test_store.py tests/test_usage.py
check READ tests/test_panel.py tests/test_cli_commands.py
check DIARY tests/test_freepool_stats.py tests/test_freepool_diary_collect.py \
    tests/test_freepool_diary_window.py
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `WRITE`, `READ`, `DIARY` и счётчики проверок по фазам. Отдельно укажите суммы до сбоя, после отката, после успешного повтора и после следующего шага. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения рабочего шлюза.
