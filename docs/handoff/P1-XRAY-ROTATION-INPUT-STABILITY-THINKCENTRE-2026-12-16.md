# ThinkCentre · P1 · Согласованность исходных файлов при расчёте плана ротации Xray

Flash, проверьте, что ручная и автоматическая проекции отклоняют результат, если исходные файлы успели измениться после построения модели. После прогона в Ubuntu 24.04 VM снимите свежую проекцию на ThinkCentre только чтениями. Сравните с последней принятой моделью, которая показывала `metrics`, общие `inbounds` и `outbounds` до согласования и пустой список причин после него. Свяжите результат с наблюдаемым `DEGRADED`. На шлюзе зафиксируйте `APPLY=SKIPPED`. [Последняя готовность ThinkCentre](https://github.com/1521572-lang/xgw/blob/ad50b5acec57e8536ee4c1f72b0c4de3d7b38949/docs/reports/2026-12-15T2057Z_p1-gui-live-window-fdc9174d-preflight.md) · [Принятая модель согласования](https://github.com/1521572-lang/xgw/blob/1a3c9361f518be4de8d1a4e9e3066bbdb1466646/docs/reports/2026-12-14T1317Z_p1-xray-reconcile-auto-rotation.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-rotation-input-stability-2026-12-16-68a687e4` |
| Последний отчёт очереди | `ad50b5acec57e8536ee4c1f72b0c4de3d7b38949` |
| Кандидат диагностики | `68a687e484b3c45e9cfcbb4bd99644ab6ad38d66` |
| Родитель и предок бандла | `1c26a8ea173f0ad845d64d1c9ac52439fdd8d5e8` |
| Ветка бандла | `refs/heads/codex/xray-rotation-input-stability-20261216` |
| SHA-256 бандла | `2caab9f182c17fa202d796055f16dca95b7dabbf4a20e2815494902d68e1218f` |
| SHA-256 candidate.tar | `6e1ae12526b75f171580ef4d59ad996493826d5ade7b4490d36fa040ff28d4e6` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `candidate.tar.sha256`, `parent.tar` и `parent.tar.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. Для гостя сохраните последовательный журнал с начала запуска.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=68a687e484b3c45e9cfcbb4bd99644ab6ad38d66
parent=1c26a8ea173f0ad845d64d1c9ac52439fdd8d5e8
report=ad50b5acec57e8536ee4c1f72b0c4de3d7b38949
ref=refs/heads/codex/xray-rotation-input-stability-20261216
card=docs/handoff/P1-XRAY-ROTATION-INPUT-STABILITY-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-rotation-input-stability.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-rotation-input-stability.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 2caab9f182c17fa202d796055f16dca95b7dabbf4a20e2815494902d68e1218f "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' 6e1ae12526b75f171580ef4d59ad996493826d5ade7b4490d36fa040ff28d4e6 candidate.tar >"$pin_dir/candidate.tar.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
(cd "$pin_dir" && sha256sum parent.tar >parent.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-rotation-input-stability.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в отдельной VM

Запускайте проверки от обычного пользователя без сетевого адаптера. На родителе ожидаются восемь расхождений по коду выхода: оба режима публикуют план после изменения одного из четырёх исходных файлов. На кандидате этот же набор должен вернуть `INPUTS_CHANGED`, код 2 и пустой stdout. В полных группах ожидаются `PROJECTION=66`, `DIFF=12` и `RUNTIME=44`. Сценарий проверки синтаксиса настоящим Xray оставлен в предыдущей принятой репетиции. В этой фазе используются синтетические настройки и файлы.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-rotation-input-stability.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256 parent.tar.sha256)
for tree in parent candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
cp "$work/candidate/tests/test_xray_restart_sections.py" "$work/parent/tests/"
run_suite() (
    phase=$1
    tree=$2
    shift 2
    cd "$work/$tree"
    timeout -k 15s 12m env PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
parent_rc=0
run_suite PARENT parent tests/test_xray_restart_sections.py \
    -k rejects_late_projection_input_changes || parent_rc=$?
printf 'PARENT RC=%s\n' "$parent_rc"
run_suite PROJECTION candidate tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts' \
    || printf 'PROJECTION RC=%s\n' "$?"
run_suite DIFF candidate tests/test_diff.py || printf 'DIFF RC=%s\n' "$?"
run_suite RUNTIME candidate tests/test_install_code_runtime.py || printf 'RUNTIME RC=%s\n' "$?"
~~~

## C. Чтения ThinkCentre

Сверьте хеш и распакуйте исходники в отдельный пользовательский каталог. Снимите предварительный статус ротации и автоматическую проекцию. Если обычному пользователю недоступны применённые файлы, повторите то же чтение через ранее использованный `sudo -n` при наличии доступа. Зафиксируйте код `INPUTS_CHANGED` отдельно от отказа чтения, не выводя частные файлы или stderr произвольной команды в отчёт. Сохраните локально признаки стабильности запуска демона до и после чтений. При смене запуска отметьте, что снимок и план нельзя сопоставить.

~~~bash
set -euo pipefail
umask 077
host=$(mktemp -d /var/tmp/xgw-xray-rotation-input-stability-host.XXXXXXXX)
mkdir -m 700 -- "$host/source"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
tar -xf "$pin_dir/candidate.tar" -C "$host/source"
host_env=(/usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8
    PYTHONPATH="$host/source:$host/source/src" /usr/bin/python3 -B -P)
before=$(systemctl show xgw.service -p InvocationID --value)
[[ "$before" =~ ^[0-9a-f]{32}$ && "$before" != 00000000000000000000000000000000 ]]
snapshot_rc=0
"${host_env[@]}" -m docs.helpers.install_code_runtime rotation-snapshot \
    >"$host/SNAPSHOT.json" 2>"$host/SNAPSHOT.stderr" || snapshot_rc=$?
printf 'SNAPSHOT RC=%s\n' "$snapshot_rc"
plan=(-m docs.helpers.xray_restart_sections --automatic-rotation-preflight)
plan_rc=0
"${host_env[@]}" "${plan[@]}" >"$host/PLAN.json" 2>"$host/PLAN.stderr" || plan_rc=$?
if [[ "$plan_rc" -ne 0 ]] && rg -qx 'XRAY_CONFIG_UNREADABLE|XRAY_PROJECTION_UNAVAILABLE|SINGBOX_CONFIG_UNREADABLE' "$host/PLAN.stderr"; then
    plan_rc=0
    sudo -n "${host_env[@]}" "${plan[@]}" >"$host/PLAN.json" 2>"$host/PLAN.stderr" || plan_rc=$?
fi
if [[ "$plan_rc" -eq 0 ]]; then
    printf 'HOST_PLAN=READ RC=0\n'
elif rg -qx INPUTS_CHANGED "$host/PLAN.stderr"; then
    printf 'HOST_PLAN=INPUTS_CHANGED RC=%s\n' "$plan_rc"
else
    printf 'HOST_PLAN=BLOCKED RC=%s\n' "$plan_rc"
fi
after=$(systemctl show xgw.service -p InvocationID --value)
if [[ "$before" == "$after" ]]; then
    printf 'INVOCATION=MATCH\n'
else
    printf 'INVOCATION=CHANGED\n'
fi
printf 'APPLY=SKIPPED\n'
~~~

При стабильном запуске приведите `reconcile.state`, причины ручного и автоматического планов, `baseline_restart_reasons`, `reconciled_restart_reasons`, количество замен через API и признак непересечения портов. Сопоставьте со свежестью снимка, состоянием шлюза и количеством отвечающих участников. Это результат расчёта на свежих входах. Исторический журнал относится к другим моментам наблюдения.

## D. Завершение гостя и отчёт

После сохранения логов отправьте в гостевой консоли один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-rotation-input-stability.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-xray-rotation-input-stability.md` с SHA отчёта, карточки и кандидата, SHA-256 бандла и candidate.tar. Укажите итоги `PIN`, `IMAGE`, `PACKAGES`, `PARENT`, `PROJECTION`, `DIFF`, `RUNTIME`, `HOST_PLAN`, `SNAPSHOT`, `INVOCATION`, `APPLY` и `SHUTDOWN`. Включите только агрегаты и фиксированные причины. Исходные конфигурации, идентификаторы запуска и параметры шлюза сохраните локально.
