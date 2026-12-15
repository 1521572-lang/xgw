# ThinkCentre · P1 · Подготовка рабочего окна GUI af5c1409

Flash, проверьте готовность к рабочему окну для архива `af5c1409` с исправлением обработки 401. В отдельной Ubuntu 24.04 VM сверьте допуск архива и три случая отказа до распаковки. Затем на ThinkCentre только чтениями сверьте установленный префикс, снимок готовности и существующую копию для отката. На этом проходе зафиксируйте `APPLY=SKIPPED` при любом состоянии шлюза. [Приёмка архива](https://github.com/1521572-lang/xgw/blob/0902e89cc268de92dcb9fe7dd9f1ce7b132c63a1/docs/reports/2026-12-15T1046Z_p1-gui-packaged-session-expiry.md) · [Предыдущие чтения шлюза](https://github.com/1521572-lang/xgw/blob/b4a5f57817d075cef39bb729c41e63432b3e7621/docs/reports/2026-12-15T0849Z_p1-gui-live-window-af5c1409-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-af5c1409-preflight-2026-12-15-900127ab` |
| Последний отчёт очереди | `0902e89cc268de92dcb9fe7dd9f1ce7b132c63a1` |
| Исходник Linux-архива | `af5c1409cb5a9af8fbdf0ab3f9bbb64db8d44938` |
| SHA-256 Linux-архива | `ce1fe3c58a83d7c05adbe8f53b4f3c28398293136c68b438b06ac593b9c16d77` |
| Помощник и исходник window.tar | `900127ab2bb1782a927bd3273dde2ace6f71457d` |
| Родитель и предок бандла | `bd81cf3a352f61f8848ee3445fef51b9fff5fff1` |
| Ветка бандла | `refs/heads/codex/gui-live-window-af5c1409-20261215` |
| SHA-256 бандла | `b46629202b406e356eddf6268a367098bfe1e0e27ace99b731c581d81fdf9538` |
| SHA-256 window.tar | `b7507dd6698bf07bfdda322f477ee9aabfe330efd446e1522e4163072dd96b65` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 исторического внешнего юнита | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление комплекта

Включите запись последовательного журнала с начала запуска гостя. Укажите полный `TASK_SHA` коммита этой карточки и абсолютные `XGW_ACCEPTED_VM_IMAGE`, `XGW_GUI_PACKAGE_ARCHIVE`. Используйте сохранённый архив из отчёта. Если кеша нет, соберите закреплённый исходник как в разделе B карточки пакета и сверьте приведённый выше SHA-256. Передайте перечисленные в `sources.sha256` архивы и сам манифест локальным диском в одноразовую копию Ubuntu 24.04. [Команда повторной сборки](https://github.com/1521572-lang/xgw/blob/3bd9d8a067b22afacef8012247ac3cac8ca119ae/docs/handoff/P1-GUI-PACKAGED-SESSION-EXPIRY-THINKCENTRE-2026-12-15.md#b-подготовка-гостя-и-две-сборки).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
archive=${XGW_GUI_PACKAGE_ARCHIVE:?Укажите принятый архив GUI}
[[ "$image" = /* && -f "$image" && "$archive" = /* && -f "$archive" ]]
code=900127ab2bb1782a927bd3273dde2ace6f71457d
parent=bd81cf3a352f61f8848ee3445fef51b9fff5fff1
package=af5c1409cb5a9af8fbdf0ab3f9bbb64db8d44938
report=0902e89cc268de92dcb9fe7dd9f1ce7b132c63a1
ref=refs/heads/codex/gui-live-window-af5c1409-20261215
card=docs/handoff/P1-GUI-LIVE-WINDOW-AF5C1409-PREFLIGHT-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-window-af5c1409.bundle
installed=1914cda32d140b71616a1557dafd83abffc46d3e
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-af5c1409.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$package" "$installed" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' b46629202b406e356eddf6268a367098bfe1e0e27ace99b731c581d81fdf9538 "$pin_dir/code.bundle" | sha256sum --strict -c -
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
printf '%s  %s\n' b7507dd6698bf07bfdda322f477ee9aabfe330efd446e1522e4163072dd96b65 "$pin_dir/window.tar" \
    ce1fe3c58a83d7c05adbe8f53b4f3c28398293136c68b438b06ac593b9c16d77 "$pin_dir/release.tar.gz" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum candidate.tar package-source.tar baseline.tar parent-tools.tar window.tar release.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-window-af5c1409.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Комплект в отдельной VM

Выполните от обычного пользователя без сетевого адаптера. Проверьте с готовым архивом четыре сценария. Принятый кандидат распаковывается и даёт 635 файлов, совпадающих с исходником пакета. Родительский помощник отклоняет SHA нового кандидата. Новый помощник отклоняет байты архива при выборе `a051a30d` и отклоняет повреждённую копию до извлечения. Ожидаются 38 проверок помощника и копии, а также 19 проверок чтения снимка.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-window-af5c1409.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' b7507dd6698bf07bfdda322f477ee9aabfe330efd446e1522e4163072dd96b65 "$XGW_INPUT_DIR/window.tar" \
    ce1fe3c58a83d7c05adbe8f53b4f3c28398293136c68b438b06ac593b9c16d77 "$XGW_INPUT_DIR/release.tar.gz" | sha256sum --strict -c -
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
selected = "af5c1409cb5a9af8fbdf0ab3f9bbb64db8d44938"
if phase == "wrong-revision":
    selected = "a051a30db9d737076a52cca0b051bd348daa97c9"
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
printf '%s  %s\n' b7507dd6698bf07bfdda322f477ee9aabfe330efd446e1522e4163072dd96b65 "$pin_dir/window.tar" \
    ce1fe3c58a83d7c05adbe8f53b4f3c28398293136c68b438b06ac593b9c16d77 "$pin_dir/release.tar.gz" | sha256sum --strict -c -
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
qemu-img check -f qcow2 "$pin_dir/noble-gui-window-af5c1409.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-live-window-af5c1409-preflight.md` с SHA карточки, помощника, пакета и бандла, SHA-256 Linux-архива и window.tar, итогами `PIN`, `IMAGE`, `PACKAGES`, `WINDOW_CONTRACTS`, `ARCHIVE`, `SNAPSHOT`, `HOST`, `APPLY` и `SHUTDOWN`. Укажите состояние, свежесть, число отвечающих участников, результат сверки копии и причину отложения. Приватные файлы, их пути, параметры шлюза и запись согласования сохраните локально.
