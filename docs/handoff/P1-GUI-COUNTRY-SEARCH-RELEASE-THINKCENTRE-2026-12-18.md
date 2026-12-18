# ThinkCentre · P1 · Linux-архив с восстановлением раскрытых стран Qt после очистки поиска

Соберите два Linux-архива из закреплённого кандидата и сравните их побайтно. Проверьте отличие `vpn_ui/xgw/locations.py` от принятого архива. Из временной установки повторите два последовательных запроса поиска и восстановление раскрытых групп после очистки, смену активного сервера и переход между источниками в offscreen и X11, а также прежние проверки Qt. Для рабочего шлюза `APPLY=SKIPPED`.

[Приёмка Qt](https://github.com/1521572-lang/xgw/blob/b147666e71b9376a6285c64b2bbc6202e1dbb21d/docs/reports/2026-12-18T1759Z_p2-gui-country-search.md) · [Предыдущая приёмка архива](https://github.com/1521572-lang/xgw/blob/4f8b294a90ffa0f40f804891a93b91448013e5f3/docs/reports/2026-12-18T1701Z_p1-gui-country-refresh-release.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-country-search-release-2026-12-18-b485e4b9` |
| Предыдущий отчёт очереди | `b147666e71b9376a6285c64b2bbc6202e1dbb21d` |
| Принятый код Qt | `f2d78ca50ea81c83757fffd39347adda9bac0509` |
| Предыдущий Linux-архив, ревизия | `ca34777494e0512f80f4ceb68807dfb0dc743e16` |
| SHA-256 предыдущего Linux-архива | `599868dc12cac01889a705fda6d44b7361f03f7c7b06cd94e79a69d0bf7c991a` |
| Кандидат | `b485e4b9d456623f23d92cd9f4e4ae63ec860cc4` |
| Родитель и предок бандла | `8073b0f6c1d4cae5d39d6a76d2c776abc4282c93` |
| Ветка бандла | `refs/heads/codex/gui-country-search-release-20261218` |
| SHA-256 бандла | `b2cd1235e426093bfcefb4a6d6d0b10001c2668bd891d3aea0fcab08479725eb` |
| SHA-256 candidate.tar | `518f77b1228e1e5a68bf1556850e132ea7b79547bfc045095444b8b8ca5105d9` |
| SHA-256 списка изменённых путей | `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` |
| SHA-256 vpn_ui/xgw/locations.py | `14e442db08580097d13cdbc04577fbdbac01c7a7057d306d7e77edc98cf02dd1` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте `TASK_SHA` из NEXT_STEP и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `sources.sha256`, собранный Linux-архив и его контрольную сумму на отдельном диске только для чтения. Гостю нужен Python 3 с pytest и PyQt6, а для X11 — зависимости из принятого прогона 17:59 UTC.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=b485e4b9d456623f23d92cd9f4e4ae63ec860cc4
parent=8073b0f6c1d4cae5d39d6a76d2c776abc4282c93
report=b147666e71b9376a6285c64b2bbc6202e1dbb21d
accepted=f2d78ca50ea81c83757fffd39347adda9bac0509
archive_base=ca34777494e0512f80f4ceb68807dfb0dc743e16
ref=refs/heads/codex/gui-country-search-release-20261218
card=docs/handoff/P1-GUI-COUNTRY-SEARCH-RELEASE-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-gui-country-search-release.bundle
pin=$(mktemp -d /var/tmp/xgw-gui-country-search-release.XXXXXXXX)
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
printf '%s  %s\n' b2cd1235e426093bfcefb4a6d6d0b10001c2668bd891d3aea0fcab08479725eb "$pin/code.bundle" | sha256sum --strict -c -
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
test "$(git diff --name-only "$archive_base" "$code" -- README.md pyproject.toml \
    config.example.toml src packaging vpn_ui third_party)" = vpn_ui/xgw/locations.py
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 518f77b1228e1e5a68bf1556850e132ea7b79547bfc045095444b8b8ca5105d9 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' 14e442db08580097d13cdbc04577fbdbac01c7a7057d306d7e77edc98cf02dd1 "$pin/candidate/vpn_ui/xgw/locations.py" | sha256sum --strict -c -
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin/accepted-image.sha256"
sha256sum --strict -c -- "$pin/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin/noble-gui-country-search-release.qcow2"
~~~

## B. Две нативные сборки

Соберите архивы из двух чистых каталогов под разными `umask`. Укажите абсолютный `XGW_ACCEPTED_ARCHIVE` для сохранённого архива из предыдущей приёмки. При совпадении двух новых архивов и успешном сравнении состава передайте первую копию гостю. Значение `RELEASE_SHA256` из лога используйте в госте. [Требования Linux-сборки](https://github.com/1521572-lang/xgw/blob/b485e4b9d456623f23d92cd9f4e4ae63ec860cc4/packaging/README.md).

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
    printf '%s  %s\n' 599868dc12cac01889a705fda6d44b7361f03f7c7b06cd94e79a69d0bf7c991a "$previous" | sha256sum --strict -c -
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
    tar -xOf "$pin/a/dist/$archive" xgw/vpn_ui/xgw/locations.py >"$pin/locations.py"
    cmp -- "$pin/candidate/vpn_ui/xgw/locations.py" "$pin/locations.py"
    printf '%s  %s\n' 14e442db08580097d13cdbc04577fbdbac01c7a7057d306d7e77edc98cf02dd1 "$pin/locations.py" | sha256sum --strict -c -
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
assert changed == ["xgw/vpn_ui/xgw/locations.py"], changed
assert old[changed[0]][:-1] == new[changed[0]][:-1]
print("ARCHIVE_DELTA=PASS FILE=xgw/vpn_ui/xgw/locations.py")
PY
    install -m 0400 -- "$pin/a/dist/$archive" "$pin/input/$archive"
    install -m 0400 -- "$pin/a/dist/$archive.sha256" "$pin/input/archive.sha256"
    (cd "$pin/input" && sha256sum --strict -c -- archive.sha256)
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS RELEASE_LOCATIONS=PASS\nRELEASE_SHA256=%s\n' \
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
work=$(mktemp -d /var/tmp/xgw-gui-country-search-release.XXXXXXXX)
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
timeout -k 5s 55m "$TEST_PY" -B -P -m docs.helpers.release_archive_gui \
    --archive "$inputs/$archive" --sha256 "$release_sha" --output "$work/packed" \
    --server-action-focus --asset-handover --compact-server-focus --recent-map-markers --source-refresh --country-refresh --country-search \
    2>&1 | tee "$work/PACKED-GUI.log" || packed_rc=$?
printf 'TARGET RC=%s\nREGRESSION RC=%s\nBUILD_CONTRACT RC=%s\nPACKED_GUI RC=%s\n' \
    "$target_rc" "$regression_rc" "$build_contract_rc" "$packed_rc"
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
[[ "$target_rc" -eq 0 && "$regression_rc" -eq 0 && "$build_contract_rc" -eq 0 && "$packed_rc" -eq 0 ]]
~~~

Ожидаются TARGET 33/33, REGRESSION 16/16 и BUILD_CONTRACT 33/33. Проверьте `PACKED_WINDOW_BYTES=MATCH`, `PACKED_LAUNCHER_BYTES=MATCH`, `PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH` и `IMPORTS=INSTALLED_PREFIX`. Ожидаемые группы — `PACKED_DEGRADED` 4/4, `PACKED_MOUSE_HANDOFF` 3/3, `PACKED_SERVER_FOCUS` и `PACKED_SERVER_FOCUS_X11` по 5/5, `PACKED_ASSET_HANDOVER` и `PACKED_ASSET_HANDOVER_X11` по 4/4, `PACKED_COMPACT_FOCUS` и `PACKED_COMPACT_FOCUS_X11` по 6/6, `PACKED_RECENT_MAP` и `PACKED_RECENT_MAP_X11` по 4/4, `PACKED_SOURCE_REFRESH`, `PACKED_SOURCE_REFRESH_X11`, `PACKED_SOURCE_STRUCTURE`, `PACKED_SOURCE_STRUCTURE_X11`, `PACKED_COUNTRY_HEADING`, `PACKED_COUNTRY_HEADING_X11`, `PACKED_COUNTRY_EXPANSION`, `PACKED_COUNTRY_EXPANSION_X11`, `PACKED_COUNTRY_SEARCH`, `PACKED_COUNTRY_SEARCH_X11`, `PACKED_COUNTRY_SEARCH_DEFAULTS` и `PACKED_COUNTRY_SEARCH_DEFAULTS_X11` по 2/2. Всего 69 проверок из временной установки. В четырёх группах поиска сверяйте раскрытые страны после очистки двух последовательных запросов, при смене активного сервера, при начальном поиске и при переходе между источниками. Сверьте число проверок по отдельным JUnit для offscreen и X11. Подтвердите ноль действий на шлюзе через проверку фикстуры. Код 77 означает, что группа заблокирована отсутствием инструментов X11. Сохраните все JUnit, логи и обе копии Linux-архива для следующей системной приёмки.

## D. Выключение VM и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU до 480 секунд. На хосте задайте фактические `QEMU_RC` и абсолютный `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/noble-gui-country-search-release.qcow2" \
    2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json"
sha256sum --strict -c -- "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256 archive.sha256)
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-country-search-release.md` для любого исхода. Приведите SHA ТЗ, предыдущего отчёта, кандидата, родителя и бандла, SHA-256 обеих сборок и их размер, результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `RELEASE_LOCATIONS`, `ARCHIVE_DELTA`, `BUILD_CONTRACT`, всех групп Qt, `SHUTDOWN` и `APPLY=SKIPPED`. Для первой незавершённой фазы укажите причину. Если изменились дополнительные члены архива, приложите их имена и различия версий инструментов сборки. Проверяйте состав до передачи новой сборки гостю.
