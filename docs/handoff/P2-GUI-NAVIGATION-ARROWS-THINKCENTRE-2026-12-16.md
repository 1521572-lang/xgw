# ThinkCentre · P2 · Стрелки вверх и вниз в списке разделов GUI

Flash, проверьте перемещение фокуса стрелками вверх и вниз между доступными кнопками разделов в узкой и широкой панели. Клавиши пропускают скрытые и отключённые кнопки, переходят через край списка, а текущий раздел остаётся открыт до Enter. Повторите прежние сценарии Home, End, Enter и F1. [Отчёт по рабочему окну](https://github.com/1521572-lang/xgw/blob/bc47cde18fe469a75face455f928d422c95f5d85/docs/reports/2026-12-16T0455Z_p1-gui-live-window-8b231684-preflight.md) · [Активация кнопки в Qt 6.4.2 при перемещении фокуса](https://github.com/qt/qtbase/blob/v6.4.2/src/widgets/widgets/qabstractbutton.cpp#L260-L274).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-navigation-arrows-2026-12-16-a0351353` |
| Последний отчёт очереди | `bc47cde18fe469a75face455f928d422c95f5d85` |
| Кандидат | `a0351353c42c6b6fc0980f97922ac747ae6d4a28` |
| Родитель и предок бандла | `9cd998fbe3b49ca9975ffbbc242dcea7c8c9fffe` |
| Ветка бандла | `refs/heads/codex/gui-navigation-arrows-20261216` |
| SHA-256 бандла | `10f235e59dbc288584f17f431dfe8ffc50c931d8d562fccf73ee8f3f1ca4aa79` |
| SHA-256 candidate.tar | `3d6c5d24040840319fdf2af0dab6bcd1478eaa70968ceb269b1a685051b64e89` |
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
code=a0351353c42c6b6fc0980f97922ac747ae6d4a28
parent=9cd998fbe3b49ca9975ffbbc242dcea7c8c9fffe
report=bc47cde18fe469a75face455f928d422c95f5d85
ref=refs/heads/codex/gui-navigation-arrows-20261216
card=docs/handoff/P2-GUI-NAVIGATION-ARROWS-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p2-gui-navigation-arrows.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-navigation-arrows.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 10f235e59dbc288584f17f431dfe8ffc50c931d8d562fccf73ee8f3f1ca4aa79 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/tools_window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 3d6c5d24040840319fdf2af0dab6bcd1478eaa70968ceb269b1a685051b64e89 "$pin_dir/candidate.tar" | sha256sum --strict -c -
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-navigation-arrows.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родительском коде запустите четыре новых сценария, взяв файл тестов из кандидата. В `up-hidden` и `down-disabled` ожидается преждевременная смена раздела при перемещении фокуса. В `up-wrap` и `down-wrap` ожидается, что фокус останется на краю списка. На кандидате ожидаются `TARGET=4`, `DASHBOARD=57`, `WINDOW=9` и `SIDEBAR=18`. Целевые проверки входят в полный DASHBOARD. В `X11` ожидаются 16 проверок, четыре новые и 12 ранее принятых по Home, End, Enter и F1. Сверьте целевую кнопку, активный раздел до и после Enter.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-navigation-arrows.XXXXXXXX)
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
install -m 0600 -- "$work/candidate/tests/test_vpn_ui_dashboard.py" \
    "$work/parent/tests/test_vpn_ui_dashboard.py"
targets=(tests/test_vpn_ui_dashboard.py::test_tools_arrows_move_focus_without_opening_a_section)
regression=(tests/test_vpn_ui_dashboard.py::test_tools_home_and_end_move_focus_without_opening_a_section
    tests/test_vpn_ui_dashboard.py::test_navigation_buttons_activate_with_enter
    tests/test_vpn_ui_dashboard.py::test_f1_closes_help_when_geometry_or_content_changes
    tests/test_vpn_ui_dashboard.py::test_f1_respects_settings_scroll_visibility)
rc=0
run_suite BASELINE "$work/parent" offscreen "${targets[@]}" || rc=$?
printf 'BASELINE RC=%s\n' "$rc"
run_suite TARGET "$work/candidate" offscreen "${targets[@]}" || printf 'TARGET RC=%s\n' "$?"
run_suite DASHBOARD "$work/candidate" offscreen tests/test_vpn_ui_dashboard.py \
    || printf 'DASHBOARD RC=%s\n' "$?"
run_suite WINDOW "$work/candidate" offscreen tests/test_vpn_ui_window.py || printf 'WINDOW RC=%s\n' "$?"
run_suite SIDEBAR "$work/candidate" offscreen tests/test_vpn_ui_sidebar.py \
    || printf 'SIDEBAR RC=%s\n' "$?"
run_suite X11 "$work/candidate" xcb "${targets[@]}" "${regression[@]}" || printf 'X11 RC=%s\n' "$?"
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-navigation-arrows.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p2-gui-navigation-arrows.md` с SHA ТЗ, кандидата и родителя, SHA-256 бандла и candidate.tar и итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`, `SHUTDOWN`. Укажите причины каждого отказа родителя, фокус и активный раздел до и после Enter, пропуск недоступных кнопок, переход через край и результаты прежних проверок Home, End, Enter и F1. Для рабочего шлюза укажите `APPLY=SKIPPED`.
