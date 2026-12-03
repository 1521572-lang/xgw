# ThinkCentre · счётчики NFQUEUE во время пробы TLS

Задание `P1-NFQUEUE-SELECTIVE-TLS-QUEUE-THINKCENTRE-2026-12-03`. У `seqovl` рабочая HTTPS-проба страницы достигла рукопожатия TLS после CONNECT. За 10 001 мс локальный туннель отправил 517 байт и получил 0. `hostfakesplit_md5` дал HTTP 200 для страницы и HTTP 204 для служебной пробы CDN. Сверьте, был ли виден прирост счётчиков исходящего правила и ядра в интервале этой пробы. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/32c6b5596f8614b245884a9ad646d75677da5382/docs/reports/2026-12-03T105300Z_p1-nfqueue-selective-live-tls.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Для рабочих фаз требуется согласованное владельцем окно на оба профиля, точные пробы, контролируемый источник и возврат настроек. При отсутствии окна выполните доступное закрепление и контракты, укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и локальные контракты

[Бандл](./artifacts/xgw-p1-nfqueue-selective-tls-queue.bundle) закреплён в коммите ТЗ. Выполните в полном клоне с `origin`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-tls-queue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-TLS-QUEUE-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-tls-queue.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 6ffc1173093fa4447621e5fbff4a6df298c3a7ac57c7b47855d54b306e9fe8f4 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-tls-queue-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 1e1b371d82ac83e179246338c6a891c9cedd6472
test "$(git -C "$D/git" rev-parse "$SHA^")" = 4c1e3f6f7346ebc71e2c6926d27f0904531aa707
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

При ошибке закрепления остальные фазы `NOT_RUN`. При расхождении рабочей базы, недоступном pytest или сессии панели выполните остальные доступные проверки A и укажите блокер.

## B. Наблюдение в рабочем окне

1. Используйте ту же страницу [YouTube Terms](https://www.youtube.com/t/terms) и служебную пробу CDN [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). Сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) только функцию `observe` и процедуру включения и возврата профиля. Оставьте `PYTHONPATH="$TREE:$TREE/src"` для экспорта. Нужна одна попытка на профиль. До включения каждого профиля начните сбор счётчиков той же очереди, чей номер указан в действующей конфигурации Selective. Задайте его локально в `XGW_SELECTED_QUEUE`. Проверяйте, что это исходящее правило Selected `inet xgw_guard zapret2_queue`, до запуска контрольной серии.
2. Начните ограниченный сбор счётчиков в той же оболочке от обычного пользователя. Если прямое чтение nft недоступно, владелец подтверждает возможность двух точных операций чтения из обёртки. При недоступной операции сохраните результат панели и отметьте `QUEUE=BLOCKED_READ`.

~~~bash
queue_watch() {
    env PYTHONPATH="$TREE:$TREE/src" timeout -k 3s 108 /usr/bin/python3 -B -P \
        - "$XGW_SELECTED_QUEUE" <<'PY'
import sys

from docs.helpers import selective_probe_watch
from xgw import zapret2
from xgw.net import cmd

allowed = {
    ("nft", "-j", "list", "chain", "inet", "xgw_guard", "zapret2_queue"),
    ("nft", "-j", "list", "set", "inet", "xgw_guard", zapret2.LIVE),
}
original_run = cmd.run

def read_allowed(argv, **kwargs):
    if tuple(argv) not in allowed:
        return original_run(argv, **kwargs)
    nft = ("/usr/sbin/nft", *argv[1:])
    try:
        return original_run(nft, **kwargs)
    except cmd.CommandError:
        return original_run(("/usr/bin/sudo", "-n", *nft), **kwargs)

cmd.run = read_allowed
sys.argv = [sys.argv[0], "--queue", sys.argv[1], "--seconds", "100"]
selective_probe_watch.main()
PY
}

run_trial() (
    local label=$1 profile=$2 watcher evidence_rc=0
    date '+%s.%N' >"$D/start-$label"
    queue_watch >"$D/queue-$label.jsonl" 2>"$D/queue-$label.log" &
    watcher=$!
    observe "$label" "$profile" || evidence_rc=$?
    date '+%s.%N' >"$D/end-$label"
    wait "$watcher" || printf '%s: QUEUE_COLLECTION=INCOMPLETE\n' "$label"
    printf '%s: OBSERVE_RC=%s\n' "$label" "$evidence_rc"
)
~~~

Вызовите `run_trial A seqovl`. После фиксации исхода и погашения прежнего запуска вызовите `run_trial B hostfakesplit_md5`. При истечении окна прервите сбор и восстановите исходные настройки. В окне контролируйте фон без дополнительных запросов к пробным адресам.

3. После сбора привяжите локальный журнал счётчиков к времени именно той свежей пробы страницы, которую подтвердило предыдущее ТЗ. Отдельная команда использует ключи и отметки из приватных файлов. Сначала убедитесь, что для метки `observe` подтвердил ровно одну попытку. Допустимые метки `A` и `B`.

~~~bash
queue_result() {
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P - "$D" "$1" <<'PY'
import json
import sys
from pathlib import Path

from docs.helpers.selective_media_evidence import read_log
from docs.helpers.selective_tls_evidence import _attempt
from docs.helpers.selective_tls_queue import summarize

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
    result = summarize(read_log(root / f"queue-{label}.jsonl"), stamp, stamp + elapsed / 1000)
except (OSError, ValueError, RecursionError):
    result = {"result": "PROBE_INTERVAL_UNCONFIRMED"}
print(json.dumps(result, sort_keys=True))
PY
}
queue_result A
queue_result B
~~~

`OBSERVED` фиксирует дельты только на показанных интервалах с тем же правилом и владельцем. Публикуйте число интервалов, их суммарное время, первый и последний замеры относительно старта, дельты счётчика правила, ID, сбросов ядра и сокета. При пропусках, смене владельца или короткой пробе учитывайте `UNCOMPARABLE` и `NOT_OBSERVED` без подстановки нулей. Прирост показывает активность очереди в наблюдаемой части окна. Счётчики относятся ко всей очереди, поэтому причинность и принадлежность каждого пакета отдельной пробе остаются открытыми. Сравнение профилей под нагрузкой, `COMPARE`, `DRAIN`, `LATENCY` — `NOT_RUN`.

4. Верните режим, профиль, домены и прежние пробы. Проверьте панель, штатный контрольный HTTPS и поля служб. Опубликуйте `PROFILE_RESTORE` и `HOST_FIELDS`, объясните расхождения.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-tls-queue.md` в `docs/thinkcentre-updates`. Запишите ID задания, SHA ТЗ, кандидата `1e1b371d82ac83e179246338c6a891c9cedd6472`, родителя `4c1e3f6f7346ebc71e2c6926d27f0904531aa707`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `LIVE_SEQOVL`, `LIVE_CONTROL`, `QUEUE_A`, `QUEUE_B`, `PROFILE_RESTORE`, `HOST_FIELDS` и причины пропусков. Публикуйте обезличенные метрики. Журналы, ключи политик, параметры источника, настройки и сессия остаются на ThinkCentre.
