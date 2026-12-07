# ThinkCentre · R-31 · запуск и остановка штатного обработчика Standalone

На `1ce4794e` приняты первый вход, удержание трафика до подписки и возврат тестового VPN при отсутствующем обработчике. На новом кандидате проверить подтверждение готовности установленного обработчика, снятие разрешения после его остановки и возврат VPN. Использовать отдельную VM с собственной сессией и локальным origin стенда. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/a4cfc7cc5f7c9ff71b42eb0774e6fe3760f19762/docs/reports/2026-12-07T1845Z_r30-r31-installed-first-run.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r31-installed-worker-2026-12-07-02f73d9d` |
| Кандидат | `02f73d9d3bcb2280184dbdb623aab177d5c32d36` |
| Родитель и предок бандла | `67cf240e67199066743047adbfe27d66c04dacd5` |
| Ветка бандла | `refs/heads/test/r31-installed-worker-20261207` |
| SHA-256 бандла | `4ad238344f900f6b8095f25ba4d7429b48cd9aebcf3080e0be0fbe659a85fc7f` |

## Закрепление и локальные контракты

Выполните оба блока в одной оболочке Bash в выделенной VM Ubuntu 24.04 amd64 с KVM и systemd. Укажите полный `TASK_SHA` из ссылки на карточку, абсолютный `TEST_PY` с pytest, `XGW_XRAY_BIN` для проверенного Xray 26.11.9 (`676eaf6`) и `XGW_MACHINE_DEBS` для кеша пакетов прежнего стенда.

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
parent=67cf240e67199066743047adbfe27d66c04dacd5
candidate=02f73d9d3bcb2280184dbdb623aab177d5c32d36
card=docs/handoff/R31-INSTALLED-WORKER-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r31.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r31-installed-worker.bundle" >"$work/code.bundle"
printf '%s  %s\n' 4ad238344f900f6b8095f25ba4d7429b48cd9aebcf3080e0be0fbe659a85fc7f \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r31-installed-worker-20261207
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
    tests/test_desync_worker.py tests/test_desync_standalone.py \
    tests/test_zapret2_panel.py::test_whole_gateway_standalone_is_revision_bound_and_return_is_pending \
    tests/test_notify_page.py::test_lan_page_distinguishes_confirmed_standalone_and_return_to_vpn \
    || contracts_rc=$?
printf 'R31_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## Сборка комплекта в VM

Соберите пакет из исходников закреплённого кандидата стандартным сборщиком. Нужны компилятор, `make`, `pkg-config` и заголовки Lua 5.4, libnetfilter_queue, libnfnetlink, libmnl и zlib. Сборка выполняется обычным пользователем и не скачивает исходники. В дерево прогона добавляется только пакет обработчика из этого же архива, чтобы установщик проверил его своим штатным валидатором. [Отчёт предыдущей нативной сборки](https://github.com/1521572-lang/xgw/blob/144d7ce48d05c0351e703a3700ae965a3b824c1a/docs/reports/2026-12-05T230700Z_a2-zapret2-1-0-8.md)

~~~bash
"$TEST_PY" -I -B packaging/build_release.py --output "$work/dist"
archive=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
(cd "$work/dist" && sha256sum --strict -c "$archive.sha256")
cat "$work/dist/$archive.sha256"
test ! -e zapret2/1.0.8
tar -xzf "$work/dist/$archive" --strip-components=1 -C "$work/source" xgw/zapret2/1.0.8
test -x zapret2/1.0.8/nfqws2
sha256sum zapret2/1.0.8/nfqws2
printf 'R31_BUNDLE=PASS\n'
~~~

## Владелец очереди и возврат VPN

Используйте прежний стенд с `systemd-container`, NetworkManager, nftables, ufw, iproute2, `sstp-client` и `dnsmasq-base`. Ядру гостевой VM нужна поддержка NFQUEUE. Успех требует, чтобы панель подтвердила Standalone с владельцем очереди в штатном процессе и действующим разрешением. После остановки обработчика очередь освобождается, разрешение и прямое правило снимаются, а панель показывает `standalone_pending`. После возврата настройки оба клиента снова идут через тестовый VPN. Проверка использует собственный origin и синтетический домен `.test`, проверка внешних сайтов в объём не входит. [Подсистема NFQUEUE](https://netfilter.org/projects/libnetfilter_queue/) · [Временные службы systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd-run.html)

~~~bash
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw timeout modprobe; do
    command -v "$tool" >/dev/null
done
sudo -n modprobe nfnetlink_queue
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
sudo -n env -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PWD/src" \
    "XGW_MACHINE_DIR=$base" "XGW_MACHINE_DEBS=$XGW_MACHINE_DEBS" "XGW_XRAY_BIN=$XGW_XRAY_BIN" \
    timeout --signal=INT --kill-after=90s 1800s "$TEST_PY" -B -m pytest \
    -o addopts= -p no:cacheprovider -v -x -rsP --tb=short \
    --basetemp "$work/stand" --junitxml "$work/systemd.xml" \
    tests/stand/test_machine.py::test_install_without_a_subscription_holds_traffic \
    tests/stand/test_machine.py::test_subscription_added_in_the_panel_resumes_vpn_and_keeps_manual_control \
    tests/stand/test_machine.py::test_installed_standalone_confirms_its_worker_and_withdraws_on_stop \
    tests/stand/test_machine.py::test_uninstall_after_the_panel_keeps_only_the_users_settings \
    || systemd_rc=$?
printf 'R31_SYSTEMD RC=%s\n' "$systemd_rc"
if stand_free; then
    printf 'CLEANUP=PASS\n'
else
    printf 'CLEANUP=FAIL\n'
fi
~~~

Опубликуйте `<UTC>_r31-installed-worker.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, SHA-256 собранного архива и бинарника, результаты `PIN`, `R31_CONTRACTS`, `R31_BUNDLE`, `R31_SYSTEMD`, `CLEANUP` и первую ошибку. Для нового узла укажите состояние панели, наличие владельца очереди и разрешения после старта и остановки, маршрут обоих клиентов после возврата. При отсутствии предпосылки отметьте `BLOCKED` для недоступной фазы. Журналы, JUnit, токены и ссылки входа оставьте в закрытом каталоге VM.
