# P1 · A31-P1.4 · Сверка групп JUnit до объединения

**Flash · `p1-a31-junit-merge-2027-01-02-6be7a239` · 2 января 2027 года.** Проверьте объединение групп JUnit в `tests/run_unit_ci.sh`. На родителе сборщик переносит дочерние элементы testsuites в общий XML и теряет декларации корня ещё до сверки. Оставшиеся группы могут скрыть пустой вход. Проверьте отказ до публикации и согласованность корректного результата с release_ci_summary и release_ci_evidence. Нужна одна пара MD/JSON.

На хосте только Git, проверка SHA, подготовка и передача входов на Data, управление готовой VM и публикация результата. Все прогоны только у Flash в одноразовой Ubuntu 24.04 amd64, без сети с момента запуска, `-nic none`, обычный пользователь, без sudo, установки, изменений хоста и CI. Рабочий шлюз, реальные службы, DNS, внешние API, подписки, GUI, Android и сборки исключены. Только синтетические данные. Новые тесты извлекают только итоговый блок Python из run_unit_ci.sh для синтетических XML. Сам сценарий CI не запускайте. При нарушении целостности или изоляции остановитесь до исполнения. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Code / parent | `6be7a239c5e9e1f7feff4384cb43e309e875f627` / `7dfd16c011e2a58ac7de55294a03dbfc894a8ea8` |
| Ref | `refs/heads/codex/a31-junit-merge-20270102` |
| Бандл | `docs/handoff/artifacts/xgw-p1-a31-junit-merge.bundle`, SHA-256 `bc8f261bf930a44ec008affa2fce6d116f5de1db385d290bedd142fdedbff075` |
| Предыдущий отчёт / план | `eead9489ff5fcbae2aaf9e11bf5e1358a770bc48` / `9f3b7634250c04751fa1d2ee0dd6026109ffc3fa` |
| SHA-256 MD / JSON | `ab03d15deb3d30fdbee0dd28580972d66d19ab6b1df4b174277a3339758c4478` / `d85acb254ef996bdd7f8da5f3d56d88ac92c017ff5153272462ee0146dcaa5ae` |
| Предыдущее ТЗ / SHA-256 | `3cba148c87d5e5761caca18d03dd529f719db35c` / `b5d30425ea8b7e187e2192d30270960bc56d304286a2ec56ae9e0b8074724736` |
| Прежний бандл / коммит | `8d261e690b17f455777c29919cc1baef1a95286715dd4877daa8a8e91589ec18` / `3cba148c87d5e5761caca18d03dd529f719db35c` |
| Два архива · SHA-256 | parent.tar `7583065f26302835562b243b5aa30769cea3ca039acea4e32e68a6768c61f71a`, candidate.tar `6bd9fbcbfd8f7b5745675e40ef37b47f5f67d1c7b864f0d3b93340ca9fe84b6d` |
| Три изменения / 199 входных путей | `f5036ecdb9ac8d145227a3b7cbd4a5667e3ae70f2c0efa44ab4b1f9648fb22d4` / `c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b` |
| SHA-256 ведомости четырёх входов | `a2d1ef419ab24a42b37555ef1d8ab1137dc10e46f098d844fca87e23c1c327db` |

## A. Привязка и передача

В полной копии репозитория запишите TASK_SHA и TASK_SHA256 из первых строк опубликованного NEXT_STEP. Сначала `xgw-project --paths`. Если Data недоступен или нет места для VM, укажите BLOCKED и остановитесь. На хосте в Bash используйте один сеанс. Входы и рабочий диск VM остаются в выделенном каталоге. При расхождении Git, хешей или путей сразу остановитесь. Не переносите в VM историю репозитория, токены и настройки машины.

~~~bash
set -euo pipefail
umask 077
launcher="$HOME/.local/bin/xgw-project"
work=$("$launcher" --new-work "merge-6be7a239-$(date -u +%Y%m%dT%H%M%SZ)-$$")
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
candidate=6be7a239c5e9e1f7feff4384cb43e309e875f627
parent=7dfd16c011e2a58ac7de55294a03dbfc894a8ea8
ref=refs/heads/codex/a31-junit-merge-20270102
prior=refs/heads/codex/a31-junit-totals-20270102
dr=refs/heads/docs/thinkcentre-updates
card=docs/handoff/P1-A31-JUNIT-MERGE-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-junit-merge.bundle
git -c http.version=HTTP/1.1 fetch --no-tags --no-auto-maintenance origin \
    "$ref" "$prior" "$dr:refs/remotes/origin/docs/thinkcentre-updates"
