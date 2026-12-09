# ThinkCentre · P2 · повторные запросы проверки выпусков ядер

На `7e68badb` принята защита штатных обновлений при установке XGW. Прошли 331 проверка, включая пять нативных. ThinkCentre подтвердил повторную проверку очереди после подтверждения, чтение свежих версий и освобождение блокировки до настройки сети. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b37dea563f301fcf1fd661c5d7260e52d93aaac3/docs/reports/2026-12-09T1853Z_p2-install-core-guard.md)

Пока демон опрашивает выпуски, повторные запросы «Проверить выпуски» относятся к текущей проверке. После завершения можно запросить отдельный опрос. Это касается и планового запуска, и запуска с панели.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-core-check-request-coalescing-2026-12-09-227319ba` |
| Кандидат | `227319ba4aeb4b4deed80422fc32042d37d60dd0` |
| Родитель и предок бандла | `a9768c6494bb2c3f90fa49f5b9965864a24e47fc` |
| Ветка бандла | `refs/heads/test/p2-core-check-request-coalescing-20261209` |
| SHA-256 бандла | `3a6a16608f68e0d9e3b242f88cbb8fe1d3af4401e8e4c84666403e03cf0c8bc9` |

## A. Стенд и закрепление

Выполните оба блока последовательно в одном сеансе Bash. При подготовке скрипта гостя сохраните строку `#!/usr/bin/env bash` в его начале.

Используйте одноразовую VM Ubuntu 24.04 amd64 и обычного пользователя. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временные префиксы, подмену ответа GitHub и loopback гостя.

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
parent=a9768c6494bb2c3f90fa49f5b9965864a24e47fc
candidate=227319ba4aeb4b4deed80422fc32042d37d60dd0
ref=refs/heads/test/p2-core-check-request-coalescing-20261209
card=docs/handoff/P2-CORE-CHECK-REQUEST-COALESCING-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-core-check-request-coalescing.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-core-check-request-coalescing.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 3a6a16608f68e0d9e3b242f88cbb8fe1d3af4401e8e4c84666403e03cf0c8bc9 \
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

## B. Параллельные запросы и повтор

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
phase CORES 600s tests/test_cores.py \
    --deselect=tests/test_cores.py::test_xray_precheck_with_the_real_binary
phase DAEMON 240s tests/test_daemon.py \
    -k 'test_daemon_reload_keeps_background_handoff_without_waiting or test_manual_requests_are_kept_when_the_panel_still_calls_the_previous_daemon'
phase PANEL 480s tests/test_panel.py tests/test_panel_read_http.py
~~~

- `CORES`. Для планового и ручного запуска зафиксируйте один опрос при трёх дополнительных запросах во время ожидания. Повторите при успехе и при исключении. Сверьте занятость во время опроса, её снятие после завершения и отдельный опрос по новому запросу. Существующие проверки покрывают периодичность и общую блокировку с CLI.
- `CORES`. Укажите системные пропуски с `XGW_R05_HOST_NETNS` в причине. Запуск настоящего Xray исключён командой.
- `DAEMON`. Проверьте передачу фоновой работы при перечитывании настроек и запрос от панели, которая ещё обращается к предыдущему экземпляру демона.
- `PANEL`. Проверьте контракты команд и чтения панели на локальных фикстурах.

Оформите один обезличенный отчёт `<UTC>_p2-core-check-request-coalescing.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок и пропусков по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
