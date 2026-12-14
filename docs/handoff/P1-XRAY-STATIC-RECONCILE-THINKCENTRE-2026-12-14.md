# ThinkCentre · P1 · Репетиция согласования статических секций Xray

Flash, проверьте подготовку отдельного шага Xray после подтверждённых расхождений в `metrics`, основных входах и основных выходах. В памяти план переводит локальные метрики на Unix-сокет XGW и обновляет существующие встроенные выходы. Он сохраняет теги, порядок и адреса мостов, правила пользовательской маршрутизации и входы перехвата. Остаток выводится отдельным списком. [Отчёт проекции рабочего Xray](https://github.com/1521572-lang/xgw/blob/6a8bea08ce1688359667d164a335f9221a10b415/docs/reports/2026-12-14T1105Z_p1-xray-restart-sections.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-static-reconcile-2026-12-14-5d700a3b` |
| Кандидат | `5d700a3b3afe5859c25c86732f58bf4bf54eb961` |
| Родитель и предок бандла | `dfdbeddcdc8e59c32b40d23bb40ee3b598e344ff` |
| Ветка бандла | `refs/heads/test/p1-xray-static-reconcile-20261214` |
| SHA-256 бандла | `715e05704bfa966fbe0fa8ea586d204b3d0cf5b4f0cc363fc3e0899b1f930282` |
| Принятый GUI, отдельный выпуск | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| ТЗ рабочего окна GUI | `016b08edf62320307e23fe0510636bed10fe8609` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

Из клона с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте candidate.tar и candidate.tar.sha256 в VM. Загрузите одноразовый qcow2 без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=5d700a3b3afe5859c25c86732f58bf4bf54eb961
parent=dfdbeddcdc8e59c32b40d23bb40ee3b598e344ff
ref=refs/heads/test/p1-xray-static-reconcile-20261214
card=docs/handoff/P1-XRAY-STATIC-RECONCILE-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-static-reconcile.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-static-reconcile-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 715e05704bfa966fbe0fa8ea586d204b3d0cf5b4f0cc363fc3e0899b1f930282 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-static-reconcile.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Изолированная репетиция

Укажите TEST_PY как абсолютный путь к Python с pytest, а XGW_INPUT_DIR — к входным файлам. PROJECTION 7/7. На синтетической копии проверьте переход TCP → Unix для метрик, существующие встроенные выходы, сохранение моста с тем же портом, порядка пользовательских правил и исходных входов перехвата. Произвольное правило для зарезервированного входа метрик должно давать отказ. Если расхождение входов перехвата остаётся, ожидаются `state=blocked`, `capture_change_required=true` и название секции. Старый вызов без опции сохраняет прежний формат.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-static-reconcile.XXXXXXXX)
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
run_suite PROJECTION tests/test_xray_restart_sections.py
run_suite GENERATIONS tests/test_singbox_generations.py
run_suite DIFF tests/test_diff.py
run_suite RETRY tests/test_daemon.py -k generation_prepare_failure_delays
~~~

## C. План по данным ThinkCentre

Из сверенной распаковки выполните `PYTHONPATH=.:src python3 -B -P -m docs.helpers.xray_restart_sections --reconcile`. Если конфиги доступны только root, используйте разрешённый точный запуск `sudo -n /usr/bin/env PYTHONPATH="$PWD:$PWD/src" /usr/bin/python3 -B -P -m docs.helpers.xray_restart_sections --reconcile`. При INPUTS_CHANGED один раз повторите чтение после очередного шага. При невозможности чтения отметьте HOST_RECONCILE=BLOCKED и сохраните результаты B.

Значение `state=staged` означает, что статическая проекция совпала после подготовки в памяти. Это результат планирования отдельного шага до живого окна. При `blocked` зафиксируйте `remaining_restart_reasons` и `capture_change_required`. При любом исходе рабочие файлы XGW и ядра остаются в текущем состоянии. Для этого задания достаточно JSON-сводки. Проверка нового конфига реальным ядром и согласование остановки относятся к отдельной приёмке.

## D. Отчёт

После остановки VM сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте docs/reports/<UTC>_p1-xray-static-reconcile.md с SHA карточки, кандидата, родителя и ТЗ рабочего окна GUI, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, PROJECTION, GENERATIONS, DIFF, RETRY и HOST_RECONCILE. Укажите остаток по секциям и необходимость согласования перехвата. В отчёт допустимы только названия секций, флаги, счётчики и коды. [ТЗ рабочего окна](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
