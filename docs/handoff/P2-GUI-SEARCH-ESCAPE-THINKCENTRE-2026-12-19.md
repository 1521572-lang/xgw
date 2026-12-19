# ThinkCentre · P2 · Escape в поиске серверов Qt

Откройте поиск серверов через Ctrl+F в широком и компактном окне. При непустом запросе Escape очищает поле, возвращает исходный список стран и сохраняет фокус в поиске. В компактном окне второй Escape закрывает раскрытую панель и возвращает фокус на кнопку, с которой вошли в поиск. При фокусе вне поиска Escape закрывает панель и сохраняет запрос. Для рабочего шлюза `APPLY=SKIPPED`.

[Отчёт о системной приёмке предыдущего архива](https://github.com/1521572-lang/xgw/blob/6deb1f3ee8c08bf9628de47e0c154260f552aee2/docs/reports/2026-12-19T0045Z_p1-gui-search-shortcut-system.md) · [Кандидат](https://github.com/1521572-lang/xgw/commit/abd9c3a8f2ec286c7fbb3a3de58529bc88a12b3a)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-search-escape-2026-12-19-abd9c3a8` |
| Последний отчёт очереди | `6deb1f3ee8c08bf9628de47e0c154260f552aee2` |
| Кандидат | `abd9c3a8f2ec286c7fbb3a3de58529bc88a12b3a` |
| Родитель и предок бандла | `9fcb55aab3f6856599dcdccad13a5ec915dc70ea` |
| Ветка бандла | `refs/heads/codex/gui-search-escape-20261219` |
| SHA-256 бандла | `5e0fbe6bd8a55ab8268db8d0630174e9bb42f09112d9cd00faac52ccc8518edd` |
| SHA-256 candidate.tar | `f06e14392ce37624cdac12f05036ea4bd2aff0609e6d9de3757275a2875dbbb5` |
| SHA-256 parent.tar | `c942388f17ff59cd816e755a58631430cea452b671d272d40c2d9a0b4811da99` |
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
code=abd9c3a8f2ec286c7fbb3a3de58529bc88a12b3a
parent=9fcb55aab3f6856599dcdccad13a5ec915dc70ea
report=6deb1f3ee8c08bf9628de47e0c154260f552aee2
ref=refs/heads/codex/gui-search-escape-20261219
card=docs/handoff/P2-GUI-SEARCH-ESCAPE-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p2-gui-search-escape.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-search-escape.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 5e0fbe6bd8a55ab8268db8d0630174e9bb42f09112d9cd00faac52ccc8518edd "$pin_dir/code.bundle" | sha256sum --strict -c -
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
    f06e14392ce37624cdac12f05036ea4bd2aff0609e6d9de3757275a2875dbbb5 candidate.tar \
    c942388f17ff59cd816e755a58631430cea452b671d272d40c2d9a0b4811da99 parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-search-escape.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родителе с тестом кандидата ожидаются два отказа на проверке пустого поля (`wide`, `compact`) и один успешный сценарий (`outside`). В `wide` запрос сохраняется, в `compact` панель закрывается с действующим фильтром. На кандидате нужны TARGET 3/3, DASHBOARD 80/80, WINDOW 9/9, SIDEBAR 40/40 и X11 12/12. В X11 повторите также три сценария Ctrl+F и шесть сценариев возврата фокуса из компактной панели. Фикстура проверяет отсутствие запросов на изменение шлюза.
~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /tmp/xgw-gui-search-escape.XXXXXXXX)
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
targets=(tests/test_vpn_ui_dashboard.py::test_search_escape_clears_only_focused_query)
regression=(
    tests/test_vpn_ui_dashboard.py::test_search_shortcut_reselects_current_query
    tests/test_vpn_ui_dashboard.py::test_compact_server_pane_restores_focus
)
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
qemu-img check -f qcow2 "$pin_dir/noble-gui-search-escape.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p2-gui-search-escape.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и контрольные суммы. Для PIN, IMAGE, PACKAGES, BASELINE, TARGET, DASHBOARD, WINDOW, SIDEBAR, X11, SHUTDOWN и APPLY=SKIPPED приведите исход и фактический счётчик. Для `BASELINE` укажите результат каждого параметра `wide`, `compact` и `outside`. Зафиксируйте запрос, список стран, положение фокуса и состояние панели после Escape. В `compact` укажите, закрылась ли панель после второго Escape и куда вернулся фокус. Для первой незавершённой фазы укажите причину.
