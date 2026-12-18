# ThinkCentre · P1 · Готовность шлюза к установке архива с исправлением фокуса

Архив `210c3f9b` принят в браузерах и в системном стенде. Сверьте его с рабочей базой `1914cda3`, пятью эффективными юнитами systemd и текущим снимком шлюза. Новый помощник подтверждает, что снимок создан после начала текущего процесса демона. Для этого он читает идентификатор процесса до и после чтения снимка и берёт точное время запуска через D-Bus. В госте воспроизведите снимок предыдущего процесса в той же секунде. Рабочий шлюз только читается. Даже при пустом списке блокеров для установки нужно согласованное окно.

[Отчёт повторной системной приёмки](https://github.com/1521572-lang/xgw/blob/f240418934808e55bf1a80e2d588e3ec655561c3/docs/reports/2026-12-18T0416Z_p1-noble-stand-cleanup.md) · [Предыдущие чтения шлюза](https://github.com/1521572-lang/xgw/blob/b2e320a1b0d0d091ede67652adcdbcd2bd793cf7/docs/reports/2026-12-17T2359Z_p1-release-panel-window-readiness.md) · [Свойства служб systemd](https://freedesktop.org/software/systemd/man/latest/org.freedesktop.systemd1.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-device-window-readiness-2026-12-18-a3c571c1` |
| Предыдущий отчёт очереди | `f240418934808e55bf1a80e2d588e3ec655561c3` |
| Поставляемая ревизия | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат с помощником | `a3c571c15cc2a7f41a51ca60480787dadf6f0c99` |
| Родитель и предок бандла | `1c38803823fe123e63cf0644ee7350ce69b290b6` |
| Ветка бандла | `refs/heads/codex/release-device-window-readiness-20261218` |
| SHA-256 бандла | `4149be2b44297a3db1b4087f93eb88f21735ee2cd00af22ebb378d10fb5806c1` |
| SHA-256 candidate.tar | `5a923ccbb1a735e6d285eb08be5b781e312d455c7996bfc4501d55011e979db3` |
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
code=a3c571c15cc2a7f41a51ca60480787dadf6f0c99
parent=1c38803823fe123e63cf0644ee7350ce69b290b6
report=f240418934808e55bf1a80e2d588e3ec655561c3
ref=refs/heads/codex/release-device-window-readiness-20261218
card=docs/handoff/P1-RELEASE-DEVICE-WINDOW-READINESS-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-release-device-window-readiness.bundle
pin_dir=$(mktemp -d /tmp/xgw-release-device-window-readiness-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 4149be2b44297a3db1b4087f93eb88f21735ee2cd00af22ebb378d10fb5806c1 "$pin_dir/code.bundle" | sha256sum --strict -c -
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
printf '%s  %s\n' 5a923ccbb1a735e6d285eb08be5b781e312d455c7996bfc4501d55011e979db3 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-device-window-readiness.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Проверьте сохранённый Linux-архив по сумме из таблицы. Если он недоступен, воспроизведите две сборки из `210c3f9b` по разделу B ТЗ `d8e4e4ec`. Для этого создайте `candidate.tar` командой `git -c tar.umask=0002 archive --format=tar "$release"` и сверьте хеш исходников из таблицы. [Приёмка сборки](https://github.com/1521572-lang/xgw/blob/d8e4e4ec4c5d228b948703c2d092629064903c0e/docs/handoff/P1-PANEL-DEVICE-FOCUS-RELEASE-THINKCENTRE-2026-12-18.md).

## B. Контракты в одноразовой VM

В госте задайте TEST_PY и XGW_INPUT_DIR на Python 3.12 с pytest и диск входов. Выполните блок обычным пользователем. Ожидаются TARGET 16/16 и REGRESSION 83/83. TARGET проверяет текущий процесс, снимок предыдущего процесса в ту же секунду, смену запуска при неизменном PID, неполный ответ, тайм-аут и истёкший снимок. Прежние сценарии юнитов тоже должны пройти. Используются фикстуры, рабочий systemd в этой фазе не опрашивается.


~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-release-device-window-readiness.XXXXXXXX)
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

На ThinkCentre используйте pin_dir из A. Укажите PACKED_ARCHIVE, абсолютный путь к принятому артефакту. Команда работает обычным пользователем. Сохраните локальный JSON и укажите в отчёте только агрегаты из снимка, состояние дерева и каталога, `registered_units`, счётчики и имена юнитов с отклонениями в `systemd`, а также `daemon_snapshot` и `blocked_by`. PID, `InvocationID`, времена запуска и приватные данные в отчёт не включайте. При недоступности чтения укажите какую фазу это затронуло. Команды установки и перезапуска в это ТЗ не входят.

~~~bash
set -euo pipefail
umask 077
archive=${PACKED_ARCHIVE:?Укажите абсолютный путь к принятому Linux-архиву}
[[ "$EUID" != 0 && "$archive" = /* && -f "$archive" ]]
( cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 )
host_work=$(mktemp -d /var/tmp/xgw-release-device-window-host.XXXXXXXX)
for input in candidate baseline; do
    mkdir -m 700 -- "$host_work/$input"
    tar -xf "$pin_dir/$input.tar" -C "$host_work/$input"
done
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$host_work/candidate:$host_work/candidate/src" \
    /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --archive "$archive" --sha256 2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd \
    --baseline "$host_work/baseline" --root / --systemd \
    >"$host_work/READINESS.json" 2>"$host_work/READINESS.log"
printf 'READINESS=%s\n' "$host_work/READINESS.json"
~~~

Сопоставьте `registered_units` с предыдущим чтением. Для systemd ожидаются пять ответов: `xgw.service`, `xgw-net.service`, `xgw-core.service` и два экземпляра `xgw-core-recover@`. Укажите отдельно недоступные ответы, неподходящие фрагменты, drop-in и ожидающее перечитывание. `daemon_snapshot=current` подтверждает соответствие свежего снимка текущему процессу на момент чтения. `previous` сопровождается блокером `XGW_SNAPSHOT_PREDATES_DAEMON`, `changed` — `SYSTEMD_DAEMON_CHANGED_DURING_READ`, `unconfirmed` — `SYSTEMD_DAEMON_STATE_UNCONFIRMED`. Для `not_fresh` остаётся имеющийся блокер снимка. Пустой `blocked_by` подтверждает техническую готовность на момент чтения. Установку согласовывает владелец.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 480 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-device-window-readiness.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-device-window-readiness.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и базы, SHA-256 входов, PIN, IMAGE, PACKAGES, TARGET, REGRESSION, READINESS, SYSTEMD, SHUTDOWN и APPLY=SKIPPED. В READINESS приведите `daemon_snapshot` и список блокеров. Для первой незавершённой фазы укажите причину.
