# ThinkCentre · P1 · Проверка комплекта Xray перед рабочим окном

Flash, подготовьте новый приватный комплект Xray и сверьте его со свежей конфигурацией ThinkCentre. Хеши манифеста, исходные байты, новая проекция и признаки незавершённых операций проверяются отдельно. На предыдущем этапе 139 проверок и два прохода стенда подтвердили передачу через старый и новый слоты sing-box и сохранение процесса Xray при переключении через API. [Отчёт репетиции](https://github.com/1521572-lang/xgw/blob/ddc5e8aa815bcc2fb14aac64f3f1ffcf99b52c72/docs/reports/2026-12-14T1342Z_p1-xray-reconcile-spare-handoff.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-reconcile-window-preflight-2026-12-14-58775d9b` |
| Кандидат | `58775d9b46bb071d2ac6bdd16dcc034fc5074129` |
| Родитель и предок бандла | `36bbe011aa0745bcf67c65eaf2c99d0d2f6b0da5` |
| Ветка бандла | `refs/heads/test/p1-xray-reconcile-window-preflight-20261214` |
| SHA-256 бандла | `21aadfedb3301583f532cc59c3df7ee67c1a06a4368c2a7d8b5e0e9cf0e93cf8` |
| Предыдущий отчёт | `ddc5e8aa815bcc2fb14aac64f3f1ffcf99b52c72` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте кандидат и манифест локальным диском в одноразовую Noble VM без сетевого адаптера (`-nic none`). Этот же архив используется для диагностики на ThinkCentre.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=58775d9b46bb071d2ac6bdd16dcc034fc5074129
parent=36bbe011aa0745bcf67c65eaf2c99d0d2f6b0da5
report=ddc5e8aa815bcc2fb14aac64f3f1ffcf99b52c72
ref=refs/heads/test/p1-xray-reconcile-window-preflight-20261214
card=docs/handoff/P1-XRAY-RECONCILE-WINDOW-PREFLIGHT-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-reconcile-window-preflight.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-window-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 21aadfedb3301583f532cc59c3df7ee67c1a06a4368c2a7d8b5e0e9cf0e93cf8 "$pin_dir/code.bundle" | sha256sum --strict -c -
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
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-window.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Проверки в Noble VM

Задайте абсолютный TEST_PY (Python с pytest) и XGW_INPUT_DIR (архив). Ожидаются 33 проверки PROJECTION, 92 GENERATIONS, 35 APPLIER и 12 DIFF в отдельных процессах. PROJECTION проверяет точный возврат исходных байтов, обнаружение правки даже с пересчитанным манифестом, режимы доступа, отказ при незавершённом применении и изменение признака во время чтения.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-window.XXXXXXXX)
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
run_suite APPLIER tests/test_applier.py
run_suite DIFF tests/test_diff.py
~~~

## C. Чтение свежего снимка на ThinkCentre

Задайте XGW_INPUT_DIR как абсолютный путь к локальному каталогу архива из фазы A. Экспорт создаёт файлы только в новом приватном каталоге. При `INPUTS_CHANGED`, `BASELINE_CHANGED` или одновременной смене файлов либо процессов повторите один раз с новой папкой. При недоступных правах укажите HOST_PAIR=BLOCKED. Конфигурации, хеши и вывод системных команд остаются на ThinkCentre.

~~~bash
set -euo pipefail
umask 077
[[ "${XGW_INPUT_DIR:?}" = /* ]]
local_dir=$(mktemp -d /var/tmp/xgw-xray-window-read.XXXXXXXX)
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
run_check() {
    sudo -n /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH="$src_root:$src_root/src" /usr/bin/python3 -B -P \
        -m docs.helpers.xray_restart_sections "$@"
}
if ! snapshot >"$local_dir/before" || ! private=$(sudo -n mktemp -d /var/tmp/xgw-xray-window-pair.XXXXXXXX); then
    printf 'HOST_PAIR=BLOCKED APPLY=SKIPPED\n'
    exit 0
fi
if run_check --export-rehearsal "$private/pair" >"$local_dir/export.json" 2>"$local_dir/export.err"; then
    verify_rc=0
    run_check --verify-rehearsal "$private/pair" >"$local_dir/verify.json" 2>"$local_dir/verify.err" ||
        verify_rc=$?
    printf 'HOST_EXPORT=PASS HOST_VERIFY_RC=%s\n' "$verify_rc"
else
    printf 'HOST_EXPORT=BLOCKED HOST_VERIFY=SKIPPED\n'
fi
if snapshot >"$local_dir/after" && cmp -s -- "$local_dir/before" "$local_dir/after"; then
    printf 'HOST_STABILITY=MATCH APPLY=SKIPPED\n'
else
    printf 'HOST_STABILITY=CHANGED APPLY=SKIPPED\n'
fi
~~~

При стабильном снимке укажите `state`, состояние согласования и фиксированные названия оставшихся секций. Если конкретный блокирующий признак найден, перенесите в отчёт ровно его код. Успешная сверка подтверждает комплект в момент чтения. Рабочий запуск выполняется в отдельном согласованном окне со свежей сверкой и доступом к местной консоли. Установка GUI относится к своему окну. [ТЗ рабочего окна GUI](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).

## D. Отчёт

После выключения VM повторно сверьте SHA-256 исходного диска по accepted-image.sha256. Опубликуйте `docs/reports/<UTC>_p1-xray-reconcile-window-preflight.md` с SHA карточки, кандидата, родителя и предыдущего отчёта, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, PROJECTION, GENERATIONS, APPLIER, DIFF, HOST_EXPORT, HOST_VERIFY, HOST_STABILITY и APPLY. В отчёт идут состояния, счётчики и фиксированные коды причин.
