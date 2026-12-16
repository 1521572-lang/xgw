# ThinkCentre · P1 · Чтение плоских SOCKS-мостов Xray к sing-box

Flash, проверьте чтение уже применённого конфига и переход между поколениями на подменённых
процессах в Ubuntu 24.04 VM. Для вложенного и плоского `settings` должны совпадать правила выбора
локального SOCKS-моста. Смена поколения должна переназначать порт, сохранять учётные данные и
удерживать прежний процесс, пока его порт указан в применённой конфигурации. Замеры FreePool должны
учитывать поколение моста, а GUI должен показывать страну удалённого сервера. Генератор продолжает
выдавать вложенный формат для текущего Xray. [Изменение формата Xray](https://github.com/XTLS/Xray-core/pull/7505) · [Схема SOCKS Xray](https://github.com/XTLS/Xray-core/blob/2c3bd12/infra/conf/socks.go).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-flat-singbox-bridges-2026-12-16-b3866232` |
| Предыдущий отчёт очереди | `b81d3778c1968195f6f5ec5baa61459111e0c757` |
| Кандидат | `b386623269b86e706952031507613fb53eda1699` |
| Родитель и предок бандла | `ac319f535e178c60b487a805ca8f2eb6b6a0e784` |
| Ветка бандла | `refs/heads/codex/xray-flat-singbox-bridges-20261216` |
| SHA-256 бандла | `18f2e74a5a719015b4ba74cd2455cf18ce87b0e21d88d01b479eda6b46c284b8` |
| SHA-256 candidate.tar | `ba39bec2fc750d3af6ac78fdab9d4b3716092ab48560d5f65eec9de98559b9c8` |
| SHA-256 parent.tar | `262e8f83a9a8b66316be96c2818f207297fa6f46348e29a007c6c10f5797ca94` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. Передайте оба tar и `sources.sha256` на отдельном диске только для чтения.
Запустите VM с созданной копией без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=b386623269b86e706952031507613fb53eda1699
parent=ac319f535e178c60b487a805ca8f2eb6b6a0e784
report=b81d3778c1968195f6f5ec5baa61459111e0c757
ref=refs/heads/codex/xray-flat-singbox-bridges-20261216
card=docs/handoff/P1-XRAY-FLAT-SINGBOX-BRIDGES-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-flat-singbox-bridges.bundle
pin_dir=$(mktemp -d /tmp/xgw-flat-bridges-pins.XXXXXXXX)
git cat-file -e "$parent^{commit}"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 18f2e74a5a719015b4ba74cd2455cf18ce87b0e21d88d01b479eda6b46c284b8 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/g1_c06_check.py docs/helpers/singbox_generation_check.py \
    docs/helpers/singbox_handover_observe.py src/xgw/apply/singbox_generation.py \
    src/xgw/apply/singbox_process.py src/xgw/generator/builder.py src/xgw/generator/singbox.py \
    src/xgw/watch/server_geo.py tests/test_freepool_traffic.py tests/test_gui_server_data.py \
    tests/test_singbox.py tests/test_singbox_generation_stream.py tests/test_singbox_generations.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/parent.tar" "$parent"
cat >"$pin_dir/sources.sha256" <<'SUMS'
ba39bec2fc750d3af6ac78fdab9d4b3716092ab48560d5f65eec9de98559b9c8  candidate.tar
262e8f83a9a8b66316be96c2818f207297fa6f46348e29a007c6c10f5797ca94  parent.tar
SUMS
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-flat-bridges.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Задайте `TEST_PY` на Python 3.12 с pytest и `XGW_INPUT_DIR` на диск с исходниками. На родителе
ожидается код `1` и пять отказов по утверждениям. Плоский мост остаётся неопознанным, порт при
переназначении сохраняется, прежнее поколение преждевременно допускается к очистке, FreePool
строит ключ без контекста моста, страна удалённого сервера пропадает. На кандидате ожидаются
`TARGET` 7/7, включая вложенный контроль, и код `0` в `CORE` и `POOL_UI`. Каждой длинной группе
дан отдельный лимит до 45 минут по итогам предыдущего прогона на этой VM.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-flat-bridges.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in parent candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
for file in test_singbox.py test_singbox_generations.py test_freepool_traffic.py test_gui_server_data.py; do
    install -m 0600 -- "$work/candidate/tests/$file" "$work/parent/tests/$file"
done
singbox=tests/test_singbox.py
generations=tests/test_singbox_generations.py
pool=tests/test_freepool_traffic.py
gui=tests/test_gui_server_data.py
drain="$generations::test_reap_keeps_previous_service_until_drain_prerequisites_are_confirmed"
flat=("$singbox::test_flat_bridge_outbound_is_recognised_by_the_login_it_carries"
    "$generations::test_remap_flat_xray_bridge_preserves_credentials_and_disjoint_port"
    "$drain[flat]" "$pool::test_flat_singbox_bridge_needs_its_pool_context"
    "$gui::test_applied_country_uses_remote_peer_from_flat_singbox_bridge")

suite() (
    phase=$1
    tree=$2
    limit=$3
    shift 3
    cd "$work/$tree" || exit
    rc=0
    timeout --kill-after=10s "$limit" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
suite BASELINE parent 5m "${flat[@]}"
suite TARGET candidate 5m "${flat[@]}" \
    "$singbox::test_bridge_outbound_is_recognised_by_the_login_it_carries" "$drain[nested]"
suite CORE candidate 45m "$singbox" "$generations" tests/test_singbox_generation_stream.py \
    tests/test_dualcore.py
suite POOL_UI candidate 45m "$pool" "$gui"
~~~

Сохраните коды, JUnit и ближайшее диагностическое сообщение для каждого отказа. В итогах отдельно
укажите, что неизвестный порт локального моста блокирует очистку, а внешний SOCKS и чужой логин
остаются вне учёта мостов. Для VM укажите фактические версии и причину каждого штатного пропуска.
Все тесты работают с подменёнными процессами или loopback внутри VM.

## C. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-flat-bridges.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-xray-flat-singbox-bridges.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа, итогами `PIN`, `IMAGE`,
`PACKAGES`, `BASELINE`, `TARGET`, `CORE`, `POOL_UI` и `SHUTDOWN`. Для рабочего шлюза укажите
`APPLY=SKIPPED`.
