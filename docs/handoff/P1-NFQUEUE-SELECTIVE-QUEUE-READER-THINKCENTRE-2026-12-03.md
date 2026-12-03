# ThinkCentre · чтение очереди NFQUEUE во время пробы TLS

Задание `P1-NFQUEUE-SELECTIVE-QUEUE-READER-THINKCENTRE-2026-12-03`. В последнем окне `seqovl` повторил TLS-таймаут при приросте исходящего правила на 6 пакетов. Снимки не содержали строки ядра. Старая процедура возвращала одно значение при недоступном файле и при отсутствии строки. Контрольная проба `hostfakesplit_md5` длилась 326 мс при шаге чтения 1 с. Снимите быстрые показания и зафиксируйте доступность таблицы отдельно. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/cee61efe79a0b6b865a8020fc5c323700a63c242/docs/reports/2026-12-03T112500Z_p1-nfqueue-selective-tls-queue.md) [Схема таблицы ядра Linux 6.8](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/netfilter/nfnetlink_queue.c)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Для рабочих фаз нужно согласие владельца на конкретное окно, источник, обе HTTPS-пробы, оба профиля и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-queue-reader.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-queue-reader.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-QUEUE-READER-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-queue-reader.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 081612e881fbda8caafd820d2fb05dcebf95cdf8f5d8f010488818e3f1f0868b "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-queue-reader-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = ead748614523e38613a7015b647dd26fe639b879
test "$(git -C "$D/git" rev-parse "$SHA^")" = 1e1b371d82ac83e179246338c6a891c9cedd6472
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

Задайте локально `XGW_SELECTED_QUEUE` номером очереди из настроек Selective. Сначала проверьте возможность чтения и запишите только агрегаты. Если файл пока не создан, сохраните `missing_file` и повторите определение при подключении слушателя в согласованном окне. При отказе чтения в рабочей фазе требуется разрешение владельца на чтение из защищённой копии. При расхождении рабочей базы, непрошедших контрактах или недоступной сессии панели выполните доступную часть A и запишите блокер.

~~~bash
queue_read() {
    env PYTHONPATH="$TREE:$TREE/src" timeout -k 3s 66 /usr/bin/python3 -B -P \
        -m docs.helpers.selective_probe_watch --queue "$XGW_SELECTED_QUEUE" \
        --queue-only --seconds "$1"
}
queue_read 1 >"$D/initial-queue.jsonl"
~~~

Вне привилегированного режима `denied` означает, что снимки ничего не говорят о наличии слушателя. Только при подтверждённом разрешении владельца подготовьте доступную root защищённую копию для чтения. Префикс рабочего приложения и его службы читаются штатно. Файлы временной копии держите приватно.

~~~bash
TOOLS=$(sudo -n /usr/bin/mktemp -d /var/tmp/xgw-queue-reader.XXXXXXXX)
git -C "$D/git" archive "$SHA" src/xgw docs/helpers/selective_probe_watch.py |
    sudo -n /usr/bin/tar --no-same-owner -xf - -C "$TOOLS"
queue_read() {
    timeout -k 3s 66 sudo -n /usr/bin/python3 -I -B -c \
        'import sys; sys.path[:0] = [sys.argv[1], sys.argv[1] + "/src"]; del sys.argv[1]; from docs.helpers.selective_probe_watch import main; main()' \
        "$TOOLS" --queue "$XGW_SELECTED_QUEUE" --queue-only --seconds "$1"
}
queue_read 1 >"$D/approved-queue.jsonl"
~~~

При недоступности согласованного способа чтения оставьте `QUEUE_READER=BLOCKED_READ`. Сбор панели по-прежнему возможен в согласованном окне.

## B. Одно наблюдение на профиль

