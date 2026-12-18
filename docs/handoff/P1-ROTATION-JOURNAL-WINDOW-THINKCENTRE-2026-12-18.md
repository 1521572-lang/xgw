# ThinkCentre · P1 · Журнал ротации при длительном DEGRADED

Последний снимок рабочего шлюза показал `DEGRADED`, отвечают два участника из пяти. В рабочей базе `1914cda3` поле решения ротации отсутствует, а предыдущая 30-минутная выборка не показала ни смены участников, ни `xray_restart_required`. Прочтите один свежий снимок и журнал того же запуска демона. Сопоставьте 30 минут и до 24 часов, чтобы проверить, что наблюдалось во время длительной недоступности. На шлюзе выполняются только чтения.

[Последняя проверка готовности шлюза](https://github.com/1521572-lang/xgw/blob/b2e320a1b0d0d091ede67652adcdbcd2bd793cf7/docs/reports/2026-12-17T2359Z_p1-release-panel-window-readiness.md) · [Предыдущая получасовая выборка](https://github.com/1521572-lang/xgw/blob/8cea98768e66f30c991f3b8db7ba3633055da1d4/docs/reports/2026-12-17T0830Z_p1-rotation-evidence.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-journal-window-2026-12-18-b1cf2105` |
| Предыдущий отчёт очереди | `b2e320a1b0d0d091ede67652adcdbcd2bd793cf7` |
| Кандидат | `b1cf21058cec6677ef8537086efd3cb98fbdf039` |
| Родитель и предок бандла | `82a8295be719e0bb3405b74bd58a3bd8952df47d` |
| Ветка бандла | `refs/heads/codex/rotation-window-evidence-20261218` |
| SHA-256 бандла | `9fcc2bf49c747343b19e3ce7ec9f5dc4a8b0816f4d513e5a282744813fc28527` |
| SHA-256 candidate.tar | `eb6eac865bbf8d03b256dc677c219b125cf87517c5ea6715532e29eca11c80a9` |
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
code=b1cf21058cec6677ef8537086efd3cb98fbdf039
parent=82a8295be719e0bb3405b74bd58a3bd8952df47d
report=b2e320a1b0d0d091ede67652adcdbcd2bd793cf7
ref=refs/heads/codex/rotation-window-evidence-20261218
card=docs/handoff/P1-ROTATION-JOURNAL-WINDOW-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-rotation-journal-window.bundle
pin_dir=$(mktemp -d /tmp/xgw-rotation-journal-window-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 9fcc2bf49c747343b19e3ce7ec9f5dc4a8b0816f4d513e5a282744813fc28527 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 35086eaf1869af1462895611c6e333fb77869e725e5c069cdd12650b0335a506 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' eb6eac865bbf8d03b256dc677c219b125cf87517c5ea6715532e29eca11c80a9 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-journal-window.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `docs/helpers/install_code_runtime.py` и `tests/test_install_code_runtime.py`.

## B. Модульные проверки

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest и `XGW_INPUT_DIR` на каталог с диска входов. Выполните блок обычным пользователем. Ожидаются TARGET 10/10 и REGRESSION 77/77. Укажите все фактические исходы.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-rotation-journal-window.XXXXXXXX)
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

TARGET проверяет признаки решения в снимке, границы длинного окна, отсечение записей до запуска демона, совпадение `InvocationID`, устаревший снимок и отказ при недопустимой длительности.

## C. Чтение снимка и журнала ThinkCentre

На хосте используйте `pin_dir` из A. Снимок и исходный журнал храните в закрытом временном каталоге. Сверьте идентификатор и время запуска до и после чтений. При смене запуска повторите чтения с новым снимком. С обеими сводками используйте один снимок и файл журнала. Помощник ограничит каждое окно временем запуска службы и выведет агрегаты.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 ]]
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
host_work=$(mktemp -d /var/tmp/xgw-rotation-journal-window-host.XXXXXXXX)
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
for seconds in 1800 86400; do
    snapshot_rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH="$host_work/candidate:$host_work/candidate/src" /usr/bin/python3 -B -P \
        -m docs.helpers.install_code_runtime rotation-evidence --root "$host_work/state" \
        --invocation "$invocation" --invocation-start-unix "$started_unix" \
        --window-seconds "$seconds" <"$host_work/journal.jsonl" \
        >"$host_work/EVIDENCE-$seconds.json" || snapshot_rc=$?
    printf 'HOST_EVIDENCE_%s RC=%s\n' "$seconds" "$snapshot_rc"
done
test "$(unit_stamp)" = "$meta"
printf 'APPLY=SKIPPED\n'
~~~

В итог включите `decision_status`, состояние и возраст снимка, агрегаты участников и возраст старейшего зафиксированного отказа. Для каждого окна укажите запрошенную и фактическую длительность, отсечение до начала запуска, число строк, возраст самой ранней и самой поздней записи, счётчики попыток и завершённых замен, причины подготовки поколения и возраст последнего события `xray_restart_required`. Пустая или короткая выборка ограничивает выводы. При наличии признаков обрезанного журнала укажите это отдельно. Причины берите из наблюдаемых событий, решение демона — из снимка. При `snapshot_not_fresh` выполните чтение со свежим снимком. Публикуйте агрегаты, без сырых строк и идентификаторов запуска.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-rotation-journal-window.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-rotation-journal-window.md` при любом исходе. Укажите SHA ТЗ, кандидата и родителя, SHA-256 бандла и `candidate.tar`. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `HOST_EVIDENCE_1800`, `HOST_EVIDENCE_86400`, `SHUTDOWN` и `APPLY=SKIPPED`. Для незавершённых фаз укажите первую причину.
