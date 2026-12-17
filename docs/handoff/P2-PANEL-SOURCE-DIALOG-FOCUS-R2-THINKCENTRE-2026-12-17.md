# ThinkCentre · P2 · Повторная проверка фокуса после закрытия диалогов

В первом прогоне `2766f2e9` Firefox прошёл оба сценария, а Chromium потерял фокус после Escape. Во время `close` активным ещё оставался элемент закрытого редактора. Кандидат переносит возврат фокуса в следующий цикл обработки событий и повторно проверяет текущий фокус и состояние диалога. Воспроизведите отказ на родителе в Node и повторите весь браузерный блок на локальной демо-панели. Для рабочего шлюза `APPLY=SKIPPED`.

[Рекомендации W3C по фокусу в диалогах](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) · [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/f884300743508ca8d7a0797f8e7885040fffb0c5/docs/reports/2026-12-17T2109Z_p2-panel-source-dialog-focus.md) · [Закрытие диалога в HTML Standard](https://html.spec.whatwg.org/multipage/interactive-elements.html#close-the-dialog).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-source-dialog-focus-r2-2026-12-17-b89852d7` |
| Предыдущий отчёт очереди | `f884300743508ca8d7a0797f8e7885040fffb0c5` |
| Кандидат | `b89852d7f7b3519d35a051744872c12e5eae6615` |
| Родитель и предок бандла | `228248124b3bf1b359681d65b9f93760f148df33` |
| SHA-256 parent-app.tar | `34f68e320c03350c818b6955b952d2382110260026f21870758cfea9dd463b0c` |
| Ветка бандла | `refs/heads/codex/panel-source-dialog-focus-r2-20261217` |
| SHA-256 бандла | `caad923bec39b476a2b1dd5d6e47102a19d91e5766d196b400dfeb84e813dd90` |
| SHA-256 candidate.tar | `7b9042d05666f9e5aef5b092928250bcebcbf4b35ae2efd95e4134fe246ea0bb` |
| SHA-256 списка изменённых путей | `dad5e7e4b231e0adb39e21adf89021dd908a6216307db47e04f42b479a4f7eab` |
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
code=b89852d7f7b3519d35a051744872c12e5eae6615
parent=228248124b3bf1b359681d65b9f93760f148df33
failed=2766f2e96dc5afaa1b80353c14967c168453fab9
report=f884300743508ca8d7a0797f8e7885040fffb0c5
dialog_baseline=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
keyboard_baseline=3813c835d623d01432e82e911d01905f2371776f
list_baseline=096cc5a133efba0de550b5d00a6b434d8e923d52
ref=refs/heads/codex/panel-source-dialog-focus-r2-20261217
card=docs/handoff/P2-PANEL-SOURCE-DIALOG-FOCUS-R2-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-source-dialog-focus-r2.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-source-dialog-focus-r2.XXXXXXXX)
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
printf '%s  %s\n' caad923bec39b476a2b1dd5d6e47102a19d91e5766d196b400dfeb84e813dd90 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s  %s\n' dad5e7e4b231e0adb39e21adf89021dd908a6216307db47e04f42b479a4f7eab "$pin/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$failed" "$parent" -- src/xgw/ui/app.js tests/test_panel_reads_web.cjs
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent-app.tar" "$parent" src/xgw/ui/app.js
printf '%s  %s\n' 34f68e320c03350c818b6955b952d2382110260026f21870758cfea9dd463b0c "$pin/parent-app.tar" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin/input/dialog-baseline.tar" "$dialog_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/keyboard-baseline.tar" "$keyboard_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/list-baseline.tar" "$list_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' 7b9042d05666f9e5aef5b092928250bcebcbf4b35ae2efd95e4134fe246ea0bb candidate.tar \
    0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915 dialog-baseline.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf keyboard-baseline.tar \
    bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1 list-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf 'PIN=PASS WORK=%s\n' "$pin"
~~~

## B. Контракты и изолированные гости

На хосте задайте `TEST_PY` на абсолютный путь к Python 3 с pytest. В фазе `NODE_BASELINE` используйте новый тест с JavaScript из родителя. Ожидается один отказ из трёх в сценарии `subscription dialog focus: after native focus clears`. Два сценария защиты фокуса должны пройти. На кандидате ожидаются 57/57 Node и 341/341 Python. Сохраните коды выхода и продолжите доступные фазы при самостоятельном отказе контракта.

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
work=$(mktemp -d /var/tmp/xgw-panel-source-dialog-focus-r2.XXXXXXXX)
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

В обоих браузерах ожидаются прежние проверки клавиатурных вкладок, подсказок, списка FreePool и фокуса двух списков серверов. В Chromium отдельно подтвердите сценарии редактора и ссылки, поскольку в первом прогоне браузер остановился до сценария ссылки. Для прежней панели и кандидата ожидаются следующие результаты.

| Метка | Критерий |
| --- | --- |
| `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED` | На прежней панели после замены строки подписки и Escape фокус теряется. |
| `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED` | На прежней панели после замены строки ссылки и отмены фокус теряется. |
| `SOURCE_EDIT_FOCUS=PASS` | Черновик и фокус в редакторе переживают обновление. Escape возвращает фокус к новой кнопке редактирования той же подписки. При исчезновении подписки отмена удаления возвращает фокус в поле добавления. |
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

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-source-dialog-focus-r2.md` при любом исходе. Укажите SHA ТЗ, отчёта 21:09 UTC, кандидата, родителя и контрольных ревизий, дайджесты бандла и входов. Приведите `PIN`, `NODE_BASELINE`, `NODE`, `REGRESSION`, `CACHE`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` и `APPLY=SKIPPED`. Для первой незавершённой фазы укажите причину. Опубликуйте итоговый отчёт с обезличенными результатами.
