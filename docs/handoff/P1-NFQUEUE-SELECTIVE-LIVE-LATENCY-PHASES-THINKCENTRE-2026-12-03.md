# ThinkCentre · фазы задержки HTTPS в Selective и контроле

Задание `P1-NFQUEUE-SELECTIVE-LIVE-LATENCY-PHASES-THINKCENTRE-2026-12-03`. ThinkCentre привязал таймаут TLS CDN к интервалу +63,000…+66,037 с. Три чтения во время запроса и чтения по краям показали того же слушателя. В двух контрольных половинах медиана страницы выросла с 499 до 896 мс. Повтор измеряет, на каких фазах HTTPS возникло расхождение контрольных времён. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/eecf828c7a357a7cbf0349105f21a65275351c9a/docs/reports/2026-12-03T184807Z_p1-nfqueue-selective-live-latency-timeline.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Рабочие фазы требуют согласия владельца на конкретное окно, один источник запросов, две HTTPS-пробы, до 80 запросов в трёх сериях 20 + 40 + 20, чтение счётчиков (в B ежесекундно, при необходимости через согласованный sudo) и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-live-latency-phases.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-live-latency.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-LATENCY-PHASES-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-live-latency-phases.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 06e6596f84b7d95ca591e23546252b2b76fda7d153f68091e67f92d545d4fed3 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-live-latency-phases-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 568d56a41b0b064f77cae6c220d92dd7f68ffb41
test "$(git -C "$D/git" rev-parse "$SHA^")" = 7c35901eff608be488d54c76aa5fe9d04e6de8dd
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
        -q -o addopts= -p no:cacheprovider tests/test_selective_https_latency.py tests/test_selective_tls_queue.py \
        tests/test_selective_probe_watch.py tests/test_desync_monitor_queue.py
)
~~~

При расхождении рабочей базы, непрошедших контрактах или недоступной сессии выполните доступную часть A и запишите блокер.

## B. Selective между двумя сериями off

1. Сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) процедуру включения и возврата профиля через панель. Назначения — [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). С утверждённого источника один раз выберите по одному текущему разрешённому IPv4 для каждого имени. Храните адреса приватно и используйте одну пару во всех сериях. Во всех сериях сохраните тот же источник, клиент `curl`, разрешение имён, параметры TLS, настройки профиля и контроля. При отсутствии Linux-клиента с `curl` на согласованном источнике укажите `LATENCY=BLOCKED_SOURCE`.
2. Снимите показания правила и ID ядра непосредственно до и после каждой серии по [ТЗ сверки времени счётчиков](https://github.com/1521572-lang/xgw/blob/8c72ada839bf1982e8aff8b4566128a1395f2720/docs/handoff/P1-NFQUEUE-SELECTIVE-COUNTER-TIMING-THINKCENTRE-2026-12-03.md). A1 выполняется в свежем `off`, B после допуска `active` и совпадения политики для `hostfakesplit_md5`, A2 после возврата исходных настроек и проверки снятия защиты. Для `PATH_A` подтвердите отсутствие выбранного пути через очередь в A1 и A2. Для `PATH_B` подтвердите положительные дельты правила и ID ядра при сопоставимом фоне и том же владельце и поколении. При отсутствии подтверждения B сохраните доступные времена и укажите `LATENCY=UNCONFIRMED_PATH`. Фиксируйте отдельно пропущенные фазы.
3. Запускайте команды по одной, в соответствующих состояниях. В каждой половине A чередуются 10 запросов страницы и 10 CDN, в B по 20. Интервал запуска 7 с, `curl` ограничен 5 с, процесс 6 с. При отставании запуска свыше 500 мс помощник сохраняет накопленные результаты и прекращает серию. Остальные ошибки записываются с кодом и не прерывают сбор. `CLIENT_TREE`, `OUT`, `PAGE_PEER` и `CDN_PEER` указывают на приватное дерево, каталог и утверждённые IPv4, как в фазе B.1.

### Проверка перед запуском A2

Сразу перед A2 дождитесь свежего ответа панели с `mode=off`, `state=off` и `policy_matched=true`. Прочитайте таблицу `nft -j list table inet xgw_guard` и убедитесь, что в успешном ответе отсутствует цепочка `zapret2_queue`. Снимок `queue_read` для номера очереди из серии B должен содержать `queue_read_state=no_listener`. Зафиксируйте момент последнего снимка и начала A2. При `pending` или оставшейся цепочке дождитесь завершения возврата в пределах окна. Если завершение или читаемость нельзя подтвердить, отметьте `A2=NOT_RUN` и `PATH_A=UNCONFIRMED_PATH`, сохраните результаты A1 и B и закончите восстановление. Проверьте отсутствие цепочки и слушателя также сразу после A2.

### Чтение ядра во время серии B

Согласованный источник для этой серии — сам ThinkCentre. Установите `XGW_SELECTED_QUEUE` по свежим данным панели. Если таблица ядра читается без повышения прав, примените первую функцию. Иначе возьмите команду подготовки закрытой копии и её очистку из [ТЗ чтения NFQUEUE](https://github.com/1521572-lang/xgw/blob/2db68578096b4f0ffbb0c00f25c6a0dac97f448f/docs/handoff/P1-NFQUEUE-SELECTIVE-QUEUE-READER-THINKCENTRE-2026-12-03.md) и примените вторую функцию вместо первой. Переменная `TOOLS` относится к закрытой root-копии текущего кандидата. Сначала подтвердите доступ к таблице контрольным чтением в активном режиме. Если доступ закрыт, укажите `QUEUE_READER=BLOCKED_READ` и опубликуйте доступные результаты.

~~~bash
queue_read() {
    env PYTHONPATH="$TREE:$TREE/src" timeout -k 3s 305 /usr/bin/python3 -B -P \
        -m docs.helpers.selective_probe_watch --queue "$XGW_SELECTED_QUEUE" \
        --queue-only --queue-interval-ms 1000 --seconds "$1"
}
~~~

~~~bash
queue_read() {
    timeout -k 3s 305 sudo -n /usr/bin/python3 -I -B -c \
        'import sys; sys.path[:0] = [sys.argv[1], sys.argv[1] + "/src"]; del sys.argv[1]; from docs.helpers.selective_probe_watch import main; main()' \
        "$TOOLS" --queue "$XGW_SELECTED_QUEUE" --queue-only --queue-interval-ms 1000 --seconds "$1"
}
~~~

В B сохраняйте время и код перехода панели по штатному журналу. При `fallback` зафиксируйте таймаут собственной пробы отдельно от таймаутов клиента. Сохраните время перехода относительно `started_unix` из файла серии B. Команда `--series` использует те же начало и конец для чтений ядра. Абсолютную отметку храните на ThinkCentre. Из `timeout_windows` перенесите в отчёт только цель, номер попытки, код и относительные `start_ms` и `end_ms`. Сопоставьте каждый интервал с последним чтением слушателя, первым чтением без него и переходом в `fallback`. Если окно запроса пересекает интервал между чтениями или отсутствует общий отсчёт, укажите, что порядок событий в этой части неизвестен. Для `TIME_CORRELATION` укажите `OBSERVED` при наличии общей шкалы и данных или `UNAVAILABLE` с причиной. Если таймаутов не было, укажите `NO_CLIENT_TIMEOUTS`. После серии отчёт помощника должен показать последнее успешное чтение и первое чтение с потерей слушателя или разрывом. Дельты до разрыва относятся к снимкам исходного слушателя. Помощник прекращает подсчёт на первом несовпадении и не прибавляет данные сменившегося слушателя.

~~~bash
umask 077
export PYTHONPATH="$CLIENT_TREE"
# A1 в подтверждённом off
timeout -k 3s 145 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    collect --control-half --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/off-before.json"
# B в active с hostfakesplit_md5
queue_read 300 >"$D/queue-series-b.jsonl" 2>"$D/queue-series-b.log" &
reader=$!
sleep 2
date +%s.%N >"$D/series-b-start"
timeout -k 3s 290 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    collect --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/selective.json" || printf "SERIES_B_COLLECTION=INCOMPLETE\n"
date +%s.%N >"$D/series-b-end"
wait "$reader" || printf "QUEUE_COLLECTION=INCOMPLETE\n"
if ! env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P -m docs.helpers.selective_tls_queue \
    "$D/queue-series-b.jsonl" --continuity --series "$OUT/selective.json"; then
    printf "TIME_CORRELATION=UNAVAILABLE\n"
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P -m docs.helpers.selective_tls_queue \
        "$D/queue-series-b.jsonl" --start "$(cat "$D/series-b-start")" \
        --end "$(cat "$D/series-b-end")" --continuity
fi
# A2 после проверки панели, цепочки и слушателя
timeout -k 3s 145 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    collect --control-half --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/off-after.json"
# При наличии всех трёх файлов
/usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    compare "$OUT/off-before.json" "$OUT/selective.json" --off-after "$OUT/off-after.json"
~~~

4. Для каждой серии и цели приведите попытки, успехи, `error_counts`, объёмы, p50/p95 и максимальное отставание запуска. Раздельные A1 и A2 показывают изменение контрольного пути за время окна. Для `off_before`, `selective` и `off_after` снимите из `phase_ms` число наблюдений и p50/p95 установления TCP, рукопожатия TLS, ожидания первого байта после TLS и чтения тела. Приведите их по странице и CDN. Отметьте, на каких фазах различаются контрольные A1 и A2. Если в успешном запросе тайминги фаз отсутствуют, укажите, сколько ответов не вошло в разбивку. Таймауты публикуются по прежней процедуре отдельно. Статус общего сравнения по-прежнему определяется по подтверждённым путям, полноте ответов и сопоставимости контрольных серий. Для `curl_exit_28` помощник пишет суффикс `connect`, `tls`, `first_byte`, `body` или `unknown`. В отчёте приведите число таймаутов каждой фазы по цели и серии. Суффикс указывает фазу, на которой истёк срок по доступным таймингам клиента и помогает сопоставить сбои с состоянием очереди и пробой панели. Следуйте исходным пределам времени и объёма, таймауты учитывайте в числе попыток. `LATENCY=OBSERVED` требует подтверждённых путей, `COMPARABLE_CLIENT_TIMES` и сопоставимых контрольных серий. В B проверяйте `CONTINUOUS` по снимкам ядра, сохранение активного состояния и тождества процесса по панели и журналу. При переходе в `fallback` либо потере связности снимков укажите `PATH_B=UNCONFIRMED` и `LATENCY=UNCONFIRMED_PATH`. Приведите исход чтения, число снимков, относительное время последнего чтения и разрыва, дельту ID и сбросов до разрыва. Если изменение между A1 и A2 мешает интерпретации, укажите `LATENCY=UNCOMPARABLE` и приведите наблюдения без вывода о влиянии режима. При ошибках опубликуйте доступные итоги каждой серии. Сырые файлы и stderr остаются на ThinkCentre. `COMPARE_PROFILES=NOT_RUN`, замеров времени отдельного пакета и опустошения нет.
5. Если проход остановился раньше A2, всё равно верните режим, профиль, домены и прежние пробы. Проверьте панель, штатный контрольный HTTPS и поля служб. Если были перезапуск или расхождение, приведите наблюдаемое изменение и результат восстановления.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-live-latency-phases.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `568d56a41b0b064f77cae6c220d92dd7f68ffb41`, родителя `7c35901eff608be488d54c76aa5fe9d04e6de8dd`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `PATH_A`, `PATH_B`, `QUEUE_READER`, `QUEUE_CONTINUITY`, `TIME_CORRELATION`, `LATENCY`, `COMPARE_PROFILES`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте покрытие, причины пропусков и ограничение интерпретации. Публикуйте обезличенные метрики. Рабочие адреса, файлы серий, номера процессов, ключи политик, параметры источника и сессия остаются у исполнителя.
