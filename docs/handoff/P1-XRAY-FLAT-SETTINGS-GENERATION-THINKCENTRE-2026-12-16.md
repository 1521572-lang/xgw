# ThinkCentre · P1 · Выбор формата исходящих настроек Xray

Flash, в одном сеансе Ubuntu 24.04 VM проверьте генерацию XGW и временные пробы. Для текущего
`v26.11.9` сохраняется вложенный `settings`. Для ядра с диагностикой удаления `settings.servers`
генератор выбирает плоские настройки VLESS, VMess, Trojan, Shadowsocks, SOCKS и HTTP. Критерий
выбирается по бинарнику, поскольку сборка с новым форматом может ещё выводить прежнюю версию.
Многосерверные, неоднозначные и непредставимые записи должны получать явный отказ без вывода
секретов. [Удаление прежнего формата](https://github.com/XTLS/Xray-core/pull/7505) · [Диагностика Xray](https://github.com/XTLS/Xray-core/commit/2c3bd12990b3877c81e179b8402ced25347fd4b5).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-flat-settings-generation-2026-12-16-158cd23b` |
| Предыдущий отчёт очереди | `c46859121904360e672f90da5f72bdbfc7fb0bb7` |
| Кандидат | `158cd23b4187f40c1f027ddd02c7f341ceb4d930` |
| Родитель и предок бандла | `a99bd09078e4c66698c37f7b93e7a1fb6529fe2c` |
| Ветка бандла | `refs/heads/codex/xray-flat-settings-generation-20261216` |
| SHA-256 бандла | `d47a65464f3db44dbd2e3dafc362b23d3570bf7eaa696dbee2eb5d196fbbc21b` |
| SHA-256 candidate.tar | `cf9dffc22b482b9302b1893c5b4a21c7085b7a8333236cbb8cc5afe84cacf413` |
| SHA-256 parent.tar | `e46b77b4afcc35892c6dded88171294bde68190076ee38e714e17d2d71daae97` |
| Текущий Xray | `v26.11.9`, архив `xray-linux-64.zip`, SHA-256 `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |
| Xray с удалённым вложенным форматом | `XTLS/Xray-core@2c3bd12990b3877c81e179b8402ced25347fd4b5` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. В гостя передайте оба tar и `sources.sha256` на отдельном диске только для
чтения. Запустите VM с созданной копией без сетевого адаптера и ведите последовательный журнал.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=158cd23b4187f40c1f027ddd02c7f341ceb4d930
parent=a99bd09078e4c66698c37f7b93e7a1fb6529fe2c
report=c46859121904360e672f90da5f72bdbfc7fb0bb7
ref=refs/heads/codex/xray-flat-settings-generation-20261216
card=docs/handoff/P1-XRAY-FLAT-SETTINGS-GENERATION-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-flat-settings-generation.bundle
pin_dir=$(mktemp -d /tmp/xgw-flat-generation-pins.XXXXXXXX)
git cat-file -e "$parent^{commit}"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' d47a65464f3db44dbd2e3dafc362b23d3570bf7eaa696dbee2eb5d196fbbc21b "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' src/xgw/cli.py src/xgw/engine.py src/xgw/freepool/probe.py \
    src/xgw/generator/builder.py src/xgw/parsers/convert.py src/xgw/watch/shadow.py \
    src/xgw/xraycore/binary.py tests/test_xray_outbound_layout.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/parent.tar" "$parent"
cat >"$pin_dir/sources.sha256" <<'SUMS'
cf9dffc22b482b9302b1893c5b4a21c7085b7a8333236cbb8cc5afe84cacf413  candidate.tar
e46b77b4afcc35892c6dded88171294bde68190076ee38e714e17d2d71daae97  parent.tar
SUMS
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-flat-generation.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Подготовка настоящих ядер

Подготовьте каждое ядро отдельно на хосте или в подготовительном сетевом сеансе одноразовой VM.
Для текущего ядра используйте официальный Linux amd64 ZIP, проверьте SHA-256 до распаковки. Для
плоского формата используйте Xray из закреплённого upstream SHA. Соберите его из чистого Git checkout
с Go 1.27, проверкой модулей по `go.sum` и записью ревизии в ELF. Перенесите доступные ядра и их
`cores.sha256` гостю. Запишите SHA-256 обоих ELF, результат `go version -m` для сборки и источники.
Если одно ядро недоступно, отметьте его фазу `BLOCKED` с конкретной причиной и выполните остальные.

~~~bash
set -euo pipefail
asset_dir=$(mktemp -d /tmp/xgw-flat-xray-assets.XXXXXXXX)
prepare_stable() (
    cd "$asset_dir" || exit
    curl -q --proto '=https' --proto-redir '=https' -fLsS -o stable.zip \
        https://github.com/XTLS/Xray-core/releases/download/v26.11.9/xray-linux-64.zip || exit
    printf '%s  %s\n' b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 stable.zip \
        | sha256sum --strict -c - || exit
    unzip -p stable.zip xray >stable-xray || exit
    test -s stable-xray || exit
    chmod 0700 stable-xray
)
if ! prepare_stable; then
    rm -f -- "$asset_dir/stable-xray"
    printf 'NATIVE_STABLE_PREPARE=BLOCKED\n'
fi

prepare_flat() (
    upstream=2c3bd12990b3877c81e179b8402ced25347fd4b5
    checkout="$asset_dir/upstream"
    git init --quiet "$checkout" || exit
    git -C "$checkout" fetch --no-tags --depth=1 https://github.com/XTLS/Xray-core.git "$upstream" || exit
    git -C "$checkout" checkout --detach FETCH_HEAD || exit
    [[ "$(git -C "$checkout" rev-parse HEAD)" == "$upstream" ]] || exit 1
    cd "$checkout" || exit
    CGO_ENABLED=0 GOOS=linux GOARCH=amd64 GOTOOLCHAIN=local \
        go build -mod=readonly -trimpath -buildvcs=true -o "$asset_dir/flat-xray" ./main || exit
    GOTOOLCHAIN=local go mod verify || exit
    git diff --exit-code || exit
    go version -m "$asset_dir/flat-xray" | tee "$asset_dir/flat-build.txt" || exit
    rg -F "vcs.revision=$upstream" "$asset_dir/flat-build.txt" || exit
    rg -F 'vcs.modified=false' "$asset_dir/flat-build.txt" || exit
)
if ! prepare_flat; then
    rm -f -- "$asset_dir/flat-xray"
    printf 'NATIVE_FLAT_PREPARE=BLOCKED\n'
fi
(
    cd "$asset_dir"
    for core in stable-xray flat-xray; do
        if [[ -s "$core" ]]; then sha256sum -- "$core"; fi
    done >cores.sha256
)
printf 'CORE_ASSETS=%s\n' "$asset_dir"
~~~

## C. Прогон в Ubuntu 24.04 VM

Задайте `TEST_PY` на Python 3.12 с pytest и `XGW_INPUT_DIR` на диск с исходниками и доступными ядрами.
На родителе ожидаются два отказа: сборка и временные пробы оставляют вложенную запись. На кандидате
ожидаются TARGET 17/17 и код 0 в обеих смежных группах. В фазах `NATIVE_STABLE` и `NATIVE_FLAT`
ожидайте по одному успешному тесту. На современном Xray он проверяет плоский комплект всех шести
протоколов и отдельно подтверждает явный отказ на вложенном. Укажите причины штатных пропусков.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-flat-generation.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
if [[ -s "$XGW_INPUT_DIR/cores.sha256" ]]; then
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- cores.sha256)
fi
for tree in parent candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
file=tests/test_xray_outbound_layout.py
install -m 0600 -- "$work/candidate/$file" "$work/parent/$file"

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
suite BASELINE parent 5m "$file::test_assembly_uses_the_selected_binary_layout" \
    "$file::test_temporary_xray_probes_use_flat_settings_when_required"
suite TARGET candidate 5m "$file" -k 'not real_xray_outbound_layout'
suite GENERATION candidate 45m tests/test_generator.py tests/test_engine.py tests/test_cli_commands.py
suite PROBES candidate 45m tests/test_freepool.py tests/test_freepool_cancel.py \
    tests/test_freepool_backend.py tests/test_shadow.py tests/test_ops.py
for core in stable flat; do
    phase="NATIVE_${core^^}"
    if [[ -s "$XGW_INPUT_DIR/cores.sha256" ]] &&
            awk -v file="$core-xray" '$2 == file {found=1} END {exit !found}' "$XGW_INPUT_DIR/cores.sha256"; then
        install -m 0700 -- "$XGW_INPUT_DIR/$core-xray" "$work/$core-xray"
        printf -v "XGW_LAYOUT_${core^^}_XRAY" '%s' "$work/$core-xray"
        "$work/$core-xray" version | tee "$work/$phase-version.log"
        suite "$phase" candidate 5m "$file::test_real_xray_outbound_layout[$core]"
    else
        printf '%s=BLOCKED reason=binary_unavailable\n' "$phase"
    fi
done
~~~

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-flat-generation.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-xray-flat-settings-generation.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar, образа и обоих ELF. Приведите итоги
`PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `GENERATION`, `PROBES`, `NATIVE_STABLE`,
`NATIVE_FLAT` и `SHUTDOWN`. Для рабочего шлюза укажите `APPLY=SKIPPED`.
