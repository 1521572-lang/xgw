# ThinkCentre · P1 · Готовность рабочего шлюза к выпуску Qt

Установка и откат архива `e865aabb…` приняты в VM. Сверьте готовность рабочего ThinkCentre только чтением перед отдельным согласованным окном. Проверьте `/usr/local/bin/xgw` и системный `xgw-panel.desktop` вне дерева `/opt/xgw`. Снимите текущую классификацию эффективных юнитов, каталога комплекта и состояния шлюза. `APPLY=SKIPPED`.

[Системная приёмка архива](https://github.com/1521572-lang/xgw/blob/605b9ede4eca3c26ca35e2962c0cbc3d88e9f81d/docs/reports/2026-12-18T1052Z_p1-gui-packaged-asset-system.md) · [Предыдущая сверка юнитов](https://github.com/1521572-lang/xgw/blob/4751a7bd561f3d67e30d386bf1d28114d09cc521/docs/reports/2026-12-18T0536Z_p1-release-device-unit-directives.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-asset-window-readiness-2026-12-18-67a7c571` |
| Предыдущий отчёт очереди | `605b9ede4eca3c26ca35e2962c0cbc3d88e9f81d` |
| Поставляемая ревизия | `c11f1c863e5a0efb94cdaff657e3b98171c43156` |
| Кандидат с помощником | `67a7c571e16a30d1773921dc828db2fbe4532bd7` |
| Родитель и предок бандла | `bc4bd4445b85e26f86fb259737cb0e559ad0d318` |
| Ветка бандла | `refs/heads/codex/gui-packaged-asset-window-readiness-20261218` |
| SHA-256 бандла | `b02c6c4eb44a1c5523c2178ed6d2d2a8cf6033080551f223ad4112ae9f450bd1` |
| SHA-256 candidate.tar | `2324c8b9d11e0dc78efd3c551f76dca602ad1a34c8b569b1426296ed1e1a31d5` |
| SHA-256 списка изменённых путей | `a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 Linux-архива | `e865aabdd5db5a5f4f30db306ec253ff9302d4430b385616fb142bbdddd998cf` |
| SHA-256 исходников Linux-архива | `cc6b014e187487ec77fa69a5fdb77ed6a10620b44a8a01713ecd411e3e9cf777` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `baseline.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=67a7c571e16a30d1773921dc828db2fbe4532bd7
parent=bc4bd4445b85e26f86fb259737cb0e559ad0d318
report=605b9ede4eca3c26ca35e2962c0cbc3d88e9f81d
ref=refs/heads/codex/gui-packaged-asset-window-readiness-20261218
card=docs/handoff/P1-GUI-PACKAGED-ASSET-WINDOW-READINESS-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-gui-packaged-asset-window-readiness.bundle
pin_dir=$(mktemp -d /tmp/xgw-gui-asset-window-readiness-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' b02c6c4eb44a1c5523c2178ed6d2d2a8cf6033080551f223ad4112ae9f450bd1 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' docs/helpers/release_archive_window_readiness.py tests/test_release_archive_window_readiness.py |
    diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
release=c11f1c863e5a0efb94cdaff657e3b98171c43156
for revision in "$baseline" "$release"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
printf '%s  %s\n' 2324c8b9d11e0dc78efd3c551f76dca602ad1a34c8b569b1426296ed1e1a31d5 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-asset-window-readiness.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Проверьте сохранённый Linux-архив по сумме из таблицы. Если он недоступен, воспроизведите две сборки из `c11f1c86` по разделу B ТЗ `6ac9a430`. Для этого создайте `candidate.tar` командой `git -c tar.umask=0002 archive --format=tar "$release"` и сверьте хеш исходников из таблицы. [Приёмка сборки](https://github.com/1521572-lang/xgw/blob/6ac9a43045deb944a691254621713dee0d588da8/docs/handoff/P1-GUI-PACKAGED-ASSET-RELEASE-THINKCENTRE-2026-12-18.md).

## B. Контракты в одноразовой VM

В госте задайте `TEST_PY` и `XGW_INPUT_DIR` на Python 3.12 с pytest и диск входов. Выполните блок обычным пользователем. Ожидаются TARGET 35/35 и REGRESSION 92/92. Проверьте штатные файлы запуска, отсутствующий или подменённый файл, права исполнения, скрытый ярлык, отличающийся маршрут браузера, неверный адрес и D-Bus-активацию. Для подмен подтвердите, что помощник читает файлы и добавляет причины блокировки без запуска команды или открытия окна. Прежние проверки снимка, дерева и systemd используют фикстуры.


~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-gui-asset-window-readiness.XXXXXXXX)
( cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 )
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
    return "$rc"
}
target_rc=0
regression_rc=0
run_tests TARGET tests/test_release_archive_window_readiness.py || target_rc=$?
run_tests REGRESSION tests/test_install_code_readiness.py tests/test_install_code_runtime.py \
    tests/test_zapret2_bundle.py || regression_rc=$?
( cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 )
[[ "$target_rc" -eq 0 && "$regression_rc" -eq 0 ]]
~~~

## C. Чтения рабочего ThinkCentre

На ThinkCentre используйте `pin_dir` из A. Укажите `PACKED_ARCHIVE`, абсолютный путь к принятому артефакту. Команда работает обычным пользователем в том же сеансе, где планируется пользоваться XGW. Она считывает файлы, эффективные юниты и снимок демона без запуска установленного `xgw` или ярлыка. Сохраните локальный JSON. В отчёт перенесите классификацию `desktop_entrypoints`, состояния дерева и каталога, `registered_units`, `systemd`, `daemon_snapshot`, агрегаты снимка, причины `blocked_by` и имена директив из `unit_directives`. Значения параметров, адрес и порт панели, содержимое команды и ярлыка, PID, `InvocationID`, времена запуска и приватные данные остаются локально. При недоступности чтения отметьте затронутую фазу.

~~~bash
set -euo pipefail
umask 077
archive=${PACKED_ARCHIVE:?Укажите абсолютный путь к принятому Linux-архиву}
[[ "$EUID" != 0 && "$archive" = /* && -f "$archive" ]]
( cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 )
host_work=$(mktemp -d /var/tmp/xgw-gui-asset-readiness-host.XXXXXXXX)
for input in candidate baseline; do
    mkdir -m 700 -- "$host_work/$input"
    tar -xf "$pin_dir/$input.tar" -C "$host_work/$input"
done
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$host_work/candidate:$host_work/candidate/src" \
    /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --archive "$archive" --sha256 e865aabdd5db5a5f4f30db306ec253ff9302d4430b385616fb142bbdddd998cf \
    --baseline "$host_work/baseline" --root / --systemd --unit-directives --desktop-entrypoints \
    >"$host_work/READINESS.json" 2>"$host_work/READINESS.log"
printf 'READINESS=%s\n' "$host_work/READINESS.json"
~~~

Для `desktop_entrypoints.launcher=MATCH` должны совпасть байты команды, созданной установщиком для системного префикса, и доступ на исполнение. Для `desktop_entrypoints.desktop_file=MATCH` проверьте команды окна, браузера и повторного входа и одинаковый адрес панели на loopback для окна и браузера. Любое другое значение укажите дословно. `MISSING`, `UNCONFIRMED`, `DIFFERENT` и `NOT_EXECUTABLE` дают соответствующий блокировщик `XGW_LAUNCHER_NOT_CONFIRMED` или `XGW_DESKTOP_ENTRY_NOT_CONFIRMED`. Сопоставьте юниты с предыдущей сверкой и сообщите свежие `daemon_snapshot` и `blocked_by`. Рабочая установка ждёт свежего `HEALTHY` и отдельного согласования.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 480 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-asset-window-readiness.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-gui-packaged-asset-window-readiness.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и базы, SHA-256 входов, PIN, IMAGE, PACKAGES, TARGET, REGRESSION, READINESS, DESKTOP_ENTRYPOINTS, SYSTEMD, UNIT_DIRECTIVES, SHUTDOWN и APPLY=SKIPPED. Для UNIT_DIRECTIVES дайте сравнение с обеими ревизиями и отдельно отметьте неразобранные фрагменты. Для первой незавершённой фазы укажите причину.
