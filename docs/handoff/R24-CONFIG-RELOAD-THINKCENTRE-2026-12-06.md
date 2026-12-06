# ThinkCentre · R-24 · перечитывание настроек демоном

Flash через DeepSeek Harness проверяет жизненный цикл `xgw run` на ThinkCentre с Ubuntu 24.04 LTS. Прогон проходит без привилегий, с временными конфигами, тестовой панелью на loopback и подставными Xray и сетевыми командами. Автоматический запуск требует регистрации рецептуры R-24 на ThinkCentre. [Задание родительского кандидата R-23](./R23-TOML-LAYOUT-THINKCENTRE-2026-12-06.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r24-config-reload-2026-12-06-f277a2b7 |
| Кандидат | f277a2b7553662d49c70dbc8dc96996bcbe479a1 |
| Родитель R-23 | 9d2e4276e9b441bc24121b4e5ec088b4217c1449 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r24-config-reload-20261206 |
| SHA-256 бандла | 762ab0c79205ae198c059dcc358beac43ae3237ccc7bfe771f218393df0ef9b7 |

[Бандл](artifacts/xgw-r24-config-reload.bundle)

## Закрепление и запуск

После приёмки R-23 задайте из полного клона XGW `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest. При проблеме с закреплением опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then echo 'Run the R-24 tests as an unprivileged user' >&2; exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r24.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=f277a2b7553662d49c70dbc8dc96996bcbe479a1
parent=9d2e4276e9b441bc24121b4e5ec088b4217c1449
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r24-config-reload-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R24-CONFIG-RELOAD-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r24-config-reload.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 762ab0c79205ae198c059dcc358beac43ae3237ccc7bfe771f218393df0ef9b7 "$work/code.bundle" | sha256sum --strict -c -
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
run_phase RELOAD 90s tests/test_ops.py \
    -k "atomic_config_replacement or rereads_changed_config or keeps_it_across_reloads or reload_keeps_the_old_rules"
run_phase REGRESSION 600s tests/test_ops.py tests/test_daemon.py tests/test_daemon_main.py
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Коммит ТЗ в истории ветки, SHA-256 бандла совпадает, Git подтверждает кандидата и родителя. |
| `RELOAD` | Четыре выбранных теста проходят. Атомарная замена с прежней меткой времени обнаруживается, повторная замена во время чтения подхватывается в следующем цикле, а ошибка TOML сохраняет последние корректные настройки. После исправления принимается новое значение. Ожидаемая последовательность значений `max_members` — `2 → 3 → 3 → 4`. Проверки штатной смены TOML, сохранения панели и ожидания согласованных правил также проходят. |
| `REGRESSION` | Проходят тесты CLI и жизненного цикла демона. Приведите счётчики и причины пропусков. Зависимые от root или живого ядра сценарии укажите отдельно. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r24-config-reload.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версию Python, исходы `PIN`, `RELOAD`, `REGRESSION`, последовательность состояний, коды возврата, длительность, число прошедших тестов, причины пропусков и первую обезличенную ошибку. JUnit сохраните на ThinkCentre.
