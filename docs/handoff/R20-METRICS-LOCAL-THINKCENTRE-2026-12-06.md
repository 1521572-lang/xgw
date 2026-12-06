# ThinkCentre · R-20 · адрес чтения метрик Xray

Flash через DeepSeek Harness проверяет, что XGW читает метрики Xray по заданному loopback-адресу и завершает чтение при ответе с перенаправлением. На ThinkCentre с Ubuntu 24.04 LTS запустите проверки обычным пользователем во временном дереве. Контракты используют подставной транспорт. Регрессия использует фикстуры и локальные тестовые серверы. Для автоматического запуска нужна регистрация этой рецептуры R-20 на ThinkCentre. [Отчёт по формату метрик](https://github.com/1521572-lang/xgw/blob/7e85d62a158ad0094e20580f149097fb28ac80e3/docs/reports/2026-12-06T1721Z_r20-metrics-local.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r20-metrics-local-2026-12-06-8d0b36ec |
| Кандидат | 8d0b36ec8675b675255b8d86ef7e22dd640fe1ae |
| Родитель · принятый формат R-20 | 26a8bc2acbbac90bdccdcd51cbffac7fc79fb3db |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r20-metrics-local-20261206 |
| SHA-256 бандла | 99b6bdbb9a54a9f141c504407a3603cf9b519271625bbd80d1f023a630438a1e |

[Бандл](artifacts/xgw-r20-metrics-local.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest. При проблеме с закреплением опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`. Остальные фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then echo 'Run the R-20 checks as an unprivileged user' >&2; exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r20-local.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=8d0b36ec8675b675255b8d86ef7e22dd640fe1ae
parent=26a8bc2acbbac90bdccdcd51cbffac7fc79fb3db
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r20-metrics-local-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R20-METRICS-LOCAL-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r20-metrics-local.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 99b6bdbb9a54a9f141c504407a3603cf9b519271625bbd80d1f023a630438a1e "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
cd "$work/src"

run_phase() {
    local name=$1 budget=$2 rc=0
    shift 2
    local phase="$work/$name"
    mkdir -p "$phase/home" "$phase/tmp"
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
        XGW_ROOT="$phase/root" PYTHONPATH="$work/src/src:$work/src/tests" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 3s "$budget" "$TEST_PY" -B -m pytest \
        -o addopts= -p no:cacheprovider -q -rs --tb=short --basetemp "$phase/pt" \
        --junitxml "$phase/junit.xml" "$@" || rc=$?
    printf '%s_EXIT=%s\n' "$name" "$rc"
}
run_phase CONTRACTS 90s tests/test_metrics.py
run_phase REGRESSION 600s tests/test_fetch.py tests/test_speed.py tests/test_daemon.py \
    tests/test_diag.py tests/test_desync_route_evidence.py
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Коммит ТЗ в истории ветки, SHA-256 бандла совпадает, Git подтверждает кандидата и родителя. |
| `CONTRACTS` | Ответ HTTP 200 по настроенному адресу читается. При 301, 302, 303, 307 или 308 клиент метрик сообщает код ответа и делает один запрос. Контракты формата снимка проходят. |
| `REGRESSION` | Общий HTTP-клиент сохраняет прежнюю обработку перенаправлений. Проходят тесты скорости, демона, диагностики и свидетельств маршрута. Укажите счётчики и причины пропусков. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r20-metrics-local.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версию Python, исходы `PIN`, `CONTRACTS`, `REGRESSION`, коды возврата, длительность, число прошедших тестов, причины пропусков и первую обезличенную ошибку. JUnit сохраните на ThinkCentre.
