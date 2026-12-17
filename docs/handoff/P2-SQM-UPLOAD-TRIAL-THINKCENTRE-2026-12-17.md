# ThinkCentre · P2 · Сбор парных замеров исходящего трафика

На `e219cd2c` проверен возврат fq_codel по таймеру после остановки управляющего процесса.
Новый помощник измеряет один исходящий TCP-поток до заданного IPv4-узла и считает RTT и потери
по ICMP во время нагрузки. Он сверяет интерфейс, маршрут и корневую очередь до и после замера.
Команды переключения очередей выполняются только для синтетического veth в гостевой VM. Полевой
замер ждёт согласованного окна и контрольного сервера. Для этого ТЗ используется сервер в госте.
[Отчёт по автоматическому откату](https://github.com/1521572-lang/xgw/blob/b88f5b6bd34db0d6596ee6d4290155b425ae3eac/docs/reports/2026-12-17T0440Z_p2-fq-codel-rollback-guard.md) ·
[iperf3 в Ubuntu Noble](https://manpages.ubuntu.com/manpages/noble/man1/iperf3.1.html) ·
[Состояния сокетов и фильтры ss](https://man7.org/linux/man-pages/man8/ss.8.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-sqm-upload-trial-2026-12-17-22a701a2` |
| Предыдущий отчёт очереди | `b88f5b6bd34db0d6596ee6d4290155b425ae3eac` |
| Кандидат | `22a701a21281f9cc5a81d6f291b3810d78044ffe` |
| Родитель и предок бандла | `a1cf4e11c584fd8302d91e9f751fd2a32cb26b2a` |
| Ветка бандла | `refs/heads/codex/sqm-upload-trial-20261217` |
| SHA-256 бандла | `4156ea8e4df2e7fa728c082c5943787b1755e197f4aeabf8d1e89a52f20008ec` |
| SHA-256 candidate.tar | `636df324cfc6df83ec51ec2b5164eb21c6ef3f4e71a3266fce3ef611dd162da0` |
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
code=22a701a21281f9cc5a81d6f291b3810d78044ffe
parent=a1cf4e11c584fd8302d91e9f751fd2a32cb26b2a
report=b88f5b6bd34db0d6596ee6d4290155b425ae3eac
ref=refs/heads/codex/sqm-upload-trial-20261217
card=docs/handoff/P2-SQM-UPLOAD-TRIAL-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-sqm-upload-trial.bundle
pin_dir=$(mktemp -d /tmp/xgw-sqm-upload-trial-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 4156ea8e4df2e7fa728c082c5943787b1755e197f4aeabf8d1e89a52f20008ec "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/m4a_cake_bench.py docs/helpers/m4a_wan_trial.py tests/test_m4a_wan_trial.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 636df324cfc6df83ec51ec2b5164eb21c6ef3f4e71a3266fce3ef611dd162da0 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-sqm-upload-trial.qcow2"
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
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-sqm-upload-trial.XXXXXXXX)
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
run TARGET 5m tests/test_m4a_wan_trial.py
run REGRESSION 5m tests/test_m4a_cake_bench.py tests/test_m4a_cake_compare.py \
    tests/test_wan_sqm_snapshot.py tests/test_fq_codel_guarded_rollback.py
~~~

Ожидаются `TARGET` 12/12 и `REGRESSION` 31/31. Проверьте числовой адрес, привязку
маршрута и очереди, ожидание отдельного TCP-потока, отказ при окончании нагрузки во время
ICMP и данные для парного анализа.

## C. Нативный прогон без внешней сети

Используйте тот же гость без сетевого адаптера и переменные из раздела B.
Нужны `ip`, `tc`, `ss`, `ping`, `iperf3` и очереди CAKE и fq_codel. Если в базовом госте
нет iperf3, передайте доступные официальные пакеты Ubuntu Noble и зависимости на диске только
для чтения. Устанавливайте их только в одноразовой копии гостя. Если зависимости недоступны,
укажите `NATIVE=BLOCKED` с причиной и сохраните независимые тесты. Сервер слушает только
назначенный ему адрес в отдельном пространстве имён гостя. Процесс измерения запускается от
тестовой учётной записи в клиентском пространстве.

~~~bash
set +e
(
    set -euo pipefail
    systemd-detect-virt --vm --quiet
    interfaces=(/sys/class/net/*)
    [[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo && "$EUID" != 0 ]]
    command -v ip tc ss ping iperf3
    client=xgw-sqm-client-${BASHPID}
    server=xgw-sqm-server-${BASHPID}
    cleanup() {
        for ns in "$client" "$server"; do
            if [[ -e "/run/netns/$ns" ]]; then
                for service_pid in $(sudo -n /usr/sbin/ip netns pids "$ns"); do
                    sudo -n /usr/bin/kill -TERM "$service_pid" || true
                done
                sudo -n /usr/sbin/ip netns del "$ns"
            fi
        done
    }
    trap cleanup EXIT
    sudo -n /usr/sbin/ip netns add "$client"
    sudo -n /usr/sbin/ip netns add "$server"
    sudo -n /usr/sbin/ip link add wan0 netns "$client" type veth peer name peer0 netns "$server"
    sudo -n /usr/sbin/ip -n "$client" address add 192.0.2.10/24 dev wan0
    sudo -n /usr/sbin/ip -n "$server" address add 192.0.2.20/24 dev peer0
    sudo -n /usr/sbin/ip -n "$client" link set dev wan0 up
    sudo -n /usr/sbin/ip -n "$server" link set dev peer0 up
    sudo -n /usr/sbin/ip netns exec "$server" /usr/bin/iperf3 -s -D -B 192.0.2.20 -p 5201
    for ((attempt=0; attempt<12; attempt++)); do
        if [[ -n $(sudo -n /usr/sbin/ip netns exec "$server" /usr/bin/ss -Hltn sport = :5201) ]]; then
            break
        fi
        sleep 0.25
    done
    [[ -n $(sudo -n /usr/sbin/ip netns exec "$server" /usr/bin/ss -Hltn sport = :5201) ]]
    sample() {
        sudo -n /usr/sbin/ip netns exec "$client" /usr/sbin/runuser -u "$(id -un)" -- \
            /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin \
            PYTHONPATH="$work/candidate:$work/candidate/src" "$TEST_PY" -B -P -m \
            docs.helpers.m4a_wan_trial --interface wan0 --peer 192.0.2.20 --offered-mbps 20 "$@"
    }
    queue() {
        sudo -n /usr/sbin/ip netns exec "$client" /usr/sbin/tc qdisc replace dev wan0 root "$@"
    }

    queue fq_codel
    bad_rc=0
    sample --discipline cake --pair 1 >"$work/WRONG-QUEUE.json" || bad_rc=$?
    test "$bad_rc" -eq 1
    grep -Fx '{"status": "blocked", "reason": "unexpected_root"}' "$work/WRONG-QUEUE.json"
    sample --discipline fq_codel --pair 1 >"$work/CALIBRATION.json"
    for pair in 1 2 3; do
        if (( pair % 2 )); then order=(fq_codel cake); else order=(cake fq_codel); fi
        for offset in 0 1; do
            kind=${order[offset]}
            if [[ "$kind" == cake ]]; then queue cake bandwidth 20mbit; else queue fq_codel; fi
            sample --discipline "$kind" --pair "$pair" >"$work/RUN-$pair-$offset.json"
        done
    done
    "$TEST_PY" -I -B - "$work" <<'PYTHON'
import json
from pathlib import Path
import sys

work = Path(sys.argv[1])
calibration = json.loads((work / "CALIBRATION.json").read_text())["receive_mbps"]
runs = [json.loads((work / f"RUN-{pair}-{offset}.json").read_text())
        for pair in (1, 2, 3) for offset in (0, 1)]
assert all(row["loaded_rtt"]["sent"] == 20 for row in runs)
document = json.dumps({"calibration_mbps": calibration, "runs": runs})
assert "192.0.2.10" not in document and "192.0.2.20" not in document and "wan0" not in document
(work / "TRIALS.json").write_text(document)
PYTHON
    compare_rc=0
    "$TEST_PY" -B -P -m docs.helpers.m4a_cake_compare --scope synthetic "$work/TRIALS.json" \
        | tee "$work/COMPARE.json" || compare_rc=$?
    printf 'COMPARE RC=%s\n' "$compare_rc"
    cleanup
    trap - EXIT
    [[ ! -e "/run/netns/$client" && ! -e "/run/netns/$server" ]]
    printf 'NATIVE=PASS CLEANUP=PASS\n'
)
native_rc=$?
set -e
printf 'NATIVE RC=%s\n' "$native_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

`NATIVE=PASS` требует одну калибровку, шесть полных замеров, отказ при неверной очереди и
очистку обоих пространств. Для `COMPARE` приведите `compared` либо конкретную причину
блокировки. При нестабильной контрольной полосе или отсутствии ответов ICMP вывод о различии
между очередями откладывается. Заявленные числа относятся к этой синтетической нагрузке.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-sqm-upload-trial.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p2-sqm-upload-trial.md` с SHA ТЗ, кандидата, родителя и
предыдущего отчёта, хешами бандла, tar и образа. Укажите версии Ubuntu, ядра, iproute2,
iperf3, Python, результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `NATIVE`,
`COMPARE`, `CLEANUP`, `SHUTDOWN` и `APPLY=SKIPPED`. Логи, JSON и JUnit оставьте локально.
