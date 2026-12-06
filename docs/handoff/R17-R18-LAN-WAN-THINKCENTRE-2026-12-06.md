# ThinkCentre · R-17/R-18 · доступ к статусу из LAN и WAN

DeepSeek Harness проверяет штатную установку и доступ с двух тестовых сторон на одноразовой VM Ubuntu 24.04 LTS на ThinkCentre. В предыдущем проходе 252 loopback-проверки прошли, а `LAN_WAN_STAND` был пропущен. Для этого прогона используется кандидат с принятыми R-12 и R-08, содержащий изменения R-17/R-18. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/b892d0df0305e6f76f12dac7812ca05af78702cd/docs/reports/2026-12-05T235400Z_r17-r18-http-access.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r17-r18-lan-wan-2026-12-06-62036bec` |
| Кандидат | `62036bec9a551de3fde268e1abe6265bf30e3cfe` |
| Родитель | `7575f4259d4f722af06ba1ec64ec21830482f03f` |
| Принятый предок R-17/R-18 | `56ac9dce348b42c4fefcd5d157ebd39fb94fa11f` |
| Ветка бандла | `refs/heads/test/r08-panel-status-path-r12-20261206` |
| SHA-256 бандла | `9214e574e4914073e5cc42597c9eb3e53a4595b8095feb1dd244766124ad056f` |

[Закреплённый бандл](https://github.com/1521572-lang/xgw/blob/584a5a42d804ab19fedc568511df9a93cec8a7cb/docs/handoff/artifacts/xgw-r08-panel-status-path.bundle)

## Закрепление и локальные HTTP-контракты

Начните из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`. Укажите `TASK_SHA` из опубликованной ссылки на это ТЗ и `TEST_PY` как абсолютный путь к Python с pytest и тестовыми зависимостями XGW.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r17-r18-lan-wan.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r08-panel-status-path.bundle" >"$work/code.bundle"
printf '%s  %s\n' 9214e574e4914073e5cc42597c9eb3e53a4595b8095feb1dd244766124ad056f \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r08-panel-status-path-r12-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 62036bec9a551de3fde268e1abe6265bf30e3cfe
test "$(git -C "$work/git" rev-parse "$sha^")" = 7575f4259d4f722af06ba1ec64ec21830482f03f
git -C "$work/git" merge-base --is-ancestor 56ac9dce348b42c4fefcd5d157ebd39fb94fa11f "$sha"
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
cd "$work/source"
PYTHONPATH="$work/source/src" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -q --tb=short --basetemp "$work/loopback" --junitxml "$work/loopback.xml" \
    tests/test_notify_page.py::test_server_requires_the_token \
    tests/test_notify_page.py::test_status_server_uses_shared_connection_and_read_limits \
    tests/test_panel.py::test_configured_panel_revokes_sessions_after_token_replacement_or_removal
~~~

## Граница LAN/WAN

Эту фазу выполняйте на выделенной одноразовой VM с systemd. Стенд создаёт временные пространства имён, veth и контейнер `xgwm` внутри VM. Понадобятся systemd-container, NetworkManager, пакетный кеш установщика и проверенный Xray 26.11.9 с геоданными. Укажите `XGW_XRAY_BIN` и `XGW_MACHINE_DEBS` как абсолютные пути в VM. Если VM либо зависимости недоступны, зафиксируйте `LAN_WAN_STAND=BLOCKED` и приложите итог HTTP-контрактов.

~~~bash
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test -d /run/systemd/system
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw; do
    command -v "$tool" >/dev/null
done
test -x "${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray в VM}"
test -d "${XGW_MACHINE_DEBS:?Укажите абсолютный путь к кешу пакетов VM}"
[[ "$XGW_XRAY_BIN" = /* && "$XGW_MACHINE_DEBS" = /* ]]
test -s "$(dirname "$XGW_XRAY_BIN")/geoip.dat"
test -s "$(dirname "$XGW_XRAY_BIN")/geosite.dat"
stand_free() {
    ! machinectl show xgwm >/dev/null 2>&1 &&
    ! ip netns list | awk '{print $1}' | grep -Eq '^xgwm-(inet|lan)$' &&
    ! ip link show dev xgwm-wan >/dev/null 2>&1 &&
    ! ip link show dev xgwm-lan >/dev/null 2>&1 &&
    ! mountpoint -q "$work/machine/root" &&
    ! mountpoint -q "$work/machine"
}
stand_free
nodes=(
    test_first_run_creates_the_config_and_changes_nothing_else
    test_install_without_a_subscription_leaves_the_internet_direct
    test_panel_is_reachable_only_from_the_machine_itself_and_with_a_session
    test_sign_in_again_opens_a_one_time_link_in_the_users_browser
    test_subscription_added_in_the_panel_starts_xray_and_the_button_turns_vpn_on
    test_servers_are_switched_off_and_removed_from_the_panel
    test_device_is_taken_around_the_vpn_and_back_from_the_panel
    test_uninstall_after_the_panel_keeps_only_the_users_settings
    test_diag_before_install_has_no_failures
    test_install
    test_second_install_changes_nothing_and_keeps_the_original_state
    test_lan_device_works_through_the_installed_gateway
    test_status_page_is_read_only_and_needs_the_token
)
for i in "${!nodes[@]}"; do
    nodes[$i]="tests/stand/test_machine.py::${nodes[$i]}"
done
set +e
sudo -n env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$work/source/src" \
    "XGW_MACHINE_DIR=$work/machine" "XGW_MACHINE_DEBS=$XGW_MACHINE_DEBS" \
    "XGW_XRAY_BIN=$XGW_XRAY_BIN" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -x -v -rs --tb=short --basetemp "$work/stand-pytest" --junitxml "$work/stand.xml" "${nodes[@]}"
stand_rc=$?
stand_free
cleanup_rc=$?
set -e
printf 'STAND_RC=%s\nCLEANUP_RC=%s\n' "$stand_rc" "$cleanup_rc"
~~~

Для `LAN_WAN_STAND=PASS` нужны оба целевых теста. Страница статуса доступна тестовому клиенту LAN после входа и отсутствует со стороны тестового WAN. Панель управления слушает только loopback контейнера. `CLEANUP=PASS` означает, что контейнер, тестовые интерфейсы, пространства имён и монтирование исчезли после прогона. При ранней остановке разметьте каждый фактически пройденный, заблокированный или пропущенный шаг по JUnit.

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_r17-r18-lan-wan.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите ID, SHA ТЗ и кандидата, SHA-256 бандла, ОС, исходы `PIN`, `HTTP_CONTRACTS`, `LAN_WAN_STAND` и `CLEANUP`, число проверок и первую обезличенную ошибку. Токены, cookies, журналы и JUnit сохраните локально.

ТЗ выполняется вручную. Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру приёмки LAN/WAN на выделенной VM.
