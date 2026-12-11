# ThinkCentre · P2 · последний отсчёт при прекращении учёта nftables

Когда больше нет интерфейсов для учёта, Meter прежде оставлял свою таблицу `xgw_acct` и прекращал её читать. Кандидат считывает последний доступный отсчёт и удаляет таблицу. Если удаление не прошло, следующий цикл повторяет его и учитывает только изменения счётчиков. При появлении интерфейса учёт создаёт таблицу заново и считает от нуля.

Сохранение расхода при замене таблицы принято на `918ec509`. На ThinkCentre прошли 63 проверки. [Отчёт](https://github.com/1521572-lang/xgw/blob/1c506118ad5138c66b610547fe0b48c85c6586d6/docs/reports/2026-12-11T2348Z_p2-nft-accounting-replace.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-nft-accounting-stop-2026-12-12-bd1d8a85` |
| Кандидат | `bd1d8a851ddb317dc50a4cc139fed3ad526c0605` |
| Родитель и предок бандла | `6596c1fcaa8d4d1355ded5790cf28e4a79b6e29f` |
| Ссылка внутри бандла | `refs/heads/test/p2-nft-accounting-stop-20261212` |
| SHA-256 бандла | `637885da7991b60489504fb4b018712bf8582e1a0996d3036e6a5ed4fc9a7dad` |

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
code=bd1d8a851ddb317dc50a4cc139fed3ad526c0605
parent=6596c1fcaa8d4d1355ded5790cf28e4a79b6e29f
ref=refs/heads/test/p2-nft-accounting-stop-20261212
card=docs/handoff/P2-NFT-ACCOUNTING-STOP-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-nft-accounting-stop.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-nft-accounting-stop.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 637885da7991b60489504fb4b018712bf8582e1a0996d3036e6a5ed4fc9a7dad \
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

Запустите обе фазы из того же сеанса в VM. В `USAGE` проверьте `test_meter_records_final_sample_when_last_accounting_interface_disappears` с успешным удалением и с отказом первой попытки. Пустой маршрут при запуске не должен создавать таблицу. После исчезновения WAN при отсутствии LAN подтвердите чтение до удаления и сохранение суммы 120/230 байт. При отказе первый отсчёт всё равно должен сохраниться, а успешный повтор с теми же показаниями ничего не должен прибавить. После удаления при пустом маршруте команды nftables выполняться не должны. При возврате `ppp0` проверьте создание новой таблицы и итог WAN 127/241 байт. Повторите прежние проверки чтения, замены через полночь и восстановления учёта после сбоев. В `ROUTE` проверьте прежний контракт приоритета явно указанного интерфейса.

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

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `ROUTE` и счётчики проверок по фазам. Отдельно укажите порядок действий, суммы перед прекращением и после возобновления учёта, исход повтора удаления и число команд при пустом маршруте. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные подставные исполнители команд. Проверка выполняется без sudo, установки XGW и изменения таблиц nftables или маршрутов рабочего шлюза.
