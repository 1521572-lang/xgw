# ThinkCentre · P1 · Объединение смен профилей запасных при фоновой сборке

**Flash · задание `p1-spare-profile-batching-2026-12-28-239b938e` · 28 декабря 2026 года.**

[Диагностика](https://github.com/1521572-lang/xgw/blob/0d0805a1876b516175e91fe077391fcbcfc85533/docs/reports/p1-mobile-profile-history-2026-12-28-75272266.md) подтвердила 100 завершённых применений профилей через API и 15 отбрасываний. После каждого отбрасывания новая сборка начиналась максимум через 3,812 с. Ни одна из 114 пауз не достигла 300 с. В демоне новый запрос на изменение профиля мог отменить текущую сборку. Проверьте этот механизм на одинаковых входах родителя и кандидата. Сохраните срочные решения для участников, обычные проверки запасных и восстановление незавершённых проб.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/239b938e736e768b6b52371dcbb7e35f39f37a6f) | `239b938e736e768b6b52371dcbb7e35f39f37a6f` |
| Родитель и основа бандла | `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| Ref | `refs/heads/codex/spare-profile-batching-20261228` |
| SHA-256 бандла | `6f7289d097a1b48b9230bc56f868b2dc5c53a2ff0ebb483d238c45a2833c09d6` |
| candidate.tar | `536e4c115a40406c8a65006dac9d066cb04092ae4b8fd2f09a98db77359792b7` |
| parent.tar | `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Отчёт и ТЗ | `0d0805a1876b516175e91fe077391fcbcfc85533` / `176ba6f0ff1590da47faf0736d8cd42d6ae9b7bc` |
| Ранее согласованный R2 · справочно | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |

| Контрольный JUnit | `7fbd1fdc566a3ff3568262564fb55048f5be6901485c2a9401a3a42ca540f0af` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Используйте подменённые ядра, подписки, часы и сеть из тестов. Разрешены только чтение Git и локальные тесты на временных данных. Не читать рабочие файлы XGW, журнал, настройки, БД или подписки. Без проб внешних серверов, действий на шлюзе, установок, запуска служб, изменения порогов, CI, сборки архива, выпуска или слияния. Кандидат изменяет код демона. Для установки R2 он не предназначен. Сохраните приватные результаты до обработки отчёта.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=239b938e736e768b6b52371dcbb7e35f39f37a6f
parent=75272266c322da657b2b4d0071f8a2691d01f4b0
base=75272266c322da657b2b4d0071f8a2691d01f4b0
ref=refs/heads/codex/spare-profile-batching-20261228
prev=0d0805a1876b516175e91fe077391fcbcfc85533
prior=176ba6f0ff1590da47faf0736d8cd42d6ae9b7bc
pair=docs/reports/p1-mobile-profile-history-2026-12-28-75272266
card=docs/handoff/P1-SPARE-PROFILE-BATCHING-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-spare-profile-batching.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-spare-batching.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = d4c869f3ac2b882a58d49f4874f7763680627eeb
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$prev^^^")" = a4681b411d6719e5ceef4ffad1d3c1e2fb1001e4
test "$(git rev-parse "$prev^^^^")" = 787b6c57094b18847d844641aab5a76cd46a8ed2
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-PROFILE-HISTORY-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '108998b9255910deac622711396efb3a0de3d650e48e99789e08a09ba9a233c6  -'

git show "$prior:docs/handoff/artifacts/xgw-p1-mobile-profile-history.bundle" | sha256sum | grep -Fx 'bf465248d6ec314ed9567ffe6d2c34c43c830598c4f23e9a167db9a26ca2941b  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx 'b9f7ad9894b426996cf85f37767ad76fb599a0e62a62146cad615ff5a5754de5  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
6f7289d097a1b48b9230bc56f868b2dc5c53a2ff0ebb483d238c45a2833c09d6  code.bundle
bf2d1e4af4a629f3f2f35d98f2e1dfbead55c57ef187f1762e64b42efe103522  previous.json
PINS
)
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$parent" = "$base"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 | tee "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
test "$(git log -1 --format=%H "$prev" -- "$pair.md")" = "$prev"
test "$(git log -1 --format=%H "$prev" -- "$pair.json")" = "$prev"
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-recovered-quiet-2026-12-28-0c0ae155.json)" = 787b6c57094b18847d844641aab5a76cd46a8ed2
git show "$prev:docs/reports/p1-mobile-recovered-quiet-2026-12-28-0c0ae155.md" | sha256sum | grep -Fx '09ca3d0a56d053d77719dcc3f6187da811a4a2b4a9e38b29165b37d8b20088bf  -'
git show "$prev:docs/reports/p1-mobile-recovered-quiet-2026-12-28-0c0ae155.json" >"$pin/health.json"
printf '%s  %s\n' 5fa30e664373f45f4276a4e0fe2bbcd3e0de2877924d9bad1d3f35e308d49ab7 "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'd3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
test "$(wc -l <"$pin/files")" -eq 2
grep -Fx src/xgw/daemon.py "$pin/files"
grep -Fx tests/test_dualcore.py "$pin/files"
git diff --name-only "$base" "$code" -- "${ship[@]}" >"$pin/release-files"
test "$(cat "$pin/release-files")" = src/xgw/daemon.py
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t76')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
536e4c115a40406c8a65006dac9d066cb04092ae4b8fd2f09a98db77359792b7  candidate.tar
b8bd5899e109f7562b5a079cfd33d2211b3d729c80a76e2a332e72685ceb7605  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
printf '%s  %s\n' d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b "$pin/parent.tar" | sha256sum --strict -c -
mkdir "$pin/parent" "$pin/repro"
tar -xf "$pin/parent.tar" -C "$pin/parent"
tar -xf "$pin/parent.tar" -C "$pin/repro"
install -m 0400 "$pin/src/tests/test_dualcore.py" "$pin/repro/tests/test_dualcore.py"
cmp "$pin/repro/src/xgw/daemon.py" "$pin/parent/src/xgw/daemon.py"
cmp "$pin/repro/tests/test_dualcore.py" "$pin/src/tests/test_dualcore.py"
/usr/bin/python3 -I -B - "$pin" "$task" "$TASK_SHA256" "$code" "$parent" "$base" "$ref" <<'PY' >"$pin/identity.json"
import hashlib, json, sys
from pathlib import Path
root = Path(sys.argv[1])
task, cs, code, parent, base, ref = sys.argv[2:]
def read(name):
    return (root / name).read_bytes()
