# ThinkCentre · P2 · Статус чтения списка FreePool в веб-панели

Проверьте отображение сбоя чтения `/api/pool`. При первом сбое видна причина и информация о повторе. Если обновление ранее загруженного списка не удалось, старые строки остаются с пометкой. Ошибка сбрасывается при успешном чтении или смене области запроса. Успешный пустой ответ показывает отдельное состояние. Проверки браузера работают с демо-панелью на loopback.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-freepool-read-status-2026-12-17-37ba586d` |
| Предыдущий отчёт очереди | `210586f45de2eb170e2b9abae744c4dbbfff8551` |
| Кандидат | `37ba586dd9404269470a6a67161d11b6f1c13bd5` |
| Родитель и предок бандла | `b9ef072c269fcc74dd3701de8dfc5256cf9ea4e4` |
| Ветка бандла | `refs/heads/codex/panel-freepool-read-status-20261217` |
| SHA-256 бандла | `f99d650413ef12e02a3ba00d74621297c73f31dc08e8ea02280c3d6012391252` |
| SHA-256 candidate.tar | `970cfafaf3e85af9f265222602380763094911080f80ec1db2f53029bb151597` |
| SHA-256 parent.tar | `5389b4b0b31a4682aedada7d899a066e0642f09dfc12395e28e4026c94d7885e` |
| SHA-256 списка изменённых путей | `b072d8e32c8bfe1bc3b7f598fb8b5ed4cd0ed77d7e769f71eccc520692a89da3` |
| Контрольная версия клавиатурных вкладок | `bc485628bc846b31c47abc61c8bf7863f97b4446` |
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
code=37ba586dd9404269470a6a67161d11b6f1c13bd5
parent=b9ef072c269fcc74dd3701de8dfc5256cf9ea4e4
report=210586f45de2eb170e2b9abae744c4dbbfff8551
ref=refs/heads/codex/panel-freepool-read-status-20261217
card=docs/handoff/P2-PANEL-FREEPOOL-READ-STATUS-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-freepool-read-status.bundle
pin_dir=$(mktemp -d /tmp/xgw-panel-freepool-read-status-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' f99d650413ef12e02a3ba00d74621297c73f31dc08e8ea02280c3d6012391252 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' b072d8e32c8bfe1bc3b7f598fb8b5ed4cd0ed77d7e769f71eccc520692a89da3 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/parent.tar" "$parent"
keyboard_baseline=bc485628bc846b31c47abc61c8bf7863f97b4446
git cat-file -e "$keyboard_baseline^{commit}" || git fetch --no-tags origin "$keyboard_baseline"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/keyboard-baseline.tar" "$keyboard_baseline" \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' 970cfafaf3e85af9f265222602380763094911080f80ec1db2f53029bb151597 candidate.tar \
    5389b4b0b31a4682aedada7d899a066e0642f09dfc12395e28e4026c94d7885e parent.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf keyboard-baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-freepool-read-status.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Изменены `src/xgw/ui/app.js`, `src/xgw/ui/index.html`, `tests/panel_server_tabs_browser.py` и `tests/test_panel_reads_web.cjs`.

## B. Подготовка браузеров в копии

Запустите только одноразовую копию `noble-panel-freepool-read-status.qcow2` с временным сетевым адаптером. В гостевой консоли подтвердите запуск в VM и Ubuntu 24.04 amd64. Проверьте Linux-колесо Playwright 1.66.0 по опубликованной сумме и установите его в отдельный venv. Браузеры загружаются штатной командой Playwright. [Колесо Linux x86_64 на PyPI](https://pypi.org/project/playwright/1.66.0/#playwright-1.66.0-py3-none-manylinux1_x86_64.whl) · [Установка браузеров и библиотек](https://playwright.dev/python/docs/browsers#install-browsers).

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
sudo -n apt-get update
sudo -n apt-get install -y python3-venv
browser_root=$(mktemp -d /var/tmp/xgw-pool-read-playwright.XXXXXXXX)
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

На диске входов задайте XGW_INPUT_DIR и абсолютный TEST_PY. Для браузеров добавьте BROWSER_ROOT из B. Если браузеры недоступны, выполните Node и Python, а BROWSER укажите с причиной. Родитель проверяется тремя обновлёнными контрактами Node. Они должны показать отсутствие нового сообщения. На кандидате ожидаются 54 успешные проверки Node и 341 проверка Python.


~~~bash
set -euo pipefail
umask 077
[[ "§{XGW_INPUT_DIR:?}" = /* && "§{TEST_PY:?}" = /* && -x "$TEST_PY" && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "§{#interfaces[@]}" -eq 1 && "§{interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-panel-freepool-read-status.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for input in candidate parent keyboard-baseline; do
    mkdir -m 700 -- "$work/$input"
    tar -xf "$XGW_INPUT_DIR/$input.tar" -C "$work/$input"
done
cp -- "$work/candidate/tests/test_panel_reads_web.cjs" "$work/parent/tests/test_panel_reads_web.cjs"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
base_rc=0
(
    cd "$work/parent"
    timeout -k 5s 3m node --test \
        --test-name-pattern='a list without a summary timestamp|a pool read failure keeps|the pool status clears' \
        tests/test_panel_reads_web.cjs
) 2>&1 | tee "$work/BASELINE.log" || base_rc=$?
printf 'BASELINE RC=%s\n' "$base_rc"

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
            2>&1 | tee "$work/BROWSER-$engine.log" || result_rc=$?
        printf 'BROWSER_%s RC=%s\n' "$engine" "$result_rc"
    done
else
    printf 'BROWSER=BLOCKED browser-venv\n'
fi
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Для каждого браузера ожидаются прежние проверки вкладок и подсказок и `POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`. Подтвердите два GET списка: первый со статусом 503, второй с успешным пустым списком, без потери фокуса и без POST. Сохранение старых строк, смену региона после ошибки и сброс при выключении FreePool проверяют контракты Node.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-freepool-read-status.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-freepool-read-status.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и контроля клавиатуры, SHA-256 входов, PIN, IMAGE, PACKAGES, BASELINE, NODE, REGRESSION, FIREFOX, CHROMIUM, SHUTDOWN и APPLY=SKIPPED. Для первой незавершённой фазы укажите причину.
