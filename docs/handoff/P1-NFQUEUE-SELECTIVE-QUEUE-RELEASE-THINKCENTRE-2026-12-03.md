# ThinkCentre · освобождение слушателя NFQUEUE

Задание `P1-NFQUEUE-SELECTIVE-QUEUE-RELEASE-THINKCENTRE-2026-12-03`. Защищённое чтение с шагом 50 мс подтвердило присутствие слушателя и прирост ID у обоих профилей: +9 у `seqovl` при TLS-таймауте, +52 у `hostfakesplit_md5` при успешной странице. Сбросы ядра и сокета в обеих попытках равны нулю. Первое 60-секундное окно A завершилось до пробы. Проверьте переход от наблюдаемого слушателя к отсутствию строки после `fallback` и штатного выключения. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/baf58490101a0d16e9c39cbbbf5950bffcbc1dc5/docs/reports/2026-12-03T120500Z_p1-nfqueue-selective-queue-reader.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Для рабочих фаз нужно согласие владельца на конкретное окно, источник, обе HTTPS-пробы, оба профиля, чтение таблицы ядра и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-queue-release.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-queue-release.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-QUEUE-RELEASE-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-queue-release.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' b92b146260c899890a4c1c15b415a304b0db29b2550a08a6b35cace5aab46aca "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-queue-release-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = bccf18b52fc8fb9030985a3158a1300b13017084
test "$(git -C "$D/git" rev-parse "$SHA^")" = ead748614523e38613a7015b647dd26fe639b879
git -C "$D/git" diff --exit-code eff172623763099b25565eb1affedb802134ffea "$SHA" \
    -- src packaging third_party vpn_ui config.example.toml
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"

live_base=PASS
for file in zapret2.py watch/zapret2_control.py desync/client.py watch/checks.py net/nft.py; do
    if ! cmp -s -- "$TREE/src/xgw/$file" "/opt/xgw/lib/xgw/$file"; then
        printf 'LIVE_BASE_MISMATCH=%s\n' "$file"
        live_base=UNVERIFIED
    fi
done
printf 'LIVE_BASE=%s\n' "$live_base"
(
    cd "$TREE"
    env PYTHONPATH=src:tests:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 90 "${XGW_TEST_PYTHON:-/usr/bin/python3}" -B -P -m pytest \
        -q -o addopts= -p no:cacheprovider tests/test_selective_tls_queue.py \
        tests/test_selective_probe_watch.py tests/test_selective_tls_evidence.py
)
~~~

Задайте локально `XGW_SELECTED_QUEUE` номером очереди Selective. При согласии владельца используйте процедуру защищённой копии и функцию `queue_read` из [ТЗ чтения NFQUEUE](https://github.com/1521572-lang/xgw/blob/2db68578096b4f0ffbb0c00f25c6a0dac97f448f/docs/handoff/P1-NFQUEUE-SELECTIVE-QUEUE-READER-THINKCENTRE-2026-12-03.md). Время внешнего `timeout` увеличьте с 66 до 126 секунд для обоих вариантов чтения. Корень временной копии и `SHA` берутся из текущего задания. Проверьте доступность таблицы секундным чтением в исходном режиме. При `denied` без доступа к согласованному чтению укажите `QUEUE_READER=BLOCKED_READ`. Сбор панели по-прежнему возможен в согласованном окне. При расхождении рабочей базы, непрошедших контрактах или недоступной сессии выполните доступную часть A и запишите блокер.

## B. Освобождение после fallback и выключения

1. Используйте [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). Сначала сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) функцию `observe` и процедуру включения и возврата профиля. Увеличьте длительность монитора с 90 до 110 секунд и ожидание подтверждения с 70 до 100 секунд. Оставьте `PYTHONPATH="$TREE:$TREE/src"` для экспорта. Запустите сбор за несколько секунд до включения профиля, включите его в первые 20 секунд.
2. Выполните `trial A seqovl` и `trial B hostfakesplit_md5`. Перед включением B дождитесь штатного возврата A. Для A нужен свежий подтверждённый ключ и одна попытка. Для B после успеха оставьте профиль активным до отдельного штатного выключения.

