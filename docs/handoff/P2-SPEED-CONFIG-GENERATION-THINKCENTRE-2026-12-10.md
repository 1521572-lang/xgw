# ThinkCentre · P2 · замеры после применения конфигурации Xray

Запуск общего замера до первых проб принят на `2a77816d`. Прошли 217 уникальных проверок без пропусков. Подтверждены ожидание при пустом снимке, замер готовых запасных и завершение по сроку. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/dc15f7ed781b348314ee4b3e85cda7fc3533b5e4/docs/reports/2026-12-10T1324Z_p2-speed-observatory-start.md)

Демон считывает пробы Xray перед возможным применением конфигурации в том же такте. Кандидат переносит замеры серверов подписки на следующий такт, чтобы очередь дождалась свежего снимка. Сохраняются новые заявки, прогресс начатого круга и отдельный запрос.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-speed-config-generation-2026-12-10-e5029ad9` |
| Кандидат | `e5029ad95e796945bd0bd733928317f27130b56d` |
| Родитель и предок бандла | `2ae5d769eaebdb9cb5514c1a6d046bda2ec19201` |
| Ветка бандла | `refs/heads/test/p2-speed-config-generation-20261210` |
| SHA-256 бандла | `ed5561b8b0b83b4ea47e98ff96dab7b630d75e9877cc084fb1cdc8d62588ee92` |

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
parent=2ae5d769eaebdb9cb5514c1a6d046bda2ec19201
candidate=e5029ad95e796945bd0bd733928317f27130b56d
ref=refs/heads/test/p2-speed-config-generation-20261210
card=docs/handoff/P2-SPEED-CONFIG-GENERATION-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-speed-config-generation.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-speed-config-generation.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ed5561b8b0b83b4ea47e98ff96dab7b630d75e9877cc084fb1cdc8d62588ee92 \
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

## B. Перенос замеров на следующий такт

Начните с FOCUSED, затем выполните остальные фазы и сохраните первую ошибку. Шесть проверок FOCUSED повторяются в полном наборе ROUND. При подсчёте уникальных проверок учтите повтор.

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
phase FOCUSED 240s tests/test_daemon_main.py \
    -k test_speed_requests_wait_for_the_tick_after_xray_config_applies
phase ROUND 900s tests/test_daemon_main.py
phase GUARD 420s tests/test_guard.py
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
phase CLI 180s tests/test_cli_commands.py -k test_status_reads_wait_only_from_a_fresh_daemon_snapshot
phase APP 180s tests/test_appapi.py -k 'phone_speed or paired_phone_reads or actions_are_the_panel_buttons'
~~~

- **FOCUSED и ROUND.** Проверьте применение конфигурации после чтения проб для нового общего замера, начатого круга и отдельной заявки. Повторите с включённым и выключенным выбором основного сервера. В такте применения записи замера и прогресс сохраняются, а заявки остаются занятыми. После нового снимка ожидаемые серверы измеряются по одному разу, занятость снимается.
- **ROUND и GUARD.** Повторите ожидание при пустом снимке, срок ожидания, паузу при отказе адреса проб, плановые замеры и контроль скорости.
- **PANEL, CLI и APP.** Сверьте занятость и передачу причин ожидания в клиентские интерфейсы.

Оформите один обезличенный отчёт `<UTC>_p2-speed-config-generation.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
