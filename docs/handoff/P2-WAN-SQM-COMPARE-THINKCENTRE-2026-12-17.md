# ThinkCentre · P2 · Сравнение парных замеров CAKE и fq_codel

Проверьте автономный расчёт по сохранённым данным. Медиана рассчитывается по разницам каждой пары
для пропускной способности, p95 RTT под нагрузкой и доли потерянных ICMP-пакетов. В паре сначала
проверяются одинаковый бюджет ICMP и корневая очередь каждого прогона. Между парами
чередуется порядок. Суммарная оценка блокируется при дрейфе контрольной полосы выше 15 %
от калибровки или полном отсутствии ответов ICMP в любом прогоне. Числа описывают один цикл
замеров. Сравнение на физическом WAN под нагрузкой остаётся отдельной фазой.
[Снимок WAN ThinkCentre](https://github.com/1521572-lang/xgw/blob/40f72a7688107c04fb6ca1e5e92071d8ee2bfa0c/docs/reports/2026-12-17T0140Z_p2-wan-sqm-snapshot.md) ·
[Принятый синтетический опыт](https://github.com/1521572-lang/xgw/blob/b041f0ac6b1bacf327af67794c8e4b993b106b4d/docs/reports/2026-12-07T1301Z_wave-m4a-cake-adaptive-wan.md) ·
[Руководство CAKE](https://man7.org/linux/man-pages/man8/tc-cake.8.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-wan-sqm-compare-2026-12-17-a53b39f2` |
| Предыдущий отчёт очереди | `40f72a7688107c04fb6ca1e5e92071d8ee2bfa0c` |
| Кандидат | `a53b39f2b5eb068ee3e7335281c6b37d2b517f37` |
| Родитель и предок бандла | `cab12b20c144a9f2b38b637e7517b0461a0fa38d` |
| Ветка бандла | `refs/heads/codex/wan-sqm-compare-20261217` |
| SHA-256 бандла | `fb6a80c7d127b6ccb3fc6da6ff119e6b32a33d61420aa07fdf4fb195fb528eed` |
| SHA-256 candidate.tar | `322a4755245356ce21bd47da15b844309539e3375d0adfdd3e87529257ced929` |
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
code=a53b39f2b5eb068ee3e7335281c6b37d2b517f37
parent=cab12b20c144a9f2b38b637e7517b0461a0fa38d
report=40f72a7688107c04fb6ca1e5e92071d8ee2bfa0c
ref=refs/heads/codex/wan-sqm-compare-20261217
card=docs/handoff/P2-WAN-SQM-COMPARE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-wan-sqm-compare.bundle
pin_dir=$(mktemp -d /tmp/xgw-wan-sqm-compare-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' fb6a80c7d127b6ccb3fc6da6ff119e6b32a33d61420aa07fdf4fb195fb528eed "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/m4a_cake_compare.py tests/test_m4a_cake_compare.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 322a4755245356ce21bd47da15b844309539e3375d0adfdd3e87529257ced929 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-wan-sqm-compare.qcow2"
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
work=$(mktemp -d /var/tmp/xgw-wan-sqm-compare.XXXXXXXX)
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
run TARGET 5m tests/test_m4a_cake_compare.py
run REGRESSION 5m tests/test_m4a_cake_bench.py tests/test_wan_sqm_snapshot.py
~~~

Ожидаются `TARGET` 11/11 и `REGRESSION` 10/10. Проверьте прежний порог контрольной полосы,
отказ при неполном наборе данных, перепутанном порядке, другой очереди, разном бюджете
ICMP, неконечных числах и полном отсутствии ответов.

## C. Повтор расчёта по опубликованным синтетическим данным

Соберите вход из округлённых значений принятого опыта 7 декабря. Это контроль
воспроизводимости расчёта по шести опубликованным строкам. Для доступного исходного
`Cake.json` можно отдельно повторить расчёт с тем же `--scope synthetic`
и сообщить наблюдаемую разницу от округления. Для последующего полевого замера
сохраняйте пары для одного направления, одного контрольного сервера, размера нагрузки,
интервала ICMP, числа потоков и состояния GRO. Каждая строка содержит фактическую
корневую очередь, пропускную способность получателя и число отправленных и полученных
пакетов под нагрузкой. `--scope wan` помечает полевой набор, когда он снят.
[Формат JSON iperf3](https://software.es.net/iperf/invoking.html).

~~~bash
"$TEST_PY" -I -B - "$work/recorded.json" <<'PY'
import json
from pathlib import Path
import sys

rows = [
    (1, "fq_codel", 8.00, 110.0),
    (1, "cake", 6.81, 24.0),
    (2, "cake", 7.00, 19.0),
    (2, "fq_codel", 8.43, 92.4),
    (3, "fq_codel", 8.09, 98.2),
    (3, "cake", 6.88, 28.6),
]
runs = [
    {
        "pair": pair,
        "discipline": kind,
        "receive_mbps": throughput,
        "qdisc": [{"kind": kind, "root": True}],
        "loaded_rtt": {"sent": 40, "received": 40, "p95_ms": p95},
    }
    for pair, kind, throughput, p95 in rows
]
Path(sys.argv[1]).write_text(json.dumps({"calibration_mbps": 8.00, "runs": runs}))
PY
"$TEST_PY" -B -P -m docs.helpers.m4a_cake_compare --scope synthetic "$work/recorded.json" \
    >"$work/COMPARE.json"
"$TEST_PY" -I -B - "$work/COMPARE.json" <<'PY'
import json
from math import isclose
from pathlib import Path
import sys

data = json.loads(Path(sys.argv[1]).read_text())
assert data["status"] == "compared" and data["scope"] == "synthetic"
assert data["pair_count"] == 3 and isclose(data["max_fq_codel_drift_percent"], 5.375)
metrics = data["cake_minus_fq_codel"]
assert isclose(metrics["loaded_p95_ms"], -73.4)
assert isclose(metrics["throughput_percent"], (6.88 / 8.09 - 1) * 100)
assert metrics["loss_percentage_points"] == 0
print("REPLAY=PASS")
PY
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

В отчёте приведите результат каждой пары и медиану. У пропускной способности
относительная разница вычисляется от `fq_codel` в той же паре, у RTT разница в мс,
у потерь в процентных пунктах. Укажите источник исторических данных.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-wan-sqm-compare.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-wan-sqm-compare.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Укажите версии
Ubuntu и Python и результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `REPLAY`,
`SHUTDOWN` и `APPLY=SKIPPED`. Сохраните локально логи, JUnit и файлы повтора.
