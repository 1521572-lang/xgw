# ThinkCentre · P1 · Сводная приёмка 24 пропусков Unit and Qt: nftables, worker и qcow2

В полной приёмке 15:43 UTC из 5539 проверок прошли 5451, ещё 88 были штатно пропущены. В приёмке 17:15 UTC прошли 43 из этих 88 сценариев. Следующий блок — 15 проверок nftables, четыре проверки владельца и режима файла обработчика и пять проверок кеша qcow2. Определяйте результат по точным идентификаторам ранее пропущенных случаев в закреплённом полном JUnit. После успешной приёмки этого блока останутся 21 из 88 пропусков. Поставляемые файлы совпадают с принятым Linux-архивом. Рабочий шлюз — APPLY=SKIPPED.

[Полная приёмка](https://github.com/1521572-lang/xgw/blob/ac4ac69c38a87157d3c3bd41bbd0f53fbc560371/docs/reports/2026-12-19T1543Z_p1-noble-unit-qt-baseline.md) · [43 принятых сценария Xray](https://github.com/1521572-lang/xgw/blob/eea2448ab81e9e8319078036644fc7197503a34f/docs/reports/2026-12-19T1715Z_p1-noble-xray-native-inventory.md) · [Принятый кеш Qt](https://github.com/1521572-lang/xgw/blob/947c8aedbb9bd4b4a5e633a7fabce649e7312451/docs/reports/2026-12-19T1641Z_p2-noble-qt-image-reuse.md) · [Принятый порядок нативных проверок](https://github.com/1521572-lang/xgw/blob/eea2448ab81e9e8319078036644fc7197503a34f/docs/handoff/R06-R07-NATIVE-CONTRACTS-VM-THINKCENTRE-2026-12-08.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-noble-platform-native-inventory-2026-12-19-ca11853e |
| Предыдущий отчёт очереди | eea2448ab81e9e8319078036644fc7197503a34f |
| Кандидат | ca11853eb621f70fa511243af2be15e08df8701c |
| Родитель и предок бандла | 96b670515bd7ed004879da2b9532ba8194a10a50 |
| Ветка бандла | refs/heads/codex/noble-platform-native-inventory-20261219 |
| SHA-256 бандла | a0bc290c3397abecf42f2eddc6ab157dd67ed5cf703fb1fcea5a4991d2e28f34 |
| SHA-256 candidate.tar | 0138afc9c31a8f980109a33f059cdf242cd377ea43f9621a23437619c44dfc2c |
| SHA-256 списка изменённых путей | aa67223b92bd59f4340618cbe0be72ad2ed84e3450c5c7ffb2e5fd4c8708dc38 |
| Принятый Linux-архив, ревизия | a8046707e2c342f6b88f372a8ddee0c4e2516e44 |
| SHA-256 принятого Linux-архива | c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |
| SHA-256 кеша Qt | 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb |
| SHA-256 инвентаря Qt | cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 |
| SHA-256 записи кеша | dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 |
| SHA-256 предыдущего полного JUnit | 47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d — 5539 случаев, 5451 успешная проверка, 88 пропусков, 0 падений и ошибок |

## A. Закрепление исходников, кеша и QCOW

На хосте задайте TASK_SHA, XGW_QT_CACHE_DIR (сохранённый локальный кеш), TEST_PY (абсолютный Python с pytest, ранее использованный для контрактов qcow2) и XGW_FULL_JUNIT (сохранённый полный JUnit). QCOW выполняется обычным пользователем хоста: пять тестов используют только маленькие временные qcow2. Ранее эти же контракты прошли при проверке кеша. При отсутствии предыдущего JUnit выполните доступные фазы и отметьте INVENTORY=BLOCKED. Если закреплённый файл доступен, обязательно проверьте его точный SHA-256.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
cache_dir=${XGW_QT_CACHE_DIR:?Укажите принятый кеш Qt}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$cache_dir" = /* && -d "$cache_dir" ]]
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
code=ca11853eb621f70fa511243af2be15e08df8701c
parent=96b670515bd7ed004879da2b9532ba8194a10a50
report=eea2448ab81e9e8319078036644fc7197503a34f
prior=ac4ac69c38a87157d3c3bd41bbd0f53fbc560371
release=a8046707e2c342f6b88f372a8ddee0c4e2516e44
ref=refs/heads/codex/noble-platform-native-inventory-20261219
card=docs/handoff/P1-NOBLE-PLATFORM-NATIVE-INVENTORY-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p1-noble-platform-native-inventory.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-noble-platform-native.XXXXXXXX)
printf 'WORK=%s\n' "$pin_dir"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$release" af0aa32cf9a04b5a60e4845e87f3a5548ea82f58; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor "$prior" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a0bc290c3397abecf42f2eddc6ab157dd67ed5cf703fb1fcea5a4991d2e28f34 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' docs/helpers/noble_platform_inventory.py docs/helpers/noble_xray_inventory.py tests/test_noble_xray_inventory.py |
    diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' aa67223b92bd59f4340618cbe0be72ad2ed84e3450c5c7ffb2e5fd4c8708dc38 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git diff --exit-code af0aa32cf9a04b5a60e4845e87f3a5548ea82f58 "$code" -- \
    docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py docs/helpers/noble_qt_environment.sh