~~~bash
trial() (
    local label=$1 profile=$2 reader observe_rc=0
    date '+%s.%N' >"$D/start-$label"
    queue_read 120 >"$D/queue-$label.jsonl" 2>"$D/queue-$label.log" &
    reader=$!
    observe "$label" "$profile" || observe_rc=$?
    date '+%s.%N' >"$D/end-$label"
    wait "$reader" || printf '%s: QUEUE_COLLECTION=INCOMPLETE\n' "$label"
    printf '%s: OBSERVE_RC=%s\n' "$label" "$observe_rc"
)
~~~

3. Для A зафиксируйте переход по времени завершения свежей пробы. `end` журнала ниже берётся по последнему пригодному снимку. При слишком коротком сборе укажите `NOT_OBSERVED`, без повторной пробы в том же окне.

~~~bash
env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P - "$D" <<'PY'
import json
import sys
from pathlib import Path

from docs.helpers.selective_media_evidence import read_log
from docs.helpers.selective_tls_evidence import _attempt
from docs.helpers.selective_tls_queue import summarize_release

root = Path(sys.argv[1])
try:
    key = (root / "key-A").read_text().strip()
    start = float((root / "start-A").read_text())
    end = float((root / "end-A").read_text())
    attempts = {
        (hit[0], hit[2]["elapsed_ms"], hit[2]["phase"], hit[2]["kind"])
        for row in read_log(root / "probe-A.jsonl")
        if (hit := _attempt(row, key, start, end)) is not None
    }
    if len(attempts) != 1:
        raise ValueError("probe_interval_unconfirmed")
    stamp, elapsed, phase, kind = attempts.pop()
    if type(elapsed) is not int or elapsed <= 0 or (phase, kind) != ("tls", "timeout"):
        raise ValueError("tls_timeout_unconfirmed")
    anchor = stamp + elapsed / 1000
    if anchor > end:
        raise ValueError("probe_end_outside_monitor")
    rows = read_log(root / "queue-A.jsonl")
    limit = min(rows[-1]["queue_end_unix"], anchor + 20) if rows else anchor
    result = summarize_release(rows, anchor - 0.5, limit, anchor) if limit > anchor else {
        "release": "NOT_OBSERVED",
    }
except (OSError, ValueError, RecursionError, KeyError, TypeError):
    result = {"release": "PROBE_INTERVAL_UNCONFIRMED"}
print(json.dumps(result, sort_keys=True))
PY
~~~

4. Для B выполните штатное выключение через панель после успешной проверки `active`. Начните чтение за несколько секунд до нажатия. Запишите маркер непосредственно перед командой владельца на выключение. Когда префикс включения требует передачу управления, зафиксируйте время фактической команды. Сохраните свежесть политики и `off` после возврата.

~~~bash
queue_read 20 >"$D/queue-off.jsonl" 2>"$D/queue-off.log" &
off_reader=$!
sleep 2
anchor=$(date '+%s.%N')
printf 'Подтверждённое штатное выключение B сразу после маркера.\n'
wait "$off_reader" || echo OFF_COLLECTION=INCOMPLETE
read -r lower upper < <(awk -v t="$anchor" 'BEGIN {printf "%.6f %.6f\n", t-0.5, t+17}')
env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P -m docs.helpers.selective_tls_queue \
    "$D/queue-off.jsonl" --start "$lower" --end "$upper" --anchor "$anchor" --release
~~~

Отнесите результат B к маркеру команды, а результат A к завершению пробы. Публикуйте последнюю отметку присутствия, первую отметку отсутствия и повторное чтение. Отметьте причину `NOT_OBSERVED` или `UNCOMPARABLE`. Снятие слушателя измеряется отдельно от опустошения очереди при положительной глубине. `COMPARE`, `DRAIN`, `LATENCY` — `NOT_RUN`. Верните исходные режим, профиль, домены и пробы. Проверьте панель, штатный контрольный HTTPS и поля служб.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-queue-release.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `bccf18b52fc8fb9030985a3158a1300b13017084`, родителя `ead748614523e38613a7015b647dd26fe639b879`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `QUEUE_READER`, `LIVE_SEQOVL`, `LIVE_CONTROL`, `RELEASE_A`, `RELEASE_B`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте продолжительность сбора, причины пропусков и изменения полей служб. Публикуйте обезличенные метрики. Журналы, port ID, ключи политик, параметры источника и сессия остаются на ThinkCentre.
