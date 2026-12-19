# ThinkCentre · P1 · Заключительная приёмка 21 пропуска Unit and Qt

Исходная сводная приёмка 15:43 UTC дала 5451 успешную проверку и 88 штатных пропусков. Приняты 43 ранее пропущенных сценария Xray и 24 сценария nftables, worker и qcow2. Выполните оставшиеся 21: восемь проверок восстановления ядер через systemd, девять живых проверок sing-box, теневую пробу с systemd и меткой, две проверки событий/владения архивом и проверку синтаксиса dnsmasq. Сверка должна подтвердить полное покрытие всех 88 исходных идентификаторов тремя непересекающимися наборами и прохождение всех 21 новых случаев. Поставляемые файлы совпадают с принятым Linux-архивом. Рабочий шлюз — APPLY=SKIPPED.

[Полная приёмка](https://github.com/1521572-lang/xgw/blob/ac4ac69c38a87157d3c3bd41bbd0f53fbc560371/docs/reports/2026-12-19T1543Z_p1-noble-unit-qt-baseline.md) · [43 сценария Xray](https://github.com/1521572-lang/xgw/blob/eea2448ab81e9e8319078036644fc7197503a34f/docs/reports/2026-12-19T1715Z_p1-noble-xray-native-inventory.md) · [24 сценария платформы](https://github.com/1521572-lang/xgw/blob/ed7f65415287b4c3ade88302350260700ac13bd4/docs/reports/2026-12-19T1748Z_p1-noble-platform-native-inventory.md) · [Проверка sing-box 1.14.7 и 1.14.9](https://github.com/1521572-lang/xgw/blob/ed7f65415287b4c3ade88302350260700ac13bd4/docs/reports/2026-12-12T1545Z_a2-singbox-live-readiness.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-noble-final-native-inventory-2026-12-19-162c42d3 |
| Предыдущий отчёт очереди | ed7f65415287b4c3ade88302350260700ac13bd4 |
| Кандидат | 162c42d3ea35cc62a00d85898f0fcc260bf0bb96 |
| Родитель и предок бандла | 9cc61a2cc6c28aac2a56e143d83c24785d248962 |
| Ветка бандла | refs/heads/codex/noble-final-native-inventory-20261219 |
| SHA-256 бандла | eea7241705968bc1ae812aa36101cafbefc4a2f62aee2087722cfad5930dde9d |
| SHA-256 candidate.tar | 790ea6ed62d45528fafc7bdb2ff33f5ef8f041b469059af7f6f8f16e2cea4e8b |
| SHA-256 списка изменённых путей | 867c27cd88026cfe1e6665fa5b97ec288f1934624f4ced4545f578079ef7c176 |
| Принятый Linux-архив, ревизия | a8046707e2c342f6b88f372a8ddee0c4e2516e44 |
| SHA-256 принятого Linux-архива | c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |
| SHA-256 кеша Qt | 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb |
| SHA-256 инвентаря Qt | cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 |
| SHA-256 записи кеша | dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 |
| SHA-256 предыдущего полного JUnit | 47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d — 5539 случаев, 5451 успешная проверка, 88 пропусков, 0 падений и ошибок |
| SHA-256 стабильного ELF Xray 26.11.9 | e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d |
| SHA-256 flat Xray | 7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f |
| SHA-256 архива sing-box 1.14.7 amd64 | f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a |

## A. Закрепление исходников, кеша и ядер

На хосте задайте TASK_SHA, XGW_QT_CACHE_DIR, XGW_STABLE_XRAY, XGW_FLAT_XRAY, XGW_SINGBOX_ARCHIVE и XGW_FULL_JUNIT. Используйте уже принятые ELF Xray и архив базовой версии sing-box 1.14.7 с указанными хешами. Если стабильный ELF нужно восстановить из принятого Xray-linux-64.zip, сверьте хеш архива b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82, извлеките xray и проверьте его хеш. Если исходный JUnit недоступен, выполните доступные фазы и отметьте INVENTORY=BLOCKED. Данные работающего шлюза не нужны.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
cache_dir=${XGW_QT_CACHE_DIR:?Укажите принятый кеш Qt}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$cache_dir" = /* && -d "$cache_dir" ]]
[[ "${XGW_STABLE_XRAY:?}" = /* && -f "$XGW_STABLE_XRAY" ]]
[[ "${XGW_FLAT_XRAY:?}" = /* && -f "$XGW_FLAT_XRAY" ]]
[[ "${XGW_SINGBOX_ARCHIVE:?}" = /* && -f "$XGW_SINGBOX_ARCHIVE" ]]
code=162c42d3ea35cc62a00d85898f0fcc260bf0bb96
parent=9cc61a2cc6c28aac2a56e143d83c24785d248962
report=ed7f65415287b4c3ade88302350260700ac13bd4
prior=ac4ac69c38a87157d3c3bd41bbd0f53fbc560371
release=a8046707e2c342f6b88f372a8ddee0c4e2516e44
ref=refs/heads/codex/noble-final-native-inventory-20261219
card=docs/handoff/P1-NOBLE-FINAL-NATIVE-INVENTORY-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p1-noble-final-native-inventory.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-noble-final-native.XXXXXXXX)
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
printf '%s  %s\n' eea7241705968bc1ae812aa36101cafbefc4a2f62aee2087722cfad5930dde9d "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' docs/helpers/core_boot_native_vm.py docs/helpers/noble_final_native_inventory.py \
    docs/helpers/noble_xray_inventory.py tests/test_noble_xray_inventory.py |
    diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' 867c27cd88026cfe1e6665fa5b97ec288f1934624f4ced4545f578079ef7c176 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git diff --exit-code af0aa32cf9a04b5a60e4845e87f3a5548ea82f58 "$code" -- \
    docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py docs/helpers/noble_qt_environment.sh
git diff --exit-code "$parent" "$code" -- tests/test_cores.py tests/test_singbox_live.py tests/test_shadow.py tests/test_events.py tests/test_ops.py tests/test_net.py
mkdir -m 700 -- "$pin_dir/inputs" "$pin_dir/candidate"
inputs=$pin_dir/inputs
git -c tar.umask=0002 archive --format=tar -o "$inputs/candidate.tar" "$code"
printf '%s  %s\n' 790ea6ed62d45528fafc7bdb2ff33f5ef8f041b469059af7f6f8f16e2cea4e8b candidate.tar >"$inputs/sources.sha256"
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
install -m 0400 -- "$XGW_STABLE_XRAY" "$inputs/stable-xray"
install -m 0400 -- "$XGW_FLAT_XRAY" "$inputs/flat-xray"
install -m 0400 -- "$XGW_SINGBOX_ARCHIVE" "$inputs/sing-box-1.14.7-linux-amd64.tar.gz"
printf '%s  %s\n' e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d stable-xray \
    7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f flat-xray \
    f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a sing-box-1.14.7-linux-amd64.tar.gz >>"$inputs/sources.sha256"
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
cd "$pin_dir/candidate"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 \
    --work "$pin_dir/trial" | tee "$pin_dir/TRIAL.json"
printf 'PIN=PASS\n'
~~~

## B. Один гость для заключительной приёмки

Запустите только trial/trial.qcow2 без сетевого адаптера, входы передайте на отдельном диске readonly=on, смонтируйте ro. В исходной приёмке dnsmasq отсутствовал. При необходимости подготовьте только дочернюю копию, установив `dnsmasq-base` из доверенных пакетов Noble с минимальными зависимостями (без службы dnsmasq). Для загрузки пакетов допустим временный сетевой адаптер только подготовительного гостя. Зафиксируйте инвентарь до/после подготовки, версии изменившихся пакетов, неизменность Python, штатное выключение и QEMU RC подготовительной загрузки. Измерительный гость запускается с `-nic none`. Кеш, базовый образ и пакеты хоста сохраняются. Если dnsmasq недоступен, выполните остальные тесты и отметьте DNSMASQ=BLOCKED.

Задайте TEST_PY подготовленного окружения и XGW_INPUT_DIR. Для ограниченного transient unit путь Python и пакетов должен быть доступен root с единственной CAP_NET_ADMIN, в том числе через права обхода каталогов. При необходимости создайте в одноразовом госте временную root-owned копию того же venv под /opt, с правами чтения и обхода каталогов, задайте RECOVERY_PY на её Python и сверьте версии пакетов с TEST_PY. Удалите копию после испытания. Для всех root-фаз обязательны проверка VM, отсутствие XGW и отсутствие внешней сети. Тесты sing-box используют ранее принятый изолированный loopback-стенд (адрес 192.0.2.10 и маршрут только через lo внутри приватной сети).

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
work=$(mktemp -d /var/tmp/xgw-final-native.XXXXXXXX)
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
install -m 0700 -- "$XGW_INPUT_DIR/stable-xray" "$work/stable-xray"
install -m 0700 -- "$XGW_INPUT_DIR/flat-xray" "$work/flat-xray"
tar -xOzf "$XGW_INPUT_DIR/sing-box-1.14.7-linux-amd64.tar.gz" -- sing-box-1.14.7-linux-amd64/sing-box >"$work/sing-box"
chmod 0700 "$work/sing-box"
"$work/stable-xray" version
"$work/flat-xray" version
test "$("$work/sing-box" version | sed -n '1p')" = 'sing-box version 1.14.7'
recovery_py=${RECOVERY_PY:-$TEST_PY}
[[ "$recovery_py" = /* && -x "$recovery_py" ]]
bash docs/helpers/noble_qt_environment.sh "$recovery_py" >"$work/recovery-environment.txt"
cmp -- "$work/recovery-environment.txt" "$work/environment-before.txt"
run_user_suite() (
    phase=$1
    shift
    timeout -k 10s 5m env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$work/home" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --basetemp="$work/$phase-pytest" --junitxml="$work/reports/$phase.xml" \
        "$@" 2>&1 | tee "$work/reports/$phase.log"
)
target_rc=0
run_user_suite TARGET tests/test_noble_xray_inventory.py || target_rc=$?
printf 'TARGET RC=%s\n' "$target_rc"
dns_rc=77
if command -v dnsmasq >/dev/null; then
    dnsmasq --version | sed -n '1p'
    dns_rc=0
    run_user_suite DNSMASQ tests/test_net.py::test_real_dnsmasq_accepts_config || dns_rc=$?
else
    printf 'DNSMASQ=BLOCKED reason=dnsmasq_unavailable\n'
fi
printf 'DNSMASQ RC=%s\n' "$dns_rc"
copy_root_junit() {
    phase=$1
    if sudo -n test -s "$work/$phase.root.xml"; then
        sudo -n cat "$work/$phase.root.xml" >"$work/reports/$phase.xml"
    fi
}
run_recovery() (
    phase=$1
    shift
    rc=0
    sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C \
        /usr/bin/timeout -k 10s 240s /usr/bin/python3 -I -B "$PWD/docs/helpers/core_boot_native_vm.py" \
        --python "$recovery_py" --xray "$work/stable-xray" \
        --junit "$work/$phase.root.xml" "$@" 2>&1 | tee "$work/reports/$phase.log" || rc=$?
    copy_root_junit "$phase"
    exit "$rc"
)
boot_rc=0
run_recovery BOOT --sing-box "$work/sing-box" --boot-only || boot_rc=$?
printf 'BOOT RC=%s\n' "$boot_rc"
transition_rc=0
run_recovery TRANSITION --xray-flat "$work/flat-xray" || transition_rc=$?
printf 'TRANSITION RC=%s\n' "$transition_rc"
run_root_suite() (
    phase=$1
    shift
    rc=0
    sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$work/home" \
        PYTHONPATH="$PWD:$PWD/src:$PWD/tests" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        /usr/bin/timeout -k 10s 12m \
        /usr/bin/unshare --net --mount --pid --fork --kill-child=KILL --mount-proc \
        /bin/bash -euc '
            phase=$1
            python=$2
            work=$3
            shift 3
            ip link set lo up
            if [[ "$phase" == SINGBOX ]]; then
                ip address add 192.0.2.10/24 dev lo
                ip route replace default dev lo
                export XGW_XRAY_BIN="$work/stable-xray" XGW_SINGBOX_BIN="$work/sing-box"
                export XGW_SINGBOX_TEST_VERSION=1.14.7
            fi
            exec "$python" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
                --basetemp="$work/$phase-pytest" --junitxml="$work/$phase.root.xml" "$@"
        ' xgw-final-native "$phase" "$TEST_PY" "$work" "$@" \
        2>&1 | tee "$work/reports/$phase.log" || rc=$?
    copy_root_junit "$phase"
    exit "$rc"
)
singbox_rc=0
run_root_suite SINGBOX tests/test_singbox_live.py || singbox_rc=$?
printf 'SINGBOX RC=%s\n' "$singbox_rc"
root_rc=0
run_root_suite ROOT tests/test_events.py::test_monitor_events_arrive_while_process_runs \
    tests/test_ops.py::test_logs_export_command_under_sudo_hands_the_archive_over || root_rc=$?
printf 'ROOT RC=%s\n' "$root_rc"
shadow_rc=0
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$PWD:$PWD/src:$PWD/tests" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    /usr/bin/timeout -k 10s 5m /usr/bin/unshare --net --mount --propagation private -- \
    /bin/bash -se -- "$TEST_PY" "$work" <<'ROOT' \
    2>&1 | tee "$work/reports/SHADOW_ROOT.log" || shadow_rc=$?
set -euo pipefail
umask 077
lab=$(mktemp -d /run/xgw-final-shadow.XXXXXXXX)
trap 'rm -rf -- "$lab"' EXIT
chmod 0755 "$lab"
install -m 0755 -- "$2/stable-xray" "$lab/xray"
ip link set lo up
test -z "$(nft list ruleset)"
export XGW_XRAY_BIN="$lab/xray" XGW_TEST_SHADOW_NETNS=1
rc=0
"$1" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --basetemp="$lab/tmp" --junitxml="$2/SHADOW_ROOT.root.xml" \
    tests/test_shadow.py::test_live_shadow_systemd_identity_and_packet_mark || rc=$?
if nft list table inet xgw_test_shadow >/dev/null 2>&1; then
    nft delete table inet xgw_test_shadow
fi
test -z "$(nft list ruleset)"
printf 'SHADOW_RULESET=PASS\n'
exit "$rc"
ROOT
copy_root_junit SHADOW_ROOT
printf 'SHADOW_ROOT RC=%s\n' "$shadow_rc"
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
        PYTHONPATH=. "$TEST_PY" -B -P -m docs.helpers.noble_final_native_inventory verify \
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
[[ "$target_rc" -eq 0 && "$dns_rc" -eq 0 && "$boot_rc" -eq 0 && "$transition_rc" -eq 0 &&
   "$singbox_rc" -eq 0 && "$root_rc" -eq 0 && "$shadow_rc" -eq 0 && "$inventory_rc" -eq 0 ]]
~~~

Ожидаются TARGET 26/26, BOOT 4/4 (CORE_NATIVE=PASS boot_sandbox=4), TRANSITION 4/4 (CORE_NATIVE=PASS xray_transition=4), SINGBOX 9/9, SHADOW_ROOT 1/1, ROOT 2/2, DNSMASQ 1/1. Два принятых набора и новый набор образуют точное покрытие всех 88 пропусков, `partition.ok=true`, `previously_skipped=88`, `selected=88`, все списки расхождений и wrong_counts пустые. Для нового блока INVENTORY ожидается ok=true, expected=21, passed=21. При сбое фиксируйте первую ошибку, сохраняйте JUnit каждой доступной группы. Для синтетического WireGuard используйте только маршрут через lo в отдельном сетевом пространстве имён. Перед выключением подтвердите отсутствие временных core/shadow units и процессов, каталогов /opt/xgw-core-native-* и /run/xgw-final-shadow.*, удаление тестовых фикстур и отсутствие установленных файлов XGW. При изменении инвентаря из-за подготовки перечислите версию каждого добавленного или изменённого пакета и подтвердите неизменность Python-окружения.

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

Опубликуйте один обезличенный docs/reports/<UTC>_p1-noble-final-native-inventory.md при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и входов, PIN, TARGET, BOOT, TRANSITION, SINGBOX, SHADOW_ROOT, ROOT, DNSMASQ, INVENTORY, PARTITION, ENVIRONMENT, CLEANUP, SHUTDOWN и APPLY=SKIPPED. Для каждой группы приведите фактическое число случаев, падений, ошибок и пропусков, длительность и RC. Зафиксируйте SHA-256 исходного JUnit и INVENTORY.json, все поля partition, число ранее пропущенных и теперь прошедших тестов. При несовпадении перечислите идентификаторы тестов и обезличенные причины. Зафиксируйте первую незавершённую фазу и её причину.
