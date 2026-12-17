# ThinkCentre · P2 · Возврат fq_codel по таймеру после остановки процесса

На `a4af1749` два отката к очереди, назначаемой ядром, прошли на изолированном
PCI-адаптере. Проверьте возврат после остановки процесса, который включил CAKE.
Таймер запускается в гостевой VM до смены очереди. Исполнитель сверяет закрытый
снимок той же загрузки и интерфейса, настройку ядра и корень `cake` с handle
`2a:`, затем удаляет только очередь с этим handle и типом. Успех требует сверки
`fq_codel` с исходным снимком. На рабочем шлюзе таймер и изменение очереди вне задачи.
[Отчёт по очереди ядра](https://github.com/1521572-lang/xgw/blob/045b808fda601f6b9af4587ba248410570e4dce7/docs/reports/2026-12-17T0310Z_p2-fq-codel-kernel-default.md) ·
[Таймеры systemd-run](https://man7.org/linux/man-pages/man1/systemd-run.1.html) ·
[Проверки handle и типа в ядре](https://codebrowser.dev/linux/linux/net/sched/sch_api.c.html#1502).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-fq-codel-rollback-guard-2026-12-17-e219cd2c` |
| Предыдущий отчёт очереди | `045b808fda601f6b9af4587ba248410570e4dce7` |
| Кандидат | `e219cd2c0c8e918711afc807788746ed8ba25795` |
| Родитель и предок бандла | `36094d8c7a58df53f9dee061e3973da21c4d1a9e` |
| Ветка бандла | `refs/heads/codex/fq-codel-rollback-guard-20261217` |
| SHA-256 бандла | `a5de3d9ffd9f7bc6d4fc787dc927c6421e049a23e1b1935e881bc6891e213585` |
| SHA-256 candidate.tar | `31fb16dbeee423d3650da3f6fa319436f98c1649f99c6cac098780917efbaca8` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки
и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Запустите копию VM с изолированным адаптером из раздела C.
Ведите последовательный журнал с загрузки. Передайте гостю `candidate.tar` и `sources.sha256` на отдельном диске только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=e219cd2c0c8e918711afc807788746ed8ba25795
parent=36094d8c7a58df53f9dee061e3973da21c4d1a9e
report=045b808fda601f6b9af4587ba248410570e4dce7
ref=refs/heads/codex/fq-codel-rollback-guard-20261217
card=docs/handoff/P2-FQ-CODEL-ROLLBACK-GUARD-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-fq-codel-rollback-guard.bundle
pin_dir=$(mktemp -d /tmp/xgw-fq-codel-rollback-guard-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a5de3d9ffd9f7bc6d4fc787dc927c6421e049a23e1b1935e881bc6891e213585 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/fq_codel_default_capture.py docs/helpers/fq_codel_guarded_rollback.py tests/test_fq_codel_guarded_rollback.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 31fb16dbeee423d3650da3f6fa319436f98c1649f99c6cac098780917efbaca8 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-fq-codel-rollback-guard.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Контракты в Ubuntu 24.04 VM

Задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest и `XGW_INPUT_DIR` на
точку монтирования диска со входами. Начните от обычного пользователя на одноразовой копии VM.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
work=$(mktemp -d /var/tmp/xgw-fq-codel-rollback-guard.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
packages_rc=0
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log" || packages_rc=$?
printf 'PACKAGES RC=%s\n' "$packages_rc"

export PYTHONPATH=.:src:tests
run() {
    local phase=$1 duration=$2 rc=0
    shift 2
    timeout -k 5s "$duration" "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run TARGET 5m tests/test_fq_codel_guarded_rollback.py
run REGRESSION 5m tests/test_fq_codel_default_capture.py tests/test_fq_codel_restore.py \
    tests/test_m4a_cake_bench.py tests/test_m4a_cake_compare.py tests/test_wan_sqm_snapshot.py
~~~

Ожидаются `TARGET` 10/10 и `REGRESSION` 53/53. Проверьте повторный вызов после восстановления,
неподходящий handle или тип очереди, чужую идентичность устройства, появление фильтров,
смену настройки ядра и отказ при открытом доступе к снимку.

## C. Потеря управляющего процесса в изолированном госте

При запуске QEMU укажите один e1000 на отдельном hubport без другого порта и без
`user`, `tap`, `bridge` или другого внешнего backend. Используйте тот же режим,
который прошёл предыдущую приёмку. Аргументы запуска адаптера приведены ниже.

~~~bash
isolated_nic=(
    -netdev hubport,id=xgwsqm,hubid=9
    -device e1000,netdev=xgwsqm,mac=52:54:00:58:47:01
)
~~~

В госте используйте `work` и `TEST_PY` из раздела B. Если гостю не предоставлен подходящий
адаптер или нет нужных прав, укажите `NATIVE=BLOCKED`, сохранив результаты независимых тестов.

~~~bash
set +e
(
    set -euo pipefail
    systemd-detect-virt --vm --quiet
    interfaces=(/sys/class/net/*)
    [[ "${#interfaces[@]}" -eq 2 && -d /sys/class/net/lo ]]
    lab=
    for item in "${interfaces[@]}"; do
        if [[ $(cat "$item/address") == 52:54:00:58:47:01 && -e "$item/device" ]]; then
            lab=${item##*/}
        fi
    done
    [[ -n "$lab" && "$lab" != lo ]]
    [[ -z "$(ip -4 route show default)" && -z "$(ip -6 route show default)" ]]
    sudo -n /usr/sbin/sysctl -w net.core.default_qdisc=fq_codel
    sudo -n /usr/sbin/ip link set dev "$lab" up
    [[ -z "$(ip -4 route show default)" && -z "$(ip -6 route show default)" ]]
    sudo -n /usr/sbin/tc qdisc replace dev "$lab" root handle 1b: pfifo limit 32
    sudo -n /usr/sbin/tc qdisc del dev "$lab" root
    "$TEST_PY" -B -P -m docs.helpers.fq_codel_default_capture \
        --interface="$lab" >"$work/NATIVE-BEFORE.json"

    root_dir=$(sudo -n /usr/bin/mktemp -d /run/xgw-sqm-rollback.XXXXXXXX)
    sudo -n /usr/bin/install -m 0600 "$XGW_INPUT_DIR/candidate.tar" "$root_dir/candidate.tar"
    sudo -n /usr/bin/install -m 0600 "$work/NATIVE-BEFORE.json" "$root_dir/baseline.json"
    test "$(sudo -n /usr/bin/sha256sum "$root_dir/candidate.tar" | cut -d' ' -f1)" = \
        31fb16dbeee423d3650da3f6fa319436f98c1649f99c6cac098780917efbaca8
    sudo -n /usr/bin/tar -xf "$root_dir/candidate.tar" -C "$root_dir"

    unit=xgw-sqm-rollback-${BASHPID}
    (
        sudo -n /usr/bin/systemd-run --unit="$unit" --on-active=15s \
            --timer-property=AccuracySec=1s --service-type=oneshot \
            --property=RemainAfterExit=yes --property=TimeoutStartSec=30s \
            --setenv=PATH=/usr/sbin:/usr/bin:/sbin:/bin \
            --setenv=PYTHONPATH="$root_dir:$root_dir/src" \
            /usr/bin/python3 -B -P -m docs.helpers.fq_codel_guarded_rollback \
            --interface="$lab" "$root_dir/baseline.json"
        systemctl is-active --quiet "$unit.timer"
        sudo -n /usr/sbin/tc qdisc replace dev "$lab" root handle 2a: cake bandwidth 10mbit
        /usr/sbin/tc -j -d qdisc show dev "$lab" >"$work/SWITCHED.json"
        printf 'armed\n' >"$work/ARMED"
        exec sleep 180
    ) &
    controller=$!
    for ((attempt=0; attempt<12; attempt++)); do
        if [[ -f "$work/ARMED" ]]; then break; fi
        kill -0 "$controller"
        sleep 1
    done
    test -f "$work/ARMED"
    systemctl is-active --quiet "$unit.timer"
    kill -KILL "$controller"
    wait "$controller" 2>/dev/null || true
    "$TEST_PY" -I -B - "$work/SWITCHED.json" <<'PYTHON'
import json
from pathlib import Path
import sys

queue, = json.loads(Path(sys.argv[1]).read_text())
assert queue["root"] is True and queue["kind"] == "cake" and queue["handle"] == "2a:"
PYTHON
    for ((attempt=0; attempt<35; attempt++)); do
        if systemctl is-active --quiet "$unit.service"; then break; fi
        if systemctl is-failed --quiet "$unit.service"; then break; fi
        sleep 1
    done
    sudo -n /usr/bin/journalctl --no-pager -o cat -u "$unit.service" >"$work/TIMER.log"
    test "$(systemctl show --property=Result --value "$unit.service")" = success
    systemctl is-active --quiet "$unit.service"
    grep -Fx '{"status": "restored"}' "$work/TIMER.log"
    "$TEST_PY" -B -P -m docs.helpers.fq_codel_default_capture --interface="$lab" \
        --against "$work/NATIVE-BEFORE.json" | tee "$work/TIMER-RESTORED.json"
    sudo -n /usr/bin/systemctl stop "$unit.timer" "$unit.service"
    printf 'TIMER=PASS\n'

    rollback() {
        sudo -n /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin \
            PYTHONPATH="$root_dir:$root_dir/src" /usr/bin/python3 -B -P -m \
            docs.helpers.fq_codel_guarded_rollback --interface="$lab" "$root_dir/baseline.json"
    }
    rollback | tee "$work/IDEMPOTENT.json" | grep -Fx '{"status": "already_restored"}'
    sudo -n /usr/sbin/tc qdisc replace dev "$lab" root handle 3a: cake bandwidth 10mbit
    foreign_rc=0
    rollback >"$work/FOREIGN.json" || foreign_rc=$?
    test "$foreign_rc" -eq 1
    grep -Fx '{"status": "blocked", "reason": "unexpected_root"}' "$work/FOREIGN.json"
    /usr/sbin/tc -j -d qdisc show dev "$lab" >"$work/FOREIGN-QDISC.json"
    "$TEST_PY" -I -B - "$work/FOREIGN-QDISC.json" <<'PYTHON'
import json
from pathlib import Path
import sys

queue, = json.loads(Path(sys.argv[1]).read_text())
assert queue["root"] is True and queue["kind"] == "cake" and queue["handle"] == "3a:"
PYTHON
    sudo -n /usr/sbin/tc qdisc del dev "$lab" root handle 3a: cake
    "$TEST_PY" -B -P -m docs.helpers.fq_codel_default_capture --interface="$lab" \
        --against "$work/NATIVE-BEFORE.json" | tee "$work/FINAL-RESTORED.json"
    printf 'FOREIGN=PASS NATIVE=PASS\n'
)
native_rc=$?
set -e
printf 'NATIVE RC=%s\n' "$native_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Для `TIMER=PASS` нужны отказ управляющего процесса, CAKE с handle `2a:` до срабатывания
таймера, успешный системный юнит и точное совпадение исходной fq_codel после возврата.
Для `FOREIGN=PASS` нужны код 1 и неизменная очередь `3a:`.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-fq-codel-rollback-guard.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-fq-codel-rollback-guard.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Укажите версии
Ubuntu, ядра, iproute2, systemd и QEMU и результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`,
`REGRESSION`, `TIMER`, повторного вызова, `FOREIGN`, `NATIVE`, `SHUTDOWN` и `APPLY=SKIPPED`.
Логи, идентификаторы интерфейса, исходные параметры очереди и JUnit сохраните локально.
