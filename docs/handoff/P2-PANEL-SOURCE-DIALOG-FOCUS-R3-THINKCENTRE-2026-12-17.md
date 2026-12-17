# ThinkCentre · P2 · Повторная проверка фокуса после закрытия диалогов

В прогоне R2 Chromium прошёл оба сценария. Firefox после отмены удаления исчезнувшей подписки ещё удерживал фокус на кнопке закрытого диалога во время вызова `setTimeout(0)`. Кандидат разрешает возврат фокуса, когда активный элемент принадлежит именно этому закрытому диалогу. Проверьте прежний отказ в Node и повторите браузерный блок, включая проверку фокуса после следующего опроса состояния. Для рабочего шлюза `APPLY=SKIPPED`.

[Рекомендации W3C по фокусу в диалогах](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) · [Отчёт повторного прогона R2](https://github.com/1521572-lang/xgw/blob/a507047186d0374e66fa962c724c4f1237049fbc/docs/reports/2026-12-17T2148Z_p2-panel-source-dialog-focus-r2.md) · [Закрытие диалога в HTML Standard](https://html.spec.whatwg.org/multipage/interactive-elements.html#close-the-dialog).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-source-dialog-focus-r3-2026-12-17-45e83582` |
| Предыдущий отчёт очереди | `a507047186d0374e66fa962c724c4f1237049fbc` |
| Кандидат | `45e835821df3c0a24a3b0539a5b5785aa8299bff` |
| Родитель и предок бандла | `175867d125d691ca5f9fc0794d277e363b07cb38` |
| SHA-256 parent-app.tar | `db04a748f25a73fe168a4eaa0495bfd63e70f786f2818308dbc177d4fc35695a` |
| Ветка бандла | `refs/heads/codex/panel-source-dialog-focus-r3-20261217` |
| SHA-256 бандла | `429c819b18f3e60eda2bc5402f219a9847255a3e9700fc12490cc410f42c7aa1` |
| SHA-256 candidate.tar | `e22a3fc46ac2a386da1e934ee520809f828336d64e893d1d2745d2ac1d433eda` |
| SHA-256 списка изменённых путей | `5dbaf1e0b3d67ffe12ad169f01b11b94e3fb914475964d9e25083abba4a5beba` |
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
code=45e835821df3c0a24a3b0539a5b5785aa8299bff
parent=175867d125d691ca5f9fc0794d277e363b07cb38
failed=b89852d7f7b3519d35a051744872c12e5eae6615
report=a507047186d0374e66fa962c724c4f1237049fbc
dialog_baseline=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
keyboard_baseline=3813c835d623d01432e82e911d01905f2371776f
list_baseline=096cc5a133efba0de550b5d00a6b434d8e923d52
ref=refs/heads/codex/panel-source-dialog-focus-r3-20261217
card=docs/handoff/P2-PANEL-SOURCE-DIALOG-FOCUS-R3-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-source-dialog-focus-r3.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-source-dialog-focus-r3.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git fetch --no-tags origin "$task"
for revision in "$parent" "$failed" "$dialog_baseline" "$keyboard_baseline" "$list_baseline"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' 429c819b18f3e60eda2bc5402f219a9847255a3e9700fc12490cc410f42c7aa1 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s  %s\n' 5dbaf1e0b3d67ffe12ad169f01b11b94e3fb914475964d9e25083abba4a5beba "$pin/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$failed" "$parent" -- \
    src/xgw/ui/app.js tests/test_panel_reads_web.cjs tests/panel_server_tabs_browser.py
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent-app.tar" "$parent" src/xgw/ui/app.js
printf '%s  %s\n' db04a748f25a73fe168a4eaa0495bfd63e70f786f2818308dbc177d4fc35695a "$pin/parent-app.tar" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin/input/dialog-baseline.tar" "$dialog_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/keyboard-baseline.tar" "$keyboard_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/list-baseline.tar" "$list_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' e22a3fc46ac2a386da1e934ee520809f828336d64e893d1d2745d2ac1d433eda candidate.tar \
    0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915 dialog-baseline.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf keyboard-baseline.tar \
    bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1 list-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf 'PIN=PASS WORK=%s\n' "$pin"
~~~

## B. Контракты и изолированные гости

На хосте задайте `TEST_PY` на абсолютный путь к Python 3 с pytest. В фазе `NODE_BASELINE` используйте новый тест с JavaScript из родителя. Ожидаются два отказа из пяти. В первом фокус ещё в закрытом редакторе и кнопка подписки заменена. Во втором фокус ещё в закрытом подтверждении и кнопка подписки исчезла. Три остальных сценария должны пройти. На кандидате ожидаются 59/59 Node и 341/341 Python. Сохраните коды выхода и продолжите доступные фазы при самостоятельном отказе контракта.

~~~bash
(
    set -euo pipefail
    [[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "$EUID" != 0 ]]
    mkdir -m 700 -p -- "$pin/parent-check/tests"
    tar -xf "$pin/parent-app.tar" -C "$pin/parent-check"
    cp -- "$pin/candidate/tests/test_panel_reads_web.cjs" "$pin/parent-check/tests/"
    baseline_rc=0
    timeout -k 5s 90s node --test --test-name-pattern '^subscription dialog focus:' \
        "$pin/parent-check/tests/test_panel_reads_web.cjs" \
        2>&1 | tee "$pin/NODE_BASELINE.log" || baseline_rc=$?
    printf 'NODE_BASELINE RC=%s\n' "$baseline_rc"
    cd "$pin/candidate"
    node_rc=0
    timeout -k 5s 5m node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
        2>&1 | tee "$pin/NODE.log" || node_rc=$?
    printf 'NODE RC=%s\n' "$node_rc"
    regression_rc=0
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 15m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$pin/REGRESSION.xml" tests/test_panel.py tests/test_zapret2_panel.py \
        2>&1 | tee "$pin/REGRESSION.log" || regression_rc=$?
    printf 'REGRESSION RC=%s\n' "$regression_rc"
)
~~~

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

## C. Браузерная проверка

В консоли каждого гостя задайте `BROWSER_ENGINE` по имени запуска и `XGW_INPUT_DIR` на каталог с четырьмя tar. Команды выполняются обычным пользователем, которому принадлежит браузерное окружение.

~~~bash
set -euo pipefail
umask 077
engine=${BROWSER_ENGINE:?Укажите firefox или chromium}
inputs=${XGW_INPUT_DIR:?Укажите диск с входами}
[[ "$engine" = firefox || "$engine" = chromium ]]
[[ "$EUID" != 0 && "$inputs" = /* && "${BROWSER_ROOT:?}" = /var/tmp/xgw-* ]]
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
work=$(mktemp -d /var/tmp/xgw-panel-source-dialog-focus-r3.XXXXXXXX)
for part in candidate dialog-baseline keyboard-baseline list-baseline; do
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

В обоих браузерах ожидаются прежние проверки клавиатурных вкладок, подсказок, списка FreePool и фокуса двух списков серверов. В Firefox отдельно подтвердите отмену удаления исчезнувшей подписки и последующий опрос состояния. В Chromium повторите оба сценария диалогов, чтобы подтвердить результат R2. Для прежней панели и кандидата ожидаются следующие результаты.

| Метка | Критерий |
| --- | --- |
| `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED` | На прежней панели после замены строки подписки и Escape фокус теряется. |
| `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED` | На прежней панели после замены строки ссылки и отмены фокус теряется. |
| `SOURCE_EDIT_FOCUS=PASS` | Черновик и фокус в редакторе переживают обновление. Escape возвращает фокус к новой кнопке редактирования той же подписки. После следующего опроса кнопка редактирования остаётся в фокусе. При исчезновении подписки отмена удаления возвращает фокус в поле добавления, где он сохраняется после повторного появления строки. |
| `SOURCE_LINK_FOCUS=PASS` | После перестановки строк отмена возвращает фокус к той же ссылке. Следующий опрос сохраняет фокус строки. Фокус в поле добавления сохраняется при удалении строки из очередного снимка. |

Запишите версии Firefox и Chromium, разные `boot_id`, отсутствие POST в новых сценариях и результат проверки черновика. При сбое укажите фактический активный элемент и фазу, в которой он изменился.

## D. Выключение, сохранность кеша и отчёт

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
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-source-dialog-focus-r3.md` при любом исходе. Укажите SHA ТЗ, отчёта 21:48 UTC, кандидата, родителя и контрольных ревизий, дайджесты бандла и входов. Приведите `PIN`, `NODE_BASELINE`, `NODE`, `REGRESSION`, `CACHE`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` и `APPLY=SKIPPED`. Для первой незавершённой фазы укажите причину. Опубликуйте итоговый отчёт с обезличенными результатами.
