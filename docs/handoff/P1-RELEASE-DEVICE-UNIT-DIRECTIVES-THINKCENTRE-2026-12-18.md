# ThinkCentre · P1 · Различия директив systemd перед установкой архива панели

Отчёт 05:17 UTC подтвердил пять эффективных юнитов и свежий снимок текущего процесса. Три установленных фрагмента отличаются от обеих ревизий: `xgw.service`, `xgw-net.service` и `xgw-core-recover@.service`. Четвёртый отличающийся фрагмент, `xgw-core.service`, равен базе. Сравните текстовые назначения установленных фрагментов с рабочей базой и принятым архивом `210c3f9b`. Результат показывает имена добавленных, отсутствующих и изменившихся директив. Значения остаются локально. Рабочий шлюз только читается. `APPLY=SKIPPED`.

[Предыдущее чтение шлюза](https://github.com/1521572-lang/xgw/blob/efd29f078ef31fc2861976ba2955252c27a4502b/docs/reports/2026-12-18T0517Z_p1-release-device-window-readiness.md) · [Синтаксис юнитов systemd 255](https://www.freedesktop.org/software/systemd/man/255/systemd.syntax.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-device-unit-directives-2026-12-18-02ba022e` |
| Предыдущий отчёт очереди | `efd29f078ef31fc2861976ba2955252c27a4502b` |
| Поставляемая ревизия | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат с помощником | `02ba022ee131c954d27b73922c3637cdf1d91749` |
| Родитель и предок бандла | `4c69da07b6ca94c80a9ebe2770bee7ecdeaf11de` |
| Ветка бандла | `refs/heads/codex/release-device-unit-directives-20261218` |
| SHA-256 бандла | `0ec4db8cd23121098c782fafd4072710adf622d4824d7981033baceb95128d8a` |
| SHA-256 candidate.tar | `ee72ade60b01a425078173eab755d3f96ac88e3bec9c2de9c9aa3785e4934bc4` |
| SHA-256 списка изменённых путей | `a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 Linux-архива | `2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd` |
| SHA-256 исходников Linux-архива | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` |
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
code=02ba022ee131c954d27b73922c3637cdf1d91749
parent=4c69da07b6ca94c80a9ebe2770bee7ecdeaf11de
report=efd29f078ef31fc2861976ba2955252c27a4502b
ref=refs/heads/codex/release-device-unit-directives-20261218
card=docs/handoff/P1-RELEASE-DEVICE-UNIT-DIRECTIVES-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-release-device-unit-directives.bundle
pin_dir=$(mktemp -d /tmp/xgw-release-device-unit-directives-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 0ec4db8cd23121098c782fafd4072710adf622d4824d7981033baceb95128d8a "$pin_dir/code.bundle" | sha256sum --strict -c -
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
release=210c3f9b412e010679c6c2347397439449957ee6
for revision in "$baseline" "$release"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
printf '%s  %s\n' ee72ade60b01a425078173eab755d3f96ac88e3bec9c2de9c9aa3785e4934bc4 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-device-unit-directives.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Проверьте сохранённый Linux-архив по сумме из таблицы. Если он недоступен, воспроизведите две сборки из `210c3f9b` по разделу B ТЗ `d8e4e4ec`. Для этого создайте `candidate.tar` командой `git -c tar.umask=0002 archive --format=tar "$release"` и сверьте хеш исходников из таблицы. [Приёмка сборки](https://github.com/1521572-lang/xgw/blob/d8e4e4ec4c5d228b948703c2d092629064903c0e/docs/handoff/P1-PANEL-DEVICE-FOCUS-RELEASE-THINKCENTRE-2026-12-18.md).

## B. Контракты в одноразовой VM

В госте задайте TEST_PY и XGW_INPUT_DIR на Python 3.12 с pytest и диск входов. Выполните блок обычным пользователем. Ожидаются TARGET 21/21 и REGRESSION 92/92. TARGET проверяет две версии одного фрагмента, порядок повторных назначений и сброс пустым значением, переносы строк, комментарии, перестановку без иных изменений и недоступный либо неполный фрагмент. Проверьте прежние контракты текущего процесса и юнитов. Используются фикстуры, рабочий systemd в этой фазе не опрашивается.


~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-release-device-unit-directives.XXXXXXXX)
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
}
run_tests TARGET tests/test_release_archive_window_readiness.py
run_tests REGRESSION tests/test_install_code_readiness.py tests/test_install_code_runtime.py \
    tests/test_zapret2_bundle.py
( cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 )
~~~

## C. Чтения рабочего ThinkCentre

На ThinkCentre используйте pin_dir из A. Укажите PACKED_ARCHIVE, абсолютный путь к принятому артефакту. Команда работает обычным пользователем. Сохраните локальный JSON и укажите в отчёте только агрегаты из снимка, состояние дерева и каталога, `registered_units`, счётчики и имена юнитов с отклонениями в `systemd`, а также `daemon_snapshot`, `blocked_by` и имена директив из `unit_directives`. PID, `InvocationID`, времена запуска, значения директив, содержимое файлов и приватные данные в отчёт не включайте. При недоступности чтения укажите какую фазу это затронуло. Команды установки и перезапуска в это ТЗ не входят.

~~~bash
set -euo pipefail
umask 077
archive=${PACKED_ARCHIVE:?Укажите абсолютный путь к принятому Linux-архиву}
[[ "$EUID" != 0 && "$archive" = /* && -f "$archive" ]]
( cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 )
host_work=$(mktemp -d /var/tmp/xgw-release-device-unit-host.XXXXXXXX)
for input in candidate baseline; do
    mkdir -m 700 -- "$host_work/$input"
    tar -xf "$pin_dir/$input.tar" -C "$host_work/$input"
done
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$host_work/candidate:$host_work/candidate/src" \
    /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --archive "$archive" --sha256 2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd \
    --baseline "$host_work/baseline" --root / --systemd --unit-directives \
    >"$host_work/READINESS.json" 2>"$host_work/READINESS.log"
printf 'READINESS=%s\n' "$host_work/READINESS.json"
~~~

Сопоставьте `registered_units` с отчётом 05:17 UTC. Для каждого отличающегося фрагмента приведите списки `added_locally`, `missing_locally` и `changed_values` отдельно относительно базы и архива. `reordered_only` означает перестановку строк при совпадающем составе назначений. `unclassified` означает, что установленный фрагмент не прочитан или не разобран. `null` в одном сравнении означает недоступную версию для сравнения. Эти списки описывают текстовые назначения, а состояние эффективных юнитов проверяется отдельным полем `systemd`. Сообщите фактические `daemon_snapshot` и `blocked_by`. Установка требует свежего `HEALTHY` и согласованного окна.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 480 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-device-unit-directives.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-device-unit-directives.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и базы, SHA-256 входов, PIN, IMAGE, PACKAGES, TARGET, REGRESSION, READINESS, SYSTEMD, UNIT_DIRECTIVES, SHUTDOWN и APPLY=SKIPPED. Для UNIT_DIRECTIVES дайте сравнение с обеими ревизиями и отдельно отметьте неразобранные фрагменты. Для первой незавершённой фазы укажите причину.
