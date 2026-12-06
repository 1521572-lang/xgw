# ThinkCentre · R-20 · формат метрик Xray

Flash через DeepSeek Harness проверяет обработку снимка `/debug/vars` на ThinkCentre с Ubuntu 24.04 LTS. Запускайте обычным пользователем во временном дереве. Обе фазы используют тестовые данные и временные файлы. Службы шлюза и рабочий процесс Xray остаются за пределами проверки. Для автоматического запуска нужна регистрация рецептуры R-20 на ThinkCentre. [Отчёт R-26](https://github.com/1521572-lang/xgw/blob/29817dd5a3741b17e47d39059e3796c0f7428320/docs/reports/2026-12-06T1708Z_r26-monitor-locale.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r20-metrics-schema-2026-12-06-26a8bc2a |
| Кандидат | 26a8bc2acbbac90bdccdcd51cbffac7fc79fb3db |
| Родитель · R-26 | 69a32be1c740d70603d966fcb85cebf7ebebc275 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r20-metrics-20261206 |
| SHA-256 бандла | 9740efd4a6cbb86ea5a869bd33b3f835ed7710f14cf9020aa21fe688877aff8f |

[Бандл](artifacts/xgw-r20-metrics-schema.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest. При проблеме с закреплением опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`. Остальные фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then echo 'Run the R-20 checks as an unprivileged user' >&2; exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r20.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=26a8bc2acbbac90bdccdcd51cbffac7fc79fb3db
parent=69a32be1c740d70603d966fcb85cebf7ebebc275
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r20-metrics-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R20-METRICS-SCHEMA-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r20-metrics-schema.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 9740efd4a6cbb86ea5a869bd33b3f835ed7710f14cf9020aa21fe688877aff8f "$work/code.bundle" | sha256sum --strict -c -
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
run_phase REGRESSION 360s tests/test_speed.py tests/test_daemon.py tests/test_diag.py \
    tests/test_desync_route_evidence.py
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Коммит ТЗ в истории ветки, SHA-256 бандла совпадает, Git подтверждает кандидата и родителя. |
| `CONTRACTS` | Снимки `null`, массив и число отвергаются. Некорректная задержка пропускается, остальные записи разбираются. `alive` засчитывается для JSON `true`. Числовые задержки и среднее сохраняют единицы. В трафик входят целочисленные неотрицательные `uplink` и `downlink` выходов `proxy-*`. |
| `REGRESSION` | Проходят тесты скорости, демона, диагностики и свидетельств маршрута. Укажите счётчики и причины пропусков. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r20-metrics-schema.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версию Python, исходы `PIN`, `CONTRACTS`, `REGRESSION`, коды возврата, длительность, число прошедших тестов, причины пропусков и первую обезличенную ошибку. JUnit сохраните на ThinkCentre.
