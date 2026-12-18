# ThinkCentre · P1 · Linux-архив с исправлением фокуса устройств и записей

Соберите два Linux-архива из закреплённого кандидата и сравните их побайтно. Проверьте уже принятый сценарий фокуса в списках устройств и записей в Firefox и Chromium из временной установки. По сравнению с предыдущим Linux-архивом `ec829c6a` в полезной нагрузке изменились только `app.js` и `index.html`. Сверьте байты обоих файлов с принятым исходником и HTTP-ответами. Для рабочего шлюза `APPLY=SKIPPED`.

[Приёмка фокуса устройств и записей](https://github.com/1521572-lang/xgw/blob/7c31884e8809ec0b84b2fae07d37d33e222b8a8c/docs/reports/2026-12-18T0222Z_p2-panel-device-refresh-focus.md) · [Предыдущая приёмка Linux-архива](https://github.com/1521572-lang/xgw/blob/66db58e48e62825051a8ce1ffba2cc8477801d59/docs/reports/2026-12-17T2258Z_p1-panel-source-dialog-release.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-device-focus-release-2026-12-18-210c3f9b` |
| Предыдущий отчёт очереди | `7c31884e8809ec0b84b2fae07d37d33e222b8a8c` |
| Кандидат | `210c3f9b412e010679c6c2347397439449957ee6` |
| Родитель и предок бандла | `407ad196cc8573ca2ae7ef29da6216da8a27643e` |
| Принятый код исправлений | `7a21bb893faba3b1a7cbb7588fb9a99f38b3b2cb` |
| Предыдущий Linux-архив | `ec829c6ae5553d2dbee88afa20f347ae82e500c0` |
| SHA-256 app.js из принятого исходника | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` |
| SHA-256 index.html из принятого исходника | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` |
| Контроль устройств и SHA-256 device-baseline.tar | `e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64` · `c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753` |
| Ветка бандла | `refs/heads/codex/panel-device-focus-release-20261218` |
| SHA-256 бандла | `68fb31f2d19c31ce43a268aa48f9169c568d38bdd4bb340adef92ee1a96d5d71` |
| SHA-256 candidate.tar | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` |
| SHA-256 списка изменённых путей | `b22601db21b7ec2e7f8bfbcaeed37ce4ab3d10bb1896c0dafa137d1ab0e67c97` |
| Контроль диалогов и SHA-256 dialog-baseline.tar | `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2` · `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915` |
| Контроль вкладок и SHA-256 keyboard-baseline.tar | `3813c835d623d01432e82e911d01905f2371776f` · `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` |
| Контроль списков и SHA-256 list-baseline.tar | `096cc5a133efba0de550b5d00a6b434d8e923d52` · `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1` |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 browser-base.qcow2 | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` |
| SHA-256 browser-base.json | `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` |

## A. Закрепление исходников

На ThinkCentre используйте обычного пользователя. Задайте `TASK_SHA` коммита публикации карточки, `XGW_ACCEPTED_VM_IMAGE` на принятый исходный qcow2 и `BROWSER_CACHE_DIR` на сохранённый кеш. Гостям передайте каталог `$pin/input` отдельным диском только для чтения, как в принятом прогоне 02:22 UTC.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
cache=${BROWSER_CACHE_DIR:?Укажите каталог кеша}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && "$cache" = /* ]]
code=210c3f9b412e010679c6c2347397439449957ee6
parent=407ad196cc8573ca2ae7ef29da6216da8a27643e
accepted=7a21bb893faba3b1a7cbb7588fb9a99f38b3b2cb
archive_base=ec829c6ae5553d2dbee88afa20f347ae82e500c0
device_baseline=e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64
report=7c31884e8809ec0b84b2fae07d37d33e222b8a8c
dialog_baseline=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
keyboard_baseline=3813c835d623d01432e82e911d01905f2371776f
list_baseline=096cc5a133efba0de550b5d00a6b434d8e923d52
ref=refs/heads/codex/panel-device-focus-release-20261218
card=docs/handoff/P1-PANEL-DEVICE-FOCUS-RELEASE-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-panel-device-focus-release.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-device-focus-release.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git fetch --no-tags origin "$task"
for revision in "$parent" "$accepted" "$archive_base" "$device_baseline" "$dialog_baseline" "$keyboard_baseline" "$list_baseline"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' 68fb31f2d19c31ce43a268aa48f9169c568d38bdd4bb340adef92ee1a96d5d71 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s\n' docs/helpers/release_archive_web.py tests/test_release_archive_web.py |
    diff - "$pin/changed-files.txt"
printf '%s  %s\n' b22601db21b7ec2e7f8bfbcaeed37ce4ab3d10bb1896c0dafa137d1ab0e67c97 "$pin/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$accepted" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
payload=$(git diff --name-only "$archive_base" "$code" -- \
    README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
test "$payload" = "$(printf '%s\n' src/xgw/ui/app.js src/xgw/ui/index.html)"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/device-baseline.tar" "$device_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/dialog-baseline.tar" "$dialog_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/keyboard-baseline.tar" "$keyboard_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/list-baseline.tar" "$list_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' 0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82 candidate.tar \
    c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753 device-baseline.tar \
    0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915 dialog-baseline.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf keyboard-baseline.tar \
    bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1 list-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf 'PIN=PASS WORK=%s\n' "$pin"
~~~

## B. Контракты и две нативные сборки

На ThinkCentre используйте обычного пользователя Ubuntu 24.04 x86_64 и задайте `TEST_PY` на абсолютный путь к Python 3 с pytest. Ожидаются 9/9 TARGET, включая передачу контрольных ресурсов устройств и отдельные лимиты браузерного запуска, и 9/9 REGRESSION. Инструменты сборки и системные библиотеки возьмите из принятого окружения. [Требования Linux-сборки](https://github.com/1521572-lang/xgw/blob/210c3f9b412e010679c6c2347397439449957ee6/packaging/README.md).

~~~bash
(
    set -euo pipefail
    [[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "$EUID" != 0 ]]
    cd "$pin/candidate"
    run_tests() {
        local phase=$1 rc=0
        shift
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            timeout -k 5s 90s "$TEST_PY" -B -P -m pytest -p no:cacheprovider "$@" \
            2>&1 | tee "$pin/$phase.log" || rc=$?
        printf '%s RC=%s\n' "$phase" "$rc"
    }
    run_tests TARGET tests/test_release_archive_web.py
    run_tests REGRESSION tests/test_noble_browser_image.py tests/test_noble_vm_shutdown.py
)
~~~

Создайте две независимые сборки из одного tar под разными `umask`. При совпадении архивов перенесите первую сборку в каталог входов. Значение `RELEASE_SHA256` из лога используйте в обоих гостях. При несовпадении остановите приёмку архива и запишите различия.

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
    mkdir -- "$pin/release-ui"
    for file in app.js index.html; do
        tar -xOf "$pin/a/dist/$archive" "xgw/src/xgw/ui/$file" >"$pin/release-ui/$file"
        cmp -- "$pin/candidate/src/xgw/ui/$file" "$pin/release-ui/$file"
    done
    (
        cd "$pin/release-ui"
        printf '%s  %s\n' \
            57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657 app.js \
            cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2 index.html | sha256sum --strict -c -
    )
    printf 'RELEASE_UI=PASS FILES=2\n'
    install -m 0400 -- "$pin/a/dist/$archive" "$pin/input/$archive"
    install -m 0400 -- "$pin/a/dist/$archive.sha256" "$pin/input/archive.sha256"
    (cd "$pin/input" && sha256sum --strict -c -- archive.sha256)
    printf 'BUILD_NATIVE=PASS REPRODUCIBLE=PASS\nRELEASE_SHA256=%s\n' \
        "$(sha256sum -- "$pin/input/$archive" | cut -d' ' -f1)"
)
~~~

## C. Изолированные гости

Сверьте кеш с предыдущим отчётом и создайте отдельную копию для каждого браузера. Прочитайте `BROWSER_ROOT` из записи кеша. Сбой сверки блокирует гостевые фазы.

~~~bash
set -euo pipefail
accepted_sha=b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747
printf '%s  %s\n' "$accepted_sha" "$image" \
    41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8 "$cache/browser-base.qcow2" \
    f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad "$cache/browser-base.json" >"$pin/images.sha256"
sha256sum --strict -c "$pin/images.sha256"
(
    cd "$pin/candidate"
    for engine in firefox chromium; do
        PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_browser_image overlay \
            --accepted-sha256 "$accepted_sha" --cache "$cache" --work "$pin/$engine" \
            | tee "$pin/OVERLAY-$engine.json"
    done
)
/usr/bin/python3 -I -B - "$cache/browser-base.json" <<'PY'
import json
import sys
from pathlib import Path

record = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print("BROWSER_ROOT=" + record["browser_root"])
PY
~~~

Запустите `$pin/firefox/trial.qcow2` и `$pin/chromium/trial.qcow2` с `-nic none` и отдельными последовательными журналами по схеме предыдущего прогона. Подключите диск с входами с `readonly=on` и смонтируйте его с `ro`. Передайте `BROWSER_ROOT` в оба гостя. Браузеры используются из принятого кеша.

## D. Веб-панель из временной установки

В консоли каждого гостя задайте `BROWSER_ENGINE` по имени запуска, `XGW_INPUT_DIR` на каталог входов и `XGW_RELEASE_SHA256` из лога двух сборок. Команды выполняются обычным пользователем, которому принадлежит браузерное окружение. Помощник проверяет манифест поставки и сравнивает HTTP-ответы с файлами архива. Панель запускается из временного установленного префикса.

~~~bash
set -euo pipefail
umask 077
engine=${BROWSER_ENGINE:?Укажите firefox или chromium}
inputs=${XGW_INPUT_DIR:?Укажите диск с входами}
release_sha=${XGW_RELEASE_SHA256:?Укажите SHA-256 из лога сборки}
[[ "$engine" = firefox || "$engine" = chromium ]]
[[ "$EUID" != 0 && "$inputs" = /* && "${BROWSER_ROOT:?}" = /var/tmp/xgw-* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
read -r digest archive <"$inputs/archive.sha256"
[[ "$digest" = "$release_sha" && "$digest" =~ ^[0-9a-f]{64}$ ]]
[[ "$archive" = *-zapret2.tar.gz && "$archive" != */* ]]
work=$(mktemp -d /var/tmp/xgw-panel-device-focus-release.XXXXXXXX)
for part in candidate device-baseline dialog-baseline keyboard-baseline list-baseline; do
    mkdir -m 700 -- "$work/$part"
    tar -xf "$inputs/$part.tar" -C "$work/$part"
