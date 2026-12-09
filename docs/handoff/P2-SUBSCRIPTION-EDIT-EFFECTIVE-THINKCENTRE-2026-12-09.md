# ThinkCentre · P2 · сохранение фактических изменений настроек подписки

На `b3bd5150` принято удаление подписки по сохранённому состоянию. Прошло 254 проверки, один сценарий с настоящим Xray пропущен по условиям VM. Подтверждены актуальность списка, сохранность кеша при повторе и отсутствие лишних событий и пробуждений. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/1014958e42a9024ee7c7b10e8c7c48c12896ed8b/docs/reports/2026-12-09T2206Z_p2-subscription-remove-state.md)

Команда редактирования сравнивает нормализованные параметры с сохранённой записью под блокировкой. Если значения совпали, файл и кеш сохраняются, а панель сообщает, что настройки не изменились. При фактической смене User-Agent или заголовков кеш очищается. Отдельная смена разрешения HTTP сохраняет существующий набор серверов.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-subscription-edit-effective-2026-12-09-6ed4d6d8` |
| Кандидат | `6ed4d6d8348016848250a585346c83416c9d2018` |
| Родитель и предок бандла | `592e2fc5db022ae8328eddc29f581db62f70a321` |
| Ветка бандла | `refs/heads/test/p2-subscription-edit-effective-20261209` |
| SHA-256 бандла | `c18cdd5c82fa6ec5e6aa48a032d4da1dc1b0cbf69df86bfd500e1bb855b670d4` |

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
parent=592e2fc5db022ae8328eddc29f581db62f70a321
candidate=6ed4d6d8348016848250a585346c83416c9d2018
ref=refs/heads/test/p2-subscription-edit-effective-20261209
card=docs/handoff/P2-SUBSCRIPTION-EDIT-EFFECTIVE-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-subscription-edit-effective.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-subscription-edit-effective.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' c18cdd5c82fa6ec5e6aa48a032d4da1dc1b0cbf69df86bfd500e1bb855b670d4 \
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

## B. Эквивалентные значения и обновление кеша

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

- `PANEL`. Отправьте прежние User-Agent и заголовки с внешними пробелами и разрешение HTTP для записи HTTPS. Сверьте успешный ответ без изменения, прежние байты и inode файла панели, сохранность кеша, отсутствие события редактирования и пробуждения демона.
- `PANEL`. Запишите те же параметры другим писателем между чтением и изменением. Сверьте перечитанные параметры, сохранность кеша, созданного для новых заголовков, и отсутствие второй записи.
- `PANEL`. Сверьте очистку старого кеша при фактической смене заголовков, сохранность набора серверов при смене только разрешения HTTP и штатный отказ редактирования подписки из `config.toml`.
- `SETTINGS` и `APP`. Проверьте прежний результат функции для найденной и отсутствующей подписки, включая повтор без записи, и совместимость запросов приложения. При средовом пропуске проверки Xray укажите причину.

Оформите один обезличенный отчёт `<UTC>_p2-subscription-edit-effective.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса реальных подписок и сырые сетевые журналы оставьте внутри гостя.
