# ThinkCentre · R-20 · повтор сверки маршрутов после пересборки

На `b2a442e2` штатный стенд прошёл все шесть сценариев и очистку, а локальные контракты прошли 707 из 708. После пересборки порядок служебного входа и правил отличался от порядка, который формирует контроллер при повторной сверке. Различие вызывало лишнее применение и сбрасывало подтверждённую пробу. На `8be3aa68` генератор добавляет сокет метрик перед настройкой Selective. Повторная сверка той же конфигурации должна сохранить порядок. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/e7c35f2a2c354244d7446006bbb53d733c2d3ee4/docs/reports/2026-12-07T1652Z_r20-metrics-integrated.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-r20-metrics-reconcile-2026-12-07-8be3aa68` |
| Кандидат | `8be3aa681ea253535b2bc90baffd85418743c47b` |
| Родитель и предок бандла | `8e4197ab8408734d2dc793ccf7ef27f712fba4bc` |
| Ветка бандла | `refs/heads/test/r20-metrics-reconcile-20261207` |
| SHA-256 бандла | `931b40f51abf90d8c36b3c64348f7c12dd13a8d6ad354722d0be2ea847990076` |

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
parent=8e4197ab8408734d2dc793ccf7ef27f712fba4bc
candidate=8be3aa681ea253535b2bc90baffd85418743c47b
card=docs/handoff/R20-METRICS-RECONCILE-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r20-r2.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r20-metrics-reconcile.bundle" >"$work/code.bundle"
printf '%s  %s\n' 931b40f51abf90d8c36b3c64348f7c12dd13a8d6ad354722d0be2ea847990076 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r20-metrics-reconcile-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
node=tests/test_daemon.py::test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death
reconcile_rc=0
for attempt in 1 2 3; do
    run_rc=0
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
        --basetemp "$work/reconcile-$attempt" --junitxml "$work/reconcile-$attempt.xml" \
        "$node" || run_rc=$?
    printf 'R20_RECONCILE RUN=%s RC=%s\n' "$attempt" "$run_rc"
    if (( run_rc != 0 )); then
        reconcile_rc=$run_rc
        break
    fi
done
if (( reconcile_rc == 0 )); then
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
else
    printf 'R20_CONTRACTS=NOT_RUN\n'
fi
~~~

Для `R20_RECONCILE=PASS` нужны три независимых прохода в отдельных временных каталогах. В каждом применённая сборка должна пройти повторную сверку без перестановки правил, а следующая итерация демона должна вернуть маршрут с одним применением через API. При сбое зафиксируйте первую ошибку и отметьте полный и системный прогоны как `NOT_RUN`.

В полном прогоне проверьте отдельно по JUnit оба ответа через сокет, выбор старого loopback-порта из применённого конфига и оба исхода миграции в `test_metrics_transport_migration_waits_for_the_socket`. В сценарии ошибки клиент не должен переключаться на TCP сам, а штатный откат должен восстановить прежнюю конфигурацию.

## Штатная служба в VM

После успешной целевой проверки используйте прежний стенд с `systemd-container`, NetworkManager, nftables, ufw, iproute2, `sstp-client` и `dnsmasq-base`. Для `R20_SYSTEMD=PASS` нужны все шесть узлов. После перезапуска Xray должны подтвердиться новый снимок `HEALTHY`, доступ группы `xray` к сокету, отказ для UID вне группы и маршрут через тестовый VPN. Проверьте отсутствие прежнего TCP-слушателя и удаление сокета после остановки.

~~~bash
test "$reconcile_rc" -eq 0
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

Опубликуйте один обезличенный `<UTC>_r20-metrics-reconcile.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `R20_RECONCILE`, `R20_CONTRACTS`, `R20_SYSTEMD`, `CLEANUP`, число прошедших и пропущенных проверок и первую ошибку. Для нового узла укажите наличие свежего статуса, права сокета, исход чтения с группой и без группы, отсутствие TCP-слушателя и итог маршрута. При недоступной предпосылке VM отметьте `R20_SYSTEMD=BLOCKED` и приложите исход доступных фаз. Журналы, JUnit и тела снимков метрик оставьте в закрытом каталоге VM.
