# ThinkCentre · P1 · Linux-архив с единым снимком SQLite для панели

Flash, по [отчёту о проверке панели](https://github.com/1521572-lang/xgw/blob/0bf9e7be5b470ce5f0cf501d8bae0ec7327dcc84/docs/reports/2026-12-21T0905Z_p2-panel-state-single-snapshot.md) кандидат `75e1cafc` прошёл 40 целевых проверок, 410 регрессий и все 2 048 запросов в синтетической нагрузке. Этот результат принят. В новой ревизии добавлены только помощник проверки архива и его тесты. Подтвердите воспроизводимость двух сборок, точные отличия от [принятого архива YouTube с VPN и FreePool](https://github.com/1521572-lang/xgw/blob/3836f8903b8ca4da3cfe6215b46a39488f50fc0c/docs/reports/2026-12-20T2305Z_p1-youtube-selective-release.md) и от [v0.2.0](https://github.com/1521572-lang/xgw/releases/tag/v0.2.0). Проверьте согласованность SQLite через HTTP на установленной во временный каталог копии из архива, веб-ресурсы и Qt. Нагрузочный замер из исходников повторять не требуется.

Используйте обычную учётную запись для тестового клона, сборки, работы с сохранёнными архивами, Node и QEMU со штатным приоритетом. Не применять sudo на хосте. Не обращаться к рабочей установке, службам, панели, БД, журналам и резервной копии отката. Не снимать копии с рабочего шлюза и не менять настройки. Изолированная VM без сети, только локальные фикстуры. В госте без установки в системные каталоги. Никаких внешних запросов панели, обработки реального трафика, применения настроек на шлюзе, слияния, тега или выпуска. Не заменять прежние архивы. Нарушение границы исключает приёмку.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-snapshot-archive-2026-12-21-a25e235f` |
| Отчёт и ТЗ единого снимка | `0bf9e7be5b470ce5f0cf501d8bae0ec7327dcc84` и `287d69da01f5ead785e78e77f3c0bc05c09d073d` |
| Кандидат проверки | `a25e235f6ffe66ff9d935928684194a5c3382c75` |
| Принятый код панели, родитель и предок бандла | `75e1cafc06902033b6fc6adad28c3c82676d4881` |
| Ref бандла | `refs/heads/codex/panel-snapshot-archive-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p1-panel-snapshot-archive.bundle` |
| SHA-256 бандла | `73a927e54076358bae5ae1a2f6f91e0cee9c7b0f2fc3063a5a13fe5c4318648d` |
| SHA-256 candidate.tar | `06f72060c07b2f1d0d14b5fdf1cf1fff3b96ce2c18d001d9b68b2288b7ecb974` |
| Архив YouTube с VPN и FreePool, 2 212 673 байта | `6911124241835b31c2b8ce22f156f4b217a1a977`, SHA-256 `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |
| Отчёт и ТЗ архива сравнения | `3836f8903b8ca4da3cfe6215b46a39488f50fc0c` и `3062146cd63728c76048b033e848106c7cd2a912` |
| Архив v0.2.0, 2 210 773 байта | `30bff0adb238e87b833bdc267fc7cb5741235d5e`, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| GCC и glibc | `13.3.0-6ubuntu2~24.04.2` и `2.39-0ubuntu8.13` |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |
| SHA-256 кеша Qt | 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb |
| SHA-256 инвентаря Qt | cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 |
| SHA-256 записи кеша | dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 |
| Помощник завершения VM | 5644b5528aecd11b822af64de93e36363aadd1c9 |

## A. Закрепление исходников

На хосте задайте `TASK_SHA` из NEXT_STEP и абсолютные `XGW_QT_CACHE_DIR`, `XGW_NOBLE_IMAGE`. Используйте принятый кеш Qt. Передайте `candidate.tar`, `sources.sha256`, `unit-qt-environment.txt`, собранный Linux-архив и его контрольную сумму на отдельном диске только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
cache_dir=${XGW_QT_CACHE_DIR:?Укажите принятый кеш Qt}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$cache_dir" = /* && -d "$cache_dir" ]]
code=a25e235f6ffe66ff9d935928684194a5c3382c75
parent=75e1cafc06902033b6fc6adad28c3c82676d4881
report=0bf9e7be5b470ce5f0cf501d8bae0ec7327dcc84
snapshot_task=287d69da01f5ead785e78e77f3c0bc05c09d073d
accepted=6911124241835b31c2b8ce22f156f4b217a1a977
release=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/panel-snapshot-archive-20261221
card=docs/handoff/P1-PANEL-SNAPSHOT-ARCHIVE-THINKCENTRE-2026-12-21.md
artifact=docs/handoff/artifacts/xgw-p1-panel-snapshot-archive.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-snapshot-archive.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$release"
git merge-base --is-ancestor "$snapshot_task" "$report"
git merge-base --is-ancestor "$report" "$task"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T0905Z_p2-panel-state-single-snapshot.md)" = "$report"
git merge-base --is-ancestor "$accepted" "$parent"
git merge-base --is-ancestor 3062146cd63728c76048b033e848106c7cd2a912 3836f8903b8ca4da3cfe6215b46a39488f50fc0c
git merge-base --is-ancestor 3836f8903b8ca4da3cfe6215b46a39488f50fc0c "$task"
git show "$snapshot_task:docs/handoff/artifacts/xgw-p2-panel-state-single-snapshot.bundle" | sha256sum | grep -Fx 'a7ebd3179f67974317a269f6aace3a8222c907ff17ad049d08337e8e35e4b74f  -'
git show "$report:docs/reports/2026-12-21T0905Z_p2-panel-state-single-snapshot.md" | sha256sum | grep -Fx 'd6e774f4af8cce19fdf426e1b3dc8c9dedcfc91c3479d0d1f86c612d8f5bc0e5  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/main \
    refs/heads/integration/proton-ui-20261211 | tee "$pin/target-heads.txt"
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' 73a927e54076358bae5ae1a2f6f91e0cee9c7b0f2fc3063a5a13fe5c4318648d "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s\n' docs/helpers/release_archive_panel.py tests/test_release_archive_panel.py |
    diff - "$pin/changed-files.txt"
