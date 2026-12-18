# ThinkCentre · P2 · Фокус действий в списке серверов Qt

Проверьте фокус в боковой панели, когда обновление снимка удаляет выбранный сервер, опустошает список или делает действия недоступными. Если в списке остаются строки, фокус переходит к списку. Если список пуст, фокус переходит к поиску. Пока действие доступно, фокус сохраняется. Обновление не должно забирать фокус у внешнего поля или отправлять команду на шлюз. Проверьте прежние сценарии выбора, клавиатуры и прокрутки в отдельной Noble VM. `APPLY=SKIPPED`.

[Предыдущий отчёт очереди](https://github.com/1521572-lang/xgw/blob/dc9c3a70c983b28d52bd454dc3b44ad75dd83cec/docs/reports/2026-12-18T0636Z_p1-release-device-local-unit-rollback.md) · [Приёмка аналогичного поведения веб-панели](https://github.com/1521572-lang/xgw/blob/7c31884e8809ec0b84b2fae07d37d33e222b8a8c/docs/reports/2026-12-18T0222Z_p2-panel-device-refresh-focus.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-server-action-focus-2026-12-18-4638226c` |
| Последний отчёт очереди | `dc9c3a70c983b28d52bd454dc3b44ad75dd83cec` |
| Кандидат | `4638226c66662869981b149180d3e2a31b2906aa` |
| Родитель и предок бандла | `0f788bfd086de15f5b556dc0a2877a2366be170b` |
| Ветка бандла | `refs/heads/codex/gui-server-action-focus-20261218` |
| SHA-256 бандла | `b1f95957ee9efaba52b9b679712763fc1eea29a2c308509e330adc4751ad6f8e` |
| SHA-256 candidate.tar | `10515e2ae87c737f75b9f1a68deaabb2bdc0c2158c5774112b9437f5a92560cd` |
| SHA-256 parent.tar | `56a3277b4111bfa887c53957757861b5638e053ea14cd5fe76227d78f2057e94` |
| SHA-256 списка изменённых путей | `46c315fb79e4bb304c36399cc14dcef9f6fae513d734442b99d29253c6efdbbd` |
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
code=4638226c66662869981b149180d3e2a31b2906aa
parent=0f788bfd086de15f5b556dc0a2877a2366be170b
report=dc9c3a70c983b28d52bd454dc3b44ad75dd83cec
ref=refs/heads/codex/gui-server-action-focus-20261218
card=docs/handoff/P2-GUI-SERVER-ACTION-FOCUS-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p2-gui-server-action-focus.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-server-action-focus.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' b1f95957ee9efaba52b9b679712763fc1eea29a2c308509e330adc4751ad6f8e "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' tests/test_vpn_ui_sidebar.py vpn_ui/xgw/sidebar.py | diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' 46c315fb79e4bb304c36399cc14dcef9f6fae513d734442b99d29253c6efdbbd "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' \
    10515e2ae87c737f75b9f1a68deaabb2bdc0c2158c5774112b9437f5a92560cd candidate.tar \
    56a3277b4111bfa887c53957757861b5638e053ea14cd5fe76227d78f2057e94 parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-server-action-focus.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родительской ревизии запустите те же пять сценариев с файлом теста кандидата. Зафиксируйте фактический элемент в фокусе при каждом расхождении, включая удаление строки, пустой список и недоступность действий. Сценарии обновления строки без потери доступности и сохранения фокуса снаружи должны пройти на обеих ревизиях. На кандидате ожидаются TARGET 5/5, DASHBOARD 64/64, WINDOW 9/9, SIDEBAR 23/23 и X11 8/8. В SIDEBAR входят пять целевых тестов. X11 включает их, тест подсказки и прокрутки и две проверки заголовков.
~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /tmp/xgw-gui-server-action-focus.XXXXXXXX)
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
install -m 0600 -- "$work/candidate/tests/test_vpn_ui_sidebar.py" \
    "$work/parent/tests/test_vpn_ui_sidebar.py"
targets=(tests/test_vpn_ui_sidebar.py::test_server_action_focus_after_refresh)
regression=(tests/test_vpn_ui_sidebar.py::test_preview_is_anchored_and_refresh_keeps_scroll_and_selection
    tests/test_vpn_ui_sidebar.py::test_header_clicks_sort_without_selecting_server)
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
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 480 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-server-action-focus.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p2-gui-server-action-focus.md` для любого исхода. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и SHA-256 бандла и обоих tar. Приведите `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `DASHBOARD`, `WINDOW`, `SIDEBAR`, `X11`, `SHUTDOWN` и `APPLY=SKIPPED`. Запишите версию Qt, фактическое направление фокуса по каждому сценарию и результат проверки отсутствия отправленных действий. Для первой незавершённой фазы укажите причину.
