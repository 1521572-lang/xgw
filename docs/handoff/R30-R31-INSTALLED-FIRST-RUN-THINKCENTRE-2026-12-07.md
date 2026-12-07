# ThinkCentre · R-30/R-31 · первый вход и возврат к VPN после установки

Предыдущая приёмка проверила первый вход, предупреждение и состояния маршрута с подменённой сетью. На новом кандидате проверить установленный XGW в отдельной VM. Сначала подтвердить локальный вход после перезагрузки до первой подписки и восстановление тестового VPN из панели. Затем в том же стенде запросить Standalone с заведомо отсутствующим обработчиком и сверить индикацию и маршрут после восстановления исходной настройки. [Предыдущий отчёт R‑30/R‑31](https://github.com/1521572-lang/xgw/blob/5968376c5230e85f2c1bc3d68c6d272ff9a8edcb/docs/reports/2026-12-06T015200Z_r30-r31-gateway-mode.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r30-r31-installed-first-run-2026-12-07-1ce4794e` |
| Кандидат | `1ce4794e14a230d321bee4182e55d337816289ad` |
| Родитель и предок бандла | `17314a1095dab3738523bc98162103b800bd26bf` |
| Ветка бандла | `refs/heads/test/r30-r31-installed-first-run-20261207` |
| SHA-256 бандла | `3766f23f9424ab1187d793520cb4bf8930be1a14d3216f535a67abe3d5e8d611` |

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
parent=17314a1095dab3738523bc98162103b800bd26bf
candidate=1ce4794e14a230d321bee4182e55d337816289ad
card=docs/handoff/R30-R31-INSTALLED-FIRST-RUN-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r30.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r30-r31-installed-first-run.bundle" >"$work/code.bundle"
printf '%s  %s\n' 3766f23f9424ab1187d793520cb4bf8930be1a14d3216f535a67abe3d5e8d611 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r30-r31-installed-first-run-20261207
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
    tests/test_panel.py::test_first_run_panel_login_works_without_subscriptions_or_running_xray \
    tests/test_zapret2_panel.py::test_whole_gateway_standalone_is_revision_bound_and_return_is_pending \
    tests/test_notify_page.py::test_lan_page_distinguishes_confirmed_standalone_and_return_to_vpn \
    tests/test_daemon.py::test_standalone_tick_closes_direct_route_until_xray_and_worker_recover \
    tests/test_daemon.py::test_standalone_exit_publishes_pending_route_until_the_next_normal_snapshot \
    tests/test_desync_standalone.py || contracts_rc=$?
printf 'R30_R31_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## Установленная система в VM

Запустите восемь узлов одним вызовом pytest в указанном порядке. Они используют одну одноразовую машину, локальный origin и синтетическую подписку. Для `R30_FIRST_RUN=PASS` нужны первые шесть узлов. После перезагрузки до добавления подписки API панели требует вход, локальный администратор получает состояние, трафик LAN и самого шлюза удерживается, а Xray ещё не запущен. После первого источника трафик обоих идёт через тестовый VPN.

Для `R31_VPN_RETURN=PASS` нужен отдельный узел возврата. При отсутствии обработчика панель показывает `standalone_pending` и `DEGRADED`. Применённый конфиг блокирует выбранный синтетический домен, а обычный контрольный запрос к origin идёт напрямую. После восстановления настройки панель показывает свежий `HEALTHY` и маршрут обоих клиентов возвращается через тестовый VPN. Успешный запуск обработчика Standalone и физический WAN остаются отдельными этапами.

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
sudo -n env -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PWD/src" \
    "XGW_MACHINE_DIR=$base" "XGW_MACHINE_DEBS=$XGW_MACHINE_DEBS" "XGW_XRAY_BIN=$XGW_XRAY_BIN" \
    timeout --signal=INT --kill-after=90s 1800s "$TEST_PY" -B -m pytest \
    -o addopts= -p no:cacheprovider -v -x -rsP --tb=short \
    --basetemp "$work/stand" --junitxml "$work/systemd.xml" \
    tests/stand/test_machine.py::test_first_run_creates_the_config_and_changes_nothing_else \
    tests/stand/test_machine.py::test_install_without_a_subscription_holds_traffic \
    tests/stand/test_machine.py::test_panel_is_reachable_only_from_the_machine_itself_and_with_a_session \
    tests/stand/test_machine.py::test_local_admin_access_survives_reboot_before_the_first_subscription \
    tests/stand/test_machine.py::test_sign_in_again_opens_a_one_time_link_in_the_users_browser \
    tests/stand/test_machine.py::test_subscription_added_in_the_panel_resumes_vpn_and_keeps_manual_control \
    tests/stand/test_machine.py::test_unavailable_standalone_worker_is_unconfirmed_and_vpn_can_return \
    tests/stand/test_machine.py::test_uninstall_after_the_panel_keeps_only_the_users_settings \
    || systemd_rc=$?
printf 'R30_R31_SYSTEMD RC=%s\n' "$systemd_rc"
if stand_free; then
    printf 'CLEANUP=PASS\n'
else
    printf 'CLEANUP=FAIL\n'
fi
~~~

Опубликуйте `<UTC>_r30-r31-installed-first-run.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `R30_R31_CONTRACTS`, `R30_FIRST_RUN`, `R31_VPN_RETURN`, `UNINSTALL`, `CLEANUP`, число проверок и первую ошибку. Укажите `NOT_RUN` для пропущенных после первого сбоя узлов и `BLOCKED` при недоступной предпосылке VM. Токены, ссылки входа, полные журналы и JUnit оставьте в закрытом каталоге VM.
