# ThinkCentre · P1 · Linux-архив с исправлениями фокуса диалогов

Соберите два Linux-архива из закреплённого кандидата и сравните их побайтно. В Firefox и Chromium проверьте уже принятый возврат фокуса после закрытия диалогов подписок и ссылок из временной установки. По сравнению с предыдущим Linux-архивом `9607f12a` в полезной нагрузке изменён `src/xgw/ui/app.js`. Для рабочего шлюза `APPLY=SKIPPED`.

[Приёмка исправления](https://github.com/1521572-lang/xgw/blob/9a8b249ae6b9d8486a3e131c0274016ed5f33fac/docs/reports/2026-12-17T2226Z_p2-panel-source-dialog-focus-r3.md) · [Прогон временной установки в подготовленных VM](https://github.com/1521572-lang/xgw/blob/4a2878733662868cad702268e7b4ff792c6e1e8f/docs/reports/2026-12-17T2035Z_p2-noble-release-web.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-source-dialog-release-2026-12-17-ec829c6a` |
| Предыдущий отчёт очереди | `9a8b249ae6b9d8486a3e131c0274016ed5f33fac` |
| Кандидат | `ec829c6ae5553d2dbee88afa20f347ae82e500c0` |
| Родитель и предок бандла | `10a5b9c97877e19c86a5592b86cb69945d58e146` |
| Принятый код исправлений | `45e835821df3c0a24a3b0539a5b5785aa8299bff` |
| Ветка бандла | `refs/heads/codex/panel-source-dialog-release-20261217` |
| SHA-256 бандла | `7ab40d4f97db1f1d932fc094fdfa0296e7f16aaaffa6dda401efa490d2cd538e` |
| SHA-256 candidate.tar | `a9125ab9e96fc45f6ae4c081d5528944671a2e2254ca5d25836f427c508bb807` |
| SHA-256 списка изменённых путей | `b22601db21b7ec2e7f8bfbcaeed37ce4ab3d10bb1896c0dafa137d1ab0e67c97` |
| Контроль диалогов и SHA-256 dialog-baseline.tar | `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2` · `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915` |
| Контроль вкладок и SHA-256 keyboard-baseline.tar | `3813c835d623d01432e82e911d01905f2371776f` · `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` |
| Контроль списков и SHA-256 list-baseline.tar | `096cc5a133efba0de550b5d00a6b434d8e923d52` · `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1` |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 browser-base.qcow2 | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` |
| SHA-256 browser-base.json | `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` |

## A. Закрепление исходников

На ThinkCentre используйте обычного пользователя. Задайте `TASK_SHA` коммита публикации карточки, `XGW_ACCEPTED_VM_IMAGE` на принятый исходный qcow2 и `BROWSER_CACHE_DIR` на сохранённый кеш. Гостям передайте каталог `$pin/input` отдельным диском только для чтения, как в принятом прогоне 20:35 UTC.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
cache=${BROWSER_CACHE_DIR:?Укажите каталог кеша}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && "$cache" = /* ]]
code=ec829c6ae5553d2dbee88afa20f347ae82e500c0
parent=10a5b9c97877e19c86a5592b86cb69945d58e146
accepted=45e835821df3c0a24a3b0539a5b5785aa8299bff
report=9a8b249ae6b9d8486a3e131c0274016ed5f33fac
dialog_baseline=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
keyboard_baseline=3813c835d623d01432e82e911d01905f2371776f
list_baseline=096cc5a133efba0de550b5d00a6b434d8e923d52
ref=refs/heads/codex/panel-source-dialog-release-20261217
card=docs/handoff/P1-PANEL-SOURCE-DIALOG-RELEASE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-panel-source-dialog-release.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-source-dialog-release.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git fetch --no-tags origin "$task"
for revision in "$parent" "$accepted" "$dialog_baseline" "$keyboard_baseline" "$list_baseline"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' 7ab40d4f97db1f1d932fc094fdfa0296e7f16aaaffa6dda401efa490d2cd538e "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s  %s\n' b22601db21b7ec2e7f8bfbcaeed37ce4ab3d10bb1896c0dafa137d1ab0e67c97 "$pin/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$accepted" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
payload=$(git diff --name-only "$dialog_baseline" "$code" -- \
    README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
test "$payload" = src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/dialog-baseline.tar" "$dialog_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/keyboard-baseline.tar" "$keyboard_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/list-baseline.tar" "$list_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' a9125ab9e96fc45f6ae4c081d5528944671a2e2254ca5d25836f427c508bb807 candidate.tar \
    0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915 dialog-baseline.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf keyboard-baseline.tar \
    bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1 list-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf 'PIN=PASS WORK=%s\n' "$pin"
~~~

## B. Контракты и две нативные сборки

На ThinkCentre используйте обычного пользователя Ubuntu 24.04 x86_64 и задайте `TEST_PY` на абсолютный путь к Python 3 с pytest. Ожидаются 7/7 TARGET, включая передачу контрольных ресурсов диалогов, и 9/9 REGRESSION. Инструменты сборки и системные библиотеки возьмите из принятого окружения. [Требования Linux-сборки](https://github.com/1521572-lang/xgw/blob/ec829c6ae5553d2dbee88afa20f347ae82e500c0/packaging/README.md).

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
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
read -r digest archive <"$inputs/archive.sha256"
[[ "$digest" = "$release_sha" && "$digest" =~ ^[0-9a-f]{64}$ ]]
[[ "$archive" = *-zapret2.tar.gz && "$archive" != */* ]]
work=$(mktemp -d /var/tmp/xgw-panel-source-dialog-release.XXXXXXXX)
for part in candidate dialog-baseline keyboard-baseline list-baseline; do
    mkdir -m 700 -- "$work/$part"
    tar -xf "$inputs/$part.tar" -C "$work/$part"
done
mkdir -m 700 -- "$work/output"
cd "$work/candidate"
browser_rc=0
PYTHONPATH=.:src:tests timeout -k 5s 6m "$BROWSER_ROOT/venv/bin/python" -B -P \
    -m docs.helpers.release_archive_web --archive "$inputs/$archive" --sha256 "$release_sha" \
    --browser "$engine" --noble-browser-root "$BROWSER_ROOT" --output "$work/output" \
    --baseline "$work/keyboard-baseline/src/xgw/ui" \
    --focus-baseline "$work/list-baseline/src/xgw/ui" \
    --source-focus-baseline "$work/dialog-baseline/src/xgw/ui" \
    2>&1 | tee "$work/BROWSER-$engine.log" || browser_rc=$?
printf 'BROWSER_%s RC=%s\n' "$engine" "$browser_rc"
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
test "$browser_rc" -eq 0
~~~

В каждом госте ожидаются `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX` и `SERVED_ASSETS=PASS FILES=8`. Подтвердите прежние проверки клавиатурных вкладок, подсказок, статуса FreePool и фокуса двух списков серверов. Для прежней панели и кандидата ожидаются следующие результаты.

| Метка | Критерий |
| --- | --- |
| `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED` | На прежней панели после замены строки подписки и Escape фокус теряется. |
| `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED` | На прежней панели после замены строки ссылки и отмены фокус теряется. |
| `SOURCE_EDIT_FOCUS=PASS` | Черновик и фокус в редакторе переживают обновление. Escape возвращает фокус к новой кнопке редактирования той же подписки. После следующего опроса кнопка редактирования остаётся в фокусе. При исчезновении подписки отмена удаления возвращает фокус в поле добавления, где он сохраняется после повторного появления строки. |
| `SOURCE_LINK_FOCUS=PASS` | После перестановки строк отмена возвращает фокус к той же ссылке. Следующий опрос сохраняет фокус строки. Фокус в поле добавления сохраняется при удалении строки из очередного снимка. |

Запишите версии Firefox и Chromium, разные `boot_id`, отсутствие POST в новых сценариях и результат проверки черновика. При сбое укажите фактический активный элемент и фазу, в которой он изменился.

## E. Выключение, сохранность кеша и отчёт

Выключите каждого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU до 180 секунд. На хосте для каждого гостя задайте `BROWSER_ENGINE`, `QEMU_RC` и `XGW_SERIAL_LOG`. Сверьте хеши входов после двух выключений. Кеш оставьте локально для следующих прогонов.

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

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-panel-source-dialog-release.md` при любом исходе. Укажите SHA ТЗ, отчёта 22:26 UTC, кандидата, родителя и контрольных ревизий, дайджесты бандла, входов и двух Linux-архивов, размер архива и список изменений полезной нагрузки. Приведите `PIN`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `CACHE`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` и `APPLY=SKIPPED`. Для первой незавершённой фазы укажите причину. Опубликуйте итоговый отчёт с обезличенными результатами.
