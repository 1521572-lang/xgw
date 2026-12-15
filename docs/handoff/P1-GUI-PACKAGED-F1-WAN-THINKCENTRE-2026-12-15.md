# ThinkCentre · P1 · Архив GUI с подсказками F1 и восстановлением WAN

Flash, соберите пакет Linux на базе принятого `362c25dd`. Кандидат объединяет подсказки F1 и исправление графика WAN после восстановления окна. Сверьте обе сборки и три изменённых файла поставки. Проверьте F1, клавиатурный фокус и график из установленного префикса, затем обновление и откат при открытом окне и штатный трей. [Приёмка F1](https://github.com/1521572-lang/xgw/blob/0a3a9c2ff732c5a19f5db28569827eddb47a65ab/docs/reports/2026-12-15T0109Z_p2-gui-keyboard-tooltips-r2.md) · [Приёмка WAN](https://github.com/1521572-lang/xgw/blob/3ecdb59c4bbcd3eff286d3058213a2ccb5db54ae/docs/reports/2026-12-15T0145Z_p2-gui-wan-resume.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-f1-wan-2026-12-15-19211a67` |
| Последний отчёт очереди | `3ecdb59c4bbcd3eff286d3058213a2ccb5db54ae` |
| Кандидат | `19211a6708d009d82f5e04c1e9a07440332f0c7a` |
| Родитель, предок бандла и прежняя поставка | `362c25dd76f297508ca88ec6c2e9bb2c58a7c609` |
| SHA-256 прежней поставки | `018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6` |
| Принятый исходник F1 | `b8c00f55e90f5944ad0f2a63f5e3d90ece689fa3` |
| Принятый исходник WAN и итоговый эталон файлов | `13f5b77c8b18c44446fd6da22080e6a25df2edb9` |
| Принятый стенд трея | `83242d2fccf28303aaf040f28d8c1b22f04a0759` |
| Ветка бандла | `refs/heads/codex/gui-packaged-f1-wan-20261215` |
| SHA-256 бандла | `4d1c7d168c0d7ca58776393429c04bc26d57628469df48696acccde29e79a1ef` |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. Последняя переменная указывает на принятый пакет `362c25dd`. Если кеша нет, пересоберите пакет командой прежнего ТЗ и сверьте хеш. Передайте перечисленные в `sources.sha256` файлы локальным диском в одноразовую Ubuntu 24.04 VM. [Сборка прежнего архива](https://github.com/1521572-lang/xgw/blob/e6f7bf5ae5442271fb4cb60fda96f51d648eff43/docs/handoff/P1-GUI-PACKAGED-KEYBOARD-THINKCENTRE-2026-12-15.md#b-подготовка-гостя-и-две-сборки).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
previous_archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите пакет 362c25dd}
[[ "$image" = /* && -f "$image" && "$previous_archive" = /* && -f "$previous_archive" ]]
code=19211a6708d009d82f5e04c1e9a07440332f0c7a
previous=362c25dd76f297508ca88ec6c2e9bb2c58a7c609
f1=b8c00f55e90f5944ad0f2a63f5e3d90ece689fa3
accepted=13f5b77c8b18c44446fd6da22080e6a25df2edb9
runner=83242d2fccf28303aaf040f28d8c1b22f04a0759
installed=1914cda32d140b71616a1557dafd83abffc46d3e
report=3ecdb59c4bbcd3eff286d3058213a2ccb5db54ae
ref=refs/heads/codex/gui-packaged-f1-wan-20261215
card=docs/handoff/P1-GUI-PACKAGED-F1-WAN-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-packaged-f1-wan.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-package-f1-wan.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$previous" "$f1" "$accepted" "$runner" "$installed"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 4d1c7d168c0d7ca58776393429c04bc26d57628469df48696acccde29e79a1ef "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$previous"
git -C "$repo" merge-base --is-ancestor "$f1" "$accepted"
expected=$(printf '%s\n' src/xgw/gui/client.py tests/test_gui_poll.py tests/test_vpn_ui_dashboard.py \
    vpn_ui/theme/qss_builder.py vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$previous" "$code")" = "$expected"
git -C "$repo" diff --exit-code "$accepted" "$code" -- src/xgw/gui/client.py tests/test_gui_poll.py \
    tests/test_vpn_ui_dashboard.py vpn_ui/theme/qss_builder.py vpn_ui/xgw/window.py
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "$installed"
git -C "$repo" archive -o "$pin_dir/runner.tar" "$runner" -- \
    docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py \
    docs/helpers/install_code_readiness.py docs/helpers/proton_code_rehearsal.py \
    tests/fixtures/gui/state-work.json
printf '%s  %s\n' 018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6 "$previous_archive" | sha256sum --strict -c -
install -m 0600 -- "$previous_archive" "$pin_dir/previous.tar.gz"
(cd "$pin_dir" && sha256sum candidate.tar installed-base.tar runner.tar previous.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-package-f1-wan.qcow2"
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
work=$(mktemp -d /tmp/xgw-package-f1-wan.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate installed-base runner; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
~~~

Соберите два архива из проверенной распаковки `candidate.tar` в той же цепочке инструментов, что для `362c25dd`. Если зависимости сборки есть только на ThinkCentre, выполните блок обычным пользователем во временном каталоге, задав абсолютные `BUILD_PY`, `BUILD_SOURCE` и `BUILD_OUTPUT`. Передайте один архив с его `.sha256` в гостя.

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

## C. Состав пакета и проверки установленного GUI

В госте задайте `PACKED_ARCHIVE` абсолютным путём к новой сборке. Сравните типы, режимы и хеши всех файлов. Установите архив во временный префикс через принятый помощник и запустите две группы в отдельных процессах Qt под X11. В `PACKED_DASHBOARD` ожидаются 16 успешных проверок. В них входят девять сценариев подсказок, шесть сценариев фокуса и восстановление графика после сворачивания. В `PACKED_POLL` ожидаются шесть успешных проверок, включая оба сценария задержанного ответа. Тестовые файлы копируются отдельно от checkout. Перед запуском проверяются пути импортированных модулей из префикса.

~~~bash
archive=${PACKED_ARCHIVE:?Укажите архив кандидата}
[[ "$archive" = /* && -f "$archive" ]]
(cd "${archive%/*}" && sha256sum --strict -c -- "${archive##*/}.sha256")
printf '%s  %s\n' 018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6 "$XGW_INPUT_DIR/previous.tar.gz" | sha256sum --strict -c -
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
expected = {
    "xgw/src/xgw/gui/client.py",
    "xgw/vpn_ui/theme/qss_builder.py",
    "xgw/vpn_ui/xgw/window.py",
}
if changed != expected or any(old[name][:2] != new[name][:2] for name in expected):
    raise ValueError(f"unexpected differences: {sorted(changed)}")
actual = readiness.manifest(work / "new/xgw")
if len(actual) != 635 or actual != readiness.manifest(work / "candidate"):
    raise ValueError("archive payload differs from the pinned candidate")
print("PAYLOAD=MATCH FILES=635 GUI_DELTA=3", flush=True)

checks = work / "checks"
for name in (
    "tests/conftest.py", "tests/test_gui_poll.py", "tests/test_vpn_ui_dashboard.py",
    "tests/fixtures/gui/state-work.json",
):
    target = checks / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(work / "candidate" / name, target)

prefix = work / "checks-prefix"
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
from vpn_ui.theme import qss_builder
from vpn_ui.xgw import window
from xgw.gui import app, client

lib, checks, result = map(Path, sys.argv[1:4])
for module in (app, client):
    assert Path(module.__file__).resolve().is_relative_to(lib / "xgw")
for module in (qss_builder, window):
    assert Path(module.__file__).resolve().is_relative_to(lib / "xgw/_desktop/vpn_ui")
print("IMPORTS=INSTALLED_PREFIX", flush=True)
raise SystemExit(pytest.main([
    "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
    "--junitxml", str(result), *sys.argv[4:],
]))
'''
    cases = {
        "PACKED_DASHBOARD": [
            str(checks / "tests/test_vpn_ui_dashboard.py"),
            "-k", "f1 or section_help_is_in_tooltips_only or keep_tab_navigation "
                  "or return_focus_to_settings or return_focus_to_the_same_control "
                  "or minimize_discards_wan_samples",
        ],
        "PACKED_POLL": [str(checks / "tests/test_gui_poll.py")],
    }
    outcomes = {}
    for phase, args in cases.items():
        try:
            completed = subprocess.run(
                [sys.executable, "-B", "-P", "-c", driver, str(lib), str(checks),
                 str(work / f"{phase}.xml"), *args],
                env={**env, "PYTHONPATH": f"{lib}:{desktop}"}, cwd=checks,
                timeout=120,
            )
            outcomes[phase] = completed.returncode
        except subprocess.TimeoutExpired:
            outcomes[phase] = 124
        print(f"{phase} RC={outcomes[phase]}", flush=True)
    if any(outcomes.values()):
        raise SystemExit(1)
finally:
    stage(work / "previous/xgw", prefix, env)
    if fingerprint(prefix, CODE_PATHS) != original:
        raise ValueError("temporary checks prefix differs from its original bytes or modes")
    print("CHECKS_RESTORE=PASS", flush=True)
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

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p1-gui-packaged-f1-wan.md`. Укажите SHA карточки, кандидата, родителя и бандла, хеши архивов и итоги `PIN`, `IMAGE`, `PACKAGES`, `BUILD`, `PAYLOAD`, `PACKED_DASHBOARD`, `PACKED_POLL`, `CHECKS_RESTORE`, `HANDOVER`, `PACKED`. Запишите число успешных и пропущенных проверок, пути импортов, результаты закрытия подсказки F1 и появления графика после двух свежих отсчётов, признаки возврата. При сбое или пропуске назовите конкретную причину. Рабочий шлюз, службы и каталог `/opt/xgw` хоста в задании не участвуют.
