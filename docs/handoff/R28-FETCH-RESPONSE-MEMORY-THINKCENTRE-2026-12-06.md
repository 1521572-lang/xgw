# ThinkCentre · R-28 · память при загрузке ответов

Flash через DeepSeek Harness проверяет пик выделений Python на ThinkCentre с Ubuntu 24.04 LTS. При chunked HTTP клиент читает ответ порциями в единый буфер. Проверка сравнивает родителя и кандидата на одинаковых синтетических ответах, сверяет целостность тела и верхний предел. Для автозапуска нужна регистрация фазы R-28 на ThinkCentre. [Отчёт R-27](https://github.com/1521572-lang/xgw/blob/5e7356fed649649aa144add68c72e56bf1c2bf58/docs/reports/2026-12-06T1312Z_r27-freepool-catalog-write.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r28-fetch-response-memory-2026-12-06-b28cfae9 |
| Кандидат | b28cfae9df895d45c155deff33b775ef1eb9025f |
| Родитель · принятый R-27 | 80cd5b6b5950c427f83c462958e48fb547b58cf3 |
| Отчёт R-27 | 5e7356fed649649aa144add68c72e56bf1c2bf58 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r28-fetch-memory-baseline-20261206 |
| SHA-256 бандла | ced8c77083c671dc56527dc2cea449138e07fcd60472c9d7d4b91584dd16e2ea |

[Бандл](artifacts/xgw-r28-fetch-response-memory.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями XGW. Выполняйте обычным пользователем. Для выпуска тестового сертификата нужен `openssl`. При ошибке закрепления опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-m4b.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=b28cfae9df895d45c155deff33b775ef1eb9025f
parent=80cd5b6b5950c427f83c462958e48fb547b58cf3
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r28-fetch-memory-baseline-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R28-FETCH-RESPONSE-MEMORY-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r28-fetch-response-memory.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' ced8c77083c671dc56527dc2cea449138e07fcd60472c9d7d4b91584dd16e2ea "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
cd "$work/src"
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src/tests"
suite_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 180s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -q -rs --tb=short --basetemp "$work/pt" --junitxml "$work/tests.xml" \
    tests/test_fetch.py tests/test_engine.py tests/test_freepool_sources.py || suite_rc=$?
printf 'CONTRACTS_EXIT=%s\n' "$suite_rc"
~~~

## Замер выделений

Скрипт один и тот же для обоих SHA. TLS-сервер слушает loopback в отдельном процессе. В измерение входят выделения клиента после прогрева. Сохраните пять значений и медиану для каждого случая. При недоступном `openssl` укажите `BENCH=BLOCKED`, выполните доступные контракты и запишите пропуски TLS.

~~~bash
mkdir "$work/parent"
git -C "$work/repo" archive "$parent" | tar -xf - -C "$work/parent"
command -v openssl >/dev/null
for revision in parent src; do
    bench_rc=0
    printf 'BENCH_REVISION=%s\n' "$revision"
    PYTHONPATH="$work/$revision/src" timeout -k 3s 180s "$TEST_PY" -B \
        "$work/src/docs/helpers/fetch_memory_baseline.py" || bench_rc=$?
    printf 'BENCH_EXIT=%s\n' "$bench_rc"
done
~~~

| Фаза | Критерий |
|---|---|
| `BODY_LIMIT` | Тест chunked-ответа подтверждает совпадение байтов при точном лимите и отказ для ответа на байт больше. Скрипт подтверждает отказ для bounded-ответа. |
| `REGRESSION` | Смежные проверки fetch, сборки и источников FreePool проходят. Локальная базовая линия — 162 теста. |
| `BENCH` | Сравните медианы пиков для файла и двух HTTPS-архивов по 32 МиБ, HTTPS-подписки на 1 МиБ и ограниченного HTTPS-ответа на 8 КиБ. Для chunked-архива пик кандидата должен быть ниже. Для остальных типов укажите фактические дельты. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r28-fetch-response-memory.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версию Python, исходы `PIN`, `BODY_LIMIT`, `REGRESSION`, `BENCH`, медианы, пропуски, коды и первую обезличенную ошибку. JUnit сохраните на ThinkCentre.
