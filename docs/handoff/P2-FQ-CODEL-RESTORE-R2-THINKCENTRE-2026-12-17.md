# ThinkCentre · P2 · Восстановление таймеров fq_codel

На `1542f0d9` реальный tc уменьшил `target`, `interval` и `ce_threshold` ещё на 1 мкс при
повторном применении выгруженных значений. В новом кандидате для каждого значения из JSON
восстанавливается целый такт CoDel, затем вычисляется минимальный аргумент tc,
который попадает в тот же такт. Сверка восстановленного снимка остаётся точной.
В изолированном госте выполните по два отката для округляемых и точных значений.
Рабочий WAN опрашивается только на чтение.
[Первый прогон](https://github.com/1521572-lang/xgw/blob/172f0ab8f8801b7eca5ffd88bfe3549d09dc0ecc/docs/reports/2026-12-17T0220Z_p2-fq-codel-restore.md) ·
[Запись таймеров в Linux 6.8](https://github.com/torvalds/linux/blob/v6.8/net/sched/sch_fq_codel.c) ·
[Такт и выгрузка в Linux 7.0](https://github.com/torvalds/linux/blob/v7.0/include/net/codel.h).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-fq-codel-restore-r2-2026-12-17-f3202db4` |
| Предыдущий отчёт очереди | `172f0ab8f8801b7eca5ffd88bfe3549d09dc0ecc` |
| Кандидат | `f3202db44c46518fe3a55be937873470c70420e8` |
| Родитель и предок бандла | `9fba1bdb76707f4a333acc9c5408c972602b5abf` |
| Ветка бандла | `refs/heads/codex/fq-codel-restore-ticks-20261217` |
| SHA-256 бандла | `70dd78cea211c71b84f0f7ba5e0fe2cd37d0358fcb082f51390cd64403eb54db` |
| SHA-256 candidate.tar | `710267877c5ad4698a5f173b9d370ef9740660382fc6e93925976ff32f57d9ca` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки
и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Запустите копию VM без сетевого адаптера.
Ведите последовательный журнал с загрузки. Передайте гостю `candidate.tar` и `sources.sha256` на отдельном диске только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=f3202db44c46518fe3a55be937873470c70420e8
parent=9fba1bdb76707f4a333acc9c5408c972602b5abf
report=172f0ab8f8801b7eca5ffd88bfe3549d09dc0ecc
ref=refs/heads/codex/fq-codel-restore-ticks-20261217
card=docs/handoff/P2-FQ-CODEL-RESTORE-R2-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-fq-codel-restore-r2.bundle
pin_dir=$(mktemp -d /tmp/xgw-fq-codel-restore-r2-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 70dd78cea211c71b84f0f7ba5e0fe2cd37d0358fcb082f51390cd64403eb54db "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/fq_codel_restore.py tests/test_fq_codel_restore.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 710267877c5ad4698a5f173b9d370ef9740660382fc6e93925976ff32f57d9ca candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-fq-codel-restore-r2.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Контракты в Ubuntu 24.04 VM

Задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest и `XGW_INPUT_DIR` на
точку монтирования диска со входами. Начните от обычного пользователя на копии без адаптера.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-fq-codel-restore.XXXXXXXX)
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
run TARGET 5m tests/test_fq_codel_restore.py
run REGRESSION 5m tests/test_m4a_cake_bench.py tests/test_m4a_cake_compare.py tests/test_wan_sqm_snapshot.py
~~~

Ожидаются `TARGET` 21/21 и `REGRESSION` 21/21. Проверьте наблюдавшиеся три округления,
значения на точной границе такта, нулевой CE threshold, недостижимый снимок и верхнюю
границу аргумента. Сверка после восстановления по-прежнему отклоняет отличие в 1 мкс.
Проверьте также прежние отказы для сложной очереди и фильтров.

## C. Изолированное восстановление

Используйте ту же одноразовую VM с одним интерфейсом `lo`. Права нужны для создания
и удаления veth и смены очереди в отдельном пространстве имён гостя.
При недоступности инструмента или прав укажите фазу `NATIVE=BLOCKED`.
Если замена на CAKE недоступна, зафиксируйте отдельный статус `CAKE_SWITCH=BLOCKED`
и проверьте восстановление после `pfifo`.

~~~bash
set +e
(
    set -euo pipefail
    systemd-detect-virt --vm --quiet
    interfaces=(/sys/class/net/*)
    [[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
    lab=xgw-fq-codel-${BASHPID}
    sudo -n /usr/sbin/ip netns add "$lab"
    trap 'sudo -n /usr/sbin/ip netns del "$lab"' EXIT
    sudo -n /usr/sbin/ip -n "$lab" link add wan0 type veth peer name peer0
    sudo -n /usr/sbin/ip -n "$lab" link set peer0 up
    sudo -n /usr/sbin/ip -n "$lab" link set wan0 up
    lab_tc() {
        sudo -n /usr/sbin/ip netns exec "$lab" /usr/sbin/tc "$@"
    }
    for profile in ROUNDED EXACT; do
        case_dir="$work/$profile"
        mkdir -- "$case_dir"
        if [[ "$profile" == ROUNDED ]]; then
            timing=(target 7ms interval 110ms ce_threshold 2ms)
            selector=(ce_threshold_selector 0x1/0x3)
        else
            timing=(target 128us interval 12800us ce_threshold 0us)
            selector=()
        fi
        lab_tc qdisc replace dev wan0 root handle 1a: fq_codel \
            limit 2048 flows 512 quantum 1000 memory_limit 4194304 drop_batch 32 noecn \
            "${timing[@]}" "${selector[@]}"
        lab_tc -j -d qdisc show dev wan0 >"$case_dir/before.json"
        lab_tc -j filter show dev wan0 root >"$case_dir/before-filters.json"
        "$TEST_PY" -B -P -m docs.helpers.fq_codel_restore --interface wan0 \
            --filters "$case_dir/before-filters.json" "$case_dir/before.json" >"$case_dir/PLAN.json"
        "$TEST_PY" -I -B - "$case_dir/before.json" "$profile" <<'PYTHON'
import json
from pathlib import Path
import sys

options = json.loads(Path(sys.argv[1]).read_text())[0]["options"]
wanted = (6999, 109999, 1999) if sys.argv[2] == "ROUNDED" else (128, 12800, 0)
observed = tuple(options[key] for key in ("target", "interval", "ce_threshold"))
assert observed == wanted, (sys.argv[2], observed, wanted)
PYTHON

        for cycle in 1 2; do
            if lab_tc qdisc replace dev wan0 root handle 2a: cake bandwidth 10mbit; then
                printf 'CAKE_SWITCH=PASS CASE=%s CYCLE=%s\n' "$profile" "$cycle"
            else
                printf 'CAKE_SWITCH=BLOCKED CASE=%s CYCLE=%s\n' "$profile" "$cycle"
                lab_tc qdisc replace dev wan0 root handle 2a: pfifo limit 32
            fi
            lab_tc -j -d qdisc show dev wan0 >"$case_dir/switched-$cycle.json"
            bad_rc=0
            "$TEST_PY" -B -P -m docs.helpers.fq_codel_restore --interface wan0 \
                --filters "$case_dir/before-filters.json" --restored "$case_dir/switched-$cycle.json" \
                "$case_dir/before.json" >"$case_dir/CHANGED-$cycle.json" || bad_rc=$?
            test "$bad_rc" -eq 1
            "$TEST_PY" -I -B - "$case_dir/PLAN.json" "$lab" <<'PYTHON'
import json
from pathlib import Path
import subprocess
import sys

plan = json.loads(Path(sys.argv[1]).read_text())
argv = plan["restore_argv"]
assert plan["status"] == "planned" and plan["mode"] == "explicit"
assert argv[:9] == ["tc", "qdisc", "replace", "dev", "wan0", "root", "handle", "1a:", "fq_codel"]
subprocess.run(
    ["sudo", "-n", "/usr/sbin/ip", "netns", "exec", sys.argv[2], "/usr/sbin/tc", *argv[1:]],
    check=True,
    timeout=15,
)
PYTHON
            lab_tc -j -d qdisc show dev wan0 >"$case_dir/after-$cycle.json"
            lab_tc -j filter show dev wan0 root >"$case_dir/after-filters-$cycle.json"
            "$TEST_PY" -B -P -m docs.helpers.fq_codel_restore --interface wan0 \
                --filters "$case_dir/after-filters-$cycle.json" --restored "$case_dir/after-$cycle.json" \
                "$case_dir/before.json" | tee "$case_dir/RESTORE-$cycle.json"
        done
        printf 'NATIVE_%s=PASS\n' "$profile"
    done
    sudo -n /usr/sbin/ip netns del "$lab"
    trap - EXIT
    test ! -e "/run/netns/$lab"
    printf 'NATIVE=PASS\n'
)
native_rc=$?
set -e
printf 'NATIVE RC=%s\n' "$native_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

## D. Снимок параметров WAN на ThinkCentre

На хосте сверяйте `candidate.tar` из раздела A. Используйте `XGW_WAN_INTERFACE` с
явно настроенным WAN, когда он известен. При пустом значении берите интерфейс IPv4-маршрута
по умолчанию. Сохраните снимок очередей и фильтров в приватный каталог, проверьте
возможность подготовить восстановление. В отчёт переносите только результат
`planned` и режим `explicit` или `kernel_default`, либо статус `blocked` с причиной.
Режим ядра требует проверки реального восстановления на отдельной установке перед
полевым применением. Команда из плана в этом разделе остаётся в приватном файле.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 ]]
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$pin_dir/host-src"
tar -xf "$pin_dir/candidate.tar" -C "$pin_dir/host-src"
(
    cd "$pin_dir/host-src"
    export PYTHONPATH=.:src
    wan=${XGW_WAN_INTERFACE:-}
    if [[ -z "$wan" ]]; then
        wan=$(/usr/bin/python3 -B -P -c 'from xgw.net.lan import default_route_interface; print(default_route_interface())')
    fi
    [[ -n "$wan" && "$wan" != lo ]]
    tc -j -d qdisc show dev "$wan" >"$pin_dir/WAN-QDISC.json"
    tc -j filter show dev "$wan" root >"$pin_dir/WAN-FILTERS.json"
    default_qdisc=$(sysctl -n net.core.default_qdisc || true)
    rc=0
    /usr/bin/python3 -B -P -m docs.helpers.fq_codel_restore --interface="$wan" \
        --default-qdisc="$default_qdisc" --filters "$pin_dir/WAN-FILTERS.json" \
        "$pin_dir/WAN-QDISC.json" >"$pin_dir/WAN-PLAN.json" || rc=$?
    printf 'WAN_PLAN RC=%s\n' "$rc"
)
~~~

## E. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-fq-codel-restore-r2.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-fq-codel-restore-r2.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Укажите версии
Ubuntu, ядра, iproute2 и результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`,
`CAKE_SWITCH`, `NATIVE_ROUNDED`, `NATIVE_EXACT`, `NATIVE`, `WAN_PLAN`, `SHUTDOWN` и `APPLY=SKIPPED`.
Оставьте локально логи и JUnit, имя рабочего интерфейса, вывод `tc` и массив аргументов.
