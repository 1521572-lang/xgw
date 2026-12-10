# ThinkCentre · P2 · откат сетевой настройки устройства

Политика разгрузки устройства принята на `c57f4423`. Прошли 195 уникальных проверок без пропусков. Подтверждены отказ при полном обходе или конфликте с правилами прокси, сохранность параллельной записи и повтор. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/61352dd979cc83956d606b9fa0dd3dce4e207582/docs/reports/2026-12-10T1636Z_p2-kernel-device-policy.md)

При отказе применения сети панель откатывает запись, которую сама изменила. Состояние до и после записи фиксируется под блокировкой `panel.json`. Откат сохраняет записи других устройств и более новую правку того же устройства. Прежняя запись возвращается, если за это время её адрес не заняло другое устройство и её восстановление совместимо с сохранёнными настройками. Панель повторно применяет конфигурацию, прочитанную после отката.

Запросы остаются `POST /api/device`, `POST /api/device/route` и `POST /api/device/direct`. Действуют сессия панели, проверки источника и проверка прав панели на применение сетевых настроек. Код входа действует 60 секунд, браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-device-network-rollback-2026-12-10-c620c4c1` |
| Кандидат | `c620c4c138ed7bd8cc507ccff4cf2f2db620def7` |
| Родитель и предок бандла | `7d15982179f7654541a952065e6f1b7ffc80c212` |
| Ветка бандла | `refs/heads/test/p2-device-network-rollback-20261210` |
| SHA-256 бандла | `692d932d9a825323a0c60f25875fa238b24f8c40076d442f40571941ee13710a` |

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
parent=7d15982179f7654541a952065e6f1b7ffc80c212
candidate=c620c4c138ed7bd8cc507ccff4cf2f2db620def7
ref=refs/heads/test/p2-device-network-rollback-20261210
card=docs/handoff/P2-DEVICE-NETWORK-ROLLBACK-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-device-network-rollback.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-device-network-rollback.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 692d932d9a825323a0c60f25875fa238b24f8c40076d442f40571941ee13710a \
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

## B. Отказ сети и параллельная запись

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Четыре проверки FOCUSED входят в PANEL, две в MANAGED. При подсчёте уникальных проверок учтите эти повторы.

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
phase FOCUSED 240s tests/test_panel.py tests/test_managed.py -k test_device_network_rollback
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase MANAGED 240s tests/test_managed.py
phase NET 240s tests/test_net.py -k 'static_leases or dnsmasq_router_mode'
phase QT 240s tests/test_gui_qt.py -k test_devices_page_only_changes_routes_through_the_panel
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
~~~

- **FOCUSED и PANEL.** Вызовите отказ в применении сети при изменении обхода, маршрута и разгрузки. Во время применения сохраните записи других устройств во всех трёх списках. Проверьте откат только записи запроса, сохранность чужих записей, повторное применение сохранённого состояния и отсутствие события об успешной правке. Отдельно повторите сценарий с более новой записью того же устройства.
- **MANAGED и NET.** Сверьте возврат прежней записи после удаления и сохранность сетевых настроек, если освободившийся адрес уже занял другой клиент. Сверьте контракты статических аренд и DHCP.
- **QT и APP.** Сверьте прежние запросы устройств в Qt и смежные действия из приложения. Прогон APP исключает проверку с настоящим Xray.

Оформите один обезличенный отчёт `<UTC>_p2-device-network-rollback.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
