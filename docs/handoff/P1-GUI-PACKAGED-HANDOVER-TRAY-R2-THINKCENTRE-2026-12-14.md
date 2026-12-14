# ThinkCentre · P1 · Завершение PACKED для пакета GUI с заменой окна

Flash, завершите фазу PACKED для уже собранного архива `77877ecd`. На этой поставке приняты 40 проверок, две одинаковые сборки, состав из 635 файлов, замена открытого окна при обновлении и откате для обоих вариантов GUI. Команда из первой карточки использовала `--tray-auto`, а помощник в ветке поставки поддерживал только `--tray`. Возьмите принятый автоматический стенд из `83242d2f` отдельным архивом исходников. Через него проверьте байты того же пакета. [Отчёт по поставке](https://github.com/1521572-lang/xgw/blob/09575c3183cd1ad6337e6669a718327954677fb3/docs/reports/2026-12-14T1846Z_p1-gui-packaged-handover.md) · [Приёмка автоматического стенда](https://github.com/1521572-lang/xgw/blob/d697088f6f8c9276eb00ce275793f9f95e5ad906/docs/reports/2026-12-14T1726Z_p1-gui-packaged-tray-xvfb.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-handover-tray-r2-2026-12-14-77877ecd` |
| Последний отчёт очереди | `09575c3183cd1ad6337e6669a718327954677fb3` |
| Исходник пакета | `77877ecde63c46392c739c0f8c4e80df4706f88a` |
| SHA-256 архива пакета | `02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f` |
| ТЗ и предок бандла пакета | `b42dfb94e4c4a2cff2f36b2d0ea7b99560356656` и `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| SHA-256 бандла пакета | `3c23915ca844da2a23263b8d7b916539f0d6d5d1c93cd5a131bf6342dad0f679` |
| Исходник автоматического стенда | `83242d2fccf28303aaf040f28d8c1b22f04a0759` |
| ТЗ и предок бандла стенда | `8723d4a9d9ae8cea9eaf40b772a49e40bb2344ca` и `1a3a25d8d116a96d3ad3a4f3bcda8a62252b3b45` |
| SHA-256 бандла стенда | `fe4976ad0a66cdfc6951b8e249ed12d5964eb31d665343a688af5d9b52577be3` |
| Принятый отчёт по стенду | `d697088f6f8c9276eb00ce275793f9f95e5ad906` |
| Исходник для возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление пакета и стенда

Выполните на ThinkCentre обычным пользователем. Укажите полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Если уже собранный пакет сохранён, укажите его абсолютный путь в `XGW_GUI_PACKAGE_ARCHIVE`. При отсутствии кеша блок собирает пакет из закреплённого исходника и требует прежний SHA-256. Для сборки нужна та же цепочка инструментов, что в отчёте. Передайте три архива и `sources.sha256` локальным диском в одноразовую копию Ubuntu 24.04.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
report=09575c3183cd1ad6337e6669a718327954677fb3
package_task=b42dfb94e4c4a2cff2f36b2d0ea7b99560356656
package=77877ecde63c46392c739c0f8c4e80df4706f88a
package_base=06fbbf65bd517adbe1fdcd47b5690b60ae564a6b
runner_task=8723d4a9d9ae8cea9eaf40b772a49e40bb2344ca
runner=83242d2fccf28303aaf040f28d8c1b22f04a0759
runner_base=1a3a25d8d116a96d3ad3a4f3bcda8a62252b3b45
runner_report=d697088f6f8c9276eb00ce275793f9f95e5ad906
installed=1914cda32d140b71616a1557dafd83abffc46d3e
card=docs/handoff/P1-GUI-PACKAGED-HANDOVER-TRAY-R2-THINKCENTRE-2026-12-14.md
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-packed-r2.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$package_base" "$runner_base" "$installed"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
for ancestor in "$report" "$runner_report" "$package_task" "$runner_task"; do
    git -C "$repo" merge-base --is-ancestor "$ancestor" "$task"
done
verify_bundle() {
    local bundle_task=$1 artifact=$2 digest=$3 ref=$4 code=$5 output=$6
    test "$(git -C "$repo" log -1 --format=%H "$bundle_task" -- "$artifact")" = "$bundle_task"
    git -C "$repo" show "$bundle_task:$artifact" >"$output"
    printf '%s  %s\n' "$digest" "$output" | sha256sum --strict -c -
    git -C "$repo" bundle verify "$output"
    test "$(git bundle list-heads "$output")" = "$code $ref"
    git -C "$repo" fetch --no-tags "$output" "$ref"
    test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
}
verify_bundle "$package_task" docs/handoff/artifacts/xgw-p1-gui-packaged-handover.bundle \
    3c23915ca844da2a23263b8d7b916539f0d6d5d1c93cd5a131bf6342dad0f679 \
    refs/heads/codex/gui-packaged-handover-20261214 "$package" "$pin_dir/package.bundle"
verify_bundle "$runner_task" docs/handoff/artifacts/xgw-p1-gui-packaged-tray-xvfb.bundle \
    fe4976ad0a66cdfc6951b8e249ed12d5964eb31d665343a688af5d9b52577be3 \
    refs/heads/test/p1-gui-packaged-tray-xvfb-20261214 "$runner" "$pin_dir/runner.bundle"
test "$(git -C "$repo" rev-parse "$package^^")" = "$package_base"
test "$(git -C "$repo" rev-parse "$runner^")" = "$runner_base"
git -C "$repo" archive -o "$pin_dir/runner.tar" "$runner" -- \
    docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py \
    docs/helpers/install_code_readiness.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/noble_vm_baseline.sh tests/fixtures/gui/state-work.json
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "$installed"
archive=${XGW_GUI_PACKAGE_ARCHIVE:-}
if [[ -z "$archive" ]]; then
    build_python=${BUILD_PY:-/usr/bin/python3}
    [[ "$build_python" = /* && -x "$build_python" ]]
    mkdir -- "$pin_dir/build"
    git -C "$repo" archive "$package" | tar -xf - -C "$pin_dir/build"
    "$build_python" -B "$pin_dir/build/packaging/build_release.py" --output "$pin_dir/dist"
    shopt -s nullglob
    archives=("$pin_dir"/dist/xgw-*-linux-*-zapret2.tar.gz)
    test "${#archives[@]}" -eq 1
    archive=${archives[0]}
fi
[[ "$archive" = /* && -f "$archive" ]]
printf '%s  %s\n' 02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f "$archive" | sha256sum --strict -c -
install -m 0600 -- "$archive" "$pin_dir/packed.tar.gz"
(cd "$pin_dir" && sha256sum runner.tar installed-base.tar packed.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-packed-r2.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. PACKED в одноразовой VM

Для стенда нужны PyQt6/QtSvg, Xvfb, xauth, trayer, xdotool, D-Bus и рабочий плагин xcb. При необходимости установите зависимости из подписанных репозиториев Ubuntu в одноразовой копии, выключите её и запустите без сетевого адаптера. Запишите версии пакетов. Проверьте `--help` стенда перед прогоном.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-packed-r2.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' 02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f "$XGW_INPUT_DIR/packed.tar.gz" | sha256sum --strict -c -
mkdir -m 700 -- "$work/runner" "$work/installed-base" "$work/unpacked" "$work/home" "$work/tmp"
tar -xf "$XGW_INPUT_DIR/runner.tar" -C "$work/runner"
tar -xf "$XGW_INPUT_DIR/installed-base.tar" -C "$work/installed-base"
"$TEST_PY" -I -B - "$XGW_INPUT_DIR/packed.tar.gz" "$work/unpacked" <<'PY'
import sys
import tarfile

with tarfile.open(sys.argv[1], "r:gz") as payload:
    payload.extractall(sys.argv[2], filter="data")
PY
test -d "$work/unpacked/xgw"
cd "$work/runner"
bash docs/helpers/noble_vm_baseline.sh
runner_env=(env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
    PYTHONPATH="$work/runner" "$TEST_PY" -B -P -m docs.helpers.gui_dashboard_prefix)
"${runner_env[@]}" --help >"$work/RUNNER_HELP.log"
grep -Fq -- '--tray-auto' "$work/RUNNER_HELP.log"
printf 'RUNNER=PASS\n'
rc=0
timeout -k 15s 12m "${runner_env[@]}" "$work/installed-base" --source "$work/unpacked/xgw" \
    --fixture-wan --fixture-status --tray-auto >"$work/PACKED.log" 2>&1 || rc=$?
printf 'PACKED RC=%s\n' "$rc"
test "$rc" -eq 0
test "$(grep -Fxc 'MANIFEST=MATCH FILES=631' "$work/PACKED.log")" -eq 2
for expected in 'MANIFEST=MATCH FILES=635' 'WAN_FIXTURE=PASS RC=0' \
    'STATUS_FIXTURE=PASS RC=0' 'TRAY_ICON=DOCKED' 'ACTIVATION=MiddleClick' \
    'QUICK=VISIBLE' 'QUICK=CLOSED' 'TRAY_AUTO=PASS RC=0' 'RESTORE=PASS'; do
    grep -Fx "$expected" "$work/PACKED.log"
done
~~~

## C. Отчёт

После выключения VM повторно сверьте хеш исходного диска по `accepted-image.sha256`. Опубликуйте `docs/reports/<UTC>_p1-gui-packaged-handover-tray-r2.md` с SHA текущего ТЗ, исходника пакета, исходника стенда, обоих бандлов, хешем архива и итогами `PIN`, `IMAGE`, `PACKAGES`, `RUNNER` и `PACKED`. Запишите маркеры X11, графика, состояния и возврата либо код выхода и последнюю строку при неуспехе. Принятые IPC, PACKAGING, BUILD, PAYLOAD и HANDOVER относятся к тому же SHA архива, повторять их не требуется. Рабочий шлюз и desktop-сессия в прогоне не участвуют.
