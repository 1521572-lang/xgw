# ThinkCentre · P2 · назначение сервера устройству

Повтор переключения основного сервера принят на `a095c40d`. Прошли 235 уникальных проверок без пропусков. Подтверждены оба режима после внешней записи, повтор после перезапуска и работа замеров. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/073d1cffdd855d8d0417c9ebd0776d50b0ef340f/docs/reports/2026-12-10T1538Z_p2-sticky-selection-repeat.md)

Панель читает сохранённые настройки при назначении сервера устройству. `managed.set_route` сверяет выбранный отпечаток с отключёнными и убранными серверами под блокировкой `panel.json`. Если другой клиент успел исключить сервер, панель сообщает об отказе и перечитывает настройки. Выбор «авто» позволяет убрать уже сохранённое назначение, даже если его сервер исключён. При недоступности назначенного сервера во время работы действует прежний переход на основной.

Контракт веб-панели и Qt сохраняет `POST /api/device/route` с полями `mac` и `server`. Действуют сессия панели, проверки источника и проверка прав панели на применение сетевых настроек. Код входа действует 60 секунд, браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-device-route-selection-2026-12-10-dcd8f023` |
| Кандидат | `dcd8f023ed66a513e3b601ccf4c9688c4e426ad8` |
| Родитель и предок бандла | `5ab5f9c0a1cafde1d9e99dda7da9b1fd684b54cf` |
| Ветка бандла | `refs/heads/test/p2-device-route-selection-20261210` |
| SHA-256 бандла | `df673e40c4d7e4c8ab3673497b95c9a56795c4ae4b35ff4faa0d8659a401abce` |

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
parent=5ab5f9c0a1cafde1d9e99dda7da9b1fd684b54cf
candidate=dcd8f023ed66a513e3b601ccf4c9688c4e426ad8
ref=refs/heads/test/p2-device-route-selection-20261210
card=docs/handoff/P2-DEVICE-ROUTE-SELECTION-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-device-route-selection.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-device-route-selection.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' df673e40c4d7e4c8ab3673497b95c9a56795c4ae4b35ff4faa0d8659a401abce \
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

## B. Отказ, повтор и прежние маршруты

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
phase FOCUSED 240s tests/test_panel.py tests/test_managed.py \
    -k 'test_device_route_rejects_an_excluded_server or test_device_route_can_return_to_auto'
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase MANAGED 240s tests/test_managed.py
phase ROUTE 240s tests/test_generator.py tests/test_freepool_traffic.py \
    -k 'test_device_with_its_own_server_falls_back or test_panel_route_to_the_pool'
phase QT 240s tests/test_gui_qt.py -k test_devices_page_only_changes_routes_through_the_panel
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
~~~

- **FOCUSED и PANEL.** Отключите или уберите выбранный сервер до HTTP-запроса и перед записью маршрута во время запроса. Сверьте отказ, сохранность чужой записи и отсутствие применения сети, события и пробуждения. После возврата сервера в список проверьте успешное назначение.
- **MANAGED и ROUTE.** Сверьте сохранность уже записанного назначения при отказе и его удаление режимом «авто». Повторите выбор бесплатного пула и переход назначенного устройства на основной сервер при недоступности.
- **QT и APP.** Сверьте прежний запрос назначения из Qt и смежные действия приложения. Прогон APP исключает проверку с настоящим Xray.

Оформите один обезличенный отчёт `<UTC>_p2-device-route-selection.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
