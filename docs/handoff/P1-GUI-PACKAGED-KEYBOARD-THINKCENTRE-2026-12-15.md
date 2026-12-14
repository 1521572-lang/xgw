# ThinkCentre · P1 · Один архив GUI для клавиатурной навигации

Flash, соберите пакет Linux из ветки поставки. Кандидат переносит оба принятых исправления клавиатурного фокуса на архив `77877ecd`. В пакете должны измениться только три файла Proton GUI. Сверьте две сборки, проверьте шесть сценариев клавиатуры из установленного префикса, замену открытого окна при обновлении и откате, график, статус и трей. Рабочее окно `77877ecd` ведётся отдельно. [Приёмка настроек](https://github.com/1521572-lang/xgw/blob/8ea2ca8c6cfd574e43d63854457d46acf579829d/docs/reports/2026-12-15T0127Z_p2-gui-settings-keyboard-focus.md) · [Приёмка встроенных разделов](https://github.com/1521572-lang/xgw/blob/0fc9638e799f7b65d15f316152d2e962de477daf/docs/reports/2026-12-14T2053Z_p2-gui-tools-keyboard-focus.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-keyboard-2026-12-15-362c25dd` |
| Последний отчёт очереди | `8ea2ca8c6cfd574e43d63854457d46acf579829d` |
| Кандидат | `362c25dd76f297508ca88ec6c2e9bb2c58a7c609` |
| Родитель кандидата | `ca06b0419d813130dbff0ce813dd424404e663c2` |
| Предок бандла и прежняя поставка | `77877ecde63c46392c739c0f8c4e80df4706f88a` |
| SHA-256 прежней поставки | `02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f` |
| Принятый исходник клавиатурной навигации | `003edb4cc9ada425a655d3f4b31f4b6f00aee38d` |
| Принятый стенд трея | `83242d2fccf28303aaf040f28d8c1b22f04a0759` |
| Ветка бандла | `refs/heads/codex/gui-packaged-keyboard-20261215` |
| SHA-256 бандла | `d6ce477183f46b8ef251c435e412be55ad070aad98f1f96ebce11e4da8aeacff` |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. Последняя переменная указывает на прежний пакет `77877ecd`. Если кеша нет, пересоберите его по принятой карточке и сверьте хеш. Передайте перечисленные в `sources.sha256` файлы локальным диском в одноразовую Ubuntu 24.04 VM. [Восстановление прежнего архива](https://github.com/1521572-lang/xgw/blob/49afff47ba1d1e4146378610b48238752a0c7f62/docs/handoff/P1-GUI-PACKAGED-HANDOVER-TRAY-R2-THINKCENTRE-2026-12-14.md) · [Приёмка стенда трея](https://github.com/1521572-lang/xgw/blob/d697088f6f8c9276eb00ce275793f9f95e5ad906/docs/reports/2026-12-14T1726Z_p1-gui-packaged-tray-xvfb.md).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
previous_archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите пакет 77877ecd}
[[ "$image" = /* && -f "$image" && "$previous_archive" = /* && -f "$previous_archive" ]]
code=362c25dd76f297508ca88ec6c2e9bb2c58a7c609
parent=ca06b0419d813130dbff0ce813dd424404e663c2
previous=77877ecde63c46392c739c0f8c4e80df4706f88a
accepted=003edb4cc9ada425a655d3f4b31f4b6f00aee38d
runner=83242d2fccf28303aaf040f28d8c1b22f04a0759
installed=1914cda32d140b71616a1557dafd83abffc46d3e
report=8ea2ca8c6cfd574e43d63854457d46acf579829d
ref=refs/heads/codex/gui-packaged-keyboard-20261215
card=docs/handoff/P1-GUI-PACKAGED-KEYBOARD-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-packaged-keyboard.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-package-keyboard.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$previous" "$accepted" "$runner" "$installed"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' d6ce477183f46b8ef251c435e412be55ad070aad98f1f96ebce11e4da8aeacff "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
test "$(git -C "$repo" rev-parse "$code~3")" = "$previous"
expected=$(printf '%s\n' vpn_ui/xgw/panels.py vpn_ui/xgw/tools_window.py vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$previous" "$code" -- src vpn_ui packaging third_party \
    pyproject.toml config.example.toml)" = "$expected"
git -C "$repo" diff --exit-code "$accepted" "$code" -- vpn_ui tests/conftest.py tests/test_vpn_ui_dashboard.py
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "$installed"
git -C "$repo" archive -o "$pin_dir/runner.tar" "$runner" -- \
    docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py \
    docs/helpers/install_code_readiness.py docs/helpers/proton_code_rehearsal.py \
    tests/fixtures/gui/state-work.json
printf '%s  %s\n' 02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f "$previous_archive" | sha256sum --strict -c -
install -m 0600 -- "$previous_archive" "$pin_dir/previous.tar.gz"
(cd "$pin_dir" && sha256sum candidate.tar installed-base.tar runner.tar previous.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-package-keyboard.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Подготовка гостя и две сборки

Гость Ubuntu 24.04 работает от обычного пользователя без сетевого адаптера. Для X11 нужны системные PyQt6/QtSvg, Xvfb, xauth, D-Bus, trayer, xdotool и зависимости xcb. При необходимости установите их из подписанных репозиториев Ubuntu только внутри одноразовой копии и перезапустите её без адаптера перед тестами.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-package-keyboard.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate installed-base runner; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
~~~

Соберите два архива из проверенной распаковки `candidate.tar` в той же цепочке инструментов, что для `77877ecd`. Если зависимости сборки есть только на ThinkCentre, выполните блок обычным пользователем во временном каталоге, задав абсолютные `BUILD_PY`, `BUILD_SOURCE` и `BUILD_OUTPUT`. Передайте один архив с его `.sha256` в гостя.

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

## C. Состав пакета и клавиатура в установленном префиксе

В госте задайте `PACKED_ARCHIVE` абсолютным путём к новой сборке. Сверьте типы, режимы и хеши всех файлов. Установите архив во временный префикс через принятый помощник и повторите шесть сценариев фокуса в X11. Тестовые файлы копируются отдельно от checkout. Перед запуском проверяются пути импортированных модулей из префикса.

~~~bash
archive=${PACKED_ARCHIVE:?Укажите архив кандидата}
[[ "$archive" = /* && -f "$archive" ]]
(cd "${archive%/*}" && sha256sum --strict -c -- "${archive##*/}.sha256")
printf '%s  %s\n' 02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f "$XGW_INPUT_DIR/previous.tar.gz" | sha256sum --strict -c -
cd "$work/runner"
export HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$HOME" TMPDIR="$TMPDIR" \
    XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" PYTHONPATH="$work/runner" QT_QPA_PLATFORM=xcb \
    XGW_UI_QT=PyQt6 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 12m xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' \
    dbus-run-session -- "$TEST_PY" -B -P - "$archive" "$XGW_INPUT_DIR/previous.tar.gz" "$work" <<'PY'
import hashlib
import os
import shutil
import stat
import subprocess
import sys
import tarfile
from pathlib import Path

from docs.helpers import install_code_readiness as readiness
from docs.helpers.gui_dashboard_prefix import stage
from docs.helpers.proton_code_rehearsal import CODE_PATHS, fingerprint

archive, previous, work = map(Path, sys.argv[1:])
members = []
for file, folder in ((previous, "previous"), (archive, "new")):
    with tarfile.open(file, "r:gz") as payload:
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
expected = {f"xgw/vpn_ui/xgw/{name}.py" for name in ("panels", "tools_window", "window")}
if changed != expected or any(old[name][:2] != new[name][:2] for name in expected):
    raise ValueError(f"unexpected differences: {sorted(changed)}")
actual = readiness.manifest(work / "new/xgw")
if len(actual) != 635 or actual != readiness.manifest(work / "candidate"):
    raise ValueError("archive payload differs from the pinned candidate")
print("PAYLOAD=MATCH FILES=635 GUI_DELTA=3", flush=True)

checks = work / "checks"
for name in ("tests/conftest.py", "tests/test_vpn_ui_dashboard.py", "tests/fixtures/gui/state-work.json"):
    target = checks / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(work / "candidate" / name, target)

prefix = work / "focus-prefix"
prefix.mkdir(mode=stat.S_IRWXU)
env = {**os.environ, "XGW_ROOT": str(prefix)}
stage(work / "previous/xgw", prefix, env)
original = fingerprint(prefix, CODE_PATHS)
try:
    stage(work / "new/xgw", prefix, env)
    lib = prefix / "opt/xgw/lib"
    desktop = lib / "xgw/_desktop"
    driver = r'''
import sys
from pathlib import Path

import pytest
from vpn_ui.xgw import panels, tools_window, window
from xgw.gui import app

lib, checks, result = map(Path, sys.argv[1:])
assert Path(app.__file__).resolve().is_relative_to(lib / "xgw")
for module in (panels, tools_window, window):
    assert Path(module.__file__).resolve().is_relative_to(lib / "xgw/_desktop/vpn_ui")
print("IMPORTS=INSTALLED_PREFIX", flush=True)
raise SystemExit(pytest.main([
    "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
    "--junitxml", str(result), str(checks / "tests/test_vpn_ui_dashboard.py"),
    "-k", "keep_tab_navigation or return_focus_to_settings or return_focus_to_the_same_control",
]))
'''
    subprocess.run(
        [sys.executable, "-B", "-P", "-c", driver, str(lib), str(checks),
         str(work / "PACKED_FOCUS.xml")],
        env={**env, "PYTHONPATH": f"{lib}:{desktop}"}, cwd=checks,
        timeout=120, check=True,
    )
    print("PACKED_FOCUS=PASS", flush=True)
finally:
    stage(work / "previous/xgw", prefix, env)
    if fingerprint(prefix, CODE_PATHS) != original:
        raise ValueError("temporary focus prefix differs from its original bytes or modes")
    print("FOCUS_RESTORE=PASS", flush=True)
PY
~~~

## D. Замена окна и штатный трей

В приватном Xvfb проверьте замену окна от прежнего архива к новому и обратно. Для встроенного и Proton окон ожидаются два перехода и точный возврат. Отдельно запустите принятый стенд `83242d2f` с `--tray-auto`. Требуются график WAN, переходы состояния, регистрация значка, средний щелчок, Esc и совпадение исходных 631 файла после возврата.

~~~bash
cd "$work/candidate"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
    timeout -k 10s 12m xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session -- \
    env XGW_TEST_TRAY_XVFB=1 "$TEST_PY" -B -m docs.helpers.gui_packaged_handover \
    "$work/previous/xgw" "$work/new/xgw" "$work/handover" 2>&1 | tee "$work/HANDOVER.log"

cd "$work/runner"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
    PYTHONPATH="$work/runner" timeout -k 15s 12m "$TEST_PY" -B -P -m docs.helpers.gui_dashboard_prefix \
    "$work/installed-base" --source "$work/new/xgw" --fixture-wan --fixture-status --tray-auto \
    2>&1 | tee "$work/PACKED.log"
~~~

## E. Отчёт

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p1-gui-packaged-keyboard.md` с SHA карточки, кандидата, родителя и бандла, хешами архивов и итогами `PIN`, `IMAGE`, `PACKAGES`, `BUILD`, `PAYLOAD`, `PACKED_FOCUS`, `FOCUS_RESTORE`, `HANDOVER`, `PACKED`. Запишите шесть результатов клавиатуры, установленный источник импортов и признаки возврата. При пропуске или ошибке назовите первую причину. Рабочий шлюз, службы и каталог `/opt/xgw` хоста в задании не участвуют.
