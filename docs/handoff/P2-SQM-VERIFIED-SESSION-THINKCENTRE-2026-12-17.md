# ThinkCentre · P2 · Парные замеры с подтверждённым откатом

Кандидат сводит сеанс из одной калибровки и трёх пар. Для каждого замера CAKE требуется
отдельный успешный результат сравнения исходного и возвращённого fq_codel. Пропущенный
или неуспешный откат блокирует сводку. В гостевой VM проверьте весь цикл от снимка
до нагрузки, возврата и парного расчёта. Полевой замер требует контрольного узла
и согласованного окна. Рабочий шлюз для этого ТЗ остаётся вне стенда.
[Отчёт сбора измерений](https://github.com/1521572-lang/xgw/blob/22ff32f025e3e14dcf689b8b05831d357f8a91e6/docs/reports/2026-12-17T0510Z_p2-sqm-upload-trial.md) ·
[Таймеры systemd](https://man7.org/linux/man-pages/man1/systemd-run.1.html) ·
[Внутренний сегмент QEMU](https://qemu-project.gitlab.io/qemu/system/invocation.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-sqm-verified-session-2026-12-17-9d87f7b0` |
| Предыдущий отчёт очереди | `22ff32f025e3e14dcf689b8b05831d357f8a91e6` |
| Кандидат | `9d87f7b07188c7437bf804b9515f39c5215cf591` |
| Родитель и предок бандла | `cb6f01ede2bb3af6f40ccd518769c6b2c305d92b` |
| Ветка бандла | `refs/heads/codex/sqm-verified-session-20261217` |
| SHA-256 бандла | `0e903be4dba7ceebe900225ab1051c994f7e342d17f94d5d1de7ee00f98eb79b` |
| SHA-256 candidate.tar | `4d8458545ab6544ebf471ba433d810b58138ab702cb64c921cbd002cad19bc6f` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки
и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Запустите одноразовую копию с изолированным виртуальным сегментом из раздела C.
Ведите последовательный журнал с загрузки. Передайте гостю `candidate.tar` и `sources.sha256` на отдельном диске только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=9d87f7b07188c7437bf804b9515f39c5215cf591
parent=cb6f01ede2bb3af6f40ccd518769c6b2c305d92b
report=22ff32f025e3e14dcf689b8b05831d357f8a91e6
ref=refs/heads/codex/sqm-verified-session-20261217
card=docs/handoff/P2-SQM-VERIFIED-SESSION-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-sqm-verified-session.bundle
pin_dir=$(mktemp -d /tmp/xgw-sqm-verified-session-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 0e903be4dba7ceebe900225ab1051c994f7e342d17f94d5d1de7ee00f98eb79b "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/m4a_sqm_session.py tests/test_m4a_sqm_session.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 4d8458545ab6544ebf471ba433d810b58138ab702cb64c921cbd002cad19bc6f candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-sqm-verified-session.qcow2"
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
work=$(mktemp -d /var/tmp/xgw-sqm-verified-session.XXXXXXXX)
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
run TARGET 5m tests/test_m4a_sqm_session.py
run REGRESSION 5m tests/test_m4a_wan_trial.py tests/test_m4a_cake_bench.py \
    tests/test_m4a_cake_compare.py tests/test_wan_sqm_snapshot.py \
    tests/test_fq_codel_guarded_rollback.py tests/test_fq_codel_default_capture.py
~~~

Ожидаются `TARGET` 6/6 и `REGRESSION` 54/54. Проверьте полный набор, отсутствие
подтверждения одного отката, неуспешный откат, неправильную калибровку и дрейф контроля.

## C. Воспроизведение нагрузочного сеанса и отката в VM

Запустите QEMU с двумя адаптерами на одном внутреннем hub без внешнего backend.
На хосте нужны только принятый образ и входы. Перенос пакетов iperf3 в гостя описан
в предыдущем отчёте. Если инструмент недоступен, выполните тесты раздела B и
зарегистрируйте `NATIVE=BLOCKED`.

~~~bash
isolated_nics=(
    -netdev hubport,id=xgwsqm1,hubid=9
    -device e1000,netdev=xgwsqm1,mac=52:54:00:58:47:01
    -netdev hubport,id=xgwsqm2,hubid=9
    -device e1000,netdev=xgwsqm2,mac=52:54:00:58:47:02
)
~~~

В госте используйте `work` и `TEST_PY` из раздела B. Клиент остаётся в основной
сети гостя, сервер переносится в отдельный netns. Оба адреса принадлежат тестовой
подсети. Таймер должен быть активен до установки очереди CAKE. Сохраните журнал
таймера, если нагрузка или возврат завершились ошибкой.

~~~bash
set +e
(
    set -euo pipefail
    systemd-detect-virt --vm --quiet
    interfaces=(/sys/class/net/*)
    [[ "${#interfaces[@]}" -eq 3 && -d /sys/class/net/lo && "$EUID" != 0 ]]
    client=
    peer=
    for item in "${interfaces[@]}"; do
        case "$(cat "$item/address")" in
            52:54:00:58:47:01) client=${item##*/} ;;
            52:54:00:58:47:02) peer=${item##*/} ;;
        esac
    done
    [[ -n "$client" && -n "$peer" && -e "/sys/class/net/$client/device" ]]
    [[ -z "$(ip -4 route show default)" && -z "$(ip -6 route show default)" ]]
    command -v ip tc ss ping iperf3

    server=xgw-sqm-session-${BASHPID}
    sudo -n /usr/sbin/ip netns add "$server"
    cleanup_server() {
        for service_pid in $(sudo -n /usr/sbin/ip netns pids "$server"); do
            sudo -n /usr/bin/kill -TERM "$service_pid" || true
        done
        sudo -n /usr/sbin/ip netns del "$server"
    }
    trap cleanup_server EXIT
    sudo -n /usr/sbin/ip link set dev "$peer" netns "$server"
    sudo -n /usr/sbin/ip -n "$server" address add 192.0.2.20/24 dev "$peer"
    sudo -n /usr/sbin/ip -n "$server" link set dev "$peer" up
    sudo -n /usr/sbin/sysctl -w net.core.default_qdisc=fq_codel
    sudo -n /usr/sbin/ip address add 192.0.2.10/24 dev "$client"
    sudo -n /usr/sbin/ip link set dev "$client" up
    sudo -n /usr/sbin/tc qdisc replace dev "$client" root handle 1b: pfifo limit 32
    sudo -n /usr/sbin/tc qdisc del dev "$client" root
    [[ -z "$(ip -4 route show default)" && -z "$(ip -6 route show default)" ]]
    sudo -n /usr/sbin/ip netns exec "$server" /usr/bin/iperf3 -s -D -B 192.0.2.20 -p 5201
    for ((attempt=0; attempt<12; attempt++)); do
        if [[ -n $(sudo -n /usr/sbin/ip netns exec "$server" /usr/bin/ss -Hltn sport = :5201) ]]; then
            break
        fi
        sleep 0.25
    done
    [[ -n $(sudo -n /usr/sbin/ip netns exec "$server" /usr/bin/ss -Hltn sport = :5201) ]]

    evidence="$work/session"
    mkdir -- "$evidence"
    capture() {
        "$TEST_PY" -B -P -m docs.helpers.fq_codel_default_capture --interface="$client" "$@"
    }
    sample() {
        "$TEST_PY" -B -P -m docs.helpers.m4a_wan_trial --interface="$client" \
            --peer 192.0.2.20 --offered-mbps 20 "$@"
    }
    capture >"$work/BASELINE.json"
    root_dir=$(sudo -n /usr/bin/mktemp -d /run/xgw-sqm-session.XXXXXXXX)
    sudo -n /usr/bin/install -m 0600 "$XGW_INPUT_DIR/candidate.tar" "$root_dir/candidate.tar"
    sudo -n /usr/bin/install -m 0600 "$work/BASELINE.json" "$root_dir/baseline.json"
    test "$(sudo -n /usr/bin/sha256sum "$root_dir/candidate.tar" | cut -d' ' -f1)" = \
        4d8458545ab6544ebf471ba433d810b58138ab702cb64c921cbd002cad19bc6f
    sudo -n /usr/bin/tar -xf "$root_dir/candidate.tar" -C "$root_dir"
    rollback=(
        /usr/bin/python3 -B -P -m docs.helpers.fq_codel_guarded_rollback
        --interface="$client" "$root_dir/baseline.json"
    )
    sample --discipline fq_codel --pair 1 >"$evidence/CALIBRATION.json"
    for pair in 1 2 3; do
        if (( pair % 2 )); then order=(fq_codel cake); else order=(cake fq_codel); fi
        for offset in 0 1; do
            kind=${order[offset]}
            capture --against "$work/BASELINE.json" >"$work/BEFORE-$pair-$offset.json"
            if [[ "$kind" == cake ]]; then
                unit=xgw-sqm-session-${BASHPID}-$pair
                sudo -n /usr/bin/systemd-run --unit="$unit" --on-active=45s \
                    --timer-property=AccuracySec=1s --service-type=oneshot \
                    --property=RemainAfterExit=yes --property=TimeoutStartSec=30s \
                    --setenv=PATH=/usr/sbin:/usr/bin:/sbin:/bin \
                    --setenv=PYTHONPATH="$root_dir:$root_dir/src" "${rollback[@]}"
                systemctl is-active --quiet "$unit.timer"
                sudo -n /usr/sbin/tc qdisc replace dev "$client" root handle 2a: cake bandwidth 20mbit
            fi
            sample --discipline "$kind" --pair "$pair" >"$evidence/RUN-$pair-$offset.json"
            if [[ "$kind" == cake ]]; then
                if (( pair == 1 )); then
                    for ((attempt=0; attempt<60; attempt++)); do
                        if systemctl is-active --quiet "$unit.service"; then break; fi
                        if systemctl is-failed --quiet "$unit.service"; then break; fi
                        sleep 1
                    done
                    systemctl is-active --quiet "$unit.service"
                    test "$(systemctl show --property=Result --value "$unit.service")" = success
                    sudo -n /usr/bin/journalctl --no-pager -o cat -u "$unit.service" \
                        | tee "$work/TIMER.log" | grep -Fx '{"status": "restored"}'
                else
                    sudo -n /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin \
                        PYTHONPATH="$root_dir:$root_dir/src" "${rollback[@]}" \
                        >"$work/MANUAL-ROLLBACK-$pair.json"
                fi
                capture --against "$work/BASELINE.json" >"$evidence/RESTORED-$pair-$offset.json"
                sudo -n /usr/bin/systemctl stop "$unit.timer" "$unit.service"
            fi
        done
    done
    compare_rc=0
    "$TEST_PY" -B -P -m docs.helpers.m4a_sqm_session --scope synthetic "$evidence" \
        | tee "$work/SESSION.json" || compare_rc=$?
    printf 'SESSION RC=%s\n' "$compare_rc"

    cp -a -- "$evidence" "$work/no-receipt"
    mv -- "$work/no-receipt/RESTORED-1-1.json" "$work/REMOVED-RECEIPT.json"
    missing_rc=0
    "$TEST_PY" -B -P -m docs.helpers.m4a_sqm_session --scope synthetic "$work/no-receipt" \
        >"$work/MISSING.json" || missing_rc=$?
    test "$missing_rc" -eq 1
    grep -Fx '{"scope": "synthetic", "status": "blocked", "reason": "rollback_unverified"}' \
        "$work/MISSING.json"

    capture --against "$work/BASELINE.json" >"$work/FINAL-RESTORED.json"
    cleanup_server
    trap - EXIT
    test ! -e "/run/netns/$server"
    printf 'NATIVE=PASS MISSING_RECEIPT=PASS CLEANUP=PASS\n'
)
native_rc=$?
set -e
printf 'NATIVE RC=%s\n' "$native_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Для `NATIVE=PASS` нужны шесть замеров, одна калибровка, три подтверждённых отката
и точное совпадение исходного fq_codel в конце. Для `SESSION` сообщите фактическое
состояние. `compared` даёт сводку по трём парам, а `baseline_drift` или
`missing_loaded_rtt` фиксируют непригодность данных для сравнения.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-sqm-verified-session.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p2-sqm-verified-session.md` с SHA ТЗ, кандидата, родителя и
предыдущего отчёта, хешами бандла, tar и образа. Укажите версии Ubuntu, ядра, iproute2,
iperf3, systemd и QEMU, результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`,
`NATIVE`, `SESSION`, `MISSING_RECEIPT`, `CLEANUP`, `SHUTDOWN` и `APPLY=SKIPPED`.
Логи, JSON и JUnit оставьте локально.
