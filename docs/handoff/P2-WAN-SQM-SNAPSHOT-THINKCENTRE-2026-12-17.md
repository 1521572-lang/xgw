# ThinkCentre · P2 · Снимок очередей WAN и UDP GRO

Перед полевым сравнением CAKE и fq_codel зафиксируйте рабочую дисциплину
исходящей очереди, дочерние очереди и наличие ingress/clsact, если эти типы видны.
Помощник читает топологию через `tc -j qdisc show` и флаги через `ethtool -k`.
Смена WAN или его идентификатора во время чтения аннулирует результат.
В отчёт попадают обобщённые данные без имени интерфейса и адресов.
[Синтетическое сравнение](https://github.com/1521572-lang/xgw/blob/b041f0ac6b1bacf327af67794c8e4b993b106b4d/docs/reports/2026-12-07T1301Z_wave-m4a-cake-adaptive-wan.md) ·
[Руководство tc](https://man7.org/linux/man-pages/man8/tc.8.html) ·
[Руководство ethtool](https://man7.org/linux/man-pages/man8/ethtool.8.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-wan-sqm-snapshot-2026-12-17-965dc79e` |
| Предыдущий отчёт очереди | `5613f91dd51715dd2d86baf969e393e6fd056c79` |
| Кандидат | `965dc79e9950691b2fa94f5e2800deeb2030079b` |
| Родитель и предок бандла | `a972fd02f9a0a82cf263a223fba980152dd8de53` |
| Ветка бандла | `refs/heads/codex/wan-sqm-snapshot-20261217` |
| SHA-256 бандла | `a4ba0bb8a28df7afe6901681141c1332921f0f8bcfee3a471f165064b6842744` |
| SHA-256 candidate.tar | `3befc5f4c7d91091f7844e9944a69c98cd35313f110d4012e19465a98e6f49c5` |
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
code=965dc79e9950691b2fa94f5e2800deeb2030079b
parent=a972fd02f9a0a82cf263a223fba980152dd8de53
report=5613f91dd51715dd2d86baf969e393e6fd056c79
ref=refs/heads/codex/wan-sqm-snapshot-20261217
card=docs/handoff/P2-WAN-SQM-SNAPSHOT-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-wan-sqm-snapshot.bundle
pin_dir=$(mktemp -d /tmp/xgw-wan-sqm-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a4ba0bb8a28df7afe6901681141c1332921f0f8bcfee3a471f165064b6842744 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/wan_sqm_snapshot.py tests/test_wan_sqm_snapshot.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 3befc5f4c7d91091f7844e9944a69c98cd35313f110d4012e19465a98e6f49c5 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-wan-sqm.qcow2"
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
work=$(mktemp -d /var/tmp/xgw-wan-sqm.XXXXXXXX)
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
run TARGET 5m tests/test_wan_sqm_snapshot.py
run REGRESSION 15m tests/test_diag.py tests/test_nfqws2.py tests/test_m4a_cake_bench.py
no_wan_rc=0
"$TEST_PY" -B -P -m docs.helpers.wan_sqm_snapshot >"$work/NO-WAN.json" || no_wan_rc=$?
test "$no_wan_rc" -eq 1
"$TEST_PY" -I -B - "$work/NO-WAN.json" <<'PY'
import json
from pathlib import Path
import sys

reading = json.loads(Path(sys.argv[1]).read_text())
assert reading == {"status": "wan_unavailable", "source": "ipv4_default"}
print("NO_WAN=PASS")
PY
~~~

`TARGET` ожидает 8 проверок без пропусков. Подтвердите различение корневых и дочерних очередей,
признак фиксированного флага GRO, незаполненные поля при ошибке, выбор IPv4-маршрута по умолчанию,
отказ при совпадении WAN с LAN и отбрасывание результата при смене WAN или его идентификатора.

## C. Прочитанный qdisc на одном veth в госте

Выполняйте блок только в той же одноразовой VM с одним интерфейсом `lo`. Для фикстуры
создайте veth без IP-адресов внутри отдельного пространства имён. При недоступности
команды или прав укажите `NATIVE=BLOCKED`, сохранив результаты независимых проверок.
Права в этом блоке нужны для создания и удаления фикстуры в госте.

~~~bash
set +e
(
    set -euo pipefail
    systemd-detect-virt --vm --quiet
    interfaces=(/sys/class/net/*)
    [[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
    lab=xgw-sqm-${BASHPID}
    sudo -n /usr/sbin/ip netns add "$lab"
    trap 'sudo -n /usr/sbin/ip netns del "$lab"' EXIT
    sudo -n /usr/sbin/ip -n "$lab" link add wan0 type veth peer name peer0
    sudo -n /usr/sbin/ip -n "$lab" link set peer0 up
    sudo -n /usr/sbin/ip -n "$lab" link set wan0 up
    sudo -n /usr/sbin/ip netns exec "$lab" /usr/sbin/tc qdisc replace dev wan0 root fq_codel
    sudo -n /usr/sbin/ip netns exec "$lab" /usr/bin/env PYTHONPATH="$work/candidate:$work/candidate/src" \
        /usr/bin/python3 -B -P -m docs.helpers.wan_sqm_snapshot --interface wan0 >"$work/NATIVE.json"
    "$TEST_PY" -I -B - "$work/NATIVE.json" <<'PY'
import json
from pathlib import Path
import sys

data = Path(sys.argv[1]).read_text()
reading = json.loads(data)
assert reading["status"] == "observed" and reading["source"] == "configured"
assert reading["operstate"] == "up" and reading["has_device"] is False
assert reading["lower_link"] is True
assert reading["qdiscs"] == {"root": ["fq_codel"], "children": [], "hooks": []}
assert "wan0" not in data and "peer0" not in data
PY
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

## D. Непривилегированный снимок ThinkCentre

На хосте сверяйте `candidate.tar` из раздела A. В приватном окружении задайте
`XGW_WAN_INTERFACE` на подтверждённое имя WAN, если физический выход определён явно.
Без значения помощник читает WAN маршрута IPv4 по умолчанию. Запускайте от обычного
пользователя. Если маршрута нет, устройство недоступно или вывод `tc` не читается,
сохраните состояние и укажите `WAN=BLOCKED`. При `wan_changed` допускается один повтор.
`has_device` отражает наличие связанного устройства в sysfs, `lower_link` сравнивает
`ifindex` с `iflink`. Эти поля помогают описать топологию. Сравнение пропускной способности,
задержки и потерь на физическом WAN остаётся следующей фазой.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 ]]
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$pin_dir/host-src"
tar -xf "$pin_dir/candidate.tar" -C "$pin_dir/host-src"
wan_args=()
if [[ -n "${XGW_WAN_INTERFACE:-}" ]]; then
    wan_args=(--interface="$XGW_WAN_INTERFACE")
fi
wan_rc=0
(
    cd "$pin_dir/host-src"
    PYTHONPATH=.:src timeout -k 2s 25s /usr/bin/python3 -B -P -m docs.helpers.wan_sqm_snapshot \
        "${wan_args[@]}"
) >"$pin_dir/WAN.json" 2>"$pin_dir/WAN.log" || wan_rc=$?
printf 'WAN RC=%s\n' "$wan_rc"
~~~

В отчёт переносите только поля итогового JSON, описанные в ТЗ. Параметры рабочего
профиля, имена интерфейсов, адреса, полный вывод `tc` и `ethtool` и журналы оставьте
локально. На рабочем шлюзе используются только операции чтения. `APPLY=SKIPPED`.

## E. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-wan-sqm.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-wan-sqm-snapshot.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Укажите версии
Ubuntu, ядра, iproute2 и ethtool, `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`,
`NO_WAN`, `NATIVE`, `WAN`, `SHUTDOWN` и `APPLY=SKIPPED`.