done
mkdir -m 700 -- "$work/output"
cd "$work/candidate"
browser_rc=0
PYTHONPATH=.:src:tests timeout -k 5s 8m "$BROWSER_ROOT/venv/bin/python" -B -P \
    -m docs.helpers.release_archive_web --archive "$inputs/$archive" --sha256 "$release_sha" \
    --browser "$engine" --noble-browser-root "$BROWSER_ROOT" --output "$work/output" \
    --baseline "$work/keyboard-baseline/src/xgw/ui" \
    --focus-baseline "$work/list-baseline/src/xgw/ui" \
    --source-focus-baseline "$work/dialog-baseline/src/xgw/ui" \
    --device-focus-baseline "$work/device-baseline/src/xgw/ui" \
    2>&1 | tee "$work/BROWSER-$engine.log" || browser_rc=$?
printf 'BROWSER_%s RC=%s\n' "$engine" "$browser_rc"
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
test "$browser_rc" -eq 0
~~~

В каждом госте ожидаются `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX` и `SERVED_ASSETS=PASS FILES=8`. Прежние проверки вкладок, подсказок, списков серверов и диалогов должны пройти. На контроле ожидается `DEVICE_FOCUS_BASELINE=REPRODUCED` с двумя потерями фокуса. На кандидате ожидается `DEVICE_FOCUS=PASS` со всеми семью сценариями отчёта 02:22 UTC и отсутствием POST. Запишите версии браузеров и разные `boot_id`. При сбое укажите фактический элемент в фокусе и действие непосредственно перед сбоем.

