# ThinkCentre · P2 · возврат скрытой подписки по сохранённому состоянию

На `a5dcb323` принято удаление отдельной ссылки сервера. Все 155 проверок прошли без пропусков. Подтверждены проверка списка перед командой, смена сеанса Qt, раздельные ответы панели и сохранность настроек при отказе. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b51d1c14ffc17820ff5879a48418c1de06a32d9c/docs/reports/2026-12-09T2126Z_p2-server-link-remove.md)

Команда возврата скрытой подписки читает сохранённые настройки перед изменением. Если другой писатель уже снял отметку, панель перечитывает состояние и сообщает, что скрытой подписки больше нет. Событие и пробуждение демона относятся к запросу, который снял отметку.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-subscription-restore-state-2026-12-09-a7c23e29` |
| Кандидат | `a7c23e291fb75d451a99e1099246ed419dfec305` |
| Родитель и предок бандла | `c1a0e17aae4d569d450f50bea7a646e8d0853592` |
| Ветка бандла | `refs/heads/test/p2-subscription-restore-state-20261209` |
| SHA-256 бандла | `1b3dc1810a2c5a579700d7879ebe8c78db144926d06eda1f00bfa514afbaee3c` |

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
parent=c1a0e17aae4d569d450f50bea7a646e8d0853592
candidate=a7c23e291fb75d451a99e1099246ed419dfec305
ref=refs/heads/test/p2-subscription-restore-state-20261209
card=docs/handoff/P2-SUBSCRIPTION-RESTORE-STATE-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-subscription-restore-state.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-subscription-restore-state.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 1b3dc1810a2c5a579700d7879ebe8c78db144926d06eda1f00bfa514afbaee3c \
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

## B. Актуальность команды и сохранность подписки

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

- `PANEL`. Спрячьте подписку в файле панели, сохранив прежнее состояние в памяти. Запрос возврата должен снять отметку в файле, показать подписку и дать одно событие с пробуждением демона.
- `PANEL`. Проверьте два варианта возврата другим писателем. В первом отметка снята до запроса, во втором — при записи команды. В обоих случаях ждите штатный ответ об отсутствующей скрытой подписке, актуальный список, ноль новых событий и пробуждений. Сверьте сохранность `config.toml`, кеша подписки и байтов файла панели после записи другого писателя.
- `PANEL`. При ошибке чтения TOML сверяйте ответ об отказе и сохранность отметки. Повторите базовый сценарий и повторный запрос прежнего клиента.
- `SETTINGS` и `APP`. Проверьте слияние настроек и запросы приложения через панель на локальной фикстуре. При приёмке укажите коды всех фаз.

Оформите один обезличенный отчёт `<UTC>_p2-subscription-restore-state.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса реальных подписок и сырые сетевые журналы оставьте внутри гостя.
