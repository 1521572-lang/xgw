# ThinkCentre · P2 · Отвечающие серверы FreePool в веб-панели

Flash, [предыдущая приёмка запуска процессов](https://github.com/1521572-lang/xgw/blob/47e40f3a6e2dd78615611d1a912442aceb138e2e/docs/reports/2026-12-21T1415Z_p2-management-lock-spawn.md) завершена. Проверьте веб-вкладку «Бесплатные серверы» на локальных данных. По умолчанию нужны серверы со свежей задержкой из всех источников по возрастанию времени ответа. «Все» открывает исходный каталог. Правила допуска, выбор маршрутов и частота обращений к API остаются прежними. Задержка измерена пробой Xray или шлюза. ICMP и реальная скорость серверов в этом задании не измеряются.

На хосте используйте обычного пользователя, тестовый клон и временные файлы. Допустимы локальные фикстуры Node.js с имитацией fetch, сверка артефактов и работа с одноразовыми VM. Все запуски Python с XGW и браузеры — только в гостях с `-nic none`. Не обращаться к рабочему XGW, панели, секретам, журналам и systemd хоста. Без sudo и смены приоритета на хосте. Не выполнять внешних проб, сборки, установки, слияния или выпуска. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Ранее принятый архив `7925cdf1…` не включает эти изменения.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-freepool-web-replies-2026-12-21-e38d11f8` |
| Предыдущий отчёт и ТЗ | `47e40f3a6e2dd78615611d1a912442aceb138e2e` и `65c0dd79c71d6bb94258d1d52266f736438629b9` |
| Кандидат | `e38d11f82640ad83fb2d6f87cffa2d4055ff6721` |
| Родитель и предок бандла | `7c0037513ac079218b4b2eaabdfe1fe391e83b83` |
| Ветка бандла | `refs/heads/codex/freepool-web-replies-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-freepool-web-replies.bundle` |
| SHA-256 бандла | `b3ccb4215b4754f4d129dd7476c35571874f3c3ddb7521d6f3773f10f32c86b8` |
| SHA-256 candidate.tar | `eb4a91bddb461bd5e175a2cf8245edb5fb14fce8eba2325fe15c61f8aa8fe001` |
| SHA-256 replies-baseline.tar | `35a003368d1e6df31a351c8a39234b7bb638157e6a3cd339c3f26e5da92fa02a` |
| Контроль устройств | `e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64` · `c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753` |
| Контроль вкладок | `3813c835d623d01432e82e911d01905f2371776f` · `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` |
| Контроль списков серверов | `096cc5a133efba0de550b5d00a6b434d8e923d52` · `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1` |
| Контроль диалогов | `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2` · `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915` |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 browser-base.qcow2 | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` |
| SHA-256 browser-base.json | `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| JUnit на `40759d12` | `a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8` |

## A. Проверка артефактов

В полном тестовом клоне задайте `TASK_SHA` коммита публикации карточки, `XGW_ACCEPTED_VM_IMAGE` на принятый образ Noble, `BROWSER_CACHE_DIR` и `XGW_QT_CACHE` на сохранённые кеши, `XGW_CI_JUNIT` на итоговый XML общей регрессии. Все пути абсолютные. Если нет сохранённого XML, оставьте последнюю переменную пустой и отметьте только сравнение с базой как BLOCKED. При несовпадении SHA или нарушении изоляции остановите зависимые шаги. Для остальных фаз сохраните первые результаты и продолжайте независимые проверки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
cache=${BROWSER_CACHE_DIR:?Укажите каталог кеша}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && "$cache" = /* ]]
code=e38d11f82640ad83fb2d6f87cffa2d4055ff6721
parent=7c0037513ac079218b4b2eaabdfe1fe391e83b83
report=47e40f3a6e2dd78615611d1a912442aceb138e2e
keyboard=3813c835d623d01432e82e911d01905f2371776f
lists=096cc5a133efba0de550b5d00a6b434d8e923d52
dialogs=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
devices=e68c5aecdd0b40a7078ae26d9b2a99ed5ff38a64
ref=refs/heads/codex/freepool-web-replies-20261221
card=docs/handoff/P2-FREEPOOL-WEB-REPLIES-THINKCENTRE-2026-12-21.md
artifact=docs/handoff/artifacts/xgw-p2-freepool-web-replies.bundle
pin=$(mktemp -d /var/tmp/xgw-freepool-web-replies.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$keyboard" "$lists" "$dialogs" "$devices"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
test "$(git show -s --format=%P "$task")" = "$report"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T1415Z_p2-management-lock-spawn.md)" = "$report"
git merge-base --is-ancestor 65c0dd79c71d6bb94258d1d52266f736438629b9 "$report"
git show "$report:docs/reports/2026-12-21T1415Z_p2-management-lock-spawn.md" | sha256sum | grep -Fx 'eec4d7862235f1b0cb0d6b13956ee36ed132344ae2b2007d0d913007f08beb1c  -'
git show 65c0dd79c71d6bb94258d1d52266f736438629b9:docs/handoff/artifacts/xgw-p2-management-lock-spawn.bundle | sha256sum | grep -Fx 'bab7ecad71c920a31532adf660c775ba36a8c1f04a8c6c97a149ccda475fe812  -'
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' b3ccb4215b4754f4d129dd7476c35571874f3c3ddb7521d6f3773f10f32c86b8 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s\n' src/xgw/ui/app.{css,js} src/xgw/ui/index.html tests/panel_server_tabs_browser.py \
    tests/test_panel_reads_web.cjs | diff - "$pin/changed-files.txt"
printf '%s  %s\n' e9c9404a3b3ff09d2d955f62296ef7bb216842e84b910178ef173a6118babd98 "$pin/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
ui_archive() {
    git -c tar.umask=0002 archive --format=tar -o "$pin/input/$1.tar" "$2" -- \
        src/xgw/ui/index.html src/xgw/ui/app.js
}
ui_archive replies-baseline "$parent"
ui_archive device-baseline "$devices"
ui_archive keyboard-baseline "$keyboard"
ui_archive list-baseline "$lists"
ui_archive dialog-baseline "$dialogs"
printf '%s  %s\n' \
    eb4a91bddb461bd5e175a2cf8245edb5fb14fce8eba2325fe15c61f8aa8fe001 candidate.tar \
    35a003368d1e6df31a351c8a39234b7bb638157e6a3cd339c3f26e5da92fa02a replies-baseline.tar \
    c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753 device-baseline.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf keyboard-baseline.tar \
    bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1 list-baseline.tar \
    0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915 dialog-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
(cd "$pin/candidate" && sha256sum --strict -c - <<'FILES'
57af2e0da6f0a265dd145dc7cceaa50ae86906402944f76d83a921baa125a544  src/xgw/ui/app.css
a35b3bc1208d71e0a69ce0af2c487f80209f120938e7e7820a2686d69f73bdfd  src/xgw/ui/app.js
c1828d0dfb47b1c5c085585cf518c06cff976b222201e9f6e163357061b7ccd5  src/xgw/ui/index.html
5295638c312e50b0868d36d90296e0332a382b6047aee1af7223218c47cc9c58  tests/panel_server_tabs_browser.py
98f77b2a8e98092922b236abd057bd71f50d81f116b9a4a9de5ad5d5c910ebc0  tests/test_panel_reads_web.cjs
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  docs/helpers/noble_vm_shutdown.py
FILES
)
printf 'PIN=PASS\n'
~~~

## B. Фикстуры Node.js и подготовка одноразовых VM

На хосте запустите только два локальных файла тестов JS под обычным пользователем. В них все сетевые ответы имитируются. Нужны четыре новых случая по префиксу `FreePool replies` и общий набор из 65 случаев без отказов и пропусков. Фикстура с 3 200 записями должна создать одну строку с замером. Проверьте отбрасывание неверных значений и времени из будущего, границы 90 с и 3 ч, отсутствие вымышленной скорости и кнопки выбора без допуска.

~~~bash
(
    set -euo pipefail
    cd "$pin/candidate"
    mkdir -m 700 -- "$pin/home" "$pin/tmp"
    node_bin=$(command -v node)
    [[ "$node_bin" = /* && -x "$node_bin" ]]
    node_rc=0
    env -i HOME="$pin/home" TMPDIR="$pin/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        "$node_bin" --version
    env -i HOME="$pin/home" TMPDIR="$pin/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        timeout -k 5s 5m "$node_bin" --test --test-reporter=tap \
        tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
        2>&1 | tee "$pin/NODE.log" || node_rc=$?
    printf 'NODE RC=%s\n' "$node_rc"
)
~~~

Подготовьте диски до подключения входов к VM. Блок браузеров и блок панели используют отдельные кеши. При отсутствии одного кеша выполните доступные фазы. Не меняйте принятую базу. Диски запускайте последовательно, каждый с `-nic none`, отдельным журналом последовательного порта с момента загрузки и диском входов `$pin/input` с `readonly=on`. Смонтируйте входы `ro,noatime`. После каждой VM выполните раздел E.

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

~~~bash
set -euo pipefail
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" | sha256sum --strict -c -
[[ "${XGW_QT_CACHE:?}" = /* ]]
printf '%s  %s\n' \
    5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb unit-qt-base.qcow2 \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 unit-qt-base.json \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt \
    >"$pin/cache.sha256"
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
install -m 0400 -- "$XGW_QT_CACHE/unit-qt-environment.txt" "$pin/input/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
if [[ -n "${XGW_CI_JUNIT:-}" ]]; then
    [[ "$XGW_CI_JUNIT" = /* && -f "$XGW_CI_JUNIT" ]]
    install -m 0400 -- "$XGW_CI_JUNIT" "$pin/input/ci.xml"
    printf '%s  %s\n' a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8 ci.xml >>"$pin/input/sources.sha256"
else
    printf 'BASELINE_CI=BLOCKED\n'
fi
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
mkdir "$pin/tools"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" \
    docs/helpers/noble_vm_shutdown.py docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py
(cd "$pin/tools" && env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=. \
    /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$XGW_QT_CACHE" --work "$pin/panel" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
    --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89)
test -f "$pin/panel/trial.qcow2"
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
printf '%s  %s\n' eb4a91bddb461bd5e175a2cf8245edb5fb14fce8eba2325fe15c61f8aa8fe001 "$inputs/candidate.tar" | sha256sum --strict -c -
boot_id=$(cat /proc/sys/kernel/random/boot_id)
work=$(mktemp -d /var/tmp/xgw-browser-pool.XXXXXXXX)
for part in candidate replies-baseline device-baseline keyboard-baseline list-baseline dialog-baseline; do
    mkdir -m 700 -- "$work/$part"
    tar -xf "$inputs/$part.tar" -C "$work/$part"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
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
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
test "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id"
sha256sum "$work/BROWSER-$engine.log"
~~~

В обоих браузерах на ресурсах `7c003751` ожидается `POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES`. На кандидате нужен RC=0, `POOL_REPLIES=PASS` и следующие результаты.

- При открытии видны три замера из шести. Порядок по всем источникам — 12, 23 и 40 мс. Xray заменяет старое значение 99 мс свежим 23 мс. Скорость 17 Мбит/с есть только у измеренного участника.
- Ответ сервера без допуска не открывает «Выбрать». Явный отказ Xray перекрывает прошлую успешную пробу. Для скрытого ручного выбора остаётся «Автовыбор».
- Обе подсказки при ширине 390 px доступны с клавиатуры и закрываются по Escape. Пробел открывает «Все» с двумя источниками и шестью строками. Сервер в очереди можно увидеть, раскрыв список. Мышь возвращает «Отвечают».
- После сдвига времени на секунду остаётся один ответ. Фокус с исчезнувшего действия возвращается к вкладке. Затем показано отсутствие свежих проверок. Во всём новом сценарии ровно один GET `/api/pool`, без записи, браузерных ошибок и внешнего трафика.
- Сохранены сверка восьми ресурсов по HTTP, прежние сценарии вкладок, ошибок чтения, подсказок, устройств, подписок, диалогов и фокуса. В существующей проверке обновления списка время зафиксировано так, чтобы проверяемая строка имела свежую пробу. Контроли на старых версиях должны воспроизвести прежние дефекты. Не считать ожидаемый контроль отказом кандидата.

## D. Регрессия панели и HTTP в отдельном госте

В `$pin/panel/trial.qcow2` задайте `TEST_PY` из принятого кеша Qt и `XGW_INPUT_DIR`. Все проверки используют локальные данные. Запишите JUnit и RC независимо от результатов браузеров.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' eb4a91bddb461bd5e175a2cf8245edb5fb14fce8eba2325fe15c61f8aa8fe001 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
baseline="$XGW_INPUT_DIR/ci.xml"
if [[ -f "$baseline" ]]; then
    printf '%s  %s\n' a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8 "$baseline" | sha256sum --strict -c -
fi
work=$(mktemp -d /var/tmp/xgw-ci.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
panel_rc=0
env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
    XGW_ROOT="$work/root" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src:tests \
    QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 25m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q --tb=short --junitxml="$work/PANEL.xml" tests/test_panel.py \
    tests/test_panel_read_http.py tests/test_release_archive_web.py \
    >"$work/PANEL.log" 2>&1 || panel_rc=$?
printf 'PANEL RC=%s\n' "$panel_rc"
audit_rc=0
env -i HOME="$work/home" TMPDIR="$work/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH=.:src:tests "$TEST_PY" -B -P - "$work/PANEL.xml" "$baseline" <<'PY' || audit_rc=$?
import sys
from collections import Counter
from pathlib import Path

from docs.helpers.acceptance_test_gate import read
from docs.helpers.release_ci_summary import check_focus

report, baseline = map(Path, sys.argv[1:])
root = Path.cwd()
expected = {"test_panel": 264, "test_panel_read_http": 1, "test_release_archive_web": 9}

def module(key):
    return key.split("::", 1)[0].rsplit(".", 1)[-1]

cases = read(report, root)
counts = Counter(map(module, cases))
print("PANEL_COUNTS", dict(counts))
assert counts == expected and all(row["outcome"] == "passed" for row in cases.values())
if baseline.is_file():
    combined = read(baseline, root)
    assert Counter(row["outcome"] for row in combined.values()) == {"passed": 5650, "skipped": 96}
    assert {key for key in combined if module(key) in expected} == set(cases)
    result = check_focus(combined, root, [report])
    assert result["ok"], result
    print("BASELINE_CI=PASS MATCH=274/274")
else:
    print("BASELINE_CI=BLOCKED")
PY
printf 'AUDIT RC=%s\n' "$audit_rc"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
test "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id"
sha256sum "$work/PANEL.xml" "$work/PANEL.log"
~~~

Ожидается 274/274 без пропусков, PANEL и AUDIT с кодом 0. Отсутствие общей базы означает частичную сверку даже при нулевом RC. При расхождении укажите первый отказ и точные числа по модулям, сохраните исходный XML.

## E. Завершение каждой VM и единый отчёт

В каждом госте сохраните локальные свидетельства, проверьте завершение процессов сценария, отсутствие установки XGW и очистку рабочего каталога этого задания. Даже при отказе выключите гостя одним `sudo -n systemctl poweroff` и дождитесь завершения QEMU до 480 секунд. На хосте по очереди укажите `GUEST_NAME` (firefox, chromium или panel), `QEMU_RC` и `XGW_SERIAL_LOG` для остановленного гостя.

~~~bash
set -euo pipefail
engine=${GUEST_NAME:?}
[[ "$engine" = firefox || "$engine" = chromium || "$engine" = panel ]]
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
if [[ "$engine" = panel ]]; then
    (cd "$XGW_QT_CACHE" && sha256sum --strict -c -- "$pin/cache.sha256")
else
    sha256sum --strict -c -- "$pin/images.sha256"
fi
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" | sha256sum --strict -c -
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
[[ "$QEMU_RC" = 0 && "$image_rc" = 0 && "$shutdown_rc" = 0 ]]
~~~

В ветке `docs/thinkcentre-updates` опубликуйте один обезличенный `docs/reports/<UTC>_p2-freepool-web-replies.md` при любом исходе. Укажите ID, полные SHA ТЗ, отчёта, кандидата и родителя, SHA-256 бандла, tar, образа, кешей, журналов и JUnit. Нужны PIN, NODE, CACHE, FIREFOX, CHROMIUM, PANEL, BASELINE_CI, AUDIT, OFFLINE_GUEST, ENVIRONMENT, CLEANUP, SHUTDOWN каждого гостя и FINAL_DIGESTS. Укажите версии, числа проверок, длительности, RC, сработавшие контроли, состав списка, порядок задержек, число GET и отсутствие POST в новом сценарии. Отразите фактические HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, XML, пути, идентификаторы загрузки и параметры входа оставьте локально. После сверки удалите только временные материалы этого задания. Реестр и новое ТЗ обновит разработчик.
