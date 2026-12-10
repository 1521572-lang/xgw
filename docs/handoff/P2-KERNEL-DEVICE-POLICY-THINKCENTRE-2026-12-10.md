# ThinkCentre · P2 · политика разгрузки устройства

Возврат устройства в VPN принят на `7cf6e69e`. Прошли 239 уникальных проверок без пропусков. Подтверждены отказ при фиксированном обходе, чтение сохранённого состояния и повтор без применения сети. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/cf7afee61873ca02c139a1da46b755a323cffdb9/docs/reports/2026-12-10T1617Z_p2-device-bypass-policy.md)

Перед включением разгрузки панель читает сохранённые `routing.proxy_domains` и `network.bypass_hosts`. Она отклоняет запрос при конфликте с правилами прокси или полном обходе VPN. `managed.set_kernel_device` проверяет управляемый обход под блокировкой `panel.json`, если его успел включить другой клиент. Снять старую запись разгрузки можно при действующем полном обходе.

Запрос веб-панели остаётся `POST /api/device/direct` с полями `mac` и `on`. Действуют сессия панели, проверки источника и проверка прав панели на применение сетевых настроек. Код входа действует 60 секунд, браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-kernel-device-policy-2026-12-10-c57f4423` |
| Кандидат | `c57f44230331a89d9b780f246d563a093fa4d013` |
| Родитель и предок бандла | `0d662976391d36fea9ba8352fa421100d9f57d71` |
| Ветка бандла | `refs/heads/test/p2-kernel-device-policy-20261210` |
| SHA-256 бандла | `68a39afdaca443ea42266ef9cb678a282a14515e3f7eb7c8ce0c0a52625358c8` |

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
parent=0d662976391d36fea9ba8352fa421100d9f57d71
candidate=c57f44230331a89d9b780f246d563a093fa4d013
ref=refs/heads/test/p2-kernel-device-policy-20261210
card=docs/handoff/P2-KERNEL-DEVICE-POLICY-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-kernel-device-policy.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-kernel-device-policy.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 68a39afdaca443ea42266ef9cb678a282a14515e3f7eb7c8ce0c0a52625358c8 \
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

## B. Актуальная политика, конфликт и повтор

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Три проверки FOCUSED входят в PANEL, одна в MANAGED. При подсчёте уникальных проверок учтите эти повторы.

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
phase FOCUSED 240s tests/test_panel.py tests/test_managed.py -k test_device_kernel_direct
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase MANAGED 240s tests/test_managed.py
phase NFT 240s tests/test_nft.py \
    -k 'test_russian_addresses_go_past_xray_in_the_kernel or test_capture_approves_only_explicit_direct_paths'
phase QT 240s tests/test_gui_qt.py -k test_devices_page_only_changes_routes_through_the_panel
~~~

- **FOCUSED и PANEL.** После запуска панели добавьте правило прокси или подсеть обхода в сохранённую конфигурацию. Сверьте отказ без записи, события и применения сети. Верните рабочую конфигурацию и повторите успешное включение.
- **FOCUSED и MANAGED.** Включите полный обход между проверкой и записью разгрузки. Сверьте отказ, сохранность чужой записи и повтор после снятия обхода. Убедитесь, что старую запись разгрузки можно удалить при действующем полном обходе.
- **NFT и QT.** Сверьте прежнее построение правил ядра для разгрузки и запросы страницы устройств.

Оформите один обезличенный отчёт `<UTC>_p2-kernel-device-policy.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
