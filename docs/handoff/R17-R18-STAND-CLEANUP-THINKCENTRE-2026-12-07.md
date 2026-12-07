# ThinkCentre · R-17/R-18 · очистка стенда при отказе запуска

На `4e00116b` системная проверка IPv6 прошла. Пять сетевых тестов прошли после повтора с коротким каталогом pytest. Первый запуск превысил предел длины пути Unix-сокета Xray и оставил пространства имён. Кандидат проверяет длину до запуска IPv6/TUN-стендов и останавливает стенд при отказе подготовки. В карточке сетевой фазы выделен короткий временный каталог. [Отчёт прогона](https://github.com/1521572-lang/xgw/blob/c7634518c61ff20f5a4660039e6f03843eaa851c/docs/reports/2026-12-07T1035Z_r17-r18-ipv6-fixture.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r17-r18-stand-cleanup-2026-12-07-db44faf5` |
| Кандидат | `db44faf5f7a397dd5129395fac4cfa4e842b496d` |
| Родитель и предок бандла | `801b32d3ad2c53b619ed8c3bb8508b88c4ab8029` |
| Ветка бандла | `refs/heads/test/r17-r18-stand-cleanup-20261207` |
| SHA-256 бандла | `b212511973390f0f7a545c4e297c21c081b1a2e15eedd3244bacad0b29e5dd5a` |
| SHA-256 geoip.dat | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |

## Закрепление и локальные контракты

Выполните в одной оболочке Bash в выделенной Ubuntu 24.04 amd64 с KVM и systemd. `TASK_SHA` возьмите из ссылки на карточку, `TEST_PY` укажите абсолютным путём к Python с pytest, `XGW_XRAY_BIN` — к проверенному Xray 26.11.9. Локальная фаза подтверждает отказ до создания ресурсов и вызов очистки при сбое каждого из трёх шагов подготовки.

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
parent=801b32d3ad2c53b619ed8c3bb8508b88c4ab8029
candidate=db44faf5f7a397dd5129395fac4cfa4e842b496d
card=docs/handoff/R17-R18-STAND-CLEANUP-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r17-r18-cleanup.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r17-r18-stand-cleanup.bundle" >"$work/code.bundle"
printf '%s  %s\n' b212511973390f0f7a545c4e297c21c081b1a2e15eedd3244bacad0b29e5dd5a \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r17-r18-stand-cleanup-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
contracts_rc=0
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --basetemp "$work/contracts-pytest" --junitxml "$work/contracts.xml" \
    tests/stand/test_stand_parts.py::test_gateway_rejects_long_api_socket_path_before_start \
    tests/stand/test_stand_parts.py::test_gateway_stops_after_setup_failure || contracts_rc=$?
printf 'STAND_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## Сетевые регрессии

В штатном запуске нужны все пять узлов и отсутствие оставшихся пространств имён. При недоступной предпосылке зафиксируйте `BLOCKED` для сетевой фазы и приложите итог локальных контрактов.

~~~bash
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
for tool in ip nft timeout; do
    command -v "$tool" >/dev/null
done
sudo -n true
test -x "${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray в VM}"
[[ "$XGW_XRAY_BIN" = /* ]]
test -s "$(dirname "$XGW_XRAY_BIN")/geoip.dat"
test -s "$(dirname "$XGW_XRAY_BIN")/geosite.dat"
"$XGW_XRAY_BIN" version | sed -n '1p'
printf '%s  %s\n' 283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4 \
    "$(dirname "$XGW_XRAY_BIN")/geoip.dat" | sha256sum --strict -c -
netns_free() {
    ! ip netns list | awk '{print $1}' | grep -Eq '^xgw-(inet|gw|lan)-'
}
netns_free
netns_tmp=$(mktemp -d /tmp/x6.XXXXXXXX)
netns_rc=0
sudo -n env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PWD/src" \
    "XGW_XRAY_BIN=$XGW_XRAY_BIN" timeout --signal=INT --kill-after=90s 1800s \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -v -rs --tb=short \
    --basetemp "$netns_tmp/p" --junitxml "$work/netns.xml" \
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

Опубликуйте один обезличенный Markdown `<UTC>_r17-r18-stand-cleanup.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `STAND_CONTRACTS`, `IPV6_NETNS`, `CLEANUP`, число проверок и первую ошибку. Журналы и JUnit оставьте в закрытом каталоге VM.
