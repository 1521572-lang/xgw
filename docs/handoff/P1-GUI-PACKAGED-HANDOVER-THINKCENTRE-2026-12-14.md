# ThinkCentre · P1 · Поставка GUI с заменой открытого окна

Flash, соберите пакет Linux из ветки поставки. Она начинается от ранее принятого архива `06fbbf65` и переносит уже проверенное исправление гонки. В составе архива должны измениться два файла GUI. В приватном Xvfb проверьте, что при запуске после обновления открытое окно прежней версии закрывается, повторный запуск оставляет то же окно, а запуск после отката снова заменяет окно. Повторите для встроенного окна и Proton. [Приёмка гонки](https://github.com/1521572-lang/xgw/blob/5cdcfcc45c9cfcc3dd7c15a7855d629a7e11f152/docs/reports/2026-12-14T1813Z_p1-gui-single-instance-startup.md) · [Приёмка предыдущего архива](https://github.com/1521572-lang/xgw/blob/b959523cb65b3b58274420f203ea4570c2bb66f7/docs/reports/2026-12-14T0612Z_p1-gui-release-degraded.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-handover-2026-12-14-77877ecd` |
| Кандидат и исходник пакета | `77877ecde63c46392c739c0f8c4e80df4706f88a` |
| Родитель кандидата | `2a1de16586ebae0dc919ae61e4207df52eac014c` |
| Предок бандла и прежняя поставка GUI | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| SHA-256 прежней поставки | `2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273` |
| Принятое исправление на рабочей ветке | `7843281366019e59c0cfcef4074d6112cd1e49e7` |
| Последний отчёт очереди | `5cdcfcc45c9cfcc3dd7c15a7855d629a7e11f152` |
| Ветка бандла | `refs/heads/codex/gui-packaged-handover-20261214` |
| SHA-256 бандла | `3c23915ca844da2a23263b8d7b916539f0d6d5d1c93cd5a131bf6342dad0f679` |
| Ревизия установленного кода для репетиции | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки, абсолютные `XGW_ACCEPTED_VM_IMAGE` и `XGW_ACCEPTED_GUI_ARCHIVE`. При отсутствии кеша прежний архив можно снова собрать из указанной ревизии в той же среде и сверить закреплённый хеш. Передайте tar, прежний архив и манифест локальным диском в одноразовую копию Ubuntu 24.04.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
old_archive=${XGW_ACCEPTED_GUI_ARCHIVE:?Укажите архив принятого GUI}
[[ "$image" = /* && -f "$image" && "$old_archive" = /* && -f "$old_archive" ]]
code=77877ecde63c46392c739c0f8c4e80df4706f88a
parent=2a1de16586ebae0dc919ae61e4207df52eac014c
previous=06fbbf65bd517adbe1fdcd47b5690b60ae564a6b
fix=7843281366019e59c0cfcef4074d6112cd1e49e7
report=5cdcfcc45c9cfcc3dd7c15a7855d629a7e11f152
installed=1914cda32d140b71616a1557dafd83abffc46d3e
ref=refs/heads/codex/gui-packaged-handover-20261214
card=docs/handoff/P1-GUI-PACKAGED-HANDOVER-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-packaged-handover.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-package-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$previous" "$fix" "$installed"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 3c23915ca844da2a23263b8d7b916539f0d6d5d1c93cd5a131bf6342dad0f679 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
test "$(git -C "$repo" rev-parse "$parent^")" = "$previous"
expected=$(printf '%s\n' docs/helpers/gui_packaged_handover.py src/xgw/gui/app.py \
    tests/test_gui_qt.py vpn_ui/main_xgw.py)
test "$(git -C "$repo" diff --name-only "$previous" "$code")" = "$expected"
gui=(src/xgw/gui/app.py vpn_ui/main_xgw.py)
git -C "$repo" diff "$fix^" "$fix" -- "${gui[@]}" >"$pin_dir/accepted.patch"
git -C "$repo" diff "$previous" "$code" -- "${gui[@]}" | cmp - "$pin_dir/accepted.patch"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "$installed"
printf '%s  %s\n' 2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273 "$old_archive" | sha256sum --strict -c -
install -m 0600 -- "$old_archive" "$pin_dir/previous.tar.gz"
(cd "$pin_dir" && sha256sum candidate.tar installed-base.tar previous.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-package.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Изолированные проверки

Выполните в госте от обычного пользователя с отключённым сетевым адаптером. Лаунчер архива использует системный `/usr/bin/python3`. Ему нужны PyQt6/QtSvg и плагин xcb. Для сеанса нужны Xvfb, xauth, D-Bus, trayer и xdotool. При необходимости установите зависимости в одноразовой копии из подписанных репозиториев Ubuntu, затем выключите её и запустите без адаптера. Запишите версии пакетов и отдельных групп.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-pkg.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/installed-base" "$work/home" "$work/tmp" "$work/runtime" "$work/root"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xf "$XGW_INPUT_DIR/installed-base.tar" -C "$work/installed-base"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh
run() {
    local phase=$1 rc=0
    shift
    timeout -k 10s 12m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen "$@" \
        >"$work/$phase.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run IPC "$TEST_PY" -B -m pytest -ra --junitxml="$work/IPC.xml" tests/test_gui_qt.py \
    -k 'startup_collision or stale_socket or socket_path or second_start or new_version_replaces or launcher_default'
run PACKAGING "$TEST_PY" -B -m pytest -ra --junitxml="$work/PACKAGING.xml" \
    tests/test_build_release.py tests/test_gui_dashboard_prefix.py
~~~

## C. Две сборки и проверка состава

Соберите два архива из свежей распаковки `candidate.tar`. Используйте ту же цепочку сборки, что для принятого GUI. Если она доступна только на ThinkCentre, сборка выполняется там обычным пользователем во временном каталоге. Перенесите один из двух побайтно совпавших архивов вместе с его контрольной суммой в гостя. Если среда сборки не воспроизведена, зафиксируйте причину и результаты доступных фаз.

~~~bash
set -euo pipefail
umask 077
build_python=${BUILD_PY:-$TEST_PY}
build_source=${BUILD_SOURCE:-$work/candidate}
build_output=${BUILD_OUTPUT:-$work}
[[ "$build_python" = /* && "$build_source" = /* && "$build_output" = /* && "$EUID" != 0 ]]
for pass in a b; do
    "$build_python" -B "$build_source/packaging/build_release.py" --output "$build_output/dist-$pass"
done
archives=("$build_output"/dist-a/xgw-*-linux-*-zapret2.tar.gz)
test "${#archives[@]}" -eq 1
archive=${archives[0]}
name=${archive##*/}
(cd "$build_output/dist-a" && sha256sum --strict -c -- "$name.sha256")
(cd "$build_output/dist-b" && sha256sum --strict -c -- "$name.sha256")
cmp -- "$archive" "$build_output/dist-b/$name"
sha256sum -- "$archive"
printf 'BUILD=PASS\n'
~~~

В госте задайте `PACKED_ARCHIVE` абсолютным путём к новой сборке. Рядом должен лежать её `.sha256`. Сверьте полный список членов архива, типы, режимы и хеши. Два изменённых файла сопоставьте с закреплённым исходником через установленный манифест. Любое дополнительное отличие назовите в отчёте.

~~~bash
set -euo pipefail
archive=${PACKED_ARCHIVE:?Укажите архив кандидата}
[[ "$archive" = /* && -f "$archive" ]]
(cd "${archive%/*}" && sha256sum --strict -c -- "${archive##*/}.sha256")
printf '%s  %s\n' 2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273 "$XGW_INPUT_DIR/previous.tar.gz" | sha256sum --strict -c -
cd "$work/candidate"
"$TEST_PY" -B - "$XGW_INPUT_DIR/previous.tar.gz" "$archive" "$work" <<'PY'
import hashlib
import sys
import tarfile
from pathlib import Path

from docs.helpers.install_code_readiness import manifest

previous, candidate, work = map(Path, sys.argv[1:])
members = []
for archive, folder in ((previous, "previous"), (candidate, "new")):
    with tarfile.open(archive, "r:gz") as payload:
        summary = {}
        for member in payload:
            if member.name in summary or not (member.isfile() or member.isdir()):
                raise ValueError(f"unexpected archive entry: {member.name}")
            digest = ""
            if member.isfile():
                with payload.extractfile(member) as content:
                    digest = hashlib.file_digest(content, "sha256").hexdigest()
            summary[member.name] = (member.type, member.mode, digest)
        members.append(summary)
        payload.extractall(work / folder, filter="data")

old, new = members
changed = {name for name in old.keys() | new.keys() if old.get(name) != new.get(name)}
expected = {"xgw/src/xgw/gui/app.py", "xgw/vpn_ui/main_xgw.py"}
if changed != expected or any(old[name][:2] != new[name][:2] for name in expected):
    raise ValueError(f"unexpected differences: {sorted(changed)}")
actual = manifest(work / "new/xgw")
if actual != manifest(work / "candidate"):
    raise ValueError("archive payload differs from the pinned candidate")
print(f"PAYLOAD=MATCH FILES={len(actual)} GUI_DELTA={len(changed)}", flush=True)
PY
~~~

## D. Замена открытого окна, график и возврат

Продолжите в госте. `HANDOVER` проверяет обновление и возврат с открытым окном в обоих вариантах GUI через фактически установленный лаунчер. При замене прежний PID должен завершиться с 0. Повторный запуск должен выйти с 0 и сохранить тот же PID и Window ID. `PACKED` проверяет установку с базы `1914cda3`, график, сценарий статуса, средний щелчок и Esc. Для пакета обе фазы должны завершиться с 0, а манифест возврата должен совпасть.

~~~bash
cd "$work/candidate"
handover_rc=0
timeout -k 10s 12m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
    xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session -- \
    env XGW_TEST_TRAY_XVFB=1 "$TEST_PY" -B -m docs.helpers.gui_packaged_handover \
    "$work/previous/xgw" "$work/new/xgw" "$work/handover" >"$work/HANDOVER.log" 2>&1 || handover_rc=$?
printf 'HANDOVER RC=%s\n' "$handover_rc"
run PACKED "$TEST_PY" -B -m docs.helpers.gui_dashboard_prefix \
    "$work/installed-base" --source "$work/new/xgw" --fixture-wan --fixture-status --tray-auto
~~~

## E. Отчёт

После выключения VM снова сверьте хеш исходного диска. Опубликуйте `docs/reports/<UTC>_p1-gui-packaged-handover.md` с SHA ТЗ, кандидата, родителя и бандла, хешами старого и нового архивов, результатами `PIN`, `IMAGE`, `PACKAGES`, `IPC`, `PACKAGING`, `BUILD`, `PAYLOAD`, `HANDOVER` и `PACKED`. Запишите маркеры замены и возврата для BUILTIN и PROTON. При неуспехе укажите код и последнюю строку фазы. ТЗ выполняется во временных префиксах. Рабочая эксплуатация и окно Xray ведутся отдельно по плану.