git diff --exit-code "$parent" "$code" -- docs/helpers/native_nft_preflight_vm.py tests/test_nft.py tests/test_desync_worker.py tests/test_noble_browser_image.py
mkdir -m 700 -- "$pin_dir/inputs" "$pin_dir/candidate" "$pin_dir/qcow-home"
inputs=$pin_dir/inputs
git -c tar.umask=0002 archive --format=tar -o "$inputs/candidate.tar" "$code"
printf '%s  %s\n' 0138afc9c31a8f980109a33f059cdf242cd377ea43f9621a23437619c44dfc2c candidate.tar >"$inputs/sources.sha256"
tar -xf "$inputs/candidate.tar" -C "$pin_dir/candidate"
printf '%s  %s\n' 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb "$cache_dir/unit-qt-base.qcow2" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$cache_dir/unit-qt-environment.txt" \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 "$cache_dir/unit-qt-base.json" >"$pin_dir/cache.sha256"
sha256sum --strict -c "$pin_dir/cache.sha256"
install -m 0400 -- "$cache_dir/unit-qt-environment.txt" "$inputs/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$inputs/sources.sha256"
if [[ -n "${XGW_FULL_JUNIT:-}" ]]; then
    [[ "$XGW_FULL_JUNIT" = /* && -f "$XGW_FULL_JUNIT" ]]
    install -m 0400 -- "$XGW_FULL_JUNIT" "$inputs/full-unit-qt.xml"
    printf '%s  %s\n' 47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d full-unit-qt.xml >>"$inputs/sources.sha256"
fi
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
cd "$pin_dir/candidate"
qcow_rc=0
qemu-img --version
timeout -k 5s 5m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$pin_dir/qcow-home" \
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
    "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --basetemp="$pin_dir/qcow-pytest" --junitxml="$pin_dir/QCOW.xml" \
    tests/test_noble_browser_image.py 2>&1 | tee "$pin_dir/QCOW.log" || qcow_rc=$?
printf 'QCOW RC=%s\n' "$qcow_rc"
if [[ -s "$pin_dir/QCOW.xml" ]]; then
    install -m 0400 -- "$pin_dir/QCOW.xml" "$inputs/QCOW.xml"
    (cd "$inputs" && sha256sum -- QCOW.xml >>sources.sha256)
fi
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 \
    --work "$pin_dir/trial" | tee "$pin_dir/TRIAL.json"
printf 'PIN=PASS\n'
~~~

## B. Один гость для нативных контрактов

Запустите только trial/trial.qcow2 с -nic none. Передайте inputs отдельным диском readonly=on, смонтируйте ro. Задайте TEST_PY из подготовленного окружения и XGW_INPUT_DIR. Ожидаются TARGET 14/14, NFT_WORKER 19/19, QCOW 5/5, INVENTORY 24/24. Если в кеше отсутствует /usr/sbin/nft, установите nftables с минимальными зависимостями только в одноразовой дочерней копии: используйте доверенные пакеты Noble, отключите сеть перед тестовой загрузкой, сохраните инвентарь до и после подготовки и версии пакетов. Зафиксируйте QEMU RC и штатное выключение подготовительной загрузки. Кеш, базовый образ и пакеты хоста сохраняются. Если подготовка невозможна, отметьте NFT_WORKER=BLOCKED с конкретной причиной и выполните остальные фазы. До и после тестов инвентарь гостя должен совпасть; при отсутствии подготовки он дополнительно должен совпасть с принятым инвентарём. Для нативных проверок используйте существующий помощник, который требует отдельные сетевое и файловое пространства имён, пустой ruleset и удаление root-фикстур.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
work=$(mktemp -d /tmp/xgw-platform-native.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/reports" "$work/home"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
if cmp -s -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"; then
    printf 'CACHE_ENVIRONMENT=PASS\n'
else
    diff -u -- "$XGW_INPUT_DIR/unit-qt-environment.txt" "$work/environment-before.txt" || true
    printf 'CACHE_ENVIRONMENT=CHANGED review_required\n'
fi
target_rc=0
timeout -k 10s 5m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
    "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --basetemp="$work/target-pytest" --junitxml="$work/reports/TARGET.xml" \
    tests/test_noble_xray_inventory.py 2>&1 | tee "$work/reports/TARGET.log" || target_rc=$?
printf 'TARGET RC=%s\n' "$target_rc"
native_rc=77
if [[ -x /usr/sbin/nft ]]; then
    /usr/sbin/nft --version
    native_rc=0
    sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C \
        /usr/bin/timeout --signal=INT --kill-after=10s 150s \
        /usr/bin/unshare --net --mount --propagation private -- \
        /usr/bin/python3 -I -B "$PWD/docs/helpers/native_nft_preflight_vm.py" \
        --python "$TEST_PY" --junit "$work/native.root.xml" \
        >"$work/reports/NFT_WORKER.log" 2>&1 || native_rc=$?
    cat "$work/reports/NFT_WORKER.log"
    if sudo -n test -s "$work/native.root.xml"; then
        sudo -n cat "$work/native.root.xml" >"$work/reports/NFT_WORKER.xml"
    fi
else
    printf 'NFT_WORKER=BLOCKED reason=nft_unavailable\n'
fi
printf 'NFT_WORKER RC=%s\n' "$native_rc"
if [[ -f "$XGW_INPUT_DIR/QCOW.xml" ]]; then
    install -m 0400 -- "$XGW_INPUT_DIR/QCOW.xml" "$work/reports/QCOW.xml"
fi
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
        PYTHONPATH=. "$TEST_PY" -B -P -m docs.helpers.noble_platform_inventory verify \
            --baseline "$XGW_INPUT_DIR/full-unit-qt.xml" --reports "$work/reports" \
            | tee "$work/INVENTORY.json" || inventory_rc=$?
    fi
else
    printf 'INVENTORY=BLOCKED reason=previous_junit_unavailable\n'
fi
printf 'INVENTORY RC=%s\n' "$inventory_rc"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$work/environment-before.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf 'ENVIRONMENT=PASS\n'
[[ "$target_rc" -eq 0 && "$native_rc" -eq 0 && "$inventory_rc" -eq 0 ]]
~~~

Успех принимается только при TARGET 14/14, QCOW 5/5 (RC=0 на хосте), NFT_WORKER 19/19 (RULESET=PASS, CLEANUP=PASS) и INVENTORY с ok=true, expected=24, passed=24, всеми пустыми списками расхождений. При изменении инвентаря из-за подготовки перечислите версию каждого добавленного или изменённого пакета и подтвердите неизменность Python-окружения. Сохраните все JUnit и логи, подтвердите отсутствие установленных файлов XGW и сохранность временных и исходных образов.

## C. Завершение гостя

Выключите измерительного гостя одним sudo-вызовом systemctl poweroff. Дождитесь окончания QEMU в той же оболочке на хосте. Задайте фактические QEMU_RC и XGW_SERIAL_LOG, подтвердите сохранность кеша и входов.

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

Опубликуйте один обезличенный docs/reports/<UTC>_p1-noble-platform-native-inventory.md при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и входов, PIN, TARGET, QCOW, NFT_WORKER, RULESET, INVENTORY, ENVIRONMENT, CLEANUP, SHUTDOWN и APPLY=SKIPPED. Для каждой группы приведите фактическое число случаев, падений, ошибок и пропусков, длительность и RC. Зафиксируйте SHA-256 прежнего JUnit, QCOW.xml и INVENTORY.json, число ранее пропущенных и теперь прошедших тестов. При несовпадении перечислите идентификаторы тестов и обезличенные причины. Укажите первую незавершённую фазу и её причину.
