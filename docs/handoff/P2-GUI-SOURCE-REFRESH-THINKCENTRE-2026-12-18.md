# ThinkCentre · P2 · Сохранение выбора при обновлении источников серверов Qt

Проверьте обновление квоты, имени и числа серверов при том же наборе источников. Строки списка и открытое меню источников должны сохранить выбранный элемент, а подсказки и подписи должны обновиться. После Enter пользователь может выбрать подсвеченный источник. При перестановке источников сохраняется выбранный ID, а при его удалении выбирается первый доступный источник. Для рабочего шлюза `APPLY=SKIPPED`.

[Отчёт системной приёмки Qt](https://github.com/1521572-lang/xgw/blob/e7622009fdfdb9e32bbbdb6ec59db5b85607fa3b/docs/reports/2026-12-18T1415Z_p1-gui-recent-map-system.md) · [Кандидат](https://github.com/1521572-lang/xgw/commit/e7504500e09f357f0959c33e747be9a6f9b5c06f)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-source-refresh-2026-12-18-e7504500` |
| Последний отчёт очереди | `e7622009fdfdb9e32bbbdb6ec59db5b85607fa3b` |
| Кандидат | `e7504500e09f357f0959c33e747be9a6f9b5c06f` |
| Родитель и предок бандла | `d2abf1c6c2fda10cd54b8711287315eb0c897530` |
| Ветка бандла | `refs/heads/codex/gui-source-refresh-20261218` |
| SHA-256 бандла | `bc0cda67ae5b46455f92fa68ed64afb24a6c5a42a0f5a7c43b97f6d208b41692` |
| SHA-256 candidate.tar | `b7c3c3b18b69aa9999e037062ad4fc0b11134a7854d0aa9acb41ae277fad5db7` |
| SHA-256 parent.tar | `803163eae3f14c4ce6c2edd2ed0872cf319a91a79925c17fd89273f350439c98` |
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
code=e7504500e09f357f0959c33e747be9a6f9b5c06f
parent=d2abf1c6c2fda10cd54b8711287315eb0c897530
report=e7622009fdfdb9e32bbbdb6ec59db5b85607fa3b
ref=refs/heads/codex/gui-source-refresh-20261218
card=docs/handoff/P2-GUI-SOURCE-REFRESH-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p2-gui-source-refresh.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-source-refresh.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' bc0cda67ae5b46455f92fa68ed64afb24a6c5a42a0f5a7c43b97f6d208b41692 "$pin_dir/code.bundle" | sha256sum --strict -c -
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
    b7c3c3b18b69aa9999e037062ad4fc0b11134a7854d0aa9acb41ae277fad5db7 candidate.tar \
    803163eae3f14c4ce6c2edd2ed0872cf319a91a79925c17fd89273f350439c98 parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-source-refresh.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родительской ревизии с файлом теста кандидата ожидаются два отказа: обновление метаданных пересоздаёт элементы источников в подписках и списке стран. Проверьте прежние сценарии перестановки и удаления. На кандидате нужны TARGET 4/4, DASHBOARD 74/74, WINDOW 9/9, SIDEBAR 27/27 и X11 6/6. Сверьте сохранение строки, подсвеченного пункта в открытом меню и фильтра поиска при обновлении метаданных. Подтвердите обновление подписи и подсказки, явный выбор через Enter и отсутствие запросов на изменение шлюза. В X11 дополнительно повторите переход к другому источнику и карту «Недавние» после смены источника.
~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /tmp/xgw-gui-source-refresh.XXXXXXXX)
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
install -m 0600 -- "$work/candidate/tests/test_vpn_ui_sidebar.py" \
    "$work/parent/tests/test_vpn_ui_sidebar.py"
targets=(tests/test_vpn_ui_sidebar.py::test_source_metadata_refresh_keeps_rows_and_pending_source
    tests/test_vpn_ui_sidebar.py::test_source_list_handles_structural_refresh)
regression=(tests/test_vpn_ui_sidebar.py::test_empty_search_points_to_other_sources
    "tests/test_vpn_ui_dashboard.py::test_map_markers_follow_visible_recent_servers[source]")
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
qemu-img check -f qcow2 "$pin_dir/noble-gui-source-refresh.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p2-gui-source-refresh.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и контрольные суммы. Для PIN, IMAGE, PACKAGES, BASELINE, TARGET, DASHBOARD, WINDOW, SIDEBAR, X11, SHUTDOWN и APPLY=SKIPPED приведите исход и фактический счётчик. Для отказов родителя укажите, какие элементы списка были пересозданы и что произошло с открытым меню. Подтвердите сохранение исходного источника до Enter, обновление подписи и подсказки и ноль действий на шлюзе. Для первой незавершённой фазы укажите причину.
