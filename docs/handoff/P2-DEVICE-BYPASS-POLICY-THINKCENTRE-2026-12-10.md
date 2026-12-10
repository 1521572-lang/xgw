# ThinkCentre · P2 · возврат устройства в VPN

Назначение сервера устройству принято на `dcd8f023`. Прошли 235 уникальных проверок без пропусков. Подтверждены отказ для исключённого сервера, сохранность параллельной записи, возврат к авто и повтор назначения. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/77ef10f312512e83d8c7586f28fec186f9990618/docs/reports/2026-12-10T1557Z_p2-device-route-selection.md)

Для действия устройства панель перечитывает сохранённые настройки. Возврат в VPN отклоняется, если обход закреплён в `network.bypass_hosts` по MAC, IPv4 или подсети. Состояние устройства и проверка назначения сервера учитывают принадлежность адреса подсети. Повтор уже сохранённого режима из панели или с телефона сохраняет прежний ответ без лишнего применения сети, события или пробуждения. Правки параметров обхода по-прежнему принадлежат `managed.set_device`.

Контракт веб-панели и Qt сохраняет `POST /api/device` с полями `mac` и `bypass`. Действуют сессия панели, проверки источника и проверка прав панели на применение сетевых настроек. Код входа действует 60 секунд, браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie. Плоский запрос старого приложения сохраняется через подписанный API привязанного телефона.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-device-bypass-policy-2026-12-10-7cf6e69e` |
| Кандидат | `7cf6e69e3ae182f495c034188b31a16a0f2806d9` |
| Родитель и предок бандла | `420cde4e04633ec544238c9346c3bc65e8947b46` |
| Ветка бандла | `refs/heads/test/p2-device-bypass-policy-20261210` |
| SHA-256 бандла | `df7314e74a38b23f3a69ad2aa89267190eec672fec29296ee74e96743a5f6377` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя, локальные HTTP-фикстуры панели и подмену применения сети. Для Qt используйте PyQt6 в режиме offscreen.

~~~bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=420cde4e04633ec544238c9346c3bc65e8947b46
candidate=7cf6e69e3ae182f495c034188b31a16a0f2806d9
ref=refs/heads/test/p2-device-bypass-policy-20261210
card=docs/handoff/P2-DEVICE-BYPASS-POLICY-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-device-bypass-policy.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-device-bypass-policy.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' df7314e74a38b23f3a69ad2aa89267190eec672fec29296ee74e96743a5f6377 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -c http.version=HTTP/1.1 -C "$work/git" fetch --depth=1 --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Фиксированный обход и повтор

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Четыре проверки FOCUSED входят в PANEL, одна в APP. При подсчёте уникальных проверок учтите эти повторы.

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        QT_QPA_PLATFORM=offscreen timeout -k 5s "$limit" \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase FOCUSED 240s tests/test_panel.py tests/test_appapi.py \
    -k 'test_device_set_in_config_toml or test_device_bypass_change_reads_saved_state or test_phone_device_bypass_repeat'
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase MANAGED 240s tests/test_managed.py
phase LAN 240s tests/test_net.py -k 'static_leases or dnsmasq_router_mode'
phase QT 240s tests/test_gui_qt.py -k test_devices_page_only_changes_routes_through_the_panel
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
~~~

- **FOCUSED и PANEL.** Проверьте фиксированный обход по MAC, IPv4 и подсети. При попытке вернуть устройство в VPN панель указывает на `network.bypass_hosts`, состояние показывает сохранённое правило, файл и сеть сохраняются. Назначение сервера устройству с таким адресом отклоняется.
- **FOCUSED и PANEL.** Запишите и снимите управляемый обход вне панели, затем смените режим запросом панели. Сверьте новое состояние, одно применение сети и успешный повтор после перезапуска. В полном прогоне проверьте прежний откат при отказе системы.
- **APP.** Сверьте первую смену и повтор с подписанным плоским запросом старого клиента. Прогон APP исключает проверку с настоящим Xray.
- **MANAGED, LAN и QT.** Сверьте хранение устройств, статические аренды DHCP и прежние запросы страницы устройств.

Оформите один обезличенный отчёт `<UTC>_p2-device-bypass-policy.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
