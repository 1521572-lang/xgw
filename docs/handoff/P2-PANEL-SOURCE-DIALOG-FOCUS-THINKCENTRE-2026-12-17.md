# ThinkCentre · P2 · Фокус после диалогов подписок и ссылок

В списках «Подписки» обычный опрос состояния может заменить кнопку под открытым диалогом. Воспроизведите потерю фокуса на принятой панели `9607f12a`. На кандидате проверьте возврат к тому же действию после обновления или переупорядочивания, сохранение черновика и переход в поле добавления, если действие исчезло. Проверьте прежние сценарии веб-панели в Firefox и Chromium. Все операции используйте на локальной демо-панели. Для рабочего шлюза `APPLY=SKIPPED`.

[Рекомендации W3C по фокусу в диалогах](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) · [Принятый прогон с браузерным кешем](https://github.com/1521572-lang/xgw/blob/4a2878733662868cad702268e7b4ff792c6e1e8f/docs/reports/2026-12-17T2035Z_p2-noble-release-web.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-source-dialog-focus-2026-12-17-2766f2e9` |
| Предыдущий отчёт очереди | `4a2878733662868cad702268e7b4ff792c6e1e8f` |
| Кандидат | `2766f2e96dc5afaa1b80353c14967c168453fab9` |
| Родитель и предок бандла | `6c50e8372f42332392211fddb50f4923554d2e45` |
| Ветка бандла | `refs/heads/codex/panel-source-dialog-focus-20261217` |
| SHA-256 бандла | `7212f01b7239c8a294b45159bff1a2c248656aa42948de2a793b8788463fbaba` |
| SHA-256 candidate.tar | `e864dfef82fccfad04643a7919690d4fc2a9320237e41936aa856d0101839818` |
| SHA-256 списка изменённых путей | `1f712dfde9feeb0fa8ee0718a2c02497e7175d8248e75cd4a22af2f19bb456a5` |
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
code=2766f2e96dc5afaa1b80353c14967c168453fab9
parent=6c50e8372f42332392211fddb50f4923554d2e45
report=4a2878733662868cad702268e7b4ff792c6e1e8f
dialog_baseline=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
keyboard_baseline=3813c835d623d01432e82e911d01905f2371776f
list_baseline=096cc5a133efba0de550b5d00a6b434d8e923d52
ref=refs/heads/codex/panel-source-dialog-focus-20261217
card=docs/handoff/P2-PANEL-SOURCE-DIALOG-FOCUS-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-source-dialog-focus.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-source-dialog-focus.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git fetch --no-tags origin "$task"
for revision in "$parent" "$dialog_baseline" "$keyboard_baseline" "$list_baseline"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' 7212f01b7239c8a294b45159bff1a2c248656aa42948de2a793b8788463fbaba "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s  %s\n' 1f712dfde9feeb0fa8ee0718a2c02497e7175d8248e75cd4a22af2f19bb456a5 "$pin/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$dialog_baseline" "$parent" -- src/xgw/ui
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/dialog-baseline.tar" "$dialog_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/keyboard-baseline.tar" "$keyboard_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/list-baseline.tar" "$list_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' e864dfef82fccfad04643a7919690d4fc2a9320237e41936aa856d0101839818 candidate.tar \
    0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915 dialog-baseline.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf keyboard-baseline.tar \
    bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1 list-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf 'PIN=PASS WORK=%s\n' "$pin"
~~~

## B. Контракты и изолированные гости

На хосте задайте `TEST_PY` на абсолютный путь к Python 3 с pytest. Ожидаются 54/54 Node и 341/341 Python. Сохраните коды выхода и продолжите доступные фазы при самостоятельном отказе контракта.

~~~bash
(
    set -euo pipefail
    [[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "$EUID" != 0 ]]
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
work=$(mktemp -d /var/tmp/xgw-panel-source-dialog-focus.XXXXXXXX)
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

В обоих браузерах ожидаются прежние проверки клавиатурных вкладок, подсказок, списка FreePool и фокуса двух списков серверов, а также следующие результаты.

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

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-source-dialog-focus.md` при любом исходе. Укажите SHA ТЗ, отчёта 20:35 UTC, кандидата, родителя и контрольных ревизий, дайджесты бандла и входов. Приведите `PIN`, `NODE`, `REGRESSION`, `CACHE`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` и `APPLY=SKIPPED`. Для первой незавершённой фазы укажите причину. Опубликуйте итоговый отчёт с обезличенными результатами.
