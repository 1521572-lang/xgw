# ThinkCentre · P1 · изоляция Qt в полном CI Proton

Точечные проверки R3 прошли три раза. Полный набор завершился с `SIGSEGV` в `test_vpn_ui_window` без итоговых XML. До аварии журнал показал 3507 успешных проверок и четыре падения, которые не повторились отдельно. В дампе видны ожидающие `accept` потоки фикстуры `test_speed`. Связь между ними и аварией Qt не установлена. [Отчёт R3](https://github.com/1521572-lang/xgw/blob/79c8010087eaba1460a0bd993481f129bd428d59/docs/reports/2026-12-11T1336Z_p1-proton-integration-r3.md)

R4 закрывает и дожидается локальных серверов скорости, удерживает `QApplication` на протяжении модуля окна и запускает каждый из пяти Qt-модулей в отдельном процессе. Оставшиеся тесты идут в группе `unit`. Сценарий сохраняет отдельные JUnit, а после завершения всех групп формирует общий JUnit и общее покрытие. Четыре упавших до аварии теста явно дожидаются сборки, результат которой проверяют. Файлы поставки сверяются с уже принятым деревом.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-proton-integration-r4-2026-12-11-2cb0add6` |
| Кандидат проверки | `2cb0add6d8ded87579c98f53aa8f545b1013c083` |
| Родитель кандидата | `9faeaafead099492ed6c5911c8e80fadb9b85c35` |
| Снимок проверки R3 | `33c25f11de2aebbbf9910a1d59b52c0b264461c3` |
| Исходник принятой поставки | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого архива | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |

## A. Закрепление

Выполняйте от обычного пользователя в одноразовой Ubuntu 24.04 amd64. Укажите полный SHA коммита этой карточки в `TASK_SHA` и абсолютный `TEST_PY` существующего окружения с зависимостями CI. Получите оба дерева из клона Git заранее. Отдельный бандл не требуется.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
task=${TASK_SHA:?Укажите полный SHA ТЗ R4}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
code=2cb0add6d8ded87579c98f53aa8f545b1013c083
parent=9faeaafead099492ed6c5911c8e80fadb9b85c35
before=33c25f11de2aebbbf9910a1d59b52c0b264461c3
release=1914cda32d140b71616a1557dafd83abffc46d3e
card=docs/handoff/P1-PROTON-INTEGRATION-R4-THINKCENTRE-2026-12-11.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-proton-ci-r4.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$code"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$before" "$code"
git -C "$repo" merge-base --is-ancestor "$release" "$code"
git -C "$repo" diff --quiet "$release" "$code" -- . \
    ':(exclude)docs/**' ':(exclude)tests/**' ':(exclude).github/workflows/unit.yml'
printf '%s\n' .github/workflows/unit.yml tests/run_unit_ci.sh tests/test_daemon.py \
    tests/test_fragment.py tests/test_speed.py tests/test_vpn_ui_window.py >"$work/expected-ci-files"
git -C "$repo" diff --name-only "$before" "$code" -- .github/workflows tests >"$work/actual-ci-files"
cmp "$work/expected-ci-files" "$work/actual-ci-files"
mkdir "$work/source" "$work/baseline" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
git -C "$repo" archive "$before" | tar -xf - -C "$work/baseline"
printf 'PIN=PASS TREE=PASS\n'
~~~

## B. Состав набора и точечные проверки

Сверьте список `nodeid` прежнего вызова `pytest --collect-only --ignore=tests/stand tests` на кандидате с объединением группы `unit` и пяти модулей Qt из `tests/run_unit_ci.sh`. Отфильтруйте строки `tests/...::...`, отсортируйте без удаления дубликатов и сравните через `cmp`. Укажите количество узлов и итог `COLLECTION`. В том же госте запустите проверки скорости и окна одним коротким прогоном, затем штатный изолированный набор в C.

~~~bash
cd "$work/source"
nodes=(
    tests/test_speed.py tests/test_vpn_ui_window.py
    tests/test_daemon.py::test_disabled_server_leaves_the_core_without_asking_subscriptions_again
    tests/test_daemon.py::test_switched_capture_is_reported_as_turned_on_not_as_lost_rules
    tests/test_daemon.py::test_dead_high_member_is_replaced_by_a_medium_spare
    tests/test_fragment.py::test_spare_that_answers_only_with_fragmenting_gets_it_and_keeps_it
)
if env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XGW_ROOT="$work/root-focused" \
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
    timeout -k 5s 12m "$TEST_PY" -u -B -P -m pytest -o addopts= -p no:cacheprovider \
    -v --tb=short --junitxml="$work/focused.xml" "${nodes[@]}" >"$work/focused.log" 2>&1; then
    printf 'FOCUSED=PASS\n'
else
    printf 'FOCUSED=FAIL RC=%s\n' "$?"
fi
~~~

Укажите отдельно исход проверки очистки серверов скорости, краш-узла Qt и четырёх упавших ранее узлов. Фикстура скорости завершается с ошибкой, если её поток остался жив после уборки.

## C. Полный Unit and Qt

Запустите штатный сценарий с лимитом 180 минут независимо от исхода точечных тестов. Отдельные строки `CI_SUITE=… RC=…` показывают, какие группы завершились и какие требуют диагностики.

~~~bash
if timeout -k 15s 180m bash "$work/source/tests/run_unit_ci.sh" \
    "$TEST_PY" "$work/ci" >"$work/ci.log" 2>&1; then
    printf 'UNIT_QT=PASS\n'
else
    printf 'UNIT_QT=FAIL RC=%s\n' "$?"
fi
~~~

При завершившихся группах проверьте шесть файлов `junit-*.xml`, общий `junit.xml` и `coverage.xml`. Укажите число успешных, пропущенных, упавших тестов и ошибок в каждой группе. Сверьте число уникальных тестов общего JUnit с суммой групп. Запишите покрытие строк и ветвей. При аварии сохраните JUnit завершившихся групп и трассировку проблемного процесса. При обычном падении приведите точный узел. Любой повтор укажите отдельно, сохраняйте результат первого прогона.

## D. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и сравниваемых деревьев, исходы `PIN`, `TREE`, `COLLECTION`, `FOCUSED`, поимённые `CI_SUITE` и общий `UNIT_QT`. Полные XML и журналы оставьте локально. Переустановка и изменение рабочего шлюза в задачу не входят. При общем `PASS` решение о слиянии в `main` принимает владелец.
