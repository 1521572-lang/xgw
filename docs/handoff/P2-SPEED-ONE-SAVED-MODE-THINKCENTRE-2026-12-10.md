# ThinkCentre · P2 · приём замера скорости одного сервера

На `3c486e68` принят показ причины ожидания WAN при замерах скорости. Все 203 проверки прошли без пропусков. Подтверждены показ причины для общего и отдельного ручного замера, очистка после восстановления связи и совместимость со старым ответом. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/3be6c3a4588a556b136edca832aee91e286ad76f/docs/reports/2026-12-10T0824Z_p2-speed-wan-status.md)

Ручной замер одного сервера использует те же проверки режима VPN, что общий замер. Отказ при Standalone или нечитаемых настройках возвращается через прежний ответ команды. После возврата VPN отдельный замер снова доступен, в том числе при нулевых интервалах общих замеров.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-one-saved-mode-2026-12-10-5b36aea7` |
| Кандидат | `5b36aea7cd128855b0e5810c834149dfa1e8b108` |
| Родитель и предок бандла | `38ade7363716d8aaf77fbc36f129fa08f3b6f1ad` |
| Ветка бандла | `refs/heads/test/p2-speed-one-saved-mode-20261210` |
| SHA-256 бандла | `7f8fceba8718ede011a673355fe0659a4c64b7b548a858d442fadda9d89df6ee` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и локальные фикстуры HTTP, приложения и демона.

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
parent=38ade7363716d8aaf77fbc36f129fa08f3b6f1ad
candidate=5b36aea7cd128855b0e5810c834149dfa1e8b108
ref=refs/heads/test/p2-speed-one-saved-mode-20261210
card=docs/handoff/P2-SPEED-ONE-SAVED-MODE-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-one-saved-mode.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-one-saved-mode.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 7f8fceba8718ede011a673355fe0659a4c64b7b548a858d442fadda9d89df6ee \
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

## B. Приём заявки на один сервер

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
phase APP 480s tests/test_appapi.py
phase DAEMON 360s tests/test_daemon_main.py \
    -k 'test_one_server or the_button or test_bulk_speed_repeats or test_speed_requests_wait_for_wan'
~~~

- **PANEL.** При активном и при сохранённом Standalone проверьте отказ для известного сервера. Отдельно проверьте Standalone в применённой конфигурации Xray, когда настройки уже вернулись в обычный режим, и ошибку чтения TOML. На отказе запрос не попадает в очередь и демон не просыпается. Сверьте байты настроек и применённой конфигурации.
- **PANEL.** После возврата VPN повторите запрос для прежнего тега с нулевыми интервалами общего замера. В очередь попадает один отпечаток, прежняя форма запроса и ответа сохраняется. Повторите проверки неизвестного и пустого тега, смены роли и ограничений на серверы x100. Сверьте допуск общего замера, обновления подписок и проверки запасных.
- **APP.** Сверьте подписанный запрос с привычным объектом `body`. При сохранённом Standalone он возвращает прикладной отказ, после возврата принимается. При средовом пропуске проверки Xray укажите причину.
- **DAEMON.** Повторите замер отдельного сервера, его приоритет внутри общего круга и обслуживание ранее принятых запросов после возврата WAN.

Оформите один обезличенный отчёт `<UTC>_p2-speed-one-saved-mode.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
