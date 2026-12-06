# ThinkCentre · R-26 · локаль и формат событий сетевых мониторов

Flash через DeepSeek Harness проверяет читателей `ip`, `nft` и `busctl` на ThinkCentre с Ubuntu 24.04 LTS. Первая фаза использует фикстуры. Во второй нативные команды работают с тестовым интерфейсом и таблицей внутри отдельных пространств имён. Запускайте обычным пользователем. Для автоматического запуска нужна регистрация рецептуры R-26 на ThinkCentre. [Отчёт R‑25](https://github.com/1521572-lang/xgw/blob/fbbac980b646d498ee33648bf9857a9567939c7e/docs/reports/2026-12-06T1648Z_r25-probe-metadata.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r26-monitor-locale-2026-12-06-69a32be1 |
| Кандидат | 69a32be1c740d70603d966fcb85cebf7ebebc275 |
| Родитель · принятый R-25 | d7ad21e47a20dea9b8b02bb41d64b854105dd0fb |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r26-monitor-locale-20261206 |
| SHA-256 бандла | 728d12d498487349c747c97432a97cd587310f77f20d3f24339b81938da07421 |

[Бандл](artifacts/xgw-r26-monitor-locale.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest. При проблеме с закреплением опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then echo 'Run the R-26 tests as an unprivileged user' >&2; exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r26.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=69a32be1c740d70603d966fcb85cebf7ebebc275
parent=d7ad21e47a20dea9b8b02bb41d64b854105dd0fb
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r26-monitor-locale-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R26-MONITOR-LOCALE-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r26-monitor-locale.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 728d12d498487349c747c97432a97cd587310f77f20d3f24339b81938da07421 "$work/code.bundle" | sha256sum --strict -c -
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
    env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
        XGW_ROOT="$phase/root" PYTHONPATH="$work/src/src:$work/src/tests" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 3s "$budget" "$TEST_PY" -B -m pytest \
        -o addopts= -p no:cacheprovider -q -rs --tb=short --basetemp "$phase/pt" \
        --junitxml "$phase/junit.xml" "$@" || rc=$?
    printf '%s_EXIT=%s\n' "$name" "$rc"
}
run_phase CONTRACTS 240s tests/test_events.py tests/test_net.py \
    -k "not test_monitor_events_arrive_while_process_runs"

npath=/usr/sbin:/usr/bin:/sbin:/bin
env -i PATH="$npath" LANG=C.UTF-8 ip -Version || :
env -i PATH="$npath" LANG=C.UTF-8 nft --version || :
env -i PATH="$npath" LANG=C.UTF-8 busctl --version | sed -n '1p' || :
phase="$work/native"
mkdir -p "$phase/home" "$phase/tmp"
if env -i PATH="$npath" sh -c 'for tool in unshare nsenter ip nft; do command -v "$tool" >/dev/null || exit 1; done' \
    && env -i PATH="$npath" timeout 10s unshare --user --map-root-user --net -- true; then
    rc=0
    env -i PATH="$npath" LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
        XGW_ROOT="$phase/root" PYTHONPATH="$work/src/src:$work/src/tests" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 3s 90s \
        unshare --user --map-root-user --net -- "$TEST_PY" -B -m pytest \
        -o addopts= -p no:cacheprovider -q -rs -s --tb=short --basetemp "$phase/pt" \
        --junitxml "$phase/junit.xml" \
        tests/test_events.py::test_monitor_events_arrive_while_process_runs || rc=$?
    printf 'NATIVE_EXIT=%s\n' "$rc"
else
    printf 'NATIVE=BLOCKED (tools or isolated user/network namespace unavailable)\n'
fi
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Коммит ТЗ в истории ветки, SHA-256 бандла совпадает, Git подтверждает кандидата и родителя. |
| `CONTRACTS` | Все три монитора запускаются с `LC_ALL=C.UTF-8`, `LANGUAGE=C` и чтением UTF-8. Локаль родительского процесса сохраняется. Проверка событий сети, правил и сна проходит. Сигнал с некорректным полем `payload` отвергается. |
| `NATIVE` | Запишите версии `ip`, `nft` и `busctl`. Для `ip` и `nft` четыре события создания и удаления поступают в течение секунды при работающих мониторах. Проверьте разбор каждого и добавьте обезличенные строки из опыта. Если создание изолированных пространств запрещено или нужная утилита отсутствует, укажите `BLOCKED` с причиной. Формат `busctl` проверяется на фикстуре. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r26-monitor-locale.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версии Python и утилит, исходы `PIN`, `CONTRACTS`, `NATIVE`, счётчики, длительность и первую обезличенную ошибку. В примерах замените MAC-адреса и числовые идентификаторы, сохранив структуру вывода. JUnit сохраните на ThinkCentre.
