# ThinkCentre · P1 · Пять ступеней проверки профилей при параллельных сканах

**Flash · задание `p1-spare-profile-series-2026-12-28-0162c1bf` · 28 декабря 2026 года.**

[Приёмка](https://github.com/1521572-lang/xgw/blob/e22ea99f2d445f363597cd28f3d10fe77d0a60bd/docs/reports/p1-spare-profile-batching-2026-12-28-239b938e.md) подтвердила 13/13 на новом демоне. На старом коде второй запрос запасного помечал первую сборку на отбрасывание. Для трёх запасных исправление дало две сборки, два применения и ноль отбрасываний. Сравните результаты старого и исправленного демона на нескольких последовательных ступенях при одинаковом порядке сканов.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/0162c1bf70270ad741cd74df5cd51c6ad77979b9) | `0162c1bf70270ad741cd74df5cd51c6ad77979b9` |
| Родитель и основа бандла | `239b938e736e768b6b52371dcbb7e35f39f37a6f` |
| Старая версия для сравнения | `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| reference.tar | `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Ref | `refs/heads/codex/spare-profile-series-20261228` |
| SHA-256 бандла | `b9093a43b5b88263db4383fbc38ed268341f92cb9f2abcb8453c3da66f89e8c8` |
| candidate.tar | `a272cd5f43e5c82c17037dfb40b3d5f55c7a4c639f1f660c9450e1216eaed862` |
| parent.tar | `536e4c115a40406c8a65006dac9d066cb04092ae4b8fd2f09a98db77359792b7` |
| Отчёт и ТЗ | `e22ea99f2d445f363597cd28f3d10fe77d0a60bd` / `33e199ed20faa1c0c0f50cfc3bb888d25f87a548` |
| Ранее согласованный R2 · справочно | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |

| Контрольный JUnit | `28f77d0d08ad1cb65ddd308fcf4fcc04547be05d3ff025bd3b022a732c5fcaf6` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Используйте подменённые ядра, подписки, часы и сеть из тестов. Разрешены только чтение Git и локальные тесты на временных данных. Не читать рабочие файлы XGW, журнал, настройки, БД или подписки. Без проб внешних серверов, действий на шлюзе, установок, запуска служб, изменения порогов, CI, сборки архива, выпуска или слияния. Кандидат наследует исправление демона из 239b938e. Проверка ограничена изолированным стендом. Сохраните приватные результаты до обработки отчёта.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=0162c1bf70270ad741cd74df5cd51c6ad77979b9
parent=239b938e736e768b6b52371dcbb7e35f39f37a6f
base=239b938e736e768b6b52371dcbb7e35f39f37a6f
ref=refs/heads/codex/spare-profile-series-20261228
prev=e22ea99f2d445f363597cd28f3d10fe77d0a60bd
prior=33e199ed20faa1c0c0f50cfc3bb888d25f87a548
pair=docs/reports/p1-spare-profile-batching-2026-12-28-239b938e
card=docs/handoff/P1-SPARE-PROFILE-SERIES-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-spare-profile-series.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-spare-series.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 00773809bf90d33f8e3eddb360cd4e85718b64f1
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$base^")" = 75272266c322da657b2b4d0071f8a2691d01f4b0
test "$(git rev-parse "$prev^^^")" = 0d0805a1876b516175e91fe077391fcbcfc85533
test "$(git rev-parse "$prev^^^^")" = d4c869f3ac2b882a58d49f4874f7763680627eeb
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-SPARE-PROFILE-BATCHING-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '06ebb4d5c8eb45b67ed68bb802870fa0cea2442d69e4412380bf84d2b63344c5  -'

git show "$prior:docs/handoff/artifacts/xgw-p1-spare-profile-batching.bundle" | sha256sum | grep -Fx '6f7289d097a1b48b9230bc56f868b2dc5c53a2ff0ebb483d238c45a2833c09d6  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '3c7c0501cae5b3f79d767cabd8a1877e109bf3a055387c6de4baff884c6b9734  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
b9093a43b5b88263db4383fbc38ed268341f92cb9f2abcb8453c3da66f89e8c8  code.bundle
2d74b37fb7fbe36a91dad22547d69c6fc3a8052076d53d6a62cd5c1149266c8c  previous.json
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
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '536e4c115a40406c8a65006dac9d066cb04092ae4b8fd2f09a98db77359792b7  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
test "$(wc -l <"$pin/files")" -eq 1
grep -Fx tests/test_spare_profile_series.py "$pin/files"
git diff --name-only "$base" "$code" -- "${ship[@]}" >"$pin/release-files"
test ! -s "$pin/release-files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t77')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
a272cd5f43e5c82c17037dfb40b3d5f55c7a4c639f1f660c9450e1216eaed862  candidate.tar
9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
printf '%s  %s\n' 536e4c115a40406c8a65006dac9d066cb04092ae4b8fd2f09a98db77359792b7 "$pin/parent.tar" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin/reference.tar" 75272266c322da657b2b4d0071f8a2691d01f4b0
printf '%s  %s\n' d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b "$pin/reference.tar" | sha256sum --strict -c -
mkdir "$pin/parent" "$pin/reference"
tar -xf "$pin/parent.tar" -C "$pin/parent"
tar -xf "$pin/reference.tar" -C "$pin/reference"
install -m 0400 "$pin/src/tests/test_spare_profile_series.py" "$pin/reference/tests/"
cmp "$pin/reference/tests/test_spare_profile_series.py" "$pin/src/tests/test_spare_profile_series.py"
cmp "$pin/src/src/xgw/daemon.py" "$pin/parent/src/xgw/daemon.py"
git show 75272266c322da657b2b4d0071f8a2691d01f4b0:src/xgw/daemon.py | cmp - "$pin/reference/src/xgw/daemon.py"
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
assert old["job_id"] == "p1-spare-profile-batching-2026-12-28-239b938e" and old["candidate"] == parent == base
assert old["task_sha"] == "33e199ed20faa1c0c0f50cfc3bb888d25f87a548" and old["card_sha256"] == "06ebb4d5c8eb45b67ed68bb802870fa0cea2442d69e4412380bf84d2b63344c5"
assert old["bundle_sha256"] == "6f7289d097a1b48b9230bc56f868b2dc5c53a2ff0ebb483d238c45a2833c09d6" and old["candidate_tar_sha256"] == digest("parent.tar")
assert old["parent"] == "75272266c322da657b2b4d0071f8a2691d01f4b0" and old["parent_tar_sha256"] == digest("reference.tar")
assert old["reference_r2_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert old["health_report_sha"] == "787b6c57094b18847d844641aab5a76cd46a8ed2" and old["health_report_json_sha256"] == digest("health.json")
assert old["prior_report_sha"] == "0d0805a1876b516175e91fe077391fcbcfc85533" and old["prior_report_json_sha256"] == "bf2d1e4af4a629f3f2f35d98f2e1dfbead55c57ef187f1762e64b42efe103522"
assert old["status"] == old["outcomes"]["COMPARE"] == "PASS" and old["install_possible"] is False
assert old["outcomes"]["APPLY"] == "SKIPPED" and old["outcomes"]["HOST_READY"] == "BLOCKED"
assert old["repro"]["rc"] == 1 and "not job.discard" in old["repro"]["assertion"]
assert old["focus"]["tests"] == old["focus"]["passed"] == 13
assert old["focus"]["three_spares"]["builds"] == old["focus"]["three_spares"]["applies"] == 2
assert old["focus"]["three_spares"]["discards"] == 0
assert old["compare"]["preserved"] == 539 and old["compare"]["same_outcomes"]
assert old["regression"]["passed"] == 550 and old["regression"]["skipped"] == 2
assert old["contracts"]["tests"] == old["contracts"]["passed"] == 358
assert old["artifacts"]["contracts_xml"] == "28f77d0d08ad1cb65ddd308fcf4fcc04547be05d3ff025bd3b022a732c5fcaf6"
assert old["artifacts"]["regression_xml"] == "8ebd0d6d101af6b6e52a0a6650f445b189d9f983fc6ade39db76c426a0774bd3"
assert old["release_changed"] == ["src/xgw/daemon.py"]
assert len(read("names").splitlines()) == 38
assert read("release-files") == b""
print(json.dumps(dict(schema=1, job_id="p1-spare-profile-series-2026-12-28-0162c1bf", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="536e4c115a40406c8a65006dac9d066cb04092ae4b8fd2f09a98db77359792b7", prior_report_sha="e22ea99f2d445f363597cd28f3d10fe77d0a60bd", prior_task_sha="33e199ed20faa1c0c0f50cfc3bb888d25f87a548",
    prior_report_md_sha256="3c7c0501cae5b3f79d767cabd8a1877e109bf3a055387c6de4baff884c6b9734", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), names_sha256=digest("names"),
    health_report_sha="787b6c57094b18847d844641aab5a76cd46a8ed2", health_report_json_sha256=digest("health.json"),
    release_changed=[], reference_r2_sha256=old["reference_r2_sha256"],
    reference_sha=old["parent"], reference_tar_sha256=digest("reference.tar")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS. Относительно родителя добавлен только tests/test_spare_profile_series.py, дельта поставки нулевая. Относительно v0.2.0 остаются 38 имён. Сохраните identity.json, heads, files, release-files и names. При расхождении SHA, родителя, цели или дерева прекратите проверку.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к тестам.

## B. Сравнение на одинаковых входах

Используйте готовый TEST_PY с pytest. В reference находится код 75272266 с добавленным тестовым файлом, в src исправленный демон и тот же тест. Оба прогона используют подменённые ядра и событие, которое удерживает первую сборку до получения решений остальных групп. В каждой серии два участника сохраняют свои профили. Треть запасных отвечает на первом пробном профиле, треть на третьем, остальные исчерпывают варианты и возвращаются к базе. В каждом случае сверяйте весь порядок проб и отсутствие лишних проб перед применением. Ожидания относятся к стенду. Измерьте поведение старого кода и запустите все независимые проверки при исправном окружении.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-series.* ]]
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && -x "$test_py" ]]
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/parent.tar" "$pin/reference.tar" "$pin/names" "$pin/files" \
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
        -o addopts= -o junit_family=xunit1 -p no:cacheprovider -ra --tb=short --junitxml="$pin/$phase.xml" "$@") \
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
run_suite reference reference tests/test_spare_profile_series.py
run_suite series src tests/test_spare_profile_series.py
run_suite focus src "${focus[@]}"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/compare.log"
import json
from pathlib import Path
import sys
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
def series(phase):
    path = pin / (phase + ".xml")
    cases = read(path, pin / ("reference" if phase == "reference" else "src"))
    assert len(cases) == 3
    rows = {}
    for case in ElementTree.parse(path).findall(".//testcase"):
        props = case.findall("./properties/property[@name='profile_series']")
        assert len(props) == 1
        data = json.loads(props[0].get("value"))
        size = data["spares"]
        assert size not in rows and case.get("name") == f"test_spare_profile_series[{size}]"
        print(phase, json.dumps(data, sort_keys=True))
        rows[size] = data
    assert set(rows) == {3, 12, 36}
    return cases, rows

