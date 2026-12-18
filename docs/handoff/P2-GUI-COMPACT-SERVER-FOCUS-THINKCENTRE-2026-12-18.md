# ThinkCentre · P2 · Возврат фокуса из узкой панели серверов Qt

Проверьте навигацию в окне шириной 720 px. По Escape закрытие узкой панели должно вернуть клавиатурный фокус кнопке или полю, откуда панель открыли. Проверьте обычное раскрытие, поиск, страны и Ctrl+F. Если исходная кнопка стала недоступна, фокус должен перейти на кнопку раскрытия. Если фокус уже вне панели, он остаётся на выбранном внешнем элементе. Для рабочего шлюза `APPLY=SKIPPED`.

[Отчёт готовности шлюза](https://github.com/1521572-lang/xgw/blob/13920e09cff2d3c678a01a052280e9ccd75ac76e/docs/reports/2026-12-18T1117Z_p1-gui-packaged-asset-window-readiness.md) · [Кандидат](https://github.com/1521572-lang/xgw/commit/d9592667e0b8e4d9342cf0a1939605959332afca)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-compact-server-focus-2026-12-18-d9592667` |
| Последний отчёт очереди | `13920e09cff2d3c678a01a052280e9ccd75ac76e` |
| Кандидат | `d9592667e0b8e4d9342cf0a1939605959332afca` |
| Родитель и предок бандла | `3d212d0ce00c1bb498c551acb59dd69b7e99b7a8` |
| Ветка бандла | `refs/heads/codex/gui-compact-server-focus-20261218` |
| SHA-256 бандла | `4d26b6110ca58562f2913f0ce7b65d9b22ac4b8ec3de76c5c5d97b813b0b19f1` |
| SHA-256 candidate.tar | `25b8a2b26eb9bd197682f2a5276007b9ed7e89275c3309ce71464e58a0803852` |
| SHA-256 parent.tar | `16208300d120b76b968de4fd6574a245805d4389491c8a01ddbf434adacd86fc` |
| SHA-256 списка изменённых путей | `2606e11221deb65e93464f5c6b7594bbe853c1fefebb7a97753eb52bde2d61f8` |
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
code=d9592667e0b8e4d9342cf0a1939605959332afca
parent=3d212d0ce00c1bb498c551acb59dd69b7e99b7a8
report=13920e09cff2d3c678a01a052280e9ccd75ac76e
ref=refs/heads/codex/gui-compact-server-focus-20261218
card=docs/handoff/P2-GUI-COMPACT-SERVER-FOCUS-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p2-gui-compact-server-focus.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-compact-server-focus.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 4d26b6110ca58562f2913f0ce7b65d9b22ac4b8ec3de76c5c5d97b813b0b19f1 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/window.py | diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' 2606e11221deb65e93464f5c6b7594bbe853c1fefebb7a97753eb52bde2d61f8 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' \
    25b8a2b26eb9bd197682f2a5276007b9ed7e89275c3309ce71464e58a0803852 candidate.tar \
    16208300d120b76b968de4fd6574a245805d4389491c8a01ddbf434adacd86fc parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-compact-server-focus.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родительской ревизии запустите те же шесть сценариев с файлом теста кандидата. Зафиксируйте фактический фокус после раскрытия и после Escape. Ожидается воспроизведение потери фокуса исходного элемента хотя бы для одного из сценариев поиска, стран и Ctrl+F. Укажите точные результаты всех шести случаев, включая поведение при отключении исходной кнопки и при фокусе вне панели. На кандидате нужны TARGET 6/6, DASHBOARD 70/70, WINDOW 9/9, SIDEBAR 23/23 и X11 8/8. Тестовая панель работает на фикстуре. Запросов на изменение шлюза быть не должно.
~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /tmp/xgw-gui-compact-server-focus.XXXXXXXX)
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
    timeout -k 15s 35m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "${launcher[@]}" \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
        --junitxml="$work/$phase.xml" "$@" \
        2>&1 | tee "$work/$phase.log"
)
install -m 0600 -- "$work/candidate/tests/test_vpn_ui_dashboard.py" \
    "$work/parent/tests/test_vpn_ui_dashboard.py"
targets=(tests/test_vpn_ui_dashboard.py::test_compact_server_pane_restores_focus)
regression=(tests/test_vpn_ui_dashboard.py::test_compact_navigation_and_theme_selection
    tests/test_vpn_ui_dashboard.py::test_compact_map_opens_other_country_without_switching)
record() {
    local phase=$1 rc=0
    run_suite "$@" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
record BASELINE "$work/parent" offscreen "${targets[@]}"
record TARGET "$work/candidate" offscreen "${targets[@]}"
record DASHBOARD "$work/candidate" offscreen tests/test_vpn_ui_dashboard.py
record WINDOW "$work/candidate" offscreen tests/test_vpn_ui_window.py
record SIDEBAR "$work/candidate" offscreen tests/test_vpn_ui_sidebar.py
record X11 "$work/candidate" xcb "${targets[@]}" "${regression[@]}"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 480 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-compact-server-focus.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p2-gui-compact-server-focus.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и контрольные суммы. Для PIN, IMAGE, PACKAGES, BASELINE, TARGET, DASHBOARD, WINDOW, SIDEBAR, X11, SHUTDOWN и APPLY=SKIPPED приведите исход и фактический счётчик. Для каждого отказа родителя укажите, какой элемент получил фокус и какой ожидался. Подтвердите ноль действий на шлюзе. Для первой незавершённой фазы укажите причину.
