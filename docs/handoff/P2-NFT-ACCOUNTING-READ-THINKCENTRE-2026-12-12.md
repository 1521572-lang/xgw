# ThinkCentre · P2 · чтение счётчиков nftables

Учёт устройств и WAN переустанавливал таблицу `xgw_acct` после любого сбоя чтения. При временной ошибке это обнуляло живые счётчики. Кандидат сохраняет таблицу и последний отсчёт при таймауте или повреждённом ответе. Ошибка, указывающая на отсутствие таблицы, по-прежнему запускает восстановление. Первый отсчёт после восстановления учитывает байты с момента создания таблицы.

Учёт неполных счётчиков Xray принят на `d703b2b9`. На ThinkCentre прошли 75 проверок. [Отчёт](https://github.com/1521572-lang/xgw/blob/ac7d9732d4612c2f4e2bdc4b57b9d35fad7f3ffc/docs/reports/2026-12-11T2248Z_p2-xray-partial-counters.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-nft-accounting-read-2026-12-12-d38eea05` |
| Кандидат | `d38eea0501c6ef915a5b9cc7840bc8bfc101cc8c` |
| Родитель и предок бандла | `4fd1f5a793a57edf2f530c6c34b2e241aabcd5dc` |
| Ссылка внутри бандла | `refs/heads/test/p2-nft-accounting-read-20261212` |
| SHA-256 бандла | `d2ac252ea2a9b5335a32dcb580935499eb263811b7f89c563dec81c2418e377b` |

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
code=d38eea0501c6ef915a5b9cc7840bc8bfc101cc8c
parent=4fd1f5a793a57edf2f530c6c34b2e241aabcd5dc
ref=refs/heads/test/p2-nft-accounting-read-20261212
card=docs/handoff/P2-NFT-ACCOUNTING-READ-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-nft-accounting-read.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-nft-accounting-read.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' d2ac252ea2a9b5335a32dcb580935499eb263811b7f89c563dec81c2418e377b \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Учёт и чтение таблицы

Запустите обе фазы из того же сеанса в VM. В `USAGE` проверьте четыре варианта `test_meter_keeps_nft_baseline_after_an_unavailable_listing`: таймаут, ошибочный JSON, неверная структура и некорректное значение счётчика. Подтвердите одну установку таблицы и итоговые суммы устройства 50/90 и WAN 120/230 байт. В `test_meter_reinstalls_a_missing_nft_accounting_table` подтвердите две установки при исчезновении таблицы и итог WAN 107/211 байт после восстановления. Повторите прежние проверки учёта Xray, устройств и WAN и записи при сбоях SQLite. В `LISTING` проверьте штатное чтение таблиц через прежний интерфейс хранилища снимков.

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
check LISTING tests/test_nft.py::test_listings_run_nft_again_only_when_the_generation_changes
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `USAGE`, `LISTING` и счётчики проверок по фазам. Отдельно укажите число установок и итоговые суммы в обеих группах сценариев. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные подставные исполнители команд. Проверка выполняется без sudo, установки XGW и изменения таблиц nftables рабочего шлюза.
