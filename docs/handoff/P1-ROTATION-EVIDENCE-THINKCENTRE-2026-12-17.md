# ThinkCentre · P1 · Подтверждение причины остановки ротации

На рабочем шлюзе остаются `DEGRADED`, два отвечающих участника из пяти и пригодные запасы. В свежем завершённом снимке предыдущее ТЗ получило `decision=null`. Рабочая ревизия `1914cda3` выпущена до публикации `selection.rotation_decision`. Сопоставьте новый приватный снимок с журналом того же запуска демона за предшествующие 30 минут. Уточните, наблюдается ли сейчас отказ `xray_restart_required`, видели ли замену и какие секции Xray упомянуты. На шлюзе выполняются только чтения. [Сверка рабочего шлюза](https://github.com/1521572-lang/xgw/blob/e1ea91da84a80c9bd64f7ff87b130aa6a213c7de/docs/reports/2026-12-17T0805Z_p1-release-unit-provenance.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-evidence-2026-12-17-cd5ac857` |
| Предыдущий отчёт очереди | `e1ea91da84a80c9bd64f7ff87b130aa6a213c7de` |
| Кандидат | `cd5ac85732dfa5f6e2189aee9c92f13b7ae9a82d` |
| Родитель и предок бандла | `551132693635dc20e402fda5dd0d30259307e1a6` |
| Ветка бандла | `refs/heads/codex/rotation-evidence-20261217` |
| SHA-256 бандла | `90b5b08ac64a77e540f963305949debed320d47e451bee86fc2f24c64a3e86b9` |
| SHA-256 candidate.tar | `96a707718ff416dc6484911da5dbd33b9b1e96a6e98b0bbfdc7d08c3a2c852bd` |
| SHA-256 списка изменённых путей | `35086eaf1869af1462895611c6e333fb77869e725e5c069cdd12650b0335a506` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=cd5ac85732dfa5f6e2189aee9c92f13b7ae9a82d
parent=551132693635dc20e402fda5dd0d30259307e1a6
report=e1ea91da84a80c9bd64f7ff87b130aa6a213c7de
ref=refs/heads/codex/rotation-evidence-20261217
card=docs/handoff/P1-ROTATION-EVIDENCE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-rotation-evidence.bundle
pin_dir=$(mktemp -d /tmp/xgw-rotation-evidence-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 90b5b08ac64a77e540f963305949debed320d47e451bee86fc2f24c64a3e86b9 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 35086eaf1869af1462895611c6e333fb77869e725e5c069cdd12650b0335a506 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 96a707718ff416dc6484911da5dbd33b9b1e96a6e98b0bbfdc7d08c3a2c852bd candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-evidence.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `docs/helpers/install_code_runtime.py` и `tests/test_install_code_runtime.py`.

## B. Модульные проверки

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest и `XGW_INPUT_DIR` на каталог с диска входов. Выполните блок обычным пользователем. Ожидается 5/5 в TARGET. В REGRESSION укажите все исходы, включая штатные пропуски.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-rotation-evidence.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_tests TARGET tests/test_install_code_runtime.py -k rotation_evidence
run_tests REGRESSION tests/test_install_code_runtime.py tests/test_rotation_journal.py \
    tests/test_install_code_readiness.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

TARGET подтверждает различение опубликованного решения, отсутствующего поля, неизвестного значения, незавершённого шага и устаревшего снимка. Границы интервала и идентификатор запуска проверяются независимо. Причина из журнала сохраняется как свидетельство наблюдаемого события.

## C. Чтение снимка и журнала ThinkCentre

На хосте используйте `pin_dir` из A. Снимок и исходный журнал храните в закрытом временном каталоге. Сверьте идентификатор и время запуска до и после чтений. При смене запуска повторите чтения с новым снимком. `rotation-evidence` сам отбирает предшествующие снимку 30 минут из более широкой выборки и выводит только агрегаты.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 ]]
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
host_work=$(mktemp -d /var/tmp/xgw-rotation-evidence-host.XXXXXXXX)
printf 'WORK=%s\n' "$host_work"
mkdir -p -m 700 -- "$host_work/candidate" "$host_work/state/run/xgw"
tar -xf "$pin_dir/candidate.tar" -C "$host_work/candidate"
unit_stamp() {
    LC_ALL=C systemctl show xgw.service -p InvocationID -p MainPID -p ExecMainStartTimestamp
}
meta=$(unit_stamp)
invocation=$(sed -n 's/^InvocationID=//p' <<<"$meta")
started=$(sed -n 's/^ExecMainStartTimestamp=//p' <<<"$meta")
pid=$(sed -n 's/^MainPID=//p' <<<"$meta")
[[ "$invocation" =~ ^[0-9a-f]{32}$ && "$invocation" != 00000000000000000000000000000000 ]]
[[ "$pid" =~ ^[1-9][0-9]*$ && -n "$started" ]]
cp -- /run/xgw/status.json "$host_work/state/run/xgw/status.json"
started_unix=$(LC_ALL=C date --date="$started" +%s)
/usr/bin/python3 -I -B - "$host_work/state/run/xgw/status.json" "$started_unix" <<'PY'
import json
import sys
from pathlib import Path

snapshot = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert snapshot["updated"] >= int(sys.argv[2]), "snapshot predates xgw invocation"
PY
since=$(( $(date +%s) - 35 * 60 ))
query=(journalctl -q -b -u xgw.service --no-pager -o json "--since=@$since"
       "_SYSTEMD_INVOCATION_ID=$invocation")
journal_rc=0
"${query[@]}" >"$host_work/journal.jsonl" 2>"$host_work/JOURNAL.err" || journal_rc=$?
if [[ "$journal_rc" -ne 0 || ! -s "$host_work/journal.jsonl" ]]; then
    root_rc=0
    sudo -n "${query[@]}" >"$host_work/journal-root.jsonl" 2>"$host_work/JOURNAL-ROOT.err" \
        || root_rc=$?
    printf 'JOURNAL_ROOT RC=%s\n' "$root_rc"
    if [[ "$root_rc" -eq 0 ]]; then
        mv -- "$host_work/journal-root.jsonl" "$host_work/journal.jsonl"
        journal_rc=0
    fi
fi
printf 'JOURNAL RC=%s\n' "$journal_rc"
test "$(unit_stamp)" = "$meta"
snapshot_rc=0
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$host_work/candidate:$host_work/candidate/src" /usr/bin/python3 -B -P \
    -m docs.helpers.install_code_runtime rotation-evidence --root "$host_work/state" \
    --invocation "$invocation" <"$host_work/journal.jsonl" >"$host_work/EVIDENCE.json" || snapshot_rc=$?
test "$(unit_stamp)" = "$meta"
printf 'HOST_EVIDENCE RC=%s APPLY=SKIPPED\n' "$snapshot_rc"
~~~

В итог добавьте `decision_status` и `decision`, агрегаты участников, число записей окна, количество `xray_restart_required`, возраст последнего такого события, число завершённых замен и разрешённые названия секций из сводки. При пустом или недоступном журнале укажите источник ограничения. При устаревшем снимке помощник оставляет журнал без привязки и возвращает `snapshot_not_fresh`. Событие из журнала показывает наблюдаемый отказ в этом окне, решение демона берётся из снимка. Применение изменений и перезапуски остаются за отдельным согласованным окном.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-rotation-evidence.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-rotation-evidence.md` при любом исходе. Укажите SHA ТЗ, кандидата и родителя, SHA-256 бандла и `candidate.tar`. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `HOST_EVIDENCE`, `SHUTDOWN` и `APPLY=SKIPPED`. Для незавершённых фаз укажите первую причину.
