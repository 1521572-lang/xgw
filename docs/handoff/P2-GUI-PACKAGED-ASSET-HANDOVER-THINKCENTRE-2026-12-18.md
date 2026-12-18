# ThinkCentre · P2 · Замена открытого Qt-окна после обновления ресурсов

Принятый системный прогон подтвердил байты `sidebar.py` на семи этапах. Проверьте следующий шаг обновления рабочего стола в отдельной Noble VM. На родительской ревизии повторный запуск с изменённой картой, иконкой или иллюстрацией поднимает прежнее окно с прежним кэшем. Кандидат учитывает содержимое поставляемых ресурсов при выборе экземпляра. При одинаковых файлах повторный запуск должен поднимать одно существующее окно.

[Отчёт установки и отката aa617501](https://github.com/1521572-lang/xgw/blob/aa617501cfe0e04a6951d038f8ea6aaae8dfb3d9/docs/reports/2026-12-18T0832Z_p1-gui-server-action-focus-system.md) · [Кандидат 82b13240](https://github.com/1521572-lang/xgw/commit/82b13240e0ce518b46ed8edb978e2914be2f058a)

| Поле | Закреплённое значение |
| --- | --- |
| ID | p2-gui-packaged-asset-handover-2026-12-18-82b13240 |
| Последний отчёт очереди | `aa617501cfe0e04a6951d038f8ea6aaae8dfb3d9` |
| Кандидат | `82b13240e0ce518b46ed8edb978e2914be2f058a` |
| Родитель и предок бандла | `d465bac41ad399aa85339576f730658eefd732c0` |
| Ветка бандла | `refs/heads/codex/gui-packaged-asset-handover-20261218` |
| SHA-256 бандла | `40633c7fae25374e532237339749b4699aa32df037e90f1a0640dcd8589da64b` |
| SHA-256 candidate.tar | `773a5bf5ff90ea4645a16b7df91d001c75143127bdb7218b9eefb77594de9b35` |
| SHA-256 parent.tar | `b9d8fbdc85c35931a7371c8fd477c170449fdcb7fe7a6854cc7b6bd6c61f47ad` |
| SHA-256 списка изменённых путей | `e7c5f4caa03a50bd3f31568584d0116d1a5b2f37838372ea10da4c23f52b3847` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` из NEXT_STEP и абсолютный путь `XGW_ACCEPTED_VM_IMAGE` к принятому qcow2. Используйте одноразовый оверлей. Архивы исходников и контрольные суммы передайте на отдельном диске `readonly=on`, смонтированном с `ro`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=82b13240e0ce518b46ed8edb978e2914be2f058a
parent=d465bac41ad399aa85339576f730658eefd732c0
report=aa617501cfe0e04a6951d038f8ea6aaae8dfb3d9
ref=refs/heads/codex/gui-packaged-asset-handover-20261218
card=docs/handoff/P2-GUI-PACKAGED-ASSET-HANDOVER-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p2-gui-packaged-asset-handover.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-asset-handover.XXXXXXXX)
mkdir -m 700 -- "$pin_dir/input"
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 40633c7fae25374e532237339749b4699aa32df037e90f1a0640dcd8589da64b "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' tests/test_gui_qt.py vpn_ui/main_xgw.py | diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' e7c5f4caa03a50bd3f31568584d0116d1a5b2f37838372ea10da4c23f52b3847 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
for tree in candidate parent; do
    revision=$code
    if [[ "$tree" == parent ]]; then revision=$parent; fi
    git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/input/$tree.tar" "$revision"
done
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf '%s  %s\n' \
    773a5bf5ff90ea4645a16b7df91d001c75143127bdb7218b9eefb77594de9b35 candidate.tar \
    b9d8fbdc85c35931a7371c8fd477c170449fdcb7fe7a6854cc7b6bd6c61f47ad parent.tar >"$pin_dir/input/sources.sha256"
(cd "$pin_dir/input" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-asset-handover.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение, проверка и регрессия в VM

Используйте обычного пользователя, одну измерительную VM с `-nic none` и временные HOME, XDG и XGW_ROOT. Для подготовки зависимостей подходит отдельная загрузка оверлея с сетью и подписанными пакетами Ubuntu. В измерительном госте нужны Python с pytest, PyQt6/QtSvg, Xvfb, xauth и dbus-run-session. Задайте абсолютные `TEST_PY` и `XGW_INPUT_DIR`.

На родителе ожидаются пять отказов именно по отпечатку или передаче сокета и одна успешная проверка прежних правил. На кандидате нужны TARGET 6/6 и X11 8/8. В X11 входят шесть новых проверок, прежняя передача сокета при обновлении кода и штатный запуск запасного интерфейса. Полная регрессия offscreen покрывает основное и запасное окна, боковую панель и карту. Артефакты каждого прогона сохраняйте отдельно.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /tmp/xgw-gui-asset-handover.XXXXXXXX)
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
    timeout -k 15s 15m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "${launcher[@]}" \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
record() {
    local phase=$1 rc=0
    run_suite "$@" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
install -m 0600 -- "$work/candidate/tests/test_gui_qt.py" "$work/parent/tests/test_gui_qt.py"
targets=(
    tests/test_gui_qt.py::test_proton_launch_stamp_changes_with_packaged_asset
    tests/test_gui_qt.py::test_proton_launch_stamp_tracks_optional_packaged_asset_presence
    tests/test_gui_qt.py::test_proton_launch_stamp_keeps_existing_code_and_frame_rules
    tests/test_gui_qt.py::test_proton_asset_update_replaces_open_instance
)
record BASELINE "$work/parent" offscreen "${targets[@]}"
record TARGET "$work/candidate" offscreen "${targets[@]}"
record X11 "$work/candidate" xcb "${targets[@]}" \
    tests/test_gui_qt.py::test_new_version_replaces_the_open_window_of_the_old_one \
    tests/test_gui_qt.py::test_launcher_default_and_persistent_builtin_rollback
record REGRESSION "$work/candidate" offscreen \
    tests/test_gui_qt.py tests/test_vpn_ui_window.py tests/test_vpn_ui_dashboard.py \
    tests/test_vpn_ui_sidebar.py tests/test_vpn_ui_map_visibility.py
~~~

## C. Поставка в изолированном префиксе

Штатный помощник `docs.helpers.gui_dashboard_prefix.stage` помещает код и ресурсы кандидата во временный префикс. Из отдельного Python проверьте, что `import_root` и манифест указывают туда, сверив `main_xgw.py` и карту с деревом кандидата. Измените байты карты только в этом префиксе, проверьте смену отпечатка и его исходное значение после восстановления. Используйте Bash той же гостевой сессии.

~~~bash
set -euo pipefail
(
    cd "$work/candidate"
    timeout -k 5s 240s env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        PYTHONPATH=.:src XGW_ROOT="$work/prefix" "$TEST_PY" -B -P - "$work/prefix" <<'PY'
import os
import sys
from pathlib import Path
from docs.helpers.gui_dashboard_prefix import stage

prefix = Path(sys.argv[1])
prefix.mkdir(mode=0o700)
stage(Path.cwd(), prefix, os.environ.copy())
PY
    timeout -k 5s 60s env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        "$TEST_PY" -I -B - "$work/prefix" "$work/candidate" <<'PY'
import sys
from pathlib import Path

prefix, candidate = map(Path, sys.argv[1:])
lib = prefix / "opt/xgw/lib"
sys.path.insert(0, str(lib))
from xgw.gui.bundle import MANIFEST, import_root

desktop = import_root()
assert desktop == lib / "xgw/_desktop"
assert MANIFEST == lib / "xgw/gui/proton-files.txt"
assert MANIFEST.read_bytes() == (candidate / "src/xgw/gui/proton-files.txt").read_bytes()
sys.path.insert(0, str(desktop))
from vpn_ui import main_xgw

entry = desktop / "vpn_ui/main_xgw.py"
assert Path(main_xgw.__file__) == entry
assert entry.read_bytes() == (candidate / "vpn_ui/main_xgw.py").read_bytes()
asset = desktop / "vpn_ui/assets/map_points.json"
original = asset.read_bytes()
assert original == (candidate / "vpn_ui/assets/map_points.json").read_bytes()
before = main_xgw._instance_stamp(False)
assert main_xgw._instance_stamp(False) == before
try:
    asset.write_bytes(original + b"\n")
    assert main_xgw._instance_stamp(False) != before
finally:
    asset.write_bytes(original)
assert main_xgw._instance_stamp(False) == before
print("PREFIX=PASS IMPORTS=INSTALLED_PREFIX ASSET_HANDOVER=PASS RESTORE=MATCH")
PY
) 2>&1 | tee "$work/PREFIX.log"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

## D. Завершение гостя и отчёт

Сохраните JUnit, логи и полный список результатов. В гостевой консоли выполните один `sudo -n systemctl poweroff`. Дождитесь QEMU в запустившей его оболочке. Проверьте образ и журнал с хоста, затем удалите временные образы, диск входов и seed.

~~~bash
set -euo pipefail
[[ "${HOST_PY:?}" = /* && -x "$HOST_PY" && "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-asset-handover.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-rc "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один `docs/reports/<UTC>_p2-gui-packaged-asset-handover.md`. Укажите SHA ТЗ, отчёта, кандидата, родителя и контрольные суммы входов. Для каждой фазы запишите итог, счётчик и первую причину любого отказа или пропуска. Регрессия проходит без падений и неожиданных пропусков. Подтвердите одиночный экземпляр при совпадении байтов и освобождение сокета при замене. Рабочий шлюз и рабочий графический сеанс остаются вне этого ТЗ. `APPLY=SKIPPED`.
