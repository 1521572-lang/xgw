# ThinkCentre · P1 · Профили и состояние участников при DEGRADED

**Flash · задание `p1-mobile-profile-trace-2026-12-28-fd97bd18` · 28 декабря 2026 года.**

[Преддопуск](https://github.com/1521572-lang/xgw/blob/a3954d2f3808608d879abaaec3987733e9352337/docs/reports/p1-mobile-profile-quiet-2026-12-28-2271ca80.md) завершился после первого снимка со статусом DEGRADED. Четыре участника из пяти были доступны, один недоступен. Все 326 тестов прошли. [Установка](https://github.com/1521572-lang/xgw/blob/61e0279953a2bc3254efc12e5f437ba89714db99/docs/reports/p1-mobile-apply-r9-2026-12-28-2271ca80.md) остановилась до действий на шлюзе. Выясните, повторяется ли отказ у одного участника, восстанавливается ли он или меняется состав группы. Сопоставьте изменения профилей и сборки с переходами состояния.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/fd97bd1896cabb908c95a58c513e2a2d38581478) | `fd97bd1896cabb908c95a58c513e2a2d38581478` |
| Родитель и основа бандла | `2271ca80f81f8b1cc1d25b31c23fd113ce82e152` |
| Ref | `refs/heads/codex/mobile-profile-trace-20261228` |
| SHA-256 бандла | `629a9771588d93b9928a3914fd8bb949eab4d4f16917c68508339f5aed5a2d24` |
| candidate.tar | `9b19ee6e1765c285de9b6872cab5addd9ed7452fe8582e25b2a389b3a9fef14c` |
| parent.tar | `72183b2cc532dadf84ac7b526d3dba1c41c9f7dc3f68a00ec632bf937c0a5e75` |
| Отчёт и ТЗ | `61e0279953a2bc3254efc12e5f437ba89714db99` / `1432d2aa7bd0c2a462cc1f5c4ac9b37093cb1fc9` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Контрольный JUnit | `826a12ca5d61ad70f9a7f559f89fa95121cd7cc9c64408afea212af310c28c26` |

**Границы.** Только Flash на ThinkCentre. Обычный пользователь без sudo. Разрешены временные файлы, изолированные тесты, чтение состояния xgw.service и подсчёт событий его журнала за период наблюдения. Не читать рабочие конфигурации, БД или подписки. Не изменять приоритеты, службы, сеть, правила, режим, настройки, пороги ротации и действующие копии. Не запускать GUI, запросы панели, дополнительные пробы, проверку скорости или серверов, принудительную ротацию, daemon-reload, перезапуск, новый преддопуск, установку, откат, выпуск или слияние. Сохраните локально только агрегаты. После отчёта ожидайте следующего задания.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=fd97bd1896cabb908c95a58c513e2a2d38581478
parent=2271ca80f81f8b1cc1d25b31c23fd113ce82e152
base=2271ca80f81f8b1cc1d25b31c23fd113ce82e152
ref=refs/heads/codex/mobile-profile-trace-20261228
prev=61e0279953a2bc3254efc12e5f437ba89714db99
prior=1432d2aa7bd0c2a462cc1f5c4ac9b37093cb1fc9
pair=docs/reports/p1-mobile-apply-r9-2026-12-28-2271ca80
card=docs/handoff/P1-MOBILE-PROFILE-TRACE-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-profile-trace.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-profile-trace.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = a3954d2f3808608d879abaaec3987733e9352337
test "$(git rev-parse "$prev^^")" = 149e949a63efc1c942f52587bc8f239f68de84b2
test "$(git rev-parse "$prev^^^")" = "$prior"
test "$(git rev-parse "$prior^")" = 1d42765342bab302323edb864cb2b56b857c2290
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-APPLY-R9-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx 'd2e9d545047cd7fb7cc57ccdf000a1f6775bd8197d3e91a7812c3d0d77a29695  -'
git show 1d42765342bab302323edb864cb2b56b857c2290:docs/handoff/artifacts/xgw-p1-mobile-profile-quiet.bundle | sha256sum | grep -Fx '42795e1356d9e8918bd758b539869f139b144075fc0e6ea5df53d17bb024b525  -'
git show 1d42765342bab302323edb864cb2b56b857c2290:docs/handoff/P1-MOBILE-PROFILE-QUIET-THINKCENTRE-2026-12-28.md | sha256sum | grep -Fx '2874dfc00232f6a88b699f4bee193bfbf913a0dc84d36e73449fbae7f41d49fc  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '6f75f8bc483471163b095939cafb805105cc9e4b38c2a921fbc9ad2ff9722a76  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
629a9771588d93b9928a3914fd8bb949eab4d4f16917c68508339f5aed5a2d24  code.bundle
ed8b4350d9ce14d0271aa37810e6f6113692a8d2d037b6a788412b8d52216b19  previous.json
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
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-profile-quiet-2026-12-28-2271ca80.json)" = a3954d2f3808608d879abaaec3987733e9352337
git show "$prev:docs/reports/p1-mobile-profile-quiet-2026-12-28-2271ca80.md" | sha256sum | grep -Fx 'e9f9b44b87a54a6adcb49f8d43d88d78970ee72925e9a45f5c1b640264b6bceb  -'
git show "$prev:docs/reports/p1-mobile-profile-quiet-2026-12-28-2271ca80.json" >"$pin/health.json"
printf '%s  %s\n' 4186855991dfa026410ecb68c5ca1c637e2ac5366c96ab028f149fff9899699b "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '72183b2cc532dadf84ac7b526d3dba1c41c9f7dc3f68a00ec632bf937c0a5e75  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(wc -l <"$pin/files")" -eq 2
grep -Fx docs/helpers/release_health_watch.py "$pin/files"
grep -Fx tests/test_release_health_watch.py "$pin/files"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
9b19ee6e1765c285de9b6872cab5addd9ed7452fe8582e25b2a389b3a9fef14c  candidate.tar
a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
tree_rc=0
/usr/bin/python3 -I -B "$pin/src/docs/helpers/release_integration_preflight.py" \
    --repo "$(git rev-parse --show-toplevel)" --accepted "$base" --candidate "$code" \
    --target "$target" >"$pin/tree.json" || tree_rc=$?
