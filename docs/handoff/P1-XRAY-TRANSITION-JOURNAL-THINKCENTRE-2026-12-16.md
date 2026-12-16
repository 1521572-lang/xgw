# ThinkCentre · P1 · Журнал смены ядра и конфигураций Xray

Flash, проверьте управляемое обновление `xgw cores update xray` с подменёнными бинарниками и
службами. Обе версии должны принять общую форму применённого, резервного и отложенного файлов
до записи на диск. Проверьте конфиги при запуске кандидата, возврат исходных байтов при отказе
и восстановление после прерывания записи или обмена каталогов. Штатный возврат после успешно
принятого обновления использует общую форму, которую принимает прежнее ядро. Реальные ELF
используйте для повторной проверки совместимости. [Принятая проверка двух форматов](https://github.com/1521572-lang/xgw/blob/66c3f5daac3b0c582a7666fa1f9d7d1245758901/docs/reports/2026-12-16T1835Z_p1-xray-transition-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-transition-journal-2026-12-16-80a34e14` |
| Предыдущий отчёт очереди | `66c3f5daac3b0c582a7666fa1f9d7d1245758901` |
| Кандидат | `80a34e1499d2ef6090e40c4ef79c219c38424d4d` |
| Родитель и предок бандла | `d24a6d0dda38bdec06c6e947fc948d4aef28d908` |
| Ветка бандла | `refs/heads/codex/xray-transition-journal-20261216` |
| SHA-256 бандла | `97afb41dfbc60369546b0731ee3268c339a3f4578797340fd6ca4bec625b600f` |
| SHA-256 candidate.tar | `9ff6dbe190296567f92dbd760c2529dbcb06e4d5360bca0dba540ab86ce2f4b3` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| SHA-256 flat-xray ELF | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar` и `sources.sha256` на отдельном диске только
для чтения вместе с `stable-xray` и `flat-xray` из принятого прогона. Запустите VM с созданной
копией без сетевого адаптера и ведите последовательный журнал с загрузки.
[Подготовка обоих ELF](https://github.com/1521572-lang/xgw/blob/4c7c1e3d458c09699d585027eaffeb6cc2acfca3/docs/handoff/P1-XRAY-FLAT-SETTINGS-GENERATION-THINKCENTRE-2026-12-16.md#b-подготовка-настоящих-ядер).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=80a34e1499d2ef6090e40c4ef79c219c38424d4d
parent=d24a6d0dda38bdec06c6e947fc948d4aef28d908
report=66c3f5daac3b0c582a7666fa1f9d7d1245758901
ref=refs/heads/codex/xray-transition-journal-20261216
card=docs/handoff/P1-XRAY-TRANSITION-JOURNAL-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-transition-journal.bundle
pin_dir=$(mktemp -d /tmp/xgw-transition-journal-pins.XXXXXXXX)
git cat-file -e "$parent^{commit}"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 97afb41dfbc60369546b0731ee3268c339a3f4578797340fd6ca4bec625b600f "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' packaging/xgw-core-recover@.service packaging/xgw-core.service \
    src/xgw/cores.py src/xgw/paths.py src/xgw/xraycore/update.py tests/test_cores.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 9ff6dbe190296567f92dbd760c2529dbcb06e4d5360bca0dba540ab86ce2f4b3 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-transition-journal.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Приёмка в Ubuntu 24.04 VM

Задайте `TEST_PY` на Python 3.12 с pytest и `XGW_INPUT_DIR` на диск с исходниками и ELF.
В `TARGET` ожидаются 8/8. Сверьте успешный переход и возврат, отказ запуска, ошибку обмена,
прерывание после одного файла и до и после обмена, сохранение файла при посторонней записи,
отказ при повреждённом отложенном конфиге. Подтвердите режим журнала `0600` и исходные байты
файлов после аварийного возврата. В `REGRESSION` ожидается код `0`, в `NATIVE` — 2/2.
Фаза `SCOPE` сверяет список каталогов, доступных для записи двум systemd-службам обновления.
Обе службы запускаются с `ProtectSystem=strict`, доступ к каталогу Xray добавлен в
`ReadWritePaths`. [Документация systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html#ReadWritePaths=).

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-transition-journal.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/tmp"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
cd "$work/candidate"

scope_rc=0
for unit in packaging/xgw-core.service packaging/xgw-core-recover@.service; do
    grep -Fxq 'ProtectSystem=strict' "$unit" &&
        grep -Fxq 'ReadWritePaths=/opt/xgw /var/lib/xgw -/run/xgw -/etc/xgw/xray' "$unit" ||
        scope_rc=1
done
printf 'SCOPE RC=%s\n' "$scope_rc"

suite() (
    phase=$1 limit=$2
    shift 2
    rc=0
    timeout --kill-after=10s "$limit" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        XGW_LAYOUT_STABLE_XRAY="${XGW_LAYOUT_STABLE_XRAY:-}" \
        XGW_LAYOUT_FLAT_XRAY="${XGW_LAYOUT_FLAT_XRAY:-}" PYTHONPATH=.:src:tests \
        QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
suite TARGET 5m tests/test_cores.py -k xray_format_upgrade
suite REGRESSION 45m tests/test_cores.py tests/test_applier.py tests/test_ops.py \
    tests/test_xray_transition.py -k 'not real_xray_preflight'
cat >"$work/cores.sha256" <<'SUMS'
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  stable-xray
7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f  flat-xray
SUMS
if (cd "$XGW_INPUT_DIR" && sha256sum --strict -c "$work/cores.sha256"); then
    install -m 0700 -- "$XGW_INPUT_DIR/stable-xray" "$work/stable-xray"
    install -m 0700 -- "$XGW_INPUT_DIR/flat-xray" "$work/flat-xray"
    XGW_LAYOUT_STABLE_XRAY="$work/stable-xray"
    XGW_LAYOUT_FLAT_XRAY="$work/flat-xray"
    suite NATIVE 5m tests/test_xray_transition.py::test_real_xray_preflight_in_both_directions
else
    printf 'NATIVE=BLOCKED reason=binary_missing_or_digest_mismatch\n'
fi
~~~

В отчёте приведите результаты восьми сценариев и состояние журнала и файлов после каждого
отказа с подменённой службой. Укажите причины штатных пропусков. Сохраните коды, JUnit и логи,
оставляя содержимое резервных конфигов в приватных артефактах.

## C. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-transition-journal.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-xray-transition-journal.md` с SHA ТЗ, кандидата,
родителя и предыдущего отчёта, хешами бандла, tar, образа и обоих ELF. Приведите итоги `PIN`,
`IMAGE`, `PACKAGES`, `SCOPE`, `TARGET`, `REGRESSION`, `NATIVE` и `SHUTDOWN`. Для рабочего шлюза
укажите `APPLY=SKIPPED`.
