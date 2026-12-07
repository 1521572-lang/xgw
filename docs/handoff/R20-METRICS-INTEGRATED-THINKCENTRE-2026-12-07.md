# ThinkCentre · R-20 · Unix-сокет метрик в установленном XGW

На `27a20850` Xray 26.11.9 принял вход `tunnel` с Unix-сокетом `0660`. Доступ группы, отказ для UID вне группы и очистка подтвердились после запуска и перезапуска. Новый кандидат переводит управляемый XGW на `/run/xgw-xray/metrics.sock`. Клиент выбирает транспорт из применённого конфига и при перезапуске ждёт ответа сокета до подтверждения применения. [Отчёт стенда](https://github.com/1521572-lang/xgw/blob/d69519df319f11860325e87f613918b035e1a4b8/docs/reports/2026-12-07T1552Z_r20-metrics-unix-vm.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-r20-metrics-integrated-2026-12-07-b2a442e2` |
| Кандидат | `b2a442e2db7b5b7ba063e03ae615332d9795d667` |
| Родитель и предок бандла | `646eb205e6bab6d1e67693954feb6095cbc42f05` |
| Ветка бандла | `refs/heads/test/r20-metrics-integrated-20261207` |
| SHA-256 бандла | `89b0ea865e57f92ba0057ffe4a5755bc0ea78bf1a7ea99f27a5b737ad68498a9` |

## Закрепление и локальные контракты

Все команды выполняются в одной оболочке Bash в выделенной VM Ubuntu 24.04 amd64 с KVM и systemd. Укажите полный `TASK_SHA` из ссылки на карточку, абсолютный `TEST_PY` с pytest, `XGW_XRAY_BIN` для проверенного Xray 26.11.9 (`676eaf6`) и `XGW_MACHINE_DEBS` для кеша пакетов прежнего стенда R-05.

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
parent=646eb205e6bab6d1e67693954feb6095cbc42f05
candidate=b2a442e2db7b5b7ba063e03ae615332d9795d667
card=docs/handoff/R20-METRICS-INTEGRATED-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r20-int.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r20-metrics-integrated.bundle" >"$work/code.bundle"
printf '%s  %s\n' 89b0ea865e57f92ba0057ffe4a5755bc0ea78bf1a7ea99f27a5b737ad68498a9 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r20-metrics-integrated-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs --tb=short \
    --basetemp "$work/contracts" --junitxml "$work/contracts.xml" \
    tests/test_metrics.py tests/test_applier.py tests/test_generator.py \
    tests/test_daemon.py tests/test_xray_poll_baseline.py tests/test_diag.py \
    tests/test_cli_commands.py tests/test_singbox_generations.py \
    tests/test_desync_route_evidence.py tests/test_api_socket.py tests/test_install.py \
    || contracts_rc=$?
printf 'R20_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

Проверьте отдельно по JUnit оба ответа через сокет, выбор старого loopback-порта из применённого конфига и оба исхода миграции в `test_metrics_transport_migration_waits_for_the_socket`. В сценарии ошибки клиент не должен переключаться на TCP сам, а штатный откат должен восстановить прежнюю конфигурацию.

## Штатная служба в VM

Используйте прежний стенд с `systemd-container`, NetworkManager, nftables, ufw, iproute2, `sstp-client` и `dnsmasq-base`. Для `R20_SYSTEMD=PASS` нужны все шесть узлов. После перезапуска Xray должны подтвердиться новый снимок `HEALTHY`, доступ группы `xray` к сокету, отказ для UID вне группы и маршрут через тестовый VPN. Проверьте отсутствие прежнего TCP-слушателя и удаление сокета после остановки.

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
"$XGW_XRAY_BIN" version >"$work/xray-version.txt"
grep -E '^Xray 26\.11\.9 .*676eaf6' "$work/xray-version.txt"
base="$work/machine"
stand_free() {
    ! machinectl show xgwm >/dev/null 2>&1 &&
    ! ip netns list | awk '{print $1}' | grep -Eq '^xgwm-(inet|lan)$' &&
    ! ip link show dev xgwm-wan >/dev/null 2>&1 &&
    ! ip link show dev xgwm-lan >/dev/null 2>&1 &&
    ! mountpoint -q "$base/root" &&
    ! mountpoint -q "$base"
}
stand_free
systemd_rc=0
sudo -n env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PWD/src" \
    "XGW_MACHINE_DIR=$base" "XGW_MACHINE_DEBS=$XGW_MACHINE_DEBS" "XGW_XRAY_BIN=$XGW_XRAY_BIN" \
    timeout --signal=INT --kill-after=90s 1800s "$TEST_PY" -B -m pytest \
    -o addopts= -p no:cacheprovider -v -rsP --tb=short \
    --basetemp "$work/stand" --junitxml "$work/systemd.xml" \
    tests/stand/test_machine.py::test_diag_before_install_has_no_failures \
    tests/stand/test_machine.py::test_install \
    tests/stand/test_machine.py::test_everything_comes_up_after_reboot_rules_before_network \
    tests/stand/test_machine.py::test_installed_daemon_sandbox_survives_restart \
    tests/stand/test_machine.py::test_installed_xray_metrics_are_group_only \
    tests/stand/test_machine.py::test_uninstall_returns_the_system_to_its_original_state \
    || systemd_rc=$?
printf 'R20_SYSTEMD RC=%s\n' "$systemd_rc"
if stand_free; then
    printf 'CLEANUP=PASS\n'
else
    printf 'CLEANUP=FAIL\n'
fi
~~~

Опубликуйте один обезличенный `<UTC>_r20-metrics-integrated.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `R20_CONTRACTS`, `R20_SYSTEMD`, `CLEANUP`, число прошедших и пропущенных проверок и первую ошибку. Для нового узла укажите наличие свежего статуса, права сокета, исход чтения с группой и без группы, отсутствие TCP-слушателя и итог маршрута. При недоступной предпосылке VM отметьте `R20_SYSTEMD=BLOCKED` и приложите исход доступных фаз. Журналы, JUnit и тела снимков метрик оставьте в закрытом каталоге VM.
