# ThinkCentre · P1 · Повтор репетиции замены и возврата файлов Linux-архива

Первый прогон `9da6ccda` остановился перед переключением кода. Штатный установщик передал `compileall` тому же обработчику команд, который в репетиции моделировал systemd. Новый кандидат выполняет реальную компиляцию именно подготовленного дерева во временном префиксе и проверяет порядок последующих смоделированных команд. Используйте тот же архив `5709e261` и чистую копию Ubuntu 24.04. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/4c044f9b54aa530cf9e9712c83d6b4231766ecab/docs/reports/2026-12-17T0905Z_p1-release-archive-rollback.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-rollback-r2-2026-12-17-60d504c5` |
| Предыдущий отчёт очереди | `4c044f9b54aa530cf9e9712c83d6b4231766ecab` |
| Кандидат с помощником | `60d504c51d1faa6a2cf9eeb8408f7da85b4268ed` |
| Родитель и предок бандла | `2d41c898b8da0f747d5c603e37a80aa89c679292` |
| Ветка бандла | `refs/heads/codex/release-archive-rollback-r2-20261217` |
| SHA-256 бандла | `8925e5f43d049f96f1832f0802e1b6970da2d930ca1a08652aeb6269b9a9899d` |
| SHA-256 candidate.tar | `65f7613e1b194c7ea2f989510fcec137161c8506797fdbb05729f2c06f249abb` |
| SHA-256 списка изменённых путей | `2662c89f519669ebb6e1a2905d1283d0601dc282d75fb5f8c7b39df9ed0f0869` |
| Исходный коммит Linux-архива | `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e` |
| SHA-256 принятого Linux-архива | `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки, абсолютный `XGW_ACCEPTED_VM_IMAGE` и `PACKED_ARCHIVE`. Возьмите сохранённый архив из отчёта. Если он утрачен, используйте порядок восстановления и точный SHA-256 из предыдущей карточки. Передайте три tar и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки. [Карточка приёмки архива](https://github.com/1521572-lang/xgw/blob/2c2975f49e1ac8ccd60b1c65a4cf76eb451fb38a/docs/handoff/P1-RELEASE-ARCHIVE-GUI-THINKCENTRE-2026-12-17.md).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
archive=${PACKED_ARCHIVE:?Укажите принятый Linux-архив}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
[[ "$archive" = /* && -f "$archive" ]]
code=60d504c51d1faa6a2cf9eeb8408f7da85b4268ed
parent=2d41c898b8da0f747d5c603e37a80aa89c679292
report=4c044f9b54aa530cf9e9712c83d6b4231766ecab
ref=refs/heads/codex/release-archive-rollback-r2-20261217
card=docs/handoff/P1-RELEASE-ARCHIVE-ROLLBACK-R2-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-release-archive-rollback-r2.bundle
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
pin_dir=$(mktemp -d /tmp/xgw-release-rollback-r2-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
for commit in "$parent" "$baseline"; do
    git cat-file -e "$commit^{commit}" || git fetch --no-tags origin "$commit"
done
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 8925e5f43d049f96f1832f0802e1b6970da2d930ca1a08652aeb6269b9a9899d "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 2662c89f519669ebb6e1a2905d1283d0601dc282d75fb5f8c7b39df9ed0f0869 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
cp -- "$archive" "$pin_dir/release.tar.gz"
printf '%s  %s\n' 65f7613e1b194c7ea2f989510fcec137161c8506797fdbb05729f2c06f249abb candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar \
    f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c release.tar.gz >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-rollback-r2.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `docs/helpers/release_archive_rollback.py` и `tests/test_release_archive_rollback.py`.

## B. Репетиция в госте

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest, `XGW_INPUT_DIR` на каталог с диска входов. Выполните блок обычным пользователем. Помощник ставит базу `1914cda3` в новый префикс, создаёт фикстуры старых unit-файлов, настроек, состояния и версии 1.0.8. Он вызывает файловые этапы штатного установщика из распакованного архива и сверяет порядок вызовов systemd через фикстуру. После обновления ожидаются 636 файлов, 10 совпадающих unit-файлов и комплект 1.0.9. После возврата сверяются байты и режимы исходного кода, десяти unit-файлов и журнала установки. Настройки, SQLite и комплект 1.0.8 сохраняются, а новый каталог 1.0.9 убирается из тестового префикса в его временную копию.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-release-rollback.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for input in candidate baseline trial; do
    mkdir -m 700 -- "$work/$input"
done
for input in candidate baseline; do
    tar -xf "$XGW_INPUT_DIR/$input.tar" -C "$work/$input"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
export PYTHONPATH="$work/candidate:$work/candidate/src:$work/candidate/tests"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
target_rc=0
timeout -k 5s 5m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
    -ra --tb=short --junitxml="$work/TARGET.xml" tests/test_release_archive_rollback.py \
    2>&1 | tee "$work/TARGET.log" || target_rc=$?
printf 'TARGET RC=%s\n' "$target_rc"
trial_rc=0
timeout -k 5s 12m "$TEST_PY" -B -P -m docs.helpers.release_archive_rollback \
    --archive "$XGW_INPUT_DIR/release.tar.gz" --sha256 f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c \
    --baseline "$work/baseline" --output "$work/trial" 2>&1 | tee "$work/ROLLBACK.log" || trial_rc=$?
printf 'REHEARSAL RC=%s\n' "$trial_rc"
regression_rc=0
timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
    -ra --tb=short --junitxml="$work/REGRESSION.xml" tests/test_proton_code_backup.py \
    tests/test_proton_code_live.py tests/test_install_code_readiness.py tests/test_zapret2_bundle.py \
    tests/test_release_archive_rollback.py \
    2>&1 | tee "$work/REGRESSION.log" || regression_rc=$?
printf 'REGRESSION RC=%s\n' "$regression_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

В TARGET ожидается 1/1. Тест проверяет появление `.pyc`, порядок компиляции и смоделированных команд, а также запись всех unit-файлов. В `ROLLBACK.log` подтвердите `ARCHIVE=PASS`, `CODE_COMPILE=PASS`, `SYSTEMD_SEQUENCE=PASS (simulated)`, `UPDATE=PASS` и `ROLLBACK=PASS`. Приведите фактические названия изменённых unit-файлов и результат проверки SQLite. Ожидается 113 проверок в REGRESSION. Укажите число успехов, отказов и пропусков.

## C. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. В предыдущем прогоне остановка службы обновлений Ubuntu заняла около 115 секунд. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-rollback-r2.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-archive-rollback-r2.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и исходного коммита Linux-архива, SHA-256 бандла и всех трёх tar. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `ARCHIVE`, `CODE_COMPILE`, `SYSTEMD_SEQUENCE`, `UPDATE`, `ROLLBACK`, `REGRESSION`, `SHUTDOWN` и `APPLY=SKIPPED` для рабочего шлюза. Для первой незавершённой фазы укажите причину и наблюдаемое состояние префикса.
