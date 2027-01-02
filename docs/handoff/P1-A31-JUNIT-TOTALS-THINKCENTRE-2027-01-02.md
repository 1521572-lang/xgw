# P1 · A31-P1.4 · Сверка итогов JUnit по группам

**Flash · `p1-a31-junit-totals-2027-01-02-7dfd16c0` · 2 января 2027 года.** Сверьте XML в общем обработчике, release_ci_summary и release_ci_evidence. На родителе обработчик доверяет сумме errors и failures вложенных testsuite. Возможны три расхождения. Ошибка сбора указана только в testsuites. Две соседние группы компенсируют неверные счётчики друг друга. Корректная ошибка повторно учтена в родителе и дочерней группе. Отдельно проверьте вложенные testsuites, неоднозначный исход и сохранение отказов при неполном отчёте. Ожидается один проход и одна пара MD/JSON.

На хосте только Git, проверка SHA, подготовка и передача входов на Data, управление готовой VM и публикация результата. Все прогоны только у Flash в одноразовой Ubuntu 24.04 amd64, без сети с момента запуска, `-nic none`, обычный пользователь, без sudo, установки, изменений хоста и CI. Рабочий шлюз, реальные службы, DNS, внешние API, подписки, GUI, Android и сборки исключены. Только синтетические данные. Проверка публикации имитирует gh. При нарушении целостности или изоляции остановитесь до исполнения. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Code / parent | `7dfd16c011e2a58ac7de55294a03dbfc894a8ea8` / `411a0b1927332282c16768d0599fcb4f80cac8bc` |
| Ref | `refs/heads/codex/a31-junit-totals-20270102` |
| Бандл | `docs/handoff/artifacts/xgw-p1-a31-junit-totals.bundle`, SHA-256 `8d261e690b17f455777c29919cc1baef1a95286715dd4877daa8a8e91589ec18` |
| Предыдущий отчёт / план | `cad74d9f01eb054bd76343caa56601b2cb334c91` / `a2f1c752aca65cf660ca27f3ed1bba828b5754e5` |
| SHA-256 MD / JSON | `d154486eaa371a9cbd1a78dff4ec273927c67e949625603cd15ee2221d463100` / `bc3e6bcd2ae6f075ac5f5b1bfc0961204b7a24b9ef7ccca2a94ea4217c62d6b3` |
| Предыдущее ТЗ / SHA-256 | `d3b4636866ce562185ace1c2bc788521fd402e98` / `81c4ec28fd207e7aa4ef7526937146d28babf8a1def8dbf35caf578e0fa295b0` |
| Прежний бандл / коммит | `acc04798708a9baa2b4a5d61027cf7b19b9d1981ca7cda9827a34e50a5a4c8d6` / `d3b4636866ce562185ace1c2bc788521fd402e98` |
| Два архива · SHA-256 | parent.tar `bccbba4f8183b54f08b13bed0057a7a2ac260af066edbcf0038406967d18176a`, candidate.tar `140d6900276ab2481d3aeb71217be5e03062a80fcab6a077a81f10a64cff0219` |
| Четыре изменения / 198 входных путей | `ee8b4928dd4ed54a78be670193b8b73f96af2f4b937e9c8695a9043975e90bdc` / `6a6b88e504a07827d8a5fc0aea77d46abc637f261f7c83e7bd19abd9696ba3c2` |
| SHA-256 ведомости четырёх входов | `9cf9b871fc314dc9ad779eb8b88fdb3b321b8f90bbf3cd5c5f5b84dff50d4a83` |

## A. Привязка и передача

В полной копии репозитория запишите TASK_SHA и TASK_SHA256 из первых строк опубликованного NEXT_STEP. Сначала `xgw-project --paths`. Если Data недоступен или нет места для VM, укажите BLOCKED и остановитесь. На хосте в Bash используйте один сеанс. Входы и рабочий диск VM остаются в выделенном каталоге. При расхождении Git, хешей или путей сразу остановитесь. Не переносите в VM историю репозитория, токены и настройки машины.

