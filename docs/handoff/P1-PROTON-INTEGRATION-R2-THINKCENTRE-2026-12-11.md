# ThinkCentre · P1 · повтор Unit and Qt для Proton

Снимок `c46a18c3` прошёл сверку дерева и сборку. Две пересборки совпали побайтно и дали SHA-256 исторического архива R4. Полный Unit and Qt остановился примерно на 48% по 55-минутному лимиту. Один узел падал и на принятом дереве при проверке метаданных фикстуры. Второй узел в госте остался без имени. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/48244064c8352e54c3bec80d01fa49c1d67ef9c5/docs/reports/2026-12-11T0849Z_p1-proton-integration.md)

В кандидате R2 фикстура задаёт права установленных тестовых файлов явно и проверяет, что отказ HTTPS достиг нужной стадии. Сценарий CI записывает имена тестов сразу. Принятый архив остаётся основанием фазы поставки. Этот проход закрывает Unit and Qt в одноразовой Ubuntu 24.04 amd64 обычным пользователем. Решение о слиянии в `main` остаётся за владельцем.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-proton-integration-r2-2026-12-11-91d12405` |
| Кандидат проверки | `91d124058cb23239de38b104aca62a5c8031fd5d` |
| Родитель кандидата | `ba0cbd4aa07fad601f755e419f594dc6c64f594e` |
| Принятый снимок сборки | `c46a18c3e91b69a6e9ce0d2e14b04da4a6269dff` |
| Исходник установленной поставки | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого архива | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |

## A. Закрепление

Укажите полный SHA коммита публикации карточки в `TASK_SHA` и абсолютный `TEST_PY` существующего окружения с зависимостями из `tests/requirements-ci.txt` и системными PyQt6/QtSvg. Создайте рабочий каталог в `/var/tmp` гостя и сохраните его путь. Объекты Git скачиваются по SHA, отдельного бандла нет.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
task=${TASK_SHA:?Укажите полный SHA коммита публикации ТЗ R2}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
code=91d124058cb23239de38b104aca62a5c8031fd5d
parent=ba0cbd4aa07fad601f755e419f594dc6c64f594e
first=c46a18c3e91b69a6e9ce0d2e14b04da4a6269dff
release=1914cda32d140b71616a1557dafd83abffc46d3e
card=docs/handoff/P1-PROTON-INTEGRATION-R2-THINKCENTRE-2026-12-11.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-proton-ci-r2.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$code"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$first" "$code"
git -C "$repo" merge-base --is-ancestor "$release" "$code"
git -C "$repo" diff --quiet "$release" "$code" -- . ':(exclude)docs/**' ':(exclude)tests/**'
printf '%s\n' tests/run_unit_ci.sh tests/test_background_build_helper.py >"$work/expected-ci-files"
git -C "$repo" diff --name-only "$first" "$code" -- tests >"$work/actual-ci-files"
cmp "$work/expected-ci-files" "$work/actual-ci-files"
mkdir "$work/source" "$work/home"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS TREE=PASS\n'
~~~

## B. Фикстура с двумя масками прав

Укажите результат обоих прогонов. При сбое сохраните traceback и запустите C, чтобы получить независимый итог общего набора.

~~~bash
cd "$work/source"
for mask in 0077 0002; do
    if (
        umask "$mask"
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XGW_ROOT="$work/root-$mask" \
            PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 5s 3m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -q --tb=short --basetemp="$work/pytest-$mask" \
            --junitxml="$work/background-$mask.xml" tests/test_background_build_helper.py
    ) >"$work/background-$mask.log" 2>&1; then
        printf 'BACKGROUND_UMASK_%s=PASS\n' "$mask"
    else
        printf 'BACKGROUND_UMASK_%s=FAIL RC=%s\n' "$mask" "$?"
    fi
done
~~~

## C. Полный Unit and Qt

Дайте гостю до 180 минут на полный набор, поскольку предыдущий запустил примерно половину тестов за 55 минут. Оставьте гостя включённым до записи `junit.xml` и `coverage.xml`. При повторном таймауте сохраните журнал с именами упавших узлов и последнего начатого теста.

~~~bash
if timeout -k 15s 180m bash "$work/source/tests/run_unit_ci.sh" \
    "$TEST_PY" "$work/ci" >"$work/ci.log" 2>&1; then
    printf 'UNIT_QT=PASS\n'
else
    printf 'UNIT_QT=FAIL RC=%s\n' "$?"
fi
~~~

При завершившемся прогоне укажите passed/failed/skipped из JUnit, число успешных тестов в каждой из четырёх групп Qt и покрытие строк и ветвей. При новом падении укажите точный узел. Повторите только этот узел на кандидате и на `c46a18c3` в том же госте. Первый общий исход сохраните в отчёте независимо от исхода точечного повтора.

## D. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и принятой поставки, исходы `PIN`, `TREE`, `BACKGROUND_UMASK_0077`, `BACKGROUND_UMASK_0002` и `UNIT_QT`, длительность и сводку покрытия. Укажите совпадение дерева поставки и SHA принятого архива из предыдущего отчёта. XML и полные журналы оставьте локально. При блокировке укажите последний выполненный тест или недостающую зависимость и сохраните доступные результаты. Сборку, переустановку и проверку на рабочем шлюзе не повторяйте.
