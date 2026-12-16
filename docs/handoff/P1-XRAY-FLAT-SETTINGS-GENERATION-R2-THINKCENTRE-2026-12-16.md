# ThinkCentre · P1 · Повтор приёмки выбора формата Xray

Flash, повторите проверку с исправленной фикстурой. Первый прогон подтвердил оба настоящих ядра и
смежные группы. В сценарии сборки имя узла оставалось неопределённым до проверки формата. Теперь
тест явно извлекает единственный разобранный узел. Повторите исходный отказ, затем проверьте, что с
исправленной фикстурой дореализационный код отказывает в двух сценариях по формату, а кандидат
проходит весь блок. [Первый отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/7a3fc4d75d9fdabdb2021141abca302122c1b422/docs/reports/2026-12-16T1740Z_p1-xray-flat-settings-generation.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-flat-settings-generation-r2-2026-12-16-a6c475c5` |
| Предыдущий отчёт очереди | `7a3fc4d75d9fdabdb2021141abca302122c1b422` |
| Кандидат | `a6c475c5d11e638f37f4d03246b0a79f14056548` |
| Родитель и предок бандла | `6c3dcd367654f7135f65701e41e30952b9d27b7f` |
| Ревизия первого прогона | `158cd23b4187f40c1f027ddd02c7f341ceb4d930` |
| Дореализационная ревизия | `a99bd09078e4c66698c37f7b93e7a1fb6529fe2c` |
| Ветка бандла | `refs/heads/codex/xray-flat-settings-generation-r2-20261216` |
| SHA-256 бандла | `2a9555c2d3453abdddfb1e849d519c9ab2256ab0417b4319b2deebce170e1f6c` |
| SHA-256 candidate.tar | `cd7c7a37fca9a276c2259c1279355012592133ccd178117465b6dc219f366f3d` |
| SHA-256 first.tar | `cf9dffc22b482b9302b1893c5b4a21c7085b7a8333236cbb8cc5afe84cacf413` |
| SHA-256 baseline.tar | `e46b77b4afcc35892c6dded88171294bde68190076ee38e714e17d2d71daae97` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| SHA-256 flat-xray ELF | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. Передайте три tar и `sources.sha256` на отдельном диске только для чтения.
Туда же положите `stable-xray` и `flat-xray` из первого прогона. Если их нужно восстановить,
используйте подготовку из раздела B первого ТЗ и сверьте хеши ELF из таблицы. Запустите VM с
созданной копией без сетевого адаптера и ведите последовательный журнал с загрузки.
[Первое ТЗ, подготовка двух ядер](https://github.com/1521572-lang/xgw/blob/4c7c1e3d458c09699d585027eaffeb6cc2acfca3/docs/handoff/P1-XRAY-FLAT-SETTINGS-GENERATION-THINKCENTRE-2026-12-16.md#b-подготовка-настоящих-ядер).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=a6c475c5d11e638f37f4d03246b0a79f14056548
parent=6c3dcd367654f7135f65701e41e30952b9d27b7f
first=158cd23b4187f40c1f027ddd02c7f341ceb4d930
baseline=a99bd09078e4c66698c37f7b93e7a1fb6529fe2c
report=7a3fc4d75d9fdabdb2021141abca302122c1b422
ref=refs/heads/codex/xray-flat-settings-generation-r2-20261216
card=docs/handoff/P1-XRAY-FLAT-SETTINGS-GENERATION-R2-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-flat-settings-generation-r2.bundle
pin_dir=$(mktemp -d /tmp/xgw-flat-generation-r2-pins.XXXXXXXX)
git cat-file -e "$parent^{commit}"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 2a9555c2d3453abdddfb1e849d519c9ab2256ab0417b4319b2deebce170e1f6c "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$first"
test "$(git rev-parse "$first^")" = "$baseline"
test "$(git diff --name-only "$parent" "$code")" = tests/test_xray_outbound_layout.py
git diff --exit-code "$first" "$code" -- src
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/first.tar" "$first"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
cat >"$pin_dir/sources.sha256" <<'SUMS'
cd7c7a37fca9a276c2259c1279355012592133ccd178117465b6dc219f366f3d  candidate.tar
cf9dffc22b482b9302b1893c5b4a21c7085b7a8333236cbb8cc5afe84cacf413  first.tar
e46b77b4afcc35892c6dded88171294bde68190076ee38e714e17d2d71daae97  baseline.tar
SUMS
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-flat-generation-r2.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и приёмка

Задайте `TEST_PY` на Python 3.12 с pytest, а `XGW_INPUT_DIR` на диск с исходниками и ELF.
`FIRST` должен подтвердить `NameError` первого прогона. В `BASELINE` ожидаются два отказа по
вложенному формату на дореализационной ревизии с исправленным файлом тестов. `TARGET` ожидает 17/17,
`GENERATION` — 150/150, `PROBES` — 163 прошедших и четыре штатных пропуска, `NATIVE_STABLE`
и `NATIVE_FLAT` — по одной успешной проверке. При недоступном или несовпадающем ELF отметьте
соответствующую фазу как `BLOCKED` и сохраните остальные результаты.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-flat-generation-r2.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in first baseline candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
file=tests/test_xray_outbound_layout.py
install -m 0600 -- "$work/candidate/$file" "$work/baseline/$file"
assembly="$file::test_assembly_uses_the_selected_binary_layout"
temporary="$file::test_temporary_xray_probes_use_flat_settings_when_required"

suite() (
    phase=$1 tree=$2 limit=$3
    shift 3
    cd "$work/$tree" || exit
    rc=0
    timeout --kill-after=10s "$limit" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        XGW_LAYOUT_STABLE_XRAY="${XGW_LAYOUT_STABLE_XRAY:-}" \
        XGW_LAYOUT_FLAT_XRAY="${XGW_LAYOUT_FLAT_XRAY:-}" \
        PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
suite FIRST first 5m "$assembly"
suite BASELINE baseline 5m "$assembly" "$temporary"
suite TARGET candidate 5m "$file" -k 'not real_xray_outbound_layout'
suite GENERATION candidate 45m tests/test_generator.py tests/test_engine.py tests/test_cli_commands.py
suite PROBES candidate 45m tests/test_freepool.py tests/test_freepool_cancel.py \
    tests/test_freepool_backend.py tests/test_shadow.py tests/test_ops.py

for core in stable flat; do
    phase="NATIVE_${core^^}"
    case $core in
        stable) digest=e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d ;;
        flat) digest=7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f ;;
    esac
    if (cd "$XGW_INPUT_DIR" && printf '%s  %s\n' "$digest" "$core-xray" | sha256sum --strict -c -); then
        install -m 0700 -- "$XGW_INPUT_DIR/$core-xray" "$work/$core-xray"
        printf -v "XGW_LAYOUT_${core^^}_XRAY" '%s' "$work/$core-xray"
        "$work/$core-xray" version | tee "$work/$phase-version.log"
        suite "$phase" candidate 5m "$file::test_real_xray_outbound_layout[$core]"
    else
        printf '%s=BLOCKED reason=binary_missing_or_digest_mismatch\n' "$phase"
    fi
done
~~~

Сохраните коды, JUnit и ближайшее диагностическое сообщение каждого отказа. Укажите формы `settings`,
переданные в валидатор в сценарии сборки, причины четырёх штатных пропусков и результаты
`xray run -test` для обоих ELF. Для плоского ядра зафиксируйте также ожидаемый отказ на вложенном
наборе.

## C. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-flat-generation-r2.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-xray-flat-settings-generation-r2.md` с SHA ТЗ,
кандидата, родителя, первого прогона, дореализационной ревизии и предыдущего отчёта, хешами бандла,
tar, образа и обоих ELF. Приведите итоги `PIN`, `IMAGE`, `PACKAGES`, `FIRST`, `BASELINE`, `TARGET`,
`GENERATION`, `PROBES`, `NATIVE_STABLE`, `NATIVE_FLAT` и `SHUTDOWN`. Для рабочего шлюза укажите
`APPLY=SKIPPED`.
