# ThinkCentre · P2 · Репетиция восстановления fq_codel

Перед полевым сравнением CAKE и fq_codel проверьте восстановление одиночной корневой
`fq_codel` из сохранённых данных `tc`. Снимок включает идентификатор очереди, параметры
и отдельную проверку отсутствия фильтров. Помощник выдаёт массив аргументов восстановления или
причину блокировки. Аргументы выполняются только для veth в гостевой VM.
На ThinkCentre штатный WAN опрашивается только на чтение.
[Регрессии расчёта по парам](https://github.com/1521572-lang/xgw/blob/f9f5b98ec66219a6b7264ebe582dc5366b52e2b8/docs/reports/2026-12-17T0200Z_p2-wan-sqm-compare.md) ·
[Руководство fq_codel](https://man7.org/linux/man-pages/man8/tc-fq_codel.8.html) ·
[Формат параметров iproute2 6.1](https://github.com/iproute2/iproute2/blob/v6.1.0/tc/q_fq_codel.c).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-fq-codel-restore-2026-12-17-1542f0d9` |
| Предыдущий отчёт очереди | `f9f5b98ec66219a6b7264ebe582dc5366b52e2b8` |
| Кандидат | `1542f0d92c2021c42cf8d936bef4a71e1fea1f4f` |
| Родитель и предок бандла | `2badd49251f1930d44309539912c9d025ab32fd6` |
| Ветка бандла | `refs/heads/codex/fq-codel-restore-20261217` |
| SHA-256 бандла | `9e1c45c584ec55d14f6822ecb59af1305ca0a3888a846a8723adcce8047ea5fa` |
| SHA-256 candidate.tar | `a659d83713248ff42c2a3aa33059aaed0a7f874182cf1b6d6d4ed68ec437af23` |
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
code=1542f0d92c2021c42cf8d936bef4a71e1fea1f4f
parent=2badd49251f1930d44309539912c9d025ab32fd6
report=f9f5b98ec66219a6b7264ebe582dc5366b52e2b8
ref=refs/heads/codex/fq-codel-restore-20261217
card=docs/handoff/P2-FQ-CODEL-RESTORE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-fq-codel-restore.bundle
pin_dir=$(mktemp -d /tmp/xgw-fq-codel-restore-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 9e1c45c584ec55d14f6822ecb59af1305ca0a3888a846a8723adcce8047ea5fa "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/fq_codel_restore.py tests/test_fq_codel_restore.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' a659d83713248ff42c2a3aa33059aaed0a7f874182cf1b6d6d4ed68ec437af23 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-fq-codel-restore.qcow2"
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

Ожидаются `TARGET` 16/16 и `REGRESSION` 21/21. Проверьте единицы измерения,
отключённый ECN, точное сравнение конфигурации, сохранение ECN-селектора и отказ
при неизвестных опциях, фильтрах, дополнительных очередях или неподходящей очереди ядра.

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
    lab_tc qdisc replace dev wan0 root handle 1a: fq_codel \
        limit 2048 flows 512 quantum 1000 target 7ms interval 110ms memory_limit 4194304 \
        drop_batch 32 noecn ce_threshold 2ms ce_threshold_selector 0x1/0x3
    lab_tc -j -d qdisc show dev wan0 >"$work/before.json"
    lab_tc -j filter show dev wan0 root >"$work/before-filters.json"
    "$TEST_PY" -B -P -m docs.helpers.fq_codel_restore --interface wan0 \
        --filters "$work/before-filters.json" "$work/before.json" >"$work/PLAN.json"

    if lab_tc qdisc replace dev wan0 root handle 2a: cake bandwidth 10mbit; then
        printf 'CAKE_SWITCH=PASS\n'
    else
        printf 'CAKE_SWITCH=BLOCKED\n'
        lab_tc qdisc replace dev wan0 root handle 2a: pfifo limit 32
    fi
    lab_tc -j -d qdisc show dev wan0 >"$work/switched.json"
    bad_rc=0
    "$TEST_PY" -B -P -m docs.helpers.fq_codel_restore --interface wan0 \
        --filters "$work/before-filters.json" --restored "$work/switched.json" "$work/before.json" \
        >"$work/CHANGED.json" || bad_rc=$?
    test "$bad_rc" -eq 1
    "$TEST_PY" -I -B - "$work/PLAN.json" "$lab" <<'PY'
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
PY
    lab_tc -j -d qdisc show dev wan0 >"$work/after.json"
    lab_tc -j filter show dev wan0 root >"$work/after-filters.json"
    "$TEST_PY" -B -P -m docs.helpers.fq_codel_restore --interface wan0 \
        --filters "$work/after-filters.json" --restored "$work/after.json" "$work/before.json" \
        | tee "$work/RESTORE.json"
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
qemu-img check -f qcow2 "$pin_dir/noble-fq-codel-restore.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-fq-codel-restore.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Укажите версии
Ubuntu, ядра, iproute2 и результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`,
`CAKE_SWITCH`, `NATIVE`, `WAN_PLAN`, `SHUTDOWN` и `APPLY=SKIPPED`.
Оставьте локально логи и JUnit, имя рабочего интерфейса, вывод `tc` и массив аргументов.
