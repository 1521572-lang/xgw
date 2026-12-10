# ThinkCentre · P2 · ошибки восстановления сетевых настроек устройства

Откат сетевой настройки устройства принят на `c620c4c1`. Прошли 249 уникальных проверок без пропусков. Подтверждены откат одной записи, сохранность параллельных изменений и повторное применение сохранённого состояния. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/9ac4bdfb77735705c2fe79bf6d7f32cb9ca8633d/docs/reports/2026-12-10T1657Z_p2-device-network-rollback.md)

Панель сообщает о первичном отказе и отдельно об ошибке отката записи или повторного применения сети. Ошибка ввода-вывода во время первого применения тоже запускает откат записи. Если вернуть запись не удалось, ответ сообщает об этом, а панель завершает запрос до повторного применения.

Входы веб-панели `/api/device`, `/api/device/route` и `/api/device/direct` и формат ответа остаются прежними. Действуют сессия панели, проверки источника и проверка прав панели на применение сетевых настроек. Код входа действует 60 секунд, браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-device-network-recovery-result-2026-12-10-022353d4` |
| Кандидат | `022353d444efc3e4f30d7c0c11c541bd42f19634` |
| Родитель и предок бандла | `28b37ba6bb70a9b1d8aaf74ab843472ee98aea25` |
| Ветка бандла | `refs/heads/test/p2-device-network-recovery-result-20261210` |
| SHA-256 бандла | `f3d5ac8d45ceb226f7c152818915dddddea982bdb316db23e455dcf288c06d32` |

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
parent=28b37ba6bb70a9b1d8aaf74ab843472ee98aea25
candidate=022353d444efc3e4f30d7c0c11c541bd42f19634
ref=refs/heads/test/p2-device-network-recovery-result-20261210
card=docs/handoff/P2-DEVICE-NETWORK-RECOVERY-RESULT-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-device-network-recovery-result.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-device-network-recovery-result.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' f3d5ac8d45ceb226f7c152818915dddddea982bdb316db23e455dcf288c06d32 \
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

## B. Первичный отказ и восстановление

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Все пять проверок FOCUSED входят в PANEL. При подсчёте уникальных проверок учтите эти повторы.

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
phase FOCUSED 240s tests/test_panel.py -k test_device_network_recovery
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase MANAGED 240s tests/test_managed.py
phase NET 240s tests/test_net.py -k 'static_leases or dnsmasq_router_mode'
phase QT 240s tests/test_gui_qt.py -k test_devices_page_only_changes_routes_through_the_panel
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
~~~

- **FOCUSED и PANEL.** Воспроизведите отказ сети, ошибку ввода-вывода и ошибку чтения сохранённых настроек при повторном применении. Сверьте обе причины в ответе, сохранность записи после отката и отсутствие события об успешной правке. Отдельно проверьте успешный откат после первичной ошибки ввода-вывода и ответ при неудаче записи отката.
- **PANEL и MANAGED.** Повторите сохранение более новых и параллельных записей при сетевом отказе и прежний сценарий сбоя DHCP.
- **NET, QT и APP.** Сверьте статические аренды, прежние запросы устройств в Qt и смежные действия из приложения. Прогон APP исключает проверку с настоящим Xray.

Оформите один обезличенный отчёт `<UTC>_p2-device-network-recovery-result.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
