# ThinkCentre · P1 · Интервалы между ошибками ротации

Flash, проверьте новую сводку интервалов между ошибками сборки при ротации. Прежняя сводка показала повторные отказы подготовки sing-box и отсутствие завершённых замен. Для установленной версии измерьте интервалы в двух соседних 15-минутных выборках журнала. Этот замер нужен как база для сравнения после согласованного обновления. [Последняя готовность ThinkCentre](https://github.com/1521572-lang/xgw/blob/d7bd6cfd2362e70a7abd73816e6875f02358372f/docs/reports/2026-12-15T1416Z_p1-gui-live-window-b66c9e45-preflight.md) · [Предыдущие счётчики ротации](https://github.com/1521572-lang/xgw/blob/40138b614cf4fa07232841854a3ea55e1e6f23ed/docs/reports/2026-12-15T0654Z_p1-gui-rotation-recent.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-journal-spacing-2026-12-15-4cec64fa` |
| Последний отчёт очереди | `d7bd6cfd2362e70a7abd73816e6875f02358372f` |
| Кандидат диагностики | `4cec64faa19cfc13f040f62c2ee16aecead35c47` |
| Родитель и предок бандла | `46d837e45951db68781fdb3a086812eda0f8202e` |
| Ветка бандла | `refs/heads/test/p1-rotation-journal-spacing-20261215` |
| SHA-256 бандла | `6b12af63297bfbe40a33001798bb2b7c3303b3323396fdc03afe14cd3a4c71fd` |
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
code=4cec64faa19cfc13f040f62c2ee16aecead35c47
parent=46d837e45951db68781fdb3a086812eda0f8202e
report=d7bd6cfd2362e70a7abd73816e6875f02358372f
ref=refs/heads/test/p1-rotation-journal-spacing-20261215
card=docs/handoff/P1-ROTATION-JOURNAL-SPACING-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-rotation-journal-spacing.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-rotation-spacing.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 6b12af63297bfbe40a33001798bb2b7c3303b3323396fdc03afe14cd3a4c71fd "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/rotation_journal.py tests/test_rotation_journal.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-spacing.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Изолированная проверка

Запускайте проверки от обычного пользователя без сетевого адаптера. Ожидаются 10 проверок `JOURNAL` и 19 проверок `RUNTIME`. Подтвердите границу 60 секунд, привязку монотонного времени к одной загрузке, обработку отсутствующих и переставленных меток, исключение чужих записей и сохранение прежнего JSON без флага.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-rotation-spacing.XXXXXXXX)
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

## C. Два интервала на ThinkCentre

Из той же сверенной распаковки выполните чтения обычным пользователем. Если конфигурация доступа к журналу требует привилегий, допустим ранее разрешённый `sudo -n journalctl` для той же команды чтения. При смене `InvocationID`, ошибке чтения, пустой выборке или неполном покрытии укажите ограничение. Отметьте, если текущий запуск демона начался внутри анализируемого периода. Сравните счётчики попыток, причин отказа, завершённых замен и исходов применения. Счётчики описывают наблюдаемые записи.

~~~bash
host=$(mktemp -d /var/tmp/xgw-rotation-spacing-host.XXXXXXXX)
mkdir -m 700 -- "$host/source"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
tar -xf "$pin_dir/candidate.tar" -C "$host/source"
cd "$host/source"
invocation=$(systemctl show xgw.service -p InvocationID --value)
[[ "$invocation" =~ ^[0-9a-f]{32}$ && "$invocation" != 00000000000000000000000000000000 ]]
systemctl show xgw.service -p ExecMainStartTimestamp --value >"$host/daemon-start.txt"
end=$(date +%s)
middle=$((end - 900))
start=$((end - 1800))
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
    for phase in EARLIER RECENT; do
        cutoff=$end
        if [[ "$phase" == EARLIER ]]; then cutoff=$middle; fi
        summary_rc=0
        PYTHONPATH=.:src /usr/bin/python3 -B -P -m docs.helpers.rotation_journal \
            --invocation "$invocation" --window-seconds 900 --end-unix "$cutoff" --include-spacing \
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

Сопоставьте оба интервала со снимком `rotation-snapshot` при совпавшем `InvocationID`. Границы выборки задаются по UTC. Интервалы между включёнными записями измеряются по монотонным меткам одной загрузки. Укажите число сравнимых пар, число интервалов строго меньше 60 секунд, минимум и максимум в микросекундах, количество пропусков меток, смен загрузки и обратного порядка. Границу между выборками помощник не пересекает. Если пары отсутствуют, минимум и максимум равны `null`. Сопоставьте частоту с категориями отказов подготовки и числом завершённых замен. Для рабочего окна нужна отдельная приёмка. [Поля журнала systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.journal-fields.html#Address%20Fields).

## D. Завершение гостя и отчёт

После сохранения логов отправьте в гостевой консоли один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-rotation-spacing.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-rotation-journal-spacing.md` с SHA ТЗ, кандидата, родителя и бандла. Укажите итоги `PIN`, `IMAGE`, `PACKAGES`, `JOURNAL`, `RUNTIME`, `EARLIER`, `RECENT`, `SNAPSHOT`, `INVOCATION`, `APPLY` и `SHUTDOWN`. Включите только агрегаты из `rotation_build_error_spacing`, фиксированные категории отказов, число завершённых замен и состояние шлюза. Исходный журнал, идентификаторы запуска и загрузки и параметры шлюза сохраните локально.
