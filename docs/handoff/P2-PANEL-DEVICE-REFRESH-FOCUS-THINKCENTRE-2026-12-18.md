# ThinkCentre · P2 · Фокус в списках устройств и записей веб-панели

Опрос состояния заменяет строки устройств и записей, когда меняются данные. Проверьте, что при этом фокус остаётся на том же действии для того же устройства или файла. Если действие исчезло или недоступно, фокус должен перейти к заголовку «Устройства». Если скрылась вся карточка, он переходит к соседнему заголовку «Трафик». Фокус снаружи сохраняется. Проверки используют демо-панель на loopback и два гостя без сети. `APPLY=SKIPPED`.

[Предыдущий отчёт очереди](https://github.com/1521572-lang/xgw/blob/75a1b8714839be473c28b145c545d60a9ba92081/docs/reports/2026-12-18T0147Z_p1-xray-window-pair-pin-r2.md) · [Приёмка фокуса после диалогов](https://github.com/1521572-lang/xgw/blob/9a8b249ae6b9d8486a3e131c0274016ed5f33fac/docs/reports/2026-12-17T2226Z_p2-panel-source-dialog-focus-r3.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-device-refresh-focus-2026-12-18-7a21bb89` |
| Предыдущий отчёт очереди | `75a1b8714839be473c28b145c545d60a9ba92081` |
| Кандидат | `7a21bb893faba3b1a7cbb7588fb9a99f38b3b2cb` |
| Родитель и предок бандла | `e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64` |
| Ветка бандла | `refs/heads/codex/panel-device-refresh-focus-20261218` |
| SHA-256 бандла | `f991da4dd2682d929daeb7a7733431eec1352bf3ac7cc094aa1501cde3ae9658` |
| SHA-256 candidate.tar | `cd385c0bc4dcfaebc75c96b5cb4f217c230af0feb8c2e35a75d660479a20a3e1` |
| SHA-256 device-baseline.tar | `c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753` |
| SHA-256 списка изменённых путей | `5d4045b024d00ed026a6ff5e3cdc68d12297095fd172bc2e905f49e5c4424aa4` |
| Контроль вкладок | `3813c835d623d01432e82e911d01905f2371776f` · `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` |
| Контроль списков серверов | `096cc5a133efba0de550b5d00a6b434d8e923d52` · `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1` |
| Контроль диалогов | `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2` · `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915` |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 browser-base.qcow2 | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` |
| SHA-256 browser-base.json | `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` |

## A. Проверка артефактов и подготовка

На ThinkCentre задайте `TASK_SHA` из NEXT_STEP, `XGW_ACCEPTED_VM_IMAGE` на исходный Noble qcow2, `BROWSER_CACHE_DIR` на сохранённый кеш и `TEST_PY` на абсолютный путь к Python 3 с pytest. Выполните команды обычным пользователем из клона.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
cache=${BROWSER_CACHE_DIR:?Укажите каталог кеша}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && "$cache" = /* ]]
code=7a21bb893faba3b1a7cbb7588fb9a99f38b3b2cb
parent=e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64
report=75a1b8714839be473c28b145c545d60a9ba92081
keyboard=3813c835d623d01432e82e911d01905f2371776f
lists=096cc5a133efba0de550b5d00a6b434d8e923d52
dialogs=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
ref=refs/heads/codex/panel-device-refresh-focus-20261218
card=docs/handoff/P2-PANEL-DEVICE-REFRESH-FOCUS-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p2-panel-device-refresh-focus.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-device-refresh-focus.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$keyboard" "$lists" "$dialogs"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' f991da4dd2682d929daeb7a7733431eec1352bf3ac7cc094aa1501cde3ae9658 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s\n' src/xgw/ui/app.js src/xgw/ui/index.html tests/panel_server_tabs_browser.py |
    diff - "$pin/changed-files.txt"
printf '%s  %s\n' 5d4045b024d00ed026a6ff5e3cdc68d12297095fd172bc2e905f49e5c4424aa4 "$pin/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
ui_archive() {
    git -c tar.umask=0002 archive --format=tar -o "$pin/input/$1.tar" "$2" -- \
        src/xgw/ui/index.html src/xgw/ui/app.js
}
ui_archive device-baseline "$parent"
ui_archive keyboard-baseline "$keyboard"
ui_archive list-baseline "$lists"
ui_archive dialog-baseline "$dialogs"
printf '%s  %s\n' \
    cd385c0bc4dcfaebc75c96b5cb4f217c230af0feb8c2e35a75d660479a20a3e1 candidate.tar \
    c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753 device-baseline.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf keyboard-baseline.tar \
    bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1 list-baseline.tar \
    0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915 dialog-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf 'PIN=PASS\n'
~~~

## B. Контракты и кеш браузеров

Ожидаются 59/59 Node и 341/341 Python. Сохраните коды выхода и продолжите доступные фазы при самостоятельном отказе контракта.

~~~bash
(
    set -euo pipefail
    [[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "$EUID" != 0 ]]
    cd "$pin/candidate"
    node_rc=0
    timeout -k 5s 5m node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
        2>&1 | tee "$pin/NODE.log" || node_rc=$?
    regression_rc=0
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 15m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$pin/REGRESSION.xml" tests/test_panel.py tests/test_zapret2_panel.py \
        2>&1 | tee "$pin/REGRESSION.log" || regression_rc=$?
    printf 'NODE RC=%s\nREGRESSION RC=%s\n' "$node_rc" "$regression_rc"
)
~~~

~~~bash
set -euo pipefail
accepted_sha=b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747
printf '%s  %s\n' "$accepted_sha" "$image" \
    41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8 "$cache/browser-base.qcow2" \
    f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad "$cache/browser-base.json" >"$pin/images.sha256"
sha256sum --strict -c -- "$pin/images.sha256"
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

Запустите `$pin/firefox/trial.qcow2` и `$pin/chromium/trial.qcow2` с `-nic none` и отдельными последовательными журналами по принятой схеме. Подключите диск `$pin/input` с `readonly=on` и смонтируйте его с `ro`. Передайте `BROWSER_ROOT` в оба гостя. При сбое сверки кеша отметьте `CACHE=FAIL` и верните уже полученные результаты.

## C. Прогон Firefox и Chromium

В каждом госте задайте `BROWSER_ENGINE` по имени запуска и `XGW_INPUT_DIR` на каталог с архивами. На старых ресурсах новый сценарий воспроизводит два сброса фокуса. На кандидате проверяются сохранение фокуса после переименования устройства и обновления записи, исчезновение файла и устройства, выключение действия, сохранение внешнего фокуса и исчезновение всей карточки. Прежние сценарии вкладок, подсказок, списка FreePool, подписок и диалогов тоже должны пройти.

~~~bash
set -euo pipefail
umask 077
engine=${BROWSER_ENGINE:?Укажите firefox или chromium}
inputs=${XGW_INPUT_DIR:?Укажите диск с входами}
[[ "$engine" = firefox || "$engine" = chromium ]]
[[ "$EUID" != 0 && "$inputs" = /* && "${BROWSER_ROOT:?}" = /var/tmp/xgw-* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
work=$(mktemp -d /var/tmp/xgw-panel-device-refresh-focus.XXXXXXXX)
for part in candidate device-baseline keyboard-baseline list-baseline dialog-baseline; do
    mkdir -m 700 -- "$work/$part"
    tar -xf "$inputs/$part.tar" -C "$work/$part"
done
cd "$work/candidate"
browser_rc=0
PYTHONPATH=.:src:tests timeout -k 5s 5m "$BROWSER_ROOT/venv/bin/python" -B -P - \
    "$BROWSER_ROOT" --browser "$engine" --baseline "$work/keyboard-baseline/src/xgw/ui" \
    --pool-focus-baseline "$work/list-baseline/src/xgw/ui" \
    --subscription-focus-baseline "$work/list-baseline/src/xgw/ui" \
    --source-focus-baseline "$work/dialog-baseline/src/xgw/ui" \
    --device-focus-baseline "$work/device-baseline/src/xgw/ui" \
    2>&1 <<'PY' | tee "$work/BROWSER-$engine.log" || browser_rc=$?
import os
import runpy
import sys
from pathlib import Path

from docs.helpers.release_archive_web import noble_browser_env

os.environ.update(noble_browser_env(Path(sys.argv.pop(1))))
runpy.run_path("tests/panel_server_tabs_browser.py", run_name="__main__")
PY
printf 'BROWSER_%s RC=%s\n' "$engine" "$browser_rc"
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
test "$browser_rc" -eq 0
~~~

Ожидаются `DEVICE_FOCUS_BASELINE=REPRODUCED` и `DEVICE_FOCUS=PASS` в обоих гостях. Укажите версии браузеров, отдельные `boot_id`, результат каждого сценария и отсутствие POST. При сбое запишите фактический элемент в фокусе и действие непосредственно перед сбоем.

## D. Выключение и отчёт

Выключите каждого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU до 180 секунд. На хосте задайте `BROWSER_ENGINE`, `QEMU_RC` и `XGW_SERIAL_LOG` для каждого гостя.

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
sha256sum --strict -c -- "$pin/images.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
~~~

Опубликуйте `docs/reports/<UTC>_p2-panel-device-refresh-focus.md` для любого исхода. Приведите SHA ТЗ, предыдущего отчёта, кандидата, родителя и бандла, результаты `PIN`, `NODE`, `REGRESSION`, `CACHE`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` и `APPLY=SKIPPED`. Сохраните обезличенный результат и удалите временные файлы. Браузерный кеш оставьте локально для следующих прогонов.
