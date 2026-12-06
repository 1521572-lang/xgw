# ThinkCentre · P2 · опрос старых версий Xray

Базовый замер подтвердил четыре процесса API при поздней пробе с прежним CLI Xray. Оба чтения состояния нужны, поскольку во время E2E выход может смениться. Кандидат запоминает отказ флага `-json` для конкретного файла Xray и сохраняет свежее чтение состояния. ThinkCentre сравнивает два SHA на одной фикстуре. Прогон выполняется без sudo, служб шлюза и внешнего трафика. [Базовый замер](https://github.com/1521572-lang/xgw/blob/fa7bc131aa1846c2b52fa0497018239960042805/docs/reports/2026-12-06T1758Z_p2-xray-poll-baseline.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-xray-poll-legacy-cli-2026-12-06-469beb62 |
| Кандидат | 469beb6282ccee24f41e36d168ea3f4cff930b1a |
| Родитель | 9b17500453da44fc4a6fb00f97eb941ee9556734 |
| Базовый замер | d63d05a1323dca2fa4818f8f42e223794465ce41 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/xray-poll-legacy-cli-20261206 |
| SHA-256 бандла | ca444f51b27a111a1dab502becaee8e97deec951afc328f5a15bb732cdb8b3ea |

[Бандл](artifacts/xgw-xray-poll-legacy-cli.bundle)

## Закрепление и запуск

Из полного клона задайте `TASK_SHA` коммитом публикации этой карточки и `TEST_PY` абсолютным путём к Python 3.12 с pytest. При проблеме с закреплением зафиксируйте `PIN=FAIL` или `PIN=BLOCKED`, а остальные фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-xray-legacy.XXXXXXXX)
task=docs/handoff/P2-XRAY-POLL-LEGACY-CLI-THINKCENTRE-2026-12-06.md
artifact=docs/handoff/artifacts/xgw-xray-poll-legacy-cli.bundle
candidate=469beb6282ccee24f41e36d168ea3f4cff930b1a
parent=9b17500453da44fc4a6fb00f97eb941ee9556734
baseline=d63d05a1323dca2fa4818f8f42e223794465ce41
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/xray-poll-legacy-cli-20261206
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags https://github.com/1521572-lang/xgw.git \
    refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
test "$(git -C "$repo" log -1 --format=%H "$TASK_SHA" -- "$task")" = "$TASK_SHA"
git -C "$repo" show "$TASK_SHA:$artifact" > "$work/code.bundle"
printf '%s  %s\n' ca444f51b27a111a1dab502becaee8e97deec951afc328f5a15bb732cdb8b3ea \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
git -C "$work/repo" merge-base --is-ancestor "$baseline" "$candidate"
mkdir "$work/baseline" "$work/candidate"
git -C "$work/repo" archive "$baseline" | tar -xf - -C "$work/baseline"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/candidate"
cmp "$work/baseline/tests/test_xray_poll_baseline.py" "$work/candidate/tests/test_xray_poll_baseline.py"

run_phase() {
    local tree=$1 name=$2 budget=$3 rc=0
    shift 3
    local phase="$work/$name"
    mkdir -p "$phase/home" "$phase/tmp"
    (cd "$work/$tree" && env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$phase/home" \
        TMPDIR="$phase/tmp" XGW_ROOT="$phase/root" PYTHONPATH="$work/$tree/src:$work/$tree/tests" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 3s "$budget" "$TEST_PY" -B -m pytest \
        -o addopts= -p no:cacheprovider -q -rs --tb=short --basetemp "$phase/pt" \
        --junitxml "$phase/junit.xml" "$@") > "$phase/output.log" 2>&1 || rc=$?
    cat "$phase/output.log"
    printf '%s\n' "$rc" > "$phase/exit"
    printf '%s_EXIT=%s\n' "$name" "$rc"
}

for index in 1 2 3; do
    run_phase baseline "BASELINE_$index" 90s -s tests/test_xray_poll_baseline.py
    run_phase candidate "CANDIDATE_$index" 90s -s tests/test_xray_poll_baseline.py
done
run_phase candidate COMPAT 90s tests/test_runtime.py -k 'balancer_state or parse_balancer_info'
run_phase candidate REGRESSION 180s tests/test_metrics.py \
    tests/test_daemon.py::test_e2e_failures_lead_to_all_dead \
    tests/test_daemon.py::test_xray_down_waits_for_systemd_restart \
    tests/test_daemon.py::test_xray_down_restarts_then_rolls_back_once \
    tests/test_daemon.py::test_late_probe_under_load_is_not_a_failure \
    tests/test_daemon.py::test_late_probe_without_traffic_still_counts

"$TEST_PY" -I - "$work" <<'PY'
import json
import sys
from pathlib import Path

work = Path(sys.argv[1])
cases = {"healthy", "metrics_down", "core_down", "late_json", "late_legacy", "rerouted"}

def read_records(name):
    directory = work / name
    assert directory.joinpath("exit").read_text().strip() == "0", name
    prefix = '{"api_processes":'
    rows = [json.JSONDecoder().raw_decode(line[line.index(prefix):])[0]
            for line in directory.joinpath("output.log").read_text().splitlines() if prefix in line]
    assert len(rows) == len(cases) and {row["case"] for row in rows} == cases, name
    return {row["case"]: row for row in rows}

reference = read_records("BASELINE_1")
assert reference["late_legacy"]["api_processes"] == 4
expected = reference.copy()
expected["late_legacy"] = {
    **reference["late_legacy"],
    "api_processes": 3,
    "sequence": ["metrics", "bi_json", "bi_text", "e2e", "bi_text", "metrics"],
}
for index in range(1, 4):
    assert read_records(f"BASELINE_{index}") == reference, f"BASELINE_{index}"
    assert read_records(f"CANDIDATE_{index}") == expected, f"CANDIDATE_{index}"
print("COMPARE=PASS")
PY
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Подтверждены коммит ТЗ, SHA-256 бандла, кандидат, родитель, предок базового замера и одинаковая фикстура. |
| `COMPARE` | Три пары прогонов совпадают. В `late_legacy` четыре запуска API сокращаются до трёх, остаются оба текстовых чтения и оба HTTP-снимка. В остальных пяти сценариях число запросов и процессов, порядок событий и вердикты совпадают с базой. |
| `COMPAT` | Для прежнего CLI текущее состояние читается заново при каждом обращении. Замена бинарника возвращает JSON-опрос. Ошибка соединения передаётся вызывающему коду, а следующее чтение по-прежнему пробует JSON. |
| `REGRESSION` | Проходят контракты формата и адреса метрик и пять сценариев watchdog из команды. Укажите причины пропусков. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_p2-xray-poll-legacy-cli.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и базового замера, SHA-256 бандла, ОС, версию Python, исходы фаз, счётчики и первую обезличенную ошибку. Приложите таблицу шести сценариев на двух SHA. JUnit и рабочие логи сохраните на ThinkCentre в закрытом каталоге.
