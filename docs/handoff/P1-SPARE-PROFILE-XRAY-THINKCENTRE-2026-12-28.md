# ThinkCentre · P1 · Проверка профилей запасных на Xray 26.11.9

**Flash · задание `p1-spare-profile-xray-2026-12-28-8a6def83` · 28 декабря 2026 года.**

[Сравнение на стенде](https://github.com/1521572-lang/xgw/blob/3aba968858c8d4dc18a27823172bf7b527d20c6f/docs/reports/p1-spare-profile-series-2026-12-28-0162c1bf.md) показало восемь сборок в каждой серии из 3, 12 и 36 запасных. После исправления число отбрасываний снизилось с трёх до нуля, число применений выросло с пяти до восьми. Проверьте каждую из 24 конфигураций на штатном Xray, включая возврат к базе. Повторите два теста, пропущенных при отсутствии XGW_XRAY_BIN в [регрессии](https://github.com/1521572-lang/xgw/blob/e22ea99f2d445f363597cd28f3d10fe77d0a60bd/docs/reports/p1-spare-profile-batching-2026-12-28-239b938e.md).

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/8a6def8365d1d6b77fb9979e6ac5e28ae3f78975) | `8a6def8365d1d6b77fb9979e6ac5e28ae3f78975` |
| Родитель и основа бандла | `0162c1bf70270ad741cd74df5cd51c6ad77979b9` |
| [Xray-linux-64.zip](https://github.com/1521572-lang/xgw/blob/eea2448ab81e9e8319078036644fc7197503a34f/docs/reports/2026-12-19T1715Z_p1-noble-xray-native-inventory.md) | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |
| Xray 26.11.9 · Linux amd64 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| geoip.dat | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |
| geosite.dat | `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| Ref | `refs/heads/codex/spare-profile-xray-20261228` |
| SHA-256 бандла | `b076dd5e727873fae0ed0080017239ed7d0a7667d6e44247e0fa667f50adc2b5` |
| candidate.tar | `9c4326e06663e48bcad8a0bc57d716fee5186a59de12a6d624063a79d1e8b3f8` |
| parent.tar | `a272cd5f43e5c82c17037dfb40b3d5f55c7a4c639f1f660c9450e1216eaed862` |
| Отчёт и ТЗ | `3aba968858c8d4dc18a27823172bf7b527d20c6f` / `46bdc42ad47150e750b6dbee326d6b522ea6b3b1` |
| Ранее согласованный R2 · справочно | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| Контрольный JUnit | `50691bb019be85708d8c6ed57285badf90eafb5ceb3952fc0389f33b618f5aee` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Используйте подменённые ядра, подписки, часы и сеть из тестов. Для проверки конфигураций разрешены только команды version и run -test у локальной копии Xray из принятого комплекта. Разрешены только чтение Git и локальные тесты на временных данных. Не читать рабочие файлы XGW, журнал, настройки, БД или подписки. Без проб внешних серверов, действий на шлюзе, установок, запуска служб, изменения порогов, CI, сборки архива, выпуска или слияния. Кандидат наследует исправление демона из 239b938e. Проверка ограничена изолированным стендом. Сохраните приватные результаты до обработки отчёта.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=8a6def8365d1d6b77fb9979e6ac5e28ae3f78975
parent=0162c1bf70270ad741cd74df5cd51c6ad77979b9
base=0162c1bf70270ad741cd74df5cd51c6ad77979b9
ref=refs/heads/codex/spare-profile-xray-20261228
prev=3aba968858c8d4dc18a27823172bf7b527d20c6f
prior=46bdc42ad47150e750b6dbee326d6b522ea6b3b1
pair=docs/reports/p1-spare-profile-series-2026-12-28-0162c1bf
card=docs/handoff/P1-SPARE-PROFILE-XRAY-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-spare-profile-xray.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-spare-xray.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 1c3c4735e97211dfbec21ca8d48d05298f859dea
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$base^")" = 239b938e736e768b6b52371dcbb7e35f39f37a6f
test "$(git rev-parse "$prev^^^")" = e22ea99f2d445f363597cd28f3d10fe77d0a60bd
test "$(git rev-parse "$prev^^^^")" = 00773809bf90d33f8e3eddb360cd4e85718b64f1
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-SPARE-PROFILE-SERIES-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx 'f3bcad0d4dc759154e02bd3fd04a1cdd66a4c40c2e1f79886a03795f09a5843f  -'

git show "$prior:docs/handoff/artifacts/xgw-p1-spare-profile-series.bundle" | sha256sum | grep -Fx 'b9093a43b5b88263db4383fbc38ed268341f92cb9f2abcb8453c3da66f89e8c8  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '8045e1b1146974796de40388d5537087d368d5422297c62bc49bbe72b03d646c  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
b076dd5e727873fae0ed0080017239ed7d0a7667d6e44247e0fa667f50adc2b5  code.bundle
6e23d50e161428dfa69eade3352b166f1f6830dd283a98f96c7db688ff5f4e32  previous.json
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
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'a272cd5f43e5c82c17037dfb40b3d5f55c7a4c639f1f660c9450e1216eaed862  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
test "$(wc -l <"$pin/files")" -eq 1
grep -Fx tests/test_spare_profile_series.py "$pin/files"
git diff --name-only "$base" "$code" -- "${ship[@]}" >"$pin/release-files"
test ! -s "$pin/release-files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t78')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
9c4326e06663e48bcad8a0bc57d716fee5186a59de12a6d624063a79d1e8b3f8  candidate.tar
9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
printf '%s  %s\n' a272cd5f43e5c82c17037dfb40b3d5f55c7a4c639f1f660c9450e1216eaed862 "$pin/parent.tar" | sha256sum --strict -c -
mkdir "$pin/parent"
tar -xf "$pin/parent.tar" -C "$pin/parent"
cmp "$pin/src/src/xgw/daemon.py" "$pin/parent/src/xgw/daemon.py"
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
assert old["job_id"] == "p1-spare-profile-series-2026-12-28-0162c1bf"
assert old["candidate"] == parent == base and old["parent"] == "239b938e736e768b6b52371dcbb7e35f39f37a6f"
assert old["task_sha"] == "46bdc42ad47150e750b6dbee326d6b522ea6b3b1" and old["task_sha256"] == old["card_sha256"] == "f3bcad0d4dc759154e02bd3fd04a1cdd66a4c40c2e1f79886a03795f09a5843f"
assert old["bundle_sha256"] == "b9093a43b5b88263db4383fbc38ed268341f92cb9f2abcb8453c3da66f89e8c8" and old["bundle_ref"] == "refs/heads/codex/spare-profile-series-20261228"
assert old["candidate_tar_sha256"] == digest("parent.tar")
assert old["reference_r2_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert old["health_report_sha"] == "787b6c57094b18847d844641aab5a76cd46a8ed2"
assert old["health_report_json_sha256"] == digest("health.json")
assert old["prior_report_sha"] == "e22ea99f2d445f363597cd28f3d10fe77d0a60bd" and old["prior_task_sha"] == "33e199ed20faa1c0c0f50cfc3bb888d25f87a548"
assert old["prior_report_json_sha256"] == "2d74b37fb7fbe36a91dad22547d69c6fc3a8052076d53d6a62cd5c1149266c8c"
assert old["status"] == old["outcomes"]["COMPARE"] == "PASS"
assert old["install_possible"] is False
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["contracts"]["passed"] == 358 and old["artifacts"]["contracts_xml"] == "50691bb019be85708d8c6ed57285badf90eafb5ceb3952fc0389f33b618f5aee"
assert old["series_run"]["passed"] == 3 and old["focus_run"]["passed"] == 13
assert old["reference_run"]["failed"] == 3 and old["reference_run"]["rc"] == 1
assert old["compare"]["probes_equal"] == [11, 44, 132]
assert old["compare"]["old"] == dict(discards=3, applies=5)
assert old["compare"]["new"] == dict(discards=0, applies=8)
assert old["compare"]["participants_preserved"] == 2 and old["compare"]["all_probes_completed"]
assert len(read("names").splitlines()) == 38
assert read("release-files") == b""
print(json.dumps(dict(schema=1, job_id="p1-spare-profile-xray-2026-12-28-8a6def83", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="a272cd5f43e5c82c17037dfb40b3d5f55c7a4c639f1f660c9450e1216eaed862", prior_report_sha="3aba968858c8d4dc18a27823172bf7b527d20c6f", prior_task_sha="46bdc42ad47150e750b6dbee326d6b522ea6b3b1",
    prior_report_md_sha256="8045e1b1146974796de40388d5537087d368d5422297c62bc49bbe72b03d646c", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), names_sha256=digest("names"),
    health_report_sha="787b6c57094b18847d844641aab5a76cd46a8ed2", health_report_json_sha256=digest("health.json"),
    release_changed=[], reference_r2_sha256=old["reference_r2_sha256"],
    xray_version="26.11.9", xray_sha256="e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS. Относительно родителя изменён только tests/test_spare_profile_series.py, дельта поставки нулевая. Относительно v0.2.0 остаются 38 имён. Сохраните identity.json, heads, files, release-files и names. При расхождении SHA, родителя, цели или дерева прекратите проверку.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к тестам.

## B. Повторение серии и целевых проверок

Выполните все этапы в одном сеансе Bash. Используйте готовый TEST_PY с pytest. Сначала повторите три серии и 13 целевых проверок без Xray. Для каждой серии сверьте число проб, сохранение двух участников, порядок переходов, закрепление и возврат запасных к базе. В каждом случае ожидаются восемь сборок и восемь применений без отбрасываний.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-xray.* ]]
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && -x "$test_py" ]]
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/parent.tar" "$pin/names" "$pin/files" \
    "$pin/release-files" "$pin/previous.json" "$pin/health.json" "$pin/input/"
(cd "$pin/input" && sha256sum -- * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum "$pin/input/sources.sha256"
run_suite() {
    local phase=$1 checkout=$2 rc=0
    local -a native_env=()
    if [[ $phase == native ]]; then
        native_env=(XGW_XRAY_BIN="$pin/xray/xray" XRAY_LOCATION_ASSET="$pin/xray")
    fi
    shift 2
    mkdir -m 700 "$pin/$phase-home" "$pin/$phase-tmp" "$pin/$phase-root"
    test ! -e "$pin/pytest-$phase"
    date -u +%FT%TZ >"$pin/$phase.start"
    (cd "$pin/$checkout" && env -i HOME="$pin/$phase-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        XGW_ROOT="$pin/$phase-root" TMPDIR="$pin/$phase-tmp" PYTHONPATH=.:src:tests \
        "${native_env[@]}" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 10s 15m "$test_py" -B -P -m pytest \
        --basetemp="$pin/pytest-$phase" -o addopts= -o junit_family=xunit1 -p no:cacheprovider -ra --tb=short --junitxml="$pin/$phase.xml" "$@") \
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
run_suite series src tests/test_spare_profile_series.py::test_spare_profile_series
run_suite focus src "${focus[@]}"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/series-check.log"
import json, sys
from pathlib import Path
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
for phase, count in (("series", 3), ("focus", 13)):
    cases = read(pin / (phase + ".xml"), Path.cwd())
    assert len(cases) == count and all(case["outcome"] == "passed" for case in cases.values())
    assert (pin / (phase + ".rc")).read_text().strip() == "0"
previous = json.loads((pin / "input/previous.json").read_bytes())["series_run"]["rows"]
sizes = set()
for case in ElementTree.parse(pin / "series.xml").iter("testcase"):
    props = case.findall("./properties/property[@name='profile_series']")
    assert len(props) == 1
    row = json.loads(props[0].get("value"))
    size = row["spares"]
    assert size not in sizes and case.get("name") == f"test_spare_profile_series[{size}]"
    sizes.add(size)
    old = previous[str(size)]
    for key in ("probes", "learned", "restored", "builds", "rounds"):
        assert row[key] == old[key], key
    assert row["applies"] == old["new_applies"] == 8
    assert row["discards"] == old["new_discards"] == 0
    print(json.dumps(row, sort_keys=True))
assert sizes == {3, 12, 36}
print("SERIES=PASS 3/3 FOCUS=PASS 13/13")
PY
~~~

Для групп 3, 12 и 36 запасных ожидаются соответственно 11, 44 и 132 пробы, закрепление 2, 8 и 24 профилей, возврат 1, 4 и 12 запасных к базе. Сверьте число сборок по ступеням [2, 2, 2, 1, 1] с предыдущим отчётом. При отдельном отказе сохраните его и выполните независимые этапы C и D при исправном окружении.

## C. Сохранение прежних контрактов наблюдения

Повторите 358 проверок из отчёта 3aba9688 в том же изолированном checkout кандидата. Сверьте число случаев по каждой группе. Используйте тот же набор из семи групп. Укажите результаты всех случаев и SHA-256 JUnit.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-xray.* ]]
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

## D. Нативная проверка Xray

Используйте архив Xray-linux-64.zip из принятого локального комплекта. Укажите его абсолютный путь в XGW_STABLE_ARCHIVE или задайте XGW_INPUT_DIR с этим файлом. Если есть только распакованный комплект, задайте XGW_XRAY_BIN с абсолютным путём к его ELF. Оба файла геоданных должны лежать рядом с ним. Используйте только файлы стенда. При отсутствии комплекта или несовпадении хешей остановите этот этап до запуска Xray, отметьте XRAY=BLOCKED и сохраните итоги B и C. Не скачивайте файлы и не используйте рабочие бинарники.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-xray.* ]]
mkdir -m 700 "$pin/xray" "$pin/xray-home" "$pin/xray-tmp"
archive=${XGW_STABLE_ARCHIVE:-}
if [[ -z $archive && -n ${XGW_INPUT_DIR:-} && -f $XGW_INPUT_DIR/Xray-linux-64.zip ]]; then
    archive="$XGW_INPUT_DIR/Xray-linux-64.zip"
fi
if [[ -n $archive ]]; then
    [[ $archive = /* && -f $archive ]]
    install -m 0400 -- "$archive" "$pin/Xray-linux-64.zip"
    (cd "$pin" && sha256sum --strict -c - <<'PINS'
b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82  Xray-linux-64.zip
PINS
    )
    /usr/bin/python3 -I -B - "$pin" <<'PY'
from pathlib import Path
import sys, zipfile

pin = Path(sys.argv[1])
with zipfile.ZipFile(pin / "Xray-linux-64.zip") as archive:
    for name in ("xray", "geoip.dat", "geosite.dat"):
        (pin / "xray" / name).write_bytes(archive.read(name))
PY
else
    [[ ${XGW_XRAY_BIN:-} = /* && -f $XGW_XRAY_BIN ]]
    install -m 0400 -- "$XGW_XRAY_BIN" "$pin/xray/xray"
    for geo in geoip.dat geosite.dat; do
        install -m 0400 -- "${XGW_XRAY_BIN%/*}/$geo" "$pin/xray/$geo"
    done
fi
(cd "$pin/xray" && sha256sum --strict -c - <<'PINS'
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4  geoip.dat
daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7  geosite.dat
PINS
)
chmod 0700 "$pin/xray/xray"
chmod 0400 "$pin/xray/"*.dat
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
install -m 0400 "$pin/xray/"{xray,geoip.dat,geosite.dat} "$pin/input/"
if [[ -n $archive ]]; then install -m 0400 "$pin/Xray-linux-64.zip" "$pin/input/"; fi
(cd "$pin/input" && sha256sum -- *.tar *.json files names release-files xray *.dat >"$pin/sources.sha256"
    if [[ -n $archive ]]; then sha256sum -- Xray-linux-64.zip >>"$pin/sources.sha256"; fi
    mv "$pin/sources.sha256" sources.sha256
    sha256sum --strict -c sources.sha256)
sha256sum "$pin/input/sources.sha256"
(cd "$pin/xray" && env -i HOME="$pin/xray-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
    TMPDIR="$pin/xray-tmp" XRAY_LOCATION_ASSET="$pin/xray" timeout 15s ./xray version) \
    >"$pin/xray-version.log" 2>&1
grep -E '^Xray 26\.11\.9([ (]|$)' "$pin/xray-version.log"
run_suite native src \
    tests/test_spare_profile_series.py::test_xray_accepts_spare_profile_batches \
    tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting \
    tests/test_fragment.py::test_xray_accepts_managed_finalmask_and_xhttp_xmux
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
for f in xray geoip.dat geosite.dat; do cmp "$pin/xray/$f" "$pin/input/$f"; done
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/native-check.log"
from pathlib import Path
import sys
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
path = pin / "native.xml"
cases = read(path, Path.cwd())
assert len(cases) == 5 and all(case["outcome"] == "passed" for case in cases.values())
assert (pin / "native.rc").read_text().strip() == "0"
expected = {
    "test_xray_accepts_the_config_with_fragmenting",
    "test_xray_accepts_managed_finalmask_and_xhttp_xmux",
}
counts = {}
for case in ElementTree.parse(path).iter("testcase"):
    name = case.get("name")
    if name in expected:
        expected.remove(name)
        continue
    size = int(name.split("[")[-1].rstrip("]"))
    assert name == f"test_xray_accepts_spare_profile_batches[{size}]" and size not in counts
    props = case.findall("./properties/property[@name='xray_checks']")
    assert len(props) == 1
    counts[size] = int(props[0].get("value"))
assert not expected and counts == {3: 8, 12: 8, 36: 8}
print("NATIVE=PASS 5/5", counts, "CONFIGS", sum(counts.values()))
PY
sha256sum "$pin/xray-version.log" "$pin/native-check.log"
~~~

В каждой серии проверяйте конфигурации в порядке их применения. Укажите результат для каждого размера и двух отдельных тестов. При отказе укажите номер применения, тип проверки и обезличенную причину. Если Xray не выдал вердикт, укажите BLOCKED. Валидатор XGW в режиме обычного пользователя исключает вход TUN. Результат подтверждает приём конфигураций валидатором, без запуска туннеля и без измерения времени применения на рабочем шлюзе.

## E. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-spare-profile-xray-2026-12-28-8a6def83.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-spare-profile-xray-2026-12-28-8a6def83 <<'PY'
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
if data["outcomes"]["XRAY"] == "PASS":
    assert files["xray"] == data["xray_sha256"]
    assert files["geoip.dat"] == "283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4"
    assert files["geosite.dat"] == "daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7"
    if "Xray-linux-64.zip" in files:
        assert files["Xray-linux-64.zip"] == "b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82"
    assert data["xray"]["version"] == data["xray_version"] == "26.11.9"
if data["outcomes"]["NATIVE"] == "PASS":
    assert data["outcomes"]["XRAY"] == "PASS"
    assert data["native"]["passed"] == data["native"]["tests"] == 5
    assert data["native"]["skipped"] == data["native"]["failed"] == 0
    assert data["native"]["checks"] == {"3": 8, "12": 8, "36": 8}
    assert data["native"]["checked_configs"] == 24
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

Укажите PIN, TREE, TARGET_HEADS, INPUTS, SERIES, FOCUS, CONTRACTS, XRAY, NATIVE и OVERALL. Для каждого этапа передайте RC, длительность, число прошедших, отказов и пропусков, SHA-256 JUnit и логов. Для SERIES дайте метрики отдельно по трём размерам. В xray.version укажите фактическую версию, в native передайте tests, passed, failed, skipped, checks по размерам и checked_configs. Отдельно укажите исход каждого из двух тестов test_fragment.py. Значения xray_version и xray_sha256 из identity.json обозначают ожидаемые параметры. На полном PASS нужны SERIES 3/3, FOCUS 13/13, CONTRACTS 358/358, XRAY=PASS и NATIVE 5/5 с 24 проверенными конфигурациями. При пропуске обязательного этапа укажите BLOCKED, при подтверждённой ошибке кандидата FAIL.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
