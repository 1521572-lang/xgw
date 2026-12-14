# ThinkCentre · P1 · Проверка автоматической ротации sing-box с запасными мостами

Flash, проверьте автоматическую подготовку поколения в конфигурации с одними запасными мостами. Предыдущий снимок показал два запасных моста в Xray и 119 настроенных в sing-box. Ручная сверка тогда завершилась с `no_active_bridge`, согласование Xray в памяти не оставило расхождений по секциям. В этой фазе сопоставьте ручной и автоматический планы для того же состава и подсчитайте участников Xray с настроенным прямым входом sing-box по локальному инвентарю. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/9dfb0f6323c9ba1654447af847fa9f86b54f7de0/docs/reports/2026-12-14T1301Z_p1-xray-reconcile-auto-rotation.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-reconcile-auto-rotation-2026-12-14-c9f2c6a4` |
| Кандидат | `c9f2c6a4ab40b6068f05cfb15a69a56ea62901b2` |
| Родитель и предок бандла | `9b1e2d1e2c6092117fcc643e92326c67c4bdf365` |
| Ветка бандла | `refs/heads/test/p1-xray-reconcile-auto-rotation-20261214` |
| SHA-256 бандла | `95c8e7ddd0ace29d7a869d183244f0e11976fb81c1bb53f129ed9e10a6099ebd` |
| Предыдущий отчёт | `9dfb0f6323c9ba1654447af847fa9f86b54f7de0` |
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
code=c9f2c6a4ab40b6068f05cfb15a69a56ea62901b2
parent=9b1e2d1e2c6092117fcc643e92326c67c4bdf365
report=9dfb0f6323c9ba1654447af847fa9f86b54f7de0
ref=refs/heads/test/p1-xray-reconcile-auto-rotation-20261214
card=docs/handoff/P1-XRAY-RECONCILE-AUTO-ROTATION-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-reconcile-auto-rotation.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-rotation-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 95c8e7ddd0ace29d7a869d183244f0e11976fb81c1bb53f129ed9e10a6099ebd "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py \
    src/xgw/apply/singbox_generation.py tests/test_singbox_generations.py \
    tests/test_xray_restart_sections.py)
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

Задайте абсолютный TEST_PY (Python с pytest) и XGW_INPUT_DIR (архив). Ожидаются 22 проверки PROJECTION, 92 GENERATIONS и 12 DIFF в отдельных процессах. PROJECTION проверяет разницу результатов ручного и автоматического планов при одних запасных мостах, отсечение несовпадающих портов, счётчики инвентаря и отказ при его смене. GENERATIONS включает ручной отказ и автоматическую подготовку с проверкой переназначенного запасного моста и штатной API-фиксацией на модели.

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

Задайте XGW_INPUT_DIR как абсолютный путь к локальному каталогу архива из фазы A. Скрипт читает настройки XGW, применённые файлы ядер и локальный инвентарь, а затем строит планы в памяти. При `INPUTS_CHANGED` или одновременной смене файлов либо процессов повторите один раз. При недоступных правах отметьте HOST_PLAN=BLOCKED. Конфигурации, инвентарь, их хеши и вывод системных команд остаются на ThinkCentre.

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
    if sudo -n /usr/bin/test -f /var/lib/xgw/inventory.json; then
        sudo -n /usr/bin/sha256sum /var/lib/xgw/inventory.json || return 1
    else
        printf 'inventory=absent\n'
    fi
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
    -m docs.helpers.xray_restart_sections --automatic-rotation-preflight \
    >"$local_dir/plan.json" 2>"$local_dir/plan.err" || rc=$?
if snapshot >"$local_dir/after" && cmp -s -- "$local_dir/before" "$local_dir/after"; then
    printf 'HOST_STABILITY=MATCH HOST_PLAN_RC=%s\n' "$rc"
else
    printf 'HOST_STABILITY=CHANGED HOST_PLAN_RC=%s\n' "$rc"
fi
~~~

При стабильном снимке укажите `rotation.reason`, `automatic_rotation.reason`, `baseline_restart_reasons` и `reconciled_restart_reasons` автоматического плана, количество мостов, признак непересечения портов и число замен через API. Из `admission.bridge_admission` укажите `total`, `unresolved`, `eligible_dual`, `prepared` или отметьте отсутствие инвентаря. Проверка описывает текущий состав и локальные данные. Рабочая проверка доступности мостов и применение относятся к согласованному окну.

## D. Отчёт

После выключения VM повторно сверьте SHA-256 исходного диска по accepted-image.sha256. Опубликуйте `docs/reports/<UTC>_p1-xray-reconcile-auto-rotation.md` с SHA карточки, кандидата, родителя и предыдущего отчёта, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, PROJECTION, GENERATIONS, DIFF, HOST_PLAN и HOST_STABILITY. Приведите только состояния, счётчики и обезличенные причины. Рабочий запуск Xray остаётся в согласованном окне. [ТЗ рабочего окна GUI](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
