# ThinkCentre · P2 · активный проверочный хост в статусе

Повтор наблюдений хостов и bootstrap-DNS принят на `447fc74`. WEB прошёл 28/28, PANEL прошёл 100/100. [Отчёт повторной приёмки](https://github.com/1521572-lang/xgw/blob/5ec2ed86ef469d57a9e300e5c29c8d26df138e08/docs/reports/2026-12-09T0430Z_p2-status-network-diagnostics-r2.md)

У проверочных адресов с разными путями одного домена после маскирования одинаковые URL. Снимок теперь запоминает активную строку в поле `active` до маскирования, чтобы CLI и Web могли её отличить. В старом снимке метка показывается при единственном совпадении URL.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-active-probe-host-2026-12-09-7df8be7` |
| Кандидат | `7df8be7b349fcdc77f0b3e1f393ab5c4e0fa2042` |
| Родитель и предок бандла | `aad6fdb83d5c6906b919ec6d99224cd52fa6b126` |
| Ветка бандла | `refs/heads/test/p2-status-active-probe-host-20261209` |
| SHA-256 бандла | `9b4c012ddea22a45eb0a41bb0a0e75408695f57e67239ae9512e59b505a30c30` |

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
parent=aad6fdb83d5c6906b919ec6d99224cd52fa6b126
candidate=7df8be7b349fcdc77f0b3e1f393ab5c4e0fa2042
ref=refs/heads/test/p2-status-active-probe-host-20261209
card=docs/handoff/P2-STATUS-ACTIVE-PROBE-HOST-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-active-probe-host.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-active-probe-host.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 9b4c012ddea22a45eb0a41bb0a0e75408695f57e67239ae9512e59b505a30c30 \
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

## B. Проверка статуса, API и отображения

Используйте Node.js 18 или новее. Выполните все фазы и сохраните первую ошибку.

~~~bash
web_rc=0
node --version
timeout -k 5s 120s node --test \
    tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
    >"$work/WEB.log" 2>&1 || web_rc=$?
cat "$work/WEB.log"
printf 'WEB RC=%s\n' "$web_rc"

export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        timeout -k 5s "$limit" \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py
phase CLI 420s tests/test_cli.py tests/test_cli_commands.py
phase STATUS 420s tests/test_runtime.py
phase PROBES 420s tests/test_tspu.py
~~~

- `CLI`. Проверьте два адреса одного домена с разными путями. В JSON их значения `url` и `current` должны быть маскированы, а `active=true` должен стоять только у второй строки. В текстовом статусе ожидается одна отметка у этой строки. В старом снимке с двумя совпадающими масками меток нет. Проверьте байты снимка после чтения.
- `PANEL`. Сверьте те же маски и оба булевых значения в авторизованном API. Повторите проверку повреждённых элементов и старого ответа.
- `WEB`. Сверьте одну метку при явных флагах, отсутствие меток при двух совпадениях в старом ответе и одну метку при единственном совпадении в старом ответе. Ошибки хостов и счётчик DNS должны отображаться.
- `STATUS` и `PROBES`. Повторите чтение снимка и обычную работу наблюдений на фикстурах, включая переход с одного проверочного адреса на другой после ошибки.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-active-probe-host.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
