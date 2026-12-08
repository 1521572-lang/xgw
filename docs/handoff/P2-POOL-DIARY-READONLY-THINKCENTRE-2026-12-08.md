# ThinkCentre · P2 · чтение дневника FreePool

Список FreePool принят на `e470fb5d`. В VM прошли 18 проверок Web, 27 Qt и 94 HTTP. Следующий кандидат касается текстового `xgw pool stats`. Он читает счётчики и расход из одной транзакции SQLite, без создания и обновления базы при чтении. До первой записи текстовая форма даёт пустые строки за выбранный период, а JSON по-прежнему требует существующую базу. [Отчёт списка FreePool](https://github.com/1521572-lang/xgw/blob/d805d1e1109af5f6775570602d0b7dcdb10e6cff/docs/reports/2026-12-08T0410Z_p2-pool-list-selection.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-pool-diary-readonly-2026-12-08-d3f9c83e` |
| Кандидат | `d3f9c83ee258b614f8d650b3ab74b415929eaf2e` |
| Родитель и предок бандла | `a91afb9e1545e58e960d2fb674c9946f591955dc` |
| Ветка бандла | `refs/heads/test/p2-pool-diary-readonly-20261208` |
| SHA-256 бандла | `14a6325ad6cc3b63efa7cccd05a4816a2d458c348b9bdc34135720d74f282b72` |

## A. Закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и абсолютный `TEST_PY` с pytest. Укажите полный `TASK_SHA` из ссылки на карточку. SQLite, HTTP-панель и команды в разделах B и C используют только временные каталоги и синтетические данные.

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
parent=a91afb9e1545e58e960d2fb674c9946f591955dc
candidate=d3f9c83ee258b614f8d650b3ab74b415929eaf2e
ref=refs/heads/test/p2-pool-diary-readonly-20261208
card=docs/handoff/P2-POOL-DIARY-READONLY-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-pool-diary-readonly.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-pool-diary.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 14a6325ad6cc3b63efa7cccd05a4816a2d458c348b9bdc34135720d74f282b72 \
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

## B. Дневник и общий контракт SQLite

В той же оболочке прогоните обе фазы. После ошибки продолжайте остальные фазы и сохраните первый сбой.

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    timeout -k 5s "$limit" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml "$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase DIARY 240s tests/test_freepool_stats.py tests/test_freepool_diary_collect.py \
    tests/test_freepool_diary_window.py
phase SHARED 420s tests/test_store.py tests/test_usage.py tests/test_panel.py tests/test_panel_read_http.py
~~~

- `DIARY`. Проверьте текстовое чтение пустой и старой базы, отказ при потере обязательной таблицы в текущей схеме, неизменность файла и согласованность счётчиков и трафика при записи из другого соединения. JSON сохраняет прежнюю схему, серии `--readiness` и работу сборщика дневника.
- `SHARED`. Повторите чтение SQLite через `/api/traffic` и общий отчёт расхода. Проверьте обработку ошибок, сохранение контракта GET/HEAD и чтение после восстановления. Используйте временные базы из тестов.

## C. Два формата CLI

В том же каталоге проверьте порог первой записи, затем откройте одну базу обоими форматами. Файл базы доступен обычному пользователю для чтения.

~~~bash
cli_diary() (
    set -euo pipefail
    export XGW_ROOT="$work/diary-cli"
    mkdir -p "$XGW_ROOT/etc/xgw"
    touch "$XGW_ROOT/etc/xgw/config.toml"
    db="$XGW_ROOT/var/lib/xgw/state.db"
    "$TEST_PY" -P -B -m xgw pool stats --days 1 >"$work/cli-empty.log"
    grep -Fq 'через пул никто не шёл' "$work/cli-empty.log"
    test ! -e "$db"
    rc=0
    "$TEST_PY" -P -B -m xgw pool stats --days 1 --json >"$work/cli-missing.log" 2>&1 || rc=$?
    test "$rc" -eq 1
    grep -Fq 'дневник пула не прочитан' "$work/cli-missing.log"
    test ! -e "$db"
    "$TEST_PY" -P -B - <<'PY_DIARY'
import json
import time
from contextlib import closing

from xgw.freepool import stats
from xgw.paths import Paths
from xgw.store import Store

day = stats.day_of(time.time())
with closing(Store(Paths.from_env().db_file)) as writer:
    writer.set_meta(stats.STATS_META, json.dumps({day: {"active_s": 30}}))
    writer.add_usage(day, [("pool", "pool", 3000, 9000, 0), ("sub", "example", 2000, 4000, 0)])
PY_DIARY
    chmod 0400 "$db"
    sha256sum "$db" >"$work/db.sha256"
    "$TEST_PY" -P -B -m xgw pool stats --days 1 >"$work/cli-text.log"
    "$TEST_PY" -P -B -m xgw pool stats --days 1 --json >"$work/cli-diary.json"
    grep -Fq 'трафик через пул ↓ 9 КБ ↑ 3 КБ, через подписку ↓ 4 КБ ↑ 2 КБ' "$work/cli-text.log"
    "$TEST_PY" -P -B - "$work/cli-diary.json" <<'PY_CHECK'
import json
import sys
from pathlib import Path

report = json.loads(Path(sys.argv[1]).read_text())
assert report["schema"] == 1
row, = report["days"]
assert {key: row[key] for key in ("active_s", "pool_up", "pool_down", "sub_up", "sub_down")} == {
    "active_s": 30, "pool_up": 3000, "pool_down": 9000, "sub_up": 2000, "sub_down": 4000,
}
PY_CHECK
    sha256sum --strict -c "$work/db.sha256"
    printf 'CLI_DIARY=PASS\n'
)
cli_diary
~~~

Опубликуйте один обезличенный отчёт `<UTC>_p2-pool-diary-readonly.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `DIARY`, `SHARED` и `CLI_DIARY`, версии Python и SQLite, число тестов и первую ошибку. Журналы и базы оставьте в закрытой VM. При недоступной фазе укажите причину и результаты доступных фаз.
