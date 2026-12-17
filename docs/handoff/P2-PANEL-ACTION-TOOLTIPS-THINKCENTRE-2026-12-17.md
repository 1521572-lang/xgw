# ThinkCentre · P2 · Всплывающие подсказки для действий веб-панели

Проверьте подсказки для пяти действий на демо-панели: обновление подписок, проверка запасных, замер скорости, проверка сети и возврат автовыбора. Подсказка появляется при наведении и фокусе, закрывается по Escape и сохраняется при переходе указателя на её текст. Сообщения о ходе операций доступны в прежних областях статуса. Повторите уже принятую проверку вкладок в тех же браузерных запусках. [Приёмка вкладок](https://github.com/1521572-lang/xgw/blob/00c983d80ee7bd15a85484928354d17306dde342/docs/reports/2026-12-17T1035Z_p2-panel-server-tabs-browser.md) · [Критерий WAI для подсказок](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-action-tooltips-2026-12-17-b2974c1c` |
| Предыдущий отчёт очереди | `00c983d80ee7bd15a85484928354d17306dde342` |
| Кандидат | `b2974c1cbd52cba1036a34c55c032113a461274e` |
| Родитель и предок бандла | `8531e41c6d0ea1745b26f40375789fd1450d0155` |
| Ветка бандла | `refs/heads/codex/panel-action-tooltips-20261217` |
| SHA-256 бандла | `e18c747fcc45b6308f153e4707b94330f1aa58e5305d04a00ff44226e489ebe2` |
| SHA-256 candidate.tar | `c64050b623be484acde1c5af8a8c903f10001b5220705218161757820b7dd5cb` |
| SHA-256 списка изменённых путей | `510ff79521f63cd5205dd2723aa6129e1bbf5f6e5ee077cb7292d4976b6dc673` |
| Исходная ревизия двух файлов панели | `3813c835d623d01432e82e911d01905f2371776f` |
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
code=b2974c1cbd52cba1036a34c55c032113a461274e
parent=8531e41c6d0ea1745b26f40375789fd1450d0155
report=00c983d80ee7bd15a85484928354d17306dde342
ref=refs/heads/codex/panel-action-tooltips-20261217
card=docs/handoff/P2-PANEL-ACTION-TOOLTIPS-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-action-tooltips.bundle
baseline=3813c835d623d01432e82e911d01905f2371776f
pin_dir=$(mktemp -d /tmp/xgw-panel-tooltips-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
for commit in "$parent" "$baseline"; do
    git cat-file -e "$commit^{commit}" || git fetch --no-tags origin "$commit"
done
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' e18c747fcc45b6308f153e4707b94330f1aa58e5305d04a00ff44226e489ebe2 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 510ff79521f63cd5205dd2723aa6129e1bbf5f6e5ee077cb7292d4976b6dc673 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' c64050b623be484acde1c5af8a8c903f10001b5220705218161757820b7dd5cb candidate.tar 0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-tooltips.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `src/xgw/ui/app.css`, `src/xgw/ui/app.js`, `src/xgw/ui/index.html` и `tests/panel_server_tabs_browser.py`.

## B. Подготовка браузеров в копии

Запустите только одноразовую копию `noble-panel-tooltips.qcow2` с временным сетевым адаптером. В гостевой консоли подтвердите запуск в VM и Ubuntu 24.04 amd64. Проверьте Linux-колесо Playwright 1.66.0 по опубликованной сумме и установите его в отдельный venv. Браузеры загружаются штатной командой Playwright. [Колесо Linux x86_64 на PyPI](https://pypi.org/project/playwright/1.66.0/#playwright-1.66.0-py3-none-manylinux1_x86_64.whl) · [Установка браузеров и библиотек](https://playwright.dev/python/docs/browsers#install-browsers).

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
sudo -n apt-get update
sudo -n apt-get install -y python3-venv
browser_root=$(mktemp -d /var/tmp/xgw-tooltips-playwright.XXXXXXXX)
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

В госте задайте `BROWSER_ROOT` на каталог из B, `TEST_PY` на имеющийся Python 3.12 с pytest и `XGW_INPUT_DIR` на каталог диска входов. Ведите последовательный журнал с загрузки. Сравнение выполняется на локальной демо-панели с раздельными контекстами браузера и синтетическим ответом списка серверов. Запросы к рабочему шлюзу отсутствуют.

~~~bash
set -euo pipefail
umask 077
[[ "${BROWSER_ROOT:?}" = /* && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
py=$BROWSER_ROOT/venv/bin/python
test -x "$py"
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
work=$(mktemp -d /var/tmp/xgw-panel-tooltips.XXXXXXXX)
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
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Для каждого доступного браузера ожидаются три маркера: `BASELINE=REPRODUCED`, `CANDIDATE=PASS` и `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`. Подтвердите показ подсказки при фокусе, доступное описание кнопки, сохранение области статуса и закрытие по Escape без потери фокуса. При наведении перейдите на текст подсказки и подтвердите, что она остаётся видимой. Проверьте скрытое действие «Автовыбор» и отсутствие запросов при открытии подсказок. Ожидаются 53 проверки NODE и 341 проверка REGRESSION. При недоступности браузера сохраните диагностику и выполните остальные проверки.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-tooltips.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-action-tooltips.md` при любом исходе. Укажите SHA ТЗ, кандидата, его родителя и базовой ревизии, SHA-256 бандла и обоих tar. Приведите результаты `PIN`, `IMAGE`, `BROWSER_SETUP`, `PACKAGES`, `FIREFOX`, `CHROMIUM`, `NODE`, `REGRESSION`, `SHUTDOWN` и `APPLY=SKIPPED`. Для незавершённых фаз укажите первую причину.
