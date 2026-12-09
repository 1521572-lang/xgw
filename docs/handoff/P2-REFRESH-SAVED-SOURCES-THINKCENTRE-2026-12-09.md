# ThinkCentre · P2 · ручное обновление по сохранённому списку источников

На `abf3d78f` принято добавление подписок и ссылок по сохранённой конфигурации. Прошла 261 проверка, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены занятые имена, пропуск дублей ссылок и сохранность файлов при отказе. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/cb9e8edb9d84fe95bdbb144b6dc73e9957f6101c/docs/reports/2026-12-09T2256Z_p2-subscription-add-saved-config.md)

Ручное обновление учитывает подписки и отдельные ссылки из сохранённых настроек, в том числе до их перечитывания демоном. Запрос отклоняется при пустом списке, нечитаемых настройках или переходе в Standalone. Очередь передаёт принятый запрос следующему экземпляру демона при перечитывании настроек.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-refresh-saved-sources-2026-12-09-2214384b` |
| Кандидат | `2214384bd588f02db4430577dcd3a242f556e350` |
| Родитель и предок бандла | `86b55858677a7cc3015d63597289c044ed3dcc37` |
| Ветка бандла | `refs/heads/test/p2-refresh-saved-sources-20261209` |
| SHA-256 бандла | `6bd8b2977190e6605f19dd19a48a95b072679f3737fc4fd6c4feec82df53d248` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и Python с pytest. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY`. Панель, демон и приложение используют локальные фикстуры, а настройки пишутся во временные каталоги.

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
parent=86b55858677a7cc3015d63597289c044ed3dcc37
candidate=2214384bd588f02db4430577dcd3a242f556e350
ref=refs/heads/test/p2-refresh-saved-sources-20261209
card=docs/handoff/P2-REFRESH-SAVED-SOURCES-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-refresh-saved-sources.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-refresh-saved-sources.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 6bd8b2977190e6605f19dd19a48a95b072679f3737fc4fd6c4feec82df53d248 \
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

## B. Приём команды и передача очереди демону

Выполните все фазы и сохраните первую ошибку. Для Python используются отдельные временные каталоги и отчёты JUnit.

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
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase DAEMON 360s tests/test_daemon.py \
    -k 'test_refresh_request_is_served_on_the_next_tick or test_refresh_waits or test_manual_requests_are_kept'
phase APP 480s tests/test_appapi.py
~~~

- `PANEL`. При пустом списке в памяти сохраните первую подписку, затем отдельно повторите с первой ссылкой сервера. Сверьте успешный ответ, одну постановку запроса в очередь и прежние байты файла.
- `PANEL`. При прежнем списке в памяти сохраните пустой список, затем отдельно Standalone и нечитаемый TOML. Для каждого варианта сверьте ответ с соответствующей причиной, отсутствие запроса демону и сохранность файлов. Повторите базовые проверки шлюза при уже включённом Standalone и незапущенном демоне.
- `DAEMON`. Проверьте следующий такт, очередь при занятом такте, применение предыдущего опроса и передачу запроса от панели, ещё связанной с прежним экземпляром демона.
- `APP`. Сверьте совместимость запросов приложения. При средовом пропуске проверки Xray укажите причину.

Оформите один обезличенный отчёт `<UTC>_p2-refresh-saved-sources.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса реальных подписок и сырые сетевые журналы оставьте внутри гостя.
