# P1 · A31-P1.4 · Проверка старой ведомости Qt без фокусных XML

**Flash · `p1-a31-legacy-inventory-2027-01-02-bf6939b1` · 2 января 2027 года.** Проверьте `docs/helpers/release_ci_evidence.py` на синтетических ведомостях. В `959d8ecdbf88f46e2dd71ff89ccf3e02dffd0c68` запрос `--legacy-qt-groups` без `--focus-sha256` проходит мимо проверки групп. На кандидате этот флаг сам требует привязанную ведомость старого состава Qt. Сравните с обычным режимом сверки двух итоговых файлов и с прежними проверками при заданных фокусных хешах. Нужна одна пара MD/JSON.

На хосте только Git, проверка SHA, подготовка и передача входов на Data, управление готовой VM и публикация результата. Все прогоны только у Flash в одноразовой Ubuntu 24.04 amd64, без сети с момента запуска, `-nic none`, обычный пользователь, без sudo, установки, изменений хоста и CI. Рабочий шлюз, реальные службы, DNS, внешние API, подписки, GUI, Android и сборки исключены. Только синтетические данные. Используйте только синтетические XML, контрольные суммы и код потребителей. Запускать CI или запрашивать файлы реальных прогонов запрещено. При нарушении целостности или изоляции остановитесь до исполнения. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Code / parent | `bf6939b1a4f065fb79308fdd7b44d7fba4a01d00` / `959d8ecdbf88f46e2dd71ff89ccf3e02dffd0c68` |
| Ref | `refs/heads/codex/a31-legacy-inventory-20270102` |
| Бандл | `docs/handoff/artifacts/xgw-p1-a31-legacy-inventory.bundle`, SHA-256 `07ef6cee18eb59bcca66ecb8c5caa6890c8726def9f4805abcc907bbd15f43b9` |
| Предыдущий отчёт / план | `c0be023130385e4ba5b65f6238c12b3b35b40558` / `807d44cd040d8672dbffa8b73156ae2d5561e7b5` |
| SHA-256 MD / JSON | `486637e472f8b9ed1b6d7f7160a1d92c563e04eafefd8e88d86764db1eb7222a` / `3631278dd6935d9f97cbd8d68185fd6d8ecbb183970e900b0259b5cf5534ae11` |
| Предыдущее ТЗ / SHA-256 | `8fb674ffad3330334a477a7d9fe7aa0d6cb1ecdb` / `80e055d41ed4c83d723e7f3ff09da8874cd13c55d5377c6a4b0ced660bdd6f29` |
| Прежний бандл / коммит | `9563da8e38fda28a91c921e2f2001c099c994dfdafbee5f64e549791f8dcc249` / `8fb674ffad3330334a477a7d9fe7aa0d6cb1ecdb` |
| Два архива · SHA-256 | parent.tar `b4d244772c6b7522178d41d4b3e5e2f0073643a491cc9727c5f7a760b9c187f3`, candidate.tar `810be8e44da0ffc3ee25e42a42baf4845dfe08e0bbc5232c0096e3248c4d15be` |
| Два изменения / 199 входных путей | `cb246607269f4557ef23daba65a20c4985c21d24dc6b93b2d465d522a921c4f8` / `c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b` |
| SHA-256 ведомости четырёх входов | `a425b1c8e4df2e54aacd3a6aafd121cd7361d3a35af6e3bb909710fafeb31fff` |

## A. Привязка и передача

В полной копии репозитория запишите TASK_SHA и TASK_SHA256 из первых строк опубликованного NEXT_STEP. Сначала `xgw-project --paths`. Если Data недоступен или нет места для VM, укажите BLOCKED и остановитесь. На хосте в Bash используйте один сеанс. Входы и рабочий диск VM остаются в выделенном каталоге. При расхождении Git, хешей или путей сразу остановитесь. Не переносите в VM историю репозитория, токены и настройки машины.

~~~bash
set -euo pipefail
umask 077
launcher="$HOME/.local/bin/xgw-project"
work=$("$launcher" --new-work "legacy-bf6939b1-$(date -u +%Y%m%dT%H%M%SZ)-$$")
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
candidate=bf6939b1a4f065fb79308fdd7b44d7fba4a01d00
parent=959d8ecdbf88f46e2dd71ff89ccf3e02dffd0c68
ref=refs/heads/codex/a31-legacy-inventory-20270102
prior=refs/heads/codex/a31-junit-groups-20270102
dr=refs/heads/docs/thinkcentre-updates
card=docs/handoff/P1-A31-LEGACY-INVENTORY-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-legacy-inventory.bundle
git -c http.version=HTTP/1.1 fetch --no-tags --no-auto-maintenance origin \
    "$ref" "$prior" "$dr:refs/remotes/origin/docs/thinkcentre-updates"
