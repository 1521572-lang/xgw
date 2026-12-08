# ThinkCentre · P2 · выбор периода и повтор чтения трафика

На `778a93c3` в VM прошли 35 контрактов снимка, 80 проверок панели и проверка CLI. В следующем кандидате Web откладывает запрос до завершения предыдущего и применяет только ответ за выбранный период. Web и Qt показывают последнюю сводку этого периода при временной ошибке, повторяют чтение после 10 секунд и сохраняют обычный минутный интервал после успеха. [Отчёт снимка](https://github.com/1521572-lang/xgw/blob/b48eca15c3dc6d5bd92b309b8302843e08660a41/docs/reports/2026-12-08T0305Z_p2-traffic-read-snapshot.md) · [Прерывание запроса браузера](https://developer.mozilla.org/en-US/docs/Web/API/AbortController/abort) · [Монотонное время браузера](https://developer.mozilla.org/en-US/docs/Web/API/Performance/now)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-traffic-client-retry-2026-12-08-43f30a9c` |
| Кандидат | `43f30a9cea40658f3a22002848254d0288f613c4` |
| Родитель и предок бандла | `9c804011547bd27e4987b53b955a850bff3dc133` |
| Ветка бандла | `refs/heads/test/p2-traffic-client-retry-20261208` |
| SHA-256 бандла | `74067b4514eed9db87e70ca5fad469da6a16b4a96be94c63b5cc6605a863d7ae` |

## A. Закрепление

Используйте отдельную VM Ubuntu 24.04 amd64, обычного пользователя, Node.js 18+ и абсолютный `TEST_PY` с pytest, `PyQt6.QtWidgets` и `PyQt6.QtSvg`. Укажите полный `TASK_SHA` из ссылки на карточку. Для Qt используется `offscreen` и демонстрационная панель на loopback с тестовой сессией. Все данные, включая CLI, создаются в каталоге прогона.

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
parent=9c804011547bd27e4987b53b955a850bff3dc133
candidate=43f30a9cea40658f3a22002848254d0288f613c4
ref=refs/heads/test/p2-traffic-client-retry-20261208
card=docs/handoff/P2-TRAFFIC-CLIENT-RETRY-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-traffic-client-retry.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-traffic-retry.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 74067b4514eed9db87e70ca5fad469da6a16b4a96be94c63b5cc6605a863d7ae \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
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

## B. Web, Qt и HTTP

В той же оболочке прогоните три фазы. После ошибки продолжайте остальные фазы и сохраните первый сбой.

~~~bash
export PYTHONPATH="$PWD/src" QT_QPA_PLATFORM=offscreen
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    timeout -k 5s "$limit" "$@" >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
pytest_phase() {
    local label=$1 limit=$2
    shift 2
    phase "$label" "$limit" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml "$work/$label.xml" "$@"
}
if command -v node >/dev/null && [[ $(node -p "process.versions.node.split('.')[0]") -ge 18 ]]; then
    node --version
    phase WEB 60s node --test tests/test_traffic_web.cjs tests/test_zapret2_web_refresh.cjs
else
    printf 'WEB=NOT_RUN node_18_required\n'
fi
if "$TEST_PY" -B -c 'from PyQt6 import QtSvg, QtWidgets'; then
    pytest_phase QT 420s tests/test_gui_qt.py
else
    printf 'QT=NOT_RUN pyqt6_required\n'
fi
pytest_phase HTTP 420s tests/test_panel.py tests/test_panel_read_http.py tests/test_usage.py
~~~

- WEB. При выборе 1 → 7 → 30 одновременно идёт один GET, промежуточный период пропускается, прежний результат не попадает под новую кнопку. Таймаут выпускает следующий GET. Ошибка в HTTP 200 оставляет строки того же периода с отметкой, а успешный повтор снимает отметку. При 401 браузер перезагружается и хранит выбор периода.
- QT. Прогон должен включить оба теста трафика. Проверьте задержанный ответ, период 7 после ошибки, последние данные 9/3 КБ и переход к 12/3 КБ после перезапуска демонстрационной панели. Укажите число выполненных и пропущенных тестов.
- HTTP. Проверьте обычные права GET/HEAD, обработку ошибки SQLite и возврат нормального ответа. Используйте синтетическую базу и сессию из тестов.

## C. Сверка CLI

В той же оболочке сравните два состояния отчёта с ожидаемыми значениями в Web и Qt.

~~~bash
cli_traffic() (
    set -euo pipefail
    export XGW_ROOT="$work/traffic-cli"
    mkdir -p "$XGW_ROOT/etc/xgw"
    touch "$XGW_ROOT/etc/xgw/config.toml"
    seed() {
        "$TEST_PY" -P -B - "$@" <<'PY_STORE'
from contextlib import closing
import sys

from xgw.paths import Paths
from xgw.store import Store
from xgw.usage import WAN, today

up, down = map(int, sys.argv[1:])
with closing(Store(Paths.from_env().db_file)) as writer:
    writer.add_usage(today(), [(WAN, WAN, up, down, 0)])
PY_STORE
    }
    db="$XGW_ROOT/var/lib/xgw/state.db"
    seed 3000 9000
    "$TEST_PY" -P -B -m xgw traffic --days 7 >"$work/cli-initial.log"
    grep -Fq 'Всего через провайдера (WAN): ↓ 9 КБ, ↑ 3 КБ' "$work/cli-initial.log"
    cp -- "$db" "$work/state-saved.db"
    printf 'invalid sqlite data\n' >"$db"
    if "$TEST_PY" -P -B -m xgw traffic --days 7 >"$work/cli-error.log" 2>&1; then
        printf 'CLI_FAILURE_PATH=FAIL\n'
        exit 1
    fi
    grep -Fq 'учёт трафика не прочитан' "$work/cli-error.log"
    mv -- "$work/state-saved.db" "$db"
    seed 0 3000
    "$TEST_PY" -P -B -m xgw traffic --days 7 >"$work/cli-recovered.log"
    grep -Fq 'Всего через провайдера (WAN): ↓ 12 КБ, ↑ 3 КБ' "$work/cli-recovered.log"
    printf 'CLI=PASS\n'
)
cli_traffic
~~~

Опубликуйте один обезличенный отчёт `<UTC>_p2-traffic-client-retry.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `WEB`, `QT`, `HTTP` и `CLI`, версии среды, числа тестов и первую ошибку. Журналы и базы оставьте в закрытом каталоге VM. При недоступной фазе укажите причину и результаты доступных фаз.
