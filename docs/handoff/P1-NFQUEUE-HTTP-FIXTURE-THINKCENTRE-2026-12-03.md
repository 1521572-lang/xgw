# ThinkCentre · P2-OBS-14 · репетиция одинаковой HTTP-нагрузки

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи. Помощник запускает временный HTTP-сервер на `127.0.0.1` со случайным свободным портом и выполняет два одинаковых расписания, затем закрывает сервер. Для автозапуска нужна регистрация фазы HTTP-репетиции в рецептуре ThinkCentre. Парные рабочие замеры остаются в [ТЗ согласованного окна](https://github.com/1521572-lang/xgw/blob/35c5ad05484f4e4638a0157c16eb2b8f0296b297/docs/handoff/P1-NFQUEUE-MATCHED-LOAD-THINKCENTRE-2026-12-03.md). Их запуск требует согласованных окна и источника запросов. [Исход предыдущей попытки](https://github.com/1521572-lang/xgw/blob/4a70c30bade8cb7a04cf02fd4f79ed348c64d541/docs/reports/2026-12-03T065400Z_p1-nfqueue-matched-load.md)

## Закрепление

Выполнить из клона с `origin` репозитория XGW. [Бандл](./artifacts/xgw-p1-nfqueue-http-fixture.bundle) опубликован в том же коммите, что и это задание.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue-http.XXXXXXXX)
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-HTTP-FIXTURE-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-http-fixture.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 838a2fb749207f1b1f1beca984b3ad847065f5ba478de2994e8719b0cf413551 "$D/candidate.bundle" | sha256sum -c -
git -C "$REPO" clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-http-fixture-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 83c561992893a8e7ca844954e3d5f08b312cf87c
test "$(git -C "$D/git" rev-parse "$SHA^")" = 29b3a5f223474be995aad90dc5e554e20623b728
helper=docs/helpers/nfq_http_fixture.py
test "$(git -C "$D/git" diff-tree --no-commit-id --name-status -r "$SHA")" = "$(printf 'A\t%s' "$helper")"
git -C "$D/git" show "$SHA:$helper" >"$D/fixture.py"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## Проверка

~~~bash
timeout 90s python3 -I -B "$D/fixture.py" >"$D/result.json"
cat "$D/result.json"
~~~

- Для `FIXTURE=PASS` нужны две серии A и B с интервалом запуска 25 мс. В каждой — по 20 успешных запросов к каждому из двух объектов, ноль ошибок, 81 920 и 655 360 байт по объектам. Привести длительность серии и максимальное отставание фактического запуска запроса от расписания.
- Для каждой группы проверить `0 ≤ p50 ≤ p95`. Помощник считает длительность до чтения всего тела по монотонному таймеру. p50 — медиана, p95 — ближайший верхний ранг. Эти числа относятся к локальному HTTP. Рабочие `COMPARE`, `DRAIN` и `LATENCY` указать как `NOT_RUN`.
- Ошибка закрепления даёт `PIN=FAIL` и `FIXTURE=NOT_RUN`. Недоступный интерпретатор или локальный сокет дают `FIXTURE=BLOCKED`. Отклонение от ожидаемых счётчиков, неполный итог или превышение лимита у начавшегося прогона дают `FIXTURE=FAIL`. Сохранить первое расхождение.

## Отчёт

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-http-fixture.md` в `docs/thinkcentre-updates`. Записать ID `P1-NFQUEUE-HTTP-FIXTURE-THINKCENTRE-2026-12-03`, SHA задания, кандидата `83c561992893a8e7ca844954e3d5f08b312cf87c`, родителя `29b3a5f223474be995aad90dc5e554e20623b728`, SHA-256 бандла, ОС, версию Python, исходы фаз и обезличенные агрегаты. Приватные журналы остаются у исполнителя.
