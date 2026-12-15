# ThinkCentre · P2 · Очистка отчёта о трафике после отзыва доступа

Flash, проверьте раздел «Трафик» при потере связи, ответе 401 и повторном входе. Пример использует синтетический отчёт и управляемый сигнал локального Qt-клиента. При временной потере связи прежний отчёт доступен с пометкой. После сигнала об отзыве доступа снимок, строки и подсказки исчезают сразу. Запоздалый ответ прежнего запроса не восстанавливает отчёт. Повторный вход, в том числе с тем же cookie, позволяет показать только ответ нового запроса. Для завершения VM используйте принятый порядок. [Приёмка завершения Noble VM](https://github.com/1521572-lang/xgw/blob/b64195af5e708bd04b89be660ad2f694e3327ae7/docs/reports/2026-12-15T0512Z_p2-noble-vm-shutdown.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-traffic-auth-2026-12-15-fcf6b1c9` |
| Последний отчёт очереди | `b64195af5e708bd04b89be660ad2f694e3327ae7` |
| Кандидат | `fcf6b1c9a1b3287c020602a1af17fd2f7c11c826` |
| Родитель и предок бандла | `b5e5db23cbc8dc7140cb645d4dd4c0962fbb996f` |
| Ветка бандла | `refs/heads/test/p2-gui-traffic-auth-20261215` |
| SHA-256 бандла | `6b75f2901c1a0991f5b67809559d07e0b9294937de13045b88978aed6ccff7da` |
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
code=fcf6b1c9a1b3287c020602a1af17fd2f7c11c826
parent=b5e5db23cbc8dc7140cb645d4dd4c0962fbb996f
report=b64195af5e708bd04b89be660ad2f694e3327ae7
ref=refs/heads/test/p2-gui-traffic-auth-20261215
card=docs/handoff/P2-GUI-TRAFFIC-AUTH-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p2-gui-traffic-auth.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-traffic-auth.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 6b75f2901c1a0991f5b67809559d07e0b9294937de13045b88978aed6ccff7da "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' src/xgw/gui/traffic.py tests/test_vpn_ui_window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-traffic-auth.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родительском коде с тестом кандидата открытый отчёт должен остаться после сигнала 401. На кандидате пройдите целевой сценарий и полный набор Proton WINDOW, затем прежние Qt-проверки встроенного окна, списка трафика и опроса. Повторите целевой сценарий под X11.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-traffic-auth.XXXXXXXX)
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
cp -- "$work/candidate/tests/test_vpn_ui_window.py" "$work/parent/tests/test_vpn_ui_window.py"
target=tests/test_vpn_ui_window.py::test_traffic_clears_cached_rows_when_panel_access_is_revoked
rc=0
run_suite BASELINE "$work/parent" offscreen "$target" || rc=$?
if [[ "$rc" -eq 1 ]] && grep -Fq 'assert page.report is None and page.table.isHidden()' "$work/BASELINE.log"; then
    printf 'BASELINE=PASS\n'
else
    printf 'BASELINE=FAIL RC=%s\n' "$rc"
fi
run_suite TARGET "$work/candidate" offscreen "$target" || printf 'TARGET RC=%s\n' "$?"
run_suite WINDOW "$work/candidate" offscreen tests/test_vpn_ui_window.py || printf 'WINDOW RC=%s\n' "$?"
run_suite QT "$work/candidate" offscreen tests/test_gui_qt.py || printf 'QT RC=%s\n' "$?"
run_suite LISTING "$work/candidate" offscreen tests/test_gui_listing.py || printf 'LISTING RC=%s\n' "$?"
run_suite POLL "$work/candidate" offscreen tests/test_gui_poll.py || printf 'POLL RC=%s\n' "$?"
run_suite X11 "$work/candidate" xcb "$target" || printf 'X11 RC=%s\n' "$?"
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-traffic-auth.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p2-gui-traffic-auth.md` с SHA ТЗ, кандидата, родителя и бандла, итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `WINDOW`, `QT`, `LISTING`, `POLL`, `X11`, `SHUTDOWN`. Укажите, что происходит с отчётом и строками при потере связи, отзыве доступа, запоздалом ответе и новом входе. Зафиксируйте причину каждого сбоя или пропуска. Рабочий шлюз и принятый архив `19211a67` вне проверки.
