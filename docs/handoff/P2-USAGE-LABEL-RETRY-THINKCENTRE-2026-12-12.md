# ThinkCentre · P2 · повтор записи подписей устройств

Учёт трафика собирает имя и адрес устройства вместе со счётчиками. При отказе записи в SQLite расход мог дождаться повтора, а подпись исчезала, если на следующем отсчёте устройства уже не было. Кандидат хранит последние подписи до успешного сохранения. Если счётчики уже записались, при повторе сохраняются оставшиеся подписи. Запись подписей использует тот же разбор метаданных, что и отчёт.

Повтор записи трафика по дням принят на `c4d37cb5`. На ThinkCentre прошли 349 проверок. [Отчёт](https://github.com/1521572-lang/xgw/blob/630974dd1fa10e6254d676c6f1a55389497858c8/docs/reports/2026-12-11T2148Z_p2-usage-write-days.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-usage-label-retry-2026-12-12-151fc55a` |
| Кандидат | `151fc55ab1d130905a926f6f77b9cea0dcc35c57` |
| Родитель и предок бандла | `49d0e8d0a916f4ce3166cda7df182e98d362f4d6` |
| Ссылка внутри бандла | `refs/heads/test/p2-usage-label-retry-20261212` |
| SHA-256 бандла | `02a527152cba921a7f02af71a4a2df927253962b0b9747a189fc844be42c0e9c` |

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
code=151fc55ab1d130905a926f6f77b9cea0dcc35c57
parent=49d0e8d0a916f4ce3166cda7df182e98d362f4d6
ref=refs/heads/test/p2-usage-label-retry-20261212
card=docs/handoff/P2-USAGE-LABEL-RETRY-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-usage-label-retry.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-usage-label-retry.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 02a527152cba921a7f02af71a4a2df927253962b0b9747a189fc844be42c0e9c \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Учёт и отчёт

Запустите обе фазы из того же сеанса в VM. В `WRITE` проверьте два варианта `test_meter_retries_device_labels_after_the_device_goes_offline`. При отказе записи расхода повтор должен сохранить расход и подпись. При отказе записи метаданных повтор должен добавить подпись к уже записанному расходу. На следующем отсчёте устройства уже нет. В обоих случаях готовый отчёт должен вернуть имя, адрес и исходные 7 байт отправки и 11 байт приёма, а прежняя подпись другого устройства должна сохраниться. Проверьте `test_meter_replaces_device_labels_after_a_decoder_error` и прежний сценарий отката записи за два дня. В `READ` повторите контракты CLI и панели по трафику, включая повреждённые подписи и квоты.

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
check READ tests/test_panel.py tests/test_cli_commands.py -k traffic
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `WRITE`, `READ` и счётчики проверок по фазам. Отдельно укажите состояние счётчиков и подписей после отказов записи расхода и метаданных, окончательные значения после повтора и исход проверки сбоя декодера. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения рабочего шлюза.