docs=$(git rev-parse origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
test "$(git rev-parse "$task^")" = c0be023130385e4ba5b65f6238c12b3b35b40558
test "$(git rev-parse "$task^^")" = 807d44cd040d8672dbffa8b73156ae2d5561e7b5
test "$(git rev-parse "$task^^^")" = 8fb674ffad3330334a477a7d9fe7aa0d6cb1ecdb
git show "$docs:docs/handoff/NEXT_STEP.md" >"$work/current"
head -n 8 "$work/current" | grep -Fq 'p1-a31-legacy-inventory-2027-01-02-bf6939b1'
grep -Fq "$task" "$work/current"
grep -Fq "$3" "$work/current"
pin() {
    git show "$1:$2" | sha256sum | grep -Fx "$3  -"
}
pin "$task" "$card" "$3"
pin c0be023130385e4ba5b65f6238c12b3b35b40558 docs/reports/p1-a31-junit-groups-2027-01-02-959d8ecd.md 486637e472f8b9ed1b6d7f7160a1d92c563e04eafefd8e88d86764db1eb7222a
pin c0be023130385e4ba5b65f6238c12b3b35b40558 docs/reports/p1-a31-junit-groups-2027-01-02-959d8ecd.json 3631278dd6935d9f97cbd8d68185fd6d8ecbb183970e900b0259b5cf5534ae11
pin 8fb674ffad3330334a477a7d9fe7aa0d6cb1ecdb docs/handoff/P1-A31-JUNIT-GROUPS-THINKCENTRE-2027-01-02.md 80e055d41ed4c83d723e7f3ff09da8874cd13c55d5377c6a4b0ced660bdd6f29
pin 8fb674ffad3330334a477a7d9fe7aa0d6cb1ecdb docs/handoff/artifacts/xgw-p1-a31-junit-groups.bundle 9563da8e38fda28a91c921e2f2001c099c994dfdafbee5f64e549791f8dcc249
pin 6a4e8c4adb6f8a06390f64b91b8fec5271e622a7 docs/handoff/P1-A31-JUNIT-MERGE-THINKCENTRE-2027-01-02.md 5cf2b51c9eb308e232065a5b04d48c7bfe75c20cd271909fee6c460d82fec977
pin 6a4e8c4adb6f8a06390f64b91b8fec5271e622a7 docs/handoff/artifacts/xgw-p1-a31-junit-merge.bundle bc8f261bf930a44ec008affa2fce6d116f5de1db385d290bedd142fdedbff075
git show "$task:$bundle" >"$work/ci.bundle"
printf '%s  %s\n' 07ef6cee18eb59bcca66ecb8c5caa6890c8726def9f4805abcc907bbd15f43b9 "$work/ci.bundle" | sha256sum --strict -c -
git bundle verify "$work/ci.bundle"
test "$(git bundle list-heads "$work/ci.bundle")" = "$candidate $ref"
git fetch --no-tags --no-auto-maintenance "$work/ci.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$candidate"
test "$(git rev-parse "$candidate^")" = "$parent"
test "$(git rev-parse "$parent^")" = 6be7a239c5e9e1f7feff4384cb43e309e875f627
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" "$prior" "$dr" >"$work/refs"
printf '%s\t%s\n' "$candidate" "$ref" "$parent" "$prior" "$docs" "$dr" >"$work/expected"
while IFS= read -r line; do grep -Fx "$line" "$work/refs"; done <"$work/expected"
git diff --name-only "$parent" "$candidate" >"$input/changed"
git diff --exit-code "$parent" "$candidate" -- src vpn_ui packaging .github docs/helpers/acceptance_test_gate.py tests/run_unit_ci.sh tests/test_release_ci_summary.py docs/helpers/release_ci_summary.py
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
b4d244772c6b7522178d41d4b3e5e2f0073643a491cc9727c5f7a760b9c187f3  parent.tar
810be8e44da0ffc3ee25e42a42baf4845dfe08e0bbc5232c0096e3248c4d15be  candidate.tar
cb246607269f4557ef23daba65a20c4985c21d24dc6b93b2d465d522a921c4f8  changed
c4831f90834069de70b938a83229fcf8cfdb177ed62f844b52d34e0b5fd49e4b  paths
INPUT
printf '%s  SHA256SUMS\n' a425b1c8e4df2e54aacd3a6aafd121cd7361d3a35af6e3bb909710fafeb31fff | sha256sum --strict -c -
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
printf '%s  SHA256SUMS\n' a425b1c8e4df2e54aacd3a6aafd121cd7361d3a35af6e3bb909710fafeb31fff | sha256sum --strict -c -
sha256sum --strict -c SHA256SUMS
root=$(mktemp -d /var/tmp/xgw-inventory.XXXXXXXX)
out="$result/legacy-inventory"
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
focus=(tests/test_release_ci_evidence.py)
only='test_legacy_inventory'
repro="$only"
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
    phase LINT "$ruff" check --no-cache docs/helpers/release_ci_evidence.py tests/test_release_ci_evidence.py
else
    printf '%s\n' 'LINT BLOCKED' >>"$out/phases"
fi
(cd "$root" && sha256sum -- *.log *.xml) >"$out/logs.sha256"
cat "$out/phases"
~~~

В случае сбоя не заменяйте JUnit искусственным результатом. Запишите по фазам первые ошибки и дайте завершиться остальным независимым проверкам.

- **REPRO**. Родитель `959d8ecdbf88f46e2dd71ff89ccf3e02dffd0c68` с одним файлом кандидата `tests/test_release_ci_evidence.py`. Оставьте `docs/helpers/release_ci_evidence.py` на родителе. Фильтр `test_legacy_inventory` даёт семь случаев. Ожидается rc=1, пять целевых падений и два успешных контроля. Родитель без ведомости, при пропущенном unit, при добавлении новой группы FreePool и при лишнем фокусном XML ошибочно возвращает 0 вместо 2. Для точного старого состава родитель возвращает 0, но в JSON нет inventory. При неверном хеше ведомости и при несовпадении JUnit отказ до подсчётов верен и у родителя. Отдельно укажите тип каждого падения, ошибки импорта и окружения не засчитывать.
- **FOCUS**. 7/7 на `bf6939b1a4f065fb79308fdd7b44d7fba4a01d00` с теми же идентификаторами. Явный `--legacy-qt-groups` без ведомости даёт 2 и invalid_ci_evidence. При корректной привязке без фокусных пинов старый состав даёт 0, ok=true, groups=7, focus=0, expected=9, missing=unexpected=changed=0. Пропущен unit → missing=1. Лишняя новая группа или незафиксированный фокусный XML → unexpected=1. В каждом из трёх отказов нужен код 2 и manifest_inventory, остальные счётчики расхождений нулевые. С той же закреплённой ведомостью без обоих флагов выбора состава нужен 0 без inventory. При неверном SHA-256 ведомости ожидается manifest_sha256, при верном SHA-256 и другом хеше JUnit ожидается manifest_junit, оба с кодом 2 без inventory. Сверьте отсутствие имён частных файлов и путей в выводе.
- **REGRESSION**. 155/155 без пропусков. По файлам test_acceptance_gate 32, test_release_ci_summary 63, test_release_ci_evidence 39, test_release_provenance 21. По парам classname и name найдите 162 уникальных случая у кандидата, ноль пересечений FOCUS с REGRESSION. Все семь случаев REPRO входят в FOCUS. Сверьте современную полную ведомость с фокусными хешами, перестановку и замену хешей, отказы при пропуске и добавлении записи, прежний режим с фокусным XML до FreePool, пороги 85/80 и блок объединения JUnit на синтетических входах. Укажите различие между проверкой имён групп по ведомости и чтением групповых XML в summary. Сценарий CI, полные Unit, Qt, Node и Actions пропустите.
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

**Одна пара.** Опубликуйте `docs/reports/p1-a31-legacy-inventory-2027-01-02-bf6939b1.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. При любом результате укажите job_id, status, task_sha, task_sha256, docs_head, candidate_sha, parent, bundle_ref, bundle_sha256, previous_report и previous_task, previous_plan, prior_report и prior_task с хешами пары MD/JSON, ТЗ и бандла. Укажите changed_files, SHA-256 changed и paths, четыре входа с размерами, input_manifest_sha256, UTC, версии программ, phases, tests, REPRO, FOCUS, REGRESSION, LINT, первое расхождение для каждой неудачной фазы, logs.sha256, artifact_hashes, SHA256SUMS и SHA256SUMS.sha256, shutdown. Приведите все точные SHA-256 в MD и JSON. HOST_SUDO=SKIPPED, APPLY=SKIPPED, CI=NOT_RUN, LIVE_GATEWAY=NOT_RUN, update_started=false. Исключите реальные имена, локальные пути, UUID, идентификаторы диска, журналы и личные данные.
