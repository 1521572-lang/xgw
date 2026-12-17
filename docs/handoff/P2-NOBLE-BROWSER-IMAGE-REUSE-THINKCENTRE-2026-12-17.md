# ThinkCentre · P2 · Повторное использование VM с браузерами

Подготовка браузеров в последнем прогоне заняла около 10 минут. Проверьте повторное использование одного закрытого локального образа Noble с Firefox и Chromium. После штатного выключения подготовительного гостя помощник сверяет исходный диск, журнал и qcow2, затем создаёт самостоятельный файл кеша. Для каждого измерения создаётся новый дочерний образ. [Отчёт с длительностью подготовки](https://github.com/1521572-lang/xgw/blob/0e1ae0788ac70be7248c0ec24e5a4e30e796c4de/docs/reports/2026-12-17T1920Z_p1-panel-server-focus-release.md). [Руководство qemu-img](https://www.qemu.org/docs/master/tools/qemu-img.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-noble-browser-image-reuse-2026-12-17-73c4f246` |
| Предыдущий отчёт очереди | `0e1ae0788ac70be7248c0ec24e5a4e30e796c4de` |
| Кандидат | `73c4f246f358384a5a360f5605ea580755a5ffe9` |
| Родитель и предок бандла | `5bcd5acc4427e661050f3987255abe21b0d122e5` |
| Ветка бандла | `refs/heads/codex/noble-browser-reuse-20261217` |
| SHA-256 бандла | `7ff7c4215701ed826f30bbb8843f34394dae70174919412dab44e55ad602dda7` |
| SHA-256 candidate.tar | `6815eaac257b8df31254109b3118e654f31998dc0b6b4f1ed739d493825c1e37` |
| SHA-256 списка изменённых путей | `87142667a798770c136fc2451dcee61666bc295f39fc846fb3dd85ead469598b` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников и контракты

На ThinkCentre используйте обычного пользователя и задайте TASK_SHA, TEST_PY (Python 3 с pytest) и XGW_ACCEPTED_VM_IMAGE. Контракты используют временные пустые qcow2. Ожидается TARGET 5/5 и REGRESSION 4/4.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
code=73c4f246f358384a5a360f5605ea580755a5ffe9
parent=5bcd5acc4427e661050f3987255abe21b0d122e5
report=0e1ae0788ac70be7248c0ec24e5a4e30e796c4de
ref=refs/heads/codex/noble-browser-reuse-20261217
card=docs/handoff/P2-NOBLE-BROWSER-IMAGE-REUSE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-noble-browser-image-reuse.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-noble-browser-image.XXXXXXXX)
printf 'WORK=%s\n' "$pin_dir"
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 7ff7c4215701ed826f30bbb8843f34394dae70174919412dab44e55ad602dda7 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 87142667a798770c136fc2451dcee61666bc295f39fc846fb3dd85ead469598b "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 6815eaac257b8df31254109b3118e654f31998dc0b6b4f1ed739d493825c1e37 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$pin_dir/candidate"
tar -xf "$pin_dir/candidate.tar" -C "$pin_dir/candidate"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$(realpath "$image")" "$pin_dir/browser-prepared.qcow2"
printf 'IMAGE=PASS\n'
cd "$pin_dir/candidate"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 3m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$pin_dir/$phase.xml" "$@" 2>&1 | tee "$pin_dir/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_tests TARGET tests/test_noble_browser_image.py
run_tests REGRESSION tests/test_noble_vm_shutdown.py
~~~

## B. Подготовка браузеров в копии

