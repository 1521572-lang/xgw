# P1 · A31-P1.4 · Размер и формат счётчиков coverage.xml

**Flash · `p1-a31-coverage-xml-2027-01-02-7c3fbca9` · 2 января 2027 года.** Проверьте два потребителя coverage.xml на одном наборе синтетических входов. У родителя `bf6939b1a4f065fb79308fdd7b44d7fba4a01d00` утилита release_ci_summary обходит ограничение размера, которое применяет release_ci_evidence. Обе трактуют некоторые некорректные счётчики как целые числа. Нужна проверка отказов с кодом 2, формата JSON и сохранения действующих порогов. Используйте один отчёт MD и соответствующий JSON.

На хосте только Git, проверка SHA, подготовка и передача входов на Data, управление готовой VM и публикация результата. Все прогоны только у Flash в одноразовой Ubuntu 24.04 amd64, без сети с момента запуска, `-nic none`, обычный пользователь, без sudo, установки, изменений хоста и CI. Рабочий шлюз, реальные службы, DNS, внешние API, подписки, GUI, Android и сборки исключены. Используйте синтетические XML в VM. Запускать CI или запрашивать файлы реальных прогонов запрещено. При нарушении целостности или изоляции остановитесь до исполнения. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Code / parent | `7c3fbca9bbcbd05f99a13c9f0b05948bf822e101` / `bf6939b1a4f065fb79308fdd7b44d7fba4a01d00` |
| Ref | `refs/heads/codex/a31-coverage-xml-20270102` |
| Бандл | `docs/handoff/artifacts/xgw-p1-a31-coverage-xml.bundle`, SHA-256 `676d2703cc906329398af87f5cff7e354b28df454de541725b4a324e83231248` |
| Предыдущий отчёт / план | `6d011d7e259ea3fde291ddacb7a476a7f9183b6b` / `8b2af51d8a914d62923d8dd671cf834b2f21c3bd` |
| SHA-256 MD / JSON | `b30c85911eb2762b5288e09793f2c825d2a9b1d3b5488cec8e3f72bd26dcf669` / `9373c000387f6aa2b210f576b7b5ff85e75f9596b7283c61a3d7d5516f32a7c0` |
| Предыдущее ТЗ / SHA-256 | `6729841a93cb41be77a678813dfd3d894a00f51a` / `7a199a79acc01989172a4de337653243a2a006d9e6921ebda62eadab6a8d7f46` |
| Прежний бандл / коммит | `07ef6cee18eb59bcca66ecb8c5caa6890c8726def9f4805abcc907bbd15f43b9` / `6729841a93cb41be77a678813dfd3d894a00f51a` |
| Два архива · SHA-256 | parent.tar `810be8e44da0ffc3ee25e42a42baf4845dfe08e0bbc5232c0096e3248c4d15be`, candidate.tar `b512931362346e854cb34416da9cdd580c98fd5fd1e34f9713c8e74ca8209ffb` |
| Два изменения / 199 входных путей | `68d586b2c24cc06cb926dccbe0baa5e4bedd9fe36c5099778409e1567b4d3ee7` / `c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b` |
| SHA-256 ведомости четырёх входов | `13d8bd2aecc3b253960c6b7f46f55c203ecf56b5c719df9dc50f424a5d330bf4` |

## A. Привязка и передача

В полной копии репозитория запишите TASK_SHA и TASK_SHA256 из первых строк опубликованного NEXT_STEP. Сначала `xgw-project --paths`. Если Data недоступен или нет места для VM, укажите BLOCKED и остановитесь. На хосте в Bash используйте один сеанс. Входы и рабочий диск VM остаются в выделенном каталоге. При расхождении Git, хешей или путей сразу остановитесь. Не переносите в VM историю репозитория, токены и настройки машины.

~~~bash
set -euo pipefail
umask 077
launcher="$HOME/.local/bin/xgw-project"
work=$("$launcher" --new-work "coverage-7c3fbca9-$(date -u +%Y%m%dT%H%M%SZ)-$$")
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
candidate=7c3fbca9bbcbd05f99a13c9f0b05948bf822e101
parent=bf6939b1a4f065fb79308fdd7b44d7fba4a01d00
ref=refs/heads/codex/a31-coverage-xml-20270102
prior=refs/heads/codex/a31-legacy-inventory-20270102
dr=refs/heads/docs/thinkcentre-updates
card=docs/handoff/P1-A31-COVERAGE-XML-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-coverage-xml.bundle
git -c http.version=HTTP/1.1 fetch --no-tags --no-auto-maintenance origin \
    "$ref" "$prior" "$dr:refs/remotes/origin/docs/thinkcentre-updates"
