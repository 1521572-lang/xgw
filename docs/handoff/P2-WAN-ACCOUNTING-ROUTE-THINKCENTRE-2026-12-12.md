# ThinkCentre · P2 · учёт WAN при ошибке чтения маршрута

При автоматическом определении WAN сбой чтения маршрута по умолчанию воспринимался как отсутствие маршрута. Таблица учёта могла быть заменена, а ещё не прочитанные байты терялись. Кандидат различает сбой чтения и подтверждённое отсутствие маршрута. При сбое он продолжает читать счётчики установленной таблицы. После подтверждённого изменения WAN таблица обновляется штатно.

Восстановление чтения счётчиков nftables принято на `d38eea05`. На ThinkCentre прошли 53 проверки. [Отчёт](https://github.com/1521572-lang/xgw/blob/ae13ca585f3c1139b2f9b6bbdd5627a497d8ba04/docs/reports/2026-12-11T2308Z_p2-nft-accounting-read.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-wan-accounting-route-2026-12-12-5cff6b29` |
| Кандидат | `5cff6b296a13962aa8453731ac3be70990ae0ca6` |
| Родитель и предок бандла | `f5e922e485a86d99028b77e8342e957b329f6fe6` |
| Ссылка внутри бандла | `refs/heads/test/p2-wan-accounting-route-20261212` |
| SHA-256 бандла | `0bc12a70b2c1c368f884f8b7c9edfe10c64994804a7b027f27f34c93dee49353` |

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
code=5cff6b296a13962aa8453731ac3be70990ae0ca6
parent=f5e922e485a86d99028b77e8342e957b329f6fe6
ref=refs/heads/test/p2-wan-accounting-route-20261212
card=docs/handoff/P2-WAN-ACCOUNTING-ROUTE-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-wan-accounting-route.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-wan-accounting-route.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 0bc12a70b2c1c368f884f8b7c9edfe10c64994804a7b027f27f34c93dee49353 \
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

Запустите обе фазы из того же сеанса в VM. В `USAGE` проверьте шесть вариантов `test_meter_keeps_wan_accounting_when_route_read_fails`: таймаут, пустой вывод, неверный JSON, структура ответа, строка маршрута и тип устройства. Во время ошибки расход WAN должен составить 110/220 байт, после возврата ответа 120/230 байт. Таблица должна быть установлена один раз. В `test_meter_updates_accounting_after_a_confirmed_wan_route_change` подтвердите три установки при последовательности `wan0`, успешный пустой список маршрутов, `ppp0`, с сохранением LAN-учёта. Повторите прежние проверки чтения nftables, восстановления пропавшей таблицы и учёта Xray. В `ROUTE` проверьте прежний контракт определения интерфейса при явной настройке и ошибке чтения.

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

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `ROUTE` и счётчики проверок по фазам. Отдельно укажите число установок, суммы WAN во время ошибки и после восстановления, а также исходы подтверждённого исчезновения и смены WAN. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные подставные исполнители команд. Проверка выполняется без sudo, установки XGW и изменения таблиц nftables или маршрутов рабочего шлюза.
