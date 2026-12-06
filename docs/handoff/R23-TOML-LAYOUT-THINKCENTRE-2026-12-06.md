# ThinkCentre · R-23 · сохранение оформления config.toml при миграции

Flash через DeepSeek Harness проверяет миграцию пользовательского TOML установщиком XGW на ThinkCentre с Ubuntu 24.04 LTS. При комментировании устаревших ключей сохраняются окончания строк, отступы, комментарии и многострочные значения. Прогон выполняется непривилегированным пользователем с временным деревом и подставными системными командами. Для автоматического запуска нужна регистрация рецептуры R-23 на ThinkCentre. [Отчёт R‑15](https://github.com/1521572-lang/xgw/blob/21482ea36fa7d510285a2bebcc7647439bd5a696/docs/reports/2026-12-06T1542Z_r15-umask-contracts.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r23-toml-layout-2026-12-06-9d2e4276 |
| Кандидат | 9d2e4276e9b441bc24121b4e5ec088b4217c1449 |
| Родитель · принятый R-15 | 0355f30e144764fab4eb8a0001c2dac8baa8bf73 |
| Отчёт R-15 | 21482ea36fa7d510285a2bebcc7647439bd5a696 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r23-toml-layout-20261206 |
| SHA-256 бандла | 199b49555bb7241256602c4afe8a912f94dafd62b416dab160da4ab907b6d466 |

[Бандл](artifacts/xgw-r23-toml-layout.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями XGW. При проблеме с закреплением опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then echo "Run the R-23 tests as an unprivileged user" >&2; exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r23.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=9d2e4276e9b441bc24121b4e5ec088b4217c1449
parent=0355f30e144764fab4eb8a0001c2dac8baa8bf73
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r23-toml-layout-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R23-TOML-LAYOUT-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r23-toml-layout.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 199b49555bb7241256602c4afe8a912f94dafd62b416dab160da4ab907b6d466 "$work/code.bundle" | sha256sum --strict -c -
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
run_phase MIGRATION 90s tests/test_config.py tests/test_install.py \
    -k "tidy_config or lines_that_mean_nothing or lines_stay_when_they_cannot"
run_phase REGRESSION 600s tests/test_config.py tests/test_install.py tests/test_ops.py
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Коммит ТЗ в истории ветки, SHA-256 бандла совпал, Git подтвердил кандидата и родителя. |
| `MIGRATION` | При LF и CRLF меняется только устаревшая строка. Отступ и встроенный комментарий сохранены, корректный многострочный текст читается, права файла `0600`, повтор ничего не записывает. Неподдерживаемая многострочная запись устаревшего ключа и файл с ошибкой UTF-8 побайтно сохраняются. Ожидается семь успешных тестов и ноль пропусков. |
| `REGRESSION` | Контракты конфигурации, установки и CLI проходят. Укажите число успешных тестов и причины пропусков. Сценарий CLI, требующий root, отмечается отдельно. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r23-toml-layout.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версию Python, исходы `PIN`, `MIGRATION`, `REGRESSION`, коды, длительность, число прошедших тестов, причины пропусков и первую обезличенную ошибку. JUnit сохраните на ThinkCentre.