## E. Выключение, сохранность кеша и отчёт

Выключите каждого гостя одним `sudo -n systemctl poweroff` и дождитесь штатного выхода QEMU, отводя до 480 секунд. В прогоне 02:22 UTC Firefox-гость штатно выключился примерно за 210 секунд. На хосте для каждого гостя задайте `BROWSER_ENGINE`, `QEMU_RC` и `XGW_SERIAL_LOG`. Сверьте хеши входов после двух выключений. Кеш оставьте локально для следующих прогонов.

~~~bash
set -euo pipefail
engine=${BROWSER_ENGINE:?}
[[ "$engine" = firefox || "$engine" = chromium ]]
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/$engine/trial.qcow2" \
    2>&1 | tee "$pin/IMAGE-CHECK-$engine.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/candidate/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN-$engine.json"
sha256sum --strict -c "$pin/images.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256 archive.sha256)
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-panel-device-focus-release.md` при любом исходе. Укажите SHA ТЗ, отчёта 02:22 UTC, кандидата, родителя и контрольных ревизий, SHA-256 бандла, исходников и двух Linux-архивов, размер архива и два изменённых файла поставки. Приведите `PIN`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `RELEASE_UI`, `CACHE`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` и `APPLY=SKIPPED`. Для первой незавершённой фазы укажите причину.
