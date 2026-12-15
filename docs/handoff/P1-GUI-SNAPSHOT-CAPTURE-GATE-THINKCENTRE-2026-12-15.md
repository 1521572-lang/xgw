# ThinkCentre · P1 · Допуск GUI по состоянию перехвата и перезапуска

Flash, проверьте два чтения готовности, `gui-snapshot` и `rotation-snapshot`. Снимок со статусом `HEALTHY` пригоден для рабочего окна только при включённом и подключённом перехвате и явном `pending_restart=false`. Сверьте отличия от родителя на синтетических снимках в Ubuntu 24.04 VM, затем снимите актуальное состояние ThinkCentre только чтениями. Зафиксируйте `APPLY=SKIPPED` при любом результате. [Отчёт о подготовке комплекта 0389d54f](https://github.com/1521572-lang/xgw/blob/39d980bbee62f1343f0190caf277fcfa2a144278/docs/reports/2026-12-15T1635Z_p1-gui-live-window-0389d54f-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-snapshot-capture-gate-2026-12-15-8b597332` |
| Последний отчёт очереди | `39d980bbee62f1343f0190caf277fcfa2a144278` |
| Кандидат | `8b597332f2c07c2ff3abafca89dba40b81c8cb0e` |
| Родитель и предок бандла | `cf96628b9c980c8ba0bec8fee519c142a638cc38` |
| Ветка бандла | `refs/heads/codex/gui-snapshot-capture-gate-20261215` |
| SHA-256 бандла | `7bbfbe7beeff62391ba5a30c34e35853a10f48ed84a82d1d775c0c7a68a2dafd` |
| SHA-256 snapshot-tools.tar | `0cff8d35351da7c3ab7800c16e3a29d417b5c78077be9c39b78578da426a7956` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходника

Укажите полный SHA коммита публикации этой карточки и абсолютный путь к принятому qcow2. Включите запись последовательной консоли с начала запуска VM. Передайте три tar и `sources.sha256` локальным диском гостю.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=8b597332f2c07c2ff3abafca89dba40b81c8cb0e
parent=cf96628b9c980c8ba0bec8fee519c142a638cc38
report=39d980bbee62f1343f0190caf277fcfa2a144278
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
ref=refs/heads/codex/gui-snapshot-capture-gate-20261215
card=docs/handoff/P1-GUI-SNAPSHOT-CAPTURE-GATE-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-snapshot-capture-gate.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-snapshot-capture.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 7bbfbe7beeff62391ba5a30c34e35853a10f48ed84a82d1d775c0c7a68a2dafd "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/install_code_runtime.py tests/test_install_code_runtime.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive --format=tar -o "$pin_dir/snapshot-tools.tar" "$code" --     src docs/helpers/install_code_runtime.py
printf '%s  %s\n' 0cff8d35351da7c3ab7800c16e3a29d417b5c78077be9c39b78578da426a7956 "$pin_dir/snapshot-tools.tar" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum parent.tar candidate.tar snapshot-tools.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-snapshot-capture.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в отдельной VM

Выполните от обычного пользователя без сетевого адаптера. На родителе ожидаются 14 отказов новых сценариев, по семь для каждой команды. Проверьте в JUnit, что это расхождения по коду выхода либо по причине допуска. Случай со строкой `"false"` на родителе уже завершался кодом 1, но сообщал о перезапуске вместо неизвестного состояния. Ошибка импорта или сбой фикстуры воспроизведением не считаются. На кандидате ожидаются `SNAPSHOT=44` и `WINDOW=47`. Прежние случаи с выключенным перехватом и подтверждённым перезапуском должны сохранить причины `XGW_CAPTURE_NOT_ON` и `XGW_RESTART_PENDING`.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-snapshot-capture.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in parent candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
cp "$work/candidate/tests/test_install_code_runtime.py" "$work/parent/tests/"
run_suite() (
    phase=$1
    tree=$2
    shift 2
    cd "$work/$tree"
    timeout -k 15s 12m env PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1         "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
parent_rc=0
run_suite PARENT parent tests/test_install_code_runtime.py     -k requires_connected_capture_and_known_restart_state || parent_rc=$?
printf 'PARENT RC=%s\n' "$parent_rc"
run_suite SNAPSHOT candidate tests/test_install_code_runtime.py || printf 'SNAPSHOT RC=%s\n' "$?"
run_suite WINDOW candidate tests/test_proton_code_live.py tests/test_proton_code_backup.py || printf 'WINDOW RC=%s\n' "$?"
~~~

## C. Два чтения ThinkCentre

После B заново сверьте хеш, распакуйте `snapshot-tools.tar` в отдельный пользовательский каталог и снимите обе сводки. Для каждой укажите возраст и код готовности. При смене состояния между вызовами укажите оба результата; условие допуска сверяется по одному снимку. Если действующая ревизия `1914cda3` присылает свежий завершённый снимок без `selection.rotation_decision`, ожидается `rotation.decision=null`. Сохраняйте в отчёте только поля помощника, без сырого статуса и частных путей.

~~~bash
set -euo pipefail
umask 077
host=$(mktemp -d /var/tmp/xgw-snapshot-capture-host.XXXXXXXX)
printf '%s  %s\n' 0cff8d35351da7c3ab7800c16e3a29d417b5c78077be9c39b78578da426a7956 "$pin_dir/snapshot-tools.tar" | sha256sum --strict -c -
tar -xf "$pin_dir/snapshot-tools.tar" -C "$host"
for mode in gui-snapshot rotation-snapshot; do
    rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH="$host:$host/src"         /usr/bin/python3 -B -P -m docs.helpers.install_code_runtime "$mode"         >"$host/$mode.json" 2>"$host/$mode.stderr" || rc=$?
    printf '%s RC=%s\n' "$mode" "$rc"
done
printf 'APPLY=SKIPPED\n'
~~~

## D. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff` и дождитесь процесса тем же Bash, который запустил QEMU. При превышении 120 с сохраните последовательный журнал и укажите тайм-аут. После завершения выполните:

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-snapshot-capture.qcow2"     2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG"     --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc"     | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-snapshot-capture-gate.md` с SHA карточки и кандидата, SHA-256 бандла и snapshot-tools.tar, итогами `PIN`, `IMAGE`, `PACKAGES`, `PARENT`, `SNAPSHOT`, `WINDOW`, двумя чтениями `HOST`, `APPLY` и `SHUTDOWN`.
