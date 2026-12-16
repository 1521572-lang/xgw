# ThinkCentre · P1 · Архив GUI с навигацией стрелками

Flash, соберите пакет Linux на базе принятого `8b231684`. Из установленного префикса проверьте перемещение фокуса стрелками вверх и вниз, пропуск скрытых и отключённых кнопок, переход через край списка и открытие раздела по Enter. Повторите прежние проверки GUI, обновления, трея и возврата в Ubuntu 24.04 VM. [Приёмка навигации стрелками](https://github.com/1521572-lang/xgw/blob/242e5fe239780d24279f2b8a2e082b3d0444853b/docs/reports/2026-12-16T0508Z_p2-gui-navigation-arrows.md) · [Приёмка предыдущего архива](https://github.com/1521572-lang/xgw/blob/7c78068b2636196ec14a374f712b0ad021242680/docs/reports/2026-12-16T0437Z_p1-gui-packaged-navigation-arrows.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-navigation-arrows-2026-12-16-722fa3f7` |
| Последний отчёт очереди | `242e5fe239780d24279f2b8a2e082b3d0444853b` |
| Кандидат | `722fa3f7cc7d1fde95d3c6525157e86e0b495dcb` |
| Родитель, предок бандла и прежняя поставка | `8b231684724531d10be054bee231b6e574147a8b` |
| SHA-256 прежней поставки | `6370be73623bcc6caea1dd60b4044b3a930e19c4f59a2d0cb7d081517c941c4a` |
| Принятый исходник и сценарии навигации стрелками | `a0351353c42c6b6fc0980f97922ac747ae6d4a28` |
| SHA-256 candidate.tar | `02d7066907b955205ca49f5a88547c3441294f76d0efba7ff2ea59eac08a96c7` |
| Принятый помощник снимка | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Принятый стенд трея | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Ветка бандла | `refs/heads/codex/gui-packaged-navigation-arrows-20261216` |
| SHA-256 бандла | `32f8caed80b471758fd11b76523a922b241f6c3a71938f5778f19258d4cb088b` |
| Ревизия для проверки возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. Последняя переменная указывает на принятый пакет `8b231684`. Если кеша нет, пересоберите пакет командой прежнего ТЗ и сверьте хеш. Передайте перечисленные в `sources.sha256` файлы локальным диском в одноразовую Ubuntu 24.04 VM. Для гостя сохраните последовательный журнал с начала запуска. [Сборка прежнего архива](https://github.com/1521572-lang/xgw/blob/6820906d4af8e4e25fbfc3ba6abf6ef205dab6d2/docs/handoff/P1-GUI-PACKAGED-NAVIGATION-HOME-END-THINKCENTRE-2026-12-16.md#b-подготовка-гостя-и-две-сборки).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
previous_archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите пакет 8b231684}
[[ "$image" = /* && -f "$image" && "$previous_archive" = /* && -f "$previous_archive" ]]
code=722fa3f7cc7d1fde95d3c6525157e86e0b495dcb
previous=8b231684724531d10be054bee231b6e574147a8b
snapshot=a0706645c0f29e7c0f17f08bc9cc94b158a23d6f
accepted=a0351353c42c6b6fc0980f97922ac747ae6d4a28
runner=eed9659bdb4696fcdf3129c544b067d8dd6eaa14
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
installed=1914cda32d140b71616a1557dafd83abffc46d3e
report=242e5fe239780d24279f2b8a2e082b3d0444853b
ref=refs/heads/codex/gui-packaged-navigation-arrows-20261216
card=docs/handoff/P1-GUI-PACKAGED-NAVIGATION-ARROWS-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-gui-packaged-navigation-arrows.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-package-navigation-arrows.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$previous" "$accepted" "$snapshot" "$runner" "$shutdown" "$installed"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 32f8caed80b471758fd11b76523a922b241f6c3a71938f5778f19258d4cb088b "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$previous"
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/tools_window.py)
test "$(git -C "$repo" diff --name-only "$previous" "$code")" = "$expected"
git -C "$repo" diff --exit-code "$accepted" "$code" -- \
    tests/test_vpn_ui_dashboard.py vpn_ui/xgw/tools_window.py
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
git -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 02d7066907b955205ca49f5a88547c3441294f76d0efba7ff2ea59eac08a96c7 "$pin_dir/candidate.tar" | sha256sum --strict -c -
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "$installed"
git -C "$repo" archive -o "$pin_dir/runner.tar" "$runner" -- \
    docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py \
    docs/helpers/install_code_readiness.py docs/helpers/proton_code_rehearsal.py \
    tests/fixtures/gui/state-work.json
git -C "$repo" archive -o "$pin_dir/snapshot-tools.tar" "$snapshot" -- \
    docs/helpers/install_code_runtime.py tests/test_install_code_runtime.py
printf '%s  %s\n' 6370be73623bcc6caea1dd60b4044b3a930e19c4f59a2d0cb7d081517c941c4a "$previous_archive" | sha256sum --strict -c -
install -m 0600 -- "$previous_archive" "$pin_dir/previous.tar.gz"
(cd "$pin_dir" && sha256sum candidate.tar installed-base.tar runner.tar snapshot-tools.tar previous.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-package-navigation-arrows.qcow2"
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
work=$(mktemp -d /tmp/xgw-package-navigation-arrows.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate installed-base runner snapshot-tools; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp" "$work/root"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
~~~

Соберите два архива из проверенной распаковки `candidate.tar` в той же цепочке инструментов, что для `8b231684`. Если зависимости сборки есть только на ThinkCentre, выполните блок обычным пользователем во временном каталоге, задав абсолютные `BUILD_PY`, `BUILD_SOURCE` и `BUILD_OUTPUT`. Передайте один архив с его `.sha256` в гостя.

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

## C. Состав пакета и проверки установленного кода

В госте укажите абсолютный путь к новой сборке в `PACKED_ARCHIVE`. Сверьте все файлы, режимы и хеши. Должен измениться только `vpn_ui/xgw/tools_window.py`. В `PACKED_ARROWS` ожидаются четыре сценария в X11. Укажите целевую кнопку, активный раздел до и после Enter, пропуск отключённого или скрытого раздела и переход через край. Остальные группы повторяют 178 проверок прежнего архива, включая 12 сценариев Home, End, Enter и F1. Всего ожидаются 182 проверки из установленного префикса.

~~~bash
set -euo pipefail
archive=${PACKED_ARCHIVE:?Укажите архив кандидата}
[[ "$archive" = /* && -f "$archive" ]]
(cd "${archive%/*}" && sha256sum --strict -c -- "${archive##*/}.sha256")
printf '%s  %s\n' 6370be73623bcc6caea1dd60b4044b3a930e19c4f59a2d0cb7d081517c941c4a "$XGW_INPUT_DIR/previous.tar.gz" | sha256sum --strict -c -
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
expected = {"xgw/vpn_ui/xgw/tools_window.py"}
if changed != expected or any(old[name][:2] != new[name][:2] for name in expected):
    raise ValueError(f"unexpected differences: {sorted(changed)}")
actual = readiness.manifest(work / "new/xgw")
if len(actual) != 635 or actual != readiness.manifest(work / "candidate"):
    raise ValueError("archive payload differs from the pinned candidate")
print("PAYLOAD=MATCH FILES=635 GUI_DELTA=1", flush=True)

checks = work / "checks"
for name in (
    "tests/conftest.py", "tests/test_gui_poll.py", "tests/test_vpn_ui_dashboard.py",
    "tests/test_vpn_ui_window.py", "tests/fixtures/gui/state-work.json",
    "tests/fixtures/gui/traffic-work.json", "tests/test_daemon.py", "tests/test_nfqws2.py",
    "tests/links.py", "tests/test_gui_qt.py", "tests/panel_demo.py", "tests/fake_tailscale.py",
    "tests/test_singbox_generations.py", "packaging/xgw-singbox.service",
):
    target = checks / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(work / "candidate" / name, target)
shutil.copyfile(work / "snapshot-tools/tests/test_install_code_runtime.py",
                checks / "tests/test_install_code_runtime.py")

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
from docs.helpers import install_code_runtime
from vpn_ui.theme import qss_builder
from vpn_ui.xgw import backend, panels, sidebar, tools_window, window
from xgw import daemon as runtime_daemon, engine
from xgw.apply import rotation, singbox_generation
from xgw.gui import app, client, listing, pages, traffic
from xgw.gui import window as builtin_window

lib, checks, result = map(Path, sys.argv[1:4])
assert Path(install_code_runtime.__file__).resolve().is_relative_to(checks.parent / "snapshot-tools")
for module in (runtime_daemon, engine, rotation, singbox_generation, app, client, listing, pages,
               traffic, builtin_window):
    assert Path(module.__file__).resolve().is_relative_to(lib / "xgw")
for module in (qss_builder, backend, panels, sidebar, tools_window, window):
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
    rotation_cases = [
        "tests/test_daemon.py::test_started_manual_scan_waits_for_probe_target_and_continues",
        "tests/test_daemon.py::test_stale_scans_trigger_rescan_before_rotation",
        "tests/test_daemon.py::"
        "test_generation_prepare_failure_delays_degraded_rotation_but_not_emergency",
    ]
    login = "tests/test_gui_qt.py::test_builtin_window_clears_the_previous_snapshot_at_login"
    pool_qt = "tests/test_gui_qt.py::test_pool_list_keeps_read_warning_until_success"
    pool_dashboard = (
        "tests/test_vpn_ui_dashboard.py::test_pool_sidebar_keeps_read_warning_until_success"
    )
    metric_cases = [
        "tests/test_vpn_ui_dashboard.py::test_gateway_metric_can_copy_from_keyboard",
        "tests/test_vpn_ui_dashboard.py::test_gateway_metric_keeps_mouse_copy_and_skips_unavailable_values",
    ]
    f1_context = (
        "tests/test_vpn_ui_dashboard.py::test_f1_closes_help_when_geometry_or_content_changes"
    )
    f1_scroll = "tests/test_vpn_ui_dashboard.py::test_f1_respects_settings_scroll_visibility"
    enter = "tests/test_vpn_ui_dashboard.py::test_navigation_buttons_activate_with_enter"
    home_end = (
        "tests/test_vpn_ui_dashboard.py::test_tools_home_and_end_move_focus_without_opening_a_section"
    )
    arrows = (
        "tests/test_vpn_ui_dashboard.py::test_tools_arrows_move_focus_without_opening_a_section"
    )
    suites = (
        ("PACKED_ARROWS", 4, [arrows]),
        ("PACKED_HOME_END", 4, [home_end]),
        ("PACKED_ENTER", 3, [enter]),
        ("PACKED_F1_SCROLL", 2, [f1_scroll]),
        ("PACKED_F1_CONTEXT", 3, [f1_context]),
        ("PACKED_METRIC", 5, metric_cases),
        ("PACKED_POOL_QT", 2, [pool_qt]),
        ("PACKED_POOL_DASHBOARD", 2, [pool_dashboard]),
        ("PACKED_GENERATIONS", 94, ["tests/test_singbox_generations.py"]),
        ("PACKED_DECISION", 3, rotation_cases),
        ("PACKED_RUNTIME", 30, ["tests/test_install_code_runtime.py"]),
        ("PACKED_AUTH", 1, [auth]),
        ("PACKED_LOGIN", 1, [login]),
        ("PACKED_DASHBOARD", 16, [f"tests/test_vpn_ui_dashboard.py::{name}" for name in dashboard_cases]),
        ("PACKED_POLL", 12, ["tests/test_gui_poll.py"]),
    )
    results = {}
    for phase, expected_count, args in suites:
        result = work / f"{phase}.xml"
        try:
            completed = subprocess.run(
                [sys.executable, "-B", "-P", "-c", driver, str(lib), str(checks), str(result), *args],
                env={**env, "PYTHONPATH": f"{lib}:{desktop}:{checks / 'tests'}:"
                                            f"{work / 'snapshot-tools'}"}, cwd=checks,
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
set -euo pipefail
cd "$work/candidate"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
    timeout -k 10s 12m xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session -- \
    env XGW_TEST_TRAY_XVFB=1 "$TEST_PY" -B -m docs.helpers.gui_packaged_handover \
    "$work/previous/xgw" "$work/new/xgw" "$work/handover" 2>&1 | tee "$work/HANDOVER.log"

cd "$work/runner"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
    XDG_RUNTIME_DIR="$work/runtime" PYTHONPATH="$work/runner" \
    timeout -k 15s 12m "$TEST_PY" -B -P -m docs.helpers.gui_dashboard_prefix \
    "$work/installed-base" --source "$work/new/xgw" --fixture-wan --fixture-status --tray-auto \
    2>&1 | tee "$work/PACKED.log"
~~~

## E. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-package-navigation-arrows.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-packaged-navigation-arrows.md` с SHA карточки, кандидата и родителя, SHA-256 бандла, исходника и обоих Linux-архивов. Укажите итоги `PIN`, `IMAGE`, `PACKAGES`, `BUILD`, `PAYLOAD`, `PACKED_ARROWS`, `PACKED_HOME_END`, `PACKED_ENTER`, `PACKED_F1_SCROLL`, `PACKED_F1_CONTEXT`, `PACKED_GENERATIONS`, `PACKED_DECISION`, `PACKED_RUNTIME`, `PACKED_METRIC`, `PACKED_POOL_QT`, `PACKED_POOL_DASHBOARD`, `PACKED_AUTH`, `PACKED_LOGIN`, `PACKED_DASHBOARD`, `PACKED_POLL`, `CHECKS_RESTORE`, `HANDOVER`, `PACKED` и `SHUTDOWN`. Приведите единственный изменённый файл поставки, результат четырёх сценариев навигации стрелками и двенадцати прежних проверок Home, End, Enter и F1, происхождение импортов и точный возврат. Отдельно укажите `APPLY=SKIPPED` для рабочего шлюза.
