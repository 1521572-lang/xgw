# ThinkCentre · P1 · Возраст последних событий ротации

Flash, сверьте журнал установленного демона за сутки и за последние 30 минут. Обе выборки заканчиваются в одну и ту же секунду. Подтвердите новый расчёт возраста событий и границ покрытия в Ubuntu 24.04 VM, затем снимите агрегаты ThinkCentre и сопоставьте их с текущим состоянием ротации. На рабочем шлюзе `APPLY=SKIPPED`. [Последняя готовность ThinkCentre](https://github.com/1521572-lang/xgw/blob/779cf3822abda185e3e9bb66a2db4c9a61b76767/docs/reports/2026-12-15T1726Z_p1-gui-window-health-after-https.md) · [Прежние наблюдения за ротацией](https://github.com/1521572-lang/xgw/blob/081f6705c09c34d2035550eccd8179459ed5966d/docs/reports/2026-12-15T1453Z_p1-rotation-journal-spacing.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-journal-event-ages-2026-12-15-24574ea0` |
| Последний отчёт очереди | `779cf3822abda185e3e9bb66a2db4c9a61b76767` |
| Кандидат диагностики | `24574ea0f0f93caf8fd930df33ca4822b0c073ce` |
| Родитель и предок бандла | `1fde5bdc73b24e5355fc95bfe2c1eaead510a7c8` |
| Ветка бандла | `refs/heads/codex/rotation-journal-event-ages-20261215` |
| SHA-256 бандла | `30aa48cca2a9b5edb9793a15492c0ea1fd7a7518c89318ae5496e3494c595184` |
| SHA-256 candidate.tar | `d1b7649230304d1640a58165a3c5d291612ed64888b0a798cac31574bb47277b` |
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
code=24574ea0f0f93caf8fd930df33ca4822b0c073ce
parent=1fde5bdc73b24e5355fc95bfe2c1eaead510a7c8
report=779cf3822abda185e3e9bb66a2db4c9a61b76767
ref=refs/heads/codex/rotation-journal-event-ages-20261215
card=docs/handoff/P1-ROTATION-JOURNAL-EVENT-AGES-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-rotation-journal-event-ages.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-rotation-event-ages.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 30aa48cca2a9b5edb9793a15492c0ea1fd7a7518c89318ae5496e3494c595184 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/rotation_journal.py tests/test_rotation_journal.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' d1b7649230304d1640a58165a3c5d291612ed64888b0a798cac31574bb47277b candidate.tar >"$pin_dir/candidate.tar.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-event-ages.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Изолированная проверка

Запускайте проверки от обычного пользователя без сетевого адаптера. Ожидаются 13 проверок `JOURNAL` и 44 проверки `RUNTIME`. Подтвердите сортировку по времени события при переставленных строках, полуоткрытые границы, отсечение чужого запуска и пустую выборку. Без нового флага формат и счётчики должны совпасть с прежними. С флагом без явных границ команда завершается кодом 2.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-rotation-event-ages.XXXXXXXX)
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
host=$(mktemp -d /var/tmp/xgw-rotation-event-ages-host.XXXXXXXX)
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
            --invocation "$invocation" --window-seconds "$seconds" --end-unix "$end" --include-spacing --include-event-ages \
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

При совпавшем `InvocationID` сопоставьте оба окна со снимком `rotation-snapshot`. Укажите количество видимых записей и возраст самых старых и новых записей в каждом окне. Отдельно приведите последнее начало сборки, ошибку сборки ротации, отказ с категорией `xray_restart_required` и завершённую замену. Возраст измеряется в микросекундах до правой границы. `null` означает отсутствие соответствующей записи в просмотренном окне. По неполному журналу оставьте вывод о событиях за границами наблюдения открытым. По возможности добавьте прежние счётчики и интервалы только как агрегаты.

## D. Завершение гостя и отчёт

После сохранения логов отправьте в гостевой консоли один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-rotation-event-ages.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-rotation-journal-event-ages.md` с SHA отчёта, карточки и кандидата, SHA-256 бандла и candidate.tar. Укажите итоги `PIN`, `IMAGE`, `PACKAGES`, `JOURNAL`, `RUNTIME`, `DAY`, `RECENT`, `SNAPSHOT`, `INVOCATION`, `APPLY` и `SHUTDOWN`. Включите только агрегаты и состояние шлюза. Исходный журнал, идентификаторы запуска и загрузки и параметры шлюза сохраните локально.