printf '%s  %s\n' 233da86851ea10fb693dde1c3af75d59023b255bdbd713218fbb66eb48909da1 "$pin/changed-files.txt" | sha256sum --strict -c -
cat >"$pin/modules.sha256" <<'FILES'
9badc0afee73c19f422778bca04420d4129de110a79643aa41f6779254fc527c  src/xgw/gui/operations.py
7f0725b64886c9645e62e6d554421388383003df479cbb6014837e9eb3c8059a  src/xgw/gui/zapret2.py
434f929fcc75c0df4fb1f80cd973fd8eb12e1b00e476011fd84df156c4fcaecd  src/xgw/ui/zapret2.css
4dcffe324eb453a4865927b1158fe3711195332c9e9b2a83b84e42049b4c0400  src/xgw/ui/zapret2.html
47d460d53a7b624aae40ddca3a101ff2400d6495454a3ebf03914b2f717473da  src/xgw/ui/zapret2.js
4132631a140733eedf92f3ce91bd06333926f7b102f4a57793cf4ec672f7a005  src/xgw/watch/panel.py
505b405823e8bfd0296c168621c808d8697b163ada3ef7344c21f0215d818419  src/xgw/watch/panel_netcheck.py
0bb8af6092d86d0507b938fc91d89567cef8a78b06def0f457b6847e4e3b0271  src/xgw/watch/zapret2_control.py
78656f88bad4aa067b19a7f484bafb0898461c7e30ecda672500401538fa6ffc  src/xgw/watch/zapret2_management.py
21c6f3f9849363cd0d6bfbb5d0c42f5b942077d509024a50fcac98d13aa7f818  vpn_ui/xgw/catalog.py
09eab1c29cb64512dec4b1da98f006f9d37f6fb055a8f8e41da12fbd416c3cec  vpn_ui/xgw/sidebar.py
FILES
cut -c67- "$pin/modules.sha256" >"$pin/names"
paths=(README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
git diff --name-only "$release" "$code" -- "${paths[@]}" | diff - "$pin/names"
git diff --name-only "$accepted" "$code" -- "${paths[@]}" | diff - <(sed -n '6,7p' "$pin/names")
git diff --exit-code "$parent" "$code" -- "${paths[@]}"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 06f72060c07b2f1d0d14b5fdf1cf1fff3b96ce2c18d001d9b68b2288b7ecb974 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
(cd "$pin/candidate" && sha256sum --strict -c -- "$pin/modules.sha256")
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb "$cache_dir/unit-qt-base.qcow2" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$cache_dir/unit-qt-environment.txt" \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 "$cache_dir/unit-qt-base.json" >"$pin/cache.sha256"
[[ "${XGW_NOBLE_IMAGE:?}" = /* ]]
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >>"$pin/cache.sha256"
sha256sum --strict -c -- "$pin/cache.sha256"
install -m 0400 -- "$cache_dir/unit-qt-environment.txt" "$pin/input/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(
    cd "$pin/candidate"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
        --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 \
        --work "$pin/trial" | tee "$pin/TRIAL.json"
)
printf 'PIN=PASS\n'
~~~

## B. Две нативные сборки и проверка веб-ресурсов

Запишите фактические головы обеих веток, ожидается `30bff0ad`. При расхождении отметьте `TARGET_HEADS=CHANGED`, для проверки используйте закреплённые SHA. При нарушении PIN остановитесь до исполнения кода. Задайте абсолютные `XGW_COMBINED_ARCHIVE` и `XGW_RELEASE_ARCHIVE` для двух сохранённых эталонов. У всех трёх версий одинаковое имя файла, поэтому используйте разные каталоги. Проверяйте версии до сборки. Изменять пакеты на хосте нельзя. В случае расхождения среды укажите фактические версии и доступность подходящей среды.

~~~bash
(
    set -euo pipefail
    . /etc/os-release
    [[ "$EUID" != 0 && "$(uname -m)" = x86_64 && "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
    command -v cc make pkg-config
    pkg-config --modversion lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib
    gcc_version='13.3.0-6ubuntu2~24.04.2'
    [[ "$(cc --version)" = *"Ubuntu $gcc_version)"* ]]
    test "$(dpkg-query -W -f='${Version}' gcc-13)" = "$gcc_version"
    for package in libc6 libc6-dev libc-bin; do
        test "$(dpkg-query -W -f='${Version}' "$package")" = '2.39-0ubuntu8.13'
    done
    printf 'TOOLCHAIN=PASS\n'
    (cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
    previous=${XGW_COMBINED_ARCHIVE:?Укажите архив 12868960}
    public=${XGW_RELEASE_ARCHIVE:?Укажите опубликованный архив v0.2.0}
    [[ "$previous" = /* && "$public" = /* && -f "$previous" && -f "$public" ]]
    printf '%s  %s\n' 128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452 "$previous" \
        ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$public" | sha256sum --strict -c -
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
    stat -c '%s %n' "$pin/a/dist/$archive" "$pin/b/dist/$archive"
    mkdir -p -- "$pin/packed-web/tests"
    mapfile -t modules <"$pin/names"
    tar -xzf "$pin/a/dist/$archive" -C "$pin/packed-web" --strip-components=1 \
        "${modules[@]/#/xgw/}" xgw/src/xgw/ui/app.js
    (cd "$pin/packed-web" && sha256sum --strict -c -- "$pin/modules.sha256")
    for path in "${modules[@]}" src/xgw/ui/app.js; do
        cmp -- "$pin/candidate/$path" "$pin/packed-web/$path"
    done
    /usr/bin/python3 -I -B - "$previous" "$public" "$pin/a/dist/$archive" "$pin/names" <<'PY'
from pathlib import Path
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


combined, public, new = map(snapshot, sys.argv[1:4])
paths = ["xgw/" + name for name in Path(sys.argv[4]).read_text().splitlines()]
assert len(paths) == 11
print("ARCHIVE_MEMBERS=" + str(len(new)))
panel = ["xgw/src/xgw/watch/panel.py", "xgw/src/xgw/watch/panel_netcheck.py"]
for label, old, expected in (("COMBINED", combined, panel), ("V020", public, paths)):
    assert old.keys() == new.keys(), sorted(old.keys() ^ new.keys())
    changed = sorted(name for name in old if old[name] != new[name])
    assert changed == expected, changed
    assert all(old[name][:-1] == new[name][:-1] for name in changed)
    print(f"ARCHIVE_DELTA_{label}=PASS FILES=" + ",".join(changed))
PY
    install -m 0400 -- "$pin/a/dist/$archive" "$pin/input/$archive"
    install -m 0400 -- "$pin/a/dist/$archive.sha256" "$pin/input/archive.sha256"
    (cd "$pin/input" && sha256sum --strict -c -- archive.sha256)
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS RELEASE_MODULES=PASS\nRELEASE_SHA256=%s\n' \
        "$(sha256sum -- "$pin/input/$archive" | cut -d' ' -f1)"
)
~~~

Должны измениться ровно два файла относительно `12868960…` и одиннадцать относительно v0.2.0. Проверьте неизменность метаданных и остальных членов tar, включая `nfqws2` и `bundle.json`. При расхождении архива не передавайте его в гостя. При успехе сохраните обе сборки и их контрольные суммы. Скопируйте в гостя входы из `$pin/input`. Передайте значение `RELEASE_SHA256` отдельно.

Проверяйте именно ресурсы из собранного архива. Из исходников возьмите только сценарий Node. Ожидается 15/15, без пропусков. При недоступности Node зафиксируйте причину и продолжите независимую проверку Qt.

~~~bash
node_rc=0
install -m 0400 -- "$pin/candidate/tests/test_zapret2_web_refresh.cjs" "$pin/packed-web/tests/"
(
    cd "$pin/packed-web" && node --version &&
        timeout -k 5s 5m node --test tests/test_zapret2_web_refresh.cjs
) 2>&1 | tee "$pin/PACKED-NODE.log" || node_rc=$?
printf 'PACKED_NODE RC=%s\n' "$node_rc"
~~~

## C. Контракты, панель и Qt из временной установки

Используйте дочерний образ принятого кеша Qt. Измерительный гость запускается с `-nic none`. Подключите диск исходников и архива с `readonly=on`, смонтируйте с `ro,noatime`. Ведите последовательный журнал с начала загрузки. Все проверки запускайте обычным пользователем. Задайте абсолютные `TEST_PY` и `XGW_INPUT_DIR`. Передайте `XGW_RELEASE_SHA256` из лога совпавших сборок. Запишите UID запуска. Привилегированные действия только в госте для штатной подготовки офлайн-VM и выключения.

~~~bash
set -euo pipefail
umask 077
inputs=${XGW_INPUT_DIR:?Укажите диск с входами}
release_sha=${XGW_RELEASE_SHA256:?Укажите SHA-256 двух совпавших сборок}
[[ "$EUID" != 0 && "$inputs" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
boot_id=$(cat /proc/sys/kernel/random/boot_id)
printf 'GUEST_BOOT_ID=%s\n' "$boot_id"
date -u
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
printf '%s  %s\n' 06f72060c07b2f1d0d14b5fdf1cf1fff3b96ce2c18d001d9b68b2288b7ecb974 "$inputs/candidate.tar" | sha256sum --strict -c -
read -r digest archive <"$inputs/archive.sha256"
[[ "$digest" = "$release_sha" && "$digest" =~ ^[0-9a-f]{64}$ ]]
[[ "$archive" = *-zapret2.tar.gz && "$archive" != */* ]]
work=$(mktemp -d /var/tmp/xgw-panel-snapshot-archive.XXXXXXXX)
tar -xf "$inputs/candidate.tar" -C "$work"
cd "$work"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$inputs/unit-qt-environment.txt"
target_rc=0
regression_rc=0
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export PYTHONPATH=.:src:tests
timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_release_archive_panel.py 2>&1 | tee "$work/TARGET.log" || target_rc=$?
timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/REGRESSION.xml" tests/test_release_archive_gui.py \
    tests/test_gui_dashboard_prefix.py tests/test_noble_vm_shutdown.py \
    2>&1 | tee "$work/REGRESSION.log" || regression_rc=$?
build_contract_rc=0
timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/BUILD-CONTRACT.xml" tests/test_build_release.py \
    2>&1 | tee "$work/BUILD-CONTRACT.log" || build_contract_rc=$?
panel_rc=0
timeout -k 5s 15m "$TEST_PY" -B -P -m docs.helpers.release_archive_panel \
    --archive "$inputs/$archive" --sha256 "$release_sha" --output "$work/packed-panel" \
    2>&1 | tee "$work/PACKED-PANEL.log" || panel_rc=$?
printf 'PACKED_PANEL RC=%s\n' "$panel_rc"
packed_rc=0
timeout -k 5s 90m "$TEST_PY" -B -P -m docs.helpers.release_archive_gui \
    --archive "$inputs/$archive" --sha256 "$release_sha" --output "$work/packed" \
    --server-action-focus --asset-handover --compact-server-focus --recent-map-markers --source-refresh --country-refresh --country-search --location-scroll --search-shortcut --search-escape --search-results-focus --search-return-focus \
    --freepool-reply-latency --youtube-selective \
    2>&1 | tee "$work/PACKED-GUI.log" || packed_rc=$?
printf 'TARGET RC=%s\nREGRESSION RC=%s\nBUILD_CONTRACT RC=%s\nPACKED_GUI RC=%s\n' \
    "$target_rc" "$regression_rc" "$build_contract_rc" "$packed_rc"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$inputs/unit-qt-environment.txt"
printf 'ENVIRONMENT=PASS\n'
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
test "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)"
date -u
[[ "$panel_rc" -eq 0 && "$target_rc" -eq 0 && "$regression_rc" -eq 0 && "$build_contract_rc" -eq 0 && "$packed_rc" -eq 0 ]]
~~~

Зафиксируйте фактические RC каждой фазы. Ожидаются `TARGET` 18/18, `REGRESSION` 84/84 (68 + 16), `BUILD_CONTRACT` 33/33. Проверьте отказы на неправильном SHA-256, подмене каждого модуля в архиве, в префиксе до и после тестов, неверном составе JUnit, тайм-ауте, запуске от root, на хосте или с сетевым интерфейсом. Это имитации в TARGET. Не запускайте проверки на реальном шлюзе.

Для `PACKED_PANEL` требуются `ARCHIVE=PASS` с верным SHA-256, `MANIFEST=MATCH FILES=636`, `PACKED_PANEL_BYTES=MATCH FILES=2` и `PACKED_PANEL=PASS CASES=18`. В `packed-panel/PACKED_PANEL.log` требуется `IMPORTS=INSTALLED_PREFIX`. Сверьте JUnit на 12 случаев test_panel и 6 test_netcheck без новых или пропавших имён, ошибок, отказов и пропусков. Подтвердите оба сценария конкурентной записи DELETE и WAL, доступность данных при следующем запросе, одиночный SELECT, отсутствие второго открытия при сбое, работу с отсутствующей и старой базой, повреждёнными событиями и раздельную проверку закрепления и бюджета. После выхода помощника временный каталог stage-* удалён. Сохраните локально журнал и JUnit даже при ошибках, в отчёт внесите SHA-256. Успех Qt не компенсирует отказ панели.

Для `PACKED_GUI` отведено 90 минут. При тайм-ауте укажите последнюю завершившуюся группу, не суммируйте частичный и полный прогоны.

Для `PACKED_GUI` проверьте `ARCHIVE=PASS` с верным SHA-256, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_YOUTUBE_BYTES=MATCH FILES=7` и совпадение байтов каталога, боковой панели, списка стран, окна, запуска и манифеста GUI. Проверьте `IMPORTS=INSTALLED_PREFIX` во всех 46 журналах. Сопоставьте отдельные JUnit с таблицей. Код 77 означает блокировку. Приёмка требует нуля пропусков, ошибок и отказов.

| Группы | offscreen | X11 (`_X11`) |
| --- | ---: | ---: |
| 40 групп из [отчёта по FreePool](../reports/2026-12-20T1935Z_p1-freepool-reply-latency-release.md), включая `PACKED_FREEPOOL_REPLY` | 64 | 63 |
| `PACKED_YOUTUBE_PRIMARY` | 1 | 1 |
| `PACKED_YOUTUBE_PRESETS` | 1 | 1 |
| `PACKED_YOUTUBE_PREVIEW`, обе темы | 2 | 2 |
| Всего 135 | 68 | 67 |

Подтвердите, что на фикстуре после подтверждения основной кнопки отправляется один `selective` с актуальным `expected`. Отмена и смена ревизии в диалоге не отправляют запрос. Режим всего шлюза виден только после раскрытия. Смешанный список доменов получает общую подпись. Пресеты правят только черновик, обновление открытого раздела сохраняет состояние. Зафиксируйте отсутствие обращений к рабочему шлюзу. Результат не подтверждает воспроизведение видео.

Сохраните журналы и JUnit локально. При любом исходе проверьте отсутствие оставшихся процессов Qt/Xvfb и установки XGW в госте. Перейдите к выключению запущенного гостя даже при ошибке проверки.

## D. Выключение VM и отчёт

Только внутри одноразовой VM выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU до 480 секунд. На хосте задайте фактические `QEMU_RC` и абсолютный `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum "$XGW_SERIAL_LOG"
image_rc=0
qemu-img check -f qcow2 "$pin/trial/trial.qcow2" \
    2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json"
sha256sum --strict -c -- "$pin/cache.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256 archive.sha256)
~~~

После штатного выключения и сверки входов уберите временные диски и каталоги этого задания. Сохраните локально обе совпавшие сборки с контрольными суммами для системной репетиции. При сбое оставьте необходимые материалы для диагностики.

Опубликуйте в `docs/thinkcentre-updates` один обезличенный `docs/reports/<UTC>_p1-panel-snapshot-archive.md` при любом исходе. Укажите полные SHA ТЗ, предыдущего отчёта, кандидата, родителя, SHA-256 бандла и candidate.tar, хеши и размеры обоих эталонов и новых сборок. Приведите версии, результаты `PIN`, `TOOLCHAIN`, `BUILD`, `REPRODUCIBLE`, `ARCHIVE_DELTA_COMBINED`, `ARCHIVE_DELTA_V020`, `PACKED_NODE`, `TARGET`, `REGRESSION`, `BUILD_CONTRACT`, `PACKED_PANEL`, `PACKED_GUI`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` и `APPLY=SKIPPED`. Укажите boot_id и SHA-256 последовательного журнала гостя, фактические HOST_SUDO, PRIORITY_CHANGE и HOST_RELOAD (ожидаются SKIPPED). Не публикуйте секреты, тела ответов, локальные пути, идентификаторы устройств или сырые журналы. Для каждой незавершённой фазы укажите причину. Следующий этап в случае успеха — отдельное ТЗ на репетицию установки и отката нового архива с исправлением панели в VM. Допуск рабочего шлюза по `SYSTEMD_RELOAD_PENDING` остаётся открытым.
