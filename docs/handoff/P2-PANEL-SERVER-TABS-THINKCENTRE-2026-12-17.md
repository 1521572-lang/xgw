# ThinkCentre · P2 · Клавиатурная навигация вкладок серверов веб-панели

Проверьте вкладки «Подписки» и «Бесплатные серверы». Стрелки влево и вправо, Home и End перемещают фокус. Enter и пробел открывают выбранную вкладку, как щелчок мышью. До активации остаются прежняя панель, прежний выбор и прежние запросы. Tab переводит фокус к содержимому открытой панели. Установка на шлюз вне этого задания. [Паттерн вкладок WAI-ARIA](https://www.w3.org/WAI/ARIA/apg/patterns/tabs/).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-server-tabs-2026-12-17-d60bcda8` |
| Предыдущий отчёт очереди | `c2446d47cd57dc88d1c65b947a60d385236e0f48` |
| Кандидат | `d60bcda8d342248fd879460c89db259d92fe3f3d` |
| Родитель и предок бандла | `3813c835d623d01432e82e911d01905f2371776f` |
| Ветка бандла | `refs/heads/codex/panel-server-tabs-20261217` |
| SHA-256 бандла | `67129c842b6e21c3d447398ebe83d1ad99d967ab279dfc87095ce575eabfa5fd` |
| SHA-256 candidate.tar | `c8fb7ff315351e969349fca5cb32f02f55287318a896e679d82cd6d8c541bb53` |
| SHA-256 списка изменённых путей | `4665c2d0ce89995342d83bfc9a4152a2d5c1462d1e0768c44323a32bab045e54` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=d60bcda8d342248fd879460c89db259d92fe3f3d
parent=3813c835d623d01432e82e911d01905f2371776f
report=c2446d47cd57dc88d1c65b947a60d385236e0f48
ref=refs/heads/codex/panel-server-tabs-20261217
card=docs/handoff/P2-PANEL-SERVER-TABS-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-server-tabs.bundle
pin_dir=$(mktemp -d /tmp/xgw-panel-tabs-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 67129c842b6e21c3d447398ebe83d1ad99d967ab279dfc87095ce575eabfa5fd "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 4665c2d0ce89995342d83bfc9a4152a2d5c1462d1e0768c44323a32bab045e54 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' c8fb7ff315351e969349fca5cb32f02f55287318a896e679d82cd6d8c541bb53 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-tabs.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `src/xgw/ui/app.js`, `src/xgw/ui/index.html` и `tests/test_panel_reads_web.cjs`.

## B. Модульные проверки

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest и `XGW_INPUT_DIR` на каталог с диска входов. Выполните блок обычным пользователем. Если в госте нет Node.js с `node --test`, выполните только Node-проверки из той же сверенной распаковки во временном непривилегированном каталоге ThinkCentre. Укажите версию Node и место запуска. Для TARGET ожидается 1/1.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-panel-tabs.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
if command -v node >/dev/null; then
    node --version
    target_rc=0
    timeout -k 5s 3m node --test --test-name-pattern='server tabs move focus' \
        tests/test_panel_reads_web.cjs 2>&1 | tee "$work/TARGET.log" || target_rc=$?
    printf 'TARGET RC=%s\n' "$target_rc"
    node_rc=0
    timeout -k 5s 5m node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
        2>&1 | tee "$work/NODE.log" || node_rc=$?
    printf 'NODE RC=%s\n' "$node_rc"
else
    printf 'NODE=BLOCKED reason=node_missing_in_guest\n'
fi
regression_rc=0
PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 15m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
    -ra --tb=short --junitxml="$work/REGRESSION.xml" tests/test_panel.py tests/test_zapret2_panel.py \
    2>&1 | tee "$work/REGRESSION.log" || regression_rc=$?
printf 'REGRESSION RC=%s\n' "$regression_rc"
~~~

## C. Демо-панель в браузере

В той же VM проверьте реальное перемещение фокуса в Firefox через Playwright. Задайте `BROWSER_PY` на имеющийся Python с Playwright и доступным Firefox, а при его отсутствии укажите `BROWSER=BLOCKED` с фактической причиной. Демо-панель использует временный каталог, слушает локальный интерфейс и возвращает тестовые данные. В браузере разрешены чтения демо-панели. Для бесплатных серверов подставляется ответ с фикстурой.

~~~bash
set -euo pipefail
[[ "${BROWSER_PY:?}" = /* && -x "$BROWSER_PY" && "$EUID" != 0 ]]
cd "$work/candidate"
PYTHONPATH=.:src:tests timeout -k 5s 3m "$BROWSER_PY" -B -P - "$work" <<'PY' 2>&1 | tee "$work/BROWSER.log"
import sys
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from panel_demo import build
from playwright.sync_api import expect, sync_playwright
from xgw.watch.panel import new_login

work = Path(sys.argv[1])
with TemporaryDirectory(dir=work) as directory:
    panel = build(Path(directory), 0, "work")
    panel.start()
    base = f"http://127.0.0.1:{panel.port}"
    try:
        with sync_playwright() as pw, closing(pw.firefox.launch()) as browser:
            page = browser.new_page()
            reads = []
            writes = []
            errors = []

            def route_demo(route):
                request = route.request
                if request.method not in ("GET", "HEAD"):
                    writes.append(request.method)
                    route.abort()
                elif not request.url.startswith(base + "/"):
                    route.abort()
                elif urlsplit(request.url).path == "/api/state":
                    response = route.fetch()
                    state = response.json()
                    state["free_pool"] = {
                        "mode": "observe", "summary": {"region": "EU", "computed_at": 42},
                    }
                    route.fulfill(status=response.status, json=state)
                elif urlsplit(request.url).path == "/api/pool":
                    reads.append(request.url)
                    route.fulfill(json={"mode": "observe", "region": "EU", "servers": []})
                else:
                    route.continue_()

            page.on("pageerror", lambda error: errors.append(type(error).__name__))
            page.route("**/*", route_demo)
            page.goto(base + "/?login=" + new_login(panel.paths), wait_until="networkidle")
            subs, pool = page.locator("#tab-subs"), page.locator("#tab-pool")
            subscriptions, free_pool = page.locator("#servers-card"), page.locator("#pool-card")
            expect(subscriptions).to_be_visible()
            expect(free_pool).to_be_hidden()
            subs.focus()
            page.keyboard.press("ArrowLeft")
            expect(pool).to_be_focused()
            page.keyboard.press("ArrowRight")
            expect(subs).to_be_focused()
            page.keyboard.press("End")
            expect(pool).to_be_focused()
            expect(subs).to_have_attribute("aria-selected", "true")
            expect(free_pool).to_be_hidden()
            assert reads == []
            page.keyboard.press("Tab")
            expect(subscriptions).to_be_focused()
            expect(subs).to_have_attribute("tabindex", "0")

            subs.focus()
            page.keyboard.press("End")
            with page.expect_response(lambda response: response.url == base + "/api/pool"):
                page.keyboard.press("Enter")
            expect(free_pool).to_be_visible()
            expect(pool).to_have_attribute("aria-selected", "true")
            page.keyboard.press("Home")
            expect(subs).to_be_focused()
            expect(free_pool).to_be_visible()
            assert len(reads) == 1
            page.keyboard.press("Space")
            expect(subscriptions).to_be_visible()
            expect(free_pool).to_be_hidden()
            pool.click()
            expect(free_pool).to_be_visible()
            assert writes == [] and errors == []
            print("BROWSER=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS")
    finally:
        panel.stop()
PY
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-tabs.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-server-tabs.md` при любом исходе. Укажите SHA ТЗ, кандидата и родителя, SHA-256 бандла и `candidate.tar`. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `NODE`, `REGRESSION`, `BROWSER`, `SHUTDOWN` и `APPLY=SKIPPED`. Для незавершённых фаз укажите первую причину.
