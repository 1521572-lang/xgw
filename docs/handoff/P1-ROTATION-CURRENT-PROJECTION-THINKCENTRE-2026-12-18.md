# ThinkCentre · P1 · Текущая проекция ротации после отказов подготовки Xray

За сутки на рабочем ThinkCentre зарегистрирован 91 отказ подготовки с причиной `xray_restart_required` и ни одной завершённой замены. В этих записях секции Xray не распознаны. Сопоставьте свежий снимок, журнал и расчёт плана на текущих файлах. По текущему расчёту проверьте, остались ли секции, требующие перезапуска, после моделируемого согласования. На шлюзе выполняются только чтения. `APPLY=SKIPPED`.

[Суточное чтение журнала](https://github.com/1521572-lang/xgw/blob/765fe09a72d1c4c5ded5fb46ec3da3ee80c45015/docs/reports/2026-12-18T0017Z_p1-rotation-journal-window.md) · [Принятый помощник расчёта плана](https://github.com/1521572-lang/xgw/blob/68a687e484b3c45e9cfcbb4bd99644ab6ad38d66/docs/helpers/xray_restart_sections.py).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-current-projection-2026-12-18-74cbe49e` |
| Предыдущий отчёт очереди | `765fe09a72d1c4c5ded5fb46ec3da3ee80c45015` |
| Кандидат | `74cbe49e2ad00bef0b942ad722c3d2e882e7b4a0` |
| Родитель и предок бандла | `e8ceeae072fc277a5cafdd842ef08e41ae30aff0` |
| Ветка бандла | `refs/heads/codex/rotation-current-projection-evidence-20261218` |
| SHA-256 бандла | `06a172a98ab4d7b74daa49d70ebc7cecd76ae0eca8434183a3031b6423dc52af` |
| SHA-256 candidate.tar | `a8c5659fdbe6e94a785cff74fbef1a5ca55bbd5d4925f19d580cc77869c06080` |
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
code=74cbe49e2ad00bef0b942ad722c3d2e882e7b4a0
parent=e8ceeae072fc277a5cafdd842ef08e41ae30aff0
report=765fe09a72d1c4c5ded5fb46ec3da3ee80c45015
ref=refs/heads/codex/rotation-current-projection-evidence-20261218
card=docs/handoff/P1-ROTATION-CURRENT-PROJECTION-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-rotation-current-projection.bundle
pin_dir=$(mktemp -d /tmp/xgw-rotation-current-projection-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 06a172a98ab4d7b74daa49d70ebc7cecd76ae0eca8434183a3031b6423dc52af "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 35086eaf1869af1462895611c6e333fb77869e725e5c069cdd12650b0335a506 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' a8c5659fdbe6e94a785cff74fbef1a5ca55bbd5d4925f19d580cc77869c06080 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-current-projection.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `docs/helpers/install_code_runtime.py` и `tests/test_install_code_runtime.py`.

## B. Модульные проверки

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest и `XGW_INPUT_DIR` на каталог с диска входов. Выполните блок обычным пользователем. Ожидаются TARGET 14/14 и REGRESSION 81/81. В фазе PROJECTION укажите фактические исходы контрактов расчёта.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-rotation-current-projection.XXXXXXXX)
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
run_tests PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

TARGET проверяет оба окна журнала и признаки решения. Добавлены проверки текущего плана, сохранения исторических счётчиков при недоступном расчёте и пропуска расчёта при устаревшем снимке.

## C. Чтение снимка и журнала ThinkCentre

На хосте используйте `pin_dir` из A. Снимок и исходный журнал храните в закрытом временном каталоге. Сверьте идентификатор и время запуска до и после чтений. При смене запуска повторите чтения с новым снимком. С обеими сводками используйте один снимок и журнал. В суточном чтении запросите также расчёт текущего плана через `--projection-root /`. При недоступности чтения конфигурации используйте ранее разрешённый режим `sudo -n` для этой команды. Если точная команда требует дополнительного доступа, сохраните доступные результаты с причиной блокировки.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 ]]
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
host_work=$(mktemp -d /var/tmp/xgw-rotation-current-projection-host.XXXXXXXX)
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
range=$(/usr/bin/python3 -I -B - "$host_work/state/run/xgw/status.json" "$started_unix" <<'PY'
import json
import math
import sys
from pathlib import Path

snapshot = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
started = int(sys.argv[2])
updated = snapshot["updated"]
assert type(updated) in (int, float) and math.isfinite(updated) and updated >= started
print(max(started, math.floor(updated) - 86400), math.ceil(updated))
PY
)
read -r since until <<<"$range"
query=(journalctl -q -b -u xgw.service --no-pager -o json "--since=@$since"
       "--until=@$until" "_SYSTEMD_INVOCATION_ID=$invocation")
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
host_env=(/usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8
          "PYTHONPATH=$host_work/candidate:$host_work/candidate/src" /usr/bin/python3 -B -P)
for seconds in 1800 86400; do
    command=("${host_env[@]}" -m docs.helpers.install_code_runtime rotation-evidence
             --root "$host_work/state" --invocation "$invocation"
             --invocation-start-unix "$started_unix" --window-seconds "$seconds")
    if [[ "$seconds" -eq 86400 ]]; then
        command+=(--projection-root /)
    fi
    snapshot_rc=0
    "${command[@]}" <"$host_work/journal.jsonl" >"$host_work/EVIDENCE-$seconds.json" || snapshot_rc=$?
    printf 'HOST_EVIDENCE_%s RC=%s\n' "$seconds" "$snapshot_rc"
done
projection_reason=$(/usr/bin/python3 -B -I - "$host_work/EVIDENCE-86400.json" <<'PY'
import json
import sys
from pathlib import Path

evidence = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print(evidence.get("current_projection", {}).get("reason", ""))
PY
) || projection_reason=EVIDENCE_UNAVAILABLE
case "$projection_reason" in
    XRAY_CONFIG_UNREADABLE|SINGBOX_CONFIG_UNREADABLE|XRAY_PROJECTION_UNAVAILABLE)
        root_rc=0
        sudo -n "${command[@]}" <"$host_work/journal.jsonl" \
            >"$host_work/EVIDENCE-86400-root.json" || root_rc=$?
        printf 'HOST_EVIDENCE_86400_ROOT RC=%s\n' "$root_rc"
        ;;
esac
test "$(unit_stamp)" = "$meta"
printf 'APPLY=SKIPPED\n'
~~~

В отчёт внесите `current_projection.state`, причины и секции из `plan.reconcile`, секции автоматического плана до и после моделируемого согласования, число замен через API и признак непересечения портов. При `INPUTS_CHANGED` повторите чтение со свежим снимком. Для двух окон запишите число строк, отказы `xray_restart_required`, распознанные секции и завершённые замены. Если старое сообщение не содержит секций, сохраните `unclassified_records`. Поле `decision_status` берите из снимка. Сырые конфигурации, журнал и идентификаторы запуска хранятся локально.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-rotation-current-projection.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-rotation-current-projection.md` при любом исходе. Укажите SHA ТЗ, кандидата и родителя, SHA-256 бандла и `candidate.tar`. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `PROJECTION`, `CURRENT_PROJECTION`, `HOST_EVIDENCE_1800`, `HOST_EVIDENCE_86400`, `SHUTDOWN` и `APPLY=SKIPPED`. Для незавершённых фаз укажите первую причину.