docs=$(git rev-parse origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
test "$(git rev-parse "$task^")" = 6d011d7e259ea3fde291ddacb7a476a7f9183b6b
test "$(git rev-parse "$task^^")" = 8b2af51d8a914d62923d8dd671cf834b2f21c3bd
test "$(git rev-parse "$task^^^")" = 6729841a93cb41be77a678813dfd3d894a00f51a
git show "$docs:docs/handoff/NEXT_STEP.md" >"$work/current"
head -n 8 "$work/current" | grep -Fq 'p1-a31-coverage-xml-2027-01-02-7c3fbca9'
grep -Fq "$task" "$work/current"
grep -Fq "$3" "$work/current"
pin() {
    git show "$1:$2" | sha256sum | grep -Fx "$3  -"
}
pin "$task" "$card" "$3"
pin 6d011d7e259ea3fde291ddacb7a476a7f9183b6b docs/reports/p1-a31-legacy-inventory-2027-01-02-bf6939b1.md b30c85911eb2762b5288e09793f2c825d2a9b1d3b5488cec8e3f72bd26dcf669
pin 6d011d7e259ea3fde291ddacb7a476a7f9183b6b docs/reports/p1-a31-legacy-inventory-2027-01-02-bf6939b1.json 9373c000387f6aa2b210f576b7b5ff85e75f9596b7283c61a3d7d5516f32a7c0
pin 6729841a93cb41be77a678813dfd3d894a00f51a docs/handoff/P1-A31-LEGACY-INVENTORY-THINKCENTRE-2027-01-02.md 7a199a79acc01989172a4de337653243a2a006d9e6921ebda62eadab6a8d7f46
pin 6729841a93cb41be77a678813dfd3d894a00f51a docs/handoff/artifacts/xgw-p1-a31-legacy-inventory.bundle 07ef6cee18eb59bcca66ecb8c5caa6890c8726def9f4805abcc907bbd15f43b9
pin 8fb674ffad3330334a477a7d9fe7aa0d6cb1ecdb docs/handoff/P1-A31-JUNIT-GROUPS-THINKCENTRE-2027-01-02.md 80e055d41ed4c83d723e7f3ff09da8874cd13c55d5377c6a4b0ced660bdd6f29
pin 8fb674ffad3330334a477a7d9fe7aa0d6cb1ecdb docs/handoff/artifacts/xgw-p1-a31-junit-groups.bundle 9563da8e38fda28a91c921e2f2001c099c994dfdafbee5f64e549791f8dcc249
git show "$task:$bundle" >"$work/ci.bundle"
printf '%s  %s\n' 676d2703cc906329398af87f5cff7e354b28df454de541725b4a324e83231248 "$work/ci.bundle" | sha256sum --strict -c -
git bundle verify "$work/ci.bundle"
test "$(git bundle list-heads "$work/ci.bundle")" = "$candidate $ref"
git fetch --no-tags --no-auto-maintenance "$work/ci.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$candidate"
test "$(git rev-parse "$candidate^")" = "$parent"
test "$(git rev-parse "$parent^")" = 959d8ecdbf88f46e2dd71ff89ccf3e02dffd0c68
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" "$prior" "$dr" >"$work/refs"
printf '%s\t%s\n' "$candidate" "$ref" "$parent" "$prior" "$docs" "$dr" >"$work/expected"
while IFS= read -r line; do grep -Fx "$line" "$work/refs"; done <"$work/expected"
git diff --name-only "$parent" "$candidate" >"$input/changed"
git diff --exit-code "$parent" "$candidate" -- src vpn_ui packaging .github tests/run_unit_ci.sh docs/helpers/release_ci_summary.py docs/helpers/release_ci_evidence.py tests/test_release_ci_evidence.py
paths=(docs/helpers/acceptance_test_gate.py docs/helpers/release_ci_evidence.py docs/helpers/release_ci_summary.py packaging/verify_release.py pyproject.toml tests/conftest.py tests/run_unit_ci.sh tests/test_acceptance_gate.py tests/test_release_ci_evidence.py tests/test_release_ci_summary.py tests/test_release_provenance.py src/xgw)
git ls-tree -r --name-only "$candidate" -- "${paths[@]}" >"$input/paths"
git ls-tree -r --name-only "$parent" -- "${paths[@]}" >"$work/oldpaths"
cmp "$work/oldpaths" "$input/paths"
test "$(wc -l < "$input/changed")" -eq 2
test "$(wc -l < "$input/paths")" -eq 199
git -c tar.umask=0002 archive --format=tar -o "$input/parent.tar" "$parent" "${paths[@]}"
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$candidate" "${paths[@]}"
cd "$input"
cat >SHA256SUMS <<'INPUT'
810be8e44da0ffc3ee25e42a42baf4845dfe08e0bbc5232c0096e3248c4d15be  parent.tar
b512931362346e854cb34416da9cdd580c98fd5fd1e34f9713c8e74ca8209ffb  candidate.tar
68d586b2c24cc06cb926dccbe0baa5e4bedd9fe36c5099778409e1567b4d3ee7  changed
c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b  paths
INPUT
printf '%s  SHA256SUMS\n' 13d8bd2aecc3b253960c6b7f46f55c203ecf56b5c719df9dc50f424a5d330bf4 | sha256sum --strict -c -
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
printf '%s  SHA256SUMS\n' 13d8bd2aecc3b253960c6b7f46f55c203ecf56b5c719df9dc50f424a5d330bf4 | sha256sum --strict -c -
sha256sum --strict -c SHA256SUMS
root=$(mktemp -d /var/tmp/xgw-coverage.XXXXXXXX)
out="$result/coverage-xml"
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
only='test_coverage_xml_contract'
repro='test_coverage_xml_contract_rejects'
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

- **REPRO**. Родитель `bf6939b1a4f065fb79308fdd7b44d7fba4a01d00` с файлом `tests/test_release_ci_summary.py` кандидата и исходным `docs/helpers/acceptance_test_gate.py` родителя. Ожидается rc=1, шесть целевых падений. Для 8_5, +100, пробела после 80 и Unicode-цифры в общем числе ветвей родительский summary принимает счётчик. Для корректного XML с пробелами до MAX_BYTES + 1 он читает весь файл и возвращает 0. Для неизвестной кодировки ожидается необработанный LookupError. Запишите отдельные причины. Если библиотека XML уже отклоняет кодировку как ParseError с корректным ответом CLI, зафиксируйте этот контроль и версию парсера. Не считайте отказом продукта импорт, сборку тестов или дефицит ресурсов.
- **FOCUS**. 9/9 на `7c3fbca9bbcbd05f99a13c9f0b05948bf822e101`, без пропущенных. Для каждого из шести входов обе команды должны вернуть 2, ok=false и по одному корректному JSON без трассировки. У summary нужен error=invalid_or_inconsistent_release_reports. У evidence нужен issues=["invalid_ci_evidence"]. Примите обычный XML с нулями слева и такой же, дополненный пробелами ровно до 16 МиБ (16 777 216 байт). Обе команды должны дать 0 и исходные абсолютные значения [85,100] и [80,100]. Для 084 из 0100 при 080 из 0100 ожидаются 2, численные итоги [84,100] и [80,100], coverage_shortfalls=["lines"] у summary, issues=["coverage_lines"] у evidence. Отделите непригодный файл от корректного отчёта ниже порога. Сопоставьте идентификаторы REPRO с FOCUS.
- **REGRESSION**. Остальные 162/162 без пропусков. По файлам test_acceptance_gate 32, test_release_ci_summary 63, test_release_ci_evidence 46, test_release_provenance 21. По парам classname и name найдите 171 уникальный случай у кандидата, ноль пересечений FOCUS с REGRESSION. Сверьте точные границы 85/80 без округления, старую ведомость Qt, последовательность проверки хешей и порядок публикации общего XML. Сценарий CI и сборки не запускайте. Отметьте, что read_coverage применяется при объединении XML и в summary, а evidence применяет coverage_counts к уже прочитанным и хешированным байтам.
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

**Одна пара.** Опубликуйте `docs/reports/p1-a31-coverage-xml-2027-01-02-7c3fbca9.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. При любом результате укажите job_id, status, task_sha, task_sha256, docs_head, candidate_sha, parent, bundle_ref, bundle_sha256, previous_report и previous_task, previous_plan, prior_report и prior_task с хешами пары MD/JSON, ТЗ и бандла. Укажите changed_files, SHA-256 changed и paths, четыре входа с размерами, input_manifest_sha256, UTC, версии программ, phases, tests, REPRO, FOCUS, REGRESSION, LINT, первое расхождение для каждой неудачной фазы, logs.sha256, artifact_hashes, SHA256SUMS и SHA256SUMS.sha256, shutdown. Приведите все точные SHA-256 в MD и JSON. HOST_SUDO=SKIPPED, APPLY=SKIPPED, CI=NOT_RUN, LIVE_GATEWAY=NOT_RUN, update_started=false. Исключите реальные имена, локальные пути, UUID, идентификаторы диска, журналы и личные данные.
