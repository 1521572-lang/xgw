# ThinkCentre · P2 · Немедленное закрытие подсказки F1

Flash, проверьте повторно подсказку F1 на главном экране, в настройках и во встроенном разделе. В предыдущем проходе стандартная подсказка иногда оставалась видимой после Esc. В новом кандидате подсказка F1 принадлежит окну XGW. Она исчезает сразу после Esc или ухода фокуса. Второе Esc закрывает активную панель. Проверьте прежние подсказки при наведении и отсутствие действий на кнопке без подсказки. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/f3f5b4931f97b57115165f7276c6d34f1d25f1f5/docs/reports/2026-12-15T0041Z_p2-gui-keyboard-tooltips-r2.md) · [Скрытие штатной подсказки Qt](https://doc.qt.io/qt-6/qtooltip.html#hideText).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-keyboard-tooltips-r2-2026-12-15-b8c00f55` |
| Последний отчёт очереди | `f3f5b4931f97b57115165f7276c6d34f1d25f1f5` |
| Кандидат | `b8c00f55e90f5944ad0f2a63f5e3d90ece689fa3` |
| Родитель и предок бандла | `ca008edd8538dd5cca17accfd5e13b76cfd0db82` |
| Ветка бандла | `refs/heads/test/p2-gui-keyboard-tooltips-r2-20261215` |
| SHA-256 бандла | `cb866e95cdf10c72fc0a8c18783bef0df5e0d100b93a274a53572945efdf57ca` |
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
code=b8c00f55e90f5944ad0f2a63f5e3d90ece689fa3
parent=ca008edd8538dd5cca17accfd5e13b76cfd0db82
report=f3f5b4931f97b57115165f7276c6d34f1d25f1f5
ref=refs/heads/test/p2-gui-keyboard-tooltips-r2-20261215
card=docs/handoff/P2-GUI-KEYBOARD-TOOLTIPS-R2-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p2-gui-keyboard-tooltips-r2.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-keyboard-tooltips-r2.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' cb866e95cdf10c72fc0a8c18783bef0df5e0d100b93a274a53572945efdf57ca "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py \
    vpn_ui/theme/qss_builder.py vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-keyboard-tooltips-r2.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. На родительском коде с тестовым файлом кандидата F1 должен показать подсказку, а проверка немедленного скрытия после Esc должна упасть. На кандидате ждём девять PASS в каждом из трёх отдельных offscreen-прогонов. Полный DASHBOARD включает прежние проверки клавиатурного фокуса.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-keyboard-tooltips-r2.XXXXXXXX)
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
grep -F 'assert not tip.isVisible()' "$work/BASELINE.log"
focus_filter='f1 or section_help_is_in_tooltips_only'
for pass in 1 2 3; do
    run_suite "TOOLTIPS-$pass" "$work/candidate" tests/test_vpn_ui_dashboard.py -k "$focus_filter" \
        || printf 'TOOLTIPS-%s RC=%s\n' "$pass" "$?"
done
run_suite DASHBOARD "$work/candidate" tests/test_vpn_ui_dashboard.py
run_suite WINDOW "$work/candidate" tests/test_vpn_ui_window.py
run_suite SIDEBAR "$work/candidate" tests/test_vpn_ui_sidebar.py
~~~

## C. Повтор в X11

Повторите девять сценариев в трёх отдельных Xvfb-сессиях с Qt xcb. Запишите версии Python, pytest, PyQt6, QtSvg, Xvfb и зависимостей xcb. Если зависимостей нет, установите их из подписанных репозиториев Ubuntu только внутри одноразовой копии и перезапустите её без адаптера перед прогоном.

~~~bash
cd "$work/candidate"
for pass in 1 2 3; do
    rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XDG_RUNTIME_DIR="$work/runtime" \
        XGW_ROOT="$work/root" PYTHONPATH=.:src:tests QT_QPA_PLATFORM=xcb PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 120s xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' \
        dbus-run-session -- "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/X11-$pass.xml" \
        tests/test_vpn_ui_dashboard.py -k "$focus_filter" >"$work/X11-$pass.log" 2>&1 || rc=$?
    printf 'X11-%s RC=%s\n' "$pass" "$rc"
done
~~~

## D. Отчёт

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p2-gui-keyboard-tooltips-r2.md` с SHA карточки, кандидата, родителя и бандла и итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TOOLTIPS`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`. Укажите результаты трёх offscreen и трёх X11 повторов, немедленное закрытие по Esc, закрытие при переходе Tab, сохранение фокуса и прежнюю подсказку по наведению. При пропуске или ошибке назовите первую причину. Пакет `362c25dd` и рабочий шлюз в прогоне не участвуют.
