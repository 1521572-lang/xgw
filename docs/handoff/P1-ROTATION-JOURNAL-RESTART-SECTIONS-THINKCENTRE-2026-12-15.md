# ThinkCentre · P1 · Секции Xray, требующие перезапуска при ротации

Flash, проверьте новую сводку причин `xray_restart_required` на данных предыдущего суточного замера и на свежем чтении. Сверьте фиксированные секции с причинами, которые показала принятая модель согласования Xray. Проверка не требует изменения конфигурации, запуска ротации или перезапуска служб. На рабочем шлюзе `APPLY=SKIPPED`. [Суточный замер](https://github.com/1521572-lang/xgw/blob/8353f5a82ad8c4f63228d1aacf70a8c548a81f91/docs/reports/2026-12-15T1746Z_p1-rotation-journal-event-ages.md) · [Модель согласования](https://github.com/1521572-lang/xgw/blob/1a3c9361f518be4de8d1a4e9e3066bbdb1466646/docs/reports/2026-12-14T1317Z_p1-xray-reconcile-auto-rotation.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-journal-restart-sections-2026-12-15-2b49902a` |
| Последний отчёт очереди | `8353f5a82ad8c4f63228d1aacf70a8c548a81f91` |
| Кандидат диагностики | `2b49902a8a796b4b5d5679b75427b3bf2732ef4c` |
| Родитель и предок бандла | `a91f0810170362162cc2abc4a662beeabc38a740` |
| Ветка бандла | `refs/heads/codex/rotation-journal-restart-sections-20261215` |
| SHA-256 бандла | `242369204ecd8ded30eab0384161e7a56cc1edb05fdc9b98580cf28de793b452` |
| SHA-256 candidate.tar | `9aacc601a5c49a2a664fd11219b4ae6872e55a252caa1635b1c9b78bf8b891eb` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar` и `candidate.tar.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. Для гостя сохраните последовательный журнал с начала запуска.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=2b49902a8a796b4b5d5679b75427b3bf2732ef4c
parent=a91f0810170362162cc2abc4a662beeabc38a740
report=8353f5a82ad8c4f63228d1aacf70a8c548a81f91
ref=refs/heads/codex/rotation-journal-restart-sections-20261215
card=docs/handoff/P1-ROTATION-JOURNAL-RESTART-SECTIONS-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-rotation-journal-restart-sections.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-rotation-restart-sections.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 242369204ecd8ded30eab0384161e7a56cc1edb05fdc9b98580cf28de793b452 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/rotation_journal.py tests/test_rotation_journal.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' 9aacc601a5c49a2a664fd11219b4ae6872e55a252caa1635b1c9b78bf8b891eb candidate.tar >"$pin_dir/candidate.tar.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-restart-sections.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Изолированная проверка

Запускайте проверки от обычного пользователя без сетевого адаптера. Ожидаются 16 проверок `JOURNAL` и 44 проверки `RUNTIME`. Проверьте разделение статических секций, основных входов и основных выходов, подсчёт повторённой секции один раз в записи, отсечение чужого запуска и границы времени. Запись с неизвестной частью учитывается один раз в `unclassified_records`, а распознанные секции той же записи учитываются по своим счётчикам. Сырые причины и параметры в JSON не попадают. Без нового флага сводка сохраняет прежний формат.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-rotation-restart-sections.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/src" "$work/home" "$work/runtime" "$work/root"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
bash "$work/src/docs/helpers/noble_vm_baseline.sh"
run_suite() (
    phase=$1
    shift
    cd "$work/src"
    timeout -k 15s 12m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$TEST_PY" -B -P -m pytest -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
run_suite JOURNAL tests/test_rotation_journal.py || printf 'JOURNAL RC=%s\n' "$?"
run_suite RUNTIME tests/test_install_code_runtime.py || printf 'RUNTIME RC=%s\n' "$?"
~~~

## C. Сутки и последние 30 минут на ThinkCentre

Из той же сверенной распаковки прочитайте текущий запуск демона обычным пользователем. Если конфигурация доступа к журналу требует привилегий, допустим ранее разрешённый `sudo -n journalctl` для того же чтения. Фиксируйте пустую выборку, ошибку чтения, неполное покрытие или смену `InvocationID` отдельно. Сопоставьте суточную и 30-минутную выборки из одного файла с одним временем окончания.

~~~bash
host=$(mktemp -d /var/tmp/xgw-rotation-restart-sections-host.XXXXXXXX)
mkdir -m 700 -- "$host/source"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
tar -xf "$pin_dir/candidate.tar" -C "$host/source"
cd "$host/source"
invocation=$(systemctl show xgw.service -p InvocationID --value)
[[ "$invocation" =~ ^[0-9a-f]{32}$ && "$invocation" != 00000000000000000000000000000000 ]]
systemctl show xgw.service -p ExecMainStartTimestamp --value >"$host/daemon-start.txt"
end=$(date +%s)
start=$((end - 86400))
from=$(date --utc --date="@$start" '+%Y-%m-%d %H:%M:%S UTC')
to=$(date --utc --date="@$end" '+%Y-%m-%d %H:%M:%S UTC')
journal_args=(--no-pager --boot -u xgw.service "--since=$from" "--until=$to" -o json
    "_SYSTEMD_INVOCATION_ID=$invocation")
journal_rc=0
timeout 45s journalctl "${journal_args[@]}" >"$host/journal.jsonl" 2>"$host/journal.err" \
    || journal_rc=$?
if [[ "$journal_rc" -ne 0 || ! -s "$host/journal.jsonl" ]]; then
    journal_rc=0
    timeout 45s sudo -n journalctl "${journal_args[@]}" >"$host/journal.jsonl" 2>"$host/journal.err" \
        || journal_rc=$?
fi
if [[ "$journal_rc" -eq 0 ]]; then
    for phase in DAY RECENT; do
        seconds=86400
        if [[ "$phase" == RECENT ]]; then seconds=1800; fi
        summary_rc=0
        PYTHONPATH=.:src /usr/bin/python3 -B -P -m docs.helpers.rotation_journal \
            --invocation "$invocation" --window-seconds "$seconds" --end-unix "$end" --include-spacing --include-event-ages --include-restart-sections \
            <"$host/journal.jsonl" >"$host/$phase.json" || summary_rc=$?
        printf '%s RC=%s\n' "$phase" "$summary_rc"
    done
else
    printf 'JOURNAL_HOST=BLOCKED RC=%s\n' "$journal_rc"
fi
snapshot_rc=0
PYTHONPATH=.:src /usr/bin/python3 -B -P -m docs.helpers.install_code_runtime rotation-snapshot \
    >"$host/SNAPSHOT.json" 2>"$host/snapshot.err" || snapshot_rc=$?
printf 'SNAPSHOT RC=%s\n' "$snapshot_rc"
after=$(systemctl show xgw.service -p InvocationID --value)
if [[ "$invocation" == "$after" ]]; then
    printf 'INVOCATION=MATCH\n'
else
    printf 'INVOCATION=CHANGED\n'
fi
printf 'APPLY=SKIPPED\n'
~~~

При совпавшем `InvocationID` сопоставьте оба окна со снимком `rotation-snapshot`. Если локально сохранён файл предыдущего замера, дополнительно прогоните помощник на том же файле с тем же `InvocationID` и концом суток, добавив только `--include-restart-sections`. Зафиксируйте эту сверку как `PREVIOUS`. Сравните счётчик `xray_restart_required` с прежним значением 9 169 и затем укажите `xray_restart_required_sections.counts` и `unclassified_records`. Если исходный файл недоступен, отметьте `PREVIOUS=UNAVAILABLE` и завершите свежие чтения.

Сравните наблюдаемые секции с `baseline_restart_reasons` из предыдущей модели согласования: `metrics`, общие `inbounds` и общие `outbounds`. Отдельные счётчики могут пересекаться, поскольку одна запись может относиться к нескольким секциям. Совпадение или расхождение относится к наблюдаемым записям. Укажите покрытие окон и количество завершённых замен, сохранив исходные сообщения только локально.

## D. Завершение гостя и отчёт

После сохранения логов отправьте в гостевой консоли один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-rotation-restart-sections.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-rotation-journal-restart-sections.md` с SHA отчёта, карточки и кандидата, SHA-256 бандла и candidate.tar. Укажите итоги `PIN`, `IMAGE`, `PACKAGES`, `JOURNAL`, `RUNTIME`, `DAY`, `RECENT`, `PREVIOUS`, `SNAPSHOT`, `INVOCATION`, `APPLY` и `SHUTDOWN`. Включите только агрегаты и состояние шлюза. Исходный журнал, идентификаторы запуска и загрузки и параметры шлюза сохраните локально.
