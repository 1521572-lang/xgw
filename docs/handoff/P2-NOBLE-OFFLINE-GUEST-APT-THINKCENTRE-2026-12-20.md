# ThinkCentre · P2 · Подготовка одноразовой Ubuntu VM к приёмке

Flash, проверьте общую подготовку гостя Noble перед офлайн-приёмкой. Первый прогон профиля SQLite выполнил замеры и регрессию, но задержался при остановке unattended-upgrades. Повтор на новой копии после подготовки служб завершился штатно за 10,5 с от запроса до Power down. Аналогичные задержки фиксировались в прежних заданиях. Новый явный флаг --prepare-offline-guest проверяет среду и пакеты, отказывает при занятой блокировке apt/dpkg и на один запуск гостя временно маскирует пять узлов systemd. Без флага помощник проверяет только пакеты. [Отчёт SQLite](https://github.com/1521572-lang/xgw/blob/0089702237581fef4eb157ac681d05a9462824fd/docs/reports/2026-12-20T0055Z_p2-panel-sqlite-reuse-profile.md) · [Семантика временной маски systemd](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html#mask%20UNIT%E2%80%A6).

| Поле | Закреплённое значение |
| --- | --- |
| ID | p2-noble-offline-guest-apt-2026-12-20 |
| Предыдущий отчёт | 0089702237581fef4eb157ac681d05a9462824fd |
| ТЗ предыдущей приёмки | f756fe46dc74df4da1cd488a1b1fe9f7d6006a80 |
| Кандидат | 326fd90f7bb9ee312aae9d684cb5d22521a38171 |
| Родитель и предок бандла | 2066275c9344466116aafc87c06dbf946938e215 |
| Ветка бандла | refs/heads/codex/noble-offline-guest-apt-20261220 |
| SHA-256 бандла | ece1805f16dfb41c52da7c0e81a0c1451d457f403249c31a861aaf56eae099d9 |
| SHA-256 candidate.tar | d2fdcc9878ea292c82d2cbe4fee90b69fa1e9750c60b8ba178510cba04abb383 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA и абсолютный XGW_ACCEPTED_VM_IMAGE. Запустите отдельный оверлей с -nic none, диском входов только для чтения и последовательным журналом с загрузки. Установленный шлюз в этой карточке не используется.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=326fd90f7bb9ee312aae9d684cb5d22521a38171
parent=2066275c9344466116aafc87c06dbf946938e215
ref=refs/heads/codex/noble-offline-guest-apt-20261220
card=docs/handoff/P2-NOBLE-OFFLINE-GUEST-APT-THINKCENTRE-2026-12-20.md
artifact=docs/handoff/artifacts/xgw-p2-noble-offline-guest-apt.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-noble-offline-apt.XXXXXXXX)
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
for revision in 0089702237581fef4eb157ac681d05a9462824fd f756fe46dc74df4da1cd488a1b1fe9f7d6006a80; do
    git merge-base --is-ancestor "$revision" "$task"
done
for published in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$published")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' ece1805f16dfb41c52da7c0e81a0c1451d457f403249c31a861aaf56eae099d9 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git diff --name-only "$parent" "$code")" = docs/helpers/noble_vm_baseline.sh
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' d2fdcc9878ea292c82d2cbe4fee90b69fa1e9750c60b8ba178510cba04abb383 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
tar -xOf "$pin_dir/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-offline-apt.qcow2"
~~~

## B. Проверки в офлайн-госте

Выполните из обычной учётной записи в госте. Сначала зафиксируйте маски systemd до проверок. Используйте свежий оверлей, в котором эти юниты ещё не были замаскированы. Имена интерфейсов, PID и полные журналы остаются локально. При занятых apt-задачах дождитесь штатного окончания, сохранив фактический исход.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" == 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-noble-offline-apt.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work"
script="$work/docs/helpers/noble_vm_baseline.sh"
units=(apt-daily.timer apt-daily-upgrade.timer apt-daily.service apt-daily-upgrade.service
       unattended-upgrades.service)

mask_snapshot() {
    local unit prefix target
    for prefix in /etc/systemd/system /run/systemd/system; do
        for unit in "${units[@]}"; do
            target=$(readlink "$prefix/$unit") || target=''
            printf '%s %s\n' "$prefix/$unit" "$target"
        done
    done
}

mask_snapshot >"$work/masks-before"
bash "$script" >"$work/BASELINE.log"
grep -Fx 'PACKAGES=PASS' "$work/BASELINE.log"
mask_snapshot >"$work/masks-readonly"
cmp -s "$work/masks-before" "$work/masks-readonly"
printf 'READ_ONLY=PASS\n'