~~~bash
set -euo pipefail
umask 077
launcher="$HOME/.local/bin/xgw-project"
work=$("$launcher" --new-work "junit-7dfd16c0-$(date -u +%Y%m%dT%H%M%SZ)-$$")
"$launcher" bash -s -- "$work" "${TASK_SHA:?}" "${TASK_SHA256:?}" <<'HOST'
set -euo pipefail
umask 077
work=$1
task=$2
[[ $EUID != 0 && $task =~ ^[0-9a-f]{40}$ && $3 =~ ^[0-9a-f]{64}$ ]]
test "$work" -ef "$XGW_WORK_ROOT/${work##*/}"
test "$(stat -c %d "$work")" = "$(stat -c %d "$XGW_DATA_ROOT")"
test "$(stat -c %d "$TMPDIR")" = "$(stat -c %d "$XGW_DATA_ROOT")"
export TMPDIR="$work" TMP="$work" TEMP="$work"
input="$work/input"
mkdir -m 700 "$input"
candidate=7dfd16c011e2a58ac7de55294a03dbfc894a8ea8
parent=411a0b1927332282c16768d0599fcb4f80cac8bc
ref=refs/heads/codex/a31-junit-totals-20270102
prior=refs/heads/codex/a31-ci-coverage-reports-20270102
dr=refs/heads/docs/thinkcentre-updates
card=docs/handoff/P1-A31-JUNIT-TOTALS-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-junit-totals.bundle
git -c http.version=HTTP/1.1 fetch --no-tags --no-auto-maintenance origin \
    "$ref" "$prior" "$dr:refs/remotes/origin/docs/thinkcentre-updates"
