# ThinkCentre · клиентская задержка рабочего Selective · повтор

Задание `P1-NFQUEUE-SELECTIVE-LIVE-LATENCY-PACED-THINKCENTRE-2026-12-03`. ThinkCentre подтвердил отсутствие пути через NFQUEUE в `off` и проход в активном Selective с `hostfakesplit_md5` (+709 по правилу и ID ядра при нулевом фоне). При интервале 750 мс последовательные запросы могли закончиться уже после срока следующего запуска. Помощник остановил серии после 2 и 24 попыток из 40. Повтор измеряет клиентские p50 и p95 с интервалом 7 с между запусками. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/d2ffeb17603854e827f3a517e94f1d1ded3794f5/docs/reports/2026-12-03T145907Z_p1-nfqueue-selective-live-latency.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Рабочие фазы требуют согласия владельца на конкретное окно, один источник запросов, две HTTPS-пробы, две серии до 40 запросов каждая, до 290 секунд на серию, чтение счётчиков и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-live-latency-paced.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-live-latency.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-LATENCY-PACED-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-live-latency-paced.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 3710d053ab7a4e46453ff892c32cfb2ecdf5bf6fd9cc353aca38ac22951c4cb1 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-live-latency-paced-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = bf7d0ac8b40ca5779c6c100b177635e1c6d93e53
test "$(git -C "$D/git" rev-parse "$SHA^")" = 42e4390fbbe6c6a4ce9ace9f0ae9a87f3588a1a7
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

## B. Две сопоставимые серии

1. Сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) процедуру включения и возврата профиля через панель. Назначения — [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). С утверждённого источника один раз выберите по одному текущему разрешённому IPv4 для каждого имени. Храните адреса приватно и используйте одну пару для обеих серий. В обеих сериях сохраните тот же источник, клиент `curl`, разрешение имён, параметры TLS, настройки профиля и контроля. При отсутствии Linux-клиента с `curl` на согласованном источнике укажите `LATENCY=BLOCKED_SOURCE`.
2. Выполните серию A только в свежем `off` при подтверждённом маршруте контрольного источника. Установите Selective для `hostfakesplit_md5` через штатную панель и дождитесь свежего `active` и совпадения политики. Выполните серию B. На шлюзе следуйте [ТЗ сверки времени счётчиков](https://github.com/1521572-lang/xgw/blob/8c72ada839bf1982e8aff8b4566128a1395f2720/docs/handoff/P1-NFQUEUE-SELECTIVE-COUNTER-TIMING-THINKCENTRE-2026-12-03.md) для фона и снимков исходящего правила и ID ядра непосредственно до и после каждой серии. Для A зафиксируйте отсутствие выбранного пути через NFQUEUE. Для B подтвердите положительные дельты правила и ID ядра при сопоставимом фоне, неизменном владельце и поколении. Проверьте стабильность заданного маршрута внутри каждой серии и совпадение адресов назначения между сериями. При расхождении укажите `LATENCY=UNCOMPARABLE`. Если рабочий путь B не подтверждается, сохраните доступные клиентские времена и укажите `LATENCY=UNCONFIRMED_PATH`.
3. Запускайте команды для каждого состояния отдельно от пользователя согласованного источника. `CLIENT_TREE` указывает на приватное дерево текущего закреплённого кандидата на этом источнике. `OUT` — приватный каталог измерения. Передайте утверждённые адреса в `PAGE_PEER` и `CDN_PEER`. В каждой серии чередуются 20 запросов страницы и 20 CDN. Запуски назначены через 7 с по монотонным часам. `curl` ограничен 5 с, процесс ограничен 6 с. Таймаут отдельного запроса учитывается как ошибка, следующие запросы идут по расписанию. При отставании фактического запуска более 500 мс помощник прекращает серию. Сохраните частичный результат и причину. Если шлюз перезагрузился, зафиксируйте прерванное окно и проверьте восстановление исходного состояния перед повтором. Повтор в том же окне требует отдельного согласия.

~~~bash
umask 077
export PYTHONPATH="$CLIENT_TREE"
# В подтверждённом off
timeout -k 3s 290 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    collect --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/off.json"
# После подтверждения active с hostfakesplit_md5
timeout -k 3s 290 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    collect --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/selective.json"
# После обеих фаз
/usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
    compare "$OUT/off.json" "$OUT/selective.json"
~~~

4. `LATENCY=OBSERVED` требует исхода `COMPARABLE_CLIENT_TIMES` и подтверждённых путей A/B. Опубликуйте число попыток, успехов и ошибок, объёмы, p50 и p95 по странице и CDN, интервал запуска, максимальное отставание и отдельные дельты счётчиков. Это сравнение времени HTTPS-запросов клиента между двумя режимами. Задержка отдельных пакетов внутри NFQUEUE отдельно не измеряется. `COMPARE_PROFILES=NOT_RUN`, новых замеров опустошения нет.
5. Верните режим, профиль, домены и прежние пробы. Проверьте панель, штатный контрольный HTTPS и поля служб. При расхождении укажите его фактическую причину, если она наблюдалась.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-live-latency-paced.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `bf7d0ac8b40ca5779c6c100b177635e1c6d93e53`, родителя `42e4390fbbe6c6a4ce9ace9f0ae9a87f3588a1a7`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `PATH_A`, `PATH_B`, `LATENCY`, `COMPARE_PROFILES`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте покрытие, причины пропусков и ограничение интерпретации. Публикуйте обезличенные метрики. Рабочие адреса, файлы серий, номера процессов, ключи политик, параметры источника и сессия остаются у исполнителя.
