# ThinkCentre · P1 · Linux-архив с принятым статусом списка FreePool

Соберите два Linux-архива из закреплённого кандидата и проверьте панель из установленного временного префикса. В поставляемых файлах относительно принятого архива `23c5b49d` изменились только JavaScript и HTML. Подтвердите побайтную выдачу восьми HTTP-ресурсов, комплект из десяти веб-файлов на диске и новый статус FreePool в обоих браузерах. [Отчёт по FreePool из исходников](https://github.com/1521572-lang/xgw/blob/4f3deb8cdd5e37f8eaeafd0672ee1cc204e94f50/docs/reports/2026-12-17T1640Z_p2-panel-freepool-read-status.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-freepool-read-release-2026-12-17-096cc5a1` |
| Предыдущий отчёт очереди | `4f3deb8cdd5e37f8eaeafd0672ee1cc204e94f50` |
| Кандидат | `096cc5a133efba0de550b5d00a6b434d8e923d52` |
| Родитель и предок бандла | `28a50d60337a358a1c85a57c1072a7902ab18075` |
| Ветка бандла | `refs/heads/codex/panel-freepool-read-release-20261217` |
| SHA-256 бандла | `711dfd70358decffd13d7d9a198f0ca24c47393a36801245974bc53fe07bbbf6` |
| SHA-256 candidate.tar | `57a1fe61a1abe46c59ba9a5e2b61ac15ab3060738f1db82ff3cf77b1bdd73872` |
| SHA-256 списка изменённых путей | `3850bf433807faeb41b34cb19d79789e9d36c7405b2791fe985ea673d1f806eb` |
| Прежний принятый архив | `23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733` |
| Принятая правка FreePool | `37ba586dd9404269470a6a67161d11b6f1c13bd5` |
| Контрольная версия клавиатурных вкладок | `3813c835d623d01432e82e911d01905f2371776f` |
| SHA-256 baseline.tar | `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. `baseline.tar` содержит два ресурса веб-панели из ревизии до изменения управления вкладками. Они используются для контрольного браузерного сценария. Передайте оба tar и `sources.sha256` измеримому гостю на отдельном диске только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=096cc5a133efba0de550b5d00a6b434d8e923d52
parent=28a50d60337a358a1c85a57c1072a7902ab18075
report=4f3deb8cdd5e37f8eaeafd0672ee1cc204e94f50
ref=refs/heads/codex/panel-freepool-read-release-20261217
card=docs/handoff/P1-PANEL-FREEPOOL-READ-RELEASE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-panel-freepool-read-release.bundle
baseline=3813c835d623d01432e82e911d01905f2371776f
pin_dir=$(mktemp -d /tmp/xgw-panel-freepool-read-release-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
previous_release=23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733
accepted_ui=37ba586dd9404269470a6a67161d11b6f1c13bd5
for commit in "$parent" "$baseline" "$previous_release" "$accepted_ui"; do
    git cat-file -e "$commit^{commit}" || git fetch --no-tags origin "$commit"
done
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 711dfd70358decffd13d7d9a198f0ca24c47393a36801245974bc53fe07bbbf6 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 3850bf433807faeb41b34cb19d79789e9d36c7405b2791fe985ea673d1f806eb "$pin_dir/changed-files.txt" | sha256sum --strict -c -
payload=$(git diff --name-only "$previous_release" "$code" -- \
    README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
test "$payload" = "$(printf '%s\n' src/xgw/ui/app.js src/xgw/ui/index.html)"
git diff --exit-code "$accepted_ui" "$code" -- src/xgw/ui
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' 57a1fe61a1abe46c59ba9a5e2b61ac15ab3060738f1db82ff3cf77b1bdd73872 candidate.tar 0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-freepool-read-release.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `docs/helpers/release_archive_web.py` и `tests/panel_server_tabs_browser.py`.

## B. Подготовка браузеров в копии

Запустите только одноразовую копию `noble-panel-freepool-read-release.qcow2` с временным сетевым адаптером. В гостевой консоли подтвердите запуск в VM и Ubuntu 24.04 amd64. Проверьте Linux-колесо Playwright 1.66.0 по опубликованной сумме и установите его в отдельный venv. Браузеры загружаются штатной командой Playwright. [Колесо Linux x86_64 на PyPI](https://pypi.org/project/playwright/1.66.0/#playwright-1.66.0-py3-none-manylinux1_x86_64.whl) · [Установка браузеров и библиотек](https://playwright.dev/python/docs/browsers#install-browsers).

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
sudo -n apt-get update
sudo -n apt-get install -y python3-venv
browser_root=$(mktemp -d /var/tmp/xgw-panel-release-playwright.XXXXXXXX)
printf 'BROWSER_ROOT=%s\n' "$browser_root"
python3 -m venv "$browser_root/venv"
py=$browser_root/venv/bin/python
"$py" -m pip download --index-url https://pypi.org/simple --no-deps --only-binary=:all: \
    --dest "$browser_root" 'playwright==1.66.0'
wheel=playwright-1.66.0-py3-none-manylinux1_x86_64.whl
(cd "$browser_root" && printf '%s  %s\n' \
    1c761e39d5b665e38d99abf939781ea41d4d23a18c161683816c353d9726a143 "$wheel" | sha256sum --strict -c -)
"$py" -m pip install --index-url https://pypi.org/simple --only-binary=:all: "$browser_root/$wheel"
"$py" -m pip freeze
for engine in firefox chromium; do
    dep_rc=0
    sudo -n "$py" -m playwright install-deps "$engine" || dep_rc=$?
    printf 'DEPENDENCIES_%s RC=%s\n' "$engine" "$dep_rc"
    browser_rc=0
    PLAYWRIGHT_BROWSERS_PATH="$browser_root/browsers" "$py" -m playwright install "$engine" \
        || browser_rc=$?
    printf 'DOWNLOAD_%s RC=%s\n' "$engine" "$browser_rc"
done
~~~

Сохраните лог подготовки и путь `browser_root`. При временной сетевой ошибке повторите недоступную фазу и запишите первый отказ и итог. Выключите копию одним `sudo -n systemctl poweroff`, дождитесь QEMU, проверьте копию через `qemu-img check` и запустите её без сетевого адаптера. Состояние принятого qcow2 сверяется на хосте.

## C. Нативная сборка

В госте используйте сборочные зависимости, если они уже доступны. При их отсутствии соберите архив на ThinkCentre в обычной пользовательской среде Ubuntu 24.04 amd64, как в принятом прогоне. Передайте одну сборку и её .sha256 гостю на отдельном диске только для чтения. На машине сборки задайте `XGW_INPUT_DIR` на каталог с обоими tar и `sources.sha256`. [Требования сборки](https://github.com/1521572-lang/xgw/blob/096cc5a133efba0de550b5d00a6b434d8e923d52/packaging/README.md).

~~~bash
(
    set -euo pipefail
    umask 077
    [[ "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
    . /etc/os-release
    [[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
    command -v cc make pkg-config
    pkg-config --modversion lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
    build=$(mktemp -d /var/tmp/xgw-panel-freepool-read-release-build.XXXXXXXX)
    printf 'BUILD_WORK=%s\n' "$build"
    for pass in a b; do
        mkdir -p -- "$build/$pass/source" "$build/$pass/tmp"
        tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$build/$pass/source"
        (
            cd "$build/$pass/source"
            if [[ "$pass" == a ]]; then umask 077; else umask 022; fi
            TMPDIR="$build/$pass/tmp" timeout -k 10s 10m /usr/bin/python3 -I -B \
                packaging/build_release.py --output "$build/$pass/dist"
        ) 2>&1 | tee "$build/BUILD-$pass.log"
        (
            cd "$build/$pass/dist"
            files=(*-zapret2.tar.gz)
            [[ "${#files[@]}" -eq 1 && -f "${files[0]}" ]]
            sha256sum --strict -c -- "${files[0]}.sha256"
            printf '%s\n' "${files[0]}" >"$build/ARCHIVE-$pass"
        )
    done
    archive=$(cat "$build/ARCHIVE-a")
    test "$archive" = "$(cat "$build/ARCHIVE-b")"
    cmp -- "$build/a/dist/$archive" "$build/b/dist/$archive"
    sha256sum -- "$build/a/dist/$archive" "$build/b/dist/$archive"
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS\nPACKED_ARCHIVE=%s\n' "$build/a/dist/$archive"
)
~~~

## D. Веб-панель из временной установки

В измерительном госте задайте `BROWSER_ROOT` на каталог из B, `XGW_INPUT_DIR` на каталог с tar и `PACKED_ARCHIVE` на абсолютный путь к первой сборке. Сохраните исходное имя архива и .sha256 рядом. `XGW_RELEASE_SHA256` задайте по логу сборки. Запуск поднимает локальную демо-панель из временного установленного префикса и сверяет по HTTP восемь файлов с распакованным архивом. На диске проверяются все десять ресурсов, включая лицензии. В браузере также проходят сценарии вкладок, подсказок, фокуса и статуса FreePool при ответе 503 и последующем успешном пустом списке.

~~~bash
set -euo pipefail
umask 077
[[ "${BROWSER_ROOT:?}" = /* && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
archive=${PACKED_ARCHIVE:?Укажите новый архив}
digest=${XGW_RELEASE_SHA256:?Укажите SHA-256 из лога сборки}
[[ "$archive" = /* && -f "$archive" && "$digest" =~ ^[0-9a-f]{64}$ ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
py=$BROWSER_ROOT/venv/bin/python
test -x "$py"
work=$(mktemp -d /var/tmp/xgw-panel-freepool-read-release.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
(cd "${archive%/*}" && sha256sum --strict -c -- "${archive##*/}.sha256")
printf '%s  %s\n' "$digest" "$archive" | sha256sum --strict -c -
for input in candidate baseline trial; do
    mkdir -m 700 -- "$work/$input"
done
for input in candidate baseline; do
    tar -xf "$XGW_INPUT_DIR/$input.tar" -C "$work/$input"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
for engine in firefox chromium; do
    result_rc=0
    PYTHONPATH=.:src:tests PLAYWRIGHT_BROWSERS_PATH="$BROWSER_ROOT/browsers" \
        timeout -k 5s 5m "$py" -B -P -m docs.helpers.release_archive_web \
        --archive "$archive" --sha256 "$digest" --browser "$engine" \
        --baseline "$work/baseline/src/xgw/ui" --output "$work/trial" \
        2>&1 | tee "$work/BROWSER-$engine.log" || result_rc=$?
    printf 'BROWSER_%s RC=%s\n' "$engine" "$result_rc"
done
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' "$digest" "$archive" | sha256sum --strict -c -
~~~

Для каждого браузера ожидаются `IMPORTS=INSTALLED_PREFIX`, `MANIFEST=MATCH`, `INSTALLED_ASSETS=PASS FILES=10`, `SERVED_ASSETS=PASS FILES=8`, `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS` и `POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`. При отсутствии точной сборки или одного из браузеров сохраните общие доказательства и результат каждой доступной фазы.

## E. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-freepool-read-release.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-panel-freepool-read-release.md` при любом исходе. Укажите SHA ТЗ, кандидата, его родителя и прежнего архива, SHA-256 бандла, исходных tar и обеих сборок. Приведите результаты `PIN`, `IMAGE`, `BROWSER_SETUP`, `BUILD_NATIVE`, `REPRODUCIBLE`, `PACKAGES`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN` и `APPLY=SKIPPED`. Для незавершённых фаз укажите первую причину.