def digest(name):
    return hashlib.sha256(read(name)).hexdigest()
old = json.loads(read("previous.json"))
assert old["job_id"] == "p1-mobile-profile-history-2026-12-28-75272266" and old["candidate"] == parent == base
assert old["task_sha"] == "176ba6f0ff1590da47faf0736d8cd42d6ae9b7bc" and old["card_sha256"] == "108998b9255910deac622711396efb3a0de3d650e48e99789e08a09ba9a233c6"
assert old["bundle_sha256"] == "bf465248d6ec314ed9567ffe6d2c34c43c830598c4f23e9a167db9a26ca2941b" and old["candidate_tar_sha256"] == digest("parent.tar")
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert old["health_report_sha"] == "787b6c57094b18847d844641aab5a76cd46a8ed2" and old["health_report_json_sha256"] == digest("health.json")
assert old["prior_report_sha"] == "a4681b411d6719e5ceef4ffad1d3c1e2fb1001e4" and old["prior_report_json_sha256"] == "5acecbfc4f798c010f61baf6d31fb45f8b4009f8814904da39428f3064d89216"
assert old["status"] == old["outcomes"]["HISTORY"] == "PASS" and old["install_possible"] is False
assert old["outcomes"]["APPLY"] == "SKIPPED" and old["outcomes"]["HOST_READY"] == "BLOCKED"
assert old["contracts"]["tests"] == old["contracts"]["passed"] == 358
assert old["artifacts"]["contracts_xml"] == "7fbd1fdc566a3ff3568262564fb55048f5be6901485c2a9401a3a42ca540f0af"
assert old["artifacts"]["history_result"] == "6b1605f9597fa1dbfd1a2f5a517a3974b587ffb3818219b14794648c47d02008"
history = old["history"]
assert history["duration_s"] == 5404 and history["journal_complete"] is True
assert history["events"]["build_started"] == 115 and history["events"]["build_discarded"] == 15
assert history["events"]["build_finished"] == history["apply_sources"]["profile_apply"]["api"] == 100
intervals = history["assembly_intervals"]
assert intervals["finished_by_source"] == {"profile_apply": 100}
assert intervals["gaps"] == 114 and intervals["gaps_at_least_300s"] == 0
assert intervals["max_gap_us"] == 223958433 and intervals["unpaired_boundaries"] == 0
detail = history["profile_history"]
assert detail["after_discard"] == dict(count=15, max_gap_us=3812163)
assert detail["notices"] == dict(exhausted=24, fragment_return=12, kept=1, next_trial=81)
assert detail["durations"]["build_finished"]["total_us"] == 1224439404
assert detail["durations"]["build_discarded"]["total_us"] == 361226714
health = json.loads(read("health.json"))
assert health["status"] == "BLOCKED" and health["outcomes"]["HOST_READY"] == "BLOCKED"
assert health["observation"]["profile_activity"]["longest_s"] == 160.003
assert health["observation"]["profile_activity"]["changes"] == {"spares": 143}
assert len(read("names").splitlines()) == 38
assert read("release-files").splitlines() == [b"src/xgw/daemon.py"]
print(json.dumps(dict(schema=1, job_id="p1-spare-profile-batching-2026-12-28-239b938e", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b", prior_report_sha="0d0805a1876b516175e91fe077391fcbcfc85533", prior_task_sha="176ba6f0ff1590da47faf0736d8cd42d6ae9b7bc",
    prior_report_md_sha256="b9f7ad9894b426996cf85f37767ad76fb599a0e62a62146cad615ff5a5754de5", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), names_sha256=digest("names"),
    health_report_sha="787b6c57094b18847d844641aab5a76cd46a8ed2", health_report_json_sha256=digest("health.json"),
    release_changed=["src/xgw/daemon.py"], reference_r2_sha256=old["archive_sha256"]), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS при двух изменённых файлах и ровно одном изменении поставки относительно родителя. Относительно v0.2.0 остаются 38 имён. Сохраните identity.json, heads, files, release-files и names. При расхождении SHA, родителя, цели или дерева прекратите проверку.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к тестам.

## B. Воспроизведение и тесты в отдельных каталогах

Используйте установленный TEST_PY с pytest. Сначала проверьте новую фикстуру на родительском коде. В repro находится родитель с единственной заменой тестового файла. Ожидается, что второй запрос запасного пометит первую сборку на отбрасывание. Запишите точную строку отказа, состояние job.discard и факт появления следующей заявки. Если причина другая, укажите её. При отклонении в REPRO продолжайте независимые проверки при исправном окружении. Для сравнения используйте только локальные подмены. Запустите 13 новых случаев на кандидате, затем одинаковые группы регрессии на неизменённом родителе и кандидате. Сохраните все исходы, включая ожидаемый отказ на родителе.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-batching.* ]]
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && -x "$test_py" ]]
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/parent.tar" "$pin/names" "$pin/files" \
    "$pin/release-files" "$pin/previous.json" "$pin/health.json" "$pin/input/"
