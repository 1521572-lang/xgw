# ThinkCentre · P1 · Решение планировщика ротации в снимке

Flash, проверьте публикацию решения ротации в `selection.rotation_decision` и его вывод в `rotation-snapshot`. Предыдущий отчёт показал два интервала без ошибок и без завершённых замен при `DEGRADED`. Новое поле фиксирует, до какой ветки дошёл текущий шаг watchdog. Значение `request_submitted` означает передачу запроса сборки. Завершение ротации проверяется по прежним признакам. [Отчёт по интервалам](https://github.com/1521572-lang/xgw/blob/081f6705c09c34d2035550eccd8179459ed5966d/docs/reports/2026-12-15T1453Z_p1-rotation-journal-spacing.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-decision-2026-12-15-a0706645` |
| Последний отчёт очереди | `081f6705c09c34d2035550eccd8179459ed5966d` |
| Кандидат диагностики | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Родитель и предок бандла | `d2196c0c75d160aed3022385f84b9c5cf827b928` |
| Ветка бандла | `refs/heads/test/p1-rotation-decision-20261215` |
| SHA-256 бандла | `941658994d31bd65937097ecb298cfb9310ded3a6874619dbd0215e1659c9bf7` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar` и `candidate.tar.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. Для гостя сохраните последовательный журнал с начала запуска.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=a0706645c0f29e7c0f17f08bc9cc94b158a23d6f
parent=d2196c0c75d160aed3022385f84b9c5cf827b928
report=081f6705c09c34d2035550eccd8179459ed5966d
ref=refs/heads/test/p1-rotation-decision-20261215
card=docs/handoff/P1-ROTATION-DECISION-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-rotation-decision.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-rotation-decision.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 941658994d31bd65937097ecb298cfb9310ded3a6874619dbd0215e1659c9bf7 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/install_code_runtime.py src/xgw/apply/rotation.py \
    src/xgw/daemon.py tests/test_daemon.py tests/test_install_code_runtime.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-decision.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Изолированная проверка

Запускайте проверки от обычного пользователя без сетевого адаптера. `TARGET` проверяет три сценария демона. Проверьте ожидание восстановления адреса проб, запрос повторного скана и границу между 59-й и 60-й секундами после ошибки подготовки поколения. Срочный путь `ALL_DEAD` передаёт запрос сборки сразу. В `RUNTIME` ожидаются 30 проверок, включая шесть случаев чтения нового поля. Старый снимок, промежуточный снимок, несвежие данные и произвольная строка дают `rotation.decision=null`. В `JOURNAL` ожидаются 10 проверок. В полных группах `DAEMON` и `ROTATION` укажите фактические числа, коды и причины пропусков.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-rotation-decision.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/src" "$work/home" "$work/runtime" "$work/root"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
bash "$work/src/docs/helpers/noble_vm_baseline.sh"
run_suite() (
    phase=$1
    shift
    cd "$work/src"
    timeout -k 15s 12m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$TEST_PY" -B -P -m pytest -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
run_suite TARGET \
    tests/test_daemon.py::test_started_manual_scan_waits_for_probe_target_and_continues \
    tests/test_daemon.py::test_stale_scans_trigger_rescan_before_rotation \
    tests/test_daemon.py::test_generation_prepare_failure_delays_degraded_rotation_but_not_emergency \
    || printf 'TARGET RC=%s\n' "$?"
run_suite DAEMON tests/test_daemon.py || printf 'DAEMON RC=%s\n' "$?"
run_suite ROTATION tests/test_rotation.py || printf 'ROTATION RC=%s\n' "$?"
run_suite JOURNAL tests/test_rotation_journal.py || printf 'JOURNAL RC=%s\n' "$?"
run_suite RUNTIME tests/test_install_code_runtime.py || printf 'RUNTIME RC=%s\n' "$?"
~~~

## C. Завершение гостя и отчёт

После сохранения логов отправьте в гостевой консоли один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-rotation-decision.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-rotation-decision.md` с SHA ТЗ, кандидата, родителя и бандла. Укажите итоги `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `DAEMON`, `ROTATION`, `JOURNAL`, `RUNTIME`, `SHUTDOWN`. Укажите опубликованные коды решения, результат для старого и промежуточного снимка, а также поведение при ожидании, повторном скане и передаче запроса сборки. Прогон выполняется в VM. Для рабочего окна действует прежняя карточка допуска.
