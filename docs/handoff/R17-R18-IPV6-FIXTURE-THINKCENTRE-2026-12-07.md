# ThinkCentre · R-17/R-18 · повтор IPv6 на изолированном стенде

На `4df530da` приняты 5 локальных контрактов, 14 узлов LAN/WAN, 2 проверки Xray, режим «только эта машина» и очистка. Единственный сбой относится к IPv6. Прежний адрес origin входит в `geoip:private` в проверенном `geoip.dat`, поэтому Xray выбирает прямой выход. Кандидат меняет адреса изолированного WAN стенда. Маршрут проверяется на тех же ядре Xray и геоданных. [Отчёт прогона](https://github.com/1521572-lang/xgw/blob/f7f18cf61c55cb427b273e8fb3f87033bbcb91a7/docs/reports/2026-12-07T1005Z_r17-r18-lan-wan-stand-r2.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r17-r18-ipv6-fixture-2026-12-07-4e00116b` |
| Кандидат | `4e00116b87f7b4e31686fa700913acbd7e0d5b99` |
| Родитель и предок бандла | `be60dc98566ab2d95785f11ee53d22788538336d` |
| Ветка бандла | `refs/heads/test/r17-r18-ipv6-fixture-20261207` |
| SHA-256 бандла | `fd48b07c9ff21fa0fcbebc81f0bbf503cc45c30f0f1747d4d38e315120390125` |
| SHA-256 geoip.dat | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |

## Закрепление

Выполните в одной оболочке Bash внутри выделенной Ubuntu 24.04 amd64 с KVM и systemd. Укажите `TASK_SHA` как полный SHA из ссылки на карточку, `TEST_PY` как абсолютный путь к Python с pytest, `XGW_XRAY_BIN` и `XGW_MACHINE_DEBS` как абсолютные пути в VM. Бинарник Xray 26.11.9, геоданные и пакеты берутся из подготовленной VM. При недоступной предпосылке зафиксируйте `BLOCKED` вместе с уже полученными результатами.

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
parent=be60dc98566ab2d95785f11ee53d22788538336d
candidate=4e00116b87f7b4e31686fa700913acbd7e0d5b99
card=docs/handoff/R17-R18-IPV6-FIXTURE-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r17-r18-ipv6.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r17-r18-ipv6-fixture.bundle" >"$work/code.bundle"
printf '%s  %s\n' fd48b07c9ff21fa0fcbebc81f0bbf503cc45c30f0f1747d4d38e315120390125 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r17-r18-ipv6-fixture-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
~~~

## Системный IPv6 и регрессия общего стенда

В системной фазе нужны прямой контроль до установки, выход собственной машины через VPN после установки, явный прямой контроль, сохранение IPv4, возврат таблицы после сбоя и очистка. В сетевой фазе нужны все пять узлов без пропусков. Потоки должны оставаться внутри изолированной сети стенда. После каждой фазы проверьте очистку.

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
printf '%s  %s\n' 283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4 \
    "$(dirname "$XGW_XRAY_BIN")/geoip.dat" | sha256sum --strict -c -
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
run_stand IPV6_SYSTEMD 900s test_ipv6_of_the_machine_goes_through_vpn_on_the_installed_system

netns_free() {
    ! ip netns list | awk '{print $1}' | grep -Eq '^xgw-(inet|gw|lan)-'
}
netns_free
netns_rc=0
sudo -n env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PWD/src" \
    "XGW_XRAY_BIN=$XGW_XRAY_BIN" timeout --signal=INT --kill-after=90s 1800s \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -v -rs --tb=short \
    --basetemp "$work/netns-pytest" --junitxml "$work/netns.xml" \
    tests/stand/test_stand_ipv6.py::test_gateway_ipv6_goes_through_vpn_and_dns_is_answered_by_xray \
    tests/stand/test_stand_ipv6.py::test_ipv6_is_not_captured_but_closed_when_it_is_not_proxied \
    tests/stand/test_stand_ipv6.py::test_ipv6_is_fail_closed \
    tests/stand/test_stand_tun.py::test_ipv6_of_the_machine_goes_through_the_same_tun \
    'tests/stand/test_stand_dns_route.py::test_dns_route_survives_wan_change_and_is_fail_closed[dual-stack]' \
    || netns_rc=$?
printf 'IPV6_NETNS RC=%s\n' "$netns_rc"
if netns_free; then
    printf 'IPV6_NETNS CLEANUP=PASS\n'
else
    printf 'IPV6_NETNS CLEANUP=FAIL\n'
fi
~~~

Опубликуйте один обезличенный Markdown `<UTC>_r17-r18-ipv6-fixture.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя, SHA-256 бандла и `geoip.dat`, фазы `PIN`, `IPV6_SYSTEMD`, `IPV6_NETNS`, `CLEANUP`, число проверок и первую ошибку. Для системной фазы укажите, какой выход показали прямой и VPN-контроль на синтетической сети. Журналы и JUnit оставьте в закрытом каталоге VM.
