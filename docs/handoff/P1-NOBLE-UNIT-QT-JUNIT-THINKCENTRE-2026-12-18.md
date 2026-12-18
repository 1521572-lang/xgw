# ThinkCentre · P1 · Сводная приёмка Unit and Qt и проверка полноты JUnit

В принятой Ubuntu 24.04 VM выполните сводную приёмку текущего дерева на штатном `tests/run_unit_ci.sh`. Проверьте, что приёмка отвергает неполные отчёты JUnit с расходящимися счётчиками тестов и пропусков. Поставляемые файлы совпадают с принятым Linux-архивом. Для рабочего шлюза `APPLY=SKIPPED`.

[Отчёт системной приёмки Qt](https://github.com/1521572-lang/xgw/blob/9d2e07993eb779653b74ecf694d0741794ad9041/docs/reports/2026-12-18T2018Z_p1-gui-location-scroll-system.md) · [Кандидат](https://github.com/1521572-lang/xgw/commit/57c9d33864b246ad4b0c079016591d145f3ec2b1)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-unit-qt-junit-2026-12-18-57c9d338` |
| Последний отчёт очереди | `9d2e07993eb779653b74ecf694d0741794ad9041` |
| Кандидат | `57c9d33864b246ad4b0c079016591d145f3ec2b1` |
| Принятый Linux-архив, ревизия | `9d6a1d29e6e2d93901bf8c71b58be108c2368bb4` |
| SHA-256 принятого Linux-архива | `46a74837b79588dbfa90f327b0b689a460b0ea8175cb6966f54d0ef9a5c83781` |
| Родитель и предок бандла | `ab99376930d20c2d60a6b609df66f550c850ae87` |
| Ветка бандла | `refs/heads/codex/noble-unit-qt-junit-20261218` |
| SHA-256 бандла | `e2b1aa7c4a273977f88c9ebfc96b7bf2d322530d2868bc9aadfe972670429fd2` |
| SHA-256 candidate.tar | `5b88c6141ea0bfefc5715b97c8be40ea66f3a57ded78489cb1c6cff5fb18af69` |
| SHA-256 parent.tar | `29fefcc3bfb55b897885c8e88225dfccf92f8384adc7a91eee46734df3b06d51` |
| SHA-256 списка изменённых путей | `ec3ae82ed54516ef0d823f71bc9de1087f1930e8fbdf81dcbfd16c46c7e9bcf7` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `parent.tar` и `sources.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. Зафиксируйте отдельный лог последовательной консоли с начала загрузки. Хосту нужен абсолютный `HOST_PY`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" && "${HOST_PY:?}" = /* && -x "$HOST_PY" ]]
code=57c9d33864b246ad4b0c079016591d145f3ec2b1
accepted=9d6a1d29e6e2d93901bf8c71b58be108c2368bb4
parent=ab99376930d20c2d60a6b609df66f550c850ae87
report=9d2e07993eb779653b74ecf694d0741794ad9041
ref=refs/heads/codex/noble-unit-qt-junit-20261218
card=docs/handoff/P1-NOBLE-UNIT-QT-JUNIT-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-noble-unit-qt-junit.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-noble-unit-qt-junit.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown" "$accepted"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' e2b1aa7c4a273977f88c9ebfc96b7bf2d322530d2868bc9aadfe972670429fd2 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' docs/helpers/acceptance_test_gate.py tests/test_acceptance_gate.py | diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' ec3ae82ed54516ef0d823f71bc9de1087f1930e8fbdf81dcbfd16c46c7e9bcf7 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -C "$repo" diff --exit-code "$accepted" "$code" -- README.md pyproject.toml \
    config.example.toml src packaging vpn_ui third_party
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' \
    5b88c6141ea0bfefc5715b97c8be40ea66f3a57ded78489cb1c6cff5fb18af69 candidate.tar \
    29fefcc3bfb55b897885c8e88225dfccf92f8384adc7a91eee46734df3b06d51 parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-noble-unit-qt-junit.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Целевые проверки и сводная приёмка в VM

Гость запускается без сетевого адаптера. Подготовьте зависимости `tests/requirements-ci.txt`, PyQt6, SQLite, `openssl` и `ss` в одноразовой копии образа до отключения сети. В изолированном госте задайте абсолютные `TEST_PY` и `XGW_INPUT_DIR`. Штатный сценарий создаёт отдельный каталог для каждой группы. Предыдущий полный прогон занял около полутора часов. [Отчёт полной приёмки от 16 декабря](https://github.com/1521572-lang/xgw/blob/a84c2df1e05a1c1340d7499508ab007d135451a7/docs/reports/2026-12-16T1505Z_p1-hotpath-optimizations.md).

Для `BASELINE` ожидаются четыре отказа из-за пропуска расхождений в счётчиках и один проход корректного отчёта. Для `TARGET` нужны 15/15. `UNIT_QT` и `SUMMARY` должны дать код 0. Сверьте семь отдельных JUnit со сводным JUnit и сохраните `coverage.xml` с абсолютными счётчиками строк и ветвей. Укажите причины штатных пропусков. Длительность и количество проверок приведите фактические.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-noble-unit-qt-junit.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
command -v openssl ss
"$TEST_PY" -I -B -c 'import sys, pytest, coverage; from PyQt6 import QtCore, QtSvg, QtTest; assert sys.version_info[:2] == (3, 12)'
install -m 0600 -- "$work/candidate/tests/test_acceptance_gate.py" \
    "$work/parent/tests/test_acceptance_gate.py"
run_contract() (
    phase=$1 checkout=$2
    shift 2
    cd "$checkout"
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 10s 3m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
baseline_rc=0
run_contract BASELINE "$work/parent" \
    tests/test_acceptance_gate.py::test_incomplete_junit_counters_are_rejected \
    tests/test_acceptance_gate.py::test_junit_accepts_matching_totals_and_suite_counters || baseline_rc=$?
target_rc=0
run_contract TARGET "$work/candidate" tests/test_acceptance_gate.py || target_rc=$?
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
expected = {f"test_incomplete_junit_counters_are_rejected[{item}]" for item in
            ("missing-case", "missing-skip", "inconsistent-groups", "inconsistent-total")}
failed = {key.partition("::")[2] for key, row in baseline.items() if row["outcome"] == "failure"}
assert failed == expected, failed
assert Counter(row["outcome"] for row in baseline.values()) == {"failure": 4, "passed": 1}
assert Counter(row["outcome"] for row in target.values()) == {"passed": 15}
print("JUNIT_CONTRACT=PASS")
PY
printf 'BASELINE RC=%s\nTARGET RC=%s\nJUNIT_CONTRACT RC=%s\n' "$baseline_rc" "$target_rc" "$contract_rc"
ci_rc=0
XGW_CI_QT_TIMEOUT=15m timeout -k 30s 150m bash tests/run_unit_ci.sh "$TEST_PY" "$work/unit-qt" \
    2>&1 | tee "$work/UNIT-QT.log" || ci_rc=$?
summary_rc=0
PYTHONPATH=. "$TEST_PY" -B -P -m docs.helpers.release_ci_summary "$work/unit-qt" \
    | tee "$work/UNIT-QT-SUMMARY.json" || summary_rc=$?
printf 'UNIT_QT RC=%s\nSUMMARY RC=%s\n' "$ci_rc" "$summary_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$baseline_rc" -eq 1 && "$target_rc" -eq 0 && "$contract_rc" -eq 0 &&
    "$ci_rc" -eq 0 && "$summary_rc" -eq 0 ]]
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 480 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-noble-unit-qt-junit.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p1-noble-unit-qt-junit.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и контрольные суммы. Для PIN, IMAGE, PACKAGES, BASELINE, TARGET, JUNIT_CONTRACT, UNIT_QT, SUMMARY, SHUTDOWN и APPLY=SKIPPED приведите исход и фактические счётчики. Для UNIT_QT приложите числа успешных проверок, отказов, ошибок и пропусков по каждой из семи групп, покрытие строк и ветвей с числителем и знаменателем и общую длительность. При тайм-ауте сохраните готовые отдельные JUnit, последнюю строку прогресса и первую незавершённую группу. Сведения из логов обезличьте.
