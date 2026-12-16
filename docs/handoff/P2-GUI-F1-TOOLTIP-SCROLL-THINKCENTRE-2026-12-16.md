# ThinkCentre · P2 · Подсказка F1 при прокрутке настроек

Flash, проверьте, как подсказка F1 ведёт себя при прокрутке панели настроек, если фокус остаётся на той же кнопке. При смещении содержимого открытая подсказка закрывается. Если кнопка целиком за пределами видимой области, F1 не показывает подсказку. После возврата кнопки в видимую область F1 снова открывает справку и Esc её закрывает. [Отчёт по рабочему окну](https://github.com/1521572-lang/xgw/blob/c6d5b413a201decf664de461fda1f8d6e50ae72b/docs/reports/2026-12-16T0056Z_p1-gui-live-window-0545dfb1-preflight.md) · [Прокрутка QScrollArea в Qt 6.4.2](https://github.com/qt/qtbase/blob/v6.4.2/src/widgets/widgets/qscrollarea.cpp#L126-L134).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-f1-tooltip-scroll-2026-12-16-2e4124fd` |
| Последний отчёт очереди | `c6d5b413a201decf664de461fda1f8d6e50ae72b` |
| Кандидат | `2e4124fdf4182beb1ec0498c17c8308880228339` |
| Родитель и предок бандла | `b382f39b1555b9f3df002bc29a845b444aa6e8e2` |
| Ветка бандла | `refs/heads/codex/gui-f1-tooltip-scroll-20261216` |
| SHA-256 бандла | `e1defca4e5e8ebc9285a56e42fe17613e9d0b94638958b191b54bc7b4f3056a8` |
| SHA-256 candidate.tar | `c71d7a03f4890e8851f1f9eb8e38cbf7962935256c161131afeceb5e070ba26c` |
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
code=2e4124fdf4182beb1ec0498c17c8308880228339
parent=b382f39b1555b9f3df002bc29a845b444aa6e8e2
report=c6d5b413a201decf664de461fda1f8d6e50ae72b
ref=refs/heads/codex/gui-f1-tooltip-scroll-20261216
card=docs/handoff/P2-GUI-F1-TOOLTIP-SCROLL-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p2-gui-f1-tooltip-scroll.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-f1-tooltip-scroll.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' e1defca4e5e8ebc9285a56e42fe17613e9d0b94638958b191b54bc7b4f3056a8 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' c71d7a03f4890e8851f1f9eb8e38cbf7962935256c161131afeceb5e070ba26c "$pin_dir/candidate.tar" | sha256sum --strict -c -
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-f1-tooltip-scroll.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родительском коде запустите два новых сценария, взяв файл тестов из кандидата. В `scroll` ожидается видимая старая подсказка после смещения содержимого. В `clipped` ожидается появление подсказки для кнопки целиком вне видимой области. Проверьте, что оба отказа относятся к видимости подсказки. На кандидате ожидаются `TARGET=2`, `DASHBOARD=46`, `WINDOW=9` и `SIDEBAR=18`. Целевые проверки входят в полный DASHBOARD. В `X11` ожидаются пять проверок, две новые и три ранее принятые по размеру окна, деактивации и тексту. Подтвердите сохранение фокуса, повторное открытие и закрытие по Esc.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-f1-tooltip-scroll.XXXXXXXX)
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
targets=(tests/test_vpn_ui_dashboard.py::test_f1_respects_settings_scroll_visibility)
context=tests/test_vpn_ui_dashboard.py::test_f1_closes_help_when_geometry_or_content_changes
rc=0
run_suite BASELINE "$work/parent" offscreen "${targets[@]}" || rc=$?
printf 'BASELINE RC=%s\n' "$rc"
run_suite TARGET "$work/candidate" offscreen "${targets[@]}" || printf 'TARGET RC=%s\n' "$?"
run_suite DASHBOARD "$work/candidate" offscreen tests/test_vpn_ui_dashboard.py \
    || printf 'DASHBOARD RC=%s\n' "$?"
run_suite WINDOW "$work/candidate" offscreen tests/test_vpn_ui_window.py || printf 'WINDOW RC=%s\n' "$?"
run_suite SIDEBAR "$work/candidate" offscreen tests/test_vpn_ui_sidebar.py \
    || printf 'SIDEBAR RC=%s\n' "$?"
run_suite X11 "$work/candidate" xcb "${targets[@]}" "$context" || printf 'X11 RC=%s\n' "$?"
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-f1-tooltip-scroll.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p2-gui-f1-tooltip-scroll.md` с SHA ТЗ, кандидата и родителя, SHA-256 бандла и candidate.tar и итогами `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`, `SHUTDOWN`. Укажите причины каждого отказа родителя, фактическое закрытие и повторное открытие, положение подсказки и фокус. Для рабочего шлюза укажите `APPLY=SKIPPED`.
