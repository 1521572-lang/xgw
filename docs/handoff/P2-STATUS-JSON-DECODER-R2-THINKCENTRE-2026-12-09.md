# ThinkCentre · P2 · повтор проверки ошибок декодирования снимка

На `5b4c9c1e` проба подтвердила обработку реальных отказов декодера и запись признака watchdog. Фазы `STATUS` и `LAN` не приняты. Два теста использовали вложенность 1001, которую декодер CPython 3.12.3 успешно разбирал. Остальные фазы прошли. [Первый отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/6949a865865901b4dcf7180cc3479d3bb69b6a71/docs/reports/2026-12-08T2146Z_p2-status-json-decoder.md)

Кандидат R2 проверяет вложенность через тот же стандартный JSON-декодер до записи тестового файла. Вход содержит свежую метку, признак демона и состояние Xray. Поэтому успешное чтение этого файла наблюдаемо в CLI и панели. Панель дополнительно проверяет восстановление после корректной записи.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-json-decoder-r2-2026-12-09-facaca67` |
| Кандидат | `facaca67809e697d3c54ef94f5f99c9dfcbc76ab` |
| Родитель и предок бандла | `64085c514094db51724b6d58efbfcbb91995be12` |
| Ветка бандла | `refs/heads/test/p2-status-json-decoder-r2-20261209` |
| SHA-256 бандла | `07725f5c92e0d993c6a542f22187e2808f9e7d6b2be98073b9673ae815135fb6` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback гостя.

~~~bash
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
parent=64085c514094db51724b6d58efbfcbb91995be12
candidate=facaca67809e697d3c54ef94f5f99c9dfcbc76ab
ref=refs/heads/test/p2-status-json-decoder-r2-20261209
card=docs/handoff/P2-STATUS-JSON-DECODER-R2-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-json-decoder-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-json-decoder-r2.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 07725f5c92e0d993c6a542f22187e2808f9e7d6b2be98073b9673ae815135fb6 \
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

## B. Повтор проверки чтения

Выполните четыре полных набора в одном госте. Сохраните исходы всех фаз и первую ошибку.

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        timeout -k 5s "$limit" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
        -q -rs --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase STATUS 420s tests/test_runtime.py
phase LAN 180s tests/test_notify_page.py
phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py
phase CLI 420s tests/test_cli.py tests/test_cli_commands.py
~~~

- `STATUS`. Сверьте отказ декодера в общей фикстуре. Проверьте вложенный JSON и длинное целое при обычном и неограниченном возрасте, сохранение байтов при чтении и снятии признака сбоя, запись признака watchdog.
- `LAN` и `PANEL`. Проверьте авторизованные ответы при отказе декодера, сохранение байтов и восстановление после корректной записи в том же сеансе. Для панели подтвердите отсутствие времени и `xray.ok=false` при повреждённом файле и возврат времени и `xray.ok=true` после нового снимка.
- `CLI`. Проверьте разовый снимок в `status --json`, код 0 и исходные байты повреждённого файла.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-json-decoder-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов по каждой фазе, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
