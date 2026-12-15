# ThinkCentre · P1 · Сверка файла после рабочего окна Xray

Flash, проверьте новую команду чтения `--verify-window-result` для уже подготовленной приватной пары Xray. Она сообщает, совпадает ли текущий файл побайтно с кандидатом или исходной копией, и указывает настроенный транспорт метрик. Файл с другим содержимым, незавершённое применение и изменение файла во время чтения должны приводить к отказу. Проверьте функцию на синтетической паре и после реального применения и отката только в одноразовой VM. [Последняя готовность GUI](https://github.com/1521572-lang/xgw/blob/b4a5f57817d075cef39bb729c41e63432b3e7621/docs/reports/2026-12-15T0849Z_p1-gui-live-window-a051a30d-preflight.md) · [Рабочее окно Xray](https://github.com/1521572-lang/xgw/blob/06428b903672588a6265b7024370d2b29691e0d8/docs/handoff/P1-XRAY-RECONCILE-LIVE-WINDOW-THINKCENTRE-2026-12-14.md#d-отдельное-согласованное-окно).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-window-result-2026-12-15-8e86abea` |
| Последний отчёт очереди | `b4a5f57817d075cef39bb729c41e63432b3e7621` |
| Кандидат диагностики | `8e86abea0137c5af2e15f399747e1019e3cd1615` |
| Родитель и предок бандла | `cbbc3487dd47d07af86b462c883e6d8b22b7d45f` |
| Ветка бандла | `refs/heads/test/p1-xray-window-result-20261215` |
| SHA-256 бандла | `d8b001fd26c7ed71ec4e5e6ca8a0b94e5c08edbe24dd12d0e1b9be80a15dffac` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `candidate.tar.sha256` и ранее принятый комплект Xray локальным диском в одноразовую Ubuntu 24.04 VM. Для гостя сохраните последовательный журнал с начала запуска.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=8e86abea0137c5af2e15f399747e1019e3cd1615
parent=cbbc3487dd47d07af86b462c883e6d8b22b7d45f
report=b4a5f57817d075cef39bb729c41e63432b3e7621
ref=refs/heads/test/p1-xray-window-result-20261215
card=docs/handoff/P1-XRAY-WINDOW-RESULT-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-xray-window-result.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-result.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' d8b001fd26c7ed71ec4e5e6ca8a0b94e5c08edbe24dd12d0e1b9be80a15dffac "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py tests/test_api_integration.py \
    tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-window-result.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Модель и реальный процесс в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. В `RESULT` ожидаются семь случаев: точное совпадение обоих файлов, два отказа при смене форматирования, два отказа при признаках незавершённой операции и обнаружение замены файла во время чтения. `PROJECTION` проверяет прежние чтения и проекцию. `RUNTIME` повторяет шесть сценариев на принятом Xray: пять сценариев применения и отката и локальный HTTPS. Для успешного применения ожидаются `candidate` и `unix`, после точного возврата — `baseline` и `tcp`. Настроенный транспорт проверяйте отдельно от ответа метрик, который подтверждается существующими проверками реального процесса.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-window-result.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/root"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
run_suite() (
    phase=$1
    shift
    cd "$work/candidate"
    timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        XGW_XRAY_BIN="${xray_bin:-}" XRAY_LOCATION_ASSET="${xray_assets:-}" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$TEST_PY" -B -P -m pytest -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
run_suite RESULT tests/test_xray_restart_sections.py -k verify_window_result || printf 'RESULT RC=%s\n' "$?"
run_suite PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts' \
    || printf 'PROJECTION RC=%s\n' "$?"
if [[ "${XGW_XRAY_BIN:-}" = /* && -x "$XGW_XRAY_BIN" && "${XRAY_LOCATION_ASSET:-}" = /* ]] &&
    printf '%s  %s\n' \
        e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d "$XGW_XRAY_BIN" \
        283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4 "$XRAY_LOCATION_ASSET/geoip.dat" \
        daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7 "$XRAY_LOCATION_ASSET/geosite.dat" |
    sha256sum --strict --status -c -; then
    xray_bin=$XGW_XRAY_BIN
    xray_assets=$XRAY_LOCATION_ASSET
    "$xray_bin" version
    printf 'XRAY_ASSETS=PASS\n'
    run_suite RUNTIME \
        tests/test_api_integration.py::test_xray_metrics_migration_restart_and_rollback \
        tests/test_api_integration.py::test_window_https_uses_applied_xray_ingress \
        || printf 'RUNTIME RC=%s\n' "$?"
else
    printf 'XRAY_ASSETS=BLOCKED RUNTIME=BLOCKED\n'
fi
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-window-result.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-xray-window-result.md` с SHA ТЗ, кандидата, родителя и бандла, итогами `PIN`, `IMAGE`, `PACKAGES`, `RESULT`, `PROJECTION`, `XRAY_ASSETS`, `RUNTIME` и `SHUTDOWN`. Укажите результат чтения после применения и после отката, реакцию на дрейф файла и незавершённую операцию. Сохраните локально логи и пары конфигураций. Рабочий шлюз вне проверки.
