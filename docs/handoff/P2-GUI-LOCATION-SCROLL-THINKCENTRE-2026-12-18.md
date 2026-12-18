# ThinkCentre · P2 · Сохранение прокрутки списков «Страны» и «Недавние» Qt при обновлении

Прокрутите списки «Страны» и «Недавние» до частично видимой верхней строки и добавьте сервер выше неё. После обновления верхняя строка и её вертикальное положение должны сохраниться. Проверьте заголовок страны, сервер в группе и строку недавнего подключения. В самом верху списка новое подключение должно оставаться видимым. При удалении верхней видимой строки сохраняется прежнее смещение, если оно помещается в обновлённый список. Для рабочего шлюза `APPLY=SKIPPED`.

[Отчёт системной приёмки Qt](https://github.com/1521572-lang/xgw/blob/5dec410062d9659a9ea4e4cddb8f275157d8baa3/docs/reports/2026-12-18T1855Z_p1-gui-country-search-system.md) · [Кандидат](https://github.com/1521572-lang/xgw/commit/8377166f33b9a25590cd839462ad43b04c0c9c04)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-location-scroll-2026-12-18-8377166f` |
| Последний отчёт очереди | `5dec410062d9659a9ea4e4cddb8f275157d8baa3` |
| Кандидат | `8377166f33b9a25590cd839462ad43b04c0c9c04` |
| Родитель и предок бандла | `064e3cac654cce719706fa2b1595d91a784b8c09` |
| Ветка бандла | `refs/heads/codex/gui-location-scroll-20261218` |
| SHA-256 бандла | `7842bf8052bdf03694c9566e8112472dbd1224ef4166c1150073b067c4ef31b1` |
| SHA-256 candidate.tar | `0b41912f366ba4a3909473e0cce83df8f153784723c518b2d78e20875fa912ae` |
| SHA-256 parent.tar | `fd27f7b7fc112f46dd049e891744b641465dc93631248d4a05aa30bcf7165729` |
| SHA-256 списка изменённых путей | `29f25d9f49fedb684126404d73e5476767590a5f005fb1cb7f8e4b6fb5aeea91` |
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
code=8377166f33b9a25590cd839462ad43b04c0c9c04
parent=064e3cac654cce719706fa2b1595d91a784b8c09
report=5dec410062d9659a9ea4e4cddb8f275157d8baa3
ref=refs/heads/codex/gui-location-scroll-20261218
card=docs/handoff/P2-GUI-LOCATION-SCROLL-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p2-gui-location-scroll.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-location-scroll.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 7842bf8052bdf03694c9566e8112472dbd1224ef4166c1150073b067c4ef31b1 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' tests/test_vpn_ui_sidebar.py vpn_ui/xgw/locations.py | diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' 29f25d9f49fedb684126404d73e5476767590a5f005fb1cb7f8e4b6fb5aeea91 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' \
    0b41912f366ba4a3909473e0cce83df8f153784723c518b2d78e20875fa912ae candidate.tar \
    fd27f7b7fc112f46dd049e891744b641465dc93631248d4a05aa30bcf7165729 parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-location-scroll.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. Если для X11 нужны зависимости из подписанных репозиториев Ubuntu, установите их только внутри одноразовой копии и перезапустите гостя без адаптера перед прогоном.

На родителе с файлом теста кандидата ожидаются три отказа и два прохода. При добавлении сервера выше видимой области прежнее смещение в пикселях сдвигает видимую строку в сценариях `country-server`, `country-heading` и `recent-server`. Сценарии `top` и `removed` должны пройти на обеих ревизиях. На кандидате нужны TARGET 5/5, DASHBOARD 74/74, WINDOW 9/9, SIDEBAR 40/40 и X11 9/9. В X11 дополнительно повторите четыре прежних случая очистки поиска и смены источника. Подтвердите ноль действий на шлюзе.
~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /tmp/xgw-gui-location-scroll.XXXXXXXX)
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
targets=(tests/test_vpn_ui_sidebar.py::test_location_refresh_retains_first_visible_row
    tests/test_vpn_ui_sidebar.py::test_recent_refresh_keeps_newest_visible_or_falls_back)
regression=(tests/test_vpn_ui_sidebar.py::test_country_search_restores_expansion
    tests/test_vpn_ui_sidebar.py::test_country_search_starts_with_default_expansion)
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
qemu-img check -f qcow2 "$pin_dir/noble-gui-location-scroll.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p2-gui-location-scroll.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и контрольные суммы. Для PIN, IMAGE, PACKAGES, BASELINE, TARGET, DASHBOARD, WINDOW, SIDEBAR, X11, SHUTDOWN и APPLY=SKIPPED приведите исход и фактический счётчик. Для `BASELINE` укажите результат каждого параметра `country-server`, `country-heading`, `recent-server`, `top` и `removed`. Для скроллированных случаев зафиксируйте первую видимую строку, положение её верхнего края, значение полосы прокрутки и выбранную строку до и после обновления. Подтвердите отсутствие запросов на изменение шлюза. Для первой незавершённой фазы укажите причину.
