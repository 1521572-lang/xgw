# ThinkCentre · P1 · Повтор проверки сопоставления участников Xray при совпадении префиксов

Flash, повторите приёмку после исправления тестовой фикстуры. В предыдущем проходе тест ожидал одного участника, а в применённой тестовой конфигурации их было два. Теперь сценарий оставляет только проверяемого участника. Поведение сопоставления соответствует `2faf437c`. На свежем чтении предыдущего прохода два участника сопоставились, у трёх совпадений не было. Повторите проверки в одноразовой Ubuntu 24.04 VM и свежую проекцию на ThinkCentre только чтениями. На шлюзе зафиксируйте `APPLY=SKIPPED`. [Отчёт первого прохода](https://github.com/1521572-lang/xgw/blob/7db22bbc32bf7a59e1533e70209b25599086a49b/docs/reports/2026-12-15T2158Z_p1-xray-bridge-member-tag-country.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-bridge-member-tag-country-r2-2026-12-16-7e350aa8` |
| Последний отчёт очереди | `7db22bbc32bf7a59e1533e70209b25599086a49b` |
| Кандидат диагностики | `7e350aa8534ac45151d7d4a2608a1028169c0855` |
| Родитель и предок бандла | `45c84559c9fab76b70656b1f28831324764f3721` |
| Ветка бандла | `refs/heads/codex/xray-bridge-member-tag-country-r2-20261216` |
| SHA-256 бандла | `bfe1b6e166cba3ea688339fd3135e86e7fec933844408f013359c2cf32437d37` |
| SHA-256 candidate.tar | `ef7c2cd5d89d779080fcb14a5029a36851eb48107541f114e10a0ccaec185aac` |
| Контроль до исправления сопоставления | `ff7e94481b0d202290ff369721dda1d8794cbd73` |
| Реализация первого прохода | `2faf437c73c0ba8eb6b50204a3de7be418885301` |
| SHA-256 control.tar | `45db5d1a7da7229af734c8d7a0f4859b4d974b68735b887ea1338b191c7ada3d` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `candidate.tar.sha256`, `control.tar` и `control.tar.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. Для гостя сохраните последовательный журнал с начала запуска.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=7e350aa8534ac45151d7d4a2608a1028169c0855
parent=45c84559c9fab76b70656b1f28831324764f3721
control=ff7e94481b0d202290ff369721dda1d8794cbd73
first=2faf437c73c0ba8eb6b50204a3de7be418885301
report=7db22bbc32bf7a59e1533e70209b25599086a49b
ref=refs/heads/codex/xray-bridge-member-tag-country-r2-20261216
card=docs/handoff/P1-XRAY-BRIDGE-MEMBER-TAG-COUNTRY-R2-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-bridge-member-tag-country-r2.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-bridge-member-tag-country-r2.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$control" "$first" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' bfe1b6e166cba3ea688339fd3135e86e7fec933844408f013359c2cf32437d37 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" diff --exit-code "$first" "$code" -- src/xgw/engine.py
git -C "$repo" archive --format=tar -o "$pin_dir/control.tar" "$control"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' ef7c2cd5d89d779080fcb14a5029a36851eb48107541f114e10a0ccaec185aac candidate.tar >"$pin_dir/candidate.tar.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
printf '%s  %s\n' 45db5d1a7da7229af734c8d7a0f4859b4d974b68735b887ea1338b191c7ada3d control.tar >"$pin_dir/control.tar.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- control.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-bridge-member-tag-country-r2.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в отдельной VM

Запускайте проверки от обычного пользователя без сетевого адаптера. На контрольной ревизии до изменения сопоставления ожидается один функциональный отказ из четырёх сценариев: при двух известных кодах страны программа оставляет неоднозначным участника с единственным совпадением по коду из тега. Три остальных случая должны пройти. На кандидате ожидаются `PROJECTION=71`, `GENERATIONS=92`, `DIFF=12` и `RUNTIME=44`. Сверьте результат автоматической проекции и прямого выбора мостов. При одинаковой стране, неизвестной стране или отсутствующем имени неоднозначность сохраняется. Тестовые поля `endpoint_country` дают обратный результат и подтверждают выбор по имени. Проверьте прежний формат обычного `singbox preview` и отсутствие имён и адресов в выводе проекции. Проверку синтаксиса настоящим Xray покрывает ранее принятая репетиция.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-bridge-member-tag-country-r2.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256 control.tar.sha256)
for tree in control candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
cp "$work/candidate/tests/test_xray_restart_sections.py" "$work/control/tests/"
run_suite() (
    phase=$1
    tree=$2
    shift 2
    cd "$work/$tree"
    timeout -k 15s 12m env PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
control_rc=0
run_suite CONTROL control tests/test_xray_restart_sections.py \
    -k uses_tag_country_for_prefix_collisions || control_rc=$?
printf 'CONTROL RC=%s\n' "$control_rc"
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
host=$(mktemp -d /var/tmp/xgw-xray-bridge-member-tag-country-r2-host.XXXXXXXX)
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

При стабильном запуске приведите `bridge_admission` и `bridge_unresolved_reasons`. Сверьте сумму причин с `unresolved`, отметьте число подготовленных прямых мостов и возможных API-замен после согласования. Сравните с прошлым снимком, где были 3 отсутствующих совпадения, 0 неоднозначных и 2 подготовленных прямых моста. Отдельно укажите время и состояние свежего снимка. Предыдущий отчёт относится к другому времени, поэтому разница в счётчиках сама по себе не подтверждает, какие записи изменились. Имена, префиксы, параметры серверов и файлы инвентаря сохраните локально.

## D. Завершение гостя и отчёт

После сохранения логов отправьте в гостевой консоли один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-bridge-member-tag-country-r2.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-xray-bridge-member-tag-country-r2.md` с SHA отчёта, карточки и кандидата, SHA-256 бандла и candidate.tar. Укажите итоги `PIN`, `IMAGE`, `PACKAGES`, `CONTROL`, `PROJECTION`, `GENERATIONS`, `DIFF`, `RUNTIME`, `HOST_PLAN`, `SNAPSHOT`, `INVOCATION`, `APPLY` и `SHUTDOWN`. Включите только агрегаты и фиксированные причины. Исходные конфигурации, идентификаторы запуска и параметры шлюза сохраните локально.
