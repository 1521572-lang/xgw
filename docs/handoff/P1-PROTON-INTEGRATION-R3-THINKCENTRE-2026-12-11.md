# ThinkCentre · P1 · стабилизация Unit and Qt для Proton

На `91d12405` полный Unit and Qt завершился с 4522 успешными проверками, пятью падениями и 65 пропусками. Все 61 проверки Qt прошли. Тест памяти профилей воспроизводимо падал на жёстко заданной позиции в списке. Четыре других теста прошли точечный повтор, точные причины падений в общем наборе отчёт не установил. [Отчёт R2](https://github.com/1521572-lang/xgw/blob/4a52c892615f59d86f30e27684c36095dd4b0c58/docs/reports/2026-12-11T1120Z_p1-proton-integration-r2.md)

Кандидат проверяет перенос успешного элемента в начало, неуспешного в конец и сохранение порядка остальных. Тест страницы передаёт время снимка явно. Три проверки применения дожидаются сборки там, где их утверждения относятся к уже применённому результату. Сценарии, проверяющие саму фоновую сборку, продолжат работать со штатным ожиданием.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-proton-integration-r3-2026-12-11-33c25f11` |
| Кандидат проверки | `33c25f11de2aebbbf9910a1d59b52c0b264461c3` |
| Родитель кандидата | `6475582c5a22f9b550f04a9b1831b0bb9f9404ec` |
| Снимок проверки R2 | `91d124058cb23239de38b104aca62a5c8031fd5d` |
| Исходник принятой поставки | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого архива | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |

## A. Закрепление

Выполняйте от обычного пользователя в одноразовой Ubuntu 24.04 amd64. Укажите полный SHA коммита публикации карточки в `TASK_SHA` и абсолютный `TEST_PY` существующего окружения с зависимостями CI. Извлеките оба снимка заранее из клона Git. Бандл для этой карточки не нужен.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
task=${TASK_SHA:?Укажите полный SHA коммита публикации ТЗ R3}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
code=33c25f11de2aebbbf9910a1d59b52c0b264461c3
parent=6475582c5a22f9b550f04a9b1831b0bb9f9404ec
before=91d124058cb23239de38b104aca62a5c8031fd5d
release=1914cda32d140b71616a1557dafd83abffc46d3e
card=docs/handoff/P1-PROTON-INTEGRATION-R3-THINKCENTRE-2026-12-11.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-proton-ci-r3.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$code"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$before" "$code"
git -C "$repo" merge-base --is-ancestor "$release" "$code"
git -C "$repo" diff --quiet "$release" "$code" -- . ':(exclude)docs/**' ':(exclude)tests/**'
printf '%s\n' tests/test_daemon.py tests/test_notify_page.py tests/test_path_diversity.py \
    tests/test_profile_memory.py >"$work/expected-ci-files"
git -C "$repo" diff --name-only "$before" "$code" -- tests >"$work/actual-ci-files"
cmp "$work/expected-ci-files" "$work/actual-ci-files"
mkdir "$work/source" "$work/baseline" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
git -C "$repo" archive "$before" | tar -xf - -C "$work/baseline"
printf 'PIN=PASS TREE=PASS\n'
~~~

## B. Точечные проверки

Запустите пять упавших узлов, два контроля фоновой сборки и весь `test_background_build_helper.py` при `umask 0002`. Отразите в отчёте реальные счётчики файла из JUnit. Повторите тест памяти профилей на исходнике R2. Ожидается, что этот тест сохранит прежнее падение на R2 и пройдёт на R3.

~~~bash
profile_node=tests/test_profile_memory.py::test_success_first_and_failure_last_cut_the_attempts
focused=(
    tests/test_daemon.py::test_new_config_is_applied_before_the_rules_when_capture_waits_for_it
    tests/test_daemon.py::test_reserve_that_stops_answering_is_replaced_by_the_next_cheapest
    tests/test_notify_page.py::test_page_shows_state_servers_and_devices_and_escapes_foreign_text
    tests/test_path_diversity.py::test_replacement_says_why_in_status_and_events_without_addresses
    "$profile_node"
    tests/test_daemon.py::test_background_build_keeps_status_and_applies_in_main
    tests/test_daemon.py::test_background_build_discards_stale_inputs
    tests/test_background_build_helper.py
)

check() (
    tree=$1
    label=$2
    shift 2
    cd "$tree" || exit 2
    umask 0002
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XGW_ROOT="$work/root-$label" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 5s 8m "$TEST_PY" -u -B -P -m pytest -o addopts= -p no:cacheprovider \
        -v --tb=short --basetemp="$work/pytest-$label" --junitxml="$work/$label.xml" "$@"
)

if check "$work/baseline" baseline "$profile_node" >"$work/baseline.log" 2>&1; then
    printf 'BASELINE_PROFILE_RC=0\n'
else
    printf 'BASELINE_PROFILE_RC=%s\n' "$?"
fi
for attempt in 1 2 3; do
    if check "$work/source" "focused-$attempt" "${focused[@]}" >"$work/focused-$attempt.log" 2>&1; then
        printf 'FOCUSED_%s=PASS\n' "$attempt"
    else
        printf 'FOCUSED_%s=FAIL RC=%s\n' "$attempt" "$?"
    fi
done
~~~

## C. Полный Unit and Qt

Запустите штатный набор независимо от результата B. Лимит в госте остаётся 180 минут. Журнал записывает имена тестов сразу.

~~~bash
if timeout -k 15s 180m bash "$work/source/tests/run_unit_ci.sh" \
    "$TEST_PY" "$work/ci" >"$work/ci.log" 2>&1; then
    printf 'UNIT_QT=PASS\n'
else
    printf 'UNIT_QT=FAIL RC=%s\n' "$?"
fi
~~~

Если полному набору не удалось пройти, приведите точные узлы и короткие обезличенные трассировки. Повторите упавшие узлы на R3 и R2 в том же госте, задавая уникальный `label` функции `check`. Зафиксируйте первый полный итог независимо от результата повторов.

## D. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и снимков сравнения. Приложите исходы `PIN`, `TREE`, `BASELINE_PROFILE`, три `FOCUSED` и `UNIT_QT`, счётчики JUnit по всему набору и Qt, покрытие строк и ветвей. Поставку и шлюз оставьте в прежнем состоянии. При `UNIT_QT=PASS` результат готов к решению владельца по `main`.
