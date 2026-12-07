# ThinkCentre · R-17/R-18 · повтор системного стенда LAN/WAN

Flash проверяет актуализированный стенд в одноразовой Ubuntu 24.04 amd64 с KVM и systemd. На `62036bec` ранее прошли три HTTP-контракта, оба целевых теста LAN/WAN и очистка. Штатный набор остановился на устаревшем ожидании прямого выхода без подписки. При дополнительном проходе один снимок процессов показал второй Xray от root. В новой ревизии обновлены проверки стенда, в том числе проверка PID и владельца службы. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/180fb5393c52ae631cbde98ea50af7188e930131/docs/reports/2026-12-07T0910Z_r17-r18-lan-wan.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r17-r18-lan-wan-stand-2026-12-07-4df530da` |
| Кандидат | `4df530da9688b3a92853c24a3471ea4ec88b31cc` |
| Родитель и предок бандла | `19b1b25574d9f088bed73d3577ba988d5fa91c18` |
| Ветка бандла | `refs/heads/test/r17-r18-lan-wan-stand-20261207` |
| SHA-256 бандла | `88756c0b3d34ea503968a546ae4db9187ba62bc63a6e969de0ff06096baeff0d` |

## Закрепление и локальные контракты

Все команды выполняются в одной оболочке Bash в выделенной VM. Укажите `TASK_SHA` из опубликованной ссылки на карточку, `TEST_PY` как абсолютный путь к Python с pytest, `XGW_XRAY_BIN` и `XGW_MACHINE_DEBS` как абсолютные пути в VM. Нужен проверенный Xray 26.11.9 с `geoip.dat` и `geosite.dat`. Вне VM выполняется только публикация обезличенного отчёта.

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
parent=19b1b25574d9f088bed73d3577ba988d5fa91c18
candidate=4df530da9688b3a92853c24a3471ea4ec88b31cc
card=docs/handoff/R17-R18-LAN-WAN-STAND-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r17-r18-stand.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r17-r18-lan-wan-stand.bundle" >"$work/code.bundle"
printf '%s  %s\n' 88756c0b3d34ea503968a546ae4db9187ba62bc63a6e969de0ff06096baeff0d \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r17-r18-lan-wan-stand-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
contracts_rc=0
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$work/source/src" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --basetemp "$work/contracts-pytest" --junitxml "$work/contracts.xml" \
    tests/test_notify_page.py::test_server_requires_the_token \
    tests/test_notify_page.py::test_status_server_uses_shared_connection_and_read_limits \
    tests/test_panel.py::test_configured_panel_revokes_sessions_after_token_replacement_or_removal \
    tests/test_install.py::test_install_without_a_subscription_holds_and_points_to_the_panel \
    tests/test_install.py::test_reinstall_keeps_capture_enabled_even_if_xray_is_down || contracts_rc=$?
printf 'CONTRACTS_RC=%s\n' "$contracts_rc"
~~~

## Системные фазы и очистка

Для прогона нужен чистый корень VM без установленного XGW. `systemd-container`, NetworkManager, nftables, ufw, iproute2, `sstp-client` и `dnsmasq-base` подготовьте в VM. Стенд может читать пакетный кэш по `XGW_MACHINE_DEBS`. При недоступной предпосылке зафиксируйте `BLOCKED` для системных фаз и сохраните итог локальных контрактов.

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
run_stand LAN_WAN_STAND 2400s \
    test_first_run_creates_the_config_and_changes_nothing_else \
    test_install_without_a_subscription_holds_traffic \
    test_panel_is_reachable_only_from_the_machine_itself_and_with_a_session \
    test_sign_in_again_opens_a_one_time_link_in_the_users_browser \
    test_subscription_added_in_the_panel_resumes_vpn_and_keeps_manual_control \
    test_servers_are_switched_off_and_removed_from_the_panel \
    test_device_is_taken_around_the_vpn_and_back_from_the_panel \
    test_uninstall_after_the_panel_keeps_only_the_users_settings \
    test_diag_before_install_has_no_failures \
    test_install \
    test_second_install_changes_nothing_and_keeps_the_original_state \
    test_lan_device_works_through_the_installed_gateway \
    test_status_page_is_read_only_and_needs_the_token \
    test_uninstall_returns_the_system_to_its_original_state
run_stand XRAY_REPEAT 900s test_diag_before_install_has_no_failures test_install
run_stand MACHINE_ONLY 900s test_machine_only_mode_without_a_second_card
run_stand IPV6 900s test_ipv6_of_the_machine_goes_through_vpn_on_the_installed_system
~~~

Для `LAN_WAN_STAND=PASS` нужны все 14 узлов без пропусков. Укажите отдельно исходы двух целевых узлов LAN/WAN даже при отказе другого узла. Проверка токена и привязки выполняется на локальных адресах стенда. Для `XRAY_REPEAT=PASS` нужны оба узла, непривилегированный MainPID с ожидаемыми возможностями и завершение каждого обнаруженного вспомогательного вызова. Сводите наблюдения к типу процесса, владельцу и завершению за 30 секунд. Если появится лишний длительный или нераспознанный процесс, отметьте `FAIL` и сопоставьте два изолированных запуска `test_diag_before_install_has_no_failures` и `test_install` на `62036bec` и `7575f425` с тем же файлом тестов из кандидата. Для каждого дерева используйте отдельное имя фазы и свой временный каталог. При сбое IPv6 укажите, дошёл ли прямой контрольный запрос до origin до установки.

Опубликуйте один обезличенный Markdown `<UTC>_r17-r18-lan-wan-stand-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы `PIN`, `LOCAL_CONTRACTS`, `LAN_WAN_STAND`, `XRAY_REPEAT`, `MACHINE_ONLY`, `IPV6` и `CLEANUP`, число проверок по фазам и первую ошибку. Журналы, JUnit, аргументы процессов, токены и cookies храните в закрытом каталоге VM.
