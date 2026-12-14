# ThinkCentre · P1 · Репетиция поставки GUI с предупреждением о серверах

Flash, соберите два архива Linux с принятым предупреждением о частичном отказе подписочных серверов. Проверьте окно из установленной копии в одноразовом префиксе и точный возврат к рабочей ревизии. Новый помощник добавляет проверку HEALTHY → DEGRADED → HEALTHY к существующему стенду с четырьмя WAN-отсчётами. [Отчёт о приёмке GUI](https://github.com/1521572-lang/xgw/blob/59228e814dd18ec2cac6312c2dc848b380e16544/docs/reports/2026-12-14T0536Z_p2-gui-degraded-status.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-release-degraded-2026-12-14-06fbbf65` |
| Кандидат и исходник новой поставки | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| Родитель и предок бандла | `8323396bbf4e691e5001bbd628c44389bf233d28` |
| Принятый GUI в VM | `9478a8b79f98145f204a818286ef8ff2f61661b1` |
| Прежний принятый исходник поставки | `d5026fb925b52c9f11c6c9590cfd45a9f559ad9e` |
| Исходник установленной ревизии | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Источник рабочего юнита | `ca7bc7a9a5953c78b915b66702b4dbd0d111ca13` |
| SHA-256 рабочего юнита | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| Ветка бандла | `refs/heads/test/p1-gui-release-degraded-20261214` |
| SHA-256 бандла | `97c8483a55a27d5f498ef0af8e4c3924cb12a87a928f77610e3c9a8d9a85e2cc` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте три архива исходников, юнит и sources.sha256 в VM. Загрузите одноразовый qcow2 без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=06fbbf65bd517adbe1fdcd47b5690b60ae564a6b
parent=8323396bbf4e691e5001bbd628c44389bf233d28
accepted=9478a8b79f98145f204a818286ef8ff2f61661b1
previous=d5026fb925b52c9f11c6c9590cfd45a9f559ad9e
installed=1914cda32d140b71616a1557dafd83abffc46d3e
historical_unit=ca7bc7a9a5953c78b915b66702b4dbd0d111ca13
ref=refs/heads/test/p1-gui-release-degraded-20261214
card=docs/handoff/P1-GUI-RELEASE-DEGRADED-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-release-degraded.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-degraded-release-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$historical_unit"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 97c8483a55a27d5f498ef0af8e4c3924cb12a87a928f77610e3c9a8d9a85e2cc "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$accepted" "$parent"
git -C "$repo" diff --quiet "$accepted" "$code" -- src vpn_ui packaging third_party \
    pyproject.toml config.example.toml
expected=$(printf '%s\n' docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py \
    tests/test_gui_dashboard_prefix.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/previous-release.tar" "$previous"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "$installed"
git -C "$repo" show "$historical_unit:packaging/xgw.service" >"$pin_dir/installed-unit.service"
printf '%s  %s\n' bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719 "$pin_dir/installed-unit.service" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum candidate.tar previous-release.tar installed-base.tar installed-unit.service >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-release-degraded.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Проверки в VM

Укажите TEST_PY как абсолютный путь к Python с pytest и PyQt6/QtSvg. XGW_INPUT_DIR указывает на каталог переданных файлов. Запустите группы в отдельных процессах. В контрольном проходе со старым кодом ожидаются успешный график и восстановление префикса, а STATUS_FIXTURE должен вернуть 1 с прежней надписью «Защищено». При иной причине падения сохраните её в отчёте.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
ulimit -c 0
work=$(mktemp -d /tmp/xgw-gui-release-degraded.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate previous-release installed-base; do
    mkdir "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"

run_suite() {
    local name=$1 rc=0 envdir="$work/$1-env"
    shift
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 PYTHONFAULTHANDLER=1 \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 15m "$TEST_PY" -B -P -m pytest \
            -o addopts= -o faulthandler_timeout=90 -p no:cacheprovider -q \
            --junitxml="$work/$name.xml" "$@") >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite HELPER tests/test_gui_dashboard_prefix.py
run_suite PACKAGING tests/test_build_release.py
run_suite WINDOW tests/test_vpn_ui_window.py
run_suite WINDOW_CONTRACTS tests/test_proton_code_live.py tests/test_proton_code_backup.py

prefix_trial() {
    local label=$1 source=$2 rc=0
    (cd "$work/candidate" && timeout -k 15s 10m "$TEST_PY" -B \
        -m docs.helpers.gui_dashboard_prefix "$work/installed-base" \
        --fixture-wan --fixture-status --source "$source") >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc"
    return "$rc"
}
old_rc=0
prefix_trial BASELINE "$work/previous-release" || old_rc=$?
test "$old_rc" -eq 1
grep -Fxq 'WAN_FIXTURE=PASS RC=0' "$work/BASELINE.log"
grep -Fxq 'STATUS_FIXTURE=FAIL RC=1' "$work/BASELINE.log"
grep -Fq "DEGRADED: expected ('Часть серверов недоступна', 'warn'), got ('Защищено', 'ok')" \
    "$work/BASELINE.log"
grep -Fxq 'RESTORE=PASS' "$work/BASELINE.log"
~~~

## C. Два архива и репетиция установленной копии

Запустите сборку в Noble с подготовленной цепочкой инструментов. По умолчанию BUILD_PY, BUILD_SOURCE и BUILD_OUTPUT используют TEST_PY, распакованный кандидат и временный каталог VM. Если зависимости сборки есть только на ThinkCentre, выполните этот блок обычным пользователем с абсолютными BUILD_PY, BUILD_SOURCE и BUILD_OUTPUT. BUILD_SOURCE должен указывать на свежую распаковку сверенного candidate.tar, а BUILD_OUTPUT — на новый временный каталог. Перенесите в VM архив и соответствующую контрольную сумму из dist-a. При отсутствии подходящей среды отметьте BUILD=BLOCKED и сохраните результаты B.

~~~bash
build_python=${BUILD_PY:-$TEST_PY}
build_source=${BUILD_SOURCE:-$work/candidate}
build_output=${BUILD_OUTPUT:-$work}
[[ "$build_python" = /* && "$build_source" = /* && "$build_output" = /* && "$EUID" != 0 ]]
for run in a b; do
    "$build_python" -B "$build_source/packaging/build_release.py" \
        --output "$build_output/dist-$run"
done
archives=("$build_output"/dist-a/xgw-*-linux-*-zapret2.tar.gz)
test "${#archives[@]}" -eq 1
archive=${archives[0]}
name=${archive##*/}
(cd "$build_output/dist-a" && sha256sum --strict -c -- "$name.sha256")
(cd "$build_output/dist-b" && sha256sum --strict -c -- "$name.sha256")
cmp -- "$archive" "$build_output/dist-b/$name"
sha256sum "$archive"
printf 'BUILD=PASS\n'
~~~

Продолжите в той же VM. Если архив перенесён с хоста, задайте PACKED_ARCHIVE абсолютным путём к нему. Положите рядом файл с тем же именем и суффиксом .sha256.

~~~bash
archive=${PACKED_ARCHIVE:-$work/dist-a/$name}
[[ "$archive" = /* && -f "$archive" ]]
(cd "${archive%/*}" && sha256sum --strict -c -- "${archive##*/}.sha256")
mkdir -- "$work/unpacked"
(
    cd "$work/candidate"
    "$TEST_PY" -B - "$archive" "$work" <<'PY'
import sys
import tarfile
from pathlib import Path

from docs.helpers.install_code_readiness import manifest

archive, work = map(Path, sys.argv[1:])
with tarfile.open(archive, "r:gz") as payload:
    payload.extractall(work / "unpacked", filter="data")
expected = manifest(work / "candidate")
actual = manifest(work / "unpacked/xgw")
if actual != expected:
    raise ValueError("archive payload differs from the pinned candidate")
print(f"PAYLOAD=MATCH FILES={len(actual)}")
PY
)

packed_rc=0
prefix_trial PACKED "$work/unpacked/xgw" || packed_rc=$?
test "$packed_rc" -eq 77
grep -Fxq 'TRAY=BLOCKED NO_DESKTOP_OR_NOT_REQUESTED' "$work/PACKED.log"
grep -Fxq 'WAN_FIXTURE=PASS RC=0' "$work/PACKED.log"
grep -Fxq 'COUNTERS=4 INTERVALS=3 ACTIVITY=YES' "$work/PACKED.log"
grep -Fxq 'STATUS_FIXTURE=PASS RC=0' "$work/PACKED.log"
grep -Fxq 'GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH' "$work/PACKED.log"
grep -Fxq 'RESTORE=PASS' "$work/PACKED.log"
~~~

Точный возврат отрепетируйте с базой 1914cda3 и байтами внешнего юнита из ca7bc7a9. Ожидаются CODE_INSTALL=PASS и EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK.

~~~bash
old_prefix="$work/installed-prefix"
mkdir -m 700 -- "$old_prefix"
(
    cd "$work/candidate"
    "$TEST_PY" -B - "$work/installed-base" "$old_prefix" "$work/base-payload.tar" \
        "$XGW_INPUT_DIR/installed-unit.service" <<'PY'
import hashlib
import os
import subprocess
import sys
from pathlib import Path

from docs.helpers.gui_dashboard_prefix import stage
from docs.helpers.proton_code_rehearsal import BACKUP_PATHS, UNIT

source, prefix, backup, unit_source = map(Path, sys.argv[1:])
body = unit_source.read_bytes()
if hashlib.sha256(body).hexdigest() != "bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719":
    raise ValueError("unexpected historical systemd unit")
stage(source, prefix, {**os.environ, "XGW_ROOT": str(prefix)})
unit = prefix / UNIT
unit.parent.mkdir(parents=True, exist_ok=True)
unit.write_bytes(body)
subprocess.run(
    ["/usr/bin/tar", "--create", "--format=pax", "--numeric-owner", "--directory", str(prefix),
     "--file", str(backup), "--", *(path.as_posix() for path in BACKUP_PATHS)],
    check=True, timeout=30,
)
PY
    timeout -k 15s 8m "$TEST_PY" -B -m docs.helpers.proton_code_rehearsal \
        --backup "$work/base-payload.tar" --source "$work/unpacked/xgw" --output "$work"
) | tee "$work/rollback.log"
grep -q '^CODE_INSTALL=PASS FILES=635 ' "$work/rollback.log"
grep -Fxq 'EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK' "$work/rollback.log"
~~~

## D. Отчёт

После остановки VM сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте docs/reports/<UTC>_p1-gui-release-degraded.md при любом исходе. Укажите полный SHA ТЗ, кандидата, родителя, рабочего кода и внешнего юнита, ветку и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, HELPER, PACKAGING, WINDOW, WINDOW_CONTRACTS, BASELINE, BUILD, PAYLOAD, PACKED, EXACT_ROLLBACK с числами и причинами отклонений. Сохраните локально оба архива и их полные суммы. Новое окно развёртывания оформляется отдельно после подтверждения архива. Все установки и возвраты в этом задании выполняются во временном префиксе.
