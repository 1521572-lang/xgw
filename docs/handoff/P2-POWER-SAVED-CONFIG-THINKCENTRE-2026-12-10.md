# ThinkCentre · P2 · включение VPN по сохранённой конфигурации

Откат разгрузки шлюза принят на `7155ba58`. Прошли 210 уникальных проверок без пропусков. Подтверждены проверка сохранённых правил прокси и возврат режима с сохранением параллельной правки. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/15165f2a9c45539f70dd9fecbba6bd5f2814707c/docs/reports/2026-12-10T1818Z_p2-gateway-direct-rollback.md)

Панель читает сохранённые настройки перед включением VPN и использует одну конфигурацию для проверки Xray и загрузки перехвата. При нечитаемых настройках включение отклоняется до изменения сети. Запрос выключения остаётся доступен, пока панель располагает рабочей конфигурацией.

Запрос веб-панели и Qt остаётся `POST /api/power` с полем `on`. Действуют сессия панели, проверки источника и проверка прав панели на применение сетевых настроек. Код входа действует 60 секунд, браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie. Привязанное приложение отправляет подписанный запрос того же действия.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-power-saved-config-2026-12-10-fcd65031` |
| Кандидат | `fcd650315cc9a9841ebb42c8d1eef2c118a19351` |
| Родитель и предок бандла | `8e6811ef5402cd603cbac2674862563422115385` |
| Ветка бандла | `refs/heads/test/p2-power-saved-config-20261210` |
| SHA-256 бандла | `4789a229282af97ca05fac7f31f7abed4d5c3b311731a2c0c15de1ed2cc6c594` |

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
parent=8e6811ef5402cd603cbac2674862563422115385
candidate=fcd650315cc9a9841ebb42c8d1eef2c118a19351
ref=refs/heads/test/p2-power-saved-config-20261210
card=docs/handoff/P2-POWER-SAVED-CONFIG-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-power-saved-config.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-power-saved-config.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 4789a229282af97ca05fac7f31f7abed4d5c3b311731a2c0c15de1ed2cc6c594 \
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

## B. Включение, отказ и восстановление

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
    -k 'test_power_on_uses_saved_capture_settings or test_power_off_remains_available or test_phone_power_on_uses_saved'
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
phase CLI 240s tests/test_cli_commands.py \
    -k 'test_enable_and_disable or test_enable_with_nothing_to_capture or test_enable_before_xray_has'
phase QT 240s tests/test_gui_qt.py -k test_power_click_goes_to_the_panel_once
~~~

- **FOCUSED и PANEL.** Отключите оба направления перехвата в файле после запуска панели. Отдельно подставьте нечитаемый TOML и нечитаемый файл панели. Сверьте отказ без изменения сети, выбора включения или событий. После восстановления настроек повторите включение. Проверьте выключение VPN при повреждённом TOML.
- **APP.** Повторите отказ и успешное включение из старого клиента с подписанным плоским запросом. Прогон APP исключает проверку с настоящим Xray.
- **CLI и QT.** Сверьте прежнее включение и выключение в CLI, отказ без подходящей конфигурации перехвата и команду кнопки включения из Qt.

Оформите один обезличенный отчёт `<UTC>_p2-power-saved-config.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
