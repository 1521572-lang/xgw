# ThinkCentre · P2 · неполный замер скорости в дневнике FreePool

Текстовый `xgw pool stats` вычислял среднюю скорость по сохранённой взвешенной сумме и длительности замера. Если в записи была только длительность, вывод прерывался до показа трафика. Кандидат считает среднюю при наличии пригодной пары. В других случаях действует штатная пометка об отсутствии замера, а остальная сводка выводится целиком.

Восстановление после ошибки JSON-декодера принято на `55e8f312`. Все 63 проверки прошли на ThinkCentre. [Отчёт](https://github.com/1521572-lang/xgw/blob/4bfa20e97a29fd7ec4c1d9c680519c5d49540403/docs/reports/2026-12-11T2048Z_p2-pool-diary-decoder.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-pool-diary-speed-2026-12-11-036e7ef0` |
| Кандидат | `036e7ef0e20212754d6a4cb99ca6f4549e4c816f` |
| Родитель и предок бандла | `22884cc65c8c516f2ec36d7a7772fa1e5fdf2008` |
| Ссылка внутри бандла | `refs/heads/test/p2-pool-diary-speed-20261211` |
| SHA-256 бандла | `9c653e87bfb68b389be11427af7e34228329c23b7dc55e1393c05696b29db056` |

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
code=036e7ef0e20212754d6a4cb99ca6f4549e4c816f
parent=22884cc65c8c516f2ec36d7a7772fa1e5fdf2008
ref=refs/heads/test/p2-pool-diary-speed-20261211
card=docs/handoff/P2-POOL-DIARY-SPEED-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-p2-pool-diary-speed.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-pool-diary-speed.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 9c653e87bfb68b389be11427af7e34228329c23b7dc55e1393c05696b29db056 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Текстовый отчёт и регрессия дневника

Запустите обе фазы из того же сеанса в VM. В `SPEED` проверьте все десять вариантов текстового CLI. При неполном, непригодном или непредставимом замере отчёт должен вывести штатную пометку об отсутствии скорости, показать счётчик замеров, время и расход. Корректные 0 и 50 Мбит/с должны выводиться как результаты измерения. Проверьте код возврата, пустой stderr и побайтовую сохранность базы. В `DIARY` повторите остальные проверки дневника, включая JSON-снимок, календарные границы и восстановление после ошибки чтения. Десять проверок фазы `SPEED` исключены из `DIARY` выражением `-k`.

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
check SPEED tests/test_freepool_stats.py::test_cli_diary_keeps_other_totals_with_partial_speed
check DIARY tests/test_freepool_stats.py tests/test_freepool_diary_collect.py \
    tests/test_freepool_diary_window.py -k 'not test_cli_diary_keeps_other_totals_with_partial_speed'
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `SPEED`, `DIARY` и число успешных, пропущенных, упавших проверок и ошибок каждой фазы. Отдельно укажите судьбу расхода и счётчиков при неполном замере, результат для 0 и 50 Мбит/с и результат сравнения файла базы. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Проверка выполняется без sudo, установки XGW и изменения рабочего шлюза.