Запустите только одноразовую копию `browser-prepared.qcow2` с временным сетевым адаптером. В гостевой консоли подтвердите запуск в VM и Ubuntu 24.04 amd64. Проверьте Linux-колесо Playwright 1.66.0 по опубликованной сумме и установите его в отдельный venv. Браузеры загружаются штатной командой Playwright. [Колесо Linux x86_64 на PyPI](https://pypi.org/project/playwright/1.66.0/#playwright-1.66.0-py3-none-manylinux1_x86_64.whl) · [Установка браузеров и библиотек](https://playwright.dev/python/docs/browsers#install-browsers).

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
sudo -n apt-get update
sudo -n apt-get install -y python3-venv
browser_root=$(mktemp -d /var/tmp/xgw-panel-release-playwright.XXXXXXXX)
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

Сохраните лог подготовки и путь `browser_root`. Выключите гостя одним `sudo -n systemctl poweroff`, дождитесь QEMU в том же Bash и сохраните его код выхода и последовательный журнал с загрузки. Установочные архивы, данные рабочих систем и исходники XGW на стадии подготовки в образ не передаются.

## C. Самостоятельный кеш и два одноразовых запуска

На хосте после завершения подготовительного QEMU задайте PREP_SERIAL_LOG, PREP_QEMU_RC и BROWSER_ROOT, записанный гостем. CACHE_DIR указывает на ещё не созданный подкаталог рабочего каталога. В нём останутся подготовленный образ и JSON. Исходный qcow2 и подготовительную копию сверяют до и после. Запускайте только trial.qcow2, обе VM без сетевого адаптера.

~~~bash
set -euo pipefail
[[ "${PREP_SERIAL_LOG:?}" = /* && -f "$PREP_SERIAL_LOG" ]]
[[ "${PREP_QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${BROWSER_ROOT:?}" = /var/tmp/xgw-* ]]
cache_dir=$pin_dir/cache
cd "$pin_dir/candidate"
helper=(env PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_browser_image)
sha256sum -- "$pin_dir/browser-prepared.qcow2" >"$pin_dir/prepared.sha256"
seal_started=$(date +%s)
"${helper[@]}" seal --accepted "$image" --prepared "$pin_dir/browser-prepared.qcow2" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 --cache "$cache_dir" \
    --browser-root "$BROWSER_ROOT" --serial-log "$PREP_SERIAL_LOG" --qemu-exit "$PREP_QEMU_RC" \
    | tee "$pin_dir/SEALED.json"
printf 'SEAL_SECONDS=%s\n' "$(( $(date +%s) - seal_started ))"
sha256sum -- "$cache_dir/browser-base.qcow2" "$cache_dir/browser-base.json" \
    >"$pin_dir/cache.sha256"
for pass in a b; do
    start=$(date +%s)
    "${helper[@]}" overlay --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --work "$pin_dir/$pass" | tee "$pin_dir/TRIAL-$pass.json"
    printf 'OVERLAY_%s_SECONDS=%s\n' "$pass" "$(( $(date +%s) - start ))"
done
sha256sum --strict -c "$pin_dir/accepted-image.sha256" "$pin_dir/prepared.sha256"
~~~

В каждой VM задайте тот же абсолютный BROWSER_ROOT и выполните проверку без сети. Сохраните два разных boot_id, имена и версии обоих запущенных браузеров. Затем выключите гостя одним sudo-вызовом и дождитесь процесса QEMU. Установка Playwright и браузеров происходит только в фазе B.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "${BROWSER_ROOT:?}" = /var/tmp/xgw-* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
cat /proc/sys/kernel/random/boot_id
PLAYWRIGHT_BROWSERS_PATH="$BROWSER_ROOT/browsers" \
    timeout -k 5s 60s "$BROWSER_ROOT/venv/bin/python" -B -I - <<'PY'
from contextlib import closing
from importlib.metadata import version

from playwright.sync_api import sync_playwright

assert version("playwright") == "1.66.0"
with sync_playwright() as playwright:
    for engine in (playwright.firefox, playwright.chromium):
        with closing(engine.launch()) as browser:
            page = browser.new_page()
            page.goto("data:text/html,<title>Browser cache</title>")
            assert page.title() == "Browser cache"
            print(engine.name, browser.version, "PASS", flush=True)
PY
~~~

## D. Выключение двух гостей и сохранность образов

Для каждого запуска завершите проверку на хосте. Передайте переменные PASS_ID (a или b), QEMU_RC и XGW_SERIAL_LOG из соответствующего сеанса. Проверьте кеш после обоих запусков и оставьте его локально для повторной приёмки.

~~~bash
set -euo pipefail
[[ "${PASS_ID:?}" =~ ^[ab]$ && "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/$PASS_ID/trial.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK-$PASS_ID.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/candidate/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN-$PASS_ID.json"
sha256sum --strict -c \
    "$pin_dir/accepted-image.sha256" "$pin_dir/prepared.sha256" "$pin_dir/cache.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-noble-browser-image-reuse.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и входов, PIN, TARGET, REGRESSION, PREPARE, SEAL, OVERLAY_A/B, BROWSERS_A/B, SHUTDOWN_A/B и APPLY=SKIPPED. Приведите длительность подготовки, запечатывания и создания каждой копии, итог совпадения исходного файла и кеша и разные boot_id. Для первой незавершённой фазы укажите причину. Закрытый локальный образ на GitHub не публикуется.
