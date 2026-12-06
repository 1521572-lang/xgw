# ThinkCentre · R-25 · теги и порты проверок в генераторе

Flash через DeepSeek Harness проверяет первый этап декомпозиции генератора Xray на ThinkCentre с Ubuntu 24.04 LTS. Сборка сведений о тегах, ролях и портах проб выделена в отдельную функцию. Проверка выполняется без привилегий на фикстурах и во временном дереве. Для автоматического запуска нужна регистрация рецептуры R-25 на ThinkCentre. [Отчёт R‑24](https://github.com/1521572-lang/xgw/blob/5531c7cb2a7b7b21b18a8ebf1500958020238ce9/docs/reports/2026-12-06T1624Z_r24-config-reload.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r25-probe-metadata-2026-12-06-d7ad21e4 |
| Кандидат | d7ad21e47a20dea9b8b02bb41d64b854105dd0fb |
| Родитель · принятый R-24 | f277a2b7553662d49c70dbc8dc96996bcbe479a1 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r25-probe-metadata-20261206 |
| SHA-256 бандла | 63f1f4734d29f6adc5d4acdd6aafc14f549fb1a09e540e5661515e691917c44b |

[Бандл](artifacts/xgw-r25-probe-metadata.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest. При проблеме с закреплением опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then echo 'Run the R-25 tests as an unprivileged user' >&2; exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r25.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=d7ad21e47a20dea9b8b02bb41d64b854105dd0fb
parent=f277a2b7553662d49c70dbc8dc96996bcbe479a1
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r25-probe-metadata-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R25-PROBE-METADATA-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r25-probe-metadata.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 63f1f4734d29f6adc5d4acdd6aafc14f549fb1a09e540e5661515e691917c44b "$work/code.bundle" | sha256sum --strict -c -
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
run_phase CONTRACTS 90s tests/test_generator.py \
    -k "full_config_golden or tags_stable or distinct_probe_tags or probe_ports"
run_phase REGRESSION 600s tests/test_generator.py tests/test_engine.py tests/test_freepool_traffic.py
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Коммит ТЗ в истории ветки, SHA-256 бандла совпадает, Git подтверждает кандидата и родителя. |
| `CONTRACTS` | Собранная конфигурация совпадает с эталоном. При совпавших префиксах тегов участник, запасной и сервер пула получают отдельные порты. Дубликат из подписки исключён из пула. Сохраняются рабочие порты прежних тегов, зарезервированные порты пропускаются. |
| `REGRESSION` | Проходят тесты генератора, сборки и FreePool. Укажите счётчики и причины пропусков. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r25-probe-metadata.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версию Python, исходы `PIN`, `CONTRACTS`, `REGRESSION`, коды возврата, длительность, число прошедших тестов, причины пропусков и первую обезличенную ошибку. JUnit сохраните на ThinkCentre.
