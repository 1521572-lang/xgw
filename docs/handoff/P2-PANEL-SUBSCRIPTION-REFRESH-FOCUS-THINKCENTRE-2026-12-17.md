# ThinkCentre · P2 · Фокус при обновлении серверов подписок

Проверьте фокус в списке серверов подписок при фоновом обновлении. Изменение приоритета в пришедшем снимке должно обновить значение и сохранить фокус на том же элементе. Когда элемент исчезает, фокус должен вернуться на вкладку «Подписки». Сохраните проверки фокуса FreePool, которые используют тот же механизм. Браузеры работают только с локальной демо-панелью. [Приёмка фокуса FreePool](https://github.com/1521572-lang/xgw/blob/2a58083c7818c5efa1f8d1997b913ea805bc8c1b/docs/reports/2026-12-17T1753Z_p2-panel-freepool-refresh-focus.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-subscription-refresh-focus-2026-12-17-2e945035` |
| Предыдущий отчёт очереди | `2a58083c7818c5efa1f8d1997b913ea805bc8c1b` |
| Кандидат | `2e945035091d318b6206da5da97a7527827a8ad1` |
| Родитель и предок бандла | `3ff26cc05ffc633acfeca6c3e28349dfb934c939` |
| Ветка бандла | `refs/heads/codex/panel-subscription-refresh-focus-20261217` |
| SHA-256 бандла | `5a31b3975ec027dda90b94ef76a8adeaf8e64526f06e22a66afa2976d81c43e8` |
| SHA-256 candidate.tar | `a51c6650f09a31edaf271a2b8514a2171a5dd9840eea8665f1fb9e5509297b1b` |
| SHA-256 parent.tar (только HTML и JS) | `8f76939d63c67c22021ae206d3547b5d6da532a1541082ff37d35c15fc59ff1c` |
| SHA-256 списка изменённых путей | `1f712dfde9feeb0fa8ee0718a2c02497e7175d8248e75cd4a22af2f19bb456a5` |
| Контрольная версия клавиатурных вкладок | `3813c835d623d01432e82e911d01905f2371776f` |
| SHA-256 keyboard-baseline.tar | `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `parent.tar`, `keyboard-baseline.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=2e945035091d318b6206da5da97a7527827a8ad1
parent=3ff26cc05ffc633acfeca6c3e28349dfb934c939
report=2a58083c7818c5efa1f8d1997b913ea805bc8c1b
ref=refs/heads/codex/panel-subscription-refresh-focus-20261217
card=docs/handoff/P2-PANEL-SUBSCRIPTION-REFRESH-FOCUS-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-subscription-refresh-focus.bundle
pin_dir=$(mktemp -d /tmp/xgw-panel-subscription-refresh-focus-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 5a31b3975ec027dda90b94ef76a8adeaf8e64526f06e22a66afa2976d81c43e8 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 1f712dfde9feeb0fa8ee0718a2c02497e7175d8248e75cd4a22af2f19bb456a5 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/parent.tar" "$parent" \
    src/xgw/ui/index.html src/xgw/ui/app.js
keyboard_baseline=3813c835d623d01432e82e911d01905f2371776f
git cat-file -e "$keyboard_baseline^{commit}" || git fetch --no-tags origin "$keyboard_baseline"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/keyboard-baseline.tar" "$keyboard_baseline" \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' a51c6650f09a31edaf271a2b8514a2171a5dd9840eea8665f1fb9e5509297b1b candidate.tar \
    8f76939d63c67c22021ae206d3547b5d6da532a1541082ff37d35c15fc59ff1c parent.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf keyboard-baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-subscription-refresh-focus.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Изменены `src/xgw/ui/app.js` и `tests/panel_server_tabs_browser.py`. Архив родителя содержит два ресурса для контрольного прогона до исправления. В нём уже есть принятый фокус FreePool.

## B. Подготовка браузеров в копии

Запустите только одноразовую копию `noble-panel-subscription-refresh-focus.qcow2` с временным сетевым адаптером. В гостевой консоли подтвердите запуск в VM и Ubuntu 24.04 amd64. Проверьте Linux-колесо Playwright 1.66.0 по опубликованной сумме и установите его в отдельный venv. Браузеры загружаются штатной командой Playwright. [Колесо Linux x86_64 на PyPI](https://pypi.org/project/playwright/1.66.0/#playwright-1.66.0-py3-none-manylinux1_x86_64.whl) · [Установка браузеров и библиотек](https://playwright.dev/python/docs/browsers#install-browsers).

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
sudo -n apt-get update
sudo -n apt-get install -y python3-venv
browser_root=$(mktemp -d /var/tmp/xgw-subs-focus-playwright.XXXXXXXX)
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

## C. Сценарии веб-панели в госте

На диске входов задайте XGW_INPUT_DIR и абсолютный TEST_PY. Для браузеров добавьте BROWSER_ROOT из B. Если браузеры недоступны, выполните Node и Python, а BROWSER укажите с причиной. На кандидате ожидаются 54 успешные проверки Node и 341 проверка Python. Родительская веб-панель проверяется в отдельном контексте обоих браузеров, для прежней клавиатурной проверки используется отдельный архив `keyboard-baseline.tar`.


~~~bash
set -euo pipefail
umask 077
[[ "§{XGW_INPUT_DIR:?}" = /* && "§{TEST_PY:?}" = /* && -x "$TEST_PY" && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "§{#interfaces[@]}" -eq 1 && "§{interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-panel-subscription-refresh-focus.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for input in candidate parent keyboard-baseline; do
    mkdir -m 700 -- "$work/$input"
    tar -xf "$XGW_INPUT_DIR/$input.tar" -C "$work/$input"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
node_rc=0
timeout -k 5s 5m node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
    2>&1 | tee "$work/NODE.log" || node_rc=$?
printf 'NODE RC=%s\n' "$node_rc"

regression_rc=0
PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 15m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
    -ra --tb=short --junitxml="$work/REGRESSION.xml" tests/test_panel.py tests/test_zapret2_panel.py \
    2>&1 | tee "$work/REGRESSION.log" || regression_rc=$?
printf 'REGRESSION RC=%s\n' "$regression_rc"

if [[ "§{BROWSER_ROOT:-}" = /* && -x "$BROWSER_ROOT/venv/bin/python" ]]; then
    for engine in firefox chromium; do
        result_rc=0
        PYTHONPATH=.:src:tests PLAYWRIGHT_BROWSERS_PATH="$BROWSER_ROOT/browsers" \
            timeout -k 5s 3m "$BROWSER_ROOT/venv/bin/python" -B -P \
            tests/panel_server_tabs_browser.py --browser "$engine" \
            --baseline "$work/keyboard-baseline/src/xgw/ui" \
            --subscription-focus-baseline "$work/parent/src/xgw/ui" \
            2>&1 | tee "$work/BROWSER-$engine.log" || result_rc=$?
        printf 'BROWSER_%s RC=%s\n' "$engine" "$result_rc"
    done
else
    printf 'BROWSER=BLOCKED browser-venv\n'
fi
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

В обоих браузерах ожидаются `SUBS_FOCUS_BASELINE=REPRODUCED` и `SUBS_FOCUS=PASS SAME_CONTROL=PASS FALLBACK=PASS NO_WRITES=PASS`. Подтвердите прежние метки клавиатурных вкладок и подсказок, `POOL_STATUS` и `POOL_FOCUS`, включая сохранение внешнего фокуса. Для сценария подписок проверьте отсутствие запросов списка FreePool и POST. Для первой незавершённой проверки укажите элемент и значение фокуса.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-subscription-refresh-focus.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-subscription-refresh-focus.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и клавиатурного контроля, SHA-256 входов, PIN, IMAGE, PACKAGES, NODE, REGRESSION, FIREFOX, CHROMIUM, SHUTDOWN и APPLY=SKIPPED. Для первой незавершённой фазы укажите причину.
