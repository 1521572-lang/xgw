# ThinkCentre · P1 · Сводная приёмка Unit and Qt со сверкой прежних тестов

В принятой Ubuntu 24.04 VM выполните сводную приёмку текущего дерева на штатном `tests/run_unit_ci.sh`. Проверьте, что сводка с предыдущим JUnit отвергает исчезнувшие тесты и новые пропуски ранее выполненных тестов, допускает добавленные проверки и сохраняет штатные пропуски. Поставляемые файлы совпадают с принятым Linux-архивом. Для рабочего шлюза `APPLY=SKIPPED`.

[Отчёт готовности последнего Qt-архива](https://github.com/1521572-lang/xgw/blob/1513b6424678c23bddd56d19c4cbc0ec6947d012/docs/reports/2026-12-19T1248Z_p1-gui-session-desktop-readiness.md) · [Кандидат](https://github.com/1521572-lang/xgw/commit/dfa17b974bcf5385ef2be07eaf055e5df27599fb)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-unit-qt-baseline-2026-12-19-dfa17b97` |
| Последний отчёт очереди | `1513b6424678c23bddd56d19c4cbc0ec6947d012` |
| Кандидат | `dfa17b974bcf5385ef2be07eaf055e5df27599fb` |
| Предыдущая сводная приёмка | `57c9d33864b246ad4b0c079016591d145f3ec2b1` |
| Отчёт предыдущей сводной приёмки | `cf6f71874705bc9ad85dbf1808efaf66c38f8da8` |
| Принятый Linux-архив, ревизия | `a8046707e2c342f6b88f372a8ddee0c4e2516e44` |
| SHA-256 принятого Linux-архива | `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3` |
| Родитель и предок бандла | `538af8d48d58a9b48449e5be1de078eef5b7f663` |
| Ветка бандла | `refs/heads/codex/noble-unit-qt-baseline-20261219` |
| SHA-256 бандла | `40a1bc9be62b3b4c89d8ed6dc48207fe6fdd4e03bcbb42071d4279df953cd349` |
| SHA-256 candidate.tar | `7711605ac6edebe44b9c4d29875283a2a4ce6ab7d649f0b7079357ad5aea7e21` |
| SHA-256 parent.tar | `77ed28241214f6952c8ba07e063572ac9ec5994c5f3b03a834ae60d38dae9899` |
| SHA-256 списка изменённых путей | `513419606393c4b9e0a75446d6a4016e18cb6fef6472054d8d0e1dd8d7ee9e97` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `parent.tar` и `sources.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. Для сверки состава тестов передайте также сохранённый локально `junit.xml` из предыдущего принятого прогона `57c9d338`. Он содержит только результаты тестов, копию и хеш храните локально. Зафиксируйте отдельный лог последовательной консоли с начала загрузки. Хосту нужен абсолютный `HOST_PY`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" && "${HOST_PY:?}" = /* && -x "$HOST_PY" ]]
code=dfa17b974bcf5385ef2be07eaf055e5df27599fb
accepted=a8046707e2c342f6b88f372a8ddee0c4e2516e44
parent=538af8d48d58a9b48449e5be1de078eef5b7f663
report=1513b6424678c23bddd56d19c4cbc0ec6947d012
ref=refs/heads/codex/noble-unit-qt-baseline-20261219
card=docs/handoff/P1-NOBLE-UNIT-QT-BASELINE-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p1-noble-unit-qt-baseline.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
prior_report=cf6f71874705bc9ad85dbf1808efaf66c38f8da8
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-noble-unit-qt-baseline.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown" "$accepted"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
git -C "$repo" merge-base --is-ancestor "$prior_report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 40a1bc9be62b3b4c89d8ed6dc48207fe6fdd4e03bcbb42071d4279df953cd349 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' docs/helpers/release_ci_summary.py tests/test_release_ci_summary.py | diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' 513419606393c4b9e0a75446d6a4016e18cb6fef6472054d8d0e1dd8d7ee9e97 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -C "$repo" diff --exit-code "$accepted" "$code" -- README.md pyproject.toml \
    config.example.toml src packaging vpn_ui third_party
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' \
    7711605ac6edebe44b9c4d29875283a2a4ce6ab7d649f0b7079357ad5aea7e21 candidate.tar \
    77ed28241214f6952c8ba07e063572ac9ec5994c5f3b03a834ae60d38dae9899 parent.tar >"$pin_dir/sources.sha256"
if [[ -n "${XGW_PREVIOUS_JUNIT:-}" ]]; then
    [[ "$XGW_PREVIOUS_JUNIT" = /* && -f "$XGW_PREVIOUS_JUNIT" ]]
    install -m 0400 -- "$XGW_PREVIOUS_JUNIT" "$pin_dir/previous-junit.xml"
    (cd "$pin_dir" && sha256sum -- previous-junit.xml >>sources.sha256)
fi
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-unit-qt-baseline.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Целевые проверки и сводная приёмка в VM

Гость запускается без сетевого адаптера. Подготовьте зависимости `tests/requirements-ci.txt`, PyQt6, SQLite, `openssl` и `ss` в одноразовой копии образа до отключения сети. В изолированном госте задайте абсолютные `TEST_PY` и `XGW_INPUT_DIR`. Штатный сценарий создаёт отдельный каталог для каждой группы. Предыдущий полный прогон занял 1 ч 50 мин. [Отчёт полной приёмки от 18 декабря](https://github.com/1521572-lang/xgw/blob/cf6f71874705bc9ad85dbf1808efaf66c38f8da8/docs/reports/2026-12-18T2234Z_p1-noble-unit-qt-junit.md). Если сохранённый предыдущий JUnit найден, задайте на хосте `XGW_PREVIOUS_JUNIT` до A. Укажите его SHA-256 и подтвердите исходные 5400 успешных и 88 штатных пропусков. При отсутствии файла выполните все доступные фазы и отметьте сравнение с предыдущим JUnit отдельно как `BASELINE_INVENTORY=BLOCKED`.

Для `BASELINE` ожидаются два отказа (`missing`, `new-skip`) и четыре прохода. Для `TARGET` нужны 6/6, для `GATE` — 15/15 прежних контрактов JUnit. `UNIT_QT` и `SUMMARY` должны дать код 0. В сопоставимом окружении после предыдущих 5400 успешных добавилась 51 проверка: 12 Dashboard, 15 контрактов архива, 18 готовности и 6 новых контрактов сводки. Ожидается 5451 успешная проверка, 88 штатных пропусков и DASHBOARD 86/86. При изменении окружения укажите конкретные различия. Сверьте семь отдельных JUnit со сводным, `coverage.xml` и прежний набор тестов. При наличии предыдущего JUnit проверьте отсутствие пропавших тестов и новых пропусков, перечислите добавленные проверки по группам.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-noble-unit-qt-baseline.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
command -v openssl ss
"$TEST_PY" -I -B -c 'import sys, pytest, coverage; from PyQt6 import QtCore, QtSvg, QtTest; assert sys.version_info[:2] == (3, 12)'
install -m 0600 -- "$work/candidate/tests/test_release_ci_summary.py" \
    "$work/parent/tests/test_release_ci_summary.py"
run_contract() (
    phase=$1 checkout=$2
    shift 2
    cd "$checkout"
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 10s 3m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
baseline_rc=0
run_contract BASELINE "$work/parent" tests/test_release_ci_summary.py || baseline_rc=$?
target_rc=0
run_contract TARGET "$work/candidate" tests/test_release_ci_summary.py || target_rc=$?
gate_rc=0
run_contract GATE "$work/candidate" tests/test_acceptance_gate.py || gate_rc=$?
cd "$work/candidate"
contract_rc=0
PYTHONPATH=. "$TEST_PY" -B -P - "$work" <<'PY' || contract_rc=$?
import sys
from collections import Counter
from pathlib import Path

from docs.helpers.acceptance_test_gate import read

work = Path(sys.argv[1])
baseline = read(work / "BASELINE.xml", work / "parent")
target = read(work / "TARGET.xml", work / "candidate")
expected = {f"test_release_summary_enforces_previous_cases[{item}-2]" for item in
            ("missing", "new-skip")}
failed = {key.partition("::")[2] for key, row in baseline.items() if row["outcome"] == "failure"}
assert failed == expected, failed
assert Counter(row["outcome"] for row in baseline.values()) == {"failure": 2, "passed": 4}
assert Counter(row["outcome"] for row in target.values()) == {"passed": 6}
assert Counter(row["outcome"] for row in read(work / "GATE.xml", work / "candidate").values()) == {"passed": 15}
print("JUNIT_CONTRACT=PASS")
PY
printf 'BASELINE RC=%s\nTARGET RC=%s\nGATE RC=%s\nJUNIT_CONTRACT RC=%s\n' "$baseline_rc" "$target_rc" "$gate_rc" "$contract_rc"
ci_rc=0
XGW_CI_QT_TIMEOUT=15m timeout -k 30s 180m bash tests/run_unit_ci.sh "$TEST_PY" "$work/unit-qt" \
    2>&1 | tee "$work/UNIT-QT.log" || ci_rc=$?
summary_rc=0
inventory_rc=0
baseline_args=()
if [[ -f "$XGW_INPUT_DIR/previous-junit.xml" ]]; then
    PYTHONPATH=. "$TEST_PY" -B -P - "$XGW_INPUT_DIR/previous-junit.xml" <<'PY' || inventory_rc=$?
import sys
from pathlib import Path
from docs.helpers.release_ci_summary import outcome_counts
from docs.helpers.acceptance_test_gate import read

cases = read(Path(sys.argv[1]), Path.cwd())
assert outcome_counts(cases) == {"passed": 5400, "failure": 0, "error": 0, "skipped": 88}
print("PREVIOUS_INVENTORY=PASS")
PY
    if [[ "$inventory_rc" -eq 0 ]]; then
        baseline_args=(--baseline "$XGW_INPUT_DIR/previous-junit.xml")
    fi
else
    printf 'BASELINE_INVENTORY=BLOCKED reason=previous_junit_unavailable\n'
    inventory_rc=77
fi
PYTHONPATH=. "$TEST_PY" -B -P -m docs.helpers.release_ci_summary "$work/unit-qt" "${baseline_args[@]}" \
    | tee "$work/UNIT-QT-SUMMARY.json" || summary_rc=$?
if [[ "${#baseline_args[@]}" -ne 0 && "$summary_rc" -eq 0 ]]; then
    printf 'BASELINE_INVENTORY=PASS\n'
fi
printf 'BASELINE_INVENTORY RC=%s\n' "$inventory_rc"
printf 'UNIT_QT RC=%s\nSUMMARY RC=%s\n' "$ci_rc" "$summary_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$baseline_rc" -eq 1 && "$target_rc" -eq 0 && "$gate_rc" -eq 0 && "$contract_rc" -eq 0 &&
    "$ci_rc" -eq 0 && "$summary_rc" -eq 0 && "$inventory_rc" -eq 0 ]]
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 480 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-unit-qt-baseline.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p1-noble-unit-qt-baseline.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и контрольные суммы. Для PIN, IMAGE, PACKAGES, BASELINE, TARGET, GATE, JUNIT_CONTRACT, UNIT_QT, SUMMARY, BASELINE_INVENTORY, SHUTDOWN и APPLY=SKIPPED приведите исход и фактические счётчики. Для UNIT_QT приложите числа успешных проверок, отказов, ошибок и пропусков по каждой из семи групп, покрытие строк и ветвей с числителем и знаменателем и общую длительность. При тайм-ауте сохраните готовые отдельные JUnit, последнюю строку прогресса и первую незавершённую группу. Для BASELINE_INVENTORY укажите SHA-256 сохранённого JUnit, число случаев, отсутствие missing_tests и new_skips и число added_tests. Сведения из логов обезличьте.