docs=$(git rev-parse origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
test "$(git rev-parse "$task^")" = cad74d9f01eb054bd76343caa56601b2cb334c91
test "$(git rev-parse "$task^^")" = a2f1c752aca65cf660ca27f3ed1bba828b5754e5
test "$(git rev-parse "$task^^^")" = d3b4636866ce562185ace1c2bc788521fd402e98
git show "$docs:docs/handoff/NEXT_STEP.md" >"$work/current"
head -n 8 "$work/current" | grep -Fq 'p1-a31-junit-totals-2027-01-02-7dfd16c0'
grep -Fq "$task" "$work/current"
grep -Fq "$3" "$work/current"
pin() {
    git show "$1:$2" | sha256sum | grep -Fx "$3  -"
}
pin "$task" "$card" "$3"
pin cad74d9f01eb054bd76343caa56601b2cb334c91 docs/reports/p1-a31-coverage-reports-2027-01-02-411a0b19.md d154486eaa371a9cbd1a78dff4ec273927c67e949625603cd15ee2221d463100
pin cad74d9f01eb054bd76343caa56601b2cb334c91 docs/reports/p1-a31-coverage-reports-2027-01-02-411a0b19.json bc3e6bcd2ae6f075ac5f5b1bfc0961204b7a24b9ef7ccca2a94ea4217c62d6b3
pin d3b4636866ce562185ace1c2bc788521fd402e98 docs/handoff/P1-A31-COVERAGE-REPORTS-THINKCENTRE-2027-01-02.md 81c4ec28fd207e7aa4ef7526937146d28babf8a1def8dbf35caf578e0fa295b0
pin d3b4636866ce562185ace1c2bc788521fd402e98 docs/handoff/artifacts/xgw-p1-a31-coverage-reports.bundle acc04798708a9baa2b4a5d61027cf7b19b9d1981ca7cda9827a34e50a5a4c8d6
pin 8da05bff1194c9848738e40cbf7358c0c1fd0100 docs/handoff/P1-A31-SINGBOX-GO-META-THINKCENTRE-2027-01-02.md 11b444c0ceaa2643fc4e1a8454d357e1c9da99ea4132104539c38251e3ee16d3
git show "$task:$bundle" >"$work/ci.bundle"
printf '%s  %s\n' 8d261e690b17f455777c29919cc1baef1a95286715dd4877daa8a8e91589ec18 "$work/ci.bundle" | sha256sum --strict -c -
git bundle verify "$work/ci.bundle"
test "$(git bundle list-heads "$work/ci.bundle")" = "$candidate $ref"
git fetch --no-tags --no-auto-maintenance "$work/ci.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$candidate"
test "$(git rev-parse "$candidate^")" = "$parent"
test "$(git rev-parse "$parent^")" = 476af1e2b927544ec6ec71856aecf67a229aa23f
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" "$prior" "$dr" >"$work/refs"
printf '%s\t%s\n' "$candidate" "$ref" "$parent" "$prior" "$docs" "$dr" >"$work/expected"
while IFS= read -r line; do grep -Fx "$line" "$work/refs"; done <"$work/expected"
git diff --name-only "$parent" "$candidate" >"$input/changed"
git diff --exit-code "$parent" "$candidate" -- src vpn_ui packaging .github tests/run_unit_ci.sh
paths=(docs/helpers/acceptance_test_gate.py docs/helpers/release_ci_evidence.py docs/helpers/release_ci_summary.py packaging/verify_release.py pyproject.toml tests/conftest.py tests/test_acceptance_gate.py tests/test_release_ci_evidence.py tests/test_release_ci_summary.py tests/test_release_provenance.py src/xgw)
git ls-tree -r --name-only "$candidate" -- "${paths[@]}" >"$input/paths"
git ls-tree -r --name-only "$parent" -- "${paths[@]}" >"$work/oldpaths"
cmp "$work/oldpaths" "$input/paths"
test "$(wc -l < "$input/changed")" -eq 4
test "$(wc -l < "$input/paths")" -eq 198
git -c tar.umask=0002 archive --format=tar -o "$input/parent.tar" "$parent" "${paths[@]}"
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$candidate" "${paths[@]}"
cd "$input"
cat >SHA256SUMS <<'INPUT'
bccbba4f8183b54f08b13bed0057a7a2ac260af066edbcf0038406967d18176a  parent.tar
140d6900276ab2481d3aeb71217be5e03062a80fcab6a077a81f10a64cff0219  candidate.tar
ee8b4928dd4ed54a78be670193b8b73f96af2f4b937e9c8695a9043975e90bdc  changed
6a6b88e504a07827d8a5fc0aea77d46abc637f261f7c83e7bd19abd9696ba3c2  paths
INPUT
printf '%s  SHA256SUMS\n' 9cf9b871fc314dc9ad779eb8b88fdb3b321b8f90bbf3cd5c5f5b84dff50d4a83 | sha256sum --strict -c -
sha256sum --strict -c SHA256SUMS
printf 'PIN=PASS DOCS=%s\n' "$docs"
HOST
~~~

Запускайте управление VM через `"$launcher"`. Используйте `"$work"` для временных дисков, журналов и возврата файлов. Сверьте SHA исходного образа до и после. Передайте только input на носителе ro и отдельный пустой том для результата. Не подключайте домашний каталог или диск Data гостю целиком.

## B. Внутри автономной VM

В обычной сессии Bash укажите XGW_INPUT_DIR и XGW_RESULT_DIR. При наличии укажите абсолютные пути XGW_TEST_PY и XGW_RUFF. Используйте готовый Python 3.11+ и pytest. Сохраняйте путь venv без разыменования. Все проверки ведите в чистых деревьях. При отсутствии зависимости отметьте только связанные фазы BLOCKED. Ruff допускается только локальная версия из tests/requirements-ci.txt (0.17.5). Его отсутствие сохраните в LINT отдельно.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $(ls /sys/class/net) == lo ]]
input=$(realpath -e "${XGW_INPUT_DIR:?}")
result=$(realpath -e "${XGW_RESULT_DIR:?}")
findmnt -no OPTIONS -T "$input" | tr , '\n' | grep -Fx ro
test "$(stat -c %d "$input")" != "$(stat -c %d "$result")"
test -z "$(find "$result" -mindepth 1 -maxdepth 1 ! -name lost+found -print -quit)"
cd "$input"
printf '%s  SHA256SUMS\n' 9cf9b871fc314dc9ad779eb8b88fdb3b321b8f90bbf3cd5c5f5b84dff50d4a83 | sha256sum --strict -c -
sha256sum --strict -c SHA256SUMS
root=$(mktemp -d /var/tmp/xgw-junit.XXXXXXXX)
out="$result/junit-totals"
mkdir -m 700 "$out" "$root"/{home,tmp,run,root,parent,candidate}
for tree in parent candidate; do
    tar -xf "$input/$tree.tar" -C "$root/$tree"
    (cd "$root/$tree" && find . -type f -printf '%P\n' | LC_ALL=C sort) >"$root/$tree.paths"
    cmp "$input/paths" "$root/$tree.paths"
