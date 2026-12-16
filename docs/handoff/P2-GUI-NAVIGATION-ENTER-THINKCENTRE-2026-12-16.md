# ThinkCentre · P2 · Enter в навигации GUI

Flash, проверьте активацию кнопок в фокусе по Enter на главной, в настройках и в панели разделов XGW. Для кнопки в настройках используется Enter на цифровом блоке. На каждой поверхности обычное нажатие вызывает одно действие и переводит фокус к открытому содержимому. Ctrl+Enter и автоповтор активации не вызывают. [Отчёт по рабочему окну](https://github.com/1521572-lang/xgw/blob/4e8b31a3626f1c56e78e9524eecd21c4991a892e/docs/reports/2026-12-16T0216Z_p1-gui-live-window-9ed45471-preflight.md) · [Обработка Enter в QPushButton Qt 6.4.2](https://github.com/qt/qtbase/blob/v6.4.2/src/widgets/widgets/qpushbutton.cpp#L385-L398).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-navigation-enter-2026-12-16-2d106f86` |
| Последний отчёт очереди | `4e8b31a3626f1c56e78e9524eecd21c4991a892e` |
| Кандидат | `2d106f86cb1371d196bd0679c34ac8c93f6e38c3` |
| Родитель и предок бандла | `6feb3f15a72193314183cc152c1512b912b4f6a4` |
| Ветка бандла | `refs/heads/codex/gui-navigation-enter-20261216` |
| SHA-256 бандла | `fd20729a95ee95325b8b896f10aacca54abc7859d5c6b33f2f2973877b87abd1` |
| SHA-256 candidate.tar | `362439c29b50cceed536f35841ea223fea97d695cbd703844afaeed696cde0fc` |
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
code=2d106f86cb1371d196bd0679c34ac8c93f6e38c3
parent=6feb3f15a72193314183cc152c1512b912b4f6a4
report=4e8b31a3626f1c56e78e9524eecd21c4991a892e
ref=refs/heads/codex/gui-navigation-enter-20261216
card=docs/handoff/P2-GUI-NAVIGATION-ENTER-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p2-gui-navigation-enter.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-navigation-enter.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' fd20729a95ee95325b8b896f10aacca54abc7859d5c6b33f2f2973877b87abd1 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 362439c29b50cceed536f35841ea223fea97d695cbd703844afaeed696cde0fc "$pin_dir/candidate.tar" | sha256sum --strict -c -
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-navigation-enter.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родительском коде запустите три новых сценария, взяв файл тестов из кандидата. В `home`, `settings` и `section` ожидается отсутствие активации по обычному Enter при сохранении фокуса. Проверьте, что ожидаемые отказы относятся к числу активаций. На кандидате ожидаются `TARGET=3`, `DASHBOARD=49`, `WINDOW=9` и `SIDEBAR=18`. Целевые проверки входят в полный DASHBOARD. В `X11` ожидаются восемь проверок, три новые и пять ранее принятых по F1. Зафиксируйте результат обычного, модифицированного и повторного нажатия, открытую панель и фокус.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-navigation-enter.XXXXXXXX)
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
targets=(tests/test_vpn_ui_dashboard.py::test_navigation_buttons_activate_with_enter)
f1_regression=(tests/test_vpn_ui_dashboard.py::test_f1_closes_help_when_geometry_or_content_changes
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
run_suite X11 "$work/candidate" xcb "${targets[@]}" "${f1_regression[@]}" || printf 'X11 RC=%s\n' "$?"
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-navigation-enter.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p2-gui-navigation-enter.md` с SHA ТЗ, кандидата и родителя, SHA-256 бандла и candidate.tar и итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`, `SHUTDOWN`. Укажите причины каждого отказа родителя, число активаций при каждом виде нажатия, итоговую панель и фокус, а также результаты прежних проверок F1. Для рабочего шлюза укажите `APPLY=SKIPPED`.
