# ThinkCentre · M2 · различение профилей Hysteria 2 в JSON Xray

Flash, выполните один изолированный проход на Ubuntu 24.04. При любом результате нужен отдельный обезличенный отчёт по M2. Проверка GUI остаётся самостоятельной. Рабочий шлюз, реальные подписки, ключи, службы и каталог `/opt/xgw` не используются. Для этого задания достаточно обычного пользователя и Python из принятого окружения P1.

**Вопрос для проверки.** При одинаковых протоколе, адресе, порте, SNI и транспорте два выхода Xray отличаются только `streamSettings.hysteriaSettings.auth`. В родительской версии это поле отсутствует в ключе варианта. Сначала подтвердите потерю одного выхода при сборке на родителе, затем примените тот же сценарий к кандидату. Обработка ссылок `hy2://` и JSON sing-box должна сохраниться.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `m2-hysteria-xray-identity-2026-12-12-80369f99` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/80369f9975a4ac83abb05c3d6caf7d94b024b869) | `80369f9975a4ac83abb05c3d6caf7d94b024b869` |
| Родитель и предок бандла | `a82e860a1ab8b30afac424bc66419746d6ce401f` |
| Ссылка внутри бандла | `refs/heads/test/m2-hysteria-xray-identity-20261212` |
| SHA-256 бандла | `ad8b1cab09dac46bb908f420c432e06298be89b25ef65f482a0a422ad3ee6639` |

## A. Закрепление

В Bash из имеющегося клона укажите в `TASK_SHA` полный SHA публикации карточки из NEXT_STEP. При необходимости задайте абсолютный путь к интерпретатору в `TEST_PY`. Продолжайте в той же оболочке.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=80369f9975a4ac83abb05c3d6caf7d94b024b869
parent=a82e860a1ab8b30afac424bc66419746d6ce401f
ref=refs/heads/test/m2-hysteria-xray-identity-20261212
card=docs/handoff/M2-HYSTERIA-XRAY-IDENTITY-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-m2-hysteria-xray-identity.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-m2.XXXXXXXX)
mkdir "$work"/{before,after}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ad8b1cab09dac46bb908f420c432e06298be89b25ef65f482a0a422ad3ee6639 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --check "$parent" "$code"
mapfile -t changed < <(git -C "$repo" diff --name-only "$parent" "$code")
expected=(src/xgw/engine.py src/xgw/masking.py src/xgw/model.py src/xgw/parsers/hysteria2.py
          src/xgw/parsers/xray_json.py tests/test_hysteria_identity.py)
test "${changed[*]}" = "${expected[*]}"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/before"
git -C "$repo" archive "$code" | tar -xf - -C "$work/after"
suite=tests/test_hysteria_identity.py
test ! -e "$work/before/$suite"
cp "$work/after/$suite" "$work/before/$suite"
cmp "$work/after/$suite" "$work/before/$suite"
py=${TEST_PY:-python3}
"$py" -B -V
printf 'PIN=PASS\n'
~~~

При несовпадении SHA или состава остановитесь и зафиксируйте расхождение. После успешного PIN при сбое любой фазы выполните остальные доступные фазы.

## B. Воспроизведение и исправление

В копию родителя переносится только тест. Для каждого запуска отдельные путь импорта, каталог pytest и JUnit. Не устанавливайте пакет поверх рабочего XGW.

~~~bash
run_m2() {
    local phase=$1 tree=$2 rc=0
    shift 2
    (
        cd "$work/$tree" || exit 2
        export PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1
        export XGW_ROOT="$work/root-$phase"
        "$py" -B -P -m pytest -o addopts= -p no:cacheprovider -v -rs \
            --basetemp="$work/tmp-$phase" --junitxml="$work/$phase.xml" "$@"
    ) >"$work/$phase.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
    tail -n 6 "$work/$phase.log"
}
control="$suite::test_two_accounts_survive_selection_and_build"
run_m2 BEFORE before "$control"
run_m2 AFTER after "$suite"
run_m2 CONTRACTS after tests/test_model.py tests/test_parsers.py tests/test_convert.py \
    tests/test_engine.py tests/test_generator.py tests/test_masking.py \
    tests/test_profile_memory.py tests/test_singbox.py tests/test_subscription_reasons.py
lint_rc=0
(cd "$work/after" && ruff check --no-cache "${changed[@]}") >"$work/lint.log" 2>&1 || lint_rc=$?
printf 'LINT RC=%s\n' "$lint_rc"
tail -n 8 "$work/lint.log"
~~~

**BEFORE** считается воспроизведением только при RC=1 и единственном падении с текстом `M2: two Xray accounts collapsed during selection`. Ошибка импорта, отсутствие окружения и произвольное падение не подтверждают дефект. Если родитель проходит, укажите `NOT_REPRODUCED` и приложите числа исходов.

**AFTER** должен пройти все девять случаев без пропусков. Проверьте разделение A и B до и после сборки, схлопывание настоящего дубля, сохранение выбора при A → A+B → B+A → A и смене роли. Вариант B сам по себе не должен получить выбор A. Проверьте перенос старого тега из применённого конфига с историей и без неё. При неоднозначности без подтверждения нельзя назначать старый тег по порядку записей. Сверьте права 0600, отсутствие открытых значений авторизации в истории, списке для панели и диагностике, включая экранированный JSON. Исходная подписка и конфигурация ядра содержат синтетические данные для подключения по назначению.

**CONTRACTS** охватывает общий механизм отпечатков, преобразование форматов, генерацию, маскирование и память профилей. Для пропуска укажите причину. Для Ruff отделите новые замечания от ранее существовавших.

## C. Сверка и публикация

~~~bash
"$py" -B - "$work" <<'PY'
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

for phase in ("BEFORE", "AFTER", "CONTRACTS"):
    path = Path(sys.argv[1]) / (phase + ".xml")
    if not path.is_file():
        print(phase, "NO_JUNIT")
        continue
    cases = ET.parse(path).findall(".//testcase")
    counts = {key: sum(c.find(key) is not None for c in cases)
              for key in ("failure", "error", "skipped")}
    print(phase, len(cases), counts)
    if phase == "BEFORE":
        failures = [c.find("failure") for c in cases if c.find("failure") is not None]
        marker = "M2: two Xray accounts collapsed during selection"
        confirmed = (len(cases) == len(failures) == 1 and
                     marker in (failures[0].get("message", "") + (failures[0].text or "")))
        print("EXPECTED_FAILURE", confirmed)
PY
~~~

Опубликуйте в ветке `docs/thinkcentre-updates` один файл `docs/reports/<UTC>_m2-hysteria-xray-identity.md`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Приведите исходы PIN, BEFORE, AFTER, CONTRACTS, LINT, числа по JUnit, подтверждение переноса выбора и итог PASS, FAIL или BLOCKED. При ошибке укажите шаг и первую обезличенную причину. Проверка ограничена локальным импортом и сборкой. Подключение к провайдеру в неё не входит. Не публикуйте JSON, значения авторизации, адреса пользователей, полные журналы или XML. После сохранения результатов очистите только временный каталог задания.
