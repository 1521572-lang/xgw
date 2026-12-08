# ThinkCentre · P2 · повтор watchdog для чтения статуса CLI

Кандидат `84ad1245` прошёл `STATUS` (119/119), `PANEL` (92/92) и `CLI_STATUS`. В `WATCHDOG` за 480 секунд прошли 115 тестов без падений, полный прогон остановился по лимиту. Два меньших файла отдельно дали 41/41. Осталось завершить `tests/test_daemon.py` на том же кандидате. [Первый отчёт](https://github.com/1521572-lang/xgw/blob/82c9e871abc75eb62ddf41af078b533a5281b615/docs/reports/2026-12-08T0515Z_p2-cli-status-readonly.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-cli-status-watchdog-r2-2026-12-08-84ad1245` |
| Кандидат | `84ad1245b3b596944bfd930325618173c1391d13` |
| Родитель и предок бандла | `f157822c86fdc6756ca0fdfbb356ec25f108ebeb` |
| Исходное ТЗ и коммит бандла | `e3dc53203e01589380ac496569a0be83e29495dc` |
| Ветка бандла | `refs/heads/test/p2-cli-status-readonly-20261208` |
| SHA-256 бандла | `6756d025791cc72e5058bd91ebbb2fc660345b50fe24856ce44c7f2b32c74e16` |

## A. Закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и абсолютный `TEST_PY` с pytest. Укажите полный `TASK_SHA` новой карточки. Бандл совпадает с опубликованным в исходном ТЗ.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=f157822c86fdc6756ca0fdfbb356ec25f108ebeb
candidate=84ad1245b3b596944bfd930325618173c1391d13
ref=refs/heads/test/p2-cli-status-readonly-20261208
card=docs/handoff/P2-CLI-STATUS-WATCHDOG-R2-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-cli-status-readonly.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-cli-status.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
original=e3dc53203e01589380ac496569a0be83e29495dc
git -C "$repo" merge-base --is-ancestor "$original" "$task"
test "$(git -C "$repo" rev-parse "$original:$artifact")" = "$(git -C "$repo" rev-parse "$task:$artifact")"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 6756d025791cc72e5058bd91ebbb2fc660345b50fe24856ce44c7f2b32c74e16 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Все тесты test_daemon.py

В той же оболочке откройте четыре последовательные группы по порядку сбора тестов. У каждой группы отдельный лимит 720 секунд, свежий префикс XGW, журнал с именами тестов и JUnit. При затянувшемся тесте pytest запишет стеки через 90 секунд. [Диагностика зависших тестов](https://docs.pytest.org/en/stable/how-to/failures.html#fault-handler)

~~~bash
state_dir=$(mktemp -d /tmp/xgw-wd.XXXXXXXX)
run_pytest() (
    set -euo pipefail
    local checkout=$1 label=$2 budget=$3
    shift 3
    cd "$checkout"
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN -u PYTEST_PLUGINS \
        XGW_ROOT="$state_dir/$label/root" PYTHONPATH="$checkout/src" \
        PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s "$budget" "$TEST_PY" -B -m pytest -o addopts= \
        -p no:cacheprovider --basetemp "$state_dir/$label/pytest" "$@"
)
mkdir "$state_dir/collect"
run_pytest "$work/source" collect 90s --collect-only -q tests/test_daemon.py >"$work/collect.log" 2>&1
mapfile -t cases < <(grep '^tests/test_daemon\.py::' "$work/collect.log")
total=${#cases[@]}
test "$total" -ge 4
printf '%s\n' "${cases[@]}" >"$work/collected.txt"

run_group() {
    local checkout=$1 label=$2 budget=$3 rc=0
    shift 3
    mkdir "$state_dir/$label"
    printf '%s\n' "$@" >"$work/$label.cases"
    run_pytest "$checkout" "$label" "$budget" -vv -rs --tb=short --durations=10 \
        -o faulthandler_timeout=90 --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    printf '%s\n' "$rc" >"$work/$label.rc"
    printf '%s RC=%s SELECTED=%s\n' "$label" "$rc" "$#"
}

for ((group=0; group<4; group++)); do
    start=$((total * group / 4))
    end=$((total * (group + 1) / 4))
    run_group "$work/source" "DAEMON-$((group + 1))" 720s "${cases[@]:start:end-start}"
done

"$TEST_PY" -B - "$work" <<'PY_RESULTS'
from collections import Counter
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1])
expected = Counter((root / "collected.txt").read_text().splitlines())
selected = Counter()
outcomes = Counter()
complete = True
for number in range(1, 5):
    group = f"DAEMON-{number}"
    planned = (root / f"{group}.cases").read_text().splitlines()
    selected.update(planned)
    rc = int((root / f"{group}.rc").read_text())
    try:
        cases = list(ET.parse(root / f"{group}.xml").iter("testcase"))
    except (OSError, ET.ParseError):
        print(f"{group} incomplete_xml RC={rc}")
        complete = False
        continue
    seen = Counter(case.attrib["name"] for case in cases)
    if rc or seen != Counter(item.split("::", 1)[1] for item in planned):
        complete = False
    for case in cases:
        outcome = next((child.tag for child in case if child.tag in {"failure", "error", "skipped"}),
                       "passed")
        outcomes[outcome] += 1
        if outcome != "passed":
            complete = False
    print(f"{group} RC={rc} REPORTED={len(cases)} EXPECTED={len(planned)}")
complete = complete and expected == selected and all(count == 1 for count in expected.values())
print(f"TOTAL={sum(expected.values())} {dict(outcomes)}")
print("WATCHDOG_R2=PASS" if complete else "WATCHDOG_R2=INCOMPLETE_OR_FAILED")
PY_RESULTS
~~~

Если обнаружится устойчивый сбой или повторный таймаут, возьмите точный `NODE_ID` из частного журнала. Сравните только этот тест на кандидате и родителе в двух отдельных префиксах на той же VM. Соберите исход, длительность и источник первой ошибки. Данные в частных журналах остаются в VM.

~~~bash
: "${NODE_ID:?Укажите полное имя теста из журнала}"
grep -Fxq -- "$NODE_ID" "$work/collected.txt"
mkdir "$work/parent"
git -C "$work/git" archive "$parent" | tar -xf - -C "$work/parent"
run_group "$work/source" REPRO_CANDIDATE 240s "$NODE_ID"
run_group "$work/parent" REPRO_PARENT 240s "$NODE_ID"
~~~

Опубликуйте один обезличенный отчёт `<UTC>_p2-cli-status-watchdog-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA нового и исходного ТЗ, кандидата, родителя и бандла, исходы всех четырёх групп, итог `WATCHDOG_R2`, число собранных, прошедших и пропущенных тестов, время и первую ошибку. При повторном таймауте укажите тест, на котором истёк лимит, если его видно в журнале. Опубликуйте выдержки только из обезличенных данных. Оценку полной приёмки ведите вместе с первым отчётом.
