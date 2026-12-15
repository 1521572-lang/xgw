# ThinkCentre · P1 · Архив GUI с паузой между неудачными ротациями

Flash, соберите пакет Linux на базе принятого `f75e21a0` с паузой между неудачными ротациями. В архиве ожидается изменение одного файла исполнения, `src/xgw/daemon.py`. Проверьте прежний GUI и новый сценарий ротации из установленного префикса, обновление и откат при открытом окне. Отдельно прогоните регрессии демона и поколений sing-box на кандидате. Рабочее окно Xray ведётся отдельно. [Приёмка паузы на рабочей базе](https://github.com/1521572-lang/xgw/blob/899162249310184884def79e8e9210f389bd63d9/docs/reports/2026-12-15T0738Z_p1-rotation-prepare-budget-1914cda3.md) · [Приёмка прежнего архива](https://github.com/1521572-lang/xgw/blob/376e7ae544729b3243d034687398f13c73450b88/docs/reports/2026-12-15T0609Z_p1-gui-packaged-traffic-auth.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-rotation-budget-2026-12-15-a051a30d` |
| Последний отчёт очереди | `899162249310184884def79e8e9210f389bd63d9` |
| Кандидат | `a051a30db9d737076a52cca0b051bd348daa97c9` |
| Родитель, предок бандла и прежняя поставка | `f75e21a0cd8167e9fdd45537c4d70a2297877bef` |
| SHA-256 прежней поставки | `979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f` |
| Принятый исходник паузы ротации | `4775082936e0e4815e6f82318628003c50982b35` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Ветка бандла | `refs/heads/codex/gui-packaged-rotation-budget-20261215` |
| SHA-256 бандла | `363f9df50afd6b0833fe6acc37bf87b30645f8359e9156beef9548139ae1663f` |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. Последняя переменная указывает на принятый пакет `f75e21a0`. Если кеша нет, пересоберите пакет командой прежнего ТЗ и сверьте хеш. Передайте перечисленные в `sources.sha256` файлы локальным диском в одноразовую Ubuntu 24.04 VM. Для гостя сохраните последовательный журнал с начала запуска. [Сборка прежнего архива](https://github.com/1521572-lang/xgw/blob/27d9f4e5157319b1e656bd122408973ee4a1c67b/docs/handoff/P1-GUI-PACKAGED-TRAFFIC-AUTH-THINKCENTRE-2026-12-15.md#b-подготовка-гостя-и-две-сборки).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
previous_archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите пакет f75e21a0}
[[ "$image" = /* && -f "$image" && "$previous_archive" = /* && -f "$previous_archive" ]]
code=a051a30db9d737076a52cca0b051bd348daa97c9
previous=f75e21a0cd8167e9fdd45537c4d70a2297877bef
accepted=4775082936e0e4815e6f82318628003c50982b35
runner=eed9659bdb4696fcdf3129c544b067d8dd6eaa14
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
installed=1914cda32d140b71616a1557dafd83abffc46d3e
report=899162249310184884def79e8e9210f389bd63d9
ref=refs/heads/codex/gui-packaged-rotation-budget-20261215
card=docs/handoff/P1-GUI-PACKAGED-ROTATION-BUDGET-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-packaged-rotation-budget.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-package-rotation-budget.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$previous" "$accepted" "$runner" "$shutdown" "$installed"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 363f9df50afd6b0833fe6acc37bf87b30645f8359e9156beef9548139ae1663f "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$previous"
expected=$(printf '%s\n' src/xgw/daemon.py tests/test_daemon.py)
test "$(git -C "$repo" diff --name-only "$previous" "$code")" = "$expected"
actual_patch=$(git -C "$repo" diff "$previous" "$code" -- src/xgw/daemon.py | git patch-id --stable)
accepted_patch=$(git -C "$repo" diff "$accepted^" "$accepted" -- src/xgw/daemon.py | git patch-id --stable)
test -n "$actual_patch"
test "${actual_patch%% *}" = "${accepted_patch%% *}"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "$installed"
git -C "$repo" archive -o "$pin_dir/runner.tar" "$runner" -- \
    docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py \
    docs/helpers/install_code_readiness.py docs/helpers/proton_code_rehearsal.py \
    tests/fixtures/gui/state-work.json
printf '%s  %s\n' 979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f "$previous_archive" | sha256sum --strict -c -
install -m 0600 -- "$previous_archive" "$pin_dir/previous.tar.gz"
(cd "$pin_dir" && sha256sum candidate.tar installed-base.tar runner.tar previous.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-package-rotation-budget.qcow2"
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
work=$(mktemp -d /tmp/xgw-package-rotation-budget.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate installed-base runner; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp" "$work/root"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
~~~

Соберите два архива из проверенной распаковки `candidate.tar` в той же цепочке инструментов, что для `f75e21a0`. Если зависимости сборки есть только на ThinkCentre, выполните блок обычным пользователем во временном каталоге, задав абсолютные `BUILD_PY`, `BUILD_SOURCE` и `BUILD_OUTPUT`. Передайте один архив с его `.sha256` в гостя.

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

До проверки установленного префикса прогоните полные наборы демона и поколений. Если на весь запуск VM установлен общий тайм-аут, оставьте время на DAEMON, проверки префикса и штатное выключение. Полный DAEMON на рабочей базе занял около 16 минут.

~~~bash
run_suite() (
    phase=$1
    shift
    cd "$work/candidate"
    timeout -k 15s 25m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$TEST_PY" -B -P -m pytest -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
run_suite DAEMON tests/test_daemon.py || printf 'DAEMON RC=%s\n' "$?"
run_suite GENERATIONS tests/test_singbox_generations.py || printf 'GENERATIONS RC=%s\n' "$?"
~~~

## C. Состав пакета и проверки установленного кода

В госте задайте `PACKED_ARCHIVE` абсолютным путём к новой сборке. Сравните типы, режимы и хеши всех файлов. Установите архив во временный префикс через принятый помощник. Запустите отдельными процессами паузу в `DEGRADED` и срочную заявку в `ALL_DEAD` (`PACKED_BUDGET`, 1 проверка), очистку отчёта после 401 (`PACKED_AUTH`, 1), прежние подсказки, фокус и график (`PACKED_DASHBOARD`, 16) и опрос (`PACKED_POLL`, 6). Тесты копируются отдельно от checkout, импорты проверяются из префикса.

~~~bash
archive=${PACKED_ARCHIVE:?Укажите архив кандидата}
[[ "$archive" = /* && -f "$archive" ]]
(cd "${archive%/*}" && sha256sum --strict -c -- "${archive##*/}.sha256")
printf '%s  %s\n' 979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f "$XGW_INPUT_DIR/previous.tar.gz" | sha256sum --strict -c -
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
import xml.etree.ElementTree as ET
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
expected = {"xgw/src/xgw/daemon.py"}
if changed != expected or any(old[name][:2] != new[name][:2] for name in expected):
    raise ValueError(f"unexpected differences: {sorted(changed)}")
actual = readiness.manifest(work / "new/xgw")
if len(actual) != 635 or actual != readiness.manifest(work / "candidate"):
    raise ValueError("archive payload differs from the pinned candidate")
print("PAYLOAD=MATCH FILES=635 DAEMON_DELTA=1", flush=True)

checks = work / "checks"
for name in (
    "tests/conftest.py", "tests/test_gui_poll.py", "tests/test_vpn_ui_dashboard.py",
    "tests/test_vpn_ui_window.py", "tests/fixtures/gui/state-work.json",
    "tests/fixtures/gui/traffic-work.json", "tests/test_daemon.py", "tests/test_nfqws2.py",
    "tests/links.py",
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
from xgw import daemon as runtime_daemon
from xgw.gui import app, client, traffic

lib, checks, result = map(Path, sys.argv[1:4])
for module in (runtime_daemon, app, client, traffic):
    assert Path(module.__file__).resolve().is_relative_to(lib / "xgw")
for module in (qss_builder, window):
    assert Path(module.__file__).resolve().is_relative_to(lib / "xgw/_desktop/vpn_ui")
print("IMPORTS=INSTALLED_PREFIX", flush=True)
raise SystemExit(pytest.main([
    "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
    "--junitxml", str(result), *sys.argv[4:],
]))
'''
    dashboard_cases = (
        "test_f1_shows_focused_control_help",
        "test_f1_leaves_a_control_without_help_alone",
        "test_f1_tooltip_closes_when_focus_moves",
        "test_section_help_is_in_tooltips_only",
        "test_tools_keep_tab_navigation_and_restore_the_opener",
        "test_tools_return_focus_to_settings_after_opening_from_drawer",
        "test_settings_keep_tab_navigation_and_restore_the_opener",
        "test_settings_return_focus_to_the_same_control_in_tools",
        "test_minimize_discards_wan_samples_until_two_fresh_readings",
    )
    auth = "tests/test_vpn_ui_window.py::test_traffic_clears_cached_rows_when_panel_access_is_revoked"
    budget = (
        "tests/test_daemon.py::"
        "test_generation_prepare_failure_delays_degraded_rotation_but_not_emergency"
    )
    suites = (
        ("PACKED_BUDGET", 1, [budget]),
        ("PACKED_AUTH", 1, [auth]),
        ("PACKED_DASHBOARD", 16, [f"tests/test_vpn_ui_dashboard.py::{name}" for name in dashboard_cases]),
        ("PACKED_POLL", 6, ["tests/test_gui_poll.py"]),
    )
    results = {}
    for phase, expected_count, args in suites:
        result = work / f"{phase}.xml"
        try:
            completed = subprocess.run(
                [sys.executable, "-B", "-P", "-c", driver, str(lib), str(checks), str(result), *args],
                env={**env, "PYTHONPATH": f"{lib}:{desktop}:{checks / 'tests'}"}, cwd=checks,
                timeout=180,
            )
            results[phase] = completed.returncode
            if completed.returncode == 0:
                cases = ET.parse(result).findall(".//testcase")
                if len(cases) != expected_count or any(
                    case.find(tag) is not None
                    for case in cases for tag in ("failure", "error", "skipped")
                ):
                    results[phase] = 1
        except subprocess.TimeoutExpired:
            results[phase] = 124
        print(f"{phase} RC={results[phase]}", flush=True)
    if any(results.values()):
        raise SystemExit(1)
finally:
    stage(work / "previous/xgw", prefix, env)
    if fingerprint(prefix, CODE_PATHS) != original:
        raise ValueError("temporary checks prefix differs from its original bytes or modes")
    print("CHECKS_RESTORE=PASS", flush=True)
PY
~~~

## D. Замена окна и штатный трей

В приватном Xvfb проверьте замену окна от прежнего архива к новому и обратно. Для встроенного и Proton окон ожидаются два перехода и точный возврат. Отдельно запустите принятый стенд `eed9659b` с `--tray-auto`. Требуются график WAN, переходы состояния, регистрация значка, средний щелчок, Esc и совпадение исходных 631 файла после возврата.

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

## E. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-package-rotation-budget.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-packaged-rotation-budget.md` с SHA карточки, кандидата, родителя и бандла, SHA-256 обоих архивов и итогами `PIN`, `IMAGE`, `PACKAGES`, `BUILD`, `DAEMON`, `GENERATIONS`, `PAYLOAD`, `PACKED_BUDGET`, `PACKED_AUTH`, `PACKED_DASHBOARD`, `PACKED_POLL`, `CHECKS_RESTORE`, `HANDOVER`, `PACKED`, `SHUTDOWN`. Укажите результаты на 59-й и 60-й секундах, срочный сценарий, пути импортов, состояние трея и возврат префикса. При сбое или пропуске укажите причину. Рабочий шлюз вне проверки.
