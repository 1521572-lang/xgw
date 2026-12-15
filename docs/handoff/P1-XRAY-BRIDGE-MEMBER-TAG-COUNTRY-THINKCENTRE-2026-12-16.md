# ThinkCentre · P1 · Сопоставление участников Xray при совпадении префиксов

Flash, проверьте сопоставление участников по коду страны из тега, когда краткому префиксу соответствуют несколько записей. Код страны разбирается из сохранённых имён тем же способом, что при построении тега. Для выбора из нескольких записей страны всех вариантов должны быть известны, а совпадение со страной тега должно быть единственным. После тестов в Ubuntu 24.04 VM снимите свежую автоматическую проекцию на ThinkCentre только чтениями. Ранее были два неоднозначных участника и три без совпадений. На шлюзе зафиксируйте `APPLY=SKIPPED`. [Предыдущий расчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/686ff248ae5cef08a15df32b707ec803b7a28aa9/docs/reports/2026-12-15T2137Z_p1-xray-bridge-member-resolution.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-bridge-member-tag-country-2026-12-16-2faf437c` |
| Последний отчёт очереди | `686ff248ae5cef08a15df32b707ec803b7a28aa9` |
| Кандидат диагностики | `2faf437c73c0ba8eb6b50204a3de7be418885301` |
| Родитель и предок бандла | `ff7e94481b0d202290ff369721dda1d8794cbd73` |
| Ветка бандла | `refs/heads/codex/xray-bridge-member-tag-country-20261216` |
| SHA-256 бандла | `381ce3a35ee149e2de470f27b7017d9d19914a637e7a78a2bdc134652d02daa0` |
| SHA-256 candidate.tar | `b12437f8f135ac772c0ea333f54eeabd37434c43751bf8f5b042162751538e69` |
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
code=2faf437c73c0ba8eb6b50204a3de7be418885301
parent=ff7e94481b0d202290ff369721dda1d8794cbd73
report=686ff248ae5cef08a15df32b707ec803b7a28aa9
ref=refs/heads/codex/xray-bridge-member-tag-country-20261216
card=docs/handoff/P1-XRAY-BRIDGE-MEMBER-TAG-COUNTRY-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-bridge-member-tag-country.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-bridge-member-tag-country.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 381ce3a35ee149e2de470f27b7017d9d19914a637e7a78a2bdc134652d02daa0 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' src/xgw/engine.py tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' b12437f8f135ac772c0ea333f54eeabd37434c43751bf8f5b042162751538e69 candidate.tar >"$pin_dir/candidate.tar.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
(cd "$pin_dir" && sha256sum parent.tar >parent.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-bridge-member-tag-country.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в отдельной VM

Запускайте проверки от обычного пользователя без сетевого адаптера. На родителе ожидается один функциональный отказ из четырёх сценариев: при двух известных кодах страны программа оставляет неоднозначным участника с единственным совпадением по коду из тега. Три остальных случая должны пройти. На кандидате ожидаются `PROJECTION=71`, `GENERATIONS=92`, `DIFF=12` и `RUNTIME=44`. Сверьте результат автоматической проекции и прямого выбора мостов. При одинаковой стране, неизвестной стране или отсутствующем имени неоднозначность сохраняется. Тестовые поля `endpoint_country` дают обратный результат и подтверждают выбор по имени. Проверьте прежний формат обычного `singbox preview` и отсутствие имён и адресов в выводе проекции. Проверку синтаксиса настоящим Xray покрывает ранее принятая репетиция.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-bridge-member-tag-country.XXXXXXXX)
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
    -k uses_tag_country_for_prefix_collisions || parent_rc=$?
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
host=$(mktemp -d /var/tmp/xgw-xray-bridge-member-tag-country-host.XXXXXXXX)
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

При стабильном запуске приведите `bridge_admission` и `bridge_unresolved_reasons`. Сверьте сумму причин с `unresolved`, отметьте число подготовленных прямых мостов и возможных API-замен после согласования. Сравните с прошлым снимком, где были 3 отсутствующих совпадения, 2 неоднозначных и 0 подготовленных прямых мостов. Отдельно укажите время и состояние свежего снимка. Предыдущий отчёт относится к другому времени, поэтому разница в счётчиках сама по себе не подтверждает, какие записи изменились. Имена, префиксы, параметры серверов и файлы инвентаря сохраните локально.

## D. Завершение гостя и отчёт

После сохранения логов отправьте в гостевой консоли один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-bridge-member-tag-country.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-xray-bridge-member-tag-country.md` с SHA отчёта, карточки и кандидата, SHA-256 бандла и candidate.tar. Укажите итоги `PIN`, `IMAGE`, `PACKAGES`, `PARENT`, `PROJECTION`, `GENERATIONS`, `DIFF`, `RUNTIME`, `HOST_PLAN`, `SNAPSHOT`, `INVOCATION`, `APPLY` и `SHUTDOWN`. Включите только агрегаты и фиксированные причины. Исходные конфигурации, идентификаторы запуска и параметры шлюза сохраните локально.
