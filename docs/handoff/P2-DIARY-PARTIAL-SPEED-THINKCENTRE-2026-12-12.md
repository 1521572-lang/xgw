# ThinkCentre · P2 · неполные замеры скорости в сводке FreePool

Неполный замер скорости мог оставить сводку без дневника или дать неверную среднюю. Кандидат исключает скоростные разницы между снимками с неполной парой и сохраняет остальные счётчики. При таком пропуске средняя за окно недоступна. Для расчёта по полным парам используется та же проверка, что в текстовом дневнике.

Запись после коррекции часов принята на `17e31730`. На ThinkCentre прошли 133 проверки. [Отчёт](https://github.com/1521572-lang/xgw/blob/82671aab2abc9054d044369586d705ff84088d5b/docs/reports/2026-12-12T0510Z_p2-usage-clock-correction.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-diary-partial-speed-2026-12-12-69b4e11c` |
| Кандидат | `69b4e11c3af51074989df8ac18b6496e98845923` |
| Родитель и предок бандла | `4425ca3224417807bf8e879d121a7b7a38beaf08` |
| Ссылка внутри бандла | `refs/heads/test/p2-diary-partial-speed-20261212` |
| SHA-256 бандла | `cc3b5a053f6d0ace628e7468bf8ecc6b6e5abd0b2594737d08ca4e27fc7522d7` |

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
code=69b4e11c3af51074989df8ac18b6496e98845923
parent=4425ca3224417807bf8e879d121a7b7a38beaf08
ref=refs/heads/test/p2-diary-partial-speed-20261212
card=docs/handoff/P2-DIARY-PARTIAL-SPEED-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-diary-partial-speed.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-diary-partial-speed.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' cc3b5a053f6d0ace628e7468bf8ecc6b6e5abd0b2594737d08ca4e27fc7522d7 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Сводка и текстовый дневник

В `DIARY` проверьте четыре варианта `test_window_keeps_traffic_and_time_when_speed_is_incomplete`. Сводка должна сохранить 20 байт расхода и 10 секунд активности, а средняя скорость должна быть `null`. Неполный замер не должен обозначаться как сброс других счётчиков. В `test_window_checks_the_speed_average` проверьте корректный измеренный ноль, недоступную среднюю при непредставимом результате и успешную сериализацию JSON. Повторите прежние проверки полного окна, сброса расхода, календарных границ, точных больших целых и исходов текстового дневника при неполном замере.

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
~~~

## C. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы `PIN`, `DIARY` и счётчики проверок. Отдельно укажите расход, длительность и среднюю по каждому варианту и побочные исходы проверки полного окна. При отклонении укажите первый обезличенный сбой и причину пропуска фазы. Используйте временные базы и штатные фикстуры. Проверка выполняется без sudo, установки XGW и изменения или перезапуска рабочего шлюза.
