# ThinkCentre · P2 · учёт трафика при замене таблицы nftables

При подтверждённой смене LAN или WAN таблица учёта могла быть заменена до чтения накопленных байтов. Кандидат сначала читает действующую таблицу. Доступный отсчёт сохраняется за местный день чтения. После успешной замены следующая таблица считается с нуля, а при отказе замены следующий отсчёт сравнивается с последним сохранённым значением старой таблицы.

Учёт WAN при ошибке чтения маршрута принят на `5cff6b29`. На ThinkCentre прошли 60 проверок. [Отчёт](https://github.com/1521572-lang/xgw/blob/23c783a114e6711c8b520ad142f4eef37801d228/docs/reports/2026-12-11T2328Z_p2-wan-accounting-route.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-nft-accounting-replace-2026-12-12-918ec509` |
| Кандидат | `918ec509ba4f339129e2a35594570525d991da01` |
| Родитель и предок бандла | `73c4dff021bcf9b85446b996193cdf4bd1b7111d` |
| Ссылка внутри бандла | `refs/heads/test/p2-nft-accounting-replace-20261212` |
| SHA-256 бандла | `85e8809a716afa99ea8cc52eac620252703d920e92dd24cc394e0f68c2ba5b9e` |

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
code=918ec509ba4f339129e2a35594570525d991da01
parent=73c4dff021bcf9b85446b996193cdf4bd1b7111d
ref=refs/heads/test/p2-nft-accounting-replace-20261212
card=docs/handoff/P2-NFT-ACCOUNTING-REPLACE-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-nft-accounting-replace.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-nft-accounting-replace.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 85e8809a716afa99ea8cc52eac620252703d920e92dd24cc394e0f68c2ba5b9e \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Учёт и определение WAN

Запустите обе фазы из того же сеанса в VM. В `USAGE` проверьте оба варианта `test_meter_records_final_nft_sample_before_replacing_table`. Сначала должно происходить чтение старой таблицы, затем попытка её замены. После этого расход устройства должен составить 50/90 и WAN 120/230 байт. При отказе и повторе те же показания не должны прибавляться заново. После первого отсчёта новой таблицы суммы должны составить 62/111 и 127/241 байт соответственно.

В `test_meter_keeps_the_sample_day_when_nft_replacement_crosses_midnight` проверьте 120/230 байт в дне чтения старой таблицы и 7/11 байт в следующем дне. Повторите прежние проверки чтения nftables, восстановления пропавшей таблицы и смены WAN. В `ROUTE` проверьте прежний контракт приоритета явно указанного интерфейса.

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
check ROUTE tests/test_ops.py::test_wan_is_the_default_route_interface_unless_configured
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `ROUTE` и счётчики проверок по фазам. Отдельно укажите порядок чтения и установки, промежуточные и итоговые суммы устройства и WAN, поведение при отказе замены и распределение расхода на границе даты. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные подставные исполнители команд. Проверка выполняется без sudo, установки XGW и изменения таблиц nftables или маршрутов рабочего шлюза.
