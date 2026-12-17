# ThinkCentre · P2 · Возврат очереди fq_codel, назначенной ядром

На `f3202db4` четыре отката очереди с явным handle прошли на veth в госте.
На рабочем WAN ранее обнаружен handle `0:` при `net.core.default_qdisc=fq_codel`.
Проверьте этот режим на одном изолированном эмулируемом PCI-адаптере. Помощник читает
настройку ядра, тип и параметры очереди, наличие фильтров и идентификатор устройства
до и после цикла. На ThinkCentre разрешён снимок на чтение.
[Повторный отчёт по явной очереди](https://github.com/1521572-lang/xgw/blob/3295fd8710c258cff75ef03e48d844b8cbba29fc/docs/reports/2026-12-17T0245Z_p2-fq-codel-restore-r2.md) ·
[Изолированный виртуальный hub QEMU](https://qemu-project.gitlab.io/qemu/system/invocation.html) ·
[Документация ядра default_qdisc](https://docs.kernel.org/admin-guide/sysctl/net.html#default-qdisc).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-fq-codel-kernel-default-2026-12-17-a4af1749` |
| Предыдущий отчёт очереди | `3295fd8710c258cff75ef03e48d844b8cbba29fc` |
| Кандидат | `a4af1749a392c89c3444213579de9e7bc3faf9a3` |
| Родитель и предок бандла | `d633cba63bac5e35990d8fb86e8ecea7d56c40ad` |
| Ветка бандла | `refs/heads/codex/fq-codel-kernel-default-20261217` |
| SHA-256 бандла | `81b49285e8c56fc563434a6a6ab606a588ea0ff04ab31a7c45170f0e3687fa54` |
| SHA-256 candidate.tar | `1eb99226ba269a5b2df39dbe28bf5d612e38a082b4020f6362c4a10f82ada3c8` |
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
code=a4af1749a392c89c3444213579de9e7bc3faf9a3
parent=d633cba63bac5e35990d8fb86e8ecea7d56c40ad
report=3295fd8710c258cff75ef03e48d844b8cbba29fc
ref=refs/heads/codex/fq-codel-kernel-default-20261217
card=docs/handoff/P2-FQ-CODEL-KERNEL-DEFAULT-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-fq-codel-kernel-default.bundle
pin_dir=$(mktemp -d /tmp/xgw-fq-codel-kernel-default-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 81b49285e8c56fc563434a6a6ab606a588ea0ff04ab31a7c45170f0e3687fa54 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/fq_codel_default_capture.py tests/test_fq_codel_default_capture.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 1eb99226ba269a5b2df39dbe28bf5d612e38a082b4020f6362c4a10f82ada3c8 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-fq-codel-kernel-default.qcow2"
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
work=$(mktemp -d /var/tmp/xgw-fq-codel-kernel-default.XXXXXXXX)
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
run TARGET 5m tests/test_fq_codel_default_capture.py
run REGRESSION 5m tests/test_fq_codel_restore.py tests/test_m4a_cake_bench.py \
    tests/test_m4a_cake_compare.py tests/test_wan_sqm_snapshot.py
~~~

Ожидаются `TARGET` 11/11 и `REGRESSION` 42/42. Проверьте смену интерфейса, опции,
корень с явным handle, фильтры, другой `default_qdisc` и снимок с другой машины.
Для повторов предыдущего ТЗ с veth создавайте исходные профили на отдельных veth
или удаляйте прежнюю корневую очередь между профилями.

## C. Возврат очереди ядра на изолированном адаптере

Для запуска QEMU используйте одноразовую копию и последовательный журнал.
Подключите один эмулируемый e1000 к отдельному hubport без другого порта и без
`user`, `tap`, `bridge` или другого внешнего backend. На уже запущенном госте без
этого адаптера выполните раздел B и отметьте `NATIVE_KERNEL_DEFAULT=BLOCKED`.
Дополнительные аргументы при запуске копии выглядят так.

~~~bash
isolated_nic=(
    -netdev hubport,id=xgwsqm,hubid=9
    -device e1000,netdev=xgwsqm,mac=52:54:00:58:47:01
)
~~~

Подставьте массив в команду запуска QEMU вместо ранее выбранного сетевого режима.
Внутри этого гостя используйте тот же каталог `work` из раздела B.
Права в этом блоке нужны для подготовки и смены очереди внутри одноразовой VM.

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
    /usr/sbin/tc -j -d qdisc show dev "$lab" >"$work/NATIVE-QDISC.json"
    /usr/sbin/tc -j filter show dev "$lab" root >"$work/NATIVE-FILTERS.json"
    "$TEST_PY" -B -P -m docs.helpers.fq_codel_restore --interface="$lab" \
        --filters "$work/NATIVE-FILTERS.json" --default-qdisc=fq_codel "$work/NATIVE-QDISC.json" \
        >"$work/NATIVE-PLAN.json"
    for cycle in 1 2; do
        sudo -n /usr/sbin/tc qdisc replace dev "$lab" root handle 2a: cake bandwidth 10mbit
        /usr/sbin/tc -j -d qdisc show dev "$lab" >"$work/SWITCHED-$cycle.json"
        bad_rc=0
        "$TEST_PY" -B -P -m docs.helpers.fq_codel_default_capture --interface="$lab" \
            --against "$work/NATIVE-BEFORE.json" >"$work/NATIVE-CHANGED-$cycle.json" || bad_rc=$?
        test "$bad_rc" -eq 1
        "$TEST_PY" -I -B - "$work/NATIVE-CHANGED-$cycle.json" "$work/SWITCHED-$cycle.json" <<'PYTHON'
import json
from pathlib import Path
import sys

blocked = json.loads(Path(sys.argv[1]).read_text())
assert blocked == {"status": "blocked", "reason": "expected_fq_codel_root"}
queues = json.loads(Path(sys.argv[2]).read_text())
assert [r.get("kind") for r in queues if r.get("root") is True] == ["cake"]
PYTHON
        "$TEST_PY" -I -B - "$work/NATIVE-PLAN.json" "$lab" <<'PYTHON'
import json
from pathlib import Path
import subprocess
import sys

plan = json.loads(Path(sys.argv[1]).read_text())
argv = plan["restore_argv"]
assert plan["status"] == "planned" and plan["mode"] == "kernel_default"
assert argv == ["tc", "qdisc", "del", "dev", sys.argv[2], "root"]
subprocess.run(["sudo", "-n", "/usr/sbin/tc", *argv[1:]], check=True, timeout=15)
PYTHON
        "$TEST_PY" -B -P -m docs.helpers.fq_codel_default_capture --interface="$lab" \
            --against "$work/NATIVE-BEFORE.json" | tee "$work/NATIVE-RESTORE-$cycle.json"
    done
    printf 'NATIVE_KERNEL_DEFAULT=PASS\n'
)
native_rc=$?
set -e
printf 'NATIVE_KERNEL_DEFAULT RC=%s\n' "$native_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Для каждого цикла нужны подтверждённая очередь CAKE и статус `restored` после возврата
к fq_codel с handle `0:`. Если ядро VM назначает другую очередь либо модуль CAKE
недоступен, укажите первое недоступное условие и сохраните независимые тесты.
Оверлей гостя после прогона можно удалить вместе с временной настройкой sysctl.

## D. Непривилегированный снимок на ThinkCentre

На хосте сверяйте `candidate.tar` из раздела A. Используйте `XGW_WAN_INTERFACE` с
явно настроенным WAN, когда он известен. При пустом значении берите интерфейс IPv4-маршрута
по умолчанию. Снимок сохраняется локально. В отчёт переносите только `captured`
или `blocked` с кодом причины.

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
    rc=0
    /usr/bin/python3 -B -P -m docs.helpers.fq_codel_default_capture --interface="$wan" \
        >"$pin_dir/WAN-DEFAULT.json" || rc=$?
    printf 'WAN_DEFAULT RC=%s\n' "$rc"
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
qemu-img check -f qcow2 "$pin_dir/noble-fq-codel-kernel-default.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-fq-codel-kernel-default.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Укажите версии
Ubuntu, ядра, iproute2, QEMU, результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`,
`REGRESSION`, оба исхода `NATIVE_KERNEL_DEFAULT`, `WAN_DEFAULT`, `SHUTDOWN`
и `APPLY=SKIPPED`. Сохраните локально логи, JUnit, параметры очереди и идентификаторы устройств.
