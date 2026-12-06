# ThinkCentre · R-12 · расход сканов при занятой SQLite

Приёмка на Ubuntu 24.04 amd64. Сравните потерю записей, время вызова
и итог квоты на родителе и кандидате. Блокировки создаются в двух
временных базах с синтетическими замерами. Рабочий `state.db`, сеть
и службы остаются вне этого прогона. [Кандидат](https://github.com/1521572-lang/xgw/commit/7575f4259d4f722af06ba1ec64ec21830482f03f) · [Транзакции SQLite](https://www.sqlite.org/lang_transaction.html)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r12-scan-ledger-replay-2026-12-06-7575f425 |
| Кандидат | 7575f4259d4f722af06ba1ec64ec21830482f03f |
| Родитель для сравнения | ac05d9ef5f9ca4059700ea4ae80a53689b7b6098 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r12-scan-ledger-replay-20261206 |
| SHA-256 бандла | 57b36d1b3193dc23b76e89fae4782caf4ccaa1f1af2e01801740734ce686fc3a |

[Бандл](artifacts/xgw-r12-scan-ledger-replay.bundle)

## A. Закрепление

Укажите `TASK_SHA` из постоянной ссылки на карточку, если она есть.
Иначе команда выберет коммит публикации карточки из ветки отчётов.
`TEST_PY` — абсолютный путь к Python 3.12 с pytest и зависимостями XGW.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=ac05d9ef5f9ca4059700ea4ae80a53689b7b6098
candidate=7575f4259d4f722af06ba1ec64ec21830482f03f
ref=refs/heads/test/r12-scan-ledger-replay-20261206
card=docs/handoff/R12-SCAN-LEDGER-REPLAY-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-r12.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r12-scan-ledger-replay.bundle" >"$work/code.bundle"
printf '%s  %s\n' 57b36d1b3193dc23b76e89fae4782caf4ccaa1f1af2e01801740734ce686fc3a \
    "$work/code.bundle" | sha256sum --strict -c -
if ! git -C "$repo" cat-file -e "$base^{commit}"; then
    git -C "$repo" fetch --no-tags "$remote" "$base"
fi
git clone --quiet --shared --no-checkout "$repo" "$work/src"
git -C "$work/src" bundle verify "$work/code.bundle"
git -C "$work/src" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/src" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/src" rev-parse "$candidate^")" = "$parent"
git -C "$work/src" switch --detach "$candidate"
git clone --quiet --shared --no-checkout "$work/src" "$work/baseline"
git -C "$work/baseline" switch --detach "$parent"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Измерение потери и восстановление квоты

Проведите по шесть попыток по 4096 байт при блокировке записи. Половина
попыток помечена как сканы, половина как замеры скорости. Метаданные
источника доступны для чтения, множитель квоты 2. Сразу после снятия
блокировки смените метаданные узла. Это проверяет атрибуцию к исходному
снимку. После закрытия и повторного открытия XGW должна восстановить
24576 байт, 49152 байта исходной квоты и по три попытки каждого вида.
Повторное чтение должно вернуть те же суммы.

~~~bash
cat >"$work/compare.py" <<'PY'
import json
import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

from xgw.store import Store

path = Path(sys.argv[1])
pending = path.with_name(path.name + ".scan-pending")
with closing(Store(path)) as writer, closing(sqlite3.connect(path)) as blocker:
    writer.conn.execute(
        "INSERT INTO nodes (fingerprint, tag, name, source) VALUES ('n', 't', 'x2', 'original')"
    )
    writer.set_meta("quota", '{"original":{"total":100000}}')
    blocker.execute("BEGIN IMMEDIATE")

    def record(index):
        started = time.monotonic()
        purpose = "scan" if index % 2 == 0 else "speed"
        writer.record_scan_body("t", 4096, "daemon", r"x(\d+)", 100 + index, purpose)
        return time.monotonic() - started

    try:
        with ThreadPoolExecutor(3) as workers:
            latencies = list(workers.map(record, range(6)))
        queued = len(list(pending.glob("*.json")))
    finally:
        blocker.rollback()
    writer.conn.execute("UPDATE nodes SET name='x10', source='replacement'")
    writer.set_meta("quota", '{"replacement":{"total":100000}}')

with closing(Store(path)) as recovered:
    after = recovered.scan_bodies_24h(110)
    repeat = recovered.scan_bodies_24h(110)
    assert after == repeat
    print(json.dumps({"after": after, "lost": 6 - after["attempts"], "deferred": queued,
                      "record_seconds": latencies,
                      "quick_check": recovered.conn.execute("PRAGMA quick_check").fetchone()[0]}))
PY
for tree in baseline src; do
    printf '%s %s\n' "$tree" "$(git -C "$work/$tree" rev-parse HEAD)"
    PYTHONPATH="$work/$tree/src" "$TEST_PY" "$work/compare.py" "$work/$tree.db"
done
~~~

На родителе ожидается потеря шести записей. Укажите фактические числа и
границы времени по обоим деревьям. Время вызова зависит от машины и
накладных расходов записи на диск.

## C. Откат и повторное чтение

~~~bash
cd "$work/src"
PYTHONPATH="$work/src/src:$work/src" "$TEST_PY" -m pytest -q \
    tests/test_store.py tests/test_cost.py tests/test_scan_pacing.py tests/test_daemon.py
~~~

Подтвердите частный каталог и файлы, сохранение после повторного открытия
базы, режим только для чтения, отказ при COMMIT, повтор после сбоя удаления
файла и полный откат пакета при ошибке вставки. При исключительной
блокировке метаданные источника могут быть недоступны. В этом случае
сохраняются известные байты, квота остаётся без атрибуции. Проверьте прежний
формат суточной сводки и чтение записей до доработки.

## Отчёт

Опубликуйте `docs/reports/<UTC>_r12-scan-ledger-replay.md` в
`docs/thinkcentre-updates`. Запишите SHA карточки, ветки отчётов,
кандидата и родителя, SHA-256 бандла, исходы `PIN`, `BASELINE`,
`RECOVERY`, `QUOTA`, `REPLAY_ONCE`, `EXCLUSIVE_LOCK` и `CONTRACTS`.
Укажите число попыток, байты, квоту, время записи и `quick_check`
для обоих деревьев. При ошибке приведите первую причину и границу прогона.
