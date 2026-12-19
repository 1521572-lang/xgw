# ThinkCentre · P1 · Linux-архив с возвратом фокуса к полю поиска Qt

Приёмка Qt на `2530402b` завершена успешно: BASELINE воспроизвёл 7 отказов из 11, TARGET 11/11, DASHBOARD 93/93, WINDOW 9/9, SIDEBAR 44/44, X11 23/23. По указанию владельца следующий приоритет — рабочее обновление. Соберите два Linux-архива из закреплённого кандидата и сравните побайтно. Проверьте единственную дельту поставляемого файла `vpn_ui/xgw/sidebar.py`, повторите все принятые проверки Qt из временной установки и 11 новых сценариев в offscreen и X11. После принятия архива следующим шагом будет репетиция установки и отката от фактической рабочей базы в VM. Для рабочего шлюза APPLY=SKIPPED.

[Приёмка Qt](https://github.com/1521572-lang/xgw/blob/0a81f11b09582d566077bb5b045b89553f352be0/docs/reports/2026-12-19T1918Z_p2-gui-search-return-focus.md) · [Предыдущая приёмка архива](https://github.com/1521572-lang/xgw/blob/c0b1ad61df43f6b340f8689e5b8c54bb18812911/docs/reports/2026-12-19T0243Z_p1-gui-search-results-focus-release.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-gui-search-return-focus-release-2026-12-19-b5cbbdeb |
| Предыдущий отчёт очереди | 0a81f11b09582d566077bb5b045b89553f352be0 |
| Принятый код Qt | 2530402b9a1e35bfc3a978472a55ed730f4c058e |
| Предыдущий Linux-архив, ревизия | a8046707e2c342f6b88f372a8ddee0c4e2516e44 |
| SHA-256 предыдущего Linux-архива | c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3 |
| Кандидат | b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1 |
| Родитель и предок бандла | a8707111e85e10563d321334800dc7eb2947bec3 |
| Ветка бандла | refs/heads/codex/gui-search-return-focus-release-20261219 |
| SHA-256 бандла | 3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d |
| SHA-256 candidate.tar | b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53 |
| SHA-256 списка изменённых путей | d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a |
| SHA-256 vpn_ui/xgw/sidebar.py | 6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |
| SHA-256 кеша Qt | 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb |
| SHA-256 инвентаря Qt | cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 |
| SHA-256 записи кеша | dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 |
| Помощник завершения VM | 5644b5528aecd11b822af64de93e36363aadd1c9 |

## A. Закрепление исходников

На хосте задайте `TASK_SHA` из NEXT_STEP и абсолютный `XGW_QT_CACHE_DIR`. Используйте принятый кеш Qt. Передайте `candidate.tar`, `sources.sha256`, `unit-qt-environment.txt`, собранный Linux-архив и его контрольную сумму на отдельном диске только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
cache_dir=${XGW_QT_CACHE_DIR:?Укажите принятый кеш Qt}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$cache_dir" = /* && -d "$cache_dir" ]]
code=b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1
parent=a8707111e85e10563d321334800dc7eb2947bec3
report=0a81f11b09582d566077bb5b045b89553f352be0
accepted=2530402b9a1e35bfc3a978472a55ed730f4c058e
archive_base=a8046707e2c342f6b88f372a8ddee0c4e2516e44
ref=refs/heads/codex/gui-search-return-focus-release-20261219
card=docs/handoff/P1-GUI-SEARCH-RETURN-FOCUS-RELEASE-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p1-gui-search-return-focus-release.bundle
pin=$(mktemp -d /var/tmp/xgw-gui-search-return-focus-release.XXXXXXXX)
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
printf '%s  %s\n' 3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d "$pin/code.bundle" | sha256sum --strict -c -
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
printf '%s\n' vpn_ui/xgw/sidebar.py |
    diff - <(git diff --name-only "$archive_base" "$code" -- README.md pyproject.toml \
        config.example.toml src packaging vpn_ui third_party)
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' 6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10 vpn_ui/xgw/sidebar.py >"$pin/gui-modules.sha256"
(cd "$pin/candidate" && sha256sum --strict -c -- "$pin/gui-modules.sha256")
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb "$cache_dir/unit-qt-base.qcow2" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$cache_dir/unit-qt-environment.txt" \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 "$cache_dir/unit-qt-base.json" >"$pin/cache.sha256"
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

## B. Две нативные сборки

Соберите архивы из двух чистых каталогов под разными `umask`. Укажите абсолютный `XGW_ACCEPTED_ARCHIVE` для сохранённого архива из предыдущей приёмки. При совпадении двух новых архивов и успешном сравнении состава передайте первую копию гостю. Значение `RELEASE_SHA256` из лога используйте в госте. [Требования Linux-сборки](https://github.com/1521572-lang/xgw/blob/b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1/packaging/README.md).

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
    printf '%s  %s\n' c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3 "$previous" | sha256sum --strict -c -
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
        xgw/vpn_ui/xgw/sidebar.py
    (cd "$pin/gui-modules" && sha256sum --strict -c -- "$pin/gui-modules.sha256")
    cmp -- "$pin/candidate/vpn_ui/xgw/sidebar.py" "$pin/gui-modules/vpn_ui/xgw/sidebar.py"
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
assert changed == ["xgw/vpn_ui/xgw/sidebar.py"], changed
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

Используйте дочерний образ принятого кеша Qt. Измерительный гость запускается с `-nic none`. Подключите диск исходников и архива с `readonly=on`, смонтируйте с `ro`. Задайте абсолютные `TEST_PY`, `XGW_INPUT_DIR` и полученный из лога `XGW_RELEASE_SHA256`.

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
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
read -r digest archive <"$inputs/archive.sha256"
[[ "$digest" = "$release_sha" && "$digest" =~ ^[0-9a-f]{64}$ ]]
[[ "$archive" = *-zapret2.tar.gz && "$archive" != */* ]]
work=$(mktemp -d /var/tmp/xgw-gui-search-return-focus-release.XXXXXXXX)
tar -xf "$inputs/candidate.tar" -C "$work"
cd "$work"
bash docs/helpers/noble_vm_baseline.sh
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$inputs/unit-qt-environment.txt"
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
    --server-action-focus --asset-handover --compact-server-focus --recent-map-markers --source-refresh --country-refresh --country-search --location-scroll --search-shortcut --search-escape --search-results-focus --search-return-focus \
    2>&1 | tee "$work/PACKED-GUI.log" || packed_rc=$?
printf 'TARGET RC=%s\nREGRESSION RC=%s\nBUILD_CONTRACT RC=%s\nPACKED_GUI RC=%s\n' \
    "$target_rc" "$regression_rc" "$build_contract_rc" "$packed_rc"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$inputs/unit-qt-environment.txt"
printf 'ENVIRONMENT=PASS\n'
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
[[ "$target_rc" -eq 0 && "$regression_rc" -eq 0 && "$build_contract_rc" -eq 0 && "$packed_rc" -eq 0 ]]
~~~

Ожидаются TARGET 58/58, REGRESSION 16/16 и BUILD_CONTRACT 33/33. Проверьте `PACKED_WINDOW_BYTES=MATCH`, `PACKED_LAUNCHER_BYTES=MATCH`, `PACKED_GUI_MANIFEST_BYTES=MATCH`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_LOCATIONS_BYTES=MATCH` и `IMPORTS=INSTALLED_PREFIX`. Ожидаемые группы — `PACKED_DEGRADED` 4/4, `PACKED_MOUSE_HANDOFF` 3/3, `PACKED_SERVER_FOCUS` и `PACKED_SERVER_FOCUS_X11` по 5/5, `PACKED_ASSET_HANDOVER` и `PACKED_ASSET_HANDOVER_X11` по 4/4, `PACKED_COMPACT_FOCUS` и `PACKED_COMPACT_FOCUS_X11` по 6/6, `PACKED_RECENT_MAP` и `PACKED_RECENT_MAP_X11` по 4/4, `PACKED_SOURCE_REFRESH`, `PACKED_SOURCE_REFRESH_X11`, `PACKED_SOURCE_STRUCTURE`, `PACKED_SOURCE_STRUCTURE_X11`, `PACKED_COUNTRY_HEADING`, `PACKED_COUNTRY_HEADING_X11`, `PACKED_COUNTRY_EXPANSION`, `PACKED_COUNTRY_EXPANSION_X11`, `PACKED_COUNTRY_SEARCH`, `PACKED_COUNTRY_SEARCH_X11`, `PACKED_COUNTRY_SEARCH_DEFAULTS` и `PACKED_COUNTRY_SEARCH_DEFAULTS_X11` по 2/2, `PACKED_LOCATION_SCROLL` и `PACKED_LOCATION_SCROLL_X11` по 3/3, `PACKED_LOCATION_SCROLL_FALLBACK` и `PACKED_LOCATION_SCROLL_FALLBACK_X11` по 2/2, `PACKED_SEARCH_SHORTCUT`, `PACKED_SEARCH_SHORTCUT_X11`, `PACKED_SEARCH_ESCAPE` и `PACKED_SEARCH_ESCAPE_X11` по 3/3. Ещё две группы, `PACKED_SEARCH_RESULTS_FOCUS` и `PACKED_SEARCH_RESULTS_FOCUS_X11`, содержат по 6 проверок. Новые группы `PACKED_SEARCH_RETURN_FOCUS` и `PACKED_SEARCH_RETURN_FOCUS_X11` по 5/5, `PACKED_SEARCH_UNFILTERED` и `PACKED_SEARCH_UNFILTERED_X11` по 2/2, `PACKED_SEARCH_EMPTY_REFRESH` и `PACKED_SEARCH_EMPTY_REFRESH_X11` по 4/4. Всего 125 проверок из временной установки. Для 11 новых сценариев подтвердите возврат фокуса к запросу с первой строки, сохранение навигации по заголовкам, поведения Ctrl+↑ и пустого запроса, возврат фокуса при исчезновении результатов и его сохранение на внешнем элементе. Для стрелки вниз подтвердите видимость выбранной строки, сохранение запроса и активного сервера, отсутствие открытия карточки и сохранение фокуса в поиске при Ctrl+↓, пустом запросе и отсутствии результатов. Сверьте число проверок по отдельным JUnit для offscreen и X11. Подтвердите ноль действий на шлюзе через проверку фикстуры. Код 77 означает, что группа заблокирована отсутствием инструментов X11. Сохраните все JUnit, логи и обе копии Linux-архива для следующей системной приёмки.

## D. Выключение VM и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU до 480 секунд. На хосте задайте фактические `QEMU_RC` и абсолютный `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/trial/trial.qcow2" \
    2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json"
sha256sum --strict -c -- "$pin/cache.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256 archive.sha256)
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-search-return-focus-release.md` для любого исхода. Приведите SHA ТЗ, предыдущего отчёта, кандидата, родителя и бандла, SHA-256 обеих сборок и их размер, результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `RELEASE_GUI_MODULES`, `ARCHIVE_DELTA`, `BUILD_CONTRACT`, всех групп Qt, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` и `APPLY=SKIPPED`. Для первой незавершённой фазы укажите причину. Если изменились дополнительные члены архива, приложите их имена и различия версий инструментов сборки. Проверяйте состав до передачи новой сборки гостю. Сохраните обе совпавшие сборки и контрольную сумму локально для системной приёмки от фактической рабочей базы `1914cda3`. Перед выключением подтвердите отсутствие установленных файлов XGW и тестовых процессов Qt/Xvfb. Не проводите рабочее обновление до системной приёмки.
