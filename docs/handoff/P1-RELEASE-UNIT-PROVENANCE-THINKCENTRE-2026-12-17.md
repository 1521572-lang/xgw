# ThinkCentre · P1 · Происхождение отличий unit-файлов перед обновлением

Для принятого архива `5709e261` предварительная проверка обнаружила на ThinkCentre четыре отличающихся unit-файла. В исходниках релиза обновлены `xgw-core.service` и `xgw-core-recover@.service`. Сверьте байты всех четырёх с прежним пакетом и новым архивом. Определите, какие локальные настройки надо сохранить при подготовке рабочего окна. Текущий шлюз доступен только для чтения в рамках этого ТЗ. [Предыдущая проверка](https://github.com/1521572-lang/xgw/blob/e383a2a04a0391b8646ebd1495e389d9772dab05/docs/reports/2026-12-17T0745Z_p1-release-archive-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-unit-provenance-2026-12-17-ed1a014c` |
| Предыдущий отчёт очереди | `e383a2a04a0391b8646ebd1495e389d9772dab05` |
| Кандидат с помощником | `ed1a014c106931b16b66228db00d30bdb2795de0` |
| Родитель и предок бандла | `ffcabd7cc8c78a1f28c117168ef913a58ae22d7f` |
| Ветка бандла | `refs/heads/codex/release-unit-provenance-20261217` |
| SHA-256 бандла | `a881e6c683a22c978ddbd00283ab68a9eae423a8c2a2fc7e007a2e68d326f237` |
| SHA-256 candidate.tar | `d9e373b2495b953de69428e7f6cc26314a87e48a1ae8d8309a77d7f3e047fd33` |
| SHA-256 списка изменённых путей | `8db04cf46151cadc1c48cb70b2e1617f3f0e2e04fcdd3b54ea7c88b026557eb3` |
| Исходный коммит Linux-архива | `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e` |
| SHA-256 принятого Linux-архива | `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки, абсолютный `XGW_ACCEPTED_VM_IMAGE` и `PACKED_ARCHIVE`. Возьмите сохранённый архив из отчёта. Если он утрачен, используйте порядок восстановления и точный SHA-256 из предыдущей карточки. Передайте три tar и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки. [Карточка приёмки архива](https://github.com/1521572-lang/xgw/blob/2c2975f49e1ac8ccd60b1c65a4cf76eb451fb38a/docs/handoff/P1-RELEASE-ARCHIVE-GUI-THINKCENTRE-2026-12-17.md).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
archive=${PACKED_ARCHIVE:?Укажите принятый Linux-архив}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
[[ "$archive" = /* && -f "$archive" ]]
code=ed1a014c106931b16b66228db00d30bdb2795de0
parent=ffcabd7cc8c78a1f28c117168ef913a58ae22d7f
report=e383a2a04a0391b8646ebd1495e389d9772dab05
ref=refs/heads/codex/release-unit-provenance-20261217
card=docs/handoff/P1-RELEASE-UNIT-PROVENANCE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-release-unit-provenance.bundle
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
pin_dir=$(mktemp -d /tmp/xgw-unit-provenance-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
for commit in "$parent" "$baseline"; do
    git cat-file -e "$commit^{commit}" || git fetch --no-tags origin "$commit"
done
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a881e6c683a22c978ddbd00283ab68a9eae423a8c2a2fc7e007a2e68d326f237 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 8db04cf46151cadc1c48cb70b2e1617f3f0e2e04fcdd3b54ea7c88b026557eb3 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
cp -- "$archive" "$pin_dir/release.tar.gz"
printf '%s  %s\n' d9e373b2495b953de69428e7f6cc26314a87e48a1ae8d8309a77d7f3e047fd33 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar \
    f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c release.tar.gz >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-unit-provenance.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `docs/helpers/install_code_readiness.py` и `tests/test_install_code_readiness.py`.

## B. Контракты и сверка префикса в госте

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest, `XGW_INPUT_DIR` на каталог с диска входов. Выполните блок обычным пользователем. Ожидается один целевой тест, который различает все варианты происхождения файлов, и 78 тестов в регрессии. В регрессии укажите все исходы, включая штатные пропуски.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-unit-provenance.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for input in candidate baseline; do
    mkdir -m 700 -- "$work/$input"
    tar -xf "$XGW_INPUT_DIR/$input.tar" -C "$work/$input"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
export PYTHONPATH="$work/candidate:$work/candidate/src:$work/candidate/tests"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_tests TARGET tests/test_install_code_readiness.py -k test_registered_unit_differences_compare_both_package_versions
run_tests REGRESSION tests/test_zapret2_bundle.py tests/test_install_code_readiness.py \
    tests/test_install_code_runtime.py
~~~

Для проверки на реальных пакетных шаблонах подготовьте временный префикс прежней базы. Добавьте к копиям двух unit-файлов синтетические локальные настройки. Выполните CLI с флагом `--release-bundle` и подтвердите четыре отличия с ожидаемым происхождением. Сравните байты всех файлов после чтения.

~~~bash
"$TEST_PY" -B -P - "$work" "$XGW_INPUT_DIR/release.tar.gz" <<'PY' 2>&1 | tee "$work/PREFIX.log"
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

from docs.helpers.gui_dashboard_prefix import stage
from xgw.install import UNIT_FILES

work, archive = map(Path, sys.argv[1:])
baseline, prefix = work / "baseline", work / "prefix"
prefix.mkdir(mode=0o700)
with tarfile.open(archive, "r:gz") as payload:
    payload.extractall(work / "unpacked", filter="data")
source = work / "unpacked/xgw"
units = prefix / "etc/systemd/system"
units.mkdir(parents=True)
for name in UNIT_FILES:
    shutil.copyfile(baseline / "packaging" / name, units / name)
for name in ("xgw-net.service", "xgw.service"):
    with (units / name).open("a", encoding="utf-8") as stream:
        stream.write("\n[Service]\nTimeoutStartSec=137s\n")
stage(baseline, prefix, {**os.environ, "XGW_ROOT": str(prefix)})
before = {path: path.read_bytes() for path in units.iterdir()}
result = json.loads(subprocess.check_output([
    sys.executable, "-B", "-P", "-m", "docs.helpers.install_code_readiness",
    str(baseline), str(source), "--root", str(prefix), "--release-bundle",
], text=True))
assert result["state"] == "BASELINE"
assert result["release_bundle"] == {"version": "1.0.9", "source": "VALID", "target": "ABSENT"}
assert result["registered_units"] == {
    "expected": 10,
    "matched": 6,
    "missing": [],
    "modified": ["xgw-core-recover@.service", "xgw-core.service", "xgw-net.service", "xgw.service"],
    "differences": {
        "matches_baseline": ["xgw-core-recover@.service", "xgw-core.service"],
        "differs_from_both": ["xgw-net.service", "xgw.service"],
        "baseline_unavailable": [],
        "installed_unreadable": [],
    },
}
assert {path: path.read_bytes() for path in units.iterdir()} == before
print("PREFIX=PASS", json.dumps(result, sort_keys=True))
PY
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

## C. Чтения ThinkCentre

На хосте используйте `pin_dir` из A. Выполните сверку из временного каталога обычным пользователем. Запишите происхождение каждого отличающегося unit-файла, статус цели zapret2 1.0.9 и свежий снимок готовности. Проверьте зарегистрированный systemd-фрагмент и наличие drop-in для четырёх файлов из предыдущего отчёта. Если одно чтение недоступно, зафиксируйте причину и продолжите остальные. Окно установки остаётся отдельной задачей после согласования владельцем.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 ]]
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
host_work=$(mktemp -d /var/tmp/xgw-unit-provenance-host.XXXXXXXX)
for input in candidate baseline; do
    mkdir -m 700 -- "$host_work/$input"
    tar -xf "$pin_dir/$input.tar" -C "$host_work/$input"
done
mkdir -m 700 -- "$host_work/release"
tar -xzf "$pin_dir/release.tar.gz" -C "$host_work/release"
host_env=(env -i PATH=/usr/bin:/bin LANG=C.UTF-8
          PYTHONPATH="$host_work/candidate:$host_work/candidate/src" /usr/bin/python3 -B -P)
manifest_rc=0
"${host_env[@]}" -m docs.helpers.install_code_readiness \
    "$host_work/baseline" "$host_work/release/xgw" --root / --release-bundle \
    >"$host_work/HOST-FILES.json" 2>"$host_work/HOST-FILES.err" || manifest_rc=$?
printf 'HOST_FILES RC=%s\n' "$manifest_rc"
snapshot_rc=0
"${host_env[@]}" -m docs.helpers.install_code_runtime rotation-snapshot \
    >"$host_work/HOST-SNAPSHOT.json" 2>"$host_work/HOST-SNAPSHOT.err" || snapshot_rc=$?
printf 'HOST_SNAPSHOT RC=%s\n' "$snapshot_rc"
{
    for unit in xgw-core-recover@xray.service xgw-core-recover@sing-box.service \
        xgw-core.service xgw-net.service xgw.service; do
        printf '\n[%s]\n' "$unit"
        unit_rc=0
        systemctl show "$unit" -p FragmentPath -p DropInPaths -p NeedDaemonReload || unit_rc=$?
        printf 'RC=%s\n' "$unit_rc"
    done
} >"$host_work/HOST-SYSTEMD.log" 2>&1
printf 'WORK=%s APPLY=SKIPPED\n' "$host_work"
~~~

Сопоставьте `matches_baseline` с изменениями пакета. Для `differs_from_both` локально сравните директивы со старым шаблоном, проверьте наличие drop-in и зафиксируйте названия секций и директив, которые требуют внимания. Публикуйте только названия, факт наличия drop-in и агрегированное состояние снимка. Полные unit-файлы, значения директив и их локальные пути оставьте в закрытых артефактах ThinkCentre. Установка ждёт состояния `HEALTHY` и согласованного окна.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-unit-provenance.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-unit-provenance.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и исходного коммита Linux-архива, SHA-256 бандла и всех трёх tar. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `PREFIX`, `HOST_FILES`, `HOST_SYSTEMD`, `HOST_SNAPSHOT`, `SHUTDOWN` и `APPLY=SKIPPED`. Для незавершённых фаз укажите первую причину.
