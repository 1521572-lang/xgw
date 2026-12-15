# ThinkCentre · P2 · Подсказки GUI с клавиатуры

Flash, проверьте F1 на главном экране, в настройках и во встроенном разделе. F1 показывает существующую подсказку активной кнопки и сохраняет фокус. Первое нажатие Esc закрывает подсказку, второе выполняет прежний выход из панели. На кнопке без подсказки F1 ничего не открывает. Повторите наведение мышью и обход клавишами Tab и Shift+Tab. Сценарии выполняются на фикстуре. [Подсказки Qt](https://doc.qt.io/qt-6/qtooltip.html#showText) · [Последнее рабочее чтение](https://github.com/1521572-lang/xgw/blob/a1e901d2407e94d858b2341570187d98bbb58656/docs/reports/2026-12-15T0002Z_p1-gui-live-window-362c25dd.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-keyboard-tooltips-2026-12-15-94620776` |
| Последний отчёт очереди | `a1e901d2407e94d858b2341570187d98bbb58656` |
| Кандидат | `946207764b0b053665d032639a3fab674d5a986f` |
| Родитель и предок бандла | `0ef70ecee09812e87800da743dd00c8061ef3fcb` |
| Ветка бандла | `refs/heads/test/p2-gui-keyboard-tooltips-20261215` |
| SHA-256 бандла | `9c9622ee6e121626ec8f940d9fe244ad364265cc24b5f61b203fb664ded6ef58` |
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
code=946207764b0b053665d032639a3fab674d5a986f
parent=0ef70ecee09812e87800da743dd00c8061ef3fcb
report=a1e901d2407e94d858b2341570187d98bbb58656
ref=refs/heads/test/p2-gui-keyboard-tooltips-20261215
card=docs/handoff/P2-GUI-KEYBOARD-TOOLTIPS-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p2-gui-keyboard-tooltips.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-keyboard-tooltips.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 9c9622ee6e121626ec8f940d9fe244ad364265cc24b5f61b203fb664ded6ef58 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-keyboard-tooltips.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. На родительском коде с тестовым файлом кандидата ожидается отсутствие подсказки по F1. На кандидате ждём четыре новых сценария и четыре проверки наведения мышью. Основные Qt-модули запускать в отдельных процессах; полный DASHBOARD включает прежние шесть сценариев клавиатурного фокуса.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-keyboard-tooltips.XXXXXXXX)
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
    -k f1_shows_focused_control_help --maxfail=1 || baseline_rc=$?
test "$baseline_rc" -eq 1
grep -F 'test_f1_shows_focused_control_help' "$work/BASELINE.log"
focus_filter='f1_shows_focused_control_help or f1_leaves_a_control_without_help_alone or section_help_is_in_tooltips_only'
run_suite TOOLTIPS "$work/candidate" tests/test_vpn_ui_dashboard.py -k "$focus_filter"
run_suite DASHBOARD "$work/candidate" tests/test_vpn_ui_dashboard.py
run_suite WINDOW "$work/candidate" tests/test_vpn_ui_window.py
run_suite SIDEBAR "$work/candidate" tests/test_vpn_ui_sidebar.py
~~~

## C. Повтор в X11

Повторите восемь сценариев в отдельной Xvfb-сессии с Qt xcb. Запишите версии Python, pytest, PyQt6, QtSvg, Xvfb и зависимостей xcb. Если зависимостей нет, установите их из подписанных репозиториев Ubuntu только внутри одноразовой копии и перезапустите её без адаптера перед прогоном.

~~~bash
cd "$work/candidate"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XDG_RUNTIME_DIR="$work/runtime" \
    XGW_ROOT="$work/root" PYTHONPATH=.:src:tests QT_QPA_PLATFORM=xcb PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 120s xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' \
    dbus-run-session -- "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/X11.xml" \
    tests/test_vpn_ui_dashboard.py -k "$focus_filter" 2>&1 | tee "$work/X11.log"
~~~

## D. Отчёт

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p2-gui-keyboard-tooltips.md` с SHA карточки, кандидата, родителя и бандла и итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TOOLTIPS`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`. Укажите результаты F1 на трёх поверхностях, случай без подсказки, сохранение фокуса, два нажатия Esc и прежнюю подсказку по наведению. При пропуске или ошибке назовите первую причину. Пакет `362c25dd` и рабочий шлюз в прогоне не участвуют.
