# P1 · A31-P1.4 · Пороги покрытия в двух отчётах о выпуске

**Flash · `p1-a31-coverage-reports-2027-01-02-411a0b19` · 2 января 2027 года.** Проверьте два пути приёмки сохранённых XML. В CI обязательны минимум 85 % строк и 80 % ветвей. В родителе обе команды показывали счётчики, но могли вернуть успех даже при недостаточном покрытии. Кандидат применяет тот же критерий к итоговому coverage.xml. Подтвердите отказ на одном недостающем элементе, сохранение прежних ошибок и допуск точной границы.

На хосте только Git, проверка SHA, подготовка и передача входов на Data, управление готовой VM и публикация результата. Все прогоны только у Flash в одноразовой Ubuntu 24.04 amd64, без сети с момента запуска, `-nic none`, обычный пользователь, без sudo, установки, изменений хоста и CI. Рабочий шлюз, реальные службы, DNS, внешние API, подписки, GUI, Android и сборки исключены. Только синтетические данные. Проверка публикации имитирует gh. При нарушении целостности или изоляции остановитесь до исполнения. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Code / parent | `411a0b1927332282c16768d0599fcb4f80cac8bc` / `476af1e2b927544ec6ec71856aecf67a229aa23f` |
| Ref | `refs/heads/codex/a31-ci-coverage-reports-20270102` |
| Бандл | `docs/handoff/artifacts/xgw-p1-a31-coverage-reports.bundle`, SHA-256 `acc04798708a9baa2b4a5d61027cf7b19b9d1981ca7cda9827a34e50a5a4c8d6` |
| Предыдущий отчёт / план | `8091d4e003084780fb5900538eb513c8c46b7918` / `3c30bee3acfe656244c9f92e2b7115312b547304` |
| SHA-256 MD / JSON | `af96528c67a85f52a02232e103746e882ecaaa28fdf4152aa50fa2524fab5943` / `bbf8a09d4bf29d750a7856456e714945db67cbcc173faefa71b6a7edec8ba622` |
| Предыдущее ТЗ / SHA-256 | `8da05bff1194c9848738e40cbf7358c0c1fd0100` / `11b444c0ceaa2643fc4e1a8454d357e1c9da99ea4132104539c38251e3ee16d3` |
| Прежний бандл / коммит | `5d4975707b108cb3a5803b6028043112e553196b67ac18b2a4c05931bc4be57f` / `39c9bc2bac44403d41f78bd288397078947bb9de` |
| Два архива · SHA-256 | parent.tar `4249d36d15b0247166a159f05bd2eaa5830207f2cf1e81dcc9b23d85e031812b`, candidate.tar `bccbba4f8183b54f08b13bed0057a7a2ac260af066edbcf0038406967d18176a` |
| Пять изменений / 198 входных путей | `69877c240e5ceefeb3d2686418d85cb078ba8f28c62f63214623a93433394e8f` / `6a6b88e504a07827d8a5fc0aea77d46abc637f261f7c83e7bd19abd9696ba3c2` |
| SHA-256 ведомости четырёх входов | `a8d4bf21efdbe1830a44c7f7819d8f1019a6fd8e9a7dc826b11f998db794feb3` |

## A. Привязка и передача

В полной копии репозитория запишите TASK_SHA и TASK_SHA256 из первых строк опубликованного NEXT_STEP. Сначала `xgw-project --paths`. Если Data недоступен или нет места для VM, укажите BLOCKED и остановитесь. На хосте в Bash используйте один сеанс. Входы и рабочий диск VM остаются в выделенном каталоге. При расхождении Git, хешей или путей сразу остановитесь. Не переносите в VM историю репозитория, токены и настройки машины.

~~~bash
set -euo pipefail
umask 077
launcher="$HOME/.local/bin/xgw-project"
work=$("$launcher" --new-work "coverage-411a0b19-$(date -u +%Y%m%dT%H%M%SZ)-$$")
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
candidate=411a0b1927332282c16768d0599fcb4f80cac8bc
parent=476af1e2b927544ec6ec71856aecf67a229aa23f
ref=refs/heads/codex/a31-ci-coverage-reports-20270102
prior=refs/heads/codex/thinkcentre-data-storage-20270102
dr=refs/heads/docs/thinkcentre-updates
card=docs/handoff/P1-A31-COVERAGE-REPORTS-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-coverage-reports.bundle
git -c http.version=HTTP/1.1 fetch --no-tags --no-auto-maintenance origin \
    "$ref" "$prior" "$dr:refs/remotes/origin/docs/thinkcentre-updates"
