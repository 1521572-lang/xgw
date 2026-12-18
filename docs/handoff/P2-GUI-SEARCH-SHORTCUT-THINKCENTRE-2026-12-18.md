# ThinkCentre · P2 · Повторный Ctrl+F в поиске серверов Qt

Откройте поиск серверов в широком окне, в компактной панели через Ctrl+F и кнопкой поиска. Установите курсор в конец действующего запроса и нажмите Ctrl+F ещё раз. Весь запрос должен выделиться, а следующий ввод — заменить его и обновить список стран. Для рабочего шлюза `APPLY=SKIPPED`.

[Отчёт о готовности выпуска Qt](https://github.com/1521572-lang/xgw/blob/36c3f72837885f52b413ccf7d9b7cb59c626eb35/docs/reports/2026-12-18T2308Z_p1-gui-location-scroll-readiness.md) · [Кандидат](https://github.com/1521572-lang/xgw/commit/405825e583faf9abb9f172b9ed2b89cfdc725344)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-search-shortcut-2026-12-18-405825e5` |
| Последний отчёт очереди | `36c3f72837885f52b413ccf7d9b7cb59c626eb35` |
| Кандидат | `405825e583faf9abb9f172b9ed2b89cfdc725344` |
| Родитель и предок бандла | `b9430ea1f84bcc734df2f5c183c5e0d934da9d45` |
| Ветка бандла | `refs/heads/codex/gui-search-shortcut-20261218` |
| SHA-256 бандла | `bc1d4e0501d93876f24c021250548c1c96e124299051d3369645047792beb0ee` |
| SHA-256 candidate.tar | `4e97668446aa9e1c2a8e6df73dc6a771f73a52f350b595e46031b7ea92bffda7` |
| SHA-256 parent.tar | `63d41abbd40b3c30f42ccb5ce0552220dd2d75a2509aeb601b7bd61187200623` |
| SHA-256 списка изменённых путей | `1f722ab32aa43edc981e79186bda31c6bf08eed3914d9a56d2c13a75553969e7` |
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
code=405825e583faf9abb9f172b9ed2b89cfdc725344
parent=b9430ea1f84bcc734df2f5c183c5e0d934da9d45
report=36c3f72837885f52b413ccf7d9b7cb59c626eb35
ref=refs/heads/codex/gui-search-shortcut-20261218
card=docs/handoff/P2-GUI-SEARCH-SHORTCUT-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p2-gui-search-shortcut.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-search-shortcut.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' bc1d4e0501d93876f24c021250548c1c96e124299051d3369645047792beb0ee "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/sidebar.py vpn_ui/xgw/window.py | diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' 1f722ab32aa43edc981e79186bda31c6bf08eed3914d9a56d2c13a75553969e7 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' \
    4e97668446aa9e1c2a8e6df73dc6a771f73a52f350b595e46031b7ea92bffda7 candidate.tar \
    63d41abbd40b3c30f42ccb5ce0552220dd2d75a2509aeb601b7bd61187200623 parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-search-shortcut.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родителе с тестом кандидата ожидаются три отказа. Повторный Ctrl+F при фокусе в поиске не выделяет запрос в сценариях `wide-shortcut`, `compact-shortcut` и `compact-button`. На кандидате нужны TARGET 3/3, DASHBOARD 77/77, WINDOW 9/9, SIDEBAR 40/40 и X11 9/9. Дополнительно в X11 повторите шесть сценариев возврата фокуса из узкой панели. Фикстура проверяет отсутствие запросов на изменение шлюза.
~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /tmp/xgw-gui-search-shortcut.XXXXXXXX)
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
targets=(tests/test_vpn_ui_dashboard.py::test_search_shortcut_reselects_current_query)
regression=(tests/test_vpn_ui_dashboard.py::test_compact_server_pane_restores_focus)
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
qemu-img check -f qcow2 "$pin_dir/noble-gui-search-shortcut.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p2-gui-search-shortcut.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и контрольные суммы. Для PIN, IMAGE, PACKAGES, BASELINE, TARGET, DASHBOARD, WINDOW, SIDEBAR, X11, SHUTDOWN и APPLY=SKIPPED приведите исход и фактический счётчик. Для `BASELINE` укажите результат каждого параметра `wide-shortcut`, `compact-shortcut` и `compact-button`. Зафиксируйте состояние фокуса и выделения до и после Ctrl+F, текст после ввода и набор показанных стран. Для первой незавершённой фазы укажите причину.
