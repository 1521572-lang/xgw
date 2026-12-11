# ThinkCentre · P1 · срочная сборка маршрута устройства и полный CI Proton

Раздельный CI R4 завершился без аварии Qt. Собраны шесть JUnit групп, общий JUnit и `coverage.xml`. Из 4592 проверок прошли 4526, упала одна, 65 пропущены. Упавший `test_device_server_is_applied_at_once` прочитал пустой список применений сразу после шага. При отдельном повторе он прошёл на R4 и R3. [Отчёт R4](https://github.com/1521572-lang/xgw/blob/2b942851f5beed9ddbf08c88d3ad56da5ac0497a/docs/reports/2026-12-11T1856Z_p1-proton-integration-r4.md)

R5 использует существующую фикстуру блокирования сборки. Тест проверяет срочную заявку в первом шаге, сохранение прежнего конфига до завершения и применение готового правила ближайшим шагом вне окна перезапуска. Проверка повторного применения остаётся в тесте.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-proton-integration-r5-2026-12-11-16d1ce98` |
| Кандидат проверки | `16d1ce9862714b7d6a41b166a60c833653a31bb0` |
| Родитель кандидата | `72278a2e29bcc25dd56b78cef52f318c9867c4b1` |
| Снимок проверки R4 | `2cb0add6d8ded87579c98f53aa8f545b1013c083` |
| Исходник принятой поставки | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого архива | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |

## A. Закрепление

Выполняйте от обычного пользователя в одноразовой Ubuntu 24.04 amd64. Укажите полный SHA коммита этой карточки в `TASK_SHA` и абсолютный `TEST_PY` существующего окружения с зависимостями CI. Получите деревья из Git. Бандл не требуется.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
task=${TASK_SHA:?Укажите полный SHA ТЗ R5}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
code=16d1ce9862714b7d6a41b166a60c833653a31bb0
parent=72278a2e29bcc25dd56b78cef52f318c9867c4b1
before=2cb0add6d8ded87579c98f53aa8f545b1013c083
release=1914cda32d140b71616a1557dafd83abffc46d3e
card=docs/handoff/P1-PROTON-INTEGRATION-R5-THINKCENTRE-2026-12-11.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-proton-ci-r5.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$code"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$before" "$code"
git -C "$repo" merge-base --is-ancestor "$release" "$code"
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = tests/test_daemon.py
git -C "$repo" diff --quiet "$release" "$code" -- . \
    ':(exclude)docs/**' ':(exclude)tests/**' ':(exclude).github/workflows/unit.yml'
mkdir "$work/source" "$work/baseline" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
git -C "$repo" archive "$before" | tar -xf - -C "$work/baseline"
printf 'PIN=PASS TREE=PASS\n'
~~~

## B. Точечные проверки

Три раза проверьте срочное правило устройства и два сценария фоновой сборки. Каждый прогон пишет свой JUnit. Зафиксируйте, что тест проходит через заблокированную сборку и через её завершение.

~~~bash
cd "$work/source"
nodes=(
    tests/test_daemon.py::test_device_server_is_applied_at_once
    tests/test_daemon.py::test_background_build_keeps_status_and_applies_in_main
    tests/test_daemon.py::test_background_build_discards_stale_inputs
)
for attempt in 1 2 3; do
    if env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XGW_ROOT="$work/root-$attempt" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 5s 8m "$TEST_PY" -u -B -P -m pytest -o addopts= -p no:cacheprovider \
        -v --tb=short --basetemp="$work/pytest-$attempt" --junitxml="$work/focused-$attempt.xml" \
        "${nodes[@]}" >"$work/focused-$attempt.log" 2>&1; then
        printf 'FOCUSED_%s=PASS\n' "$attempt"
    else
        printf 'FOCUSED_%s=FAIL RC=%s\n' "$attempt" "$?"
    fi
done
~~~

## C. Полный Unit and Qt

Запустите штатный раздельный CI независимо от B. Оставьте лимит 180 минут. Ожидается тот же набор из 4592 собранных узлов. Зафиксируйте первый полный итог. При падении отдельно повторите конкретный узел на кандидате и снимке R4 в том же госте.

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
