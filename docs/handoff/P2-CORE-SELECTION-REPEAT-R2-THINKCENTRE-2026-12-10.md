# ThinkCentre · P2 · повтор выбора ядра сервера · R2

На `ea72860d` прошли 214 из 217 уникальных проверок. Три целевых сценария остановились при открытии SQLite: `Store` не реализует протокол контекстного менеджера. В R2 проверки читают события через существующий `actions.open_store`, который закрывает соединение. CLI и MANAGED прошли в первом прогоне. [Первый отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b4229fd86e595f81bf0799e01b7f3536effbcdd3/docs/reports/2026-12-10T1418Z_p2-core-selection-repeat.md) · [Исходное ТЗ](https://github.com/1521572-lang/xgw/blob/0ff9adc711ad3a2c67d4d2bbe74cc0a751de2a07/docs/handoff/P2-CORE-SELECTION-REPEAT-THINKCENTRE-2026-12-10.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-selection-repeat-r2-2026-12-10-54f383ef` |
| Кандидат | `54f383efd96e7f891c91907fa8dc02f9ccb9f50e` |
| Родитель и предок бандла | `c85a917d90696d282f3f8cd3387ce8b8270869f9` |
| Ветка бандла | `refs/heads/test/p2-core-selection-repeat-r2-20261210` |
| SHA-256 бандла | `ac944bb26991720a9ae4f43c38468be6d365c14cd425e29b32e4ce4254311394` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и локальные HTTP-фикстуры панели и приложения.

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
parent=c85a917d90696d282f3f8cd3387ce8b8270869f9
candidate=54f383efd96e7f891c91907fa8dc02f9ccb9f50e
ref=refs/heads/test/p2-core-selection-repeat-r2-20261210
card=docs/handoff/P2-CORE-SELECTION-REPEAT-R2-THINKCENTRE-2026-12-10.md
artifact=docs/handoff/artifacts/xgw-p2-core-selection-repeat-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-selection-repeat-r2.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' ac944bb26991720a9ae4f43c38468be6d365c14cd425e29b32e4ce4254311394 \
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

## B. Повтор упавших фаз

Выполните FOCUSED, PANEL и APP. Сохраните первый сбой, если он появится. Две проверки FOCUSED входят в PANEL, одна в APP. При подсчёте уникальных проверок учтите эти повторы.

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
    -k 'test_server_core_repeat or test_server_core_can_retry or test_phone_core_repeat'
phase PANEL 600s tests/test_panel.py tests/test_panel_read_http.py
phase APP 480s tests/test_appapi.py -k 'not test_phone_config_passes_live_xray_test'
~~~

- **FOCUSED и PANEL.** Сохраните выбор вне панели, затем повторите его через HTTP и после перезапуска HTTP-панели. Сверьте успешный ответ, актуальное состояние панели, сохранность файла, отсутствие нового события и пробуждения. Проверьте отказ при повреждённых настройках и реальную смену после их восстановления.
- **FOCUSED и APP.** Сверьте запись и пробуждение при первой смене с телефона, а затем прежний успешный ответ без новой записи события и пробуждения. Используйте плоский запрос старого клиента. Прогон APP исключает проверку с настоящим Xray.

Оформите один обезличенный отчёт `<UTC>_p2-core-selection-repeat-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies, адреса серверов и сырые сетевые журналы оставьте внутри гостя.
