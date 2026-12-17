# ThinkCentre · P2 · Веб-панель из Linux-архива в подготовленных VM

Проверьте принятый Linux-архив `9607f12a` в двух отдельных гостях без сетевого адаптера. Firefox и Chromium запускаются из сохранённого браузерного кеша, каждый в своей копии. Новый код проверки сверяет виртуализацию, интерфейсы, версию ОС, окружение Playwright и выводит `boot_id`. На шлюзе `APPLY=SKIPPED`.

[Отчёт о подготовке кеша](https://github.com/1521572-lang/xgw/blob/b484ceb1c22bb25e79186ff43c94bea95eb87bfc/docs/reports/2026-12-17T2007Z_p2-noble-browser-image-reuse.md) · [Отчёт о приёмке Linux-архива](https://github.com/1521572-lang/xgw/blob/0e1ae0788ac70be7248c0ec24e5a4e30e796c4de/docs/reports/2026-12-17T1920Z_p1-panel-server-focus-release.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-noble-release-web-2026-12-17-d54a978d` |
| Предыдущий отчёт очереди | `b484ceb1c22bb25e79186ff43c94bea95eb87bfc` |
| Кандидат | `d54a978d4c79667a8a2c73d931fa7db6adcf4a92` |
| Родитель и предок бандла | `c6f70f6858144c9c6bdf45ae018b102000ab1593` |
| Ветка бандла | `refs/heads/codex/noble-release-web-20261217` |
| SHA-256 бандла | `9c2d8a5f05785454d1165cbd4e66988f7334ca16d11bd73324ad0fc7ff5f25b1` |
| SHA-256 candidate.tar | `d0dd1fa114abe5b7e59fd1daec4d756d6967befb330c44c0360e0406e736ea27` |
| SHA-256 списка изменённых путей | `b22601db21b7ec2e7f8bfbcaeed37ce4ab3d10bb1896c0dafa137d1ab0e67c97` |
| Принятый Linux-архив, ревизия | `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2` |
| SHA-256 принятого Linux-архива | `9ab6db2195fc7c35e0b759ae2bc6be323fe69e4aa09f90bef51f4fe6551d8299` |
| SHA-256 исходников принятого Linux-архива | `ebd39309917c35121df4ea113e567f6ae5a9a3740d96883f6b6e4b9379f7b50a` |
| Контроль вкладок, ревизия | `3813c835d623d01432e82e911d01905f2371776f` |
| SHA-256 baseline.tar | `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` |
| Контроль фокуса, ревизия | `096cc5a133efba0de550b5d00a6b434d8e923d52` |
| SHA-256 focus-baseline.tar | `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1` |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 browser-base.qcow2 | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` |
| SHA-256 browser-base.json | `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` |

## A. Закрепление исходников и контракты

В репозитории на ThinkCentre задайте `TASK_SHA` коммита публикации карточки и `TEST_PY` на абсолютный путь к Python 3 с pytest. Ожидаются 5/5 TARGET и 9/9 REGRESSION. При отказе сохраните код и лог фазы. Сверка бандла и входов обязательна для запуска гостей.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
code=d54a978d4c79667a8a2c73d931fa7db6adcf4a92
parent=c6f70f6858144c9c6bdf45ae018b102000ab1593
report=b484ceb1c22bb25e79186ff43c94bea95eb87bfc
release=9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2
baseline=3813c835d623d01432e82e911d01905f2371776f
focus_baseline=096cc5a133efba0de550b5d00a6b434d8e923d52
ref=refs/heads/codex/noble-release-web-20261217
card=docs/handoff/P2-NOBLE-RELEASE-WEB-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-noble-release-web.bundle
pin=$(mktemp -d /var/tmp/xgw-noble-release-web.XXXXXXXX)
mkdir -m 700 -- "$pin/input" "$pin/candidate"
git fetch --no-tags origin "$task"
for revision in "$parent" "$release" "$baseline" "$focus_baseline"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$artifact" >"$pin/code.bundle"
printf '%s  %s\n' 9c2d8a5f05785454d1165cbd4e66988f7334ca16d11bd73324ad0fc7ff5f25b1 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed-files.txt"
printf '%s  %s\n' b22601db21b7ec2e7f8bfbcaeed37ce4ab3d10bb1896c0dafa137d1ab0e67c97 "$pin/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$release" "$code" -- \
    README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/baseline.tar" "$baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
git -c tar.umask=0002 archive --format=tar -o "$pin/input/focus-baseline.tar" "$focus_baseline" -- \
    src/xgw/ui/index.html src/xgw/ui/app.js
printf '%s  %s\n' d0dd1fa114abe5b7e59fd1daec4d756d6967befb330c44c0360e0406e736ea27 candidate.tar \
    0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf baseline.tar \
    bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1 focus-baseline.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf 'PIN=PASS WORK=%s\n' "$pin"
(
    cd "$pin/candidate"
    run_tests() {
        local phase=$1 rc=0
        shift
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            timeout -k 5s 90s "$TEST_PY" -B -P -m pytest -p no:cacheprovider "$@" \
            2>&1 | tee "$pin/$phase.log" || rc=$?
        printf "%s RC=%s\n" "$phase" "$rc"
    }
    run_tests TARGET tests/test_release_archive_web.py
    run_tests REGRESSION tests/test_noble_browser_image.py tests/test_noble_vm_shutdown.py
)
~~~

## B. Входы и гостевые диски

Возьмите сохранённый архив `9607f12a` и задайте `PACKED_ARCHIVE` на абсолютный путь. Если файл был удалён, восстановите его из той же ревизии в обычной пользовательской среде сборки ThinkCentre. Команды ниже выполняются только для восстановления. Результат должен совпасть с принятой суммой.

~~~bash
(
    set -euo pipefail
    . /etc/os-release
    [[ "$EUID" != 0 && "$(uname -m)" = x86_64 && "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
    mkdir -m 700 -- "$pin/release-source" "$pin/tmp"
    git -c tar.umask=0002 archive --format=tar -o "$pin/accepted-source.tar" "$release"
    printf '%s  %s\n' ebd39309917c35121df4ea113e567f6ae5a9a3740d96883f6b6e4b9379f7b50a "$pin/accepted-source.tar" | sha256sum --strict -c -
    tar -xf "$pin/accepted-source.tar" -C "$pin/release-source"
    cd "$pin/release-source"
    TMPDIR="$pin/tmp" timeout -k 10s 10m /usr/bin/python3 -I -B \
        packaging/build_release.py --output "$pin/dist"
    archives=("$pin"/dist/*-zapret2.tar.gz)
    [[ "${#archives[@]}" -eq 1 && -f "${archives[0]}" ]]
    printf '%s  %s\n' 9ab6db2195fc7c35e0b759ae2bc6be323fe69e4aa09f90bef51f4fe6551d8299 "${archives[0]}" | sha256sum --strict -c -
    printf 'PACKED_ARCHIVE=%s\n' "${archives[0]}"
)
~~~

Задайте `XGW_ACCEPTED_VM_IMAGE` на исходный Noble qcow2 и `BROWSER_CACHE_DIR` на сохранённый каталог с `browser-base.qcow2` и `browser-base.json`. Все три входа сверяются с отчётом 20:07 UTC. Сбой сверки блокирует гостевые фазы.

~~~bash
set -euo pipefail
image=${XGW_ACCEPTED_VM_IMAGE:?}
cache=${BROWSER_CACHE_DIR:?}
archive=${PACKED_ARCHIVE:?}
[[ "$image" = /* && "$cache" = /* && "$archive" = /* && -f "$archive" ]]
release_sha=9ab6db2195fc7c35e0b759ae2bc6be323fe69e4aa09f90bef51f4fe6551d8299
accepted_sha=b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747
printf '%s  %s\n' "$accepted_sha" "$image" \
    41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8 "$cache/browser-base.qcow2" \
    f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad "$cache/browser-base.json" >"$pin/images.sha256"
sha256sum --strict -c "$pin/images.sha256"
printf "%s  %s\n" "$release_sha" "$archive" | sha256sum --strict -c -
install -m 0400 -- "$archive" "$pin/input/${archive##*/}"
(cd "$pin/input" && printf "%s  %s\n" "$release_sha" "${archive##*/}" >archive.sha256 &&
    sha256sum --strict -c -- archive.sha256)
(
    cd "$pin/candidate"
    for engine in firefox chromium; do
        start=$SECONDS
        PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_browser_image overlay \
            --accepted-sha256 "$accepted_sha" --cache "$cache" --work "$pin/$engine" \
            | tee "$pin/OVERLAY-$engine.json"
        printf "OVERLAY_%s_SECONDS=%s\n" "$engine" "$((SECONDS - start))"
    done
)
/usr/bin/python3 -I -B - "$cache/browser-base.json" <<'PY'
import json
import sys
from pathlib import Path

metadata = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print("BROWSER_ROOT=" + metadata["browser_root"])
PY
~~~

Запустите `$pin/firefox/trial.qcow2` и `$pin/chromium/trial.qcow2` с `-nic none` и разными последовательными журналами, по схеме предыдущего прогона. Для каждого гостя подключите диск с `$pin/input` в QEMU только для чтения и смонтируйте его с `ro`. Загрузочные диски кеша и исходного Noble остаются на хосте. Передайте `BROWSER_ROOT` из записи кеша в консоль каждого гостя. В этом проходе браузеры берутся из кеша.

## C. Проверка веб-панели в госте

Для каждого запуска задайте `BROWSER_ENGINE` по имени гостя, `XGW_INPUT_DIR` на абсолютный путь к диску с входами и `XGW_ARCHIVE_NAME` на исходное имя Linux-архива. Выполняйте от пользователя, которому принадлежит браузерное окружение. Сохраните результат каждой VM отдельно.

~~~bash
set -euo pipefail
umask 077
engine=${BROWSER_ENGINE:?Укажите firefox или chromium}
inputs=${XGW_INPUT_DIR:?Укажите диск с входами}
name=${XGW_ARCHIVE_NAME:?Укажите исходное имя архива}
[[ "$engine" = firefox || "$engine" = chromium ]]
[[ "$EUID" != 0 && "$inputs" = /* && "$name" = *-zapret2.tar.gz && "$name" != */* ]]
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
[[ "${BROWSER_ROOT:?}" = /var/tmp/xgw-* ]]
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
work=$(mktemp -d /var/tmp/xgw-noble-release-web-trial.XXXXXXXX)
for part in candidate baseline focus-baseline; do
    mkdir -m 700 -- "$work/$part"
    tar -xf "$inputs/$part.tar" -C "$work/$part"
done
mkdir -m 700 -- "$work/output"
cd "$work/candidate"
PYTHONPATH=.:src:tests timeout -k 5s 5m "$BROWSER_ROOT/venv/bin/python" -B -P \
    -m docs.helpers.release_archive_web --archive "$inputs/$name" \
    --sha256 9ab6db2195fc7c35e0b759ae2bc6be323fe69e4aa09f90bef51f4fe6551d8299 \
    --browser "$engine" --noble-browser-root "$BROWSER_ROOT" --output "$work/output" \
    --baseline "$work/baseline/src/xgw/ui" --focus-baseline "$work/focus-baseline/src/xgw/ui" \
    2>&1 | tee "$work/browser-$engine.log"
(cd "$inputs" && sha256sum --strict -c -- sources.sha256 archive.sha256)
printf 'BROWSER_%s=PASS LOG=%s\n' "$engine" "$work/browser-$engine.log"
~~~

В обоих запусках подтвердите `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0` и разные `BOOT_ID`. Ожидаемые версии — Firefox `162.0`, Chromium `160.0.8195.19`. В каждом логе должны быть `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX`, `SERVED_ASSETS=PASS FILES=8`, `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`, `POOL_FOCUS_BASELINE=REPRODUCED`, `SUBS_FOCUS_BASELINE=REPRODUCED`, `POOL_FOCUS=PASS` и `SUBS_FOCUS=PASS`.

## D. Выключение, сохранность кеша и отчёт

В каждом госте запросите штатное выключение одним `sudo -n systemctl poweroff`. Дождитесь QEMU до 180 секунд и сохраните его фактический код выхода вместе с журналом. Выполните блок на хосте для каждого гостя, задав `BROWSER_ENGINE`, `QEMU_RC` и `XGW_SERIAL_LOG`. Сверьте хеши всех трёх дисковых входов после обоих выключений. Кеш оставьте локально для следующей приёмки.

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
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256 archive.sha256)
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-noble-release-web.md` при любом исходе. Укажите SHA ТЗ, отчёта 20:07 UTC, кандидата, родителя и архива, дайджесты бандла и входов. Приведите `PIN`, `TARGET`, `REGRESSION`, `CACHE`, `OVERLAY_FIREFOX`, `OVERLAY_CHROMIUM`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` и `APPLY=SKIPPED`. Запишите два `boot_id`, версии браузеров, длительность создания каждой копии и время от старта QEMU до завершения каждого браузерного прогона. Для первой незавершённой фазы укажите причину. Публикуйте только отчёт с итогами.
