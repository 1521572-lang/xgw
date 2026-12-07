# ThinkCentre · M4b · сквозной запуск с DNS серверов VPN

На `dff767fb` приняты 292 DNS-контракта и 211 тестов демона. Новый стенд закрывает оставшуюся проверку холодного и тёплого запуска в VM. VPN-выход, TLS-резолвер, адрес назначения и сертификат создаются локально. Сценарий использует настоящие процессы Xray и XGW. [Отчёт M4b R2](https://github.com/1521572-lang/xgw/blob/d73a82888041de8ddb293d2ef42332df82f74cbc/docs/reports/2026-12-06T1130Z_wave-m4b-vpn-server-dns-refresh-r2.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-wave-m4b-vpn-dns-vm-2026-12-07-613da517` |
| Кандидат | `613da517efc3673337b464f5f61a9f7e4dc4ce7b` |
| Родитель и предок бандла | `fcd6f90ffd2ac4d1c6019cb214f316daf4381f0f` |
| Ветка бандла | `refs/heads/test/m4b-vpn-dns-vm-20261207` |
| SHA-256 бандла | `557c160b7be77ca26b6de6847c148eb275a8a82b4d24d1bb02fa2e555b849de1` |

## Закрепление и локальные контракты

Выполните в одной оболочке Bash в выделенной Ubuntu 24.04 amd64 с KVM и systemd. `TASK_SHA` возьмите из ссылки на карточку, `TEST_PY` укажите абсолютным путём к Python с pytest, `XGW_XRAY_BIN` — к проверенному Xray 26.11.9. Локальные контракты выполняются отдельно от системной фазы.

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
parent=fcd6f90ffd2ac4d1c6019cb214f316daf4381f0f
candidate=613da517efc3673337b464f5f61a9f7e4dc4ce7b
card=docs/handoff/M4B-VPN-DNS-VM-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-m4b-dns.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-m4b-vpn-dns-vm.bundle" >"$work/code.bundle"
printf '%s  %s\n' 557c160b7be77ca26b6de6847c148eb275a8a82b4d24d1bb02fa2e555b849de1 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/m4b-vpn-dns-vm-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --basetemp "$work/contracts-pytest" --junitxml "$work/contracts.xml" \
    tests/test_engine.py tests/test_daemon.py -k 'vpn_server_dns or server_dns' || contracts_rc=$?
printf 'DNS_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## Сквозная фаза

Для `VM_BOOTSTRAP=PASS` нужны обновление `vpn-server-dns.json` через служебный probe-вход с аутентификацией, сохранение нового IP в `dns.hosts` после перезапуска при выключенном резолвере, отсутствие подставленного IP в холодном префиксе и результат `DNS_BLOCKED` при доступном WAN. Первое ожидание фоновой проверки занимает около двух минут. При недоступной предпосылке зафиксируйте `BLOCKED` и приложите итог локальных контрактов.

~~~bash
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
for tool in ip nft openssl timeout; do
    command -v "$tool" >/dev/null
done
sudo -n true
test -x "${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray в VM}"
[[ "$XGW_XRAY_BIN" = /* ]]
test -s "$(dirname "$XGW_XRAY_BIN")/geoip.dat"
test -s "$(dirname "$XGW_XRAY_BIN")/geosite.dat"
"$XGW_XRAY_BIN" version | sed -n '1p'
netns_free() {
    ! ip netns list | awk '{print $1}' | grep -Eq '^xgw-(inet|gw|lan)-'
}
netns_free
netns_tmp=$(mktemp -d /tmp/xd.XXXXXXXX)
vm_rc=0
sudo -n env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PWD/src" \
    "XGW_XRAY_BIN=$XGW_XRAY_BIN" timeout --signal=INT --kill-after=90s 600s \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -v -rs --tb=short \
    --basetemp "$netns_tmp/p" --junitxml "$work/vm.xml" \
    tests/stand/test_stand_server_dns.py::test_vpn_server_dns_refreshes_over_tls_and_survives_warm_restart \
    || vm_rc=$?
printf 'VM_BOOTSTRAP RC=%s\n' "$vm_rc"
if netns_free; then
    printf 'CLEANUP=PASS\n'
else
    printf 'CLEANUP=FAIL\n'
fi
~~~

Опубликуйте один обезличенный Markdown `<UTC>_wave-m4b-vpn-dns-vm.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `DNS_CONTRACTS`, `VM_BOOTSTRAP`, `CLEANUP`, число проверок и первую ошибку. Для сквозного прогона отметьте отдельно обновление кэша, тёплый старт, холодный старт и диагностический исход. TLS-ключ, журналы и JUnit оставьте в закрытых каталогах VM.