docs=$(git rev-parse origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
test "$(git rev-parse "$task^")" = eead9489ff5fcbae2aaf9e11bf5e1358a770bc48
test "$(git rev-parse "$task^^")" = 9f3b7634250c04751fa1d2ee0dd6026109ffc3fa
test "$(git rev-parse "$task^^^")" = 3cba148c87d5e5761caca18d03dd529f719db35c
git show "$docs:docs/handoff/NEXT_STEP.md" >"$work/current"
head -n 8 "$work/current" | grep -Fq 'p1-a31-junit-merge-2027-01-02-6be7a239'
grep -Fq "$task" "$work/current"
grep -Fq "$3" "$work/current"
pin() {
    git show "$1:$2" | sha256sum | grep -Fx "$3  -"
}
pin "$task" "$card" "$3"
pin eead9489ff5fcbae2aaf9e11bf5e1358a770bc48 docs/reports/p1-a31-junit-totals-2027-01-02-7dfd16c0.md ab03d15deb3d30fdbee0dd28580972d66d19ab6b1df4b174277a3339758c4478
pin eead9489ff5fcbae2aaf9e11bf5e1358a770bc48 docs/reports/p1-a31-junit-totals-2027-01-02-7dfd16c0.json d85acb254ef996bdd7f8da5f3d56d88ac92c017ff5153272462ee0146dcaa5ae
pin 3cba148c87d5e5761caca18d03dd529f719db35c docs/handoff/P1-A31-JUNIT-TOTALS-THINKCENTRE-2027-01-02.md b5d30425ea8b7e187e2192d30270960bc56d304286a2ec56ae9e0b8074724736
pin 3cba148c87d5e5761caca18d03dd529f719db35c docs/handoff/artifacts/xgw-p1-a31-junit-totals.bundle 8d261e690b17f455777c29919cc1baef1a95286715dd4877daa8a8e91589ec18
pin d3b4636866ce562185ace1c2bc788521fd402e98 docs/handoff/P1-A31-COVERAGE-REPORTS-THINKCENTRE-2027-01-02.md 81c4ec28fd207e7aa4ef7526937146d28babf8a1def8dbf35caf578e0fa295b0
git show "$task:$bundle" >"$work/ci.bundle"
printf '%s  %s\n' bc8f261bf930a44ec008affa2fce6d116f5de1db385d290bedd142fdedbff075 "$work/ci.bundle" | sha256sum --strict -c -
git bundle verify "$work/ci.bundle"
test "$(git bundle list-heads "$work/ci.bundle")" = "$candidate $ref"
git fetch --no-tags --no-auto-maintenance "$work/ci.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$candidate"
test "$(git rev-parse "$candidate^")" = "$parent"
test "$(git rev-parse "$parent^")" = 411a0b1927332282c16768d0599fcb4f80cac8bc
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" "$prior" "$dr" >"$work/refs"
printf '%s\t%s\n' "$candidate" "$ref" "$parent" "$prior" "$docs" "$dr" >"$work/expected"
while IFS= read -r line; do grep -Fx "$line" "$work/refs"; done <"$work/expected"
git diff --name-only "$parent" "$candidate" >"$input/changed"
git diff --exit-code "$parent" "$candidate" -- src vpn_ui packaging .github
paths=(docs/helpers/acceptance_test_gate.py docs/helpers/release_ci_evidence.py docs/helpers/release_ci_summary.py packaging/verify_release.py pyproject.toml tests/conftest.py tests/run_unit_ci.sh tests/test_acceptance_gate.py tests/test_release_ci_evidence.py tests/test_release_ci_summary.py tests/test_release_provenance.py src/xgw)
git ls-tree -r --name-only "$candidate" -- "${paths[@]}" >"$input/paths"
git ls-tree -r --name-only "$parent" -- "${paths[@]}" >"$work/oldpaths"
cmp "$work/oldpaths" "$input/paths"
test "$(wc -l < "$input/changed")" -eq 3
test "$(wc -l < "$input/paths")" -eq 199
git -c tar.umask=0002 archive --format=tar -o "$input/parent.tar" "$parent" "${paths[@]}"
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$candidate" "${paths[@]}"
cd "$input"
cat >SHA256SUMS <<'INPUT'
7583065f26302835562b243b5aa30769cea3ca039acea4e32e68a6768c61f71a  parent.tar
6bd9fbcbfd8f7b5745675e40ef37b47f5f67d1c7b864f0d3b93340ca9fe84b6d  candidate.tar
f5036ecdb9ac8d145227a3b7cbd4a5667e3ae70f2c0efa44ab4b1f9648fb22d4  changed
c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b  paths
INPUT
printf '%s  SHA256SUMS\n' a2d1ef419ab24a42b37555ef1d8ab1137dc10e46f098d844fca87e23c1c327db | sha256sum --strict -c -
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
printf '%s  SHA256SUMS\n' a2d1ef419ab24a42b37555ef1d8ab1137dc10e46f098d844fca87e23c1c327db | sha256sum --strict -c -
sha256sum --strict -c SHA256SUMS
root=$(mktemp -d /var/tmp/xgw-junit.XXXXXXXX)
out="$result/junit-merge"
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
focus=(tests/test_release_ci_summary.py)
only='test_ci_junit_merge'
repro='test_ci_junit_merge_repro'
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
    phase LINT "$ruff" check --no-cache docs/helpers/acceptance_test_gate.py tests/test_release_ci_summary.py
else
    printf '%s\n' 'LINT BLOCKED' >>"$out/phases"
fi
(cd "$root" && sha256sum -- *.log *.xml) >"$out/logs.sha256"
cat "$out/phases"
~~~

В случае сбоя не заменяйте JUnit искусственным результатом. Запишите по фазам первые ошибки и дайте завершиться остальным независимым проверкам.

- **REPRO**. Родитель `7dfd16c011e2a58ac7de55294a03dbfc894a8ea8` с одним тестовым файлом кандидата `tests/test_release_ci_summary.py`. Оставьте код обработчика и сборщика родительским. По фильтру `test_ci_junit_merge_repro` нужны шесть целевых падений с rc=1. Сверьте, что родитель принимает ложные errors, failures, tests и skipped на обёртке, пустую группу рядом с непустыми и корректный XML с хвостом пробелов на один байт сверх MAX_BYTES. Ошибки импорта и тайм-ауты не засчитывайте.
- **FOCUS**. 11/11 на кандидате, без пропусков. Шесть случаев REPRO проходят. Для errors и failures ожидается junit_unrepresented_error, для tests и skipped соответственно junit_unrepresented_case и junit_unrepresented_skip. Старый junit.xml сохраняется побайтно. При пустом или слишком большом входе ожидаются junit_empty и junit_size, итоговый файл не появляется. Для корректных плоского и вложенного входов сохранён порядок групп, виден GUI_PASS, обе команды summary и evidence возвращают 0, ok=true, совпадают total и coverage. Дубликат между группами Qt и оборванный XML дают отказ с сохранением прежнего результата. При 84/80 корректный XML сохраняется, а проверка покрытия завершается с ошибкой. Сверьте уборку .junit.xml.tmp при общем дубликате и на успешном пути.
- **REGRESSION**. Остальные 140/140 без пропусков. По файлам test_acceptance_gate 32, test_release_ci_summary 48, test_release_ci_evidence 39, test_release_provenance 21. По парам classname и name найдите 151 уникальный случай у кандидата, ноль пересечений FOCUS с REGRESSION. Сверьте прежние отказы на несогласованных итогах с rc=2 у обеих команд, границы 85/80, сохранность исходного JUnit, проверку фокусных XML и ведомостей. Эти случаи нужны из-за изменения общего чтения XML. Полные Unit, Qt, Node и Actions пропустите.
- **LINT**. Нужен отдельный итог для двух изменённых файлов Python. Известное отсутствие Ruff оставляет LINT=BLOCKED. Не скачивайте инструмент. Итог по исправлению PASS возможен при BLOCKED только в LINT, если остальные обязательные фазы прошли. При подтверждённом расхождении укажите FAIL, при недоступности VM или входа BLOCKED. При ошибке целостности прекратите выполнение.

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

**Одна пара.** Опубликуйте `docs/reports/p1-a31-junit-merge-2027-01-02-6be7a239.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. При любом результате укажите job_id, status, task_sha, task_sha256, docs_head, candidate_sha, parent, bundle_ref, bundle_sha256, previous_report и previous_task, previous_plan, prior_report и prior_task с хешами пары MD/JSON, ТЗ и бандла. Укажите changed_files, SHA-256 changed и paths, четыре входа с размерами, input_manifest_sha256, UTC, версии программ, phases, tests, REPRO, FOCUS, REGRESSION, LINT, первое расхождение для каждой неудачной фазы, logs.sha256, artifact_hashes, SHA256SUMS и SHA256SUMS.sha256, shutdown. Приведите все точные SHA-256 в MD и JSON. HOST_SUDO=SKIPPED, APPLY=SKIPPED, CI=NOT_RUN, LIVE_GATEWAY=NOT_RUN, update_started=false. Исключите реальные имена, локальные пути, UUID, идентификаторы диска, журналы и личные данные.
