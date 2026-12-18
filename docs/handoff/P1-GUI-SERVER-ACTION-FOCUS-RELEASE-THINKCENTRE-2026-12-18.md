# ThinkCentre · P1 · Linux-архив с исправлением фокуса действий Qt

Соберите два Linux-архива из закреплённого кандидата и сравните их побайтно. От предыдущего принятого архива в поставке изменился только `vpn_ui/xgw/sidebar.py`. Проверьте его байты и пять уже принятых сценариев фокуса из временной установки на `offscreen` и X11. Повторите прежние проверки подсказки, предупреждения и отсутствия действий на шлюзе. Для рабочего шлюза `APPLY=SKIPPED`.

[Приёмка Qt](https://github.com/1521572-lang/xgw/blob/c83806a5b879958c5ea65b4ffa7cac3ffeb1f542/docs/reports/2026-12-18T0708Z_p2-gui-server-action-focus.md) · [Предыдущая приёмка архива](https://github.com/1521572-lang/xgw/blob/ef247b91f38cd3edab4fdc6aa31e10d6634d6142/docs/reports/2026-12-18T0259Z_p1-panel-device-focus-release.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-server-action-focus-release-2026-12-18-c13d02f7` |
| Предыдущий отчёт очереди | `c83806a5b879958c5ea65b4ffa7cac3ffeb1f542` |
| Принятый код Qt | `4638226c66662869981b149180d3e2a31b2906aa` |
| Предыдущий Linux-архив | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат | `c13d02f775c74a4e870a95626b671490941b4ed3` |
| Родитель и предок бандла | `244538f7da1b75aadd8d95d539b5093f061fdb2f` |
| Ветка бандла | `refs/heads/codex/gui-server-action-focus-release-20261218` |
| SHA-256 бандла | `27838e5863f062228adaaf1751f14f8baa5fb44d775c2652e36dfd8279cc88a9` |
| SHA-256 candidate.tar | `891378f1e3416cc80e8c14553bfa1dab4f2ccc3e88b123c60d1ed50e68d2f625` |
| SHA-256 списка изменённых путей | `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` |
| SHA-256 sidebar.py | `146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

На хосте задайте `TASK_SHA` из NEXT_STEP и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `sources.sha256`, собранный Linux-архив и его контрольную сумму на отдельном диске только для чтения. Гостю нужен Python 3 с pytest и PyQt6, а для X11 — зависимости из принятого прогона 07:08 UTC.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=c13d02f775c74a4e870a95626b671490941b4ed3
parent=244538f7da1b75aadd8d95d539b5093f061fdb2f
report=c83806a5b879958c5ea65b4ffa7cac3ffeb1f542
accepted=4638226c66662869981b149180d3e2a31b2906aa
archive_base=210c3f9b412e010679c6c2347397439449957ee6
ref=refs/heads/codex/gui-server-action-focus-release-20261218
card=docs/handoff/P1-GUI-SERVER-ACTION-FOCUS-RELEASE-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-gui-server-action-focus-release.bundle
pin=$(mktemp -d /var/tmp/xgw-gui-server-action-focus-release.XXXXXXXX)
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
printf '%s  %s\n' 27838e5863f062228adaaf1751f14f8baa5fb44d775c2652e36dfd8279cc88a9 "$pin/code.bundle" | sha256sum --strict -c -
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
    config.example.toml src packaging vpn_ui third_party)" = vpn_ui/xgw/sidebar.py
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 891378f1e3416cc80e8c14553bfa1dab4f2ccc3e88b123c60d1ed50e68d2f625 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' 146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2 "$pin/candidate/vpn_ui/xgw/sidebar.py" | sha256sum --strict -c -
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin/accepted-image.sha256"
sha256sum --strict -c -- "$pin/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin/noble-gui-focus-release.qcow2"
~~~

## B. Две нативные сборки

Соберите архивы из двух чистых каталогов под разными `umask`. При совпадении архивов передайте первую копию гостю. Значение `RELEASE_SHA256` из лога используйте в госте. [Требования Linux-сборки](https://github.com/1521572-lang/xgw/blob/c13d02f775c74a4e870a95626b671490941b4ed3/packaging/README.md).

~~~bash
(
    set -euo pipefail
    . /etc/os-release
    [[ "$EUID" != 0 && "$(uname -m)" = x86_64 && "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
    command -v cc make pkg-config
    pkg-config --modversion lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib
    (cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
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
    tar -xOf "$pin/a/dist/$archive" xgw/vpn_ui/xgw/sidebar.py >"$pin/sidebar.py"
    cmp -- "$pin/candidate/vpn_ui/xgw/sidebar.py" "$pin/sidebar.py"
    printf '%s  %s\n' 146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2 "$pin/sidebar.py" | sha256sum --strict -c -
    install -m 0400 -- "$pin/a/dist/$archive" "$pin/input/$archive"
    install -m 0400 -- "$pin/a/dist/$archive.sha256" "$pin/input/archive.sha256"
    (cd "$pin/input" && sha256sum --strict -c -- archive.sha256)
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS RELEASE_SIDEBAR=PASS\nRELEASE_SHA256=%s\n' \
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
work=$(mktemp -d /var/tmp/xgw-gui-server-action-focus-release.XXXXXXXX)
tar -xf "$inputs/candidate.tar" -C "$work"
cd "$work"
bash docs/helpers/noble_vm_baseline.sh
target_rc=0
regression_rc=0
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export PYTHONPATH=.:src:tests
timeout -k 5s 90s "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    tests/test_release_archive_gui.py 2>&1 | tee "$work/TARGET.log" || target_rc=$?
timeout -k 5s 90s "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    tests/test_gui_dashboard_prefix.py tests/test_noble_vm_shutdown.py \
    2>&1 | tee "$work/REGRESSION.log" || regression_rc=$?
packed_rc=0
timeout -k 5s 9m "$TEST_PY" -B -P -m docs.helpers.release_archive_gui \
    --archive "$inputs/$archive" --sha256 "$release_sha" --output "$work/packed" \
    --server-action-focus 2>&1 | tee "$work/PACKED-GUI.log" || packed_rc=$?
printf 'TARGET RC=%s\nREGRESSION RC=%s\nPACKED_GUI RC=%s\n' "$target_rc" "$regression_rc" "$packed_rc"
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
[[ "$target_rc" -eq 0 && "$regression_rc" -eq 0 && "$packed_rc" -eq 0 ]]
~~~

Ожидаются TARGET 4/4 и REGRESSION 16/16. Во временной установке проверьте `PACKED_SIDEBAR_BYTES=MATCH`, `IMPORTS=INSTALLED_PREFIX` и четыре группы: `PACKED_DEGRADED` 4/4, `PACKED_MOUSE_HANDOFF` 3/3, `PACKED_SERVER_FOCUS` 5/5, `PACKED_SERVER_FOCUS_X11` 5/5. Сохраните все JUnit и логи. Код 77 означает, что группа заблокирована отсутствием инструментов X11.

## D. Выключение VM и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU до 480 секунд. На хосте задайте фактические `QEMU_RC` и абсолютный `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/noble-gui-focus-release.qcow2" \
    2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json"
sha256sum --strict -c -- "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256 archive.sha256)
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-server-action-focus-release.md` для любого исхода. Приведите SHA ТЗ, предыдущего отчёта, кандидата, родителя и бандла, SHA-256 обеих сборок и их размер, результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `RELEASE_SIDEBAR`, всех групп Qt, `SHUTDOWN` и `APPLY=SKIPPED`. Для первой незавершённой фазы укажите причину.
