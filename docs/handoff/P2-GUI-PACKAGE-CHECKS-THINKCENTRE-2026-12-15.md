# ThinkCentre · P2 · Воспроизводимая проверка установленного GUI

Flash, повторите проверки принятого архива `19211a67` с уточнённой процедурой. Вместо `-k` используйте точные идентификаторы тестов. Каталог для проверки намеренно содержит `f1`. В приватном Xvfb проверьте, как стенд ведёт себя при пропуске первого среднего щелчка и при пропуске всех щелчков. Успех требует сигнала Qt `MiddleClick`, открытия быстрых действий и закрытия по Esc. [Отчёт по архиву](https://github.com/1521572-lang/xgw/blob/0c8b7955c7d698991de7fb079992bb93d5df3dfc/docs/reports/2026-12-15T0403Z_p1-gui-packaged-f1-wan.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-package-checks-2026-12-15-eed9659b` |
| Последний отчёт очереди | `0c8b7955c7d698991de7fb079992bb93d5df3dfc` |
| Кандидат стенда | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` |
| Родитель и предок бандла | `868b9d7d77cf841dc81c436876c4dc8a68011e01` |
| Ветка бандла | `refs/heads/test/p2-gui-package-checks-20261215` |
| SHA-256 бандла | `cac373034ce1d236a678677659e64401c3818aa2fb68a4d662e5c639b246dcb7` |
| Принятый GUI | `19211a6708d009d82f5e04c1e9a07440332f0c7a` |
| SHA-256 принятого архива | `d1fd2587c8e8f4b9db5499dd008a8b298df1d5ece217f63874f21f6e2d5039dc` |
| База временного префикса | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. Используйте ранее принятый архив `19211a67`. При отсутствии кеша пересоберите его по предыдущему ТЗ и сверьте хеш. Передайте файлы из `inputs.sha256` локальным диском в одноразовую Ubuntu 24.04 VM. [Сборка архива](https://github.com/1521572-lang/xgw/blob/263cc9617ed43ed6abbf718d6a6673745ee0fd3f/docs/handoff/P1-GUI-PACKAGED-F1-WAN-THINKCENTRE-2026-12-15.md#b-подготовка-гостя-и-две-сборки).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите принятый архив 19211a67}
[[ "$image" = /* && -f "$image" && "$archive" = /* && -f "$archive" ]]
code=eed9659bdb4696fcdf3129c544b067d8dd6eaa14
parent=868b9d7d77cf841dc81c436876c4dc8a68011e01
report=0c8b7955c7d698991de7fb079992bb93d5df3dfc
release=19211a6708d009d82f5e04c1e9a07440332f0c7a
installed=1914cda32d140b71616a1557dafd83abffc46d3e
ref=refs/heads/test/p2-gui-package-checks-20261215
card=docs/handoff/P2-GUI-PACKAGE-CHECKS-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p2-gui-package-checks.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-package-checks.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$release" "$installed"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' cac373034ce1d236a678677659e64401c3818aa2fb68a4d662e5c639b246dcb7 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = docs/helpers/gui_dashboard_session.py
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent" -- \
    docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py \
    docs/helpers/install_code_readiness.py docs/helpers/proton_code_rehearsal.py \
    tests/fixtures/gui/state-work.json
git -C "$repo" archive -o "$pin_dir/release.tar" "$release" -- \
    tests/conftest.py tests/test_gui_poll.py tests/test_vpn_ui_dashboard.py \
    tests/fixtures/gui/state-work.json
git -C "$repo" archive -o "$pin_dir/installed.tar" "$installed"
printf '%s  %s\n' d1fd2587c8e8f4b9db5499dd008a8b298df1d5ece217f63874f21f6e2d5039dc "$archive" | sha256sum --strict -c -
install -m 0600 -- "$archive" "$pin_dir/accepted.tar.gz"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar release.tar installed.tar accepted.tar.gz >inputs.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-package-checks.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Установленный префикс и точный выбор тестов

Работайте от обычного пользователя без сетевого адаптера. Если нужны PyQt6/QtSvg, Xvfb, xauth, D-Bus, trayer, xdotool и зависимости xcb, установите их из подписанных репозиториев Ubuntu только внутри одноразовой копии и перезапустите её без адаптера. Ожидаются 16 успешных проверок `PACKED_DASHBOARD` и шесть `PACKED_POLL` в разных процессах Qt. Имена каталогов содержат `f1`, как при исходном сбое. После тестов должно пройти восстановление префикса.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-package-f1-checks.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- inputs.sha256)
printf '%s  %s\n' d1fd2587c8e8f4b9db5499dd008a8b298df1d5ece217f63874f21f6e2d5039dc "$XGW_INPUT_DIR/accepted.tar.gz" | sha256sum --strict -c -
for tree in candidate parent release installed; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp" "$work/accepted"
tar -xzf "$XGW_INPUT_DIR/accepted.tar.gz" -C "$work/accepted"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
cd "$work/candidate"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
    XDG_RUNTIME_DIR="$work/runtime" PYTHONPATH="$work/candidate" QT_QPA_PLATFORM=xcb \
    XGW_UI_QT=PyQt6 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 12m xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' \
    dbus-run-session -- "$TEST_PY" -B -P - "$work" 2>&1 <<'PY' | tee "$work/PREFIX.log"
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from docs.helpers.gui_dashboard_prefix import stage
from docs.helpers.proton_code_rehearsal import CODE_PATHS, fingerprint

work = Path(sys.argv[1])
prefix = work / "checks-prefix"
prefix.mkdir(mode=0o700)
env = {**os.environ, "XGW_ROOT": str(prefix)}
driver = """
import sys
from pathlib import Path

import pytest
from vpn_ui.theme import qss_builder
from vpn_ui.xgw import window
from xgw.gui import client

lib, checks, result = map(Path, sys.argv[1:4])
assert Path(client.__file__).resolve().is_relative_to(lib / "xgw")
for module in (qss_builder, window):
    assert Path(module.__file__).resolve().is_relative_to(lib / "xgw/_desktop/vpn_ui")
print("IMPORTS=INSTALLED_PREFIX", flush=True)
raise SystemExit(pytest.main([
    "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
    "--junitxml", str(result), *sys.argv[4:],
]))
"""
names = (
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
checks = work / "release"
suites = (
    ("PACKED_DASHBOARD", 16, [f"tests/test_vpn_ui_dashboard.py::{name}" for name in names]),
    ("PACKED_POLL", 6, ["tests/test_gui_poll.py"]),
)
stage(work / "installed", prefix, env)
original = fingerprint(prefix, CODE_PATHS)
try:
    stage(work / "accepted/xgw", prefix, env)
    lib = prefix / "opt/xgw/lib"
    desktop = lib / "xgw/_desktop"
    for phase, expected, args in suites:
        result = work / f"{phase}.xml"
        subprocess.run(
            [sys.executable, "-B", "-P", "-c", driver, str(lib), str(checks), str(result), *args],
            env={**env, "PYTHONPATH": f"{lib}:{desktop}"}, cwd=checks,
            timeout=180, check=True,
        )
        cases = ET.parse(result).findall(".//testcase")
        assert len(cases) == expected
        assert all(case.find(tag) is None for case in cases for tag in ("failure", "error", "skipped"))
        print(f"{phase}=PASS TESTS={len(cases)}", flush=True)
finally:
    stage(work / "installed", prefix, env)
    assert fingerprint(prefix, CODE_PATHS) == original
    print("CHECKS_RESTORE=PASS", flush=True)
PY
~~~

## C. Штатный и пропущенный щелчок в Xvfb

Обёртка действует только в сеансах стенда. Она возвращает ноль для пропущенного тестового щелчка, имитируя отсутствие события при успешном завершении `xdotool`. Остальные команды, включая Esc, идут в настоящий `xdotool`. Базовый проход с пропуском первого щелчка должен завершиться ошибкой трея и восстановить префикс. Новый стенд должен открыть панель при повторном щелчке. При пропуске всех щелчков требуется отказ после трёх попыток, без открытия панели. Три обычных прохода в отдельных сеансах должны пройти штатно.

~~~bash
mkdir -m 700 -- "$work/input"
cat >"$work/input/xdotool" <<'SH'
#!/bin/sh
set -eu
if [ "$#" -eq 5 ] && [ "$1" = mousemove ] && [ "$4" = click ] && [ "$5" = 2 ]; then
    count=0
    if [ -f "$TRAY_TEST_COUNT" ]; then
        read -r count <"$TRAY_TEST_COUNT"
    fi
    count=$((count + 1))
    printf '%s\n' "$count" >"$TRAY_TEST_COUNT"
    if [ "$TRAY_TEST_MODE" = drop-all ] || { [ "$TRAY_TEST_MODE" = drop-first ] && [ "$count" -eq 1 ]; }; then
        exit 0
    fi
fi
exec /usr/bin/xdotool "$@"
SH
chmod 700 -- "$work/input/xdotool"
run_tray() (
    phase=$1 checkout=$2 mode=$3
    cd "$checkout"
    env -i PATH="$work/input:/usr/bin:/bin" LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        PYTHONPATH="$checkout" TRAY_TEST_MODE="$mode" TRAY_TEST_COUNT="$work/$phase.clicks" \
        timeout -k 15s 10m "$TEST_PY" -B -P -m docs.helpers.gui_dashboard_prefix \
        "$work/installed" --source "$work/accepted/xgw" --fixture-wan --fixture-status --tray-auto \
        2>&1 | tee "$work/$phase.log"
)
rc=0
run_tray BASELINE "$work/parent" drop-first || rc=$?
test "$rc" -eq 1
test "$(cat "$work/BASELINE.clicks")" -eq 1
grep -Fx 'TRAY_ICON=DOCKED' "$work/BASELINE.log"
grep -Fx 'TRAY_AUTO=FAIL RC=1' "$work/BASELINE.log"
grep -Fx 'RESTORE=PASS' "$work/BASELINE.log"

run_tray RECOVERY "$work/candidate" drop-first
grep -Fx 'TRAY_CLICK_ATTEMPT=2' "$work/RECOVERY.log"
grep -Fx 'ACTIVATION=MiddleClick' "$work/RECOVERY.log"
grep -Fx 'QUICK=VISIBLE' "$work/RECOVERY.log"
grep -Fx 'QUICK=CLOSED' "$work/RECOVERY.log"
grep -Fx 'RESTORE=PASS' "$work/RECOVERY.log"

rc=0
run_tray ALL-DROPPED "$work/candidate" drop-all || rc=$?
test "$rc" -eq 1
test "$(cat "$work/ALL-DROPPED.clicks")" -eq 3
grep -Fx 'TRAY_TIMEOUT=ACTIVATION ATTEMPTS=3' "$work/ALL-DROPPED.log"
grep -Fx 'RESTORE=PASS' "$work/ALL-DROPPED.log"
if grep -Eq '^(ACTIVATION=MiddleClick|QUICK=VISIBLE)$' "$work/ALL-DROPPED.log"; then
    exit 1
fi

for pass in 1 2 3; do
    run_tray "NORMAL-$pass" "$work/candidate" pass \
        || printf 'NORMAL-%s RC=%s\n' "$pass" "$?"
done
~~~

## D. Отчёт

После остановки VM сверьте хеш исходного диска и опубликуйте `docs/reports/<UTC>_p2-gui-package-checks.md`. Укажите SHA ТЗ, кандидата, родителя и бандла, SHA-256 принятого архива, версии среды и итоги `PIN`, `IMAGE`, `PACKAGES`, `PACKED_DASHBOARD`, `PACKED_POLL`, `CHECKS_RESTORE`, `BASELINE`, `RECOVERY`, `ALL-DROPPED` и трёх `NORMAL`. Для каждого прохода трея укажите число попыток, результат сигнала Qt, закрытие панели и сверку префикса. При сбое или пропуске укажите причину. Рабочий шлюз, службы и каталог `/opt/xgw` хоста вне проверки.
