# ThinkCentre · P2 · чтение отчёта о трафике

Проверьте общий путь чтения для `GET /api/traffic` и `xgw traffic`. Кандидат открывает SQLite в режиме чтения и получает расход, подписи устройств и квоты из одной транзакции. База до миграции и первое чтение с пустым состоянием должны давать прежнюю сводку. [Режимы доступа SQLite](https://www.sqlite.org/uri.html) · [Снимок в транзакции чтения](https://www.sqlite.org/lang_transaction.html)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-traffic-read-snapshot-2026-12-08-778a93c3` |
| Кандидат | `778a93c3083d0252981f72a33d2dfe085d713cb9` |
| Родитель и предок бандла | `f739b82b1a75647d4e05d790f0ef55033ff9a971` |
| Ветка бандла | `refs/heads/test/p2-traffic-read-snapshot-20261208` |
| SHA-256 бандла | `f0b5d71c9a89cd15f4381510906be4eb53553fb6eeafd7f70a29d8cdd7432c1f` |

## A. Закрепление и контракты

Выполните блоки в отдельной VM Ubuntu 24.04 amd64 от обычного пользователя. Укажите полный `TASK_SHA` из ссылки на карточку и абсолютный `TEST_PY` с pytest и зависимостями XGW. HTTP-тесты слушают loopback и используют синтетическую базу и тестовую сессию.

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
parent=f739b82b1a75647d4e05d790f0ef55033ff9a971
candidate=778a93c3083d0252981f72a33d2dfe085d713cb9
card=docs/handoff/P2-TRAFFIC-READ-SNAPSHOT-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-traffic-read-snapshot.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-traffic.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' f0b5d71c9a89cd15f4381510906be4eb53553fb6eeafd7f70a29d8cdd7432c1f \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/p2-traffic-read-snapshot-20261208
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'



phase() {
    local label=$1 budget=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        PYTHONPATH="$PWD/src" timeout -k 5s "$budget" "$TEST_PY" -B -m pytest -o addopts= \
        -p no:cacheprovider -q -rs --tb=short --basetemp "$work/$label" \
        --junitxml "$work/$label.xml" "$@" >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase SNAPSHOT 180s tests/test_usage.py tests/test_store.py
phase PANEL 420s tests/test_panel.py tests/test_panel_read_http.py
~~~

В `SNAPSHOT` проверьте пустой префикс, пустую старую базу, существующий старый расход, согласованность квоты при записи из другого соединения и получение нового снимка следующим запросом. В `PANEL` проверьте действующие права сессии, `GET` и `HEAD`, исход при повреждённой базе и ответ после её восстановления.

## B. Чтение CLI из отдельного префикса

Выполните в той же оболочке. Первый запуск должен вывести пустую сводку и оставить каталог без `state.db`. Затем создайте тестовый дневной расход штатным записывающим интерфейсом `Store` и сравните байты файла до и после двух запросов CLI.

~~~bash
traffic_root="$work/traffic-cli"
mkdir -p "$traffic_root/etc/xgw"
touch "$traffic_root/etc/xgw/config.toml"
export XGW_ROOT="$traffic_root" PYTHONPATH="$PWD/src"
"$TEST_PY" -P -B -m xgw traffic --days 1 >"$work/cli-empty.log"
test ! -e "$traffic_root/var/lib/xgw/state.db"
"$TEST_PY" -P -B - <<'PY_FIXTURE'
from contextlib import closing
from xgw.paths import Paths
from xgw.store import Store
from xgw.usage import WAN, today

with closing(Store(Paths.from_env().db_file)) as writer:
    writer.add_usage(today(), [(WAN, WAN, 3000, 9000, 0)])
PY_FIXTURE
sha256sum "$traffic_root/var/lib/xgw/state.db" >"$work/before.sha256"
"$TEST_PY" -P -B -m xgw traffic --days 7 >"$work/cli-retry-1.log"
"$TEST_PY" -P -B -m xgw traffic --days 7 >"$work/cli-retry-2.log"
cmp "$work/cli-retry-1.log" "$work/cli-retry-2.log"
grep -Fq 'Всего через провайдера (WAN): ↓ 9 КБ, ↑ 3 КБ' "$work/cli-retry-1.log"
sha256sum --strict -c "$work/before.sha256"
printf 'CLI_TRAFFIC=PASS\n'
~~~

Опубликуйте один обезличенный `<UTC>_p2-traffic-read-snapshot.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `SNAPSHOT`, `PANEL`, `CLI_TRAFFIC`, число тестов, причины пропусков и первую ошибку. Журналы, JUnit, файлы и хеши базы сохраните в закрытом каталоге VM. Для фазы CLI используйте только синтетический префикс из карточки.
