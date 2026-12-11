# ThinkCentre · P1 · синхронизация проверок применённой конфигурации Proton

Целевой тест срочного маршрута устройства на R5 прошёл в трёх точечных прогонах и в полном CI. Раздельный набор завершился без аварий. Итог 4525 успешных проверок, два падения, 65 пропусков. Оба упавших теста проходят отдельно на R5 и R4. В полном прогоне один увидел пустой список применений, другой прочитал прежний профиль. [Отчёт R5](https://github.com/1521572-lang/xgw/blob/b20b751f447656525ed795780ef984673a5bdfcf/docs/reports/2026-12-11T1745Z_p1-proton-integration-r5.md)

R6 включает синхронное ожидание в двух сценариях смены адреса пробы и общей фикстуре проверок поведения профилей. Отдельные тесты фоновой сборки сохраняют штатное ожидание. Утверждения о состоянии, выбранном адресе и сроках повторной попытки сохраняются.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-proton-integration-r6-2026-12-11-032eecd6` |
| Кандидат проверки | `032eecd6473dcaf3a8c9f004ced4ea00d466d574` |
| Родитель кандидата | `156458e6bfa91f146f1d148e23603760e8a0bb4a` |
| Снимок проверки R5 | `16d1ce9862714b7d6a41b166a60c833653a31bb0` |
| Исходник принятой поставки | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого архива | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |

## A. Закрепление

Выполняйте от обычного пользователя в одноразовой Ubuntu 24.04 amd64. Укажите полный SHA коммита этой карточки в `TASK_SHA` и абсолютный `TEST_PY` существующего окружения с зависимостями CI. Получите деревья из Git без отдельного бандла.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
task=${TASK_SHA:?Укажите полный SHA ТЗ R6}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
code=032eecd6473dcaf3a8c9f004ced4ea00d466d574
parent=156458e6bfa91f146f1d148e23603760e8a0bb4a
before=16d1ce9862714b7d6a41b166a60c833653a31bb0
release=1914cda32d140b71616a1557dafd83abffc46d3e
card=docs/handoff/P1-PROTON-INTEGRATION-R6-THINKCENTRE-2026-12-11.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-proton-ci-r6.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$code"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$before" "$code"
git -C "$repo" merge-base --is-ancestor "$release" "$code"
printf '%s\n' tests/test_daemon.py tests/test_fragment.py >"$work/expected-ci-files"
git -C "$repo" diff --name-only "$parent" "$code" >"$work/actual-ci-files"
cmp "$work/expected-ci-files" "$work/actual-ci-files"
git -C "$repo" diff --quiet "$release" "$code" -- . \
    ':(exclude)docs/**' ':(exclude)tests/**' ':(exclude).github/workflows/unit.yml'
mkdir "$work/source" "$work/baseline" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
git -C "$repo" archive "$before" | tar -xf - -C "$work/baseline"
printf 'PIN=PASS TREE=PASS\n'
~~~

## B. Точечные проверки

Три раза запустите оба сценария смены адреса пробы, весь модуль поведения профилей и два контроля фоновой сборки. Проверьте два упавших в R5 узла по имени в каждом JUnit.

~~~bash
cd "$work/source"
nodes=(
    tests/test_daemon.py::test_dead_probe_url_is_told_apart_from_dead_servers
    tests/test_daemon.py::test_dead_probe_url_is_found_while_the_reserve_carries_the_traffic
    tests/test_daemon.py::test_device_server_is_applied_at_once
    tests/test_daemon.py::test_background_build_keeps_status_and_applies_in_main
    tests/test_fragment.py
)
for attempt in 1 2 3; do
    if env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XGW_ROOT="$work/root-$attempt" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 5s 12m "$TEST_PY" -u -B -P -m pytest -o addopts= -p no:cacheprovider \
        -v --tb=short --basetemp="$work/pytest-$attempt" --junitxml="$work/focused-$attempt.xml" \
        "${nodes[@]}" >"$work/focused-$attempt.log" 2>&1; then
        printf 'FOCUSED_%s=PASS\n' "$attempt"
    else
        printf 'FOCUSED_%s=FAIL RC=%s\n' "$attempt" "$?"
    fi
done
~~~

## C. Полный Unit and Qt

Запустите штатный раздельный CI независимо от B. Оставьте лимит 180 минут. Ожидается тот же набор из 4592 узлов. Сохраните исход первого прогона и отдельно повторите упавшие узлы на R6 и R5 в том же госте.

~~~bash
if timeout -k 15s 180m bash "$work/source/tests/run_unit_ci.sh" \
    "$TEST_PY" "$work/ci" >"$work/ci.log" 2>&1; then
    printf 'UNIT_QT=PASS\n'
else
    printf 'UNIT_QT=FAIL RC=%s\n' "$?"
fi
~~~

Сверьте шесть отдельных JUnit с общим `junit.xml`, в `coverage.xml` проверьте покрытие строк и ветвей. Итоговый PASS требует штатного завершения всех групп без падений и ошибок.

## D. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и сравниваемых деревьев, исходы `PIN`, `TREE`, три `FOCUSED`, поимённые `CI_SUITE` и общий `UNIT_QT`. Полные XML и журналы оставьте локально. Переустановка и изменение рабочего шлюза в задачу не входят. При общем `PASS` решение о слиянии в `main` принимает владелец.