sudo -n /usr/sbin/ip link add dev xgw-vm-guard0 type dummy
trap 'sudo -n /usr/sbin/ip link delete dev xgw-vm-guard0' EXIT
guard_rc=0
bash "$script" --prepare-offline-guest >"$work/NETWORK-GUARD.log" || guard_rc=$?
test "$guard_rc" = 2
grep -Fx 'OFFLINE_GUEST=BLOCKED reason=network_adapter_present' "$work/NETWORK-GUARD.log"
mask_snapshot >"$work/masks-guard"
cmp -s "$work/masks-before" "$work/masks-guard"
sudo -n /usr/sbin/ip link delete dev xgw-vm-guard0
trap - EXIT
printf 'NETWORK_GUARD=PASS\n'

sudo -n /usr/bin/python3 -I -B - "$work" <<'PYTHON' >"$work/LOCK-HOLDER.log" 2>&1 &
import fcntl
import sys
import time
from pathlib import Path

directory = Path(sys.argv[1])
with open("/var/lib/dpkg/lock-frontend", "r+b", buffering=0) as lock:
    fcntl.lockf(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    (directory / "lock-ready").touch()
    deadline = time.monotonic() + 40
    while not (directory / "lock-release").exists():
        if time.monotonic() >= deadline:
            raise TimeoutError("fixture lock release missing")
        time.sleep(0.1)
PYTHON
holder=$!
trap 'touch "$work/lock-release"; wait "$holder" || true' EXIT
for i in {1..50}; do
    if [[ -f "$work/lock-ready" ]]; then break; fi
    sleep 0.1
done
test -f "$work/lock-ready"
guard_rc=0
bash "$script" --prepare-offline-guest >"$work/LOCK-GUARD.log" || guard_rc=$?
test "$guard_rc" = 2
grep -Fx 'OFFLINE_GUEST=BLOCKED reason=package_lock_held' "$work/LOCK-GUARD.log"
mask_snapshot >"$work/masks-lock"
cmp -s "$work/masks-before" "$work/masks-lock"
touch "$work/lock-release"
wait "$holder"
trap - EXIT
printf 'LOCK_GUARD=PASS\n'

for phase in PREPARE REPEAT; do
    bash "$script" --prepare-offline-guest >"$work/$phase.log"
    grep -Fx 'PACKAGES=PASS' "$work/$phase.log"
    grep -Fx 'OFFLINE_GUEST=PASS' "$work/$phase.log"
    for unit in "${units[@]}"; do
        test "$(readlink "/run/systemd/system/$unit")" = /dev/null
        state=$(systemctl show --property=ActiveState --value "$unit")
        [[ "$state" = inactive || "$state" = failed ]]
    done
    mask_snapshot >"$work/masks-$phase"
done
cmp -s "$work/masks-PREPARE" "$work/masks-REPEAT"
grep '^/etc/' "$work/masks-before" >"$work/persistent-before"
grep '^/etc/' "$work/masks-REPEAT" >"$work/persistent-repeat"
cmp -s "$work/persistent-before" "$work/persistent-repeat"
printf 'PREPARE=PASS REPEAT=PASS PERSISTENT_MASKS=MATCH\n'
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Проверка сетевого ограничения выполняется в госте. При отсутствии поддержки dummy или доступа к точной команде укажите NETWORK_GUARD=BLOCKED. При доступе допустим второй временный гостевой интерфейс с неразрешённым исходящим трафиком.

Сохраните boot_id и перезагрузите гостя штатно один раз. После нового boot_id проверьте исчезновение всех пяти масок из /run, неизменность снимка /etc и PACKAGES=PASS у обычного вызова. Затем повторите явную подготовку перед финальным выключением. Если одно из условий не выполняется, укажите первую причину и фактическое состояние юнитов.

## C. Чистое выключение и отчёт

Выключите гостя штатно одним запросом, получите QEMU_RC и XGW_SERIAL_LOG на хосте. Докажите отсутствие ошибок образа после остановки. Укажите длительность от запроса до Power down. При повторной задержке зафиксируйте точную службу и время, сохранив исход неполного выключения в отчёте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-offline-apt.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" | tee "$pin_dir/SHUTDOWN.json"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один docs/reports/<UTC>_p2-noble-offline-guest-apt.md с SHA карточки, кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Отметьте PIN, IMAGE, PACKAGES, READ_ONLY, NETWORK_GUARD, LOCK_GUARD, PREPARE, REPEAT, PERSISTENT_MASKS, REBOOT, SHUTDOWN и APPLY=SKIPPED. Сохраните локально вывод стадий подготовки, различие между пакетной блокировкой и задержкой службы, длительность выключения и версии Ubuntu/systemd. При неподтверждённой фазе приложите обезличенный код причины.
