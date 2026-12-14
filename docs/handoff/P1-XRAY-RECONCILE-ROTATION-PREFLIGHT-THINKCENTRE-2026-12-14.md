# ThinkCentre · P1 · Проверка плана ротации sing-box после согласования Xray

Flash, сверьте план ротации на свежих конфигурациях обоих ядер. Используется текущий состав мостов. Один и тот же вариант с переназначенными портами сравнивается сначала с рабочим Xray, затем с конфигурацией Xray, согласованной в памяти. В предыдущей репетиции подтверждены фактический перезапуск, метрики TCP → Unix → TCP и побайтный откат, 48 проверок прошли. [Отчёт по запуску и откату](https://github.com/1521572-lang/xgw/blob/540740280305b3c0603e3ce421b54fcf4a02290e/docs/reports/2026-12-14T1233Z_p1-xray-reconcile-runtime.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-reconcile-rotation-preflight-2026-12-14-6bc57ea1` |
| Кандидат | `6bc57ea1fb175c44ba1bef2067187bef54f3fb2d` |
| Родитель и предок бандла | `5bf422598b68d1934a54d07ef69b907210545b1a` |
| Ветка бандла | `refs/heads/test/p1-xray-reconcile-rotation-preflight-20261214` |
| SHA-256 бандла | `007dabb31644025924cb34816b64b8faed401adcffd7490dd3781d3c522a981b` |
| Предыдущий отчёт | `540740280305b3c0603e3ce421b54fcf4a02290e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте архив и его манифест локальным диском в одноразовую Noble VM без сетевого адаптера (`-nic none`). Этот же архив используется для диагностики на ThinkCentre.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=6bc57ea1fb175c44ba1bef2067187bef54f3fb2d
parent=5bf422598b68d1934a54d07ef69b907210545b1a
report=540740280305b3c0603e3ce421b54fcf4a02290e
ref=refs/heads/test/p1-xray-reconcile-rotation-preflight-20261214
card=docs/handoff/P1-XRAY-RECONCILE-ROTATION-PREFLIGHT-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-reconcile-rotation-preflight.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-rotation-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 007dabb31644025924cb34816b64b8faed401adcffd7490dd3781d3c522a981b "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py \
    src/xgw/apply/singbox_generation.py tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-rotation.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Проверки в Noble VM

Задайте абсолютный TEST_PY (Python с pytest) и XGW_INPUT_DIR (архив). Ожидаются 19 проверок PROJECTION, 91 GENERATIONS и 12 DIFF в отдельных процессах. В PROJECTION должны пройти сравнение обоих планов, закрытые исходы при несовместимых входных данных, отсутствие записей и отказ при смене файла sing-box во время чтения.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-rotation.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
run_suite() {
    local name=$1 rc=0 envdir="$work/$1-env"
    shift
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 25m "$TEST_PY" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -q --junitxml="$work/$name.xml" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'
run_suite GENERATIONS tests/test_singbox_generations.py
run_suite DIFF tests/test_diff.py
~~~

## C. Чтение свежего снимка на ThinkCentre

Задайте XGW_INPUT_DIR как абсолютный путь к локальному каталогу архива из фазы A. Скрипт читает настройки XGW и применённые файлы ядер, а затем строит план в памяти. При `INPUTS_CHANGED` или одновременной смене файлов либо процессов повторите один раз. При недоступных правах отметьте HOST_PLAN=BLOCKED. Рабочие конфигурации, их хеши и вывод системных команд остаются на ThinkCentre.

~~~bash
set -euo pipefail
umask 077
[[ "${XGW_INPUT_DIR:?}" = /* ]]
local_dir=$(mktemp -d /var/tmp/xgw-xray-rotation-host.XXXXXXXX)
src_root="$local_dir/candidate"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$src_root"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$src_root"
snapshot() {
    local svc info
    sudo -n /usr/bin/sha256sum /etc/xgw/config.toml /etc/xgw/panel.json \
        /etc/xgw/xray/config.json /etc/xgw/sing-box/config.json || return 1
    for svc in xgw.service xgw-xray.service xgw-singbox.service \
               xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5s systemctl show "$svc" -p LoadState -p ActiveState -p MainPID \
            -p NRestarts -p InvocationID) || [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$svc" "$info"
    done
}
if ! snapshot >"$local_dir/before"; then
    printf 'HOST_PLAN=BLOCKED\n'
    exit 0
fi
rc=0
sudo -n /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$src_root:$src_root/src" /usr/bin/python3 -B -P \
    -m docs.helpers.xray_restart_sections --rotation-preflight \
    >"$local_dir/plan.json" 2>"$local_dir/plan.err" || rc=$?
if snapshot >"$local_dir/after" && cmp -s -- "$local_dir/before" "$local_dir/after"; then
    printf 'HOST_STABILITY=MATCH HOST_PLAN_RC=%s\n' "$rc"
else
    printf 'HOST_STABILITY=CHANGED HOST_PLAN_RC=%s\n' "$rc"
fi
~~~

При стабильном снимке укажите состояние согласования и количество мостов. При `rotation.reason=null` ожидается пустой список `reconciled_restart_reasons` и непересекающиеся старые и новые порты. Сохраните количество API-замен. Отдельно укажите `baseline_restart_reasons`. Если результат содержит причину отказа, перенесите её в отчёт вместе с названиями известных секций. Диагностика использует текущий состав мостов и не подтверждает доступность серверов, подготовку нового состава или применение на шлюзе.

## D. Отчёт

После выключения VM повторно сверьте SHA-256 исходного диска по accepted-image.sha256. Опубликуйте `docs/reports/<UTC>_p1-xray-reconcile-rotation-preflight.md` с SHA карточки, кандидата, родителя и предыдущего отчёта, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, PROJECTION, GENERATIONS, DIFF, HOST_PLAN и HOST_STABILITY. Приведите только состояния, счётчики и обезличенные причины. Рабочий запуск Xray остаётся в согласованном окне. [ТЗ рабочего окна GUI](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
