# ThinkCentre · P2 · выключение FreePool и маршруты устройств

Включение VPN по сохранённой конфигурации принято на `fcd65031`. Прошли 228 уникальных проверок без пропусков. Подтверждены отказ при непригодных настройках, успешный повтор после восстановления и доступность выключения. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/eb87b9ed46572a9bb07898aef5894a55c6e28ff4/docs/reports/2026-12-10T1837Z_p2-power-saved-config.md)

Под общей блокировкой `panel.json` панель проверяет назначенные маршруты перед выключением FreePool, а запись нового маршрута проверяет сохранённый режим пула. Если маршрут успел сохраниться первым, выключение через панель отклоняется. Если первым сохранилось выключение, назначение отклоняется до применения сети. Возврат устройства в «авто» остаётся доступен, а CLI сохраняет право выключить пул с предупреждением об устройствах.

Запросы веб-панели остаются `POST /api/freepool/mode` и `POST /api/device/route`. Действуют прежние проверки сессии, источника и прав на применение сети. Код входа действует 60 секунд, браузер получает cookie с `Max-Age=31536000`. При ротации токена сервер отклоняет прежний cookie.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-pool-mode-route-lock-2026-12-10-a187b89e` |
| Кандидат | `a187b89e147d72500266ee2e74ccafde8c1d6743` |
| Родитель и предок бандла | `0886dbb16697db79f3715b562dd6a9a030a59e5f` |
| Ветка бандла | `refs/heads/test/p2-pool-mode-route-lock-20261210` |
| SHA-256 бандла | `2d9745e5c98cd7477d6d433cac7004eb8ca3e779e753f04ea5a3bb620f5ae9a2` |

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
parent=0886dbb16697db79f3715b562dd6a9a030a59e5f
candidate=a187b89e147d72500266ee2e74ccafde8c1d6743
ref=refs/heads/test/p2-pool-mode-route-lock-20261210
card=docs/handoff/P2-POOL-MODE-ROUTE-LOCK-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-pool-mode-route-lock.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-pool-mode-route-lock.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 2d9745e5c98cd7477d6d433cac7004eb8ca3e779e753f04ea5a3bb620f5ae9a2 \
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

## B. Порядок параллельных записей

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Две проверки FOCUSED входят в PANEL, одна в POOL. При подсчёте уникальных проверок учтите эти повторы.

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
phase FOCUSED 240s tests/test_panel.py tests/test_freepool_traffic.py \
    -k 'test_pool_mode_shutdown or test_pool_route_respects or test_panel_route_to_the_pool'
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase MANAGED 240s tests/test_managed.py
phase POOL 300s tests/test_freepool_traffic.py \
    -k 'test_panel_route_to_the_pool or test_whole_house_is_not_switched_on or test_the_working_config_follows_the_mode'
phase QT 240s tests/test_gui_qt.py -k test_devices_page_only_changes_routes_through_the_panel
~~~

- **FOCUSED и PANEL.** Назначьте маршрут между чтением состояния панели и выключением пула. Сверьте отказ выключения, сохранность назначения и отсутствие повторной записи или пробуждения. Снимите маршрут и повторите выключение.
- **FOCUSED, PANEL и MANAGED.** Выключите пул перед записью нового маршрута. Сверьте отказ без применения сети, затем восстановите наблюдение и повторите назначение.
- **POOL и QT.** Сверьте вариант выключения по команде с предупреждением, возврат к «авто», прежние правила режима всего дома и запрос назначения в Qt.

Оформите один обезличенный отчёт `<UTC>_p2-pool-mode-route-lock.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
