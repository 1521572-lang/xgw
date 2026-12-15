# ThinkCentre · P1 · Пауза между неудачными ротациями на базе ThinkCentre

Flash, проверьте перенос принятой паузы между попытками ротации на установленную на ThinkCentre ревизию `1914cda3`. В последнем отчёте за полчаса зарегистрировано 447 отказов подготовки с причиной `xray_restart_required` и ни одной завершённой замены. Кандидат откладывает следующую попытку в состоянии `DEGRADED` на 60 секунд после отказа подготовки поколения. Срочная ротация при `ALL_DEAD` проходит сразу. Согласование статических секций Xray для устранения причины отказа относится к отдельному рабочему окну. [Последние события](https://github.com/1521572-lang/xgw/blob/40138b614cf4fa07232841854a3ea55e1e6f23ed/docs/reports/2026-12-15T0654Z_p1-gui-rotation-recent.md) · [Рабочее окно Xray](https://github.com/1521572-lang/xgw/blob/06428b903672588a6265b7024370d2b29691e0d8/docs/handoff/P1-XRAY-RECONCILE-LIVE-WINDOW-THINKCENTRE-2026-12-14.md#d-отдельное-согласованное-окно).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-prepare-budget-1914cda3-2026-12-15-47750829` |
| Последний отчёт очереди | `40138b614cf4fa07232841854a3ea55e1e6f23ed` |
| Кандидат | `4775082936e0e4815e6f82318628003c50982b35` |
| Рабочая базовая ревизия, родитель и предок бандла | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Ранее принятая правка | `70dc62fbe9c6b9268b9a2faa12275a455dbd0f6d` |
| Ветка бандла | `refs/heads/codex/rotation-prepare-budget-1914cda3-20261215` |
| SHA-256 бандла | `0c0c948b7c08c5f8817310f62051aa53d47b25d83983cdf1ef6c43b0e95cd50e` |
| Принятый стенд временного префикса | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Источник проверки пакетов Noble | `f75e21a0cd8167e9fdd45537c4d70a2297877bef` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте перечисленные в `sources.sha256` файлы локальным диском в одноразовую Ubuntu 24.04 VM. Для гостя сохраните последовательный журнал с начала запуска.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=4775082936e0e4815e6f82318628003c50982b35
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
accepted=70dc62fbe9c6b9268b9a2faa12275a455dbd0f6d
runner=eed9659bdb4696fcdf3129c544b067d8dd6eaa14
packages=f75e21a0cd8167e9fdd45537c4d70a2297877bef
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
report=40138b614cf4fa07232841854a3ea55e1e6f23ed
ref=refs/heads/codex/rotation-prepare-budget-1914cda3-20261215
card=docs/handoff/P1-ROTATION-PREPARE-BUDGET-1914CDA3-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-rotation-prepare-budget-1914cda3.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-rotation-budget.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$baseline" "$accepted" "$runner" "$packages" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = 5b6bf7f731ca88ad67bba08575a1a38b7e683fcf
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 0c0c948b7c08c5f8817310f62051aa53d47b25d83983cdf1ef6c43b0e95cd50e "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$baseline"
expected=$(printf '%s\n' src/xgw/daemon.py tests/test_daemon.py)
test "$(git -C "$repo" diff --name-only "$baseline" "$code")" = "$expected"
actual_patch=$(git -C "$repo" diff "$baseline" "$code" -- src/xgw/daemon.py | git patch-id --stable)
accepted_patch=$(git -C "$repo" diff "$accepted^" "$accepted" -- src/xgw/daemon.py | git patch-id --stable)
test -n "$actual_patch"
test "${actual_patch%% *}" = "${accepted_patch%% *}"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/baseline.tar" "$baseline"
git -C "$repo" archive -o "$pin_dir/runner.tar" "$runner" -- \
    docs/helpers/gui_dashboard_prefix.py docs/helpers/install_code_readiness.py \
    docs/helpers/proton_code_rehearsal.py
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
git -C "$repo" show "$packages:docs/helpers/noble_vm_baseline.sh" >"$pin_dir/noble_vm_baseline.sh"
(cd "$pin_dir" && sha256sum candidate.tar baseline.tar runner.tar noble_vm_baseline.sh >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-budget.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. VM: преждевременный повтор и срочная ротация

Запускайте проверки от обычного пользователя без сетевого адаптера. На базовом коде с тестом кандидата ожидается преждевременная передача новой заявки на 59-й секунде. На кандидате заявка `DEGRADED` ждёт до 60-й секунды, заявка `ALL_DEAD` в той же паузе передаётся сразу. Проверьте прежний конфиг после отказа подготовки и регрессии демона и поколений sing-box.

В принятом прогоне полный DAEMON занял около 16 минут. Если на весь запуск VM установлен общий тайм-аут, задайте запас на оба прогона, подготовку префикса и штатное выключение. Успешный повтор использовал общий лимит 2400 с. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/899162249310184884def79e8e9210f389bd63d9/docs/reports/2026-12-15T0738Z_p1-rotation-prepare-budget-1914cda3.md).

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-rotation-budget.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate baseline runner; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/root"
bash "$XGW_INPUT_DIR/noble_vm_baseline.sh"
run_suite() (
    phase=$1 checkout=$2
    shift 2
    cd "$checkout"
    timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$TEST_PY" -B -P -m pytest -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
cp -- "$work/candidate/tests/test_daemon.py" "$work/baseline/tests/test_daemon.py"
target=tests/test_daemon.py::test_generation_prepare_failure_delays_degraded_rotation_but_not_emergency
rc=0
run_suite BASELINE "$work/baseline" "$target" || rc=$?
if [[ "$rc" -eq 1 ]] && grep -Fq 'assert orders == []' "$work/BASELINE.log"; then
    printf 'BASELINE=PASS\n'
else
    printf 'BASELINE=FAIL RC=%s\n' "$rc"
fi
run_suite TARGET "$work/candidate" "$target" || printf 'TARGET RC=%s\n' "$?"
run_suite DAEMON "$work/candidate" tests/test_daemon.py || printf 'DAEMON RC=%s\n' "$?"
run_suite GENERATIONS "$work/candidate" tests/test_singbox_generations.py || printf 'GENERATIONS RC=%s\n' "$?"
~~~

## C. Дельта установленного кода, возврат и чтение хоста

В госте сравните манифесты, установите оба варианта в новый временный префикс и верните прежние байты и режимы. Требуется ровно одно изменение, в `opt/xgw/lib/xgw/daemon.py`.

~~~bash
cd "$work/runner"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" PYTHONPATH="$work/runner" \
    "$TEST_PY" -B -P - "$work" <<'PY' | tee "$work/PREFIX.log"
import os
import sys
from pathlib import Path

from docs.helpers import install_code_readiness as readiness
from docs.helpers.gui_dashboard_prefix import stage
from docs.helpers.proton_code_rehearsal import CODE_PATHS, fingerprint

work = Path(sys.argv[1])
baseline = work / "baseline"
candidate = work / "candidate"
old, new = readiness.manifest(baseline), readiness.manifest(candidate)
changed = {path for path in old.keys() | new.keys() if old.get(path) != new.get(path)}
assert len(old) == len(new) == 631 and changed == {Path("opt/xgw/lib/xgw/daemon.py")}
prefix = work / "isolated-prefix"
prefix.mkdir(mode=0o700)
env = {**os.environ, "XGW_ROOT": str(prefix)}
stage(baseline, prefix, env)
original = fingerprint(prefix, CODE_PATHS)
try:
    stage(candidate, prefix, env)
    print("PREFIX=PASS DELTA=1", flush=True)
finally:
    stage(baseline, prefix, env)
    assert fingerprint(prefix, CODE_PATHS) == original
    print("RESTORE=PASS", flush=True)
PY
~~~

На ThinkCentre выполните сверку установленного кода чтением, без остановки служб. Если доступ ограничен, зафиксируйте состояние `BLOCKED`. Ожидается `BASELINE`, 631 совпавший файл базы и одно изменение у кандидата.

~~~bash
host=$(mktemp -d /var/tmp/xgw-rotation-budget-host.XXXXXXXX)
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
for tree in candidate baseline runner; do
    mkdir -m 700 -- "$host/$tree"
    tar -xf "$pin_dir/$tree.tar" -C "$host/$tree"
done
host_rc=0
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH="$host/runner" \
    /usr/bin/python3 -B -P -m docs.helpers.install_code_readiness \
    "$host/baseline" "$host/candidate" --root / >"$host/HOST-MANIFEST.json" || host_rc=$?
printf 'HOST_MANIFEST RC=%s\nAPPLY=SKIPPED\n' "$host_rc"
~~~

## D. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Выполните блок на хосте после завершения гостя с фактическим кодом QEMU и его последовательным журналом.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-rotation-budget.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-rotation-prepare-budget-1914cda3.md` с SHA ТЗ, кандидата, родителя и бандла, итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `DAEMON`, `GENERATIONS`, `PREFIX`, `RESTORE`, `HOST_MANIFEST`, `APPLY` и `SHUTDOWN`. Укажите наблюдения на 59-й и 60-й секундах, срочный сценарий, дельту префикса и точный возврат. Рабочий шлюз участвует только чтением манифеста. Приватные файлы и пути сохраните локально.
