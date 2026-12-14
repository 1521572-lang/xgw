# ThinkCentre · P2 · Клавиатурный фокус в настройках GUI

Flash, проверьте панель «Настройки» поверх карты и поверх открытого раздела. При открытии фокус должен перейти к кнопке закрытия, а Tab и Shift+Tab должны обходить только элементы настроек. Сфокусированный элемент внутри прокрутки должен оставаться видимым. Esc или кнопка закрытия возвращают фокус к исходному элементу. После закрытия Tab не входит в уезжающую панель. Повторите три принятых сценария фокуса встроенных разделов. [Отчёт по встроенным разделам](https://github.com/1521572-lang/xgw/blob/0fc9638e799f7b65d15f316152d2e962de477daf/docs/reports/2026-12-14T2053Z_p2-gui-tools-keyboard-focus.md) · [Переходы фокуса в Qt](https://doc.qt.io/qt-6/qwidget.html#focusNextPrevChild).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-settings-keyboard-focus-2026-12-15-003edb4c` |
| Последний отчёт очереди | `0fc9638e799f7b65d15f316152d2e962de477daf` |
| Кандидат | `003edb4cc9ada425a655d3f4b31f4b6f00aee38d` |
| Родитель и предок бандла | `74e9bab6ad200de3224f731c0e450a62e0913b0c` |
| Ветка бандла | `refs/heads/test/p2-gui-settings-keyboard-focus-20261215` |
| SHA-256 бандла | `3edf2ec21db8068b94535dbb6d0ec3b7e13ec6402075023a086d2d38afa18b3b` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте два исходных архива и `sources.sha256` локальным диском в одноразовую Ubuntu 24.04 VM.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=003edb4cc9ada425a655d3f4b31f4b6f00aee38d
parent=74e9bab6ad200de3224f731c0e450a62e0913b0c
report=0fc9638e799f7b65d15f316152d2e962de477daf
ref=refs/heads/test/p2-gui-settings-keyboard-focus-20261215
card=docs/handoff/P2-GUI-SETTINGS-KEYBOARD-FOCUS-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p2-gui-settings-keyboard-focus.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-settings-focus.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 3edf2ec21db8068b94535dbb6d0ec3b7e13ec6402075023a086d2d38afa18b3b "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/panels.py vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-settings-focus.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. На родительском коде с тестовым файлом кандидата после открытия панели ожидается фокус вне кнопки закрытия. Запишите фактический виджет и место падения. На кандидате ждём шесть целевых сценариев: три новых и три принятых по встроенным разделам. Основные Qt-модули запускать в отдельных процессах.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-settings-focus.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/root"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
run_suite() (
    phase=$1 checkout=$2
    shift 2
    cd "$checkout"
    timeout -k 15s 12m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$TEST_PY" -B -P -m pytest \
        -ra --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
cp -- "$work/candidate/tests/test_vpn_ui_dashboard.py" "$work/parent/tests/test_vpn_ui_dashboard.py"
baseline_rc=0
run_suite BASELINE "$work/parent" tests/test_vpn_ui_dashboard.py \
    -k settings_keep_tab_navigation --maxfail=1 || baseline_rc=$?
test "$baseline_rc" -eq 1
grep -F 'test_settings_keep_tab_navigation_and_restore_the_opener' "$work/BASELINE.log"
focus_filter='keep_tab_navigation or return_focus_to_settings or return_focus_to_the_same_control'
run_suite FOCUS "$work/candidate" tests/test_vpn_ui_dashboard.py -k "$focus_filter"
run_suite DASHBOARD "$work/candidate" tests/test_vpn_ui_dashboard.py
run_suite WINDOW "$work/candidate" tests/test_vpn_ui_window.py
run_suite SIDEBAR "$work/candidate" tests/test_vpn_ui_sidebar.py
~~~

## C. Повтор в X11

Повторите шесть сценариев в отдельной Xvfb-сессии с Qt xcb. Запишите версии Python, pytest, PyQt6, QtSvg, Xvfb и зависимостей xcb. Если зависимостей нет, установите их из подписанных репозиториев Ubuntu только внутри одноразовой копии и перезапустите её без адаптера перед прогоном.

~~~bash
cd "$work/candidate"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XDG_RUNTIME_DIR="$work/runtime" \
    XGW_ROOT="$work/root" PYTHONPATH=.:src:tests QT_QPA_PLATFORM=xcb PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 120s xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' \
    dbus-run-session -- "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/X11.xml" \
    tests/test_vpn_ui_dashboard.py -k "$focus_filter" 2>&1 | tee "$work/X11.log"
~~~

## D. Отчёт

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p2-gui-settings-keyboard-focus.md` с SHA карточки, кандидата, родителя и бандла и итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `FOCUS`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`. Укажите обычную и узкую раскладки, видимость сфокусированных элементов прокрутки, обход в обоих направлениях и возврат на главном экране и поверх раздела. При пропуске или ошибке назовите первую причину. Пакет `77877ecd` и рабочий шлюз в прогоне не участвуют.
