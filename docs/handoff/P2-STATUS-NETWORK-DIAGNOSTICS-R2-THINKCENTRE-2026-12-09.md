# ThinkCentre · P2 · повтор проверки панели и Web

На `1a2ce1e9` закрепление прошло, `PANEL` дал 99/100, `WEB` дал 27/28, остальные фазы прошли. Тест API ожидал полный URL вместо маскированного. Тест Web ожидал запятую, тогда как список соединяет хосты точкой с запятой. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/6127b0434cf782905536d7458ad0b4def7912f37/docs/reports/2026-12-09T0349Z_p2-status-network-diagnostics.md)

Кандидат исправляет два тестовых ожидания. Повторите обе затронутые фазы.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-status-network-diagnostics-r2-2026-12-09-447fc74` |
| Кандидат | `447fc74c068b6f7ceb754a4b02629f3d542f1b98` |
| Родитель и предок бандла | `64f89bd0d9614cd0661e3bc21666a669a79c877c` |
| Ветка бандла | `refs/heads/test/p2-status-network-diagnostics-r2-20261209` |
| SHA-256 бандла | `d42efb7bc3989b29c97c7811d91e80fdd3ccda1458701b45c9891557efaccff5` |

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
parent=64f89bd0d9614cd0661e3bc21666a669a79c877c
candidate=447fc74c068b6f7ceb754a4b02629f3d542f1b98
ref=refs/heads/test/p2-status-network-diagnostics-r2-20261209
card=docs/handoff/P2-STATUS-NETWORK-DIAGNOSTICS-R2-THINKCENTRE-2026-12-09.md
artifact=docs/handoff/artifacts/xgw-p2-status-network-diagnostics-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-status-network-diagnostics-r2.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' d42efb7bc3989b29c97c7811d91e80fdd3ccda1458701b45c9891557efaccff5 \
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

## B. Повтор проверки Web и панели

Используйте Node.js 18 или новее. Выполните обе фазы и сохраните первую ошибку.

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
~~~

- `WEB`, ожидается 28/28. Проверьте разделитель `; ` между именами проверочных хостов, сохранение действительных строк в смешанном списке и обработку неверных типов полей в ответах прежнего API.
- `PANEL`, ожидается 100/100. Проверьте, что действительная строка хоста и текущий хост содержат маскированный URL `https://probe.example/…`. Проверьте подсчёт действительных DNS-записей и сохранность байтов снимка.

Опубликуйте один обезличенный отчёт `<UTC>_p2-status-network-diagnostics-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, число проверок по фазам, коды возврата, первую ошибку и версии среды. Коды входа, cookies и сырые сетевые журналы оставьте внутри гостя.
