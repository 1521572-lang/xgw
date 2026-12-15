# ThinkCentre · P2 · Предупреждение при чтении списка FreePool в Qt

Flash, проверьте список FreePool во встроенном окне Qt и окне Proton. При HTTP 503 или ответе для другого региона последнее подходящее содержимое остаётся доступным с видимым предупреждением. Перерисовка и повторный запрос сохраняют предупреждение до получения подходящего ответа. Проверьте прежний выбор режима, региона и сеанса. Используйте локальную демопанель и управляемые ответы в VM. [Последний отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/4701ca6f0691f116630850934b6107000855f1f9/docs/reports/2026-12-15T1107Z_p1-gui-live-window-af5c1409-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-freepool-read-warning-2026-12-15-60620b98` |
| Последний отчёт очереди | `4701ca6f0691f116630850934b6107000855f1f9` |
| Кандидат | `60620b9814da09f3375912fe69cd9e2dc49e9a95` |
| Родитель и предок бандла | `7a857b8ab3ccca471ee89b960a70d552bfe1939b` |
| Ветка бандла | `refs/heads/test/p2-gui-freepool-read-warning-20261215` |
| SHA-256 бандла | `ab100451f6f2932f8a25ef870fc4a10bb8fdc41207161d1176849f00123e4294` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `parent.tar` и `sources.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. Зафиксируйте отдельный лог последовательной консоли с начала загрузки. Хосту нужен абсолютный `HOST_PY`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" && "${HOST_PY:?}" = /* && -x "$HOST_PY" ]]
code=60620b9814da09f3375912fe69cd9e2dc49e9a95
parent=7a857b8ab3ccca471ee89b960a70d552bfe1939b
report=4701ca6f0691f116630850934b6107000855f1f9
ref=refs/heads/test/p2-gui-freepool-read-warning-20261215
card=docs/handoff/P2-GUI-FREEPOOL-READ-WARNING-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p2-gui-freepool-read-warning.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-freepool-read-warning.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' ab100451f6f2932f8a25ef870fc4a10bb8fdc41207161d1176849f00123e4294 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' src/xgw/gui/listing.py src/xgw/gui/pages.py \
    tests/test_gui_qt.py tests/test_vpn_ui_dashboard.py vpn_ui/xgw/backend.py vpn_ui/xgw/sidebar.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-freepool-read-warning.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

В родительском коде с тестами кандидата воспроизведите по два отказа в каждом окне. На кандидате ждём четыре успешных целевых проверки. Полные группы QT, DASHBOARD, WINDOW и LISTING проверяют совместимость списка, сеанса и выбора сервера. Повторите обе пары под X11 отдельными процессами.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-freepool-read-warning.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/root"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
run_suite() (
    phase=$1 checkout=$2 platform=$3
    shift 3
    cd "$checkout"
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    timeout -k 15s 12m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "${launcher[@]}" \
        "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/$phase.xml" "$@" \
        2>&1 | tee "$work/$phase.log"
)
for name in test_gui_qt.py test_vpn_ui_dashboard.py; do
    cp -- "$work/candidate/tests/$name" "$work/parent/tests/$name"
done
qt_target=tests/test_gui_qt.py::test_pool_list_keeps_read_warning_until_success
dashboard_target=tests/test_vpn_ui_dashboard.py::test_pool_sidebar_keeps_read_warning_until_success
verify_baseline() {
    local phase=$1 target=$2 expected=$3 rc=0
    run_suite "$phase" "$work/parent" offscreen "$target" || rc=$?
    if [[ "$rc" -eq 1 ]] && grep -Fq "2 failed" "$work/$phase.log" \
        && grep -Fq "$expected" "$work/$phase.log"; then
        printf '%s=PASS\n' "$phase"
    else
        printf '%s=FAIL RC=%s\n' "$phase" "$rc"
    fi
}
verify_baseline BASELINE_QT "$qt_target" "assert not page.pool_empty.isHidden()"
verify_baseline BASELINE_DASHBOARD "$dashboard_target" 'and not pane.empty.isHidden()'
run_suite TARGET_QT "$work/candidate" offscreen "$qt_target" || printf 'TARGET_QT RC=%s\n' "$?"
run_suite TARGET_DASHBOARD "$work/candidate" offscreen "$dashboard_target" \
    || printf 'TARGET_DASHBOARD RC=%s\n' "$?"
run_suite QT "$work/candidate" offscreen tests/test_gui_qt.py || printf 'QT RC=%s\n' "$?"
run_suite DASHBOARD "$work/candidate" offscreen tests/test_vpn_ui_dashboard.py \
    || printf 'DASHBOARD RC=%s\n' "$?"
run_suite WINDOW "$work/candidate" offscreen tests/test_vpn_ui_window.py || printf 'WINDOW RC=%s\n' "$?"
run_suite LISTING "$work/candidate" offscreen tests/test_gui_listing.py || printf 'LISTING RC=%s\n' "$?"
run_suite X11_QT "$work/candidate" xcb "$qt_target" || printf 'X11_QT RC=%s\n' "$?"
run_suite X11_DASHBOARD "$work/candidate" xcb "$dashboard_target" \
    || printf 'X11_DASHBOARD RC=%s\n' "$?"
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-freepool-read-warning.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p2-gui-freepool-read-warning.md` с SHA ТЗ, кандидата, родителя и бандла, итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE_QT`, `BASELINE_DASHBOARD`, `TARGET_QT`, `TARGET_DASHBOARD`, `QT`, `DASHBOARD`, `WINDOW`, `LISTING`, `X11_QT`, `X11_DASHBOARD`, `SHUTDOWN`. Укажите видимость предупреждения и строк после HTTP 503, несовпадения региона, перерисовки и подходящего ответа. При сбое или пропуске укажите причину. Рабочий шлюз вне проверки.
