# ThinkCentre · P2 · чтение статуса и списка серверов CLI

Дневник FreePool принят на `d3f9c83e`. В VM прошли 42 проверки дневника, 115 проверок общего чтения и сверка обоих форматов CLI на базе с правами `0400`. В следующем кандидате `xgw status` и `xgw servers` не создают и не мигрируют базу. В разовом снимке ручной выбор и квоты согласованы. Watchdog по-прежнему переносит отложенный расход сканов. [Отчёт дневника FreePool](https://github.com/1521572-lang/xgw/blob/2288bebd4f73485a62fd25ad2205d0075c7cdaff/docs/reports/2026-12-08T0435Z_p2-pool-diary-readonly.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-cli-status-readonly-2026-12-08-84ad1245` |
| Кандидат | `84ad1245b3b596944bfd930325618173c1391d13` |
| Родитель и предок бандла | `f157822c86fdc6756ca0fdfbb356ec25f108ebeb` |
| Ветка бандла | `refs/heads/test/p2-cli-status-readonly-20261208` |
| SHA-256 бандла | `6756d025791cc72e5058bd91ebbb2fc660345b50fe24856ce44c7f2b32c74e16` |

## A. Закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64, обычного пользователя и абсолютный `TEST_PY` с pytest. Укажите полный `TASK_SHA` из ссылки на карточку. В разделах B и C используются синтетические настройки, базы и подменённый API ядра.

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
parent=f157822c86fdc6756ca0fdfbb356ec25f108ebeb
candidate=84ad1245b3b596944bfd930325618173c1391d13
ref=refs/heads/test/p2-cli-status-readonly-20261208
card=docs/handoff/P2-CLI-STATUS-READONLY-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-cli-status-readonly.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-cli-status.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 6756d025791cc72e5058bd91ebbb2fc660345b50fe24856ce44c7f2b32c74e16 \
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

## B. Статус CLI и watchdog

В той же оболочке прогоните фазы. После ошибки продолжайте остальные фазы и сохраните первый сбой.

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        timeout -k 5s "$limit" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --tb=short --basetemp "$work/$label" --junitxml "$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase STATUS 420s tests/test_cli_commands.py tests/test_runtime.py tests/test_store.py
phase WATCHDOG 480s tests/test_daemon.py tests/test_daemon_main.py tests/test_watchdog_progress_gate.py
phase PANEL 420s tests/test_panel.py tests/test_usage.py
~~~

- `STATUS`. Проверьте разовый и свежий статус без базы, старую базу без `purpose`, подстановку свежего ручного выбора в снимок демона и согласованность выбора с квотой при записи из другого соединения. Подтвердите 11 байт из подтверждённых записей, сохранение файла отложенного расхода после CLI и 18 байт после переноса watchdog.
- `WATCHDOG`. Повторите контракты наблюдения и публикации статуса. В отчёте укажите число пропусков и причину каждого пропуска.
- `PANEL`. Повторите прежние права и JSON/HTML-ответы панели на синтетическом состоянии. Проверьте чтение снимка трафика после отказа базы.

## C. Два запуска CLI из отдельного префикса

В той же оболочке запустите оба входа CLI. Пустая конфигурация Xray нужна только для разового снимка, она не применяется.

~~~bash
cli_status() (
    set -euo pipefail
    unset XGW_XRAY_BIN XGW_SINGBOX_BIN
    export XGW_ROOT="$work/cli-status"
    mkdir -p "$XGW_ROOT/etc/xgw/xray" "$XGW_ROOT/var/lib/xgw"
    touch "$XGW_ROOT/etc/xgw/config.toml"
    printf '{}\n' >"$XGW_ROOT/etc/xgw/xray/config.json"
    db="$XGW_ROOT/var/lib/xgw/state.db"
    for command in status servers; do
        "$TEST_PY" -P -B -m xgw "$command" --json >"$work/$command-empty.json"
        test ! -e "$db"
    done
    "$TEST_PY" -P -B - "$db" <<'PY_SEED'
import sqlite3
import sys
import time
from contextlib import closing

with closing(sqlite3.connect(sys.argv[1])) as db, db:
    db.execute("CREATE TABLE scan_bodies (ts REAL, origin TEXT, bytes INTEGER, "
               "source TEXT, quota_bytes INTEGER)")
    db.execute("INSERT INTO scan_bodies VALUES (?, 'cli', 220, NULL, NULL)", (time.time(),))
PY_SEED
    chmod 0400 "$db"
    sha256sum "$db" >"$work/db.sha256"
    for command in status servers; do
        "$TEST_PY" -P -B -m xgw "$command" --json >"$work/$command-legacy.json"
    done
    "$TEST_PY" -P -B - "$work" <<'PY_CHECK'
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
for command in ("status", "servers"):
    empty = json.loads((root / f"{command}-empty.json").read_text())
    legacy = json.loads((root / f"{command}-legacy.json").read_text())
    assert empty["daemon"] is False and empty["budget"]["scan_actual_24h"] is None
    scan = legacy["budget"]["scan_actual_24h"]
    assert scan["bytes"] == 220 and scan["by_purpose"] == {"scan": {"bytes": 220, "attempts": 1}}
PY_CHECK
    sha256sum --strict -c "$work/db.sha256"
    printf 'CLI_STATUS=PASS\n'
)
cli_status
~~~

Опубликуйте один обезличенный отчёт `<UTC>_p2-cli-status-readonly.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `STATUS`, `WATCHDOG`, `PANEL` и `CLI_STATUS`, версии среды, числа тестов и первую ошибку. Журналы и базы оставьте в закрытой VM. При недоступной фазе укажите причину и результаты доступных фаз.
