# ThinkCentre · R-15 · прямой запуск тестов при umask 002 и 077

Flash через DeepSeek Harness сверяет права файлов и воспроизводимость прямого запуска pytest на ThinkCentre с Ubuntu 24.04 LTS. В каждом подзапуске своя маска и своё временное дерево. Расширенный тест атомарной записи проверяет создание файла с `0640` и замену с `0600` при обеих масках. Запуск непривилегированный. Для автоматического запуска нужна регистрация рецептуры R-15 на ThinkCentre. [Отчёт R‑21](https://github.com/1521572-lang/xgw/blob/6d4e5b6861d70da90e1a8d4c69a2e5e10668d049/docs/reports/2026-12-06T1434Z_r21-qt-plain-text.md) · [Замеры R‑13/R‑14](https://github.com/1521572-lang/xgw/blob/905402c42b719b5135eb7f6587a3b9c939d974dc/docs/reports/2026-12-06T1234Z_r13-r14-apply-storage.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r15-umask-contracts-2026-12-06-0355f30e |
| Кандидат | 0355f30e144764fab4eb8a0001c2dac8baa8bf73 |
| Родитель · принятый R-21 | c5512564a7db6ed5501fe625a167f019b3de9984 |
| Отчёт R-21 | 6d4e5b6861d70da90e1a8d4c69a2e5e10668d049 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r15-umask-contracts-20261206 |
| SHA-256 бандла | 13ce1fb0593a74b398810d0f64a8fd6bb59cf259b8b216da5f8beac21a279f61 |

[Бандл](artifacts/xgw-r15-umask-contracts.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями XGW. При проблеме с закреплением опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then echo "Run the R-15 tests as an unprivileged user" >&2; exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r15.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=0355f30e144764fab4eb8a0001c2dac8baa8bf73
parent=c5512564a7db6ed5501fe625a167f019b3de9984
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r15-umask-contracts-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R15-UMASK-CONTRACTS-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r15-umask-contracts.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 13ce1fb0593a74b398810d0f64a8fd6bb59cf259b8b216da5f8beac21a279f61 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
cd "$work/src"
for mask in 002 077; do
    phase="$work/mask-$mask"
    mkdir -p "$phase/home" "$phase/tmp"
    rc=0
    (
        umask "$mask"
        printf 'UMASK=%s\n' "$(umask)"
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
            XGW_ROOT="$phase/root" PYTHONPATH="$work/src/src:$work/src/tests" \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 3s 180s "$TEST_PY" -B -m pytest \
            -o addopts= -p no:cacheprovider -q -rs --tb=short --basetemp "$phase/pt" \
            --junitxml "$phase/junit.xml" tests/test_paths.py tests/test_applier.py \
            tests/test_desync_worker.py tests/test_desync_event_socket.py tests/test_desync_standalone.py
    ) || rc=$?
    printf 'UMASK_%s_EXIT=%s\n' "$mask" "$rc"
done
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Коммит ТЗ в истории ветки, SHA-256 бандла совпал, Git подтвердил кандидата и родителя. |
| `UMASK_002` и `UMASK_077` | Для каждой наследуемой маски отдельный прямой запуск завершается с кодом 0. Оба варианта целевого теста `test_atomic_write_sets_mode` проходят и подтверждают создание с `0640`, замену с `0600` и новое содержимое. Сверьте фактическую маску, счётчики и причины пропусков. Базовая линия WSL на кандидате — 97 успешных тестов и четыре ожидаемых пропуска в каждом запуске. Четыре пропуска относятся к проверке настоящего владельца в отдельной root-фикстуре, уже выполненной в R-33. [Отчёт R‑33](https://github.com/1521572-lang/xgw/blob/9ac210ca4315688ce4896346fb7be73ab209c138/docs/reports/2026-12-05T204800Z_r33-standalone-contracts.md) |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r15-umask-contracts.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версию Python, исходы `PIN`, `UMASK_002`, `UMASK_077`, коды, длительность, число прошедших тестов, причины пропусков и первую обезличенную ошибку. JUnit сохраните на ThinkCentre.