test "$tree_rc" = 0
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
assert old["job_id"] == "p1-mobile-apply-r9-2026-12-28-2271ca80" and old["candidate"] == parent == base
assert old["task_sha"] == "1432d2aa7bd0c2a462cc1f5c4ac9b37093cb1fc9" and old["card_sha256"] == "d2e9d545047cd7fb7cc57ccdf000a1f6775bd8197d3e91a7812c3d0d77a29695"
assert old["bundle_sha256"] == "42795e1356d9e8918bd758b539869f139b144075fc0e6ea5df53d17bb024b525" and old["candidate_tar_sha256"] == "72183b2cc532dadf84ac7b526d3dba1c41c9f7dc3f68a00ec632bf937c0a5e75"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["baseline_sha256"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert old["prior_report_sha"] == "a3954d2f3808608d879abaaec3987733e9352337" and old["prior_task_sha"] == "1d42765342bab302323edb864cb2b56b857c2290"
assert old["prior_report_md_sha256"] == "e9f9b44b87a54a6adcb49f8d43d88d78970ee72925e9a45f5c1b640264b6bceb"
assert old["prior_report_json_sha256"] == digest("health.json")
assert old["status"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["apply_started"] is False and old["host_touched"] is False
health = json.loads(read("health.json"))
assert health["job_id"] == "p1-mobile-profile-quiet-2026-12-28-2271ca80" and health["candidate"] == parent
assert health["task_sha"] == "1d42765342bab302323edb864cb2b56b857c2290" and health["card_sha256"] == "2874dfc00232f6a88b699f4bee193bfbf913a0dc84d36e73449fbae7f41d49fc"
assert health["bundle_sha256"] == "42795e1356d9e8918bd758b539869f139b144075fc0e6ea5df53d17bb024b525" and health["candidate_tar_sha256"] == "72183b2cc532dadf84ac7b526d3dba1c41c9f7dc3f68a00ec632bf937c0a5e75"
assert health["status"] == "BLOCKED" and health["outcomes"]["HOST_READY"] == "BLOCKED"
assert health["contracts"]["tests"] == health["contracts"]["passed"] == 326
assert health["contracts"]["failed"] == health["contracts"]["rc"] == 0
assert health["prior_xml"]["all_preserved"] and health["prior_xml"]["added_tests"] == 10
assert health["artifacts"]["contracts_xml"] == "826a12ca5d61ad70f9a7f559f89fa95121cd7cc9c64408afea212af310c28c26"
assert health["inputs"]["files"]["baseline.tar.gz"] == old["baseline_sha256"]
assert health["inputs"]["files"]["candidate.tar.gz"] == old["archive_sha256"]
assert health["artifacts"]["observe_result"] == "165907a4836bfe197656ffd977c7981b10ed39e2aa9e402d5d2beca414344937"
obs = health["observation"]
assert obs["rc"] == 3 and obs["reads"] == obs["completed"] == 1
assert obs["reason"] == "XGW_GATEWAY_NOT_HEALTHY" and obs["start_fresh_check"] is False
assert obs["last"]["state"] == "DEGRADED" and obs["last"]["members"] == dict(alive=4, dead=1, unmeasured=0)
assert obs["last"]["kind"] == "complete" and obs["profile_activity"]["samples"] == 0
assert health["readiness"]["status"] == "SKIPPED" and old["precondition"]["readiness_status"] == "BLOCKED"
assert old["outcomes"]["CONSOLE"] == "SKIPPED"
assert old["update_started"] is False and old["rollback_required"] is False
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=73)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-profile-trace-2026-12-28-fd97bd18", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="72183b2cc532dadf84ac7b526d3dba1c41c9f7dc3f68a00ec632bf937c0a5e75", prior_report_sha="61e0279953a2bc3254efc12e5f437ba89714db99", prior_task_sha="1432d2aa7bd0c2a462cc1f5c4ac9b37093cb1fc9",
    prior_report_md_sha256="6f75f8bc483471163b095939cafb805105cc9e4b38c2a921fbc9ad2ff9722a76", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="a3954d2f3808608d879abaaec3987733e9352337", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. Относительно родителя изменены только наблюдатель и его тесты. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к наблюдению.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта a3954d2f, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

~~~bash
set -euo pipefail
umask 077
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/names" "$pin/previous.json" "$pin/health.json" "$pin/input/"
copy_input() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "$name" | tee -a "$pin/inputs.log"
    elif [[ "$src" = /* && ! -L "$src" ]] &&
        printf '%s  %s\n' "$digest" "$src" | sha256sum --strict --status -c -; then
        install -m 0400 -- "$src" "$pin/input/$name"
        printf '%s=PASS\n' "$name" | tee -a "$pin/inputs.log"
    else
        printf '%s=FAIL\n' "$name" | tee -a "$pin/inputs.log"
    fi
}
copy_input "${XGW_BASELINE_ARCHIVE:-}" baseline.tar.gz ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
copy_input "${XGW_R2_ARCHIVE:-}" candidate.tar.gz 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
test "$(wc -c <"$pin/input/baseline.tar.gz")" -eq 2210773
test "$(wc -c <"$pin/input/candidate.tar.gz")" -eq 2231692
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml 826a12ca5d61ad70f9a7f559f89fa95121cd7cc9c64408afea212af310c28c26
fi
(cd "$pin/input" && sha256sum -- * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum "$pin/input/sources.sha256"
cd "$pin/src"
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && $EUID != 0 ]]
mkdir -m 700 "$pin/contract-home" "$pin/contract-tmp"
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
    if [[ -n ${PRIOR_XML:-} ]]; then test -f "$pin/input/prior.xml"; fi
    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 334 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 86, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 25,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 326 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() <= cases.keys()
    added = cases.keys() - old.keys()
    assert len(added) == 8
    assert Counter(name.split("::")[0].split(".")[-1] for name in added) == {
        "test_release_health_watch": 8,
    }
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=326/326")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны 334/334, включая 326 предыдущих и восемь новых проверок наблюдателя. Сверьте обе копии архивов и сохраните SHA-256 JUnit. При ошибке привязки, входов или тестов остановитесь и опубликуйте отчёт.

## C. Пассивное наблюдение за участниками и профилями

Один запуск --profile-trace с шагом 10 с на 20 минут. При DEGRADED продолжайте пассивное чтение. Отдельно считайте завершённые снимки с отказом, число разных недоступных участников, восстановления и изменения состава. Сравните изменения профилей участников и запасных между соседними снимками в той же роли. Совпадение участника в двух группах событий за период само по себе не доказывает причину отказа. При смене процесса, нарушении времени или неполных данных зафиксируйте причину остановки без повторного запуска.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-profile-trace.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
mkdir -m 700 "$pin/observe"
observe_rc=0
date -u +%FT%TZ >"$pin/observe/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 15s 22m /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --rotation-journal --profile-trace >"$pin/observe/result.json" 2>"$pin/observe/read.log" || observe_rc=$?
date -u +%FT%TZ >"$pin/observe/end"
printf 'OBSERVATION RC=%s\n' "$observe_rc" | tee "$pin/observe/rc.log"
(cd "$pin/observe" && sha256sum result.json read.log rc.log start end >observe.sha256)
if [[ $observe_rc == 0 || $observe_rc == 3 ]]; then
    /usr/bin/python3 -I -B - "$pin/observe/result.json" "$observe_rc" <<'PY'
import json, sys
from pathlib import Path
observed = json.loads(Path(sys.argv[1]).read_bytes())
assert observed["status"] == ("OBSERVED" if sys.argv[2] == "0" else "BLOCKED")
counts = observed["checkpoint_failures"]
assert counts.keys() <= {"alive", "dead", "unmeasured", "removed", "gap", "pending"}
assert all(type(count) is int and count >= 0 for count in counts.values())
assert len(observed["samples"]) == sum(observed[k] for k in ("completed", "checkpoints", "repeated"))
assert sum(counts.values()) <= sum(row["members"]["dead"] for row in observed["samples"]
                                   if row["kind"] == "checkpoint")
activity = observed["profile_activity"]
assert observed["profile_trace_limit_s"] == 1200 and len(observed["samples"]) <= 121
assert activity["required_s"] == 300 and activity["samples"] <= len(observed["samples"])
assert 0 <= activity["current_s"] <= activity["longest_s"] <= 1200
assert activity["changes"].keys() <= {"members", "spares"}
for role in ("members", "spares"):
    assert 0 <= activity["distinct"][role] <= activity["changes"].get(role, 0)
assert observed["start_fresh_check"] is False
assert activity["unavailable_complete_reads"] <= observed["completed"]
assert activity["unavailable_with_profile_changes"] <= min(
    activity["unavailable_distinct"], activity["distinct"]["members"])
if observed["status"] == "OBSERVED":
    assert len(observed["samples"]) == activity["samples"] == 121
print("OBSERVATION", observed["status"], "START_FRESH_CHECK", observed["start_fresh_check"])
print("CHECKPOINT_FAILURES", counts)
PY
fi
~~~

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-profile-trace-2026-12-28-fd97bd18.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-profile-trace-2026-12-28-fd97bd18 <<'PY'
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
for field in ("candidate", "task_sha", "card_sha256", "bundle_sha256",
              "candidate_tar_sha256", "parent_tar_sha256"):
    assert data[field] in md, field
print("REPORT_PINS=PASS")
PY
~~~

Укажите PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, OBSERVATION и OVERALL. Передайте все группы, число прежних и новых случаев, фактические RC и SHA-256 JUnit, входов, observe/result.json и observe/observe.sha256. В artifacts укажите observe_result и observe_manifest.

В observation передайте UTC начала и конца, длительность, RC, статус, причину, число чтений, completed, checkpoints, repeated, completed_states, completed_decisions, checkpoint_failures, events, blockers, last, last_complete и все счётчики profile_activity. Из журнала укажите статус, видимые события и источники изменений профиля. Укажите, сколько раз отсутствовал участник на завершённых снимках, сколько разных участников были недоступны и у скольких из них также менялся профиль. Сохраните разграничение восстановления и замены. При неполном интервале или недоступном журнале укажите BLOCKED и сохраните доступные агрегаты. При ошибке кода укажите FAIL. При успешном чтении и сверке укажите OBSERVATION=PASS даже при наличии DEGRADED.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. При запуске наблюдателя укажите start_fresh_check=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
