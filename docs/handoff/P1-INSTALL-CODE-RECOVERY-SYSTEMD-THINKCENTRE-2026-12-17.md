# ThinkCentre · P1 · Восстановление файлов XGW с системным менеджером systemd

Закройте фазу NATIVE для принятого исправления `a4fc89c2`. На первом прогоне прошли TARGET 4/4, INSTALL 145/145 и REGRESSION 103/103. В гостевой сессии не было пользовательской шины systemd. В повторе используйте временный юнит системного менеджера в одноразовой VM Ubuntu 24.04. При восстановлении после остановки ожидается `MainPID=0`. После успешного восстановления проверяется новый PID и побайтный возврат файлов, при ошибке восстановления демон остаётся остановленным и сохраняется журнал. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/9d8742dfd971399d669446b92b6c00b5bdc6942d/docs/reports/2026-12-17T1300Z_p1-install-code-recovery-pause.md). [Каталоги системных юнитов Ubuntu 24.04](https://manpages.ubuntu.com/manpages/noble/man5/systemd.unit.5.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-install-code-recovery-systemd-2026-12-17-bd1b8a89` |
| Предыдущий отчёт очереди | `9d8742dfd971399d669446b92b6c00b5bdc6942d` |
| Исправление | `a4fc89c2c566f22049ecc80899aeadf0be95beca` |
| Кандидат с помощником | `bd1b8a89211ca0568c840e43fd005a357dcae8a3` |
| Родитель и предок бандла | `217544274abdeab8f77feaaca11cd4391eb7258f` |
| Ветка бандла | `refs/heads/codex/install-code-recovery-systemd-20261217` |
| SHA-256 бандла | `64479e037977cf7175a513c4938923c444d54b55db76d3583ba5efc2819d23f8` |
| SHA-256 candidate.tar | `904134f9450f4108f7ecaa61216aebf445c4b6ba34b7a326e53d4ce48aafb610` |
| SHA-256 списка изменённых путей | `e52cfb92ba60073a59f32f4203938779d90676b58e596c28606401ac924c8b80` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=bd1b8a89211ca0568c840e43fd005a357dcae8a3
parent=217544274abdeab8f77feaaca11cd4391eb7258f
report=9d8742dfd971399d669446b92b6c00b5bdc6942d
ref=refs/heads/codex/install-code-recovery-systemd-20261217
card=docs/handoff/P1-INSTALL-CODE-RECOVERY-SYSTEMD-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-install-code-recovery-systemd.bundle
pin_dir=$(mktemp -d /tmp/xgw-install-code-recovery-systemd-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 64479e037977cf7175a513c4938923c444d54b55db76d3583ba5efc2819d23f8 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' e52cfb92ba60073a59f32f4203938779d90676b58e596c28606401ac924c8b80 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code a4fc89c2c566f22049ecc80899aeadf0be95beca "$code" -- src tests packaging vpn_ui third_party
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 904134f9450f4108f7ecaa61216aebf445c4b6ba34b7a326e53d4ce48aafb610 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-install-code-recovery-systemd.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Добавлен только `docs/helpers/install_code_recovery_systemd.py`.

## B. Восстановление с системным менеджером в госте

На диске входов задайте XGW_INPUT_DIR. Выполните блок из обычной сессии. Для регистрации, запуска и удаления юнита нужны команды sudo внутри одноразовой VM. Юнит временный, выполняет только sleep от nobody. Все файлы XGW создаются в каталоге прогона. Для ранее пройденных контрактов приложите ссылку на первый отчёт.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(cat /proc/1/comm)" = systemd ]]
work=$(mktemp -d /var/tmp/xgw-install-code-recovery-systemd.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(
    cd "$XGW_INPUT_DIR"
    sha256sum --strict -c -- sources.sha256
)
mkdir -m 700 -- "$work/candidate" "$work/trial"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
(
    /usr/bin/systemctl --system --version | head -1
    unit="xgw-code-recovery-${work##*.}.service"
    runtime="/run/systemd/system/$unit"
    test ! -e "$runtime"
    cat >"$work/$unit" <<'UNIT'
[Unit]
Description=XGW recovery test fixture

[Service]
Type=exec
ExecStart=/usr/bin/sleep 300
User=nobody
Restart=always
NoNewPrivileges=yes
UNIT
    sudo -n /usr/bin/install -m 0644 -- "$work/$unit" "$runtime"
    cleanup() {
        local rc=$? cleanup_rc=0
        trap - EXIT
        sudo -n /usr/bin/systemctl --system stop "$unit" || cleanup_rc=1
        sudo -n /usr/bin/rm -f -- "$runtime" || cleanup_rc=1
        sudo -n /usr/bin/systemctl --system daemon-reload || cleanup_rc=1
        test ! -e "$runtime" || cleanup_rc=1
        if /usr/bin/systemctl --system is-active --quiet "$unit"; then cleanup_rc=1; fi
        if (( cleanup_rc != 0 )); then
            printf 'CLEANUP=FAIL\n'
            exit 1
        fi
        printf 'CLEANUP=PASS\n'
        exit "$rc"
    }
    trap cleanup EXIT
    sudo -n /usr/bin/systemctl --system daemon-reload
    PYTHONPATH=.:src timeout -k 5s 120s /usr/bin/python3 -B -P \
        -m docs.helpers.install_code_recovery_systemd --work "$work/trial" --unit "$unit"
    printf 'NATIVE=PASS\n'
) 2>&1 | tee "$work/NATIVE.log"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

В NATIVE ожидаются RESUME и DEFER. Оба должны зафиксировать остановку до переименования. В RESUME подтверждаются новый PID, совпадение файлов и режимов и удаление журнала. В DEFER сохранены журнал и резерв, служба остаётся остановленной. При отказе sudo запишите конкретную команду и укажите блокировку стенда. После прогона укажите результат CLEANUP и повторную сверку входов.

## C. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-install-code-recovery-systemd.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-install-code-recovery-systemd.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и исправления, SHA-256 бандла, исходного tar и списка изменённых путей. Приведите PIN, IMAGE, PACKAGES, RESUME, DEFER, CLEANUP, SHUTDOWN и APPLY=SKIPPED для рабочего шлюза. Для первой незавершённой фазы укажите причину. Повторную сборку архива и установку на шлюз в этом задании пропустите.
