# ThinkCentre · P1 · Причины несопоставленных участников Xray

Flash, проверьте новую сводку причин, по которым участники Xray не сопоставились с локальным инвентарём. Предыдущий свежий расчёт дал `unresolved=5` из пяти участников при двух возможных API-заменах запасных мостов после согласования. После проверки в Ubuntu 24.04 VM снимите свежую автоматическую проекцию и сверьте сумму счётчиков с `unresolved`. На шлюзе зафиксируйте `APPLY=SKIPPED`. [Предыдущий расчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/5ef5a3e71e92c9d22ab46ba6fe1ef0ea665c755c/docs/reports/2026-12-15T2116Z_p1-xray-rotation-input-stability.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-bridge-member-resolution-2026-12-16-fb8cedb0` |
| Последний отчёт очереди | `5ef5a3e71e92c9d22ab46ba6fe1ef0ea665c755c` |
| Кандидат диагностики | `fb8cedb0457931951162caedc6a1dd7712399de5` |
| Родитель и предок бандла | `a758579e471bb84eb6dc890c263bb73e039b8280` |
| Ветка бандла | `refs/heads/codex/xray-bridge-member-resolution-20261216` |
| SHA-256 бандла | `9c25a04ee9997e2d3f1016e7b92d803c6e9767861d26180fd448cbf7ce72b5c3` |
| SHA-256 candidate.tar | `e12b078949e3167f4fbb3eb60b740521ff267ccaff65c4ec572278992236cf1e` |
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
code=fb8cedb0457931951162caedc6a1dd7712399de5
parent=a758579e471bb84eb6dc890c263bb73e039b8280
report=5ef5a3e71e92c9d22ab46ba6fe1ef0ea665c755c
ref=refs/heads/codex/xray-bridge-member-resolution-20261216
card=docs/handoff/P1-XRAY-BRIDGE-MEMBER-RESOLUTION-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-bridge-member-resolution.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-bridge-member-resolution.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 9c25a04ee9997e2d3f1016e7b92d803c6e9767861d26180fd448cbf7ce72b5c3 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py src/xgw/engine.py tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' e12b078949e3167f4fbb3eb60b740521ff267ccaff65c4ec572278992236cf1e candidate.tar >"$pin_dir/candidate.tar.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
(cd "$pin_dir" && sha256sum parent.tar >parent.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-bridge-member-resolution.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в отдельной VM

Запускайте проверки от обычного пользователя без сетевого адаптера. На родителе ожидаются два расхождения из-за отсутствующего поля `bridge_unresolved_reasons`. На кандидате сценарий с пятью участниками должен дать 2 повтора префикса, 2 отсутствующих совпадения и 1 неоднозначное совпадение. Запись запасного сервера в счётчик участников не входит. При отсутствии читаемого инвентаря поле равно `null`. В полных группах ожидаются `PROJECTION=67`, `GENERATIONS=92`, `DIFF=12` и `RUNTIME=44`. Группа `GENERATIONS` проверяет прежний формат обычного `singbox preview` и поведение выбора мостов. Для проекции используется синтетический сценарий, проверку синтаксиса настоящим Xray покрывает ранее принятая репетиция.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-bridge-member-resolution.XXXXXXXX)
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
    -k 'reports_unresolved_member_counts or rejects_spare_port_missing_from_singbox' || parent_rc=$?
printf 'PARENT RC=%s\n' "$parent_rc"
run_suite PROJECTION candidate tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts' \
    || printf 'PROJECTION RC=%s\n' "$?"
run_suite GENERATIONS candidate tests/test_singbox_generations.py || printf 'GENERATIONS RC=%s\n' "$?"
run_suite DIFF candidate tests/test_diff.py || printf 'DIFF RC=%s\n' "$?"
run_suite RUNTIME candidate tests/test_install_code_runtime.py || printf 'RUNTIME RC=%s\n' "$?"
~~~

## C. Чтения ThinkCentre

Сверьте хеш и распакуйте исходники в отдельный пользовательский каталог. Снимите предварительный статус ротации и автоматическую проекцию. Если обычному пользователю недоступны применённые файлы, повторите то же чтение через ранее использованный `sudo -n` при наличии доступа. Зафиксируйте код `INPUTS_CHANGED` отдельно от отказа чтения, не выводя частные файлы или stderr произвольной команды в отчёт. Сохраните локально признаки стабильности запуска демона до и после чтений. При смене запуска отметьте, что снимок и план нельзя сопоставить.

~~~bash
set -euo pipefail
umask 077
host=$(mktemp -d /var/tmp/xgw-xray-bridge-member-resolution-host.XXXXXXXX)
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

При стабильном запуске приведите `bridge_admission` и `bridge_unresolved_reasons`: `duplicate_applied_prefix` учитывает каждый участник с повторяющимся префиксом, `missing_inventory_match` — участника без совпадений, `ambiguous_inventory_prefix` — участника с несколькими совпадениями. Сверьте сумму с общим `unresolved`. Если весь инвентарь недоступен, укажите отсутствие данных. Сопоставьте итог с последним снимком и прежним значением 5 из 5. Отдельно укажите число возможных API-замен после согласования и число уже подготовленных прямых мостов. Имена, префиксы, параметры серверов и файлы инвентаря сохраните локально.

## D. Завершение гостя и отчёт

После сохранения логов отправьте в гостевой консоли один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-bridge-member-resolution.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-xray-bridge-member-resolution.md` с SHA отчёта, карточки и кандидата, SHA-256 бандла и candidate.tar. Укажите итоги `PIN`, `IMAGE`, `PACKAGES`, `PARENT`, `PROJECTION`, `GENERATIONS`, `DIFF`, `RUNTIME`, `HOST_PLAN`, `SNAPSHOT`, `INVOCATION`, `APPLY` и `SHUTDOWN`. Включите только агрегаты и фиксированные причины. Исходные конфигурации, идентификаторы запуска и параметры шлюза сохраните локально.
