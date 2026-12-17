# ThinkCentre · P1 · Готовность рабочего шлюза к установке архива панели

Архив `ec829c6a` прошёл браузерную и системную приёмку. Сверьте его с рабочей базой `1914cda3`, проверьте пять эффективных юнитов systemd и снимок готовности шлюза. Контракты сначала проходят в отдельной VM. Рабочий шлюз только читается. Даже при пустом списке блокеров для установки нужно согласованное окно.

[Системная приёмка архива](https://github.com/1521572-lang/xgw/blob/4a22a44abb8aa1339147757d49e6ea82c2d0eff6/docs/reports/2026-12-17T2338Z_p1-release-panel-dialog-system.md) · [Предыдущие чтения шлюза](https://github.com/1521572-lang/xgw/blob/210586f45de2eb170e2b9abae744c4dbbfff8551/docs/reports/2026-12-17T1607Z_p1-release-accepted-window-readiness.md) · [Документация `systemctl show`](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-panel-window-readiness-2026-12-17-5a480b15` |
| Предыдущий отчёт очереди | `4a22a44abb8aa1339147757d49e6ea82c2d0eff6` |
| Поставляемая ревизия | `ec829c6ae5553d2dbee88afa20f347ae82e500c0` |
| Кандидат с помощником | `5a480b15ae8439e65d1e2f567b72f97467bb085d` |
| Родитель и предок бандла | `a10d861633275e282060917417d7de62b001d15c` |
| Ветка бандла | `refs/heads/codex/release-panel-window-readiness-20261217` |
| SHA-256 бандла | `a392f93f0624431ed4a800fd84cd67c34ca1e7726a61928227f4c83762afc010` |
| SHA-256 candidate.tar | `7caa1086ab64295e2bce6abae19892e5b314f8e3f0d2af8241f61cdb98178c37` |
| SHA-256 списка изменённых путей | `a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 Linux-архива | `6aa7e828133676e20c182d67bc4844cb962a496bc858064d70ea88deb8d588e7` |
| SHA-256 исходников Linux-архива | `a9125ab9e96fc45f6ae4c081d5528944671a2e2254ca5d25836f427c508bb807` |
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
code=5a480b15ae8439e65d1e2f567b72f97467bb085d
parent=a10d861633275e282060917417d7de62b001d15c
report=4a22a44abb8aa1339147757d49e6ea82c2d0eff6
ref=refs/heads/codex/release-panel-window-readiness-20261217
card=docs/handoff/P1-RELEASE-PANEL-WINDOW-READINESS-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-release-panel-window-readiness.bundle
pin_dir=$(mktemp -d /tmp/xgw-release-panel-window-readiness-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a392f93f0624431ed4a800fd84cd67c34ca1e7726a61928227f4c83762afc010 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
release=ec829c6ae5553d2dbee88afa20f347ae82e500c0
for revision in "$baseline" "$release"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
printf '%s  %s\n' 7caa1086ab64295e2bce6abae19892e5b314f8e3f0d2af8241f61cdb98178c37 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-panel-window-readiness.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Проверьте сохранённый Linux-архив по сумме из таблицы. Если он недоступен, соберите архив из `ec829c6a` по разделу B ТЗ `e2b765ef`. Для этого создайте `candidate.tar` командой `git -c tar.umask=0002 archive --format=tar "$release"` и сверьте хеш исходников из таблицы. [Приёмка сборки](https://github.com/1521572-lang/xgw/blob/e2b765ef240fbf7fcdd385f7c132964f003dd76f/docs/handoff/P1-PANEL-SOURCE-DIALOG-RELEASE-THINKCENTRE-2026-12-17.md).

## B. Контракты в одноразовой VM

В госте задайте TEST_PY и XGW_INPUT_DIR на Python 3.12 с pytest и диск входов. Выполните блок обычным пользователем. Ожидаются TARGET 6/6 и REGRESSION 83/83. Контракты проверяют вывод с чистыми юнитами, перекрывающим фрагментом, drop-in, ожидающим перечитыванием, неполным ответом и тайм-аутом. Используются фикстуры, рабочий systemd в этой фазе не опрашивается.


~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-release-panel-window-readiness.XXXXXXXX)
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

На ThinkCentre используйте pin_dir из A. Укажите PACKED_ARCHIVE, абсолютный путь к принятому артефакту. Команда работает обычным пользователем. Сохраните локальный JSON и укажите в отчёте только агрегаты из снимка, состояние дерева и каталога, `registered_units`, счётчики и имена юнитов с отклонениями в `systemd`, а также `blocked_by`. При недоступности чтения укажите какую фазу это затронуло. Команды установки и перезапуска в это ТЗ не входят.

~~~bash
set -euo pipefail
umask 077
archive=${PACKED_ARCHIVE:?Укажите абсолютный путь к принятому Linux-архиву}
[[ "$EUID" != 0 && "$archive" = /* && -f "$archive" ]]
( cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 )
host_work=$(mktemp -d /var/tmp/xgw-release-panel-window-host.XXXXXXXX)
for input in candidate baseline; do
    mkdir -m 700 -- "$host_work/$input"
    tar -xf "$pin_dir/$input.tar" -C "$host_work/$input"
done
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$host_work/candidate:$host_work/candidate/src" \
    /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --archive "$archive" --sha256 6aa7e828133676e20c182d67bc4844cb962a496bc858064d70ea88deb8d588e7 \
    --baseline "$host_work/baseline" --root / --systemd \
    >"$host_work/READINESS.json" 2>"$host_work/READINESS.log"
printf 'READINESS=%s\n' "$host_work/READINESS.json"
~~~

Сопоставьте `registered_units` с предыдущим чтением. Для systemd ожидаются пять ответов: `xgw.service`, `xgw-net.service`, `xgw-core.service` и два экземпляра `xgw-core-recover@`. Укажите отдельно недоступные ответы, неподходящие фрагменты, drop-in и ожидающее перечитывание. Пустой `blocked_by` подтверждает техническую готовность на момент чтения. Установку согласовывает владелец.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-panel-window-readiness.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-panel-window-readiness.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и базы, SHA-256 входов, PIN, IMAGE, PACKAGES, TARGET, REGRESSION, READINESS, SYSTEMD, SHUTDOWN и APPLY=SKIPPED. Для первой незавершённой фазы укажите причину.
