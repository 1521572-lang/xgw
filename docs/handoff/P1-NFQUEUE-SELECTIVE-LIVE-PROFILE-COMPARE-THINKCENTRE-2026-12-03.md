# ThinkCentre · сравнение клиентских HTTPS-времён двух профилей Selective

Задание `P1-NFQUEUE-SELECTIVE-LIVE-PROFILE-COMPARE-THINKCENTRE-2026-12-03`. ThinkCentre принял клиентские p50/p95 для `hostfakesplit_md5` относительно `off` в одном окне с 80 успешными запросами. В следующем окне сравните два активных профиля Selective. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/5651f181be0cfc5624af71ab34c88fd1419d2e23/docs/reports/2026-12-03T190734Z_p1-nfqueue-selective-live-latency-phases.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Рабочие фазы требуют согласия владельца на конкретное окно, один источник запросов, две HTTPS-пробы, два профиля и до 120 запросов в четырёх сериях 20 + 40 + 40 + 20, чтение счётчиков (в обеих активных сериях ежесекундно, при необходимости через согласованный sudo) и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-live-profile-compare.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-live-latency.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-PROFILE-COMPARE-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-live-profile-compare.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 2f4d7a2e7963513743d2002aa97ddbe73157f0296dc38887bd7e99df51c04f38 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-live-profile-compare-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 050efb8ef77f7becea8955554e0361b7508681cb
test "$(git -C "$D/git" rev-parse "$SHA^")" = 568d56a41b0b064f77cae6c220d92dd7f68ffb41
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

## B. Клиентские серии для двух активных профилей

1. Сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) процедуру включения и возврата профиля через панель. Назначения — [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). С утверждённого источника один раз выберите по одному текущему разрешённому IPv4 для каждого имени. Храните адреса приватно и используйте одну пару во всех сериях. Во всех сериях сохраните тот же источник, клиент `curl`, разрешение имён, параметры TLS, настройки профиля и контроля. При отсутствии Linux-клиента с `curl` на согласованном источнике укажите `LATENCY=BLOCKED_SOURCE`.
2. Снимите фоновое чтение и показания правила и ID ядра до и после каждой серии по [ТЗ сверки времени счётчиков](https://github.com/1521572-lang/xgw/blob/8c72ada839bf1982e8aff8b4566128a1395f2720/docs/handoff/P1-NFQUEUE-SELECTIVE-COUNTER-TIMING-THINKCENTRE-2026-12-03.md). A1 и A2 выполняются в свежем `off` с совпадением политики и подтверждённым отсутствием цепочки `zapret2_queue` и слушателя. В A2 дождитесь полного завершения штатного возврата настроек, затем проверьте панель, таблицу `nft -j list table inet xgw_guard` и `no_listener` по чтению ядра. При незавершённом возврате в пределах окна зафиксируйте пропуск A2 и закончите восстановление.
3. Для активных серий включайте через панель сначала `seqovl`, затем `hostfakesplit_md5`. Перед каждым запуском подтвердите свежий `active`, совпадение политики, профиль, номер очереди и успешную штатную пробу. Если допуск закрыт, запишите причину и пропустите серию. Используйте тот же источник, адреса и интервал в обеих активных сериях и сохраните измерения доступного профиля. При `fallback` зафиксируйте состояние, код, время и границы потери слушателя. Для подтверждённого пути каждого профиля нужны положительные дельты правила и ID ядра при сопоставимом фоне, сохранённый слушатель и состояние `active`. Проверяйте тождество процесса и поколение по своим границам каждой серии.
4. В A1 и A2 по 10 запросов страницы и 10 CDN, в активных сериях по 20 запросов на цель. Чередуйте цели каждые 7 с. Пределы `curl` 5 с, процесса 6 с. Сохраняйте журналы приватно. При таймауте укажите код и относительный интервал запроса. Для чтения ядра используйте режим 300 с с шагом 1 с. `CLIENT_TREE`, `OUT`, `PAGE_PEER` и `CDN_PEER` указывают на приватное дерево, каталог и утверждённые IPv4, как в фазе B.1.

### Чтение ядра во время активных серий

Согласованный источник для всех серий — сам ThinkCentre. Установите `XGW_SELECTED_QUEUE` по свежим данным панели. Если таблица ядра читается без повышения прав, примените первую функцию. Иначе возьмите команду подготовки закрытой копии и её очистку из [ТЗ чтения NFQUEUE](https://github.com/1521572-lang/xgw/blob/2db68578096b4f0ffbb0c00f25c6a0dac97f448f/docs/handoff/P1-NFQUEUE-SELECTIVE-QUEUE-READER-THINKCENTRE-2026-12-03.md) и примените вторую функцию вместо первой. Переменная `TOOLS` относится к закрытой root-копии текущего кандидата. Сначала подтвердите доступ к таблице контрольным чтением в активном режиме. Если доступ закрыт, укажите `QUEUE_READER=BLOCKED_READ` и опубликуйте доступные результаты.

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

При запуске обновляйте `XGW_SELECTED_QUEUE` по текущему подтверждённому профилю. Команды запускайте в указанных состояниях по отдельности.

~~~bash
umask 077
export PYTHONPATH="$CLIENT_TREE"
collect_control() {
    timeout -k 3s 145 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
        collect --control-half --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/$1.json"
}

collect_active() (
    local label=$1 reader
    case "$label" in seqovl|hostfakesplit_md5) ;; *) return 2 ;; esac
    queue_read 300 >"$D/queue-$label.jsonl" 2>"$D/queue-$label.log" &
    reader=$!
    sleep 2
    timeout -k 3s 290 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
        collect --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/$label.json" ||
        printf '%s SERIES_COLLECTION=INCOMPLETE\n' "$label"
    wait "$reader" || printf '%s QUEUE_COLLECTION=INCOMPLETE\n' "$label"
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P -m docs.helpers.selective_tls_queue \
        "$D/queue-$label.jsonl" --continuity --series "$OUT/$label.json" ||
        printf '%s QUEUE_CONTINUITY=UNCONFIRMED\n' "$label"
)
# В подтверждённом off
collect_control off-before
# После допуска seqovl
collect_active seqovl
# После допуска hostfakesplit_md5
collect_active hostfakesplit_md5
# После штатного возврата и проверки снятия защиты
collect_control off-after
# При наличии обеих активных серий
/usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    compare --profiles "$OUT/seqovl.json" "$OUT/hostfakesplit_md5.json"
# Контроль среды при наличии всех трёх файлов
/usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    compare "$OUT/off-before.json" "$OUT/hostfakesplit_md5.json" --off-after "$OUT/off-after.json"
~~~