done
test_py=${XGW_TEST_PY:-"$HOME/dns-env/bin/python"}
ruff=${XGW_RUFF:-"${test_py%/*}/ruff"}
[[ $test_py == /* && -x $test_py ]]
export HOME="$root/home" TMPDIR="$root/tmp" XDG_RUNTIME_DIR="$root/run" XGW_ROOT="$root/root"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 QT_QPA_PLATFORM=offscreen
export PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1
unset PYTHONHOME PYTHONPATH PYTEST_ADDOPTS PYTEST_PLUGINS COVERAGE_PROCESS_START
focus=(tests/test_acceptance_gate.py tests/test_release_ci_evidence.py tests/test_release_ci_summary.py)
only='test_junit_totals or test_junit_leaf_requires_its_own_fault_counter or test_junit_declared_counts_are_unsigned_decimal'
repro='test_junit_totals'
phase() {
    local tag=$1 rc=0
    shift
    "$@" >"$root/$tag.log" 2>&1 || rc=$?
    printf '%s %s\n' "$tag" "$rc" >>"$out/phases"
}
for testfile in "${focus[@]}"; do
    cp "$root/candidate/$testfile" "$root/parent/$testfile"
done
cd "$root/parent"
export PYTHONPATH="$PWD:$PWD/src"
phase REPRO "$test_py" -B -m pytest -q -p no:cacheprovider --tb=short \
    --junitxml="$root/REPRO.xml" -k "$repro" "${focus[@]}"
cd "$root/candidate"
export PYTHONPATH="$PWD:$PWD/src"
phase FOCUS "$test_py" -B -m pytest -q -p no:cacheprovider --tb=short \
    --junitxml="$root/FOCUS.xml" -k "$only" "${focus[@]}"
phase REGRESSION "$test_py" -B -m pytest -q -p no:cacheprovider --tb=short \
    --junitxml="$root/REGRESSION.xml" -k "not ($only)" tests/test_acceptance_gate.py tests/test_release_ci_summary.py tests/test_release_ci_evidence.py tests/test_release_provenance.py
if [[ $ruff == /* && -x $ruff && $("$ruff" --version) == 'ruff 0.17.5' ]]; then
    phase LINT "$ruff" check --no-cache docs/helpers/acceptance_test_gate.py tests/test_acceptance_gate.py tests/test_release_ci_evidence.py tests/test_release_ci_summary.py
else
    printf '%s\n' 'LINT BLOCKED' >>"$out/phases"
fi
(cd "$root" && sha256sum -- *.log *.xml) >"$out/logs.sha256"
cat "$out/phases"
~~~

В случае сбоя не заменяйте JUnit искусственным результатом. Запишите по фазам первые ошибки и дайте завершиться остальным независимым проверкам.

- **REPRO**. Код родителя `411a0b1927332282c16768d0599fcb4f80cac8bc` с тремя тестовыми файлами кандидата. По фильтру `test_junit_totals` должно быть 10 целевых падений с rc=1. Родитель принимает две ложные декларации errors/failures в корневом testsuites и две перестановки между соседями, отклоняет один корректный вложенный отчёт с двумя типами отказа, пропускает два ошибочных промежуточных счётчика tests/skipped и повторный skipped в одном случае. Evidence и summary на согласованных положительных данных с одной ошибкой только в итогах возвращают 0 вместо 2. Сверьте каждую из десяти причин. Ошибка импорта, отсутствие XML, коллекция без случаев и постороннее падение не воспроизводят дефект.
- **FOCUS**. 14/14 на кандидате, без пропусков. Десять идентификаторов REPRO входят в FOCUS. Ещё четыре проверки подтверждают отказ при отсутствующем локальном errors или failures для прямого сбоя и при значениях -1 и 0_0. Для совпадающих вложенных итогов ровно три идентификатора с исходами error, skipped, failure. Перестановка между соседями должна отклоняться при правильной общей сумме. Для противоречивого JUnit обе команды завершаются с rc=2, ok=false. У evidence ожидается `invalid_ci_evidence`, у summary — `invalid_or_inconsistent_release_reports`. Не включайте в отчёт строки и имена реальных тестов пользователя.
- **REGRESSION**. Остальные 126/126 проверок четырёх модулей без пропусков. По файлам test_acceptance_gate 20, test_release_ci_summary 47, test_release_ci_evidence 38, test_release_provenance 21. Сравните пары classname и name. На кандидате в сумме 140 уникальных случаев, пересечений FOCUS с REGRESSION нет. Сверьте нормализацию сообщения и подписи сбоя, дубликаты, непредставленные исходы, контроль исходного JUnit и фокусных XML, хеши входов, прежние группы Qt, точные пороги покрытия 85/80 и проверку .sha256 перед gh на подменах. Для ранее принятой матрицы оба интерфейса дают 0 на границе и 2 ниже любого порога. Случай со сбоем JUnit и низким покрытием сохраняет обе причины. Общий контракт XML изменён, поэтому прежние случаи входят в эту регрессию. Полные Unit, Qt, Node и Actions пропустите.
- **LINT**. Нужен отдельный итог для четырёх изменённых путей. Известное отсутствие Ruff оставляет LINT=BLOCKED. Не скачивайте инструмент. Итог по исправлению PASS возможен при BLOCKED только в LINT, если остальные обязательные фазы прошли. При подтверждённом расхождении укажите FAIL, при недоступности VM или входа BLOCKED. При ошибке целостности прекратите выполнение.

## C. Передача

Запишите в `$out/summary` фактические счётчики, причины, коды возврата и UTC. Добавьте ведомости в одноразовой VM.

~~~bash
cd "$out"
sha256sum phases logs.sha256 summary >SHA256SUMS
sha256sum --strict -c SHA256SUMS
sha256sum SHA256SUMS >SHA256SUMS.sha256
sha256sum --strict -c SHA256SUMS.sha256
~~~

Штатно выключите VM. Зафиксируйте QEMU_RC, проверку диска, прежний SHA основного образа и сверку ведомостей после переноса. Сохраните локально логи и JUnit. Удалите только собственные временные каталоги после проверки путей и сохранения результатов.

**Одна пара.** Опубликуйте `docs/reports/p1-a31-junit-totals-2027-01-02-7dfd16c0.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. При любом результате укажите job_id, status, task_sha, task_sha256, docs_head, candidate_sha, parent, bundle_ref, bundle_sha256, previous_report и previous_task, previous_plan, prior_report и prior_task с хешами пары MD/JSON, ТЗ и бандла. Укажите changed_files, SHA-256 changed и paths, четыре входа с размерами, input_manifest_sha256, UTC, версии программ, phases, tests, REPRO, FOCUS, REGRESSION, LINT, единственную первое расхождение для каждой неудачной фазы, logs.sha256, artifact_hashes, SHA256SUMS и SHA256SUMS.sha256, shutdown. Приведите все точные SHA-256 в MD и JSON. HOST_SUDO=SKIPPED, APPLY=SKIPPED, CI=NOT_RUN, LIVE_GATEWAY=NOT_RUN, update_started=false. Исключите реальные имена, локальные пути, UUID, журналы и личные данные.
