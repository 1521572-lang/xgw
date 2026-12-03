# ThinkCentre · клиентская задержка Selective с контрольными сериями до и после

Задание `P1-NFQUEUE-SELECTIVE-LIVE-LATENCY-CONTROL-THINKCENTRE-2026-12-03`. ThinkCentre выполнил обе серии по 40 запусков с отставанием до 2 мс. В активной серии правило и ID ядра выросли на 1 069 при нулевом фоне. Три запроса завершились ошибкой, а время прямой контрольной пробы менялось в течение окна. Повтор делит контроль `off` на две равные части, до и после активного Selective, и записывает обезличенные причины ошибок. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/560fb6654dbf7bf75d431ff47771de9047fecef0/docs/reports/2026-12-03T160716Z_p1-nfqueue-selective-live-latency-paced.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Рабочие фазы требуют согласия владельца на конкретное окно, один источник запросов, две HTTPS-пробы, до 80 запросов в трёх сериях 20 + 40 + 20, чтение счётчиков и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-live-latency-control.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-live-latency.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-LATENCY-CONTROL-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-live-latency-control.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 03baad0a05cc8d36d28af2a7cd2eba4b619b4950b2d4e22f7ed7e934e68df686 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-live-latency-control-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = a321a32e14d7fcff2eda13a4613a78874d96a8fe
test "$(git -C "$D/git" rev-parse "$SHA^")" = bf7d0ac8b40ca5779c6c100b177635e1c6d93e53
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
        tests/test_desync_monitor_queue.py
)
~~~

При расхождении рабочей базы, непрошедших контрактах или недоступной сессии выполните доступную часть A и запишите блокер.

## B. Selective между двумя сериями off

1. Сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) процедуру включения и возврата профиля через панель. Назначения — [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). С утверждённого источника один раз выберите по одному текущему разрешённому IPv4 для каждого имени. Храните адреса приватно и используйте одну пару во всех сериях. Во всех сериях сохраните тот же источник, клиент `curl`, разрешение имён, параметры TLS, настройки профиля и контроля. При отсутствии Linux-клиента с `curl` на согласованном источнике укажите `LATENCY=BLOCKED_SOURCE`.
2. Снимите показания правила и ID ядра непосредственно до и после каждой серии по [ТЗ сверки времени счётчиков](https://github.com/1521572-lang/xgw/blob/8c72ada839bf1982e8aff8b4566128a1395f2720/docs/handoff/P1-NFQUEUE-SELECTIVE-COUNTER-TIMING-THINKCENTRE-2026-12-03.md). A1 выполняется в свежем `off`, B после допуска `active` и совпадения политики для `hostfakesplit_md5`, A2 после возврата исходных настроек и подтверждения свежего `off`. Для `PATH_A` подтвердите отсутствие выбранного пути через очередь в A1 и A2. Для `PATH_B` подтвердите положительные дельты правила и ID ядра при сопоставимом фоне и том же владельце и поколении. При отсутствии подтверждения B сохраните доступные времена и укажите `LATENCY=UNCONFIRMED_PATH`. Фиксируйте отдельно пропущенные фазы.
3. Запускайте команды по одной, в соответствующих состояниях. В каждой половине A чередуются 10 запросов страницы и 10 CDN, в B по 20. Интервал запуска 7 с, `curl` ограничен 5 с, процесс 6 с. При отставании запуска свыше 500 мс помощник сохраняет накопленные результаты и прекращает серию. Остальные ошибки записываются с кодом и не прерывают сбор. `CLIENT_TREE`, `OUT`, `PAGE_PEER` и `CDN_PEER` указывают на приватное дерево, каталог и утверждённые IPv4, как в фазе B.1.

~~~bash
umask 077
export PYTHONPATH="$CLIENT_TREE"
# A1 в подтверждённом off
timeout -k 3s 145 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    collect --control-half --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/off-before.json"
# B в active с hostfakesplit_md5
timeout -k 3s 290 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    collect --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/selective.json"
# A2 после возврата исходных настроек и подтверждения off
timeout -k 3s 145 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    collect --control-half --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/off-after.json"
# При наличии всех трёх файлов
/usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    compare "$OUT/off-before.json" "$OUT/selective.json" --off-after "$OUT/off-after.json"
~~~

4. Для каждой серии и цели приведите попытки, успехи, `error_counts`, объёмы, p50/p95 и максимальное отставание запуска. Раздельные A1 и A2 показывают изменение контрольного пути за время окна. `LATENCY=OBSERVED` требует подтверждённых путей, `COMPARABLE_CLIENT_TIMES` и сопоставимых контрольных серий. Если изменение между A1 и A2 мешает интерпретации, укажите `LATENCY=UNCOMPARABLE` и приведите наблюдения без вывода о влиянии режима. При ошибках опубликуйте доступные итоги каждой серии. Сырые файлы и stderr остаются на ThinkCentre. `COMPARE_PROFILES=NOT_RUN`, замеров времени отдельного пакета и опустошения нет.
5. Если проход остановился раньше A2, всё равно верните режим, профиль, домены и прежние пробы. Проверьте панель, штатный контрольный HTTPS и поля служб. Если были перезапуск или расхождение, приведите наблюдаемое изменение и результат восстановления.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-live-latency-control.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `a321a32e14d7fcff2eda13a4613a78874d96a8fe`, родителя `bf7d0ac8b40ca5779c6c100b177635e1c6d93e53`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `PATH_A`, `PATH_B`, `LATENCY`, `COMPARE_PROFILES`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте покрытие, причины пропусков и ограничение интерпретации. Публикуйте обезличенные метрики. Рабочие адреса, файлы серий, номера процессов, ключи политик, параметры источника и сессия остаются у исполнителя.
