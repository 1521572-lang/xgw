# ThinkCentre · P1 · Сводная приёмка 43 пропусков Unit and Qt на настоящих Xray

В полной приёмке 15:43 UTC прошли 5451 проверка, 88 были штатно пропущены. Из них 43 требуют закреплённых бинарников Xray и могут выполниться без root в изолированной VM. Выполните эти 43 сценария с Xray 26.11.9 и принятой flat-ревизией. Используйте подготовленный кеш Noble из отчёта 16:41 UTC. Сверьте точные идентификаторы тестов с сохранённым JUnit полной приёмки. Рабочий шлюз — APPLY=SKIPPED.

[Полная приёмка](https://github.com/1521572-lang/xgw/blob/ac4ac69c38a87157d3c3bd41bbd0f53fbc560371/docs/reports/2026-12-19T1543Z_p1-noble-unit-qt-baseline.md) · [Принятый кеш Qt](https://github.com/1521572-lang/xgw/blob/947c8aedbb9bd4b4a5e633a7fabce649e7312451/docs/reports/2026-12-19T1641Z_p2-noble-qt-image-reuse.md) · [Проверка двух форматов Xray](https://github.com/1521572-lang/xgw/blob/66c3f5daac3b0c582a7666fa1f9d7d1245758901/docs/reports/2026-12-16T1835Z_p1-xray-transition-preflight.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-noble-xray-native-inventory-2026-12-19-3e9e4b81 |
| Предыдущий отчёт очереди | 947c8aedbb9bd4b4a5e633a7fabce649e7312451 |
| Кандидат | 3e9e4b814f867fb5041873fdecef463b394a937c |
| Родитель и предок бандла | 85f0bdda5c1494aa7db12082b66324292ad75dda |
| Ветка бандла | refs/heads/codex/noble-xray-native-inventory-20261219 |
| SHA-256 бандла | 27bb8a81e34055bfc6450741d69f0c9dbcf7f6df2f107345260fe9e0e5ab455a |
| SHA-256 candidate.tar | f0b730ad608eff384070114377e3cef78a479e41294f826fd66ddddec0a40e0f |
| SHA-256 списка изменённых путей | 73baa8362ff8b6bbd8654fa0cf3c424e134d583d1ddb75f2e0e08d6fa9ecb575 |
| Принятый Linux-архив, ревизия | a8046707e2c342f6b88f372a8ddee0c4e2516e44 |
| SHA-256 принятого Linux-архива | c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |
| SHA-256 кеша Qt | 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb |
| SHA-256 инвентаря Qt | cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 |
| SHA-256 записи кеша | dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 |
| SHA-256 стабильного архива Xray 26.11.9 | b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 |
| SHA-256 стабильного ELF Xray | e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d |
| SHA-256 flat-xray ELF | 7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f |
| Предыдущий полный JUnit | 5539 случаев, 5451 успешная проверка, 88 штатных пропусков, 0 падений и ошибок; SHA-256 зафиксировать при передаче |

## A. Закрепление исходников и кеша

На хосте задайте TASK_SHA, XGW_QT_CACHE_DIR (сохранённый локальный кеш), XGW_STABLE_ARCHIVE, XGW_FLAT_XRAY (принятый ELF), XGW_GRPC_INPUT_DIR с проверенными колёсами из приёмки gRPC, XGW_FULL_JUNIT из отчёта 15:43 UTC. Если предыдущий JUnit недоступен, выполните остальные фазы и отметьте INVENTORY=BLOCKED. Поставляемые файлы совпадают с принятым архивом. Все файлы входов копируются для передачи гостю только для чтения.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
cache_dir=${XGW_QT_CACHE_DIR:?Укажите принятый кеш Qt}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$cache_dir" = /* && -d "$cache_dir" ]]
[[ "${XGW_STABLE_ARCHIVE:?}" = /* && -f "$XGW_STABLE_ARCHIVE" &&
   "${XGW_FLAT_XRAY:?}" = /* && -f "$XGW_FLAT_XRAY" &&
   "${XGW_GRPC_INPUT_DIR:?}" = /* && -d "$XGW_GRPC_INPUT_DIR" ]]
code=3e9e4b814f867fb5041873fdecef463b394a937c
parent=85f0bdda5c1494aa7db12082b66324292ad75dda
report=947c8aedbb9bd4b4a5e633a7fabce649e7312451
prior=ac4ac69c38a87157d3c3bd41bbd0f53fbc560371
release=a8046707e2c342f6b88f372a8ddee0c4e2516e44
ref=refs/heads/codex/noble-xray-native-inventory-20261219
card=docs/handoff/P1-NOBLE-XRAY-NATIVE-INVENTORY-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p1-noble-xray-native-inventory.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-noble-xray-native.XXXXXXXX)
printf 'WORK=%s\n' "$pin_dir"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$release"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor "$prior" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 27bb8a81e34055bfc6450741d69f0c9dbcf7f6df2f107345260fe9e0e5ab455a "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' docs/helpers/noble_xray_inventory.py tests/test_noble_xray_inventory.py |
    diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' 73baa8362ff8b6bbd8654fa0cf3c424e134d583d1ddb75f2e0e08d6fa9ecb575 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git diff --exit-code af0aa32cf9a04b5a60e4845e87f3a5548ea82f58 "$code" -- \
    docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py docs/helpers/noble_qt_environment.sh
mkdir -m 700 -- "$pin_dir/inputs" "$pin_dir/candidate"
inputs=$pin_dir/inputs
git -c tar.umask=0002 archive --format=tar -o "$inputs/candidate.tar" "$code"
printf '%s  %s\n' f0b730ad608eff384070114377e3cef78a479e41294f826fd66ddddec0a40e0f candidate.tar >"$inputs/sources.sha256"
tar -xf "$inputs/candidate.tar" -C "$pin_dir/candidate"
printf '%s  %s\n' 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb "$cache_dir/unit-qt-base.qcow2" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$cache_dir/unit-qt-environment.txt" \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 "$cache_dir/unit-qt-base.json" >"$pin_dir/cache.sha256"
sha256sum --strict -c "$pin_dir/cache.sha256"
install -m 0400 -- "$cache_dir/unit-qt-environment.txt" "$inputs/unit-qt-environment.txt"
install -m 0400 -- "$XGW_STABLE_ARCHIVE" "$inputs/Xray-linux-64.zip"
install -m 0400 -- "$XGW_FLAT_XRAY" "$inputs/flat-xray"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt \
    b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 Xray-linux-64.zip \
    7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f flat-xray >>"$inputs/sources.sha256"
wheels=(
    grpcio-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
    protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl
    typing_extensions-4.16.0-py3-none-any.whl
)
for wheel in "${wheels[@]}"; do
    install -m 0400 -- "$XGW_GRPC_INPUT_DIR/$wheel" "$inputs/$wheel"
done
printf '%s  %s\n' 9c0c24336610a4a02607336b73ddd12d8751cbff6fb1d6e3ba937ef30a3bffb5 "${wheels[0]}" \
    b711b8fea9ed92527a2239b1fc22b6f70a05ef1d58ff602d4698e35f10b271c7 "${wheels[1]}" \
    481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8 "${wheels[2]}" >>"$inputs/sources.sha256"
if [[ -n "${XGW_FULL_JUNIT:-}" ]]; then
    [[ "$XGW_FULL_JUNIT" = /* && -f "$XGW_FULL_JUNIT" ]]
    install -m 0400 -- "$XGW_FULL_JUNIT" "$inputs/full-unit-qt.xml"
    (cd "$inputs" && sha256sum -- full-unit-qt.xml >>sources.sha256)
fi
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
cd "$pin_dir/candidate"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 \
    --work "$pin_dir/trial" | tee "$pin_dir/TRIAL.json"
printf 'PIN=PASS\n'
~~~

Если flat ELF или колёса отсутствуют, восстановите их по [принятому ТЗ двух Xray](https://github.com/1521572-lang/xgw/blob/4c7c1e3d458c09699d585027eaffeb6cc2acfca3/docs/handoff/P1-XRAY-FLAT-SETTINGS-GENERATION-THINKCENTRE-2026-12-16.md) и [ТЗ gRPC](https://github.com/1521572-lang/xgw/blob/716347092eb69f258fc39470823d2e6f8cc49967/docs/reports/2026-12-16T2220Z_p2-xray-traffic-rpc.md) с закреплёнными хешами. Данные работающего шлюза не нужны.

## B. Один гость с закреплёнными ядрами

Запустите только trial/trial.qcow2 без сетевого адаптера. Подключите inputs отдельным диском, readonly=on, смонтируйте ro. Задайте TEST_PY из подготовленного окружения и XGW_INPUT_DIR. Ожидаются TARGET 7/7, API 24/24, APPLY 7/7, SYNTAX 5/5, LAYOUT 4/4, SHADOW 1/1, GRPC 1/1 и FREEPOOL 1/1. Пакеты кеша не устанавливаются заново. Для клиента gRPC установите только проверенные колёса в отдельный временный каталог.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
work=$(mktemp -d /tmp/xgw-native.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/stable" "$work/flat" "$work/deps" "$work/reports"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
/usr/bin/python3 -I -B - "$XGW_INPUT_DIR/Xray-linux-64.zip" "$work/stable" <<'PY'
import sys
import zipfile
from pathlib import Path

with zipfile.ZipFile(sys.argv[1]) as archive:
    for name in ("xray", "geoip.dat", "geosite.dat"):
        destination = Path(sys.argv[2]) / name
        destination.write_bytes(archive.read(name))
        destination.chmod(0o700 if name == "xray" else 0o400)
PY
printf '%s  %s\n' e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d "$work/stable/xray" |
    sha256sum --strict -c -
install -m 0700 -- "$XGW_INPUT_DIR/flat-xray" "$work/flat/xray"
"$work/stable/xray" version
"$work/flat/xray" version
deps_rc=0
"$TEST_PY" -B -P -m pip --isolated install --no-index --no-deps --no-cache-dir --target "$work/deps" \
    "$XGW_INPUT_DIR"/grpcio-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl \
    "$XGW_INPUT_DIR"/protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl \
    "$XGW_INPUT_DIR"/typing_extensions-4.16.0-py3-none-any.whl || deps_rc=$?
printf 'GRPC_PREP RC=%s\n' "$deps_rc"
run_suite() (
    phase=$1 python_path=$2
    shift 2
    sandbox="$work/$phase"
    mkdir -m 700 -- "$sandbox" "$sandbox/home" "$sandbox/runtime" "$sandbox/tmp" "$sandbox/root"
    timeout -k 15s 30m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$sandbox/home" \
        XDG_RUNTIME_DIR="$sandbox/runtime" TMPDIR="$sandbox/tmp" XGW_ROOT="$sandbox/root" \
        PYTHONPATH="$python_path" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        XGW_XRAY_BIN="$work/stable/xray" XGW_LAYOUT_STABLE_XRAY="$work/stable/xray" \
        XGW_LAYOUT_FLAT_XRAY="$work/flat/xray" XGW_TRAFFIC_RPC_XRAY="$work/stable/xray" \
        XGW_TEST_FREEPOOL_XRAY="$work/stable/xray" \
        "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --basetemp="$sandbox/pytest" --junitxml="$work/reports/$phase.xml" \
        "$@" 2>&1 | tee "$work/reports/$phase.log"
)
target_rc=0
run_suite TARGET .:src:tests tests/test_noble_xray_inventory.py || target_rc=$?
printf 'TARGET RC=%s\n' "$target_rc"
failures=0
for group in API APPLY SYNTAX LAYOUT SHADOW GRPC FREEPOOL; do
    if [[ "$group" == GRPC && "$deps_rc" -ne 0 ]]; then
        printf 'GRPC=BLOCKED reason=dependencies\n'
        failures=1
        continue
    fi
    selected=$(PYTHONPATH=. "$TEST_PY" -B -P -m docs.helpers.noble_xray_inventory selectors "$group")
    mapfile -t selectors <<<"$selected"
    python_path=.:src:tests
    if [[ "$group" == GRPC ]]; then python_path="$work/deps:$python_path"; fi
    phase_rc=0
    run_suite "$group" "$python_path" "${selectors[@]}" || phase_rc=$?
    printf '%s RC=%s\n' "$group" "$phase_rc"
    if (( phase_rc != 0 )); then failures=1; fi
done
inventory_rc=77
if [[ -f "$XGW_INPUT_DIR/full-unit-qt.xml" ]]; then
    inventory_rc=0
    PYTHONPATH=. "$TEST_PY" -B -P - "$XGW_INPUT_DIR/full-unit-qt.xml" <<'PY' || inventory_rc=$?
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
from docs.helpers.release_ci_summary import outcome_counts

cases = read(Path(sys.argv[1]), Path.cwd())
assert outcome_counts(cases) == {"passed": 5451, "failure": 0, "error": 0, "skipped": 88}
print("PREVIOUS_INVENTORY=PASS")
PY
    if (( inventory_rc == 0 )); then
        PYTHONPATH=. "$TEST_PY" -B -P -m docs.helpers.noble_xray_inventory verify \
            --baseline "$XGW_INPUT_DIR/full-unit-qt.xml" --reports "$work/reports" \
            | tee "$work/INVENTORY.json" || inventory_rc=$?
    fi
else
    printf 'INVENTORY=BLOCKED reason=previous_junit_unavailable\n'
fi
printf 'INVENTORY RC=%s\n' "$inventory_rc"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf 'ENVIRONMENT=PASS\n'
[[ "$target_rc" -eq 0 && "$failures" -eq 0 && "$inventory_rc" -eq 0 ]]
~~~

Перед выключением подтвердите отсутствие оставшихся дочерних процессов Xray из временных каталогов и отсутствие установленных файлов XGW. Сохраните все JUnit и логи. Не меняйте рабочие службы.

## C. Завершение гостя

Выключите измерительного гостя одним sudo-вызовом systemctl poweroff. Дождитесь QEMU в том же Bash и задайте на хосте фактические QEMU_RC и XGW_SERIAL_LOG. Подтвердите совпадение входов и хешей кеша.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/trial/trial.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/candidate/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json"
sha256sum --strict -c "$pin_dir/cache.sha256"
(cd "$pin_dir/inputs" && sha256sum --strict -c -- sources.sha256)
~~~

Опубликуйте один обезличенный docs/reports/<UTC>_p1-noble-xray-native-inventory.md при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и входов; PIN, TARGET, API, APPLY (группа тестов применения в госте), SYNTAX, LAYOUT, SHADOW, GRPC, FREEPOOL, INVENTORY, ENVIRONMENT, CLEANUP, SHUTDOWN и APPLY=SKIPPED (рабочий шлюз). Для каждой группы приведите фактическое число случаев, падений, ошибок и пропусков, и длительность. Укажите SHA-256 предыдущего JUnit, число ранее пропущенных и теперь прошедших тестов. При несовпадении перечислите только идентификаторы тестов и обезличенные причины. Зафиксируйте первую незавершённую фазу и её причину.
