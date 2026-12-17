# ThinkCentre · P1 · Допуск полного Linux-архива перед рабочим окном

Проверьте архив `5709e261` с принятой сборкой и GUI. Сверьте рабочую базу, зарегистрированные unit-файлы и место установки встроенного zapret2 1.0.9. Сначала подтвердите вывод помощника на временном префиксе в VM. На рабочем шлюзе выполните только чтение. Результат проверки подготовит данные для будущего окна установки. [Приёмка GUI](https://github.com/1521572-lang/xgw/blob/39df437d74adc7d7214484de1c7d6adc4677fbc4/docs/reports/2026-12-17T0715Z_p1-release-archive-gui.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-preflight-2026-12-17-e621c5f0` |
| Предыдущий отчёт очереди | `39df437d74adc7d7214484de1c7d6adc4677fbc4` |
| Кандидат с помощником | `e621c5f04f3636902bd4debdf04ac867a28911b5` |
| Родитель и предок бандла | `8c6e22609349252637efe87c3bf67430bf1858cc` |
| Ветка бандла | `refs/heads/codex/release-archive-preflight-20261217` |
| SHA-256 бандла | `b9b50554be091fa9315a509f01d276d734db012348fe0e611b43c5ea7ff1c66e` |
| SHA-256 candidate.tar | `cd5df9675b70dfd06eb15917ad6e633d165bd796dc75003ad85228204877d535` |
| SHA-256 списка изменённых путей | `534c841ab2ded232e44a324178f77fd8cc9838f5ae4159f0971e7a194bc2b2c4` |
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
code=e621c5f04f3636902bd4debdf04ac867a28911b5
parent=8c6e22609349252637efe87c3bf67430bf1858cc
report=39df437d74adc7d7214484de1c7d6adc4677fbc4
ref=refs/heads/codex/release-archive-preflight-20261217
card=docs/handoff/P1-RELEASE-ARCHIVE-PREFLIGHT-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-release-archive-preflight.bundle
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
pin_dir=$(mktemp -d /tmp/xgw-release-preflight-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
for commit in "$parent" "$baseline"; do
    git cat-file -e "$commit^{commit}" || git fetch --no-tags origin "$commit"
done
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' b9b50554be091fa9315a509f01d276d734db012348fe0e611b43c5ea7ff1c66e "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 534c841ab2ded232e44a324178f77fd8cc9838f5ae4159f0971e7a194bc2b2c4 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
cp -- "$archive" "$pin_dir/release.tar.gz"
printf '%s  %s\n' cd5df9675b70dfd06eb15917ad6e633d165bd796dc75003ad85228204877d535 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar \
    f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c release.tar.gz >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-preflight.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `docs/helpers/install_code_readiness.py` и `tests/test_zapret2_bundle.py`.

## B. Модульные проверки и префикс в госте

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest, `XGW_INPUT_DIR` на каталог с диска входов. Выполните блок обычным пользователем. Ожидаются четыре целевые проверки. В регрессии укажите все исходы, включая штатные пропуски.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-release-preflight.XXXXXXXX)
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
run_tests TARGET tests/test_zapret2_bundle.py -k release_bundle_status
run_tests REGRESSION tests/test_zapret2_bundle.py tests/test_install_code_readiness.py \
    tests/test_install_code_runtime.py
~~~

Проверьте старый CLI без нового флага, затем сравните исходный и обновлённый временный префиксы с тем же архивом. В госте новый флаг показывает два отличия unit-файлов от прежней базы. Подтвердите целостность и статус `ABSENT` для нового комплекта, его `MATCH` после копирования во временный префикс и сохранность пути 1.0.8. Копирование в этом блоке использует штатный файловый установщик комплекта в указанном префиксе.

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
from xgw import zapret2_bundle
from xgw.install import UNIT_FILES

work, archive = map(Path, sys.argv[1:])
baseline, prefix = work / "baseline", work / "prefix"
prefix.mkdir(mode=0o700)
with tarfile.open(archive, "r:gz") as payload:
    payload.extractall(work / "unpacked", filter="data")
source = work / "unpacked/xgw"
opt = prefix / "opt/xgw"
units = prefix / "etc/systemd/system"
units.mkdir(parents=True)
for name in UNIT_FILES:
    shutil.copyfile(baseline / "packaging" / name, units / name)
previous = opt / "zapret2/1.0.8/nfqws2"
previous.parent.mkdir(parents=True)
previous.write_bytes(b"fixture for the previous path")
env = {**os.environ, "XGW_ROOT": str(prefix)}
cli = [sys.executable, "-B", "-P", "-m", "docs.helpers.install_code_readiness",
       str(baseline), str(source), "--root", str(prefix)]

stage(baseline, prefix, env)
base = json.loads(subprocess.check_output(cli, text=True))
assert base["state"] == "BASELINE"
assert "release_bundle" not in base and "registered_units" not in base
before = json.loads(subprocess.check_output([*cli, "--release-bundle"], text=True))
assert before["state"] == "BASELINE"
assert before["release_bundle"] == {"version": "1.0.9", "source": "VALID", "target": "ABSENT"}
assert before["registered_units"]["missing"] == []
assert before["registered_units"]["modified"] == [
    "xgw-core-recover@.service", "xgw-core.service",
]
assert not (opt / zapret2_bundle.RELATIVE).exists()
print("PREFIX_BEFORE=PASS", json.dumps(before, sort_keys=True))

stage(source, prefix, env)
zapret2_bundle.install(source / zapret2_bundle.RELATIVE, opt)
after = json.loads(subprocess.check_output([*cli, "--release-bundle"], text=True))
assert after["state"] == "CANDIDATE"
assert after["release_bundle"] == {"version": "1.0.9", "source": "VALID", "target": "MATCH"}
assert after["registered_units"] == before["registered_units"]
assert previous.read_bytes() == b"fixture for the previous path"
print("PREFIX_AFTER=PASS", json.dumps(after, sort_keys=True))
PY
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

## C. Чтения ThinkCentre

На хосте используйте `pin_dir` из A. Выполните сверку из временного каталога обычным пользователем. Запишите состояние кода, названия отсутствующих и отличающихся unit-файлов, статус цели zapret2 1.0.9 и свежий снимок готовности. Если одно чтение недоступно, зафиксируйте причину и продолжите остальные. Окно установки остаётся отдельной задачей после согласования владельцем.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 ]]
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
host_work=$(mktemp -d /var/tmp/xgw-release-preflight-host.XXXXXXXX)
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
printf 'WORK=%s APPLY=SKIPPED\n' "$host_work"
~~~

Зафиксируйте состояние из свежего снимка и сопоставьте его с предыдущим чтением, в котором шлюз был `DEGRADED`. `target=BLOCKED` фиксирует конфликт или недоступность цели. `target=ABSENT` означает, что каталог версии 1.0.9 свободен. Сопоставление unit-файлов описывает байты на диске и дополняется снимком состояния служб. [Предыдущее чтение шлюза](https://github.com/1521572-lang/xgw/blob/a6182a40fc55bfabc417f6b8cabf80fb8c0738f1/docs/reports/2026-12-16T0654Z_p1-gui-live-window-2a1c0f0d-preflight.md).

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-preflight.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-archive-preflight.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и исходного коммита принятого архива, SHA-256 бандла и всех трёх tar. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `PREFIX_BEFORE`, `PREFIX_AFTER`, `HOST_FILES`, `HOST_SNAPSHOT`, `SHUTDOWN` и `APPLY=SKIPPED`. Для рабочего шлюза приведите названия отличающихся unit-файлов, статус цели и агрегированное состояние снимка.
