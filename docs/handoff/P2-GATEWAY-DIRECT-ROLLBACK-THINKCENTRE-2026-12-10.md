# ThinkCentre · P2 · откат разгрузки шлюза

Ошибки восстановления сетевых настроек устройства приняты на `022353d4`. Прошли 254 уникальные проверки без пропусков. Подтверждены отдельные причины первичного отказа, неудачи отката записи и сбоя повторного применения. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/626c42ba7985cced2bbad053213a0d7fe080e549/docs/reports/2026-12-10T1720Z_p2-device-network-recovery-result.md)

Общий переключатель разгрузки шлюза проверяет сохранённые правила прокси перед включением. Прежнее значение `kernel_direct` фиксируется под блокировкой `panel.json` в той же операции, что и запись. При сбое применения откат возвращает прежнее значение, если режим сохранился таким, каким его записал запрос. Если режим уже изменил другой клиент, панель сохраняет его выбор и повторно применяет сохранённую конфигурацию.

Запрос веб-панели остаётся `POST /api/direct` с полем `on`. Действуют сессия панели, проверки источника и проверка прав панели на применение сетевых настроек. Код входа действует 60 секунд, браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-gateway-direct-rollback-2026-12-10-7155ba58` |
| Кандидат | `7155ba585469851d865d318f515af4049209316c` |
| Родитель и предок бандла | `96117d8d9f381c87c11f178d233df5556e5c462a` |
| Ветка бандла | `refs/heads/test/p2-gateway-direct-rollback-20261210` |
| SHA-256 бандла | `0eaf284a21988589817989c958693360d30c91e9efc0c0b476ca12ace0751216` |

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
parent=96117d8d9f381c87c11f178d233df5556e5c462a
candidate=7155ba585469851d865d318f515af4049209316c
ref=refs/heads/test/p2-gateway-direct-rollback-20261210
card=docs/handoff/P2-GATEWAY-DIRECT-ROLLBACK-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-gateway-direct-rollback.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-gateway-direct-rollback.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 0eaf284a21988589817989c958693360d30c91e9efc0c0b476ca12ace0751216 \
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

## B. Актуальный конфиг и откат

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Все четыре проверки FOCUSED входят в PANEL. При подсчёте уникальных проверок учтите эти повторы.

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
phase FOCUSED 240s tests/test_panel.py -k test_gateway_direct
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase MANAGED 240s tests/test_managed.py
phase NFT 240s tests/test_nft.py \
    -k 'test_russian_addresses_go_past_xray_in_the_kernel or test_capture_approves_only_explicit_direct_paths'
phase QT 240s tests/test_gui_qt.py -k test_devices_page_only_changes_routes_through_the_panel
~~~

- **FOCUSED и PANEL.** После запуска панели сохраните правило `routing.proxy_domains`. Запрос включения должен завершиться отказом без записи и применения. После восстановления исходной конфигурации включение проходит. Повтор после перезапуска панели сохраняет режим без второго применения.
- **FOCUSED и PANEL.** Воспроизведите отказ сети при включении с наследуемым значением, с параллельной правкой перед записью и с параллельной правкой после записи. Сверьте сохранённое значение, конфигурацию повторного применения и отсутствие события об успешной правке. Более новая правка даёт отдельное сообщение о результате.
- **MANAGED, NFT и QT.** Сверьте контракты хранения переключателей, построения правил ядра и прежние запросы страницы устройств.

Оформите один обезличенный отчёт `<UTC>_p2-gateway-direct-rollback.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