docs=$(git rev-parse origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
test "$(git rev-parse "$task^")" = 8091d4e003084780fb5900538eb513c8c46b7918
test "$(git rev-parse "$task^^")" = 3c30bee3acfe656244c9f92e2b7115312b547304
test "$(git rev-parse "$task^^^")" = 8da05bff1194c9848738e40cbf7358c0c1fd0100
git show "$docs:docs/handoff/NEXT_STEP.md" >"$work/current"
head -n 8 "$work/current" | grep -Fq 'p1-a31-coverage-reports-2027-01-02-411a0b19'
grep -Fq "$task" "$work/current"
grep -Fq "$3" "$work/current"
pin() {
    git show "$1:$2" | sha256sum | grep -Fx "$3  -"
}
pin "$task" "$card" "$3"
pin 8091d4e003084780fb5900538eb513c8c46b7918 docs/reports/p1-a31-singbox-go-meta-2027-01-02-476af1e2.md af96528c67a85f52a02232e103746e882ecaaa28fdf4152aa50fa2524fab5943
pin 8091d4e003084780fb5900538eb513c8c46b7918 docs/reports/p1-a31-singbox-go-meta-2027-01-02-476af1e2.json bbf8a09d4bf29d750a7856456e714945db67cbcc173faefa71b6a7edec8ba622
pin 8da05bff1194c9848738e40cbf7358c0c1fd0100 docs/handoff/P1-A31-SINGBOX-GO-META-THINKCENTRE-2027-01-02.md 11b444c0ceaa2643fc4e1a8454d357e1c9da99ea4132104539c38251e3ee16d3
pin 8da05bff1194c9848738e40cbf7358c0c1fd0100 docs/handoff/artifacts/thinkcentre_go_meta.py 94d326654f1be99aa89adc63a25978364c0f31b29eb8e9b201cc8fced80d6b80
pin 39c9bc2bac44403d41f78bd288397078947bb9de docs/handoff/artifacts/xgw-p1-thinkcentre-data-storage.bundle 5d4975707b108cb3a5803b6028043112e553196b67ac18b2a4c05931bc4be57f
git show "$task:$bundle" >"$work/ci.bundle"
printf '%s  %s\n' acc04798708a9baa2b4a5d61027cf7b19b9d1981ca7cda9827a34e50a5a4c8d6 "$work/ci.bundle" | sha256sum --strict -c -
git bundle verify "$work/ci.bundle"
test "$(git bundle list-heads "$work/ci.bundle")" = "$candidate $ref"
git fetch --no-tags --no-auto-maintenance "$work/ci.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$candidate"
test "$(git rev-parse "$candidate^")" = "$parent"
test "$(git rev-parse "$parent^")" = 4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" "$prior" "$dr" >"$work/refs"
printf '%s\t%s\n' "$candidate" "$ref" "$parent" "$prior" "$docs" "$dr" >"$work/expected"
while IFS= read -r line; do grep -Fx "$line" "$work/refs"; done <"$work/expected"
git diff --name-only "$parent" "$candidate" >"$input/changed"
git diff --exit-code "$parent" "$candidate" -- src vpn_ui packaging .github tests/run_unit_ci.sh
paths=(docs/helpers/acceptance_test_gate.py docs/helpers/release_ci_evidence.py docs/helpers/release_ci_summary.py packaging/verify_release.py pyproject.toml tests/conftest.py tests/test_acceptance_gate.py tests/test_release_ci_evidence.py tests/test_release_ci_summary.py tests/test_release_provenance.py src/xgw)
git ls-tree -r --name-only "$candidate" -- "${paths[@]}" >"$input/paths"
git ls-tree -r --name-only "$parent" -- "${paths[@]}" >"$work/oldpaths"
cmp "$work/oldpaths" "$input/paths"
test "$(wc -l < "$input/changed")" -eq 5
test "$(wc -l < "$input/paths")" -eq 198
git -c tar.umask=0002 archive --format=tar -o "$input/parent.tar" "$parent" "${paths[@]}"
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$candidate" "${paths[@]}"
cd "$input"
cat >SHA256SUMS <<'INPUT'
4249d36d15b0247166a159f05bd2eaa5830207f2cf1e81dcc9b23d85e031812b  parent.tar
bccbba4f8183b54f08b13bed0057a7a2ac260af066edbcf0038406967d18176a  candidate.tar
69877c240e5ceefeb3d2686418d85cb078ba8f28c62f63214623a93433394e8f  changed
6a6b88e504a07827d8a5fc0aea77d46abc637f261f7c83e7bd19abd9696ba3c2  paths
INPUT
printf '%s  SHA256SUMS\n' a8d4bf21efdbe1830a44c7f7819d8f1019a6fd8e9a7dc826b11f998db794feb3 | sha256sum --strict -c -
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
printf '%s  SHA256SUMS\n' a8d4bf21efdbe1830a44c7f7819d8f1019a6fd8e9a7dc826b11f998db794feb3 | sha256sum --strict -c -
sha256sum --strict -c SHA256SUMS
root=$(mktemp -d /var/tmp/xgw-coverage.XXXXXXXX)
out="$result/coverage"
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
focus=(tests/test_release_ci_summary.py tests/test_release_ci_evidence.py)
only='test_release_reports_share_ci_thresholds or test_low_coverage_keeps_junit_failure_and_hashes'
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
    --junitxml="$root/REPRO.xml" -k "$only" "${focus[@]}"
cd "$root/candidate"
export PYTHONPATH="$PWD:$PWD/src"
phase FOCUS "$test_py" -B -m pytest -q -p no:cacheprovider --tb=short \
    --junitxml="$root/FOCUS.xml" -k "$only" "${focus[@]}"
phase REGRESSION "$test_py" -B -m pytest -q -p no:cacheprovider --tb=short \
    --junitxml="$root/REGRESSION.xml" -k "not ($only)" tests/test_acceptance_gate.py tests/test_release_ci_summary.py tests/test_release_ci_evidence.py tests/test_release_provenance.py
if [[ $ruff == /* && -x $ruff && $("$ruff" --version) == 'ruff 0.17.5' ]]; then
    phase LINT "$ruff" check --no-cache docs/helpers/acceptance_test_gate.py docs/helpers/release_ci_evidence.py docs/helpers/release_ci_summary.py tests/test_release_ci_evidence.py tests/test_release_ci_summary.py
else
    printf '%s\n' 'LINT BLOCKED' >>"$out/phases"
fi
(cd "$root" && sha256sum -- *.log *.xml) >"$out/logs.sha256"
cat "$out/phases"
~~~

В случае сбоя не заменяйте JUnit искусственным результатом. Запишите по фазам первые ошибки и дайте завершиться остальным независимым проверкам.

- **REPRO**. Исходные три помощника родителя, поверх только два новых модуля тестов. Ровно пять случаев. Принять один успех на границе и четыре целевых падения. В трёх случаях summary возвращает 0 вместо 2. В четвёртом evidence возвращает 2, но указана только ошибка JUnit и потеряна причина по строкам. Ошибки импорта, отсутствие XML, пропуски и иные причины не воспроизводят дефект.
- **FOCUS**. На кандидате 5/5, без пропусков. Для каждой строки матрицы оба интерфейса читают одинаковые абсолютные счётчики. Матрица из 100000 строк и 100000 ветвей. При 85000/80000 ожидается rc=0, ok=true. Для 84999/100000, 100000/79999 и 84999/79999 ожидаются rc=2, ok=false и соответственно lines, branches или обе метрики по порядку. Указанные в XML коэффициенты 1,0 не меняют результата. В пятом случае сохранены обе причины junit_failures и coverage_lines, а также хеши обоих XML.
- **REGRESSION**. Все остальные случаи из четырёх модулей проходят, ни одной ошибки, потери или повторного учёта. Сверьте число уникальных пар classname и name. Пересечение FOCUS и REGRESSION пустое, пять идентификаторов FOCUS совпадают с REPRO. Сверьте обработку неполного или некорректного XML, старых групп Qt, манифеста, хешей отчёта, времени, baseline и focus, а также отказы .sha256 до вызова gh на подменах. Порог применяется к общему отчёту проекта. Покрытие этой узкой выборки не является покрытием всего XGW. Полный Unit, Node и Actions не повторяйте.
- **LINT**. Нужен отдельный итог для пяти путей. Известное отсутствие Ruff оставляет LINT=BLOCKED. Не скачивайте инструмент. Итог по исправлению PASS возможен при BLOCKED только в LINT, если остальные обязательные фазы прошли. При подтверждённом расхождении укажите FAIL, при недоступности VM или входа BLOCKED. При ошибке целостности прекратите выполнение.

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

**Одна пара.** Опубликуйте `docs/reports/p1-a31-coverage-reports-2027-01-02-411a0b19.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. При любом результате укажите job_id, status, task_sha, task_sha256, docs_head, candidate_sha, parent, bundle_ref, bundle_sha256, previous_report и previous_task с хешами пары MD/JSON, ТЗ и бандла. Укажите changed_files, SHA-256 changed и paths, четыре входа с размерами, input_manifest_sha256, UTC, версии программ, phases, tests, REPRO, FOCUS, REGRESSION, LINT, единственную первую причину для каждой неудачной фазы, logs.sha256, artifact_hashes, SHA256SUMS и SHA256SUMS.sha256, shutdown. Приведите все точные SHA-256 в MD и JSON. HOST_SUDO=SKIPPED, APPLY=SKIPPED, CI=NOT_RUN, LIVE_GATEWAY=NOT_RUN, update_started=false. Исключите реальные имена, локальные пути, UUID, журналы и личные данные.
