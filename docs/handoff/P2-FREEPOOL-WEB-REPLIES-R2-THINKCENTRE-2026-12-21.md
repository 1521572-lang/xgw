# ThinkCentre · P2 · Веб-фильтр FreePool в Firefox и Chromium · R2

Flash, по [отчёту `03d1627d`](https://github.com/1521572-lang/xgw/blob/03d1627de9d6ee957a8f97c2929f0008efae956e/docs/reports/2026-12-21T1530Z_p2-freepool-web-replies.md) зачтены NODE 65/65, PANEL 274/274 и сверка с общей базой 274/274. Повторять их не нужно. В обоих браузерах на шестистрочном старом каталоге неожиданно появился `#pool-replies`. Проверка нового фильтра прервалась до запуска. В R2 изменён только `tests/panel_server_tabs_browser.py`. Требуется один отчёт по двум свежим одноразовым VM.

Вход в демо-панель возвращает HTTP 303 на `/`. При перенаправлении [page.route](https://playwright.dev/python/docs/api/class-page#page-route) обрабатывает лишь первый запрос. Теперь для контроля [page.request](https://playwright.dev/python/docs/api/class-apirequestcontext) получает cookie в том же контексте без перехода. Браузер открывает `/` отдельным запросом. Стенд сверяет байты ответов HTML, JS и CSS, полученных страницей, с файлами исторической версии. В сценариях кандидата сохранён обычный вход через перенаправление. Сбой одного сценария оставляет итоговый RC ненулевым, остальные сценарии выполняются в отдельных контекстах.

На хосте разрешены только обычный пользователь, тестовый клон, проверка артефактов и работа с VM. Демо-панель и браузеры запускаются внутри гостей с `-nic none`. Не обращаться к рабочему XGW, панели, секретам, журналам и systemd хоста. Без sudo и смены приоритета на хосте, сетевых проб серверов, сборки, установки, слияния и выпуска. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Ранее принятый архив `7925cdf1…` не включает новый веб-фильтр.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-freepool-web-replies-r2-2026-12-21-634390bc` |
| Предыдущий отчёт и ТЗ | `03d1627de9d6ee957a8f97c2929f0008efae956e` и `780eeb9ff14df0dc20d46e07718294308aa4838e` |
| Кандидат | `634390bc9552427ebcef983cc6840b268911a6c0` |
| Родитель и предок бандла | `e38d11f82640ad83fb2d6f87cffa2d4055ff6721` |
| Ветка бандла | `refs/heads/codex/freepool-web-replies-r2-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-freepool-web-replies-r2.bundle` |
| SHA-256 бандла | `0133677646eeaef3fdf13d6311948e1ce102e0515d0e04118bc1ecc5e8e6e884` |
| SHA-256 candidate.tar | `22832e7336dfabcb05db0e5d24fb88838c6188e269fd1c213abd84711cc9b0bb` |
| Контроль фильтра | `7c0037513ac079218b4b2eaabdfe1fe391e83b83` · `67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9` |
| Контроль устройств | `e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64` · `4a365abb8d4e89ec0805b1f1574152330634262efad1cb3a9343c1535d13b8fa` |
| Контроль вкладок | `3813c835d623d01432e82e911d01905f2371776f` · `8552ec7b8fc3d744913f8cd8e52047f581546286e6d39399b0fe3110c50955fd` |
| Контроль списков серверов | `096cc5a133efba0de550b5d00a6b434d8e923d52` · `796ac8a0c905e86101985ddbd95057c143915c49c2f588dc00946210e6619b26` |
| Контроль диалогов | `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2` · `2606103dec899ed0f60f8ef22934eb05f77090010e4cfc4c9070f74da2dde34c` |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 browser-base.qcow2 | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` |
| SHA-256 browser-base.json | `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` |

## A. Проверка входов

В полном тестовом клоне задайте `TASK_SHA` коммита публикации карточки и бандла, абсолютные пути `XGW_ACCEPTED_VM_IMAGE` к принятому Noble и `BROWSER_CACHE_DIR` к сохранённому кешу. При несовпадении SHA или нарушении изоляции остановите зависимые шаги. Для остальных фаз сохраните первые результаты и продолжайте независимые проверки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
cache=${BROWSER_CACHE_DIR:?Укажите каталог кеша}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && "$cache" = /* ]]
code=634390bc9552427ebcef983cc6840b268911a6c0
parent=e38d11f82640ad83fb2d6f87cffa2d4055ff6721
replies=7c0037513ac079218b4b2eaabdfe1fe391e83b83
report=03d1627de9d6ee957a8f97c2929f0008efae956e
keyboard=3813c835d623d01432e82e911d01905f2371776f
lists=096cc5a133efba0de550b5d00a6b434d8e923d52
dialogs=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
devices=e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64
ref=refs/heads/codex/freepool-web-replies-r2-20261221
card=docs/handoff/P2-FREEPOOL-WEB-REPLIES-R2-THINKCENTRE-2026-12-21.md
artifact=docs/handoff/artifacts/xgw-p2-freepool-web-replies-r2.bundle
pin=$(mktemp -d /var/tmp/xgw-freepool-web-replies-r2.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$replies" "$keyboard" "$lists" "$dialogs" "$devices"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
test "$(git show -s --format=%P "$task")" = "$report"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T1530Z_p2-freepool-web-replies.md)" = "$report"
git merge-base --is-ancestor 780eeb9ff14df0dc20d46e07718294308aa4838e "$report"
git show "$report:docs/reports/2026-12-21T1530Z_p2-freepool-web-replies.md" | sha256sum | grep -Fx '543eac8d0b8f9978cdc420131bed44b9bc1926758628916476cd166c4e5a2c8d  -'
git show 780eeb9ff14df0dc20d46e07718294308aa4838e:docs/handoff/artifacts/xgw-p2-freepool-web-replies.bundle | sha256sum | grep -Fx 'b3ccb4215b4754f4d129dd7476c35571874f3c3ddb7521d6f3773f10f32c86b8  -'
test "$(git rev-parse "$parent^")" = "$replies"
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'eb4a91bddb461bd5e175a2cf8245edb5fb14fce8eba2325fe15c61f8aa8fe001  -'
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' 0133677646eeaef3fdf13d6311948e1ce102e0515d0e04118bc1ecc5e8e6e884 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s\n' tests/panel_server_tabs_browser.py | diff - "$pin/changed-files.txt"
printf '%s  %s\n' 55dda15e3178fb876aac870a2f5374ae0363ca99487bd56c95e5c15266b56124 "$pin/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
ui_archive() {
    git -c tar.umask=0002 archive --format=tar -o "$pin/input/$1.tar" "$2" -- \
        src/xgw/ui/index.html src/xgw/ui/app.js src/xgw/ui/app.css
}
ui_archive replies-baseline "$replies"
ui_archive device-baseline "$devices"
ui_archive keyboard-baseline "$keyboard"
ui_archive list-baseline "$lists"
ui_archive dialog-baseline "$dialogs"
printf '%s  %s\n' \
    22832e7336dfabcb05db0e5d24fb88838c6188e269fd1c213abd84711cc9b0bb candidate.tar \
    67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9 replies-baseline.tar \
    4a365abb8d4e89ec0805b1f1574152330634262efad1cb3a9343c1535d13b8fa device-baseline.tar \
    8552ec7b8fc3d744913f8cd8e52047f581546286e6d39399b0fe3110c50955fd keyboard-baseline.tar \
    796ac8a0c905e86101985ddbd95057c143915c49c2f588dc00946210e6619b26 list-baseline.tar \
    2606103dec899ed0f60f8ef22934eb05f77090010e4cfc4c9070f74da2dde34c dialog-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
(cd "$pin/candidate" && sha256sum --strict -c - <<'FILES'
57af2e0da6f0a265dd145dc7cceaa50ae86906402944f76d83a921baa125a544  src/xgw/ui/app.css
a35b3bc1208d71e0a69ce0af2c487f80209f120938e7e7820a2686d69f73bdfd  src/xgw/ui/app.js
c1828d0dfb47b1c5c085585cf518c06cff976b222201e9f6e163357061b7ccd5  src/xgw/ui/index.html
c55bd26c939cf1187fdcb5ac417b5a502690d3583491d09587b48aa6d3200c29  tests/panel_server_tabs_browser.py
98f77b2a8e98092922b236abd057bd71f50d81f116b9a4a9de5ad5d5c910ebc0  tests/test_panel_reads_web.cjs
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  docs/helpers/noble_vm_shutdown.py
FILES
)
printf 'PIN=PASS\n'
~~~

## B. Два одноразовых диска

Подготовьте оба диска до запуска VM. Не меняйте принятую базу. Запускайте гостей по очереди с `-nic none`, отдельным журналом последовательного порта с момента загрузки и диском входов `$pin/input` с `readonly=on`. Смонтируйте входы `ro,noatime`. После каждой VM выполните раздел D, в том числе при отказе браузера.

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

## C. Firefox и Chromium на локальной демо-панели

В гостях `$pin/firefox/trial.qcow2` и `$pin/chromium/trial.qcow2` задайте `BROWSER_ENGINE`, `BROWSER_ROOT` по записи кеша и `XGW_INPUT_DIR` на диск входов. Отдельно запишите результат контрольного примера на старых ресурсах и результат кандидата.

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
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
printf '%s  %s\n' 22832e7336dfabcb05db0e5d24fb88838c6188e269fd1c213abd84711cc9b0bb "$inputs/candidate.tar" | sha256sum --strict -c -
boot_id=$(cat /proc/sys/kernel/random/boot_id)
work=$(mktemp -d /var/tmp/xgw-browser-pool.XXXXXXXX)
for part in candidate replies-baseline device-baseline keyboard-baseline list-baseline dialog-baseline; do
    mkdir -m 700 -- "$work/$part"
    tar -xf "$inputs/$part.tar" -C "$work/$part"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
unset PYTHONOPTIMIZE
browser_rc=0
PYTHONPATH=.:src:tests timeout -k 10s 10m "$BROWSER_ROOT/venv/bin/python" -B -P - \
    "$BROWSER_ROOT" --browser "$engine" --baseline "$work/keyboard-baseline/src/xgw/ui" \
    --pool-replies-baseline "$work/replies-baseline/src/xgw/ui" \
    --reference-ui "$work/candidate/src/xgw/ui" \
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
cleanup_rc=0
/usr/bin/python3 -I -B - "$BROWSER_ROOT" <<'PY' | tee "$work/CLEANUP-$engine.log" || cleanup_rc=$?
import sys
import time
from pathlib import Path

root = Path(sys.argv[1]).resolve(strict=True)
names = {"firefox", "firefox-bin", "chromium", "chrome", "chrome-headless",
         "headless_shell", "playwright", "chrome_crashpad"}


def remaining():
    count = 0
    for task in Path("/proc").glob("[0-9]*"):
        try:
            if task.joinpath("comm").read_text().strip() in names:
                count += 1
            elif task.joinpath("exe").readlink().is_relative_to(root):
                count += 1
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
    return count


start = time.monotonic()
first = left = remaining()
while left and time.monotonic() - start < 15:
    time.sleep(0.25)
    left = remaining()
elapsed = time.monotonic() - start
print(f"CLEANUP_FIRST={first} CLEANUP_FINAL={left} WAIT_S={elapsed:.2f}")
sys.exit(1 if left else 0)
PY
markers_rc=0
/usr/bin/python3 -I -B - "$work" "$engine" <<'PY' | tee "$work/MARKERS-$engine.log" || markers_rc=$?
import hashlib
import sys
from pathlib import Path

work = Path(sys.argv[1])
lines = (work / f"BROWSER-{sys.argv[2]}.log").read_text().splitlines()
checks = [
    ("baseline", "keyboard"), ("candidate", None),
    ("action_tooltips", None), ("pool_status", None),
]
for case, old in [
    ("pool_replies", "replies"), ("pool_focus_refresh", "list"),
    ("subscription_focus_refresh", "list"), ("subscription_dialog_focus", "dialog"),
    ("link_dialog_focus", "dialog"), ("device_focus_refresh", "device"),
]:
    checks.extend([(case, old), (case, None)])
expected = []
for case, old in checks:
    if old:
        ui = work / f"{old}-baseline/src/xgw/ui"
        files = ("index.html", "app.js", "app.css")
        expected.append("BASELINE_ASSETS=PASS FILES=3 " + " ".join(
            f"{name}={hashlib.sha256((ui / name).read_bytes()).hexdigest()}" for name in files
        ))
    role = "BASELINE" if old else "CANDIDATE"
    expected.append(f"CASE=check_{case} ROLE={role} RESULT=PASS")
actual = [line for line in lines if line.startswith(("CASE=", "BASELINE_ASSETS="))]
print(f"CASES={sum(s.startswith('CASE=') for s in actual)} "
      f"BASELINE_ASSETS={sum(s.startswith('BASELINE_ASSETS=PASS') for s in actual)}")
if actual != expected:
    raise SystemExit("CASES_OR_ASSETS=FAIL")
for marker in (
    "SERVED_ASSETS=PASS FILES=8",
    "POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES",
    "POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS "
    "MOBILE_TIPS=PASS POOL_READS=1 NO_WRITES=PASS",
):
    if lines.count(marker) != 1:
        raise SystemExit(f"MARKER=FAIL {marker.split('=')[0]}")
print("MARKERS=PASS CONTROLS=7 CANDIDATE_CASES=9")
PY
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
test "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id"
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
sha256sum "$work"/{BROWSER,CLEANUP,MARKERS}-"$engine".log
printf 'BROWSER_RC=%s MARKERS_RC=%s CLEANUP_RC=%s\n' "$browser_rc" "$markers_rc" "$cleanup_rc"
[[ "$browser_rc" = 0 && "$markers_rc" = 0 && "$cleanup_rc" = 0 ]]
~~~

В каждом браузере нужны 7 контролей с тремя совпавшими ответами каждый, 9 сценариев кандидата, `MARKERS=PASS` и нулевые RC. Для `check_pool_replies` используйте `7c003751`, в родителе `e38d11f8` фильтр уже есть. Отдельно укажите SHA-256 трёх контрольных ответов.

| Ответ браузера на `7c003751` | SHA-256 |
| --- | --- |
| `index.html` | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` |
| `app.js` | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` |
| `app.css` | `9b31d20a438157a118dbd459feff852801afe3b893b38d12a4e9d8d3335c8bf8` |

В обоих браузерах на ресурсах `7c003751` ожидается `POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES`. На кандидате нужен RC=0, `POOL_REPLIES=PASS` и следующие результаты.

- При открытии видны три замера из шести. Порядок по всем источникам — 12, 23 и 40 мс. Xray заменяет старое значение 99 мс свежим 23 мс. Скорость 17 Мбит/с есть только у измеренного участника.
- Ответ сервера без допуска не открывает «Выбрать». Явный отказ Xray перекрывает прошлую успешную пробу. Для скрытого ручного выбора остаётся «Автовыбор».
- Обе подсказки при ширине 390 px доступны с клавиатуры и закрываются по Escape. Пробел открывает «Все» с двумя источниками и шестью строками. Сервер в очереди можно увидеть, раскрыв список. Мышь возвращает «Отвечают».
- После сдвига времени на секунду остаётся один ответ. Фокус с исчезнувшего действия возвращается к вкладке. Затем показано отсутствие свежих проверок. Во всём новом сценарии ровно один GET `/api/pool`, без записи, браузерных ошибок и внешнего трафика.
- Сохранены сверка восьми ресурсов по HTTP, прежние сценарии вкладок, ошибок чтения, подсказок, устройств, подписок, диалогов и фокуса. В существующей проверке обновления списка время зафиксировано так, чтобы проверяемая строка имела свежую пробу. Контроли на старых версиях должны воспроизвести прежние дефекты. Не считать ожидаемый контроль отказом кандидата.

Сохраните первый и итоговый счёт процессов. Допустимо штатное завершение в течение 15 с после возврата сценария. Если к концу интервала остались процессы браузера или Playwright, это `CLEANUP=FAIL`. Не завершайте их принудительно для получения PASS. В обоих гостях отдельно проверьте остатки процессов и каталогов перед выключением. При отказе проверки ресурсов отметьте конкретное имя файла и фазу, при отказе сценария запишите `CASE` и `ROLE`. Успех кандидата при неудачном контроле не закрывает приёмку.

## D. Завершение каждого гостя и один отчёт

Сохраните локально свидетельства, проверьте отсутствие установки XGW и очистку рабочего каталога этого задания. Даже при отказе выключите каждого гостя одним `sudo -n systemctl poweroff` внутри VM. Дождитесь завершения QEMU до 480 секунд. На хосте по очереди укажите `GUEST_NAME` (firefox или chromium), `QEMU_RC` и `XGW_SERIAL_LOG` для остановленного гостя.

~~~bash
set -euo pipefail
engine=${GUEST_NAME:?}
[[ "$engine" = firefox || "$engine" = chromium ]]
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum "$XGW_SERIAL_LOG" >"$pin/serial-$engine.sha256"
shutdown_rc=0
image_rc=0
qemu-img check -f qcow2 "$pin/$engine/trial.qcow2" \
    2>&1 | tee "$pin/IMAGE-CHECK-$engine.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin/candidate/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN-$engine.json" || shutdown_rc=$?
printf 'SHUTDOWN_%s RC=%s\n' "$engine" "$shutdown_rc"
sha256sum --strict -c -- "$pin/serial-$engine.sha256"
sha256sum --strict -c -- "$pin/images.sha256"
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" | sha256sum --strict -c -
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
[[ "$QEMU_RC" = 0 && "$image_rc" = 0 && "$shutdown_rc" = 0 ]]
~~~

В `docs/thinkcentre-updates` опубликуйте при любом исходе один обезличенный `docs/reports/<UTC>_p2-freepool-web-replies-r2.md`. Укажите ID, полные SHA ТЗ, предыдущего отчёта, кандидата, родителя и контроля, SHA-256 бандла, tar, образа, кеша и журналов. Нужны PIN, CACHE, FIREFOX, CHROMIUM, OFFLINE_GUEST, ENVIRONMENT, BASELINE_ASSETS, MARKERS, CLEANUP, SHUTDOWN каждого гостя и FINAL_DIGESTS. Укажите версии, длительности, RC, число проверок по ролям, наблюдаемые переходы списка, порядок задержек, число GET и отсутствие POST. NODE и PANEL зачтены по `03d1627d`, отделите их от новых результатов. Отразите фактические HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, пути, идентификаторы загрузки, cookie и параметры входа оставьте локально. После сверки удалите только временные материалы этого задания. Реестр и новое ТЗ обновит разработчик.
