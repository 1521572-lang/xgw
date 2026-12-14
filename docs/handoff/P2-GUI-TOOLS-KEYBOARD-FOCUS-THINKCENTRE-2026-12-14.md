# ThinkCentre · P2 · Клавиатурный фокус во встроенных разделах GUI

Flash, проверьте клавиатурное открытие раздела, обход видимых элементов по Tab и Shift+Tab и возврат фокуса после выхода. При открытии раздела с главного экрана фокус должен перейти на активный пункт рейки. При нажатии Esc фокус должен вернуться к исходной кнопке главного экрана. Если раздел открыли из настроек, кнопка закрытия раздела возвращает фокус на кнопку «Настройки». Проверьте обычную и узкую рейки. Пользуйтесь фикстурой панели. Рабочая установка пакета `77877ecd` в этом задании не участвует. [Правила переходов фокуса в Qt](https://doc.qt.io/qt-6/qwidget.html#focusNextPrevChild) · [Последнее рабочее чтение](https://github.com/1521572-lang/xgw/blob/fd657429e17cf3af4c7a9924b73b7a23d1875229/docs/reports/2026-12-14T2017Z_p1-gui-live-window-77877ecd.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-tools-keyboard-focus-2026-12-14-47739ed4` |
| Последний отчёт очереди | `fd657429e17cf3af4c7a9924b73b7a23d1875229` |
| Кандидат | `47739ed493d1597b13ef7f571f9c4b5853ea76d9` |
| Родитель и предок бандла | `d6396b1d6c296703ac5af027bf6d138fe21bc1e7` |
| Ветка бандла | `refs/heads/test/p2-gui-tools-keyboard-focus-20261214` |
| SHA-256 бандла | `95e3e6dd1fda7233ec03baa921ce9561bc86ab4b9c699dfcbe9713062b6c16bf` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте два исходных архива и `sources.sha256` локальным диском в одноразовую Ubuntu 24.04 VM.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=47739ed493d1597b13ef7f571f9c4b5853ea76d9
parent=d6396b1d6c296703ac5af027bf6d138fe21bc1e7
report=fd657429e17cf3af4c7a9924b73b7a23d1875229
ref=refs/heads/test/p2-gui-tools-keyboard-focus-20261214
card=docs/handoff/P2-GUI-TOOLS-KEYBOARD-FOCUS-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p2-gui-tools-keyboard-focus.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-tools-focus.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 95e3e6dd1fda7233ec03baa921ce9561bc86ab4b9c699dfcbe9713062b6c16bf "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/panels.py \
    vpn_ui/xgw/tools_window.py vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-tools-focus.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Выполните от обычного пользователя без сетевого адаптера. Проверьте версии Python, pytest, PyQt6/QtSvg. Родительский код с тестовым файлом кандидата должен воспроизвести уход фокуса из видимого раздела или отсутствие перевода фокуса при открытии. На кандидате ждём три целевых сценария. Полные Qt-группы запускать по одному модулю в отдельных процессах.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-tools-focus.XXXXXXXX)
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
    -k keep_tab_navigation --maxfail=1 || baseline_rc=$?
test "$baseline_rc" -eq 1
grep -F 'test_tools_keep_tab_navigation_and_restore_the_opener' "$work/BASELINE.log"
run_suite FOCUS "$work/candidate" tests/test_vpn_ui_dashboard.py \
    -k 'keep_tab_navigation or return_focus_to_settings'
run_suite DASHBOARD "$work/candidate" tests/test_vpn_ui_dashboard.py
run_suite WINDOW "$work/candidate" tests/test_vpn_ui_window.py
run_suite SIDEBAR "$work/candidate" tests/test_vpn_ui_sidebar.py
~~~

## C. Повтор в настоящей X11-сессии

На той же VM повторите три целевых сценария с Qt xcb в отдельной Xvfb-сессии. Если в образе отсутствуют `xvfb`, `xauth`, D-Bus или зависимости xcb, установите их из подписанных репозиториев Ubuntu только в одноразовой копии и перезапустите её без адаптера перед проверками. Прогон должен дать три PASS без пропусков. При необходимости сохраните снимок активного пункта и кнопки закрытия в обеих темах. Снимки делают с обезличенной фикстурой.

~~~bash
cd "$work/candidate"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XDG_RUNTIME_DIR="$work/runtime" \
    XGW_ROOT="$work/root" PYTHONPATH=.:src:tests QT_QPA_PLATFORM=xcb PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 120s xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' \
    dbus-run-session -- "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/X11.xml" \
    tests/test_vpn_ui_dashboard.py -k 'keep_tab_navigation or return_focus_to_settings' \
    2>&1 | tee "$work/X11.log"
~~~

## D. Отчёт

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p2-gui-tools-keyboard-focus.md` с SHA карточки, кандидата, родителя и бандла и итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `FOCUS`, `DASHBOARD`, `WINDOW`, `SIDEBAR` и `X11`. Для родителя укажите, где находился фокус после открытия. Для кандидата укажите результаты обхода, возврата фокуса и доступности управления с клавиатуры на обеих ширинах. При пропуске или ошибке запишите первую причину.