1. Используйте [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). Сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) только функцию `observe` и процедуру включения и возврата профиля. Оставьте `PYTHONPATH="$TREE:$TREE/src"` для экспорта. Запускайте сбор до включения профиля, а включение — в первые 20 секунд сбора. Для каждой метки зафиксируйте ключ политики штатной проверкой `observe`. При неудаче отметьте интервал `PROBE_INTERVAL_UNCONFIRMED`.
2. Выполните `trial A seqovl` и `trial B hostfakesplit_md5` после возврата предыдущего режима. После успешного B полезен один двухсекундный снимок при `active`, чтобы проверить чтение занятой очереди. Снимок после B относится к допуску чтения и учитывается отдельно.

~~~bash
trial() (
    local label=$1 profile=$2 reader observe_rc=0
    date '+%s.%N' >"$D/start-$label"
    queue_read 60 >"$D/queue-$label.jsonl" 2>"$D/queue-$label.log" &
    reader=$!
    observe "$label" "$profile" || observe_rc=$?
    date '+%s.%N' >"$D/end-$label"
    wait "$reader" || printf '%s: QUEUE_COLLECTION=INCOMPLETE\n' "$label"
    printf '%s: OBSERVE_RC=%s\n' "$label" "$observe_rc"
)
~~~

3. При успешном подтверждении попытки привяжите быстрые замеры к отметкам начала и длительности свежей пробы. Выведите `presence A` и `presence B`.

~~~bash
presence() {
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P - "$D" "$1" <<'PY'
import json
import sys
from pathlib import Path

from docs.helpers.selective_media_evidence import read_log
from docs.helpers.selective_tls_evidence import _attempt
from docs.helpers.selective_tls_queue import summarize_presence

root, label = Path(sys.argv[1]), sys.argv[2]
assert label in ("A", "B")
try:
    key = (root / f"key-{label}").read_text().strip()
    start = float((root / f"start-{label}").read_text())
    end = float((root / f"end-{label}").read_text())
    attempts = {
        (hit[0], hit[2]["elapsed_ms"])
        for row in read_log(root / f"probe-{label}.jsonl")
        if (hit := _attempt(row, key, start, end)) is not None
    }
    if len(attempts) != 1:
        raise ValueError("probe_interval_unconfirmed")
    stamp, elapsed = attempts.pop()
    if type(elapsed) is not int or elapsed <= 0 or stamp + elapsed / 1000 > end:
        raise ValueError("probe_interval_unconfirmed")
    result = summarize_presence(read_log(root / f"queue-{label}.jsonl"),
                                stamp, stamp + elapsed / 1000)
except (OSError, ValueError, RecursionError):
    result = {"result": "PROBE_INTERVAL_UNCONFIRMED"}
print(json.dumps(result, sort_keys=True))
PY
}
~~~

Запишите число прочитанных снимков, разбиение по состояниям, первый и последний замеры относительно пробы и число сопоставимых пар. При наличии дельт публикуйте их как сумму наблюдённых пар с одним и тем же port ID в каждой паре. `NO_LISTENER_SAMPLED` относится только к сделанным чтениям. `READ_INCOMPLETE` требует указать исходы чтения. Port ID ядра подтверждает наличие строки для очереди, а идентичность процесса проверяется отдельно. `COMPARE`, `DRAIN`, `LATENCY` — `NOT_RUN`.

4. Верните режим, профиль, домены и прежние пробы. Проверьте панель, штатный контрольный HTTPS и поля служб. Зафиксируйте `PROFILE_RESTORE` и `HOST_FIELDS`, объясните расхождения.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-queue-reader.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `ead748614523e38613a7015b647dd26fe639b879`, родителя `1e1b371d82ac83e179246338c6a891c9cedd6472`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `QUEUE_READER`, `LIVE_SEQOVL`, `LIVE_CONTROL`, `QUEUE_A`, `QUEUE_B`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте способ чтения, доступность контрольного снимка и причины пропусков. Публикуйте обезличенные метрики. Журналы, port ID, ключи политик, параметры источника и сессия остаются на ThinkCentre.
