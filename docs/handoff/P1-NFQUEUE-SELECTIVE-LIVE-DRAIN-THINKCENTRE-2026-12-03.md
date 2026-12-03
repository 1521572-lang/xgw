# ThinkCentre · рабочее опустошение NFQUEUE

Задание `P1-NFQUEUE-SELECTIVE-LIVE-DRAIN-THINKCENTRE-2026-12-03`. Штатная команда выключения активного `hostfakesplit_md5` принята за 70 мс, а слушатель снят между +1 072 и +1 122 мс при глубине 0. Для критерия опустошения нужен наблюдаемый переход от положительной глубины к нулю, пока тот же слушатель остаётся привязан к очереди. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/2083b27c64c8a5ec9f3d665428c456f0ddf0c771/docs/reports/2026-12-03T132236Z_p1-nfqueue-selective-active-off.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Рабочие фазы требуют согласия владельца на конкретное окно, один источник запросов, две HTTPS-пробы, короткую серию, чтение счётчиков и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-live-drain.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-live-drain.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-DRAIN-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-live-drain.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 0a5c30d8624a3d742323058edf232661090fbb0ef93aa43cd1e634daaf986aa5 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-live-drain-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = e2667f398cae927443843ac016e0d954cf4bca90
test "$(git -C "$D/git" rev-parse "$SHA^")" = 1816b7266b048c6b1b51580f881e743207c060bb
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
        -q -o addopts= -p no:cacheprovider tests/test_selective_tls_queue.py tests/test_selective_probe_watch.py \
        tests/test_desync_monitor_queue.py
)
~~~

При расхождении рабочей базы, непрошедших контрактах или недоступной сессии выполните доступную часть A и запишите блокер.

## B. Короткая серия на активном профиле

1. Сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) процедуру включения и возврата профиля через панель. Для `hostfakesplit_md5` и режима Selective используйте [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). До серии подтвердите свежий `active`, совпадение политики, профиль, очередь и допуск выбранного источника. При `fallback` или `pending` без возврата в `active` укажите `DRAIN=BLOCKED_ACTIVE`.
2. Задайте локально `XGW_SELECTED_QUEUE` очередью активного профиля. Используйте защищённую копию и функцию чтения `queue_read` из [ТЗ чтения NFQUEUE](https://github.com/1521572-lang/xgw/blob/2db68578096b4f0ffbb0c00f25c6a0dac97f448f/docs/handoff/P1-NFQUEUE-SELECTIVE-QUEUE-READER-THINKCENTRE-2026-12-03.md), подставив дерево и SHA текущего задания. Сначала подтвердите хотя бы одну читаемую строку слушателя. При недоступной точной команде чтения укажите `QUEUE_READER=BLOCKED_READ`. Корневой сборщик только читает таблицу ядра.
3. Следуйте [ТЗ короткого контроля пути](https://github.com/1521572-lang/xgw/blob/8c72ada839bf1982e8aff8b4566128a1395f2720/docs/handoff/P1-NFQUEUE-SELECTIVE-COUNTER-TIMING-THINKCENTRE-2026-12-03.md) для фоновых и итоговых снимков исходящего правила и ID ядра. Сохраните номер очереди, тождество слушателя и границы фонового и контрольного интервалов приватно. Используйте пять штатных HTTPS-запросов с подтверждённого источника: три страницы и два служебных адреса CDN, последовательно. Кампания ограничена одной серией. Дайте каждому запросу не более 5 секунд. Запишите число успешных ответов и ошибок. Выполняйте только запросы, на которые владелец дал разрешение.
4. Запустите чтение до серии, запишите начало и окончание запросов по часам шлюза. Продолжите чтение не менее 2 секунд после завершения запросов, пока профиль остаётся активным. Анализ не использует снимки после выключения. При смене режима, политики или очереди укажите `DRAIN=UNCOMPARABLE`. При неустановленном пути укажите `DRAIN=UNCONFIRMED_PATH`. Условие подтверждения пути — положительные дельты правила и ID в контроле при сопоставимом фоне и неизменном владельце и поколении.

~~~bash
queue_read 35 >"$D/drain-live.jsonl" 2>"$D/drain-live.log" &
reader=$!
sleep 2
date '+%s.%N' >"$D/drain-start"
series_complete=0
read -r -t 25 -p 'Начните согласованную серию. После последнего ответа нажмите Enter. ' &&
    series_complete=1
date '+%s.%N' >"$D/drain-requests-end"
sleep 2
date '+%s.%N' >"$D/drain-end"
wait "$reader" || echo DRAIN_COLLECTION=INCOMPLETE
if (( series_complete )); then
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P -m docs.helpers.selective_tls_queue \
        "$D/drain-live.jsonl" --start "$(cat "$D/drain-start")" \
        --end "$(cat "$D/drain-end")" --drain
else
    echo SERIES_COMPLETION=UNCONFIRMED
fi
~~~

`DRAIN=OBSERVED` требует положительной глубины и следующего нулевого снимка при одном слушателе, без сбросов между ними и с разрывом до 200 мс. Публикуйте число читаемых снимков, число сопоставимых пар, максимальную наблюдаемую глубину и число переходов. `max_drain_sample_gap_ms` — интервал между двумя чтениями. `NO_POSITIVE_DEPTH` означает нулевую глубину в доступных снимках. Пропущенные и неоднозначные участки не заполняйте нулями. `COMPARE` и `LATENCY` остаются `NOT_RUN`.

Верните исходные режим, профиль, домены и пробы. Проверьте панель, штатный контрольный HTTPS и поля служб. При расхождении укажите его фактическую причину, если она наблюдалась.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-live-drain.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `e2667f398cae927443843ac016e0d954cf4bca90`, родителя `1816b7266b048c6b1b51580f881e743207c060bb`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `LIVE_CONTROL`, `QUEUE_READER`, `PATH_B`, `DRAIN`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте покрытие, дельты правила и ядра, причины пропусков. Публикуйте обезличенные метрики. Журналы, адреса, номера процессов, ключи политик, параметры источника и сессия остаются на ThinkCentre.
