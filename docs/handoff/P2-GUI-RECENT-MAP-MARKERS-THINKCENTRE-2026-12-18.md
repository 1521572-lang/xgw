# ThinkCentre · P2 · Маркеры карты во вкладке «Недавние» Qt

Проверьте, что карта показывает страны серверов, видимых в истории текущего сеанса. Воспроизведите лишние маркеры на родительской ревизии и проверьте кандидата при заполненной истории, поиске, смене источника и новом входе. Отдельно проверьте возврат маркеров после очистки поиска и появление маркера после подтверждённого подключения. Для рабочего шлюза `APPLY=SKIPPED`.

[Отчёт системной приёмки Qt](https://github.com/1521572-lang/xgw/blob/d4492eafbfa55033cf88a9f7342c4931ab3d74ad/docs/reports/2026-12-18T1254Z_p1-gui-compact-server-system.md) · [Кандидат](https://github.com/1521572-lang/xgw/commit/2373594d350ca540e16203cbf21f3b8f79912756)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-recent-map-markers-2026-12-18-2373594d` |
| Последний отчёт очереди | `d4492eafbfa55033cf88a9f7342c4931ab3d74ad` |
| Кандидат | `2373594d350ca540e16203cbf21f3b8f79912756` |
| Родитель и предок бандла | `1a421201b6ac6116abff8a24187a8241ae5bfb8e` |
| Ветка бандла | `refs/heads/codex/gui-recent-map-markers-20261218` |
| SHA-256 бандла | `db0d83dde4638a5cea7b77823ed795f4a751eee5f30f5ccc3988af7653c16a1d` |
| SHA-256 candidate.tar | `589bb980b8d1b508d99ed02b47f5724d408624b78027a66b2ba12c9b21dfe5cb` |
| SHA-256 parent.tar | `7c5ef925c98e189ae93f50b8ceefafebd3fdf32ce66881e3ced42a8db66dc9fd` |
| SHA-256 списка изменённых путей | `5ae934afbc4952617a6422ac686b362ca0b3a24ae68013653dbc337964d8e8d4` |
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
code=2373594d350ca540e16203cbf21f3b8f79912756
parent=1a421201b6ac6116abff8a24187a8241ae5bfb8e
report=d4492eafbfa55033cf88a9f7342c4931ab3d74ad
ref=refs/heads/codex/gui-recent-map-markers-20261218
card=docs/handoff/P2-GUI-RECENT-MAP-MARKERS-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p2-gui-recent-map-markers.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-recent-map-markers.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' db0d83dde4638a5cea7b77823ed795f4a751eee5f30f5ccc3988af7653c16a1d "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/sidebar.py | diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' 5ae934afbc4952617a6422ac686b362ca0b3a24ae68013653dbc337964d8e8d4 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' \
    589bb980b8d1b508d99ed02b47f5724d408624b78027a66b2ba12c9b21dfe5cb candidate.tar \
    7c5ef925c98e189ae93f50b8ceefafebd3fdf32ce66881e3ced42a8db66dc9fd parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-recent-map-markers.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родительской ревизии запустите четыре сценария с файлом теста кандидата. Зафиксируйте фактические строки истории и маркеры. Ожидается воспроизведение лишних стран на карте у заполненной истории и при пустой выборке после поиска, смены источника или нового входа. На кандидате нужны TARGET 4/4, DASHBOARD 74/74, WINDOW 9/9, SIDEBAR 23/23 и X11 6/6. Сохраните порядок истории, отметку текущего подключения, фильтрацию по источнику и карту вкладки «Страны». В X11 дополнительно проверьте открытие страны с карты и использование карты в узком окне. Панель работает на фикстуре. Запросов на изменение шлюза быть не должно.
~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /tmp/xgw-gui-recent-map-markers.XXXXXXXX)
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
targets=(tests/test_vpn_ui_dashboard.py::test_map_markers_follow_visible_recent_servers)
regression=(tests/test_vpn_ui_dashboard.py::test_map_opens_country_and_recents_only_record_confirmed_servers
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
qemu-img check -f qcow2 "$pin_dir/noble-gui-recent-map-markers.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p2-gui-recent-map-markers.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и контрольные суммы. Для PIN, IMAGE, PACKAGES, BASELINE, TARGET, DASHBOARD, WINDOW, SIDEBAR, X11, SHUTDOWN и APPLY=SKIPPED приведите исход и фактический счётчик. Для каждого отказа родителя укажите показанные страны и ожидаемые страны. Подтвердите ноль действий на шлюзе, возврат карты после очистки поиска и новую историю после подтверждённого подключения. Для первой незавершённой фазы укажите причину.
