# ThinkCentre · P1 · Проверка состава Linux-архива

Примите сборку, которая проверяет CLI, файлы GUI и контрольные суммы комплекта zapret2 после распаковки архива. Проверьте четыре сценария отказа и сохранность опубликованной пары архива и .sha256. Соберите два одинаковых архива и запустите проверки подсказок из временной установки. Для рабочего шлюза укажите `APPLY=SKIPPED`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-payload-2026-12-17-5709e261` |
| Предыдущий отчёт очереди | `85f8788cc54ef3a5f7d52ac665f91c247caa99ee` |
| Кандидат | `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e` |
| Родитель и предок бандла | `a52b1ea413e9d597287b23c80b69e9bbd6b1865a` |
| Ветка бандла | `refs/heads/codex/release-archive-payload-20261217` |
| SHA-256 бандла | `3d68824538d5fbea1ce145faac8fa9b0d9653eb790e3175a084f85eb89bba489` |
| SHA-256 candidate.tar | `71fe88b0f018a0e1a4da991c1c7a9a8814e4d4ebc7737e4c786cff9835d2daf9` |
| SHA-256 списка изменённых путей | `052647a518b49d755f7522e5fd57600ad27726823742aa8e6f86c22ece429d8c` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Проверьте источники, разверните одноразовую копию Ubuntu 24.04 amd64 без сетевого адаптера и ведите последовательный журнал с загрузки. Передайте `candidate.tar` и `sources.sha256` на отдельном диске только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=5709e26133742f4f1f1cc59b257eb0d1c7e2f38e
parent=a52b1ea413e9d597287b23c80b69e9bbd6b1865a
report=85f8788cc54ef3a5f7d52ac665f91c247caa99ee
ref=refs/heads/codex/release-archive-payload-20261217
card=docs/handoff/P1-RELEASE-ARCHIVE-PAYLOAD-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-release-archive-payload.bundle
pin_dir=$(mktemp -d /tmp/xgw-release-payload-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 3d68824538d5fbea1ce145faac8fa9b0d9653eb790e3175a084f85eb89bba489 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 052647a518b49d755f7522e5fd57600ad27726823742aa8e6f86c22ece429d8c "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 71fe88b0f018a0e1a4da991c1c7a9a8814e4d4ebc7737e4c786cff9835d2daf9 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-payload.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `packaging/build_release.py` и `tests/test_build_release.py`. Отчёт по предыдущему заданию закреплён как предок карточки. [Парные замеры SQM](https://github.com/1521572-lang/xgw/blob/85f8788cc54ef3a5f7d52ac665f91c247caa99ee/docs/reports/2026-12-17T0550Z_p2-sqm-verified-session.md).

## B. Модульные проверки

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest и PyQt6, `XGW_INPUT_DIR` на точку монтирования входов. Выполните блок обычным пользователем. Если PyQt6 или Xvfb недоступны, отметьте `PACKED_GUI=BLOCKED` и выполните остальные проверки.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-release-payload.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
packages_rc=0
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log" || packages_rc=$?
printf 'PACKAGES RC=%s\n' "$packages_rc"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_tests TARGET tests/test_build_release.py \
    -k 'test_invalid_archive_preserves_previous_release or test_release_archive_contains_only_declared_sources'
run_tests REGRESSION tests/test_build_release.py tests/test_zapret2_bundle.py \
    tests/test_install.py tests/test_daemon.py tests/test_nfqws2.py tests/test_panel.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

`TARGET` ожидает 6/6. Два исправных архива публикуются, четыре дефекта блокируют публикацию. Зафиксируйте отдельные причины для отсутствующего daemon, файла PNG или SVG по манифесту (в тесте `world-map.svg`), отсутствующего `bundle.json` и изменения байтов `nfqws2`. Во всех четырёх случаях сверяются прежние байты и состав каталога выдачи. Для `REGRESSION` укажите все исходы, включая штатные пропуски.

## C. Две нативные сборки

Соберите два архива в госте при наличии всех зависимостей. Если они есть только на ThinkCentre, выполните этот блок на хосте от обычного пользователя в двух временных каталогах и передайте первую сборку с .sha256 гостю. На машине сборки задайте `XGW_INPUT_DIR` на каталог с тем же закреплённым исходным tar и его контрольной суммой. При отсутствии зависимостей на обеих машинах укажите `BUILD_NATIVE=BLOCKED`. [Требования сборки](https://github.com/1521572-lang/xgw/blob/5709e26133742f4f1f1cc59b257eb0d1c7e2f38e/packaging/README.md).

~~~bash
(
    set -euo pipefail
    umask 077
    [[ "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
    . /etc/os-release
    [[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
    command -v cc make pkg-config
    pkg-config --modversion lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
    build=$(mktemp -d /var/tmp/xgw-release-payload-build.XXXXXXXX)
    printf 'BUILD_WORK=%s\n' "$build"
    for pass in a b; do
        mkdir -p -- "$build/$pass/source" "$build/$pass/tmp"
        tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$build/$pass/source"
        (
            cd "$build/$pass/source"
            if [[ "$pass" == a ]]; then umask 077; else umask 022; fi
            TMPDIR="$build/$pass/tmp" timeout -k 10s 10m /usr/bin/python3 -I -B \
                packaging/build_release.py --output "$build/$pass/dist"
        ) 2>&1 | tee "$build/BUILD-$pass.log"
        (
            cd "$build/$pass/dist"
            files=(*-zapret2.tar.gz)
            [[ "${#files[@]}" -eq 1 && -f "${files[0]}" ]]
            sha256sum --strict -c -- "${files[0]}.sha256"
            printf '%s\n' "${files[0]}" >"$build/ARCHIVE-$pass"
        )
    done
    archive=$(cat "$build/ARCHIVE-a")
    test "$archive" = "$(cat "$build/ARCHIVE-b")"
    cmp -- "$build/a/dist/$archive" "$build/b/dist/$archive"
    sha256sum -- "$build/a/dist/$archive" "$build/b/dist/$archive"
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS\nPACKED_ARCHIVE=%s\n' "$build/a/dist/$archive"
)
~~~

## D. Состав архива и GUI из временной установки

В той же гостевой среде, что в B, задайте `PACKED_ARCHIVE` на абсолютный путь к первому архиву и разместите его .sha256 рядом. Сверьте полный список GUI с манифестом пакета, встроенный комплект версии 1.0.9 и запуск CLI через изолированный Python. Установите содержимое во временный префикс через существующий помощник. Для тестов GUI ожидаются семь результатов, четыре по подсказке о состоянии серверов и три по переходу от F1 к обычной подсказке. `Xvfb` использует локальный X11 без TCP. Если проверка GUI недоступна, перед этим всё равно выполните `ARCHIVE` и `PREFIX`.

~~~bash
set -euo pipefail
archive=${PACKED_ARCHIVE:?Укажите архив кандидата}
[[ "$archive" = /* && -f "$archive" && "$EUID" != 0 ]]
(cd "${archive%/*}" && sha256sum --strict -c -- "${archive##*/}.sha256")
mkdir -m 700 -- "$work/unpacked" "$work/prefix" "$work/xdg-runtime"
cd "$work"
"$TEST_PY" -I -S -B - "$archive" "$work/unpacked" <<'PY'
import os
import sys
import tarfile
from pathlib import Path

archive, unpacked = map(Path, sys.argv[1:])
with tarfile.open(archive, "r:gz") as payload:
    payload.extractall(unpacked, filter="data")
root = unpacked / "xgw"
sys.path.insert(0, str(root / "src"))

from xgw import daemon, zapret2_bundle
from xgw.cli import main
from xgw.gui.bundle import source_files

assert Path(daemon.__file__).resolve().is_relative_to(root / "src")
files = source_files(root / "vpn_ui")
directory = root / zapret2_bundle.RELATIVE
manifest = zapret2_bundle.validate(directory)
assert manifest["version"] == "1.0.9"
assert os.access(directory / "nfqws2", os.X_OK)
try:
    cli_status = main(["--help"])
except SystemExit as exc:
    cli_status = exc.code
assert cli_status == 0
print(f"ARCHIVE=PASS GUI_FILES={len(files)} ZAPRET2_FILES={len(manifest['files'])}")
PY
PYTHONPATH="$work/candidate" "$TEST_PY" -B -P - "$work" <<'PY'
import os
import sys
from pathlib import Path

from docs.helpers.gui_dashboard_prefix import stage

work = Path(sys.argv[1])
prefix = work / "prefix"
stage(work / "unpacked/xgw", prefix, {**os.environ, "XGW_ROOT": str(prefix)})
print("PREFIX=PASS")
PY
unset PYTHONPATH
checks=$work/checks
mkdir -p -- "$checks/tests/fixtures/gui"
cp -- "$work/candidate/tests/"{conftest.py,test_vpn_ui_dashboard.py} "$checks/tests/"
cp -- "$work/candidate/tests/fixtures/gui/state-work.json" "$checks/tests/fixtures/gui/"
lib=$work/prefix/opt/xgw/lib
PYTHONPATH="$lib:$lib/xgw/_desktop" QT_QPA_PLATFORM=xcb XGW_UI_QT=PyQt6 \
    XDG_RUNTIME_DIR="$work/xdg-runtime" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 8m xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' \
    "$TEST_PY" -B -P - "$lib" "$checks" "$work/PACKED-GUI.xml" <<'PY' 2>&1 | tee "$work/PACKED-GUI.log"
import sys
from pathlib import Path

import pytest
from vpn_ui.xgw import overview, panels, window
from xgw.gui import client

lib, checks, result = map(Path, sys.argv[1:])
assert Path(client.__file__).resolve().is_relative_to(lib / "xgw")
for module in (overview, panels, window):
    assert Path(module.__file__).resolve().is_relative_to(lib / "xgw/_desktop/vpn_ui")
print("IMPORTS=INSTALLED_PREFIX", flush=True)
tests = checks / "tests/test_vpn_ui_dashboard.py"
raise SystemExit(pytest.main([
    "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
    "--junitxml", str(result), f"{tests}::test_degraded_gateway_exposes_member_probe_counts",
    f"{tests}::test_f1_tooltip_yields_to_mouse_help",
]))
PY
~~~

## E. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-payload.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-archive-payload.md` при любом исходе. Укажите SHA ТЗ, кандидата и родителя, SHA-256 бандла и `candidate.tar`. Для сборок укажите место, инструментальную цепочку и обе контрольные суммы. Приведите итоги `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `ARCHIVE`, `PREFIX`, `PACKED_GUI`, `SHUTDOWN` и `APPLY=SKIPPED`. Сохраните краткую диагностику каждой незавершённой фазы.
