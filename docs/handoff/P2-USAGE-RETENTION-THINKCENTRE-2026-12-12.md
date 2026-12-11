# ThinkCentre · P2 · срок хранения трафика и дневника FreePool

Учёт трафика отмечал ежедневное удаление старых строк до подтверждения SQLite. После отказа очистка откладывалась до смены дня. Кандидат отмечает её после успешной записи. Дневник FreePool рассчитывает границу хранения по местной календарной дате и применяет её к данным в памяти после успешного сохранения. Это сохраняет правильные дни при сезонном переводе часов и позволяет заново вычислить границу, если часы исправились после отказа записи.

Повтор записи подписей устройств принят на `151fc55a`. На ThinkCentre прошли 45 проверок. [Отчёт](https://github.com/1521572-lang/xgw/blob/5241d9f720b1378d2ec5487c2daa45ca38e7eeb9/docs/reports/2026-12-11T2208Z_p2-usage-label-retry.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-usage-retention-2026-12-12-93d45d34` |
| Кандидат | `93d45d34ca0e1f8e26d6763b74b570b745302009` |
| Родитель и предок бандла | `8af4db4d8856b9191db227193e9e5c24a23b4ce3` |
| Ссылка внутри бандла | `refs/heads/test/p2-usage-retention-20261212` |
| SHA-256 бандла | `0de63fdf8530643a9b77b1b610e530584ab2b9d400d1cfc98faf587a3972037f` |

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
code=93d45d34ca0e1f8e26d6763b74b570b745302009
parent=8af4db4d8856b9191db227193e9e5c24a23b4ce3
ref=refs/heads/test/p2-usage-retention-20261212
card=docs/handoff/P2-USAGE-RETENTION-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-usage-retention.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-usage-retention.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 0de63fdf8530643a9b77b1b610e530584ab2b9d400d1cfc98faf587a3972037f \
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

Запустите обе фазы из того же сеанса в VM. В `USAGE` проверьте `test_meter_retries_pruning_without_replaying_written_traffic`. При отказе очистки истёкшая строка должна сохраниться, а уже записанный новый расход составить 30 байт. При следующем цикле того же дня истёкшая строка должна исчезнуть. Строка на календарной границе и новый расход должны сохранить 12 и 30 байт. Повторите прежние проверки записи трафика и подписей.

В `DIARY` проверьте `test_diary_retention_uses_local_dates_across_dst` весной и осенью с правилами `TZ` из фикстуры. Граничный день должен остаться, а более старый исчезнуть. В `test_diary_rechecks_retention_after_save_failure` подтвердите, что после отказа SQLite и коррекции часов остаются сохранённый и ожидавший записи счётчики. Повторите проверки обоих форматов чтения, календарных границ и сборщика.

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

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `DIARY` и счётчики проверок по фазам. Отдельно запишите состояние строк после отказа и повторной очистки, исходы обоих переходов времени и итоговые счётчики после коррекции часов. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения рабочего шлюза.
