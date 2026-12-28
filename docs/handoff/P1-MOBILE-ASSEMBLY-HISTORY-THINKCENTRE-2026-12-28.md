# ThinkCentre · P1 · Источники и интервалы сборки в окне R2

**Flash · задание `p1-mobile-assembly-history-2026-12-28-e61ed44e` · 28 декабря 2026 года.**

[Преддопуск](https://github.com/1521572-lang/xgw/blob/102c7f10d3219396a1c547ec81b1c6e4b18eb4f0/docs/reports/p1-mobile-followup-clock-2026-12-28-4e197d5b.md) прошёл 306 проверок, включая семь исправленных. В интервале 02:34:59–03:05:05 UTC не было отказов участников. Сборка была занята при 46 чтениях и девять раз сбрасывала отсчёт. Самый длинный подтверждённый интервал составил 147,377 с из необходимых 300. [Установка](https://github.com/1521572-lang/xgw/blob/600034d2b1744e4a750e8273e7d88169acc1862b/docs/reports/p1-mobile-apply-r8-2026-12-28-4e197d5b.md) остановилась до действий на шлюзе. Выясните, какие применения сопровождали сборки в этом интервале и сколько времени прошло между завершением одной сборки и началом следующей.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/e61ed44e852ec4f1b7a427391b95b9f26b95d89c) | `e61ed44e852ec4f1b7a427391b95b9f26b95d89c` |
| Родитель и основа бандла | `4e197d5bae06dec6986afe0576cffa48a36bd5f0` |
| Ref | `refs/heads/codex/mobile-assembly-history-20261228` |
| SHA-256 бандла | `1ea3b6dbd85348396f1aaf3735287531ec3b2903793f63565b080fdb0834dc00` |
| candidate.tar | `29ddce9ab555582e4ab509374b3c2034bbe25b513bd7359520e700a63353e28f` |
| parent.tar | `f24dd5a7e9cb40e2a10c0fb16ddac7d0ed6345d68b12fb881d3c69dd6fa47a3f` |
| Отчёт и ТЗ | `600034d2b1744e4a750e8273e7d88169acc1862b` / `6a9b70912a60db188d2a55772067584f427558e0` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Контрольный JUnit | `d725814263f5ab7cb45cb149a1f338c35eebe98b99118600e1839fb13576f06c` |

**Границы.** Только Flash на ThinkCentre. Обычный пользователь без sudo. Разрешены временные файлы, изолированные тесты, чтение состояния xgw.service и подсчёт событий его журнала за указанный интервал. Не читать рабочие конфигурации, БД или подписки. Не изменять приоритеты, службы, сеть, правила, режим, настройки, пороги ротации и действующие копии. Не запускать GUI, запросы панели, дополнительные пробы, проверку скорости или серверов, принудительную ротацию, daemon-reload, перезапуск, новый преддопуск, установку, откат, выпуск или слияние. Сохраните локально только агрегаты. После отчёта ожидайте следующего задания.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=e61ed44e852ec4f1b7a427391b95b9f26b95d89c
parent=4e197d5bae06dec6986afe0576cffa48a36bd5f0
base=4e197d5bae06dec6986afe0576cffa48a36bd5f0
ref=refs/heads/codex/mobile-assembly-history-20261228
prev=600034d2b1744e4a750e8273e7d88169acc1862b
prior=6a9b70912a60db188d2a55772067584f427558e0
pair=docs/reports/p1-mobile-apply-r8-2026-12-28-4e197d5b
card=docs/handoff/P1-MOBILE-ASSEMBLY-HISTORY-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-assembly-history.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-assembly-history.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 102c7f10d3219396a1c547ec81b1c6e4b18eb4f0
test "$(git rev-parse "$prev^^")" = 7fedfd06a2337a8c101f75a7afa8448e600d349f
test "$(git rev-parse "$prev^^^")" = "$prior"
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-APPLY-R8-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '646adbe963dd9a569917945373a31e749d07275312ef583ddb9e1e9a75ab6373  -'
git show f7923ab2acac3cc2c29604faabfcdb93dbe7dcad:docs/handoff/artifacts/xgw-p1-mobile-followup-clock.bundle | sha256sum | grep -Fx '79af0b3e6db673569e4fca039ace7d93c3434ccf8b9cd7d09f2509a781cf1afe  -'
git show f7923ab2acac3cc2c29604faabfcdb93dbe7dcad:docs/handoff/P1-MOBILE-FOLLOWUP-CLOCK-THINKCENTRE-2026-12-28.md | sha256sum | grep -Fx 'e5696f8eb4614b2b04d9e168921f4955f1173e88c0d7f6e3b47620187585c165  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx 'd3d44516beded28d1033208867103584892d8ede9ecc37f16127610a13fe9c93  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
1ea3b6dbd85348396f1aaf3735287531ec3b2903793f63565b080fdb0834dc00  code.bundle
920b308f08106adb3606d331a16de07debca7df459fda6d01200b9a495834a4b  previous.json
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
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-followup-clock-2026-12-28-4e197d5b.json)" = 102c7f10d3219396a1c547ec81b1c6e4b18eb4f0
git show "$prev:docs/reports/p1-mobile-followup-clock-2026-12-28-4e197d5b.md" | sha256sum | grep -Fx '618b815b89bb822c9451562a63b51f04ff37e5b41be26046d7cdf7adb17a7187  -'
git show "$prev:docs/reports/p1-mobile-followup-clock-2026-12-28-4e197d5b.json" >"$pin/health.json"
printf '%s  %s\n' 9a74805a821707c00bc69c746ee9dc05b8e513756d6bb34cb6323989f178baa2 "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'f24dd5a7e9cb40e2a10c0fb16ddac7d0ed6345d68b12fb881d3c69dd6fa47a3f  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(wc -l <"$pin/files")" -eq 4
grep -Fx docs/helpers/release_health_watch.py "$pin/files"
grep -Fx docs/helpers/rotation_journal.py "$pin/files"
grep -Fx tests/test_release_health_watch.py "$pin/files"
grep -Fx tests/test_rotation_journal.py "$pin/files"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
29ddce9ab555582e4ab509374b3c2034bbe25b513bd7359520e700a63353e28f  candidate.tar
fd412640ec91b4fbe86fbf4611569fdc220fcc4a188ccdd486081e7f286ebc7e  files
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
assert old["job_id"] == "p1-mobile-apply-r8-2026-12-28-4e197d5b" and old["candidate"] == parent == base
assert old["task_sha"] == "6a9b70912a60db188d2a55772067584f427558e0" and old["card_sha256"] == "646adbe963dd9a569917945373a31e749d07275312ef583ddb9e1e9a75ab6373"
assert old["bundle_sha256"] == "79af0b3e6db673569e4fca039ace7d93c3434ccf8b9cd7d09f2509a781cf1afe" and old["candidate_tar_sha256"] == "f24dd5a7e9cb40e2a10c0fb16ddac7d0ed6345d68b12fb881d3c69dd6fa47a3f"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["baseline_sha256"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert old["prior_report_sha"] == "102c7f10d3219396a1c547ec81b1c6e4b18eb4f0" and old["prior_task_sha"] == "f7923ab2acac3cc2c29604faabfcdb93dbe7dcad"
assert old["prior_report_md_sha256"] == "618b815b89bb822c9451562a63b51f04ff37e5b41be26046d7cdf7adb17a7187"
assert old["prior_report_json_sha256"] == digest("health.json")
assert old["status"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["apply_started"] is False and old["host_touched"] is False
health = json.loads(read("health.json"))
assert health["job_id"] == "p1-mobile-followup-clock-2026-12-28-4e197d5b" and health["candidate"] == parent
assert health["task_sha"] == "f7923ab2acac3cc2c29604faabfcdb93dbe7dcad" and health["card_sha256"] == "e5696f8eb4614b2b04d9e168921f4955f1173e88c0d7f6e3b47620187585c165"
assert health["bundle_sha256"] == "79af0b3e6db673569e4fca039ace7d93c3434ccf8b9cd7d09f2509a781cf1afe" and health["candidate_tar_sha256"] == "f24dd5a7e9cb40e2a10c0fb16ddac7d0ed6345d68b12fb881d3c69dd6fa47a3f"
assert health["status"] == "BLOCKED" and health["outcomes"]["HOST_READY"] == "BLOCKED"
assert health["contracts"]["tests"] == health["contracts"]["passed"] == 306
assert health["contracts"]["failed"] == health["contracts"]["rc"] == 0
assert health["contracts"]["followup_failures_fixed"] == 7 and health["contracts"]["followup_cases_passed"] == 9
assert health["artifacts"]["contracts_xml"] == "d725814263f5ab7cb45cb149a1f338c35eebe98b99118600e1839fb13576f06c"
assert health["inputs"]["files"]["baseline.tar.gz"] == old["baseline_sha256"]
assert health["inputs"]["files"]["candidate.tar.gz"] == old["archive_sha256"]
assert health["artifacts"]["ready_result"] == "e01b8c0ff66c83fa7fc94873e1d3ca8e2e2a3626fbd482e2360c94416231b55c"
gate = health["readiness"]
assert gate["rc"] == 3 and gate["seconds"] == 1806
assert gate["start_utc"] == "2026-12-28T02:34:59Z" and gate["end_utc"] == "2026-12-28T03:05:05Z"
assert gate["health_window"]["reason"] == "XGW_HEALTH_WINDOW_TIMEOUT"
assert gate["health_window"]["busy_reads"] == 46 and gate["health_window"]["idle_resets"] == 9
assert gate["health_window"]["longest_idle_s"] == 147.377
assert gate["snapshot"]["state"] == "HEALTHY" and gate["snapshot"]["members"] == dict(alive=5, dead=0, unmeasured=0)
assert gate["snapshot"]["rotation"]["watchdog_phase"] == "checks"
assert gate["snapshot"]["rotation"]["assembly_state"] == "ready"
assert old["precondition"]["readiness_status"] == "BLOCKED" and old["outcomes"]["CONSOLE"] == "SKIPPED"
assert old["update_started"] is False and old["rollback_required"] is False
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=71)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-assembly-history-2026-12-28-e61ed44e", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="f24dd5a7e9cb40e2a10c0fb16ddac7d0ed6345d68b12fb881d3c69dd6fa47a3f", prior_report_sha="600034d2b1744e4a750e8273e7d88169acc1862b", prior_task_sha="6a9b70912a60db188d2a55772067584f427558e0",
    prior_report_md_sha256="d3d44516beded28d1033208867103584892d8ede9ecc37f16127610a13fe9c93", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="102c7f10d3219396a1c547ec81b1c6e4b18eb4f0", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. Относительно родителя изменены только счётчики журнала, наблюдатель и два файла тестов. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к наблюдению.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта 102c7f10, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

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
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml d725814263f5ab7cb45cb149a1f338c35eebe98b99118600e1839fb13576f06c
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
assert len(cases) == 316 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 68, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 25,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 306 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() <= cases.keys()
    added = cases.keys() - old.keys()
    assert len(added) == 10
    assert Counter(name.split("::")[0].split(".")[-1] for name in added) == {
        "test_release_health_watch": 5, "test_rotation_journal": 5,
    }
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=306/306")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны 316/316, успешная сверка представленных XML и оба архива. Проверьте 68 случаев наблюдения и 25 случаев журнала, включая по 5 новых. Если передан XML успешного прогона 102c7f10, все его 306 случаев должны сохраниться. При ошибке сохраните первое свидетельство и перейдите к D.

## C. Журнал за интервал строгой проверки

Один запуск. Прочитайте только события xgw.service за полуоткрытый интервал 28 декабря 2026 года от 02:34:59 включительно до 03:05:05 UTC исключительно. Сверьте начало и конец с отчётом 102c7f10. Оба чтения идентификатора демона должны подтверждать один процесс, запущенный до начала интервала. При смене процесса, недоступном или неполном журнале сохраните фактическую причину. Не подменяйте этот период более поздним.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-assembly-history.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
mkdir -m 700 "$pin/history"
start=1798425299
end=1798427105
[[ $((end-start)) == 1806 ]]
history_rc=0
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 5s 90s /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --assembly-history "$start" "$end" >"$pin/history/result.json" 2>"$pin/history/read.log" || history_rc=$?
printf 'HISTORY RC=%s\n' "$history_rc" | tee "$pin/history/rc.log"
(cd "$pin/history" && sha256sum result.json read.log rc.log >history.sha256)
if [[ $history_rc == 0 || $history_rc == 3 ]]; then
    /usr/bin/python3 -I -B - "$pin/history/result.json" "$history_rc" <<'PY'
import json, sys
from pathlib import Path
history = json.loads(Path(sys.argv[1]).read_bytes())
assert (history["status"] == "OBSERVED") == (sys.argv[2] == "0")
if history["status"] == "OBSERVED":
    counts = history["counts"]
    assert counts["window"]["duration_s"] == 1806
    assert counts["records"] == counts["timestamped_records"] > 0
    assert counts["invalid_json"] == counts["window"]["records_without_timestamp"] == 0
    intervals = counts["assembly_intervals"]
    events = counts["events"]
    assert sum(intervals["finished_by_source"].values()) <= events["build_finished"]
    assert 0 <= intervals["gaps_at_least_300s"] <= intervals["gaps"] <= events["build_started"]
    if intervals["gaps"]:
        assert 0 <= intervals["min_gap_us"] <= intervals["max_gap_us"] <= 1_806_000_000
    else:
        assert intervals["min_gap_us"] is None and intervals["max_gap_us"] is None
    print("ASSEMBLY_INTERVALS", intervals)
    print("APPLY_SOURCES", counts["apply_sources"])
PY
fi
~~~

Сопоставьте числа начатых, завершённых и отброшенных сборок с применениями по источникам и исходам. Отдельно укажите сколько завершённых сборок связано с profile_apply и сколько применений профиля прошло через API. Отметьте неоднозначные применения, непарные границы и открытую сборку на конце интервала. Для промежутков между завершением или отбрасыванием сборки и началом следующей укажите число пар, минимум, максимум и число промежутков от 300 с. Сравните с девятью сбросами и 147,377 с по снимкам. Эти промежутки описывают только события журнала. По ним нельзя подтвердить состояние HEALTHY, отсутствие queued или длительность непрерывного окна преддопуска. Не приписывайте сброс конкретному серверу без подтверждения.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-assembly-history-2026-12-28-e61ed44e.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-assembly-history-2026-12-28-e61ed44e <<'PY'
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

Укажите PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, HISTORY и OVERALL. Передайте все группы, число прежних и новых случаев, фактические RC и SHA-256 JUnit, входов, history/result.json и history/history.sha256. В history сохраните статус, границы UTC, длительность, число видимых записей и доступные агрегаты events, apply_sources, assembly_intervals. При недоступном журнале, смене процесса или неполном интервале укажите BLOCKED и фактическую причину. При ошибке кода укажите FAIL. При успешном чтении и сверке укажите HISTORY=PASS. Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
