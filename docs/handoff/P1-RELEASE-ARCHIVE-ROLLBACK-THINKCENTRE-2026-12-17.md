# ThinkCentre · P1 · Репетиция замены и возврата файлов полного Linux-архива

Архив `5709e261` уже принят по составу и GUI. Проверьте во временном префиксе Ubuntu 24.04 совместную замену кода, десяти unit-файлов и установку zapret2 1.0.9. Затем верните сохранённые байты, включая установочный журнал и прежние unit-файлы. Вызовы systemd моделируются. Шлюз остаётся на рабочей версии до `HEALTHY` и отдельного согласования окна. В последнем журнале ротации за 30 минут событий замены и требований перезапуска Xray не было. [Отчёт по ротации](https://github.com/1521572-lang/xgw/blob/8cea98768e66f30c991f3b8db7ba3633055da1d4/docs/reports/2026-12-17T0830Z_p1-rotation-evidence.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-rollback-2026-12-17-9da6ccda` |
| Предыдущий отчёт очереди | `8cea98768e66f30c991f3b8db7ba3633055da1d4` |
| Кандидат с помощником | `9da6ccda577195b70e8fabb5efa574592eee7dfd` |
| Родитель и предок бандла | `c2d3701c7d6347803fefad51903474a3b518610a` |
| Ветка бандла | `refs/heads/codex/release-archive-rollback-20261217` |
| SHA-256 бандла | `638f69b0a57a99711591f665485d69da2875a1ef5aed508eb796d63ac1e7622c` |
| SHA-256 candidate.tar | `6826e7b35c5c7865d77c13be65d0c4895b1955350d73bc30aeb0916c0e4d51da` |
| SHA-256 списка изменённых путей | `dc36e1ad3f5cb4ce7d1c0df35e421ca6f78c01a8c72ffd5b9dfb87b98396a3ff` |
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
code=9da6ccda577195b70e8fabb5efa574592eee7dfd
parent=c2d3701c7d6347803fefad51903474a3b518610a
report=8cea98768e66f30c991f3b8db7ba3633055da1d4
ref=refs/heads/codex/release-archive-rollback-20261217
card=docs/handoff/P1-RELEASE-ARCHIVE-ROLLBACK-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-release-archive-rollback.bundle
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
pin_dir=$(mktemp -d /tmp/xgw-release-rollback-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
for commit in "$parent" "$baseline"; do
    git cat-file -e "$commit^{commit}" || git fetch --no-tags origin "$commit"
done
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 638f69b0a57a99711591f665485d69da2875a1ef5aed508eb796d63ac1e7622c "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' dc36e1ad3f5cb4ce7d1c0df35e421ca6f78c01a8c72ffd5b9dfb87b98396a3ff "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
cp -- "$archive" "$pin_dir/release.tar.gz"
printf '%s  %s\n' 6826e7b35c5c7865d77c13be65d0c4895b1955350d73bc30aeb0916c0e4d51da candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar \
    f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c release.tar.gz >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-rollback.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

В списке путей ожидаются `docs/helpers/proton_code_rehearsal.py` и `docs/helpers/release_archive_rollback.py`.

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
trial_rc=0
timeout -k 5s 12m "$TEST_PY" -B -P -m docs.helpers.release_archive_rollback \
    --archive "$XGW_INPUT_DIR/release.tar.gz" --sha256 f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c \
    --baseline "$work/baseline" --output "$work/trial" 2>&1 | tee "$work/ROLLBACK.log" || trial_rc=$?
printf 'REHEARSAL RC=%s\n' "$trial_rc"
regression_rc=0
timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
    -ra --tb=short --junitxml="$work/REGRESSION.xml" tests/test_proton_code_backup.py \
    tests/test_proton_code_live.py tests/test_install_code_readiness.py tests/test_zapret2_bundle.py \
    2>&1 | tee "$work/REGRESSION.log" || regression_rc=$?
printf 'REGRESSION RC=%s\n' "$regression_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

В `ROLLBACK.log` подтвердите `ARCHIVE=PASS`, `SYSTEMD_SEQUENCE=PASS (simulated)`, `UPDATE=PASS` и `ROLLBACK=PASS`. Приведите названия отличавшихся unit-файлов и фактический результат проверки SQLite. Укажите число успехов, отказов и пропусков в REGRESSION.

## C. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-rollback.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-archive-rollback.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и исходного коммита Linux-архива, SHA-256 бандла и всех трёх tar. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `ARCHIVE`, `SYSTEMD_SEQUENCE`, `UPDATE`, `ROLLBACK`, `REGRESSION`, `SHUTDOWN` и `APPLY=SKIPPED` для рабочего шлюза. Для первой незавершённой фазы укажите причину и наблюдаемое состояние префикса.
