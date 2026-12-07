# ThinkCentre · P2 · пропуск снимка метрик Xray

Flash проверяет watchdog и учёт трафика после отказа чтения `/debug/vars`. На родителе watchdog повторно использует прошлый снимок с новой меткой времени, а отсутствие секции счётчиков сбрасывает базу учёта. Кандидат исключает старый снимок из текущего опроса и сохраняет последний корректный отсчёт для накопительного учёта. Используйте синтетические данные и временные файлы. [Базовый замер опроса](https://github.com/1521572-lang/xgw/blob/fa7bc131aa1846c2b52fa0497018239960042805/docs/reports/2026-12-06T1758Z_p2-xray-poll-baseline.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-xray-metrics-gap-2026-12-07-d8b95d2e |
| Кандидат | d8b95d2e79687e35d4db50a421f8b1139e73e448 |
| Родитель | 89ed79cef1bcbf8fd4861b78acb1ee44653baa99 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/p2-xray-metrics-gap-20261207 |
| SHA-256 бандла | eecd37a2ce670920588c11a7d56ee5d6fbd10e08de6e64140a7d16384365cea6 |

[Бандл](artifacts/xgw-p2-xray-metrics-gap.bundle)

## Закрепление и запуск

Из полного клона задайте `TASK_SHA` точным коммитом публикации этой карточки и `TEST_PY` абсолютным путём к Python 3.12 с pytest и тестовыми зависимостями XGW. Выполняйте обычным пользователем. При ошибке закрепления остальные фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" -ne 0 ]]
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-p2-metrics-gap.XXXXXXXX)
task=docs/handoff/P2-XRAY-METRICS-GAP-THINKCENTRE-2026-12-07.md
artifact=docs/handoff/artifacts/xgw-p2-xray-metrics-gap.bundle
candidate=d8b95d2e79687e35d4db50a421f8b1139e73e448
parent=89ed79cef1bcbf8fd4861b78acb1ee44653baa99
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/p2-xray-metrics-gap-20261207
git -C "$repo" fetch --no-tags https://github.com/1521572-lang/xgw.git "$TASK_SHA"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$TASK_SHA"
test "$(git -C "$repo" log -1 --format=%H "$TASK_SHA" -- "$task")" = "$TASK_SHA"
git -C "$repo" show "$TASK_SHA:$artifact" > "$work/code.bundle"
printf '%s  %s\n' eecd37a2ce670920588c11a7d56ee5d6fbd10e08de6e64140a7d16384365cea6 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/parent" "$work/candidate"
git -C "$work/repo" archive "$parent" | tar -xf - -C "$work/parent"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/candidate"
cp "$work/candidate/tests/test_daemon.py" "$work/candidate/tests/test_usage.py" "$work/parent/tests/"
printf 'PIN=PASS\n'

run_phase() {
    local tree=$1 name=$2 budget=$3 rc=0
    shift 3
    local phase="$work/$name"
    mkdir -p "$phase/home" "$phase/tmp"
    (cd "$work/$tree" && env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
        HOME="$phase/home" TMPDIR="$phase/tmp" XGW_ROOT="$phase/root" \
        PYTHONPATH="$work/$tree/src:$work/$tree/tests" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 3s "$budget" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
        -q -rs --tb=short --basetemp "$phase/pt" --junitxml "$phase/junit.xml" "$@") \
        > "$phase/output.log" 2>&1 || rc=$?
    cat "$phase/output.log"
    printf '%s_EXIT=%s\n' "$name" "$rc"
}

focus=(
    tests/test_daemon.py::test_missing_metrics_do_not_supply_a_fresh_traffic_sample
    tests/test_usage.py::test_meter_distinguishes_a_missing_snapshot_from_an_empty_snapshot
)
run_phase parent BASELINE 120s "${focus[@]}"
run_phase candidate CONTRACTS 120s "${focus[@]}"
run_phase candidate REGRESSION 600s tests/test_daemon.py tests/test_usage.py \
    tests/test_metrics.py tests/test_xray_poll_baseline.py
run_phase candidate FREEPOOL 420s tests/test_freepool_traffic.py tests/test_speed.py
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Подтверждены коммит ТЗ, SHA-256 бандла, кандидат и его родитель. |
| `BASELINE` | На родителе ожидаются четыре отказа по проверяемому поведению. Watchdog оставляет старые метрики. Три варианта отсутствующей или некорректной секции счётчиков дают 125 байт вместо 25. Удаление outbound и сброс счётчика проходят. |
| `CONTRACTS` | Проходят все шесть сценариев. При недоступных метриках API по-прежнему подтверждает доступность Xray, неудачная E2E-проба учитывается, а повторное чтение трафика без начального отсчёта пропускается. При возвращении данных учёт добавляет фактический прирост. Пустая карта и сброс счётчика проходят отдельно. |
| `REGRESSION`, `FREEPOOL` | Сохраняются результаты watchdog, шести ранее принятых сценариев опроса и учёта трафика. Укажите числа и причины пропусков. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_p2-xray-metrics-gap.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и бандла, ОС, версии Python и pytest, исходы фаз, коды возврата, счётчики и первую обезличенную ошибку. В фазе BASELINE перечислите упавшие проверки и подтвердите ожидаемую причину по каждой. Логи и JUnit сохраните на ThinkCentre в закрытом каталоге.