5. Для каждой серии публикуйте попытки, успехи, ошибки, объёмы, p50/p95, разбивку по фазам, отставание, подтверждение пути и непрерывность очереди. Сравнение профилей принимается при двух допущенных непрерывных путях, полном наборе ответов одинакового объёма, сопоставимых контрольных половинах и `COMPARABLE_CLIENT_TIMES`. Дельта считается как `hostfakesplit_md5` минус `seqovl`. При недопуске укажите `COMPARE_PROFILES=BLOCKED_ADMISSION` и исход проверки второго профиля. При неполном наборе или изменении пути укажите `COMPARE_PROFILES=UNCOMPARABLE`, а при выполнении критериев — `COMPARE_PROFILES=OBSERVED`. Публикуйте подходящие измерения отдельно по режимам при любом исходе.
6. Верните режим, профиль, домены и прежние пробы при любом исходе. Проверьте свежую панель, штатный контрольный HTTPS и поля служб. Замеры относятся ко времени ответа клиента. Время обработки пакетов в ядре отдельно не измеряется.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-live-profile-compare.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `050efb8ef77f7becea8955554e0361b7508681cb`, родителя `568d56a41b0b064f77cae6c220d92dd7f68ffb41`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла и ОС. Приведите исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `PATH_OFF`, `PATH_SEQOVL`, `PATH_HOSTFAKESPLIT_MD5`, `QUEUE_READER`, непрерывности по каждому профилю, `COMPARE_PROFILES`, `PROFILE_RESTORE` и `HOST_FIELDS`. Публикуйте обезличенные метрики. Рабочие адреса, файлы серий, номера процессов, ключи политик, параметры источника и сессия остаются на ThinkCentre.
