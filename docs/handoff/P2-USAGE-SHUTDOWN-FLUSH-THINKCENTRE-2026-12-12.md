# ThinkCentre · P2 · запись накопленного расхода при остановке XGW

Watchdog накапливает разницы между отсчётами. При штатной остановке до очередной записи накопленное оставалось в памяти до выхода процесса. Кандидат записывает уже полученные разницы и подписи до закрытия базы. Ошибка записи отображается в фазе `usage` журнала остановки. При перечитывании конфигурации накопленное остаётся в Meter для следующего цикла.

Последний отсчёт при прекращении учёта nftables принят на `bd1d8a85`. На ThinkCentre прошли 65 проверок. [Отчёт](https://github.com/1521572-lang/xgw/blob/2a88f79f8121eaf727ceaa59ee9b9000863391a8/docs/reports/2026-12-12T0008Z_p2-nft-accounting-stop.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-usage-shutdown-flush-2026-12-12-25faca03` |
| Кандидат | `25faca03451f60027bda166e1044ac449d64faa2` |
| Родитель и предок бандла | `84da8b326aac4280fe0272ebf41e6ef7c659778a` |
| Ссылка внутри бандла | `refs/heads/test/p2-usage-shutdown-flush-20261212` |
| SHA-256 бандла | `42fb64ed13bd6d73b7506be976e353d9a8591d12257436c85bf61e999395af89` |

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
code=25faca03451f60027bda166e1044ac449d64faa2
parent=84da8b326aac4280fe0272ebf41e6ef7c659778a
ref=refs/heads/test/p2-usage-shutdown-flush-20261212
card=docs/handoff/P2-USAGE-SHUTDOWN-FLUSH-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-usage-shutdown-flush.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-usage-shutdown-flush.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 42fb64ed13bd6d73b7506be976e353d9a8591d12257436c85bf61e999395af89 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Учёт, остановка и журнал

Запустите три фазы из того же сеанса в VM. В `USAGE` повторите контракты периодической записи и повторов после сбоев. В `STOP` проверьте `test_daemon_preserves_pending_traffic_at_exit` в вариантах остановки и перечитывания. При остановке в повторно открытой базе должны быть 15/25 байт, а повторная запись не должна прибавить их заново. При перечитывании база должна остаться пустой до следующей записи Meter, который сохранил накопленное. Обе ветки используют уже полученные отсчёты. Проверьте фазу `usage` после ожидания фоновых задач и до сохранения дневника и закрытия SQLite, включая отказ записи. В `LOG` проверьте новый этап в `xgw logs --shutdown` и чтение старых записей журнала.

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
check STOP tests/test_daemon.py::test_daemon_preserves_pending_traffic_at_exit \
    tests/test_daemon.py::test_daemon_stop_records_phases_from_the_first_signal \
    tests/test_daemon.py::test_stop_attempts_background_drain_and_store_close_after_an_early_error \
    tests/test_daemon.py::test_daemon_stop_waits_for_background_release_before_flushing
check LOG tests/test_ops.py -k logs_shutdown
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `STOP`, `LOG` и счётчики проверок по фазам. Отдельно укажите суммы при остановке и перечитывании, исход ошибки записи, закрытие базы и чтение новой и старой записи журнала. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения или перезапуска рабочего шлюза.
