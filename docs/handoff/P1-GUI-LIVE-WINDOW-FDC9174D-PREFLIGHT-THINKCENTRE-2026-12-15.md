# ThinkCentre · P1 · Подготовка рабочего окна GUI fdc9174d

Flash, проверьте готовность к рабочему окну для архива `fdc9174d` с секциями Xray в журнале ротации. В одноразовой Ubuntu 24.04 VM сверьте допуск архива, три отказа до распаковки и условия обновления из принятого помощника. На ThinkCentre сверьте установленный префикс, снимок готовности и копию для отката. На этом проходе зафиксируйте `APPLY=SKIPPED` при любом состоянии шлюза. [Приёмка архива](https://github.com/1521572-lang/xgw/blob/c3e92ccd7924766f1918fd017dc2f129a9b18890/docs/reports/2026-12-15T2035Z_p1-gui-packaged-xray-restart-sections.md) · [Принятая проверка снимка после HTTPS](https://github.com/1521572-lang/xgw/blob/779cf3822abda185e3e9bb66a2db4c9a61b76767/docs/reports/2026-12-15T1726Z_p1-gui-window-health-after-https.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-fdc9174d-preflight-2026-12-15-92acbee0` |
| Последний отчёт очереди | `c3e92ccd7924766f1918fd017dc2f129a9b18890` |
| Исходник Linux-архива | `fdc9174d2483a80666155da627ce7e69f665f896` |
| SHA-256 Linux-архива | `b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045` |
| Помощник и исходник window.tar | `92acbee074fa8fb5b8c04c42f2de5107cf8bdf9f` |
| Родитель и предок бандла | `0f0582c007e73eba480021bc0cacc0f8cc5572c1` |
| Ветка бандла | `refs/heads/codex/gui-live-window-fdc9174d-20261215` |
| SHA-256 бандла | `d0a3fa48dcfacd721ba5250608641ddeb30ffb4955b456560033ae6d27918906` |
| SHA-256 window.tar | `abefba68389c7064802a0319f2a026ae3c9750a39ae71834bc8eda6b082a9935` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 исторического внешнего юнита | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление комплекта

Включите запись последовательного журнала с начала запуска гостя. Укажите полный `TASK_SHA` коммита этой карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. Используйте сохранённый архив из отчёта. Если кеша нет, соберите закреплённый исходник как в разделе B карточки пакета и сверьте приведённый выше SHA-256. Передайте перечисленные в `sources.sha256` архивы и сам манифест локальным диском в одноразовую копию Ubuntu 24.04. [Команда повторной сборки](https://github.com/1521572-lang/xgw/blob/672ef8ba849285cac90d5f45225bf6e119b9a6eb/docs/handoff/P1-GUI-PACKAGED-XRAY-RESTART-SECTIONS-THINKCENTRE-2026-12-15.md#b-подготовка-гостя-и-две-сборки).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите принятый архив GUI}
[[ "$image" = /* && -f "$image" && "$archive" = /* && -f "$archive" ]]
code=92acbee074fa8fb5b8c04c42f2de5107cf8bdf9f
parent=0f0582c007e73eba480021bc0cacc0f8cc5572c1
package=fdc9174d2483a80666155da627ce7e69f665f896
report=c3e92ccd7924766f1918fd017dc2f129a9b18890
ref=refs/heads/codex/gui-live-window-fdc9174d-20261215
card=docs/handoff/P1-GUI-LIVE-WINDOW-FDC9174D-PREFLIGHT-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-window-fdc9174d.bundle
installed=1914cda32d140b71616a1557dafd83abffc46d3e
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-fdc9174d.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$package" "$installed" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' d0a3fa48dcfacd721ba5250608641ddeb30ffb4955b456560033ae6d27918906 "$pin_dir/code.bundle" | sha256sum --strict -c -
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
printf '%s  %s\n' abefba68389c7064802a0319f2a026ae3c9750a39ae71834bc8eda6b082a9935 "$pin_dir/window.tar" \
    b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045 "$pin_dir/release.tar.gz" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum candidate.tar package-source.tar baseline.tar parent-tools.tar window.tar release.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-window-fdc9174d.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Комплект в отдельной VM

Выполните от обычного пользователя без сетевого адаптера. Проверьте с готовым архивом четыре сценария. Принятый кандидат распаковывается и даёт 635 файлов, совпадающих с исходником пакета. Родительский помощник отклоняет SHA нового кандидата. Новый помощник отклоняет байты архива при выборе `0389d54f` и отклоняет повреждённую копию до извлечения. В `WINDOW_CONTRACTS` ожидаются 57 проверок, в `SNAPSHOT` — 44.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-window-fdc9174d.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' abefba68389c7064802a0319f2a026ae3c9750a39ae71834bc8eda6b082a9935 "$XGW_INPUT_DIR/window.tar" \
    b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045 "$XGW_INPUT_DIR/release.tar.gz" | sha256sum --strict -c -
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
selected = "fdc9174d2483a80666155da627ce7e69f665f896"
if phase == "wrong-revision":
    selected = "0389d54fdca732c3f5643252837d2f19637c04bf"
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
printf '%s  %s\n' abefba68389c7064802a0319f2a026ae3c9750a39ae71834bc8eda6b082a9935 "$pin_dir/window.tar" \
    b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045 "$pin_dir/release.tar.gz" | sha256sum --strict -c -
tar -xf "$pin_dir/window.tar" -C "$host/window"
tar -xf "$pin_dir/baseline.tar" -C "$host/baseline"
tar -xf "$pin_dir/release.tar.gz" -C "$host/release"
host_env=(env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH="$host/window:$host/window/src" /usr/bin/python3 -B -P)
"${host_env[@]}" -m docs.helpers.install_code_readiness "$host/baseline" "$host/release/xgw" --root / \
    >"$host/HOST-MANIFEST.log" 2>&1 || printf 'HOST_MANIFEST=BLOCKED\n'
snapshot_rc=0
"${host_env[@]}" -m docs.helpers.install_code_runtime rotation-snapshot >"$host/SNAPSHOT.log" 2>&1 || snapshot_rc=$?
printf 'SNAPSHOT RC=%s\n' "$snapshot_rc"
printf '%s  %s\n' bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719 /etc/systemd/system/xgw.service \
    | sha256sum --strict -c - || printf 'HOST_UNIT=BLOCKED\n'
stat -c '%d %n' /var/backups /opt/xgw/lib /opt/xgw /usr/local/bin >"$host/FILESYSTEMS.log" \
    || printf 'HOST_FILESYSTEMS=BLOCKED\n'
printf 'APPLY=SKIPPED\n'
~~~

Ожидаемое состояние рабочего манифеста — `BASELINE` и 631 файл исходной установки. По `FILESYSTEMS.log` проверьте, что четыре каталога на одном устройстве. Снимок для будущего окна должен содержать `ready=true` и `state=HEALTHY`. Укажите признаки готовности, состояние сборки и `rotation.decision` из сводки. Для установленной `1914cda3` поле решения ожидаемо равно `null`. Если ранее сохранены `CURRENT_PAYLOAD` и независимо записанная `CURRENT_PAYLOAD_SHA256`, сравните контрольную сумму архива и выполните `sudo -n tar --compare --numeric-owner --directory=/ --file="$CURRENT_PAYLOAD"`, либо ту же команду без sudo при доступе. Проверьте `PRAGMA quick_check` через подключение SQLite только для чтения. Сверьте существующие отчётные признаки активных служб, DHCP, перехвата и HTTPS по доступным чтениям. При отсутствии рабочей копии или доступа укажите блокировку соответствующего чтения. Готовность к установке фиксируйте отдельно от результатов чтений. Для будущего применения требуется явное согласование владельцем и свежая сверка непосредственно перед окном.

## D. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-window-fdc9174d.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-live-window-fdc9174d-preflight.md` с SHA карточки, помощника, пакета и бандла, SHA-256 Linux-архива и window.tar, итогами `PIN`, `IMAGE`, `PACKAGES`, `WINDOW_CONTRACTS`, `ARCHIVE`, `SNAPSHOT`, `HOST`, `APPLY` и `SHUTDOWN`. Укажите состояние, свежесть, число отвечающих участников, результат сверки копии и причину отложения. Приватные файлы, их пути, параметры шлюза и запись согласования сохраните локально.