(cd "$pin/input" && sha256sum -- * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum "$pin/input/sources.sha256"
run_suite() {
    local phase=$1 checkout=$2 rc=0
    shift 2
    mkdir -m 700 "$pin/$phase-home" "$pin/$phase-tmp" "$pin/$phase-root"
    date -u +%FT%TZ >"$pin/$phase.start"
    (cd "$pin/$checkout" && env -i HOME="$pin/$phase-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        XGW_ROOT="$pin/$phase-root" TMPDIR="$pin/$phase-tmp" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 10s 15m "$test_py" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -ra --tb=short --junitxml="$pin/$phase.xml" "$@") \
        >"$pin/$phase.log" 2>&1 || rc=$?
    date -u +%FT%TZ >"$pin/$phase.end"
    printf '%s\n' "$rc" >"$pin/$phase.rc"
    printf '%s RC=%s\n' "$phase" "$rc"
    if test -f "$pin/$phase.xml"; then sha256sum "$pin/$phase.xml" "$pin/$phase.log"; fi
}
focus=(
    tests/test_dualcore.py::test_spare_trials_share_the_next_build_without_discarding_the_first
    tests/test_dualcore.py::test_pending_spare_is_excluded_from_selection_even_with_an_old_success
    tests/test_dualcore.py::test_pending_spare_is_revalidated_before_submission
    tests/test_dualcore.py::test_spare_waits_while_a_member_request_preempts_a_build
    tests/test_dualcore.py::test_pending_spare_is_cleared_if_auto_mode_is_disabled
    tests/test_dualcore.py::test_pending_spare_is_not_submitted_on_top_of_an_existing_queue
    tests/test_dualcore.py::test_pending_profile_recheck_waits_for_current_assembly
    tests/test_dualcore.py::test_saved_trial_is_not_replayed_during_a_profile_build
    tests/test_dualcore.py::test_rejected_spare_batch_does_not_record_an_unapplied_trial
    tests/test_dualcore.py::test_spare_scan_during_assembly_preserves_the_next_trial
)
suite=(tests/test_dualcore.py tests/test_fragment.py tests/test_tspu.py tests/test_scan_pacing.py
       tests/test_daemon.py tests/test_daemon_main.py tests/test_singbox_generations.py)
run_suite repro repro "${focus[0]}"
run_suite focus src "${focus[@]}"
run_suite parent parent "${suite[@]}"
run_suite regression src "${suite[@]}"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/compare.log"
from collections import Counter
from pathlib import Path
import sys
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
def load(phase, checkout):
    return read(pin / (phase + ".xml"), pin / checkout)

repro = load("repro", "repro")
focus = load("focus", "src")
parent = load("parent", "parent")
current = load("regression", "src")
for name, cases in (("REPRO", repro), ("FOCUS", focus), ("PARENT", parent), ("REGRESSION", current)):
    print(name, len(cases), dict(Counter(case["outcome"] for case in cases.values())))
assert len(repro) == 1 and (pin / "repro.rc").read_text().strip() == "1"
case, failure = next(iter(repro.items()))
assert case.endswith("test_dualcore::test_spare_trials_share_the_next_build_without_discarding_the_first")
assert failure["outcome"] == "failure" and "not job.discard" in (pin / "repro.log").read_text()
assert len(focus) == 13 and all(case["outcome"] == "passed" for case in focus.values())
assert all((pin / (phase + ".rc")).read_text().strip() == "0" for phase in ("focus", "parent", "regression"))
assert parent.keys() <= current.keys() and current.keys() - parent.keys() == focus.keys()
assert all(current[name]["outcome"] == old["outcome"] for name, old in parent.items())
assert all(case["outcome"] in ("passed", "skipped") for case in parent.values())
assert all(current[name]["outcome"] == "passed" for name in focus)
print("COMPARE=PASS", "OLD", len(parent), "NEW", len(focus))
PY
~~~

В отчёте различайте первую сборку, следующую сборку и отмену при срочном запросе участника. Для трёх запасных на кандидате ожидаются две сборки, два применения и ноль отбрасываний. Первый профиль применяется отдельно. Остальные два отправляются вместе. Проверьте отсутствие проб на неприменённом профиле, исключение отложенного запасного из выбора по старому скану и повторную проверку роли, профиля и порта. При смене режима или исчезновении сервера отложенное решение снимается. Участник с срочной пробой сохраняет приоритет.

## C. Сохранение прежних контрактов наблюдения

Повторите 358 проверок из отчёта 0d0805a1 в том же изолированном checkout кандидата. Сверьте число случаев по каждой группе. Сравнение прежних имён в B выполняется по вновь полученному JUnit родителя. Отделите пропуски нативных тестов в B от обязательных 358 случаев в C.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-batching.* ]]
cd "$pin/src"
test_py=${TEST_PY:-/usr/bin/python3}
mkdir -m 700 "$pin/contract-home" "$pin/contract-tmp" "$pin/fixture-root"
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_release_health_watch.py \
    tests/test_release_stable_health.py tests/test_release_measured_health.py \
    tests/test_release_systemd_recheck.py tests/test_release_archive_window_readiness.py \
    tests/test_rotation_journal.py tests/test_release_window_archives.py \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
