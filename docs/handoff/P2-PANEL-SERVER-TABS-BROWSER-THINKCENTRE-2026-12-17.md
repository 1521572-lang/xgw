# ThinkCentre · P2 · Браузерная приёмка клавиатурных вкладок серверов

Закройте фазу `BROWSER` для принятого по Node и Python кандидата `d60bcda8`. Подготовьте Firefox в одноразовой копии Ubuntu 24.04, затем запустите измеримый прогон без сетевого адаптера. Проверьте прежнее поведение стрелки на двух исходных файлах и новое поведение на демо-панели. В Firefox ожидается полный проход, Chromium даёт второе независимое подтверждение. Рабочий шлюз вне этого задания. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/1141d3415e68be8ed6fba91e2e268601856fd5b0/docs/reports/2026-12-17T0955Z_p2-panel-server-tabs.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-server-tabs-browser-2026-12-17-6820d9cd` |
| Предыдущий отчёт очереди | `1141d3415e68be8ed6fba91e2e268601856fd5b0` |
| Проверенный кандидат панели | `d60bcda8d342248fd879460c89db259d92fe3f3d` |
| Кандидат с браузерной проверкой | `6820d9cdd7591788692ef79b95d421b0fddb9303` |
| Родитель и предок бандла | `bc485628bc846b31c47abc61c8bf7863f97b4446` |
| Ветка бандла | `refs/heads/codex/panel-server-tabs-browser-20261217` |
| SHA-256 бандла | `346853c00af5542df0cd24310422fb29d04582e81b2a58d9c09279929a61d434` |
| SHA-256 candidate.tar | `3dd0f9878210e8c3dc9845de06eedda43aed30b33f4f9890659d200a2e05cd82` |
| SHA-256 списка изменённых путей | `55dda15e3178fb876aac870a2f5374ae0363ca99487bd56c95e5c15266b56124` |
| Исходная ревизия двух файлов панели | `3813c835d623d01432e82e911d01905f2371776f` |
| SHA-256 baseline.tar | `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. `baseline.tar` содержит два ресурса веб-панели из родителя исправления, а файлы панели из `candidate.tar` совпадают с принятым кандидатом. Передайте оба tar и `sources.sha256` измеримому гостю на отдельном диске только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=6820d9cdd7591788692ef79b95d421b0fddb9303
parent=bc485628bc846b31c47abc61c8bf7863f97b4446
report=1141d3415e68be8ed6fba91e2e268601856fd5b0
ref=refs/heads/codex/panel-server-tabs-browser-20261217
card=docs/handoff/P2-PANEL-SERVER-TABS-BROWSER-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-server-tabs-browser.bundle
app=d60bcda8d342248fd879460c89db259d92fe3f3d
baseline=3813c835d623d01432e82e911d01905f2371776f
pin_dir=$(mktemp -d /tmp/xgw-panel-tabs-browser-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
for commit in "$parent" "$app" "$baseline"; do
    git cat-file -e "$commit^{commit}" || git fetch --no-tags origin "$commit"
done
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 346853c00af5542df0cd24310422fb29d04582e81b2a58d9c09279929a61d434 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 55dda15e3178fb876aac870a2f5374ae0363ca99487bd56c95e5c15266b56124 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
test "$(cat "$pin_dir/changed-files.txt")" = tests/panel_server_tabs_browser.py
git diff --exit-code "$app" "$code" -- src/xgw/ui/index.html src/xgw/ui/app.js tests/test_panel_reads_web.cjs
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' 3dd0f9878210e8c3dc9845de06eedda43aed30b33f4f9890659d200a2e05cd82 candidate.tar 0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-tabs-browser.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Подготовка браузеров в копии

Запустите только одноразовую копию `noble-panel-tabs-browser.qcow2` с временным сетевым адаптером. В гостевой консоли подтвердите запуск в VM и Ubuntu 24.04 amd64. Проверьте Linux-колесо Playwright 1.66.0 по опубликованной сумме и установите его в отдельный venv. Браузеры загружаются штатной командой Playwright. [Колесо Linux x86_64 на PyPI](https://pypi.org/project/playwright/1.66.0/#playwright-1.66.0-py3-none-manylinux1_x86_64.whl) · [Установка браузеров и библиотек](https://playwright.dev/python/docs/browsers#install-browsers).

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
sudo -n apt-get update
sudo -n apt-get install -y python3-venv
browser_root=$(mktemp -d /var/tmp/xgw-tabs-playwright.XXXXXXXX)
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

## C. Измеримый прогон без сети

В госте задайте `BROWSER_ROOT` на каталог из B, а `XGW_INPUT_DIR` на каталог диска входов. Ведите последовательный журнал с загрузки. Сравнение выполняется на локальной демо-панели с раздельными контекстами браузера и синтетическим ответом списка серверов. Запросы к рабочему шлюзу отсутствуют.

~~~bash
set -euo pipefail
umask 077
[[ "${BROWSER_ROOT:?}" = /* && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
py=$BROWSER_ROOT/venv/bin/python
test -x "$py"
work=$(mktemp -d /var/tmp/xgw-panel-tabs-browser.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for input in candidate baseline; do
    mkdir -m 700 -- "$work/$input"
    tar -xf "$XGW_INPUT_DIR/$input.tar" -C "$work/$input"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
for engine in firefox chromium; do
    result_rc=0
    PYTHONPATH=.:src:tests PLAYWRIGHT_BROWSERS_PATH="$BROWSER_ROOT/browsers" \
        timeout -k 5s 3m "$py" -B -P tests/panel_server_tabs_browser.py \
        --browser "$engine" --baseline "$work/baseline/src/xgw/ui" \
        2>&1 | tee "$work/BROWSER-$engine.log" || result_rc=$?
    printf 'BROWSER_%s RC=%s\n' "$engine" "$result_rc"
done
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Для каждого доступного браузера ожидаются `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES` и `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`. В новой панели проверяются фокус и выбор, имена панелей для средств доступности, Tab и Shift+Tab, Enter и пробел, щелчок мышью и начало GET списка только при активации. Если браузер не загрузился или сценарий завершился ошибкой, сохраните первую диагностику и результат другого браузера. Принятые модульные проверки из предыдущего отчёта повторять не требуется.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-tabs-browser.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-server-tabs-browser.md` при любом исходе. Укажите SHA ТЗ, кандидата, его родителя и исходного изменения панели, SHA-256 бандла и обоих tar. Приведите результаты `PIN`, `IMAGE`, `BROWSER_SETUP`, `PACKAGES`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN` и `APPLY=SKIPPED`. Для незавершённых фаз укажите первую причину.
