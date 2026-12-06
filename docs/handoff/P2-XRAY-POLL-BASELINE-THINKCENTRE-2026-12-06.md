# ThinkCentre · P2 · базовый замер опроса Xray

Flash снимает базовый замер для пункта P2 «Стоимость опроса Xray». Фикстура вызывает штатные чтение `/debug/vars` и API балансировщика в ходе одного опроса демона. HTTP-сервер слушает на временном порту loopback, а локальный исполняемый файл возвращает синтетические ответы Xray. Прогон выполняется без sudo, служб шлюза и внешнего трафика.

| Поле | Закреплённое значение |
|---|---|
| ID | p2-xray-poll-baseline-2026-12-06-d63d05a1 |
| Кандидат | d63d05a1323dca2fa4818f8f42e223794465ce41 |
| Родитель · R-20, адрес чтения метрик | 8d0b36ec8675b675255b8d86ef7e22dd640fe1ae |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/xray-poll-baseline-20261206 |
| SHA-256 бандла | 60629a24fcdb2b9a9c59746766c2d8796d4f2aa2c8f5233cb78fb3268eb455da |

[Бандл](artifacts/xgw-xray-poll-baseline.bundle)

## Закрепление и запуск

Из полного клона задайте `TASK_SHA` коммитом публикации этой карточки и `TEST_PY` абсолютным путём к Python 3.12 с pytest. При проблеме с закреплением зафиксируйте `PIN=FAIL` или `PIN=BLOCKED`, а остальные фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-xray-poll.XXXXXXXX)
task=docs/handoff/P2-XRAY-POLL-BASELINE-THINKCENTRE-2026-12-06.md
artifact=docs/handoff/artifacts/xgw-xray-poll-baseline.bundle
candidate=d63d05a1323dca2fa4818f8f42e223794465ce41
parent=8d0b36ec8675b675255b8d86ef7e22dd640fe1ae
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/xray-poll-baseline-20261206
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags https://github.com/1521572-lang/xgw.git \
    refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
test "$(git -C "$repo" log -1 --format=%H "$TASK_SHA" -- "$task")" = "$TASK_SHA"
git -C "$repo" show "$TASK_SHA:$artifact" > "$work/code.bundle"
printf '%s  %s\n' 60629a24fcdb2b9a9c59746766c2d8796d4f2aa2c8f5233cb78fb3268eb455da \
    "$work/code.bundle" | sha256sum --strict -c -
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
        --junitxml "$phase/junit.xml" "$@" > "$phase/output.log" 2>&1 || rc=$?
    cat "$phase/output.log"
    printf '%s_EXIT=%s\n' "$name" "$rc"
}

for index in 1 2 3; do
    run_phase "BASELINE_$index" 90s -s tests/test_xray_poll_baseline.py
done
run_phase REGRESSION 180s tests/test_metrics.py \
    tests/test_daemon.py::test_e2e_failures_lead_to_all_dead \
    tests/test_daemon.py::test_xray_down_waits_for_systemd_restart \
    tests/test_daemon.py::test_xray_down_restarts_then_rolls_back_once \
    tests/test_daemon.py::test_late_probe_under_load_is_not_a_failure \
    tests/test_daemon.py::test_late_probe_without_traffic_still_counts
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Подтверждены коммит ТЗ, SHA-256 бандла, кандидат и его родитель. |
| `BASELINE` | В каждом из трёх повторов проходят шесть сценариев. Для каждого совпадают число HTTP-запросов, число дочерних процессов, порядок событий и вердикт watchdog. Таблица результатов содержит штатный опрос, отказ метрик, отказ метрик и API, позднюю пробу при JSON и текстовом API и смену выбранного выхода во время пробы. |
| `REGRESSION` | Проходят контракты формата и адреса метрик и пять сценариев watchdog из команды. Укажите причины пропусков. |

В штатном сценарии один снимок даёт observatory и счётчики, дочерних процессов API нет. При поздней пробе счётчики после E2E показывают новый интервал, а проверка со сменой выхода подтверждает необходимость учитывать текущий выбор балансировщика. В отчёте приведите фактическое число `bi_json` и `bi_text` по фазам до и после E2E. Отметьте, какие запросы обслуживают разные состояния и где повтор совпал по назначению. Замер характеризует цикл XGW на фикстуре. CPU живого Xray и частота этих сценариев на шлюзе остаются вне этого прогона.

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_p2-xray-poll-baseline.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версию Python, исходы трёх фаз, коды возврата, счётчики и первую обезличенную ошибку. Приложите таблицу шести сценариев и сведения о расхождениях между повторами. JUnit и рабочие логи сохраните на ThinkCentre в закрытом каталоге.
