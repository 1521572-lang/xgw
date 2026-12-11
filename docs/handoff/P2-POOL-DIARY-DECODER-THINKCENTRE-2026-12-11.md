# ThinkCentre · P2 · восстановление чтения дневника FreePool

`xgw pool stats` и сборщик наблюдений М3 читают сохранённые счётчики и статус демона. Отказ JSON-декодера с `RecursionError` обходил обработку повреждённых записей и прерывал чтение. Кандидат сохраняет доступный расход при отказе чтения счётчиков. При отказе чтения статуса сборщик сохраняет снимок дневника и отмечает маршрут как `status_unavailable`. Следующее чтение использует актуальные данные.

Календарные границы дневника приняты на `7bd5632e`. Все 82 проверки прошли на ThinkCentre. [Отчёт](https://github.com/1521572-lang/xgw/blob/f3a4bb3583f6582a9f8bde12c65ec8a8a5c8c2b3/docs/reports/2026-12-11T2030Z_p2-pool-diary-window.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-pool-diary-decoder-2026-12-11-55e8f312` |
| Кандидат | `55e8f312ef99f1e7f4bec2efcf0d8a5d96b39e0c` |
| Родитель и предок бандла | `55e8f5edfdfe19fa1a5696a46ff0f1bb9e37f87e` |
| Ссылка внутри бандла | `refs/heads/test/p2-pool-diary-decoder-20261211` |
| SHA-256 бандла | `ccee0dbc600386c947a76c401d6f619b02b8daf59c2e5dce12d32ddb57833d9c` |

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
code=55e8f312ef99f1e7f4bec2efcf0d8a5d96b39e0c
parent=55e8f5edfdfe19fa1a5696a46ff0f1bb9e37f87e
ref=refs/heads/test/p2-pool-diary-decoder-20261211
card=docs/handoff/P2-POOL-DIARY-DECODER-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-p2-pool-diary-decoder.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-pool-diary-decoder.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ccee0dbc600386c947a76c401d6f619b02b8daf59c2e5dce12d32ddb57833d9c \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Дневник, сборщик и CLI

Запустите обе фазы из того же сеанса в VM. В `DIARY` проверьте два новых сценария с имитацией ошибки декодера. При отказе чтения счётчиков дневник должен вернуть существующий расход. Чтение сохраняет байты базы и запись счётчиков. После штатной записи нового счётчика он должен появиться вместе с прежним расходом. При отказе чтения статуса сборщик должен вывести `status_unavailable` с доступным снимком дневника, а после замены статуса вернуть `ready`. Проверьте прежние календарные границы и режим остановки при недоступном первом снимке. В `PILOT` проверьте CLI-отчёт о кандидатах и допуск по сохранённому статусу на локальных фикстурах.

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
check DIARY tests/test_freepool_stats.py tests/test_freepool_diary_collect.py \
    tests/test_freepool_diary_window.py
check PILOT tests/test_freepool_candidates.py
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `DIARY`, `PILOT` и число успешных, пропущенных, упавших проверок и ошибок каждой фазы. Отдельно запишите, сохранились ли расход и база после ошибки чтения, продолжился ли сбор и восстановилась ли готовность после сохранения исправного статуса. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Проверка выполняется без sudo, установки XGW и изменения рабочего шлюза.