if [[ $contract_rc == 0 ]]; then

    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 358 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 103, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 32,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

При отказе отдельного теста сохраните первое свидетельство. Если привязки и окружение корректны, завершите независимые группы. Не повторяйте проверку ради PASS.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-spare-profile-batching-2026-12-28-239b938e.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-spare-profile-batching-2026-12-28-239b938e <<'PY'
import hashlib, json, re, sys
from pathlib import Path
pin, pair = map(Path, sys.argv[1:])
pins = json.loads((pin / "identity.json").read_bytes())
data = json.loads(pair.with_suffix(".json").read_bytes())
md = pair.with_suffix(".md").read_text()
assert data["schema"] == 1
for key, value in pins.items():
    assert data[key] == value, key
raw = (pin / "input/sources.sha256").read_bytes()
files = {}
for line in raw.decode().splitlines():
    sha, name = line.split("  ", 1)
    assert re.fullmatch("[0-9a-f]{64}", sha) and name not in files
    files[name] = sha
assert data["inputs"]["files"] == files
assert data["inputs"]["sources_sha256"] == hashlib.sha256(raw).hexdigest()
assert data["inputs"]["count"] == len(files)
assert files["candidate.tar"] == data["candidate_tar_sha256"]
assert files["parent.tar"] == data["parent_tar_sha256"]
assert files["previous.json"] == data["prior_report_json_sha256"]
assert files["health.json"] == data["health_report_json_sha256"]
assert files["files"] == data["files_sha256"] and files["names"] == data["names_sha256"]
assert data["outcomes"]["APPLY"] == "SKIPPED" and data["outcomes"]["HOST_READY"] == "BLOCKED"
assert data["install_possible"] is False
for field in ("candidate", "task_sha", "card_sha256", "bundle_sha256",
              "candidate_tar_sha256", "parent_tar_sha256"):
    assert data[field] in md, field
print("REPORT_PINS=PASS")
PY
~~~

Укажите PIN, TREE, TARGET_HEADS, INPUTS, REPRO, FOCUS, PARENT, REGRESSION, COMPARE, CONTRACTS и OVERALL. Для каждого этапа передайте RC, длительность, число прошедших, отказов и пропусков, SHA-256 JUnit, логов и сравнения. В REPRO укажите реально полученный исход, строку отказа и ожидаемое поведение. REPRO=PASS только при подтверждённом отбрасывании первой сборки старым кодом. В FOCUS укажите число сборок и применений, отбрасываний, сохранённых проб и проверок после применения. В REGRESSION передайте группы и причины всех пропусков. В COMPARE укажите число сохранённых и новых случаев. При пропуске обязательного этапа или неполном воспроизведении укажите BLOCKED, при подтверждённой ошибке кандидата FAIL.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
