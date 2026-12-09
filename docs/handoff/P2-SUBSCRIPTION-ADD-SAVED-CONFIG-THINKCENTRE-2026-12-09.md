# ThinkCentre · P2 · добавление подписок и ссылок по сохранённой конфигурации

На `6ed4d6d8` принято сохранение фактических изменений настроек подписки. Прошло 256 проверок, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены сохранность кеша при эквивалентном запросе и его очистка после фактической смены заголовков. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/19a58337f0251b2fe9eb6a2beb6789dfc0d12d34/docs/reports/2026-12-09T2226Z_p2-subscription-edit-effective.md)

Команда добавления читает сохранённую конфигурацию перед записью. Имена активных и скрытых подписок из `config.toml` остаются занятыми. Ссылки, уже вписанные в файл, учитываются при проверке дублей.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-subscription-add-saved-config-2026-12-09-abf3d78f` |
| Кандидат | `abf3d78ff879b2368568ce363799ad9ae8d2d31a` |
| Родитель и предок бандла | `0ace1d28984dd06453cb82cf71fb21b9679e718e` |
| Ветка бандла | `refs/heads/test/p2-subscription-add-saved-config-20261209` |
| SHA-256 бандла | `b14b23b39005bc6f2f4b2ab5a87f771978f73c52ac5bd719eb89345d21168b1a` |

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
parent=0ace1d28984dd06453cb82cf71fb21b9679e718e
candidate=abf3d78ff879b2368568ce363799ad9ae8d2d31a
ref=refs/heads/test/p2-subscription-add-saved-config-20261209
card=docs/handoff/P2-SUBSCRIPTION-ADD-SAVED-CONFIG-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-subscription-add-saved-config.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-subscription-add-saved-config.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' b14b23b39005bc6f2f4b2ab5a87f771978f73c52ac5bd719eb89345d21168b1a \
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

## B. Занятые имена и ссылки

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

- `PANEL`. При прежнем состоянии панели в памяти добавьте подписку в `config.toml`. Повторите с отметкой скрытия. При явном занятом имени проверьте отказ, сохранность файла настроек и отсутствие события или пробуждения. При автоматическом имени сверьте свободный суффикс и одно событие добавления.
- `PANEL`. Добавьте отдельную ссылку в `config.toml` и отправьте её из панели до перечитывания демоном. Сверьте отказ для дубля. В запросе с дублем и новой ссылкой должна сохраниться только новая.
- `PANEL`. Проверьте отказ при нечитаемом `config.toml` и сохранность файлов. Повторите обычное добавление, настройку User-Agent и явное разрешение HTTP.
- `SETTINGS` и `APP`. Сверьте слияние настроек и контракт прежнего клиента. При средовом пропуске проверки Xray укажите причину.

Оформите один обезличенный отчёт `<UTC>_p2-subscription-add-saved-config.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса реальных подписок и сырые сетевые журналы оставьте внутри гостя.
