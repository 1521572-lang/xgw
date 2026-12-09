# ThinkCentre · P2 · удаление подписки по сохранённому состоянию

На `a7c23e29` принят возврат скрытой подписки. Прошло 249 проверок, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены возврат по сохранённому состоянию, отказ при повторе или ошибке чтения и сохранность настроек и кеша. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/0f26d39d2b8a849237af0e50a6840e855b779e1a/docs/reports/2026-12-09T2147Z_p2-subscription-restore-state.md)

Команда удаления перечитывает сохранённые настройки и проверяет результат записи. Когда другой писатель уже удалил или скрыл подписку, команда показывает актуальный список без нового события, пробуждения демона и очистки кеша. Кеш подписки из панели очищается после фактического удаления. При скрытии подписки из `config.toml` кеш сохраняется для возврата.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-subscription-remove-state-2026-12-09-b3bd5150` |
| Кандидат | `b3bd5150407f235a742024745e01e8c22e1b9e3b` |
| Родитель и предок бандла | `cc02e2588f958a6ae763bc25473e43360514f4d5` |
| Ветка бандла | `refs/heads/test/p2-subscription-remove-state-20261209` |
| SHA-256 бандла | `b7336bf7deaa4b4680a93eb0fa9e4ae0574d46184c2a57bd755ca0736071b4da` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и Python с pytest. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY`. Панель и приложение используют локальные фикстуры, а настройки и кеш пишутся во временные каталоги.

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
parent=cc02e2588f958a6ae763bc25473e43360514f4d5
candidate=b3bd5150407f235a742024745e01e8c22e1b9e3b
ref=refs/heads/test/p2-subscription-remove-state-20261209
card=docs/handoff/P2-SUBSCRIPTION-REMOVE-STATE-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-subscription-remove-state.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-subscription-remove-state.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' b7336bf7deaa4b4680a93eb0fa9e4ae0574d46184c2a57bd755ca0736071b4da \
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

## B. Актуальность удаления и сохранность кеша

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
phase SETTINGS 360s tests/test_managed.py tests/test_config.py
phase APP 480s tests/test_appapi.py
~~~

- `PANEL`. Добавьте подписку в файл панели через второй писатель при прежнем состоянии в памяти. Сверьте успешное удаление, очистку её кеша, одно событие и пробуждение демона.
- `PANEL`. Проверьте два момента изменения другим писателем для подписки из панели и из `config.toml`. В первом изменение сделано до запроса, во втором — при записи команды. Во всех четырёх случаях сверяйте штатный отказ, актуальные списки, сохранность кеша и записи другого писателя, отсутствие события и пробуждения.
- `PANEL`. Повторите базовые сценарии удаления подписки из панели, скрытия подписки из `config.toml` и её возврата с сохранённым кешем.
- `SETTINGS` и `APP`. Проверьте слияние настроек и запросы прежнего клиента через панель. При средовом пропуске проверки Xray укажите причину в отчёте.

Оформите один обезличенный отчёт `<UTC>_p2-subscription-remove-state.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса реальных подписок и сырые сетевые журналы оставьте внутри гостя.
