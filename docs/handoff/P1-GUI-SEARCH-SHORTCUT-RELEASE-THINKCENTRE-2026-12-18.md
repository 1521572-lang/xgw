# ThinkCentre · P1 · Linux-архив с повторным Ctrl+F в поиске серверов Qt

Соберите два Linux-архива из закреплённого кандидата и сравните их побайтно. Проверьте два изменённых файла `vpn_ui/xgw/sidebar.py` и `vpn_ui/xgw/window.py`. Из временной установки повторите три сценария ввода нового запроса после Ctrl+F в offscreen и X11, а также прежние проверки Qt. Для рабочего шлюза `APPLY=SKIPPED`.

[Приёмка Qt](https://github.com/1521572-lang/xgw/blob/ff70527c6d27a69520cb92fe8510918019766c8e/docs/reports/2026-12-18T2348Z_p2-gui-search-shortcut.md) · [Предыдущая приёмка архива](https://github.com/1521572-lang/xgw/blob/c384cff3e60885b8e83ee357d1b2e0205d4087de/docs/reports/2026-12-18T1941Z_p1-gui-location-scroll-release.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-search-shortcut-release-2026-12-18-47f732c6` |
| Предыдущий отчёт очереди | `ff70527c6d27a69520cb92fe8510918019766c8e` |
| Принятый код Qt | `405825e583faf9abb9f172b9ed2b89cfdc725344` |
| Предыдущий Linux-архив, ревизия | `9d6a1d29e6e2d93901bf8c71b58be108c2368bb4` |
| SHA-256 предыдущего Linux-архива | `46a74837b79588dbfa90f327b0b689a460b0ea8175cb6966f54d0ef9a5c83781` |
| Кандидат | `47f732c6562f38aca123f61c0ade4152fae52e0d` |
| Родитель и предок бандла | `003fae8db2cbe7265ab993528025012720f6e852` |
| Ветка бандла | `refs/heads/codex/gui-search-shortcut-release-20261218` |
| SHA-256 бандла | `ae86b4bd4de557a73df05de0137c125d1abdb49c64f374accb562c2094b507fc` |
| SHA-256 candidate.tar | `e53d2ad034fc62b632389c18e503bfc3aeccc35e147a52b9d3a3df38031f440b` |
| SHA-256 списка изменённых путей | `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` |
| SHA-256 vpn_ui/xgw/sidebar.py | `af5a994a757c7fc0dd09efafb827aefb2b9841b3cef6f48c466e47a0feda2e64` |
| SHA-256 vpn_ui/xgw/window.py | `85a095e0c0780972502cb7b6e85dad7bd298d8707a0b7d26962a5dd446deae8b` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте `TASK_SHA` из NEXT_STEP и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `sources.sha256`, собранный Linux-архив и его контрольную сумму на отдельном диске только для чтения. Гостю нужен Python 3 с pytest и PyQt6, а для X11 — зависимости из принятого прогона 23:48 UTC.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=47f732c6562f38aca123f61c0ade4152fae52e0d
parent=003fae8db2cbe7265ab993528025012720f6e852
report=ff70527c6d27a69520cb92fe8510918019766c8e
accepted=405825e583faf9abb9f172b9ed2b89cfdc725344
archive_base=9d6a1d29e6e2d93901bf8c71b58be108c2368bb4
ref=refs/heads/codex/gui-search-shortcut-release-20261218
card=docs/handoff/P1-GUI-SEARCH-SHORTCUT-RELEASE-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-gui-search-shortcut-release.bundle
pin=$(mktemp -d /var/tmp/xgw-gui-search-shortcut-release.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$accepted" "$archive_base"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' ae86b4bd4de557a73df05de0137c125d1abdb49c64f374accb562c2094b507fc "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s\n' docs/helpers/release_archive_gui.py tests/test_release_archive_gui.py |
    diff - "$pin/changed-files.txt"
printf '%s  %s\n' d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a "$pin/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$accepted" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
printf '%s\n' vpn_ui/xgw/sidebar.py vpn_ui/xgw/window.py |
    diff - <(git diff --name-only "$archive_base" "$code" -- README.md pyproject.toml \
        config.example.toml src packaging vpn_ui third_party)
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' e53d2ad034fc62b632389c18e503bfc3aeccc35e147a52b9d3a3df38031f440b candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' af5a994a757c7fc0dd09efafb827aefb2b9841b3cef6f48c466e47a0feda2e64 vpn_ui/xgw/sidebar.py \
    85a095e0c0780972502cb7b6e85dad7bd298d8707a0b7d26962a5dd446deae8b vpn_ui/xgw/window.py >"$pin/gui-modules.sha256"
(cd "$pin/candidate" && sha256sum --strict -c -- "$pin/gui-modules.sha256")
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin/accepted-image.sha256"
sha256sum --strict -c -- "$pin/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin/noble-gui-search-shortcut-release.qcow2"
~~~

## B. Две нативные сборки

Соберите архивы из двух чистых каталогов под разными `umask`. Укажите абсолютный `XGW_ACCEPTED_ARCHIVE` для сохранённого архива из предыдущей приёмки. При совпадении двух новых архивов и успешном сравнении состава передайте первую копию гостю. Значение `RELEASE_SHA256` из лога используйте в госте. [Требования Linux-сборки](https://github.com/1521572-lang/xgw/blob/47f732c6562f38aca123f61c0ade4152fae52e0d/packaging/README.md).

~~~bash
(
    set -euo pipefail
    . /etc/os-release
    [[ "$EUID" != 0 && "$(uname -m)" = x86_64 && "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
    command -v cc make pkg-config
    pkg-config --modversion lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib
    (cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
    previous=${XGW_ACCEPTED_ARCHIVE:?Укажите сохранённый предыдущий Linux-архив}
    [[ "$previous" = /* && -f "$previous" ]]
    printf '%s  %s\n' 46a74837b79588dbfa90f327b0b689a460b0ea8175cb6966f54d0ef9a5c83781 "$previous" | sha256sum --strict -c -
    for pass in a b; do
        mkdir -p -- "$pin/$pass/source" "$pin/$pass/tmp"
        tar -xf "$pin/input/candidate.tar" -C "$pin/$pass/source"
        (
            cd "$pin/$pass/source"
            if [[ "$pass" == a ]]; then umask 077; else umask 022; fi
            TMPDIR="$pin/$pass/tmp" timeout -k 10s 10m /usr/bin/python3 -I -B \
                packaging/build_release.py --output "$pin/$pass/dist"
        ) 2>&1 | tee "$pin/BUILD-$pass.log"
        (
            cd "$pin/$pass/dist"
            archives=(*-zapret2.tar.gz)
            [[ "${#archives[@]}" -eq 1 && -f "${archives[0]}" ]]
            sha256sum --strict -c -- "${archives[0]}.sha256"
            printf '%s\n' "${archives[0]}" >"$pin/ARCHIVE-$pass"
        )
    done
    archive=$(cat "$pin/ARCHIVE-a")
    test "$archive" = "$(cat "$pin/ARCHIVE-b")"
    cmp -- "$pin/a/dist/$archive" "$pin/b/dist/$archive"
    sha256sum -- "$pin/a/dist/$archive" "$pin/b/dist/$archive"
    mkdir -- "$pin/gui-modules"
    tar -xzf "$pin/a/dist/$archive" -C "$pin/gui-modules" --strip-components=1 \
        xgw/vpn_ui/xgw/sidebar.py xgw/vpn_ui/xgw/window.py
    (cd "$pin/gui-modules" && sha256sum --strict -c -- "$pin/gui-modules.sha256")
    for module in vpn_ui/xgw/sidebar.py vpn_ui/xgw/window.py; do
        cmp -- "$pin/candidate/$module" "$pin/gui-modules/$module"
    done
    /usr/bin/python3 -I -B - "$previous" "$pin/a/dist/$archive" <<'PY'
import hashlib
import sys
import tarfile


def snapshot(path):
    records = {}
    with tarfile.open(path, "r:gz") as payload:
        for member in payload:
            assert member.name not in records, member.name
            data = payload.extractfile(member) if member.isfile() else None
            if data is not None:
                with data:
                    digest = hashlib.file_digest(data, "sha256").hexdigest()
            else:
                digest = None
            records[member.name] = (member.type, member.mode, member.uid, member.gid,
                                    member.mtime, member.linkname, digest)
    return records


old, new = map(snapshot, sys.argv[1:])
assert old.keys() == new.keys(), sorted(old.keys() ^ new.keys())
changed = sorted(name for name in old if old[name] != new[name])
assert changed == ["xgw/vpn_ui/xgw/sidebar.py", "xgw/vpn_ui/xgw/window.py"], changed
assert all(old[name][:-1] == new[name][:-1] for name in changed)
print("ARCHIVE_DELTA=PASS FILES=" + ",".join(changed))
PY
    install -m 0400 -- "$pin/a/dist/$archive" "$pin/input/$archive"
    install -m 0400 -- "$pin/a/dist/$archive.sha256" "$pin/input/archive.sha256"
    (cd "$pin/input" && sha256sum --strict -c -- archive.sha256)
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS RELEASE_GUI_MODULES=PASS\nRELEASE_SHA256=%s\n' \
        "$(sha256sum -- "$pin/input/$archive" | cut -d' ' -f1)"
)
~~~

## C. Контракты и Qt из временной установки

Установите зависимости Qt только внутри одноразовой копии образа, если их ещё нет. Измерительный гость запускается с `-nic none`. Подключите диск исходников и архива с `readonly=on`, смонтируйте с `ro`. Задайте абсолютные `TEST_PY`, `XGW_INPUT_DIR` и полученный из лога `XGW_RELEASE_SHA256`.

~~~bash
set -euo pipefail
umask 077
inputs=${XGW_INPUT_DIR:?Укажите диск с входами}
release_sha=${XGW_RELEASE_SHA256:?Укажите SHA-256 двух совпавших сборок}
[[ "$EUID" != 0 && "$inputs" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
read -r digest archive <"$inputs/archive.sha256"
[[ "$digest" = "$release_sha" && "$digest" =~ ^[0-9a-f]{64}$ ]]
[[ "$archive" = *-zapret2.tar.gz && "$archive" != */* ]]
work=$(mktemp -d /var/tmp/xgw-gui-search-shortcut-release.XXXXXXXX)
tar -xf "$inputs/candidate.tar" -C "$work"
cd "$work"
bash docs/helpers/noble_vm_baseline.sh
target_rc=0
regression_rc=0
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export PYTHONPATH=.:src:tests
timeout -k 5s 5m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_release_archive_gui.py 2>&1 | tee "$work/TARGET.log" || target_rc=$?
timeout -k 5s 5m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/REGRESSION.xml" tests/test_gui_dashboard_prefix.py tests/test_noble_vm_shutdown.py \
    2>&1 | tee "$work/REGRESSION.log" || regression_rc=$?
build_contract_rc=0
timeout -k 5s 6m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/BUILD-CONTRACT.xml" tests/test_build_release.py \
    2>&1 | tee "$work/BUILD-CONTRACT.log" || build_contract_rc=$?
packed_rc=0
timeout -k 5s 65m "$TEST_PY" -B -P -m docs.helpers.release_archive_gui \
    --archive "$inputs/$archive" --sha256 "$release_sha" --output "$work/packed" \
    --server-action-focus --asset-handover --compact-server-focus --recent-map-markers --source-refresh --country-refresh --country-search --location-scroll --search-shortcut \
    2>&1 | tee "$work/PACKED-GUI.log" || packed_rc=$?
printf 'TARGET RC=%s\nREGRESSION RC=%s\nBUILD_CONTRACT RC=%s\nPACKED_GUI RC=%s\n' \
    "$target_rc" "$regression_rc" "$build_contract_rc" "$packed_rc"
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
[[ "$target_rc" -eq 0 && "$regression_rc" -eq 0 && "$build_contract_rc" -eq 0 && "$packed_rc" -eq 0 ]]
~~~

Ожидаются TARGET 43/43, REGRESSION 16/16 и BUILD_CONTRACT 33/33. Проверьте `PACKED_WINDOW_BYTES=MATCH`, `PACKED_LAUNCHER_BYTES=MATCH`, `PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH` и `IMPORTS=INSTALLED_PREFIX`. Ожидаемые группы — `PACKED_DEGRADED` 4/4, `PACKED_MOUSE_HANDOFF` 3/3, `PACKED_SERVER_FOCUS` и `PACKED_SERVER_FOCUS_X11` по 5/5, `PACKED_ASSET_HANDOVER` и `PACKED_ASSET_HANDOVER_X11` по 4/4, `PACKED_COMPACT_FOCUS` и `PACKED_COMPACT_FOCUS_X11` по 6/6, `PACKED_RECENT_MAP` и `PACKED_RECENT_MAP_X11` по 4/4, `PACKED_SOURCE_REFRESH`, `PACKED_SOURCE_REFRESH_X11`, `PACKED_SOURCE_STRUCTURE`, `PACKED_SOURCE_STRUCTURE_X11`, `PACKED_COUNTRY_HEADING`, `PACKED_COUNTRY_HEADING_X11`, `PACKED_COUNTRY_EXPANSION`, `PACKED_COUNTRY_EXPANSION_X11`, `PACKED_COUNTRY_SEARCH`, `PACKED_COUNTRY_SEARCH_X11`, `PACKED_COUNTRY_SEARCH_DEFAULTS` и `PACKED_COUNTRY_SEARCH_DEFAULTS_X11` по 2/2, `PACKED_LOCATION_SCROLL` и `PACKED_LOCATION_SCROLL_X11` по 3/3, `PACKED_LOCATION_SCROLL_FALLBACK` и `PACKED_LOCATION_SCROLL_FALLBACK_X11` по 2/2, `PACKED_SEARCH_SHORTCUT` и `PACKED_SEARCH_SHORTCUT_X11` по 3/3. Всего 85 проверок из временной установки. В группах поиска подтвердите выделение текущего запроса по Ctrl+F, замену новым вводом и обновление списка стран. Сверьте число проверок по отдельным JUnit для offscreen и X11. Подтвердите ноль действий на шлюзе через проверку фикстуры. Код 77 означает, что группа заблокирована отсутствием инструментов X11. Сохраните все JUnit, логи и обе копии Linux-архива для следующей системной приёмки.

## D. Выключение VM и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU до 480 секунд. На хосте задайте фактические `QEMU_RC` и абсолютный `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/noble-gui-search-shortcut-release.qcow2" \
    2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json"
sha256sum --strict -c -- "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256 archive.sha256)
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-search-shortcut-release.md` для любого исхода. Приведите SHA ТЗ, предыдущего отчёта, кандидата, родителя и бандла, SHA-256 обеих сборок и их размер, результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `RELEASE_GUI_MODULES`, `ARCHIVE_DELTA`, `BUILD_CONTRACT`, всех групп Qt, `SHUTDOWN` и `APPLY=SKIPPED`. Для первой незавершённой фазы укажите причину. Если изменились дополнительные члены архива, приложите их имена и различия версий инструментов сборки. Проверяйте состав до передачи новой сборки гостю.
