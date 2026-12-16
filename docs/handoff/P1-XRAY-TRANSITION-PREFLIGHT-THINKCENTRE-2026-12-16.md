# ThinkCentre · P1 · Предварительная проверка перехода и возврата Xray

Flash, проверьте `xgw cores preflight-xray` в Ubuntu 24.04 VM. Для применённого, резервного и
отложенного конфигов команда ищет форму исходящих настроек, которую принимают текущее и
кандидатное ядра. При применённом конфиге отдельно проверяется его исходная форма на текущем
ядре. Проверка обходится без записи конфигов, замены бинарника или перезапуска службы.
[Отчёт по принятым форматам](https://github.com/1521572-lang/xgw/blob/d3c0e19cc12bf87723309d67e20ce3f5c0695c3e/docs/reports/2026-12-16T1800Z_p1-xray-flat-settings-generation-r2.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-transition-preflight-2026-12-16-17636650` |
| Предыдущий отчёт очереди | `d3c0e19cc12bf87723309d67e20ce3f5c0695c3e` |
| Кандидат | `17636650b856734b8d7c45ac37b49ce52d04a5ac` |
| Родитель и предок бандла | `7ec1da9ab19f51e4287de319f4870bbae048bdd7` |
| Ветка бандла | `refs/heads/codex/xray-transition-preflight-20261216` |
| SHA-256 бандла | `044cc443aa1f0a57f68e2c4f3329f5221635e811c43e5c4174b35c7e9e4eb1aa` |
| SHA-256 candidate.tar | `3d2006c56f5ab156bb63ff1cc7693c9a2fdf32fdd4786783ee70ac0cc407dadb` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| SHA-256 flat-xray ELF | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar` и `sources.sha256` на отдельном диске только
для чтения. Туда же положите `stable-xray` и `flat-xray` из принятого прогона генератора. Если
ядра нужно восстановить, сверьте хеши извлечённых ELF из таблицы. Запустите VM с созданной копией
без сетевого адаптера и ведите последовательный журнал с загрузки.
[Подготовка обоих ELF](https://github.com/1521572-lang/xgw/blob/4c7c1e3d458c09699d585027eaffeb6cc2acfca3/docs/handoff/P1-XRAY-FLAT-SETTINGS-GENERATION-THINKCENTRE-2026-12-16.md#b-подготовка-настоящих-ядер).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=17636650b856734b8d7c45ac37b49ce52d04a5ac
parent=7ec1da9ab19f51e4287de319f4870bbae048bdd7
report=d3c0e19cc12bf87723309d67e20ce3f5c0695c3e
ref=refs/heads/codex/xray-transition-preflight-20261216
card=docs/handoff/P1-XRAY-TRANSITION-PREFLIGHT-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-transition-preflight.bundle
pin_dir=$(mktemp -d /tmp/xgw-transition-pins.XXXXXXXX)
git cat-file -e "$parent^{commit}"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 044cc443aa1f0a57f68e2c4f3329f5221635e811c43e5c4174b35c7e9e4eb1aa "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' src/xgw/cli.py src/xgw/xraycore/update.py tests/test_xray_transition.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 3d2006c56f5ab156bb63ff1cc7693c9a2fdf32fdd4786783ee70ac0cc407dadb candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-transition.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Приёмка в Ubuntu 24.04 VM

Задайте `TEST_PY` на Python 3.12 с pytest, а `XGW_INPUT_DIR` на диск с исходниками и ELF.
`TARGET` должен дать 6/6. Сверьте коды `0` и `1` CLI, проверку всех трёх файлов, блокировку
при несовместимом ядре для возврата, изменение файла во время проверки, незавершённое применение,
отсутствующий и повреждённый применённый конфиг. Проверка должна сохранять исходные байты,
пропускать временное создание TUN и исключать подробности ядра из отчёта. `NATIVE` должен дать
2/2 на настоящих ядрах в обоих направлениях. Для `REGRESSION` ожидается код `0`, укажите причины
штатных пропусков. При проблеме с ELF сохраните результаты смежных фаз и укажите `NATIVE=BLOCKED`.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-transition.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/tmp"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
cd "$work/candidate"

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
suite TARGET 5m tests/test_xray_transition.py -k 'not real_xray_preflight'
suite REGRESSION 45m tests/test_cores.py tests/test_ops.py tests/test_cli_commands.py
cat >"$work/cores.sha256" <<'SUMS'
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  stable-xray
7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f  flat-xray
SUMS
if (cd "$XGW_INPUT_DIR" && sha256sum --strict -c "$work/cores.sha256"); then
    install -m 0700 -- "$XGW_INPUT_DIR/stable-xray" "$work/stable-xray"
    install -m 0700 -- "$XGW_INPUT_DIR/flat-xray" "$work/flat-xray"
    XGW_LAYOUT_STABLE_XRAY="$work/stable-xray"
    XGW_LAYOUT_FLAT_XRAY="$work/flat-xray"
    "$work/stable-xray" version | tee "$work/stable-version.log"
    "$work/flat-xray" version | tee "$work/flat-version.log"
    suite NATIVE 5m tests/test_xray_transition.py::test_real_xray_preflight_in_both_directions
else
    printf 'NATIVE=BLOCKED reason=binary_missing_or_digest_mismatch\n'
fi
~~~

В отчёте приведите итог обоих направлений. При переходе к плоскому формату `converted` равно
`6` для применённого конфига. При возврате текущий плоский комплект должны принять оба ядра,
а `converted` равно `0`. Отдельно укажите отсутствие изменений исходных файлов и первый отказ
для любой незавершённой фазы. Сохраните коды, JUnit и логи.

## C. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-transition.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-xray-transition-preflight.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar, образа и ELF. Приведите итоги `PIN`,
`IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `NATIVE` и `SHUTDOWN`. Для рабочего шлюза укажите
`APPLY=SKIPPED`.