ref_cases, reference = series("reference")
new_cases, candidate = series("series")
assert ref_cases.keys() == new_cases.keys()
assert (pin / "reference.rc").read_text().strip() == "1"
assert all(case["outcome"] == "failure" for case in ref_cases.values())
assert (pin / "reference.log").read_text().count('metrics["discards"] == 0') >= 3
assert (pin / "series.rc").read_text().strip() == "0"
assert all(case["outcome"] == "passed" for case in new_cases.values())
for size, row in candidate.items():
    old = reference[size]
    assert row["probes"] == old["probes"] == 11 * size // 3
    assert row["learned"] == old["learned"] == 2 * size // 3
    assert row["restored"] == old["restored"] == size // 3
    assert old["builds"] == row["builds"] == 8
    assert old["discards"] == 3 and old["applies"] == 5
    assert row["discards"] == 0 and row["applies"] == 8
    assert row["rounds"] == old["rounds"] == [2, 2, 2, 1, 1]
focus = read(pin / "focus.xml", Path.cwd())
assert len(focus) == 13 and all(case["outcome"] == "passed" for case in focus.values())
assert (pin / "focus.rc").read_text().strip() == "0"
print("COMPARE=PASS", "SERIES=3/3", "FOCUS=13/13")
PY
~~~

Проверяемая гипотеза для каждого размера — восемь сборок в обоих вариантах. На старом коде ожидаются три отбрасывания и пять применений. На новом ожидаются восемь применений без отбрасываний. Отдельно укажите, если прежний и новый демон выполняют разное число проб. Подтвердите 11, 44 и 132 пробы, сохранение двух участников, завершение всех проб и возврат 1, 4 и 12 запасных на базу. Укажите, что увеличение числа применений в этом сценарии требует отдельной оценки перед выводами о частоте сборок на шлюзе.

