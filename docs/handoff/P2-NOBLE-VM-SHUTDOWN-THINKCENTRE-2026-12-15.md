# ThinkCentre · P2 · Проверка завершения Noble VM

Flash, проверьте штатное завершение одноразовой Ubuntu 24.04 VM и проверку журнала на хосте. В последних двух отчётах после строки `reboot: Power down` и принудительного выключения были зарегистрированы ошибки записи на гостевой диск. Новый помощник отдельно считает ошибки до и после этой строки. Для успешного результата требуются завершение QEMU с кодом 0, чистая проверка временного qcow2, маркер выключения и отсутствие ошибок диска. [Отчёт о повторном стенде](https://github.com/1521572-lang/xgw/blob/a224e52b72a1fdda6459c06d7e738fa151c7709d/docs/reports/2026-12-15T0434Z_p2-gui-package-checks.md) · [Последний отчёт готовности](https://github.com/1521572-lang/xgw/blob/cc70596004c9bccdc1d493c55c364e4100d9c110/docs/reports/2026-12-15T0446Z_p1-gui-live-window-19211a67-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-noble-vm-shutdown-2026-12-15-5644b552` |
| Последний отчёт очереди | `cc70596004c9bccdc1d493c55c364e4100d9c110` |
| Кандидат | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Родитель и предок бандла | `a07758a404071a127232a168ffadcaf18db1caa1` |
| Ветка бандла | `refs/heads/test/p2-noble-vm-shutdown-20261215` |
| SHA-256 бандла | `885243a4af325345198714ba89312f8bc7b6047faf02d42ad5561e973404582e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки, абсолютный `XGW_ACCEPTED_VM_IMAGE` и абсолютный `TEST_PY` с pytest на хосте. Гостю нужны только принятый образ и два новых производных диска. Помощник и тесты запускаются на ThinkCentre обычным пользователем.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
code=5644b5528aecd11b822af64de93e36363aadd1c9
parent=a07758a404071a127232a168ffadcaf18db1caa1
report=cc70596004c9bccdc1d493c55c364e4100d9c110
ref=refs/heads/test/p2-noble-vm-shutdown-20261215
card=docs/handoff/P2-NOBLE-VM-SHUTDOWN-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p2-noble-vm-shutdown.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-noble-shutdown.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 885243a4af325345198714ba89312f8bc7b6047faf02d42ad5561e973404582e "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/noble_vm_shutdown.py tests/test_noble_vm_shutdown.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
mkdir -m 700 -- "$work/source"
git -C "$repo" archive "$code" | tar -xf - -C "$work/source"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$work/accepted-image.sha256"
sha256sum --strict -c "$work/accepted-image.sha256"
for pass in 1 2; do
    qemu-img create -f qcow2 -F qcow2 -b "$image" "$work/shutdown-$pass.qcow2"
done
printf 'IMAGE=PASS WORK=%s\n' "$work"
~~~

## B. Контракт и контроль отказа

Ожидаются четыре теста. Отдельно пропустите через CLI короткий контрольный лог с ошибкой записи после маркера выключения. Даже при нулевых кодах QEMU и проверки qcow2 ожидаются код 1 и одна ошибка после маркера.

~~~bash
(
    cd "$work/source"
    timeout -k 5s 120s env PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/CONTRACTS.xml" \
        tests/test_noble_vm_shutdown.py
) 2>&1 | tee "$work/CONTRACTS.log"
printf '%s\n' '[  155.036022] reboot: Power down' \
    '[  155.036577] I/O error, dev vda, sector 3334128 op 0x1:(WRITE)' >"$work/control.log"
evidence=( "$TEST_PY" -B -P "$work/source/docs/helpers/noble_vm_shutdown.py" )
rc=0
"${evidence[@]}" --serial-log "$work/control.log" --qemu-exit 0 --image-check-exit 0 \
    | tee "$work/CONTROL.json" || rc=$?
test "$rc" -eq 1
"$TEST_PY" -B -P - "$work/CONTROL.json" <<'PY'
import json
import sys
from pathlib import Path

result = json.loads(Path(sys.argv[1]).read_text())
assert result["state"] == "FAIL"
assert result["reasons"] == ["GUEST_DISK_IO_ERROR"]
assert result["disk_io_errors_before_power_down"] == 0
assert result["disk_io_errors_after_power_down"] == 1
print("CONTROL=PASS")
PY
~~~

## C. Два самостоятельных завершения гостя

Для каждого `pass` запустите привычным способом отдельный экземпляр Ubuntu 24.04 без сетевого адаптера. В качестве диска используйте только `$work/shutdown-$pass.qcow2`. Запишите полный вывод последовательной консоли с начала запуска в новый файл `$work/serial-$pass.log`. Сохраните PID дочернего QEMU в `QEMU_PID` и дождитесь процесса тем же Bash, который его запустил. Если используемый способ запуска скрывает код QEMU, отметьте `BLOCKED` для этой фазы.

В гостевой консоли подтвердите `systemd-detect-virt --vm` и наличие только `lo`, затем выполните один штатный запрос `sudo -n systemctl poweroff`. При штатном завершении не отправляйте второй запрос. Если QEMU не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до любых действий по очистке одноразовой VM. Остановленный вручную проход укажите как `BLOCKED` или `FAIL` с фактической причиной, без отметки `PASS`.

После завершения процесса для каждого номера выполните блок. Проверку qcow2 запускайте на остановленном производном диске без исправления. Для двух успешных проходов ожидаются разные `boot_id`, код 0 QEMU, код 0 `qemu-img check`, маркер выключения и ноль ошибок до и после него. Запишите версии `qemu-system-x86_64`, `qemu-img` и ядра гостя.

~~~bash
[[ "${pass:?}" =~ ^[12]$ && "${QEMU_PID:?}" =~ ^[1-9][0-9]*$ ]]
qemu_rc=0
wait "$QEMU_PID" || qemu_rc=$?
test "$qemu_rc" -ne 127
image_rc=0
qemu-img check -f qcow2 "$work/shutdown-$pass.qcow2" \
    2>&1 | tee "$work/IMAGE-CHECK-$pass.log" || image_rc=$?
"${evidence[@]}" --serial-log "$work/serial-$pass.log" \
    --qemu-exit "$qemu_rc" --image-check-exit "$image_rc" \
    | tee "$work/SHUTDOWN-$pass.json" || printf 'SHUTDOWN-%s RC=%s\n' "$pass" "$?"
sha256sum --strict -c "$work/accepted-image.sha256"
~~~

## D. Отчёт

Опубликуйте `docs/reports/<UTC>_p2-noble-vm-shutdown.md`. Укажите SHA ТЗ, кандидата, родителя и бандла, SHA-256 принятого qcow2 до и после двух выключений, версии среды и итоги `PIN`, `IMAGE`, `CONTRACTS`, `CONTROL`, `SHUTDOWN-1` и `SHUTDOWN-2`. Для каждого прохода зафиксируйте код QEMU, код проверки qcow2 и число ошибок до и после маркера. Если сохранился исходный журнал одного из предыдущих проходов, дополнительно прогоните его через помощник с фактическими кодами или укажите, какие данные отсутствуют. Полные журналы сохраните локально. Рабочий шлюз вне проверки.
