# ThinkCentre · P1 · Подготовка рабочего окна GUI f75e21a0

Flash, проверьте подготовку к рабочему окну для принятого архива `f75e21a0` с очисткой отчёта после 401. В отдельной Ubuntu 24.04 VM сверьте допуск архива и отказы. Затем на ThinkCentre только чтениями сверьте установленный префикс, снимок готовности и уже существующую копию для отката. На этом проходе зафиксируйте `APPLY=SKIPPED` при любом состоянии шлюза. [Приёмка архива](https://github.com/1521572-lang/xgw/blob/376e7ae544729b3243d034687398f13c73450b88/docs/reports/2026-12-15T0609Z_p1-gui-packaged-traffic-auth.md) · [Последнее рабочее чтение](https://github.com/1521572-lang/xgw/blob/cc70596004c9bccdc1d493c55c364e4100d9c110/docs/reports/2026-12-15T0446Z_p1-gui-live-window-19211a67-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-f75e21a0-preflight-2026-12-15-c4926121` |
| Последний отчёт очереди | `376e7ae544729b3243d034687398f13c73450b88` |
| Исходник Linux-архива | `f75e21a0cd8167e9fdd45537c4d70a2297877bef` |
| SHA-256 Linux-архива | `979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f` |
| Помощник и исходник window.tar | `c492612194df5aef8bd14cde6a48f30054655de7` |
| Родитель и предок бандла | `30eea103ceae380a8415fb97eebaa219c03ecf7a` |
| Ветка бандла | `refs/heads/codex/gui-live-window-f75e21a0-20261215` |
| SHA-256 бандла | `4c5716d3f0b10bfd545740670cbb2c45f0ad2beb0c1ac5220ed2acde4df9a33e` |
| SHA-256 window.tar | `c8ec4e8f31dde48b7bf13c12da6503b4764485881fdecff7de001d80a7ef661b` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 исторического внешнего юнита | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление комплекта

Включите запись последовательного журнала с начала запуска гостя. Укажите полный `TASK_SHA` коммита этой карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. Используйте сохранённый архив из отчёта. Если кеша нет, соберите закреплённый исходник как в разделе B карточки пакета и сверьте приведённый выше SHA-256. Передайте перечисленные в `sources.sha256` архивы и сам манифест локальным диском в одноразовую копию Ubuntu 24.04. [Команда повторной сборки](https://github.com/1521572-lang/xgw/blob/27d9f4e5157319b1e656bd122408973ee4a1c67b/docs/handoff/P1-GUI-PACKAGED-TRAFFIC-AUTH-THINKCENTRE-2026-12-15.md#b-подготовка-гостя-и-две-сборки).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите принятый архив GUI}
[[ "$image" = /* && -f "$image" && "$archive" = /* && -f "$archive" ]]
code=c492612194df5aef8bd14cde6a48f30054655de7
parent=30eea103ceae380a8415fb97eebaa219c03ecf7a
package=f75e21a0cd8167e9fdd45537c4d70a2297877bef
report=376e7ae544729b3243d034687398f13c73450b88
ref=refs/heads/codex/gui-live-window-f75e21a0-20261215
card=docs/handoff/P1-GUI-LIVE-WINDOW-F75E21A0-PREFLIGHT-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-window-f75e21a0.bundle
installed=1914cda32d140b71616a1557dafd83abffc46d3e
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-f75e21a0.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$package" "$installed" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 4c5716d3f0b10bfd545740670cbb2c45f0ad2beb0c1ac5220ed2acde4df9a33e "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/proton_code_live.py tests/test_proton_code_live.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/package-source.tar" "$package"
git -C "$repo" archive -o "$pin_dir/baseline.tar" "$installed"
git -C "$repo" archive -o "$pin_dir/parent-tools.tar" "$parent" -- docs/helpers
git -C "$repo" archive --format=tar -o "$pin_dir/window.tar" "$code" -- src \
    docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
install -m 0600 -- "$archive" "$pin_dir/release.tar.gz"
printf '%s  %s\n' c8ec4e8f31dde48b7bf13c12da6503b4764485881fdecff7de001d80a7ef661b "$pin_dir/window.tar" \
    979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f "$pin_dir/release.tar.gz" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum candidate.tar package-source.tar baseline.tar parent-tools.tar window.tar release.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-window-f75e21a0.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Комплект в отдельной VM

Выполните от обычного пользователя без сетевого адаптера. Проверьте с готовым архивом четыре сценария. Принятый кандидат распаковывается и даёт 635 файлов, совпадающих с исходником пакета. Родительский помощник отклоняет SHA нового кандидата. Новый помощник отклоняет байты архива при выборе `19211a67` и отклоняет повреждённую копию до извлечения. Ожидаются 32 проверки помощника и копии, а также 19 проверок чтения снимка.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-window-f75e21a0.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' c8ec4e8f31dde48b7bf13c12da6503b4764485881fdecff7de001d80a7ef661b "$XGW_INPUT_DIR/window.tar" \
    979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f "$XGW_INPUT_DIR/release.tar.gz" | sha256sum --strict -c -
for tree in candidate package-source parent-tools window; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
run_suite() (
    phase=$1
    shift
    cd "$work/candidate"
    timeout -k 15s 12m env PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
run_suite WINDOW_CONTRACTS tests/test_proton_code_live.py tests/test_proton_code_backup.py \
    || printf 'WINDOW_CONTRACTS RC=%s\n' "$?"
run_suite SNAPSHOT tests/test_install_code_runtime.py || printf 'SNAPSHOT_TESTS RC=%s\n' "$?"

for phase in accepted parent-refusal wrong-revision tampered; do
    mkdir -m 700 -- "$work/$phase"
    install -m 0600 -- "$XGW_INPUT_DIR/release.tar.gz" "$work/$phase/release.tar.gz"
done
printf 'changed' >>"$work/tampered/release.tar.gz"
(
    cd "$work"
    for phase in accepted parent-refusal wrong-revision tampered; do
        launcher="$work/window"
        if [[ "$phase" == parent-refusal ]]; then launcher="$work/parent-tools"; fi
        PYTHONPATH="$launcher:$work/window/src" "$TEST_PY" -B -P - "$phase" "$launcher" <<'PY'
import sys
from pathlib import Path

from docs.helpers import install_code_readiness as readiness
from docs.helpers import proton_code_live as window

phase, launcher = sys.argv[1:]
assert Path(window.__file__).resolve().is_relative_to(Path(launcher))
work = Path.cwd()
stage = work / phase
selected = "f75e21a0cd8167e9fdd45537c4d70a2297877bef"
if phase == "wrong-revision":
    selected = "19211a6708d009d82f5e04c1e9a07440332f0c7a"
if phase == "accepted":
    source = window.unpack_release(stage, candidate=selected)
    found = readiness.manifest(source)
    assert len(found) == 635 and found == readiness.manifest(work / "package-source")
    print("ARCHIVE=PASS PAYLOAD=MATCH FILES=635")
else:
    expected = ("release candidate has no accepted archive" if phase == "parent-refusal"
                else "release archive SHA-256 mismatch")
    try:
        window.unpack_release(stage, candidate=selected)
    except window.live.WindowError as exc:
        assert str(exc) == expected
        assert not (stage / "xgw").exists()
        print(f"{phase}=PASS BEFORE_EXTRACTION")
    else:
        raise AssertionError(f"{phase}: archive was accepted")
PY
    done
) | tee "$work/ARCHIVE.log"
~~~

## C. Готовность ThinkCentre

После B распакуйте сверенные `window.tar`, `baseline.tar` и `release.tar.gz` из раздела A в отдельный пользовательский каталог. Сверьте заново SHA-256 window.tar и release.tar.gz по таблице до распаковки. Проверьте состояние установленного префикса, snapshot и размещение каталогов для отката. При недоступности одного чтения выполняйте остальные.

~~~bash
host=$(mktemp -d /var/tmp/xgw-window-preflight.XXXXXXXX)
mkdir -m 700 -- "$host/window" "$host/baseline" "$host/release"
printf '%s  %s\n' c8ec4e8f31dde48b7bf13c12da6503b4764485881fdecff7de001d80a7ef661b "$pin_dir/window.tar" \
    979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f "$pin_dir/release.tar.gz" | sha256sum --strict -c -
tar -xf "$pin_dir/window.tar" -C "$host/window"
tar -xf "$pin_dir/baseline.tar" -C "$host/baseline"
tar -xf "$pin_dir/release.tar.gz" -C "$host/release"
host_env=(env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH="$host/window:$host/window/src" /usr/bin/python3 -B -P)
"${host_env[@]}" -m docs.helpers.install_code_readiness "$host/baseline" "$host/release/xgw" --root / \
    >"$host/HOST-MANIFEST.log" 2>&1 || printf 'HOST_MANIFEST=BLOCKED\n'
snapshot_rc=0
"${host_env[@]}" -m docs.helpers.install_code_runtime gui-snapshot >"$host/SNAPSHOT.log" 2>&1 || snapshot_rc=$?
printf 'SNAPSHOT RC=%s\n' "$snapshot_rc"
printf '%s  %s\n' bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719 /etc/systemd/system/xgw.service \
    | sha256sum --strict -c - || printf 'HOST_UNIT=BLOCKED\n'
stat -c '%d %n' /var/backups /opt/xgw/lib /opt/xgw /usr/local/bin >"$host/FILESYSTEMS.log" \
    || printf 'HOST_FILESYSTEMS=BLOCKED\n'
printf 'APPLY=SKIPPED\n'
~~~

Ожидаемое состояние рабочего манифеста — `BASELINE` и 631 файл исходной установки. По `FILESYSTEMS.log` проверьте, что четыре каталога на одном устройстве. Снимок для будущего окна должен содержать `ready=true` и `state=HEALTHY`. Если ранее сохранены `CURRENT_PAYLOAD` и независимо записанная `CURRENT_PAYLOAD_SHA256`, сравните контрольную сумму архива и выполните `sudo -n tar --compare --numeric-owner --directory=/ --file="$CURRENT_PAYLOAD"`, либо ту же команду без sudo при доступе. Проверьте `PRAGMA quick_check` через подключение SQLite только для чтения. Сверьте существующие отчётные признаки активных служб, DHCP, перехвата и HTTPS по доступным чтениям. При отсутствии рабочей копии или доступа укажите блокировку соответствующего чтения. Готовность к установке фиксируйте отдельно от результатов чтений. Для будущего применения требуется явное согласование владельцем и свежая сверка непосредственно перед окном.

## D. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-window-f75e21a0.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-live-window-f75e21a0-preflight.md` с SHA карточки, помощника, пакета и бандла, SHA-256 Linux-архива и window.tar, итогами `PIN`, `IMAGE`, `PACKAGES`, `WINDOW_CONTRACTS`, `ARCHIVE`, `SNAPSHOT`, `HOST`, `APPLY` и `SHUTDOWN`. Укажите состояние, свежесть, число отвечающих участников, результат сверки копии и причину отложения. Приватные файлы, их пути, параметры шлюза и запись согласования сохраните локально.