## C. Сохранение прежних контрактов наблюдения

Повторите 358 проверок из отчёта e22ea99f в том же изолированном checkout кандидата. Сверьте число случаев по каждой группе. Используйте тот же набор из семи групп. Укажите результаты всех случаев и SHA-256 JUnit.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-series.* ]]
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

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-spare-profile-series-2026-12-28-0162c1bf.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-spare-profile-series-2026-12-28-0162c1bf <<'PY'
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
assert files["reference.tar"] == data["reference_tar_sha256"]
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

Укажите PIN, TREE, TARGET_HEADS, INPUTS, REFERENCE, SERIES, FOCUS, COMPARE, CONTRACTS и OVERALL. Для каждого этапа передайте RC, длительность, число прошедших, отказов и пропусков, SHA-256 JUnit, логов и сравнения. В REFERENCE и SERIES передайте метрики отдельно для 3, 12 и 36 запасных, включая число проб, сборок по шагам, применений, отбрасываний, успешных и восстановленных профилей. Для REFERENCE ожидаются три отказа только на проверке отсутствия отбрасывания. Укажите фактические показатели, даже если они отличаются от ожидаемых. Для SERIES нужны 3/3 без пропусков и сохранение всех маршрутов проб. В FOCUS нужны прежние 13/13, в CONTRACTS 358/358. При пропуске обязательного этапа или неполном воспроизведении укажите BLOCKED, при подтверждённой ошибке кандидата FAIL.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
