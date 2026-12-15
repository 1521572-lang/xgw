# ThinkCentre · P2 · Повтор проверки закрытия подсказки F1

Flash, повторите проверку подсказки F1 после исправления обработчика деактивации окна. В первом проходе смена размера и текста закрывала подсказку. Сценарий `WindowDeactivate` оставлял её открытой в offscreen и X11. Кандидат обрабатывает событие через `event()` и передаёт его базовому обработчику. Тестовые сценарии совпадают с первым проходом. [Отчёт первого прохода](https://github.com/1521572-lang/xgw/blob/e925bde5f0fa6b6e6449de2cc4f77135fb0dd870/docs/reports/2026-12-15T2342Z_p2-gui-f1-tooltip-context.md) · [Обработка активации в Qt 6.4.2](https://github.com/qt/qtbase/blob/v6.4.2/src/widgets/kernel/qwidget.cpp#L8450-L8460).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-f1-tooltip-context-r2-2026-12-16-e0b37e88` |
| Последний отчёт очереди | `e925bde5f0fa6b6e6449de2cc4f77135fb0dd870` |
| Кандидат | `e0b37e881c6fd5889c900ceef8589adf3b6534d5` |
| Родитель и предок бандла | `40d42360db31390c9731a4654b8742eb26b0fe27` |
| Ветка бандла | `refs/heads/codex/gui-f1-tooltip-context-r2-20261216` |
| SHA-256 бандла | `6a2b6dae2440c7fa5688c0876204371e89aaab34100e6390733e7bafc2469ef3` |
| SHA-256 candidate.tar | `21c75ce7404f4ca1786a4c7123835bf03e315947d5722c3c7b46180a232454eb` |
| Кандидат первого прохода | `801d9f7e820eb6c980ef006f1ada2b1f84ce0129` |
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
code=e0b37e881c6fd5889c900ceef8589adf3b6534d5
parent=40d42360db31390c9731a4654b8742eb26b0fe27
report=e925bde5f0fa6b6e6449de2cc4f77135fb0dd870
ref=refs/heads/codex/gui-f1-tooltip-context-r2-20261216
card=docs/handoff/P2-GUI-F1-TOOLTIP-CONTEXT-R2-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p2-gui-f1-tooltip-context-r2.bundle
first=801d9f7e820eb6c980ef006f1ada2b1f84ce0129
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-f1-tooltip-context-r2.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$first" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 6a2b6dae2440c7fa5688c0876204371e89aaab34100e6390733e7bafc2469ef3 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" diff --exit-code "$first" "$code" -- tests/test_vpn_ui_dashboard.py
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 21c75ce7404f4ca1786a4c7123835bf03e315947d5722c3c7b46180a232454eb "$pin_dir/candidate.tar" | sha256sum --strict -c -
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-f1-tooltip-context-r2.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родительском коде воспроизведите одно расхождение из трёх по видимости прежней подсказки после `WindowDeactivate`. Изменение размера и текста должны пройти. На кандидате ожидаются `TARGET=3`, `DASHBOARD=44`, `WINDOW=9`, `SIDEBAR=18` и `X11=3`. Целевые проверки входят в полный DASHBOARD. Подтвердите повторное открытие после активации, расположение подсказки и фокус.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-f1-tooltip-context-r2.XXXXXXXX)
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
cmp -- "$work/candidate/tests/test_vpn_ui_dashboard.py" "$work/parent/tests/test_vpn_ui_dashboard.py"
targets=(tests/test_vpn_ui_dashboard.py::test_f1_closes_help_when_geometry_or_content_changes)
rc=0
run_suite BASELINE "$work/parent" offscreen "${targets[@]}" || rc=$?
printf 'BASELINE RC=%s\n' "$rc"
run_suite TARGET "$work/candidate" offscreen "${targets[@]}" || printf 'TARGET RC=%s\n' "$?"
run_suite DASHBOARD "$work/candidate" offscreen tests/test_vpn_ui_dashboard.py \
    || printf 'DASHBOARD RC=%s\n' "$?"
run_suite WINDOW "$work/candidate" offscreen tests/test_vpn_ui_window.py || printf 'WINDOW RC=%s\n' "$?"
run_suite SIDEBAR "$work/candidate" offscreen tests/test_vpn_ui_sidebar.py \
    || printf 'SIDEBAR RC=%s\n' "$?"
run_suite X11 "$work/candidate" xcb "${targets[@]}" || printf 'X11 RC=%s\n' "$?"
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-f1-tooltip-context-r2.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p2-gui-f1-tooltip-context-r2.md` с SHA ТЗ, кандидата, родителя и бандла, SHA-256 candidate.tar и итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`, `SHUTDOWN`. Укажите причины каждого отказа родителя, фактическое закрытие и повторное открытие, положение подсказки и фокус. Для рабочего шлюза укажите `APPLY=SKIPPED`.
