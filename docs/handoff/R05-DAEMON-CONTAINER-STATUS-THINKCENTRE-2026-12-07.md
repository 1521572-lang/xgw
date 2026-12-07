# ThinkCentre · R-05 · снимок статуса внутри установленной системы

На `accf2837` служба успешно прочитала локальную подписку, но проверка не увидела свежий статус до перезапуска. В стенде `/run` смонтирован внутри контейнера отдельно от его корневого оверлея. Новый кандидат читает `status.json` в пространстве монтирования контейнера тем же способом, что и `systemctl` и `/proc`. Системные параметры юнита и лимиты ожидания сохраняются. Проверка Xray различает штатный MainPID, распознанные служебные команды и завершившиеся процессы. [Отчёт второго прогона](https://github.com/1521572-lang/xgw/blob/0e607bba84222b7ce5d09a7c99f02d7522684981/docs/reports/2026-12-07T1450Z_r05-daemon-fixture-r2.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r05-daemon-container-status-2026-12-07-3de1b89d` |
| Кандидат | `3de1b89dcbc8f762eb86d7b83a9f629c164e8b8f` |
| Родитель и предок бандла | `a91284534a4c6029b682d3f85eda31c8d1e17a08` |
| Ветка бандла | `refs/heads/test/r05-daemon-container-status-20261207` |
| SHA-256 бандла | `e5bc92432023ce1231840b6a0fcc550360dcedae3e7663ebba3edd15c2b11f48` |

## Закрепление и локальные контракты

Все команды выполняются в одной оболочке Bash в выделенной VM Ubuntu 24.04 amd64 с KVM и systemd. Укажите `TASK_SHA` как полный SHA из ссылки на карточку, `TEST_PY` как абсолютный путь к Python с pytest, `XGW_XRAY_BIN` и `XGW_MACHINE_DEBS` как абсолютные пути в VM. Нужен проверенный Xray 26.11.9 с геоданными.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test -d /run/systemd/system
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=a91284534a4c6029b682d3f85eda31c8d1e17a08
candidate=3de1b89dcbc8f762eb86d7b83a9f629c164e8b8f
card=docs/handoff/R05-DAEMON-CONTAINER-STATUS-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r05-daemon.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r05-daemon-container-status.bundle" >"$work/code.bundle"
printf '%s  %s\n' e5bc92432023ce1231840b6a0fcc550360dcedae3e7663ebba3edd15c2b11f48 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r05-daemon-container-status-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --basetemp "$work/contracts-pytest" --junitxml "$work/contracts.xml" \
    tests/test_install.py::test_daemon_unit_is_sandboxed \
    tests/test_install.py::test_boot_recovery_unit_orders_each_core_and_is_not_enabled \
    tests/test_cores.py::test_boot_recovers_only_its_core_without_restarting_a_service || contracts_rc=$?
printf 'R05_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## Штатный юнит и очистка

Подготовьте `systemd-container`, NetworkManager, nftables, ufw, iproute2, `sstp-client` и `dnsmasq-base` в VM. При недоступной предпосылке отметьте `R05_SYSTEMD=BLOCKED` и приложите итог локальных контрактов. Для `R05_SYSTEMD=PASS` нужны все пять узлов. После перезапуска демона должны наблюдаться новый снимок статуса, предусмотренные ограничения процесса, обновлённая подписка, свежий `HEALTHY`, сохранённый PID Xray и рабочий путь через тестовый VPN с LAN и самой машины.

~~~bash
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw timeout; do
    command -v "$tool" >/dev/null
done
sudo -n true
test -x "${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray в VM}"
test -d "${XGW_MACHINE_DEBS:?Укажите абсолютный путь к кешу пакетов VM}"
[[ "$XGW_XRAY_BIN" = /* && "$XGW_MACHINE_DEBS" = /* ]]
test -s "$(dirname "$XGW_XRAY_BIN")/geoip.dat"
test -s "$(dirname "$XGW_XRAY_BIN")/geosite.dat"
"$XGW_XRAY_BIN" version | sed -n '1p'
stand_free() {
    ! machinectl show xgwm >/dev/null 2>&1 &&
    ! ip netns list | awk '{print $1}' | grep -Eq '^xgwm-(inet|lan)$' &&
    ! ip link show dev xgwm-wan >/dev/null 2>&1 &&
    ! ip link show dev xgwm-lan >/dev/null 2>&1 &&
    ! mountpoint -q "$1/root" &&
    ! mountpoint -q "$1"
}
run_stand() {
    local phase=$1 budget=$2 base="$work/$1-machine" rc=0 i
    shift 2
    local -a nodes=("$@")
    stand_free "$base" || { printf '%s STAND_DIRTY\n' "$phase"; return 1; }
    for i in "${!nodes[@]}"; do
        nodes[i]="tests/stand/test_machine.py::${nodes[i]}"
    done
    sudo -n env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PWD/src" \
        "XGW_MACHINE_DIR=$base" "XGW_MACHINE_DEBS=$XGW_MACHINE_DEBS" \
        "XGW_XRAY_BIN=$XGW_XRAY_BIN" timeout --signal=INT --kill-after=90s "$budget" \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -v -rsP --tb=short \
        --basetemp "$work/$phase-pytest" --junitxml "$work/$phase.xml" "${nodes[@]}" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
    if stand_free "$base"; then
        printf '%s CLEANUP=PASS\n' "$phase"
    else
        printf '%s CLEANUP=FAIL\n' "$phase"
        return 1
    fi
}
run_stand R05_SYSTEMD 1800s \
    test_diag_before_install_has_no_failures \
    test_install \
    test_everything_comes_up_after_reboot_rules_before_network \
    test_installed_daemon_sandbox_survives_restart \
    test_uninstall_returns_the_system_to_its_original_state
~~~

Опубликуйте `<UTC>_r05-daemon-container-status.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA карточки, кандидата, родителя и бандла, исходы `PIN`, `R05_CONTRACTS`, `R05_SYSTEMD`, `CLEANUP`, число проверок и первую ошибку. Для нового узла укажите отдельно наличие свежего снимка, состояние процесса, обновление подписки, итог маршрута и изменения PID без самих PID. Журналы и JUnit оставьте в закрытом каталоге VM.
