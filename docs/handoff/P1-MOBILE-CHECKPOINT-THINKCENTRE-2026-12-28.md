# ThinkCentre · P1 · Непрерывное окно готовности для архива R2

**Flash · задание `p1-mobile-checkpoint-2026-12-28-42829222` · 28 декабря 2026 года.**

[Преддопуск](https://github.com/1521572-lang/xgw/blob/365058de307e6c2eee4c9034a81fce4bd8c423ed/docs/reports/p1-mobile-measured-cli-2026-12-28-d1a4b4f8.md) прошёл 282 проверки, включая исправленный тест CLI. На 427-й секунде при сборке ready промежуточный снимок checks показал DEGRADED 4/1/0. Недоступность одного участника на момент снимка длилась 0,6 с. [Установка](https://github.com/1521572-lang/xgw/blob/c3ad7712e43cf449e6c1ceb8c3128a6e50542a07/docs/reports/p1-mobile-apply-r4-2026-12-28-d1a4b4f8.md) остановилась до действий на шлюзе. Проверьте, как часто такие промежуточные отказы сохраняются к завершению цикла. Проведите 288 проверок и одну серию наблюдений. После полного PASS опубликуйте отчёт и сразу переходите к отдельному заданию на однократное обновление R2 по разрешению владельца.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/4282922220c8cfdcd5c253af286915afb7e23751) | `4282922220c8cfdcd5c253af286915afb7e23751` |
| Родитель и основа бандла | `d1a4b4f89c654f3b0ed5733bb6c558641371fdd5` |
| Ref | `refs/heads/codex/mobile-checkpoint-20261228` |
| SHA-256 бандла | `74db3341217a568b1b7b342ce6938d0be92aae375ac0fce6515c7fb1a45079cd` |
| candidate.tar | `c414c2d24b1a237d27b96a2a41d3ad02ec3847886cb5a735befc3c97c3852e9d` |
| parent.tar | `da87b1a955428e78398fcf64e9508e5769f182d25db0daf03630b94f9d2a2eed` |
| Отчёт и ТЗ | `c3ad7712e43cf449e6c1ceb8c3128a6e50542a07` / `2a9be426f07fb1d18a833182748c1a6f0518ca99` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Контрольный JUnit | `5b5c9ab884882acb1450d3cc2d7c1afb57da346508984f4a3157d40dc179f994` |

**Границы.** Только Flash на рабочем ThinkCentre. Обычный пользователь без sudo. Нужны временные файлы и чтение штатного снимка, состояния systemd, ограниченных счётчиков журнала xgw.service за период наблюдения и файлов для штатного преддопуска. Не читать рабочие конфигурации, БД или подписки. Не изменять приоритеты, службы, сеть, правила, режим, настройки, пороги ротации и действующие копии. Не запускать GUI, запросы панели, дополнительные пробы, проверку скорости или серверов, принудительную ротацию, daemon-reload, перезапуск, установку, откат, выпуск или слияние. VM, повторение CI, сборок и осмотра не нужны. Разрешение владельца на установку действует только по отдельному ТЗ после PASS этого преддопуска.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=4282922220c8cfdcd5c253af286915afb7e23751
parent=d1a4b4f89c654f3b0ed5733bb6c558641371fdd5
base=d1a4b4f89c654f3b0ed5733bb6c558641371fdd5
ref=refs/heads/codex/mobile-checkpoint-20261228
prev=c3ad7712e43cf449e6c1ceb8c3128a6e50542a07
prior=2a9be426f07fb1d18a833182748c1a6f0518ca99
pair=docs/reports/p1-mobile-apply-r4-2026-12-28-d1a4b4f8
card=docs/handoff/P1-MOBILE-CHECKPOINT-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-checkpoint.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-checkpoint.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 365058de307e6c2eee4c9034a81fce4bd8c423ed
test "$(git rev-parse "$prev^^")" = 7dbd687bfe0337990b9493ab29e16b48d64aa50d
test "$(git rev-parse "$prev^^^")" = "$prior"
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-APPLY-R4-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '297f00b9360b4d26c098a7d0c664a8b0c87b6715365a7c1f1170c24d22b1a0cd  -'
git show 117df8e355074679148cbd1f39717114a591e0c8:docs/handoff/artifacts/xgw-p1-mobile-measured-cli.bundle | sha256sum | grep -Fx '5b5d389d8104cc4c8248d25c625d24e36e8176c913440a166b6ae5f00d225b02  -'
git show 117df8e355074679148cbd1f39717114a591e0c8:docs/handoff/P1-MOBILE-MEASURED-CLI-THINKCENTRE-2026-12-28.md | sha256sum | grep -Fx '0a77873000f3e4c3c1648f5d726e5fb3ba45e6afa2c4db19e39713ba3c7dd225  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx 'e487fc3aa475e5beeead5d9724b02f8f71cea83697fd4f33d8a7b2296ee2b6bd  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
74db3341217a568b1b7b342ce6938d0be92aae375ac0fce6515c7fb1a45079cd  code.bundle
7c242368514adf830b4455098eef49f9747f920a8a165e73593ec96e98bbab23  previous.json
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
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-measured-cli-2026-12-28-d1a4b4f8.json)" = 365058de307e6c2eee4c9034a81fce4bd8c423ed
git show "$prev:docs/reports/p1-mobile-measured-cli-2026-12-28-d1a4b4f8.md" | sha256sum | grep -Fx '2a60f3a838dde41019b95e9a012af68acfd2294933ebfcf83bedcbaf1394dcd1  -'
git show "$prev:docs/reports/p1-mobile-measured-cli-2026-12-28-d1a4b4f8.json" >"$pin/health.json"
printf '%s  %s\n' 41d67a48bf8e058c017d30701202a63ee6a84e58065b6c90600694975824abdc "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'da87b1a955428e78398fcf64e9508e5769f182d25db0daf03630b94f9d2a2eed  -'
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
c414c2d24b1a237d27b96a2a41d3ad02ec3847886cb5a735befc3c97c3852e9d  candidate.tar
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
assert old["job_id"] == "p1-mobile-apply-r4-2026-12-28-d1a4b4f8" and old["candidate"] == parent == base
assert old["task_sha"] == "2a9be426f07fb1d18a833182748c1a6f0518ca99" and old["card_sha256"] == "297f00b9360b4d26c098a7d0c664a8b0c87b6715365a7c1f1170c24d22b1a0cd"
assert old["bundle_sha256"] == "5b5d389d8104cc4c8248d25c625d24e36e8176c913440a166b6ae5f00d225b02" and old["candidate_tar_sha256"] == "da87b1a955428e78398fcf64e9508e5769f182d25db0daf03630b94f9d2a2eed"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["baseline_sha256"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert old["prior_report_sha"] == "365058de307e6c2eee4c9034a81fce4bd8c423ed" and old["prior_task_sha"] == "117df8e355074679148cbd1f39717114a591e0c8"
assert old["prior_report_md_sha256"] == "2a60f3a838dde41019b95e9a012af68acfd2294933ebfcf83bedcbaf1394dcd1"
assert old["prior_report_json_sha256"] == digest("health.json")
assert old["status"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["apply_started"] is False and old["host_touched"] is False
health = json.loads(read("health.json"))
assert health["job_id"] == "p1-mobile-measured-cli-2026-12-28-d1a4b4f8" and health["candidate"] == parent
assert health["task_sha"] == "117df8e355074679148cbd1f39717114a591e0c8" and health["card_sha256"] == "0a77873000f3e4c3c1648f5d726e5fb3ba45e6afa2c4db19e39713ba3c7dd225"
assert health["bundle_sha256"] == "5b5d389d8104cc4c8248d25c625d24e36e8176c913440a166b6ae5f00d225b02" and health["candidate_tar_sha256"] == "da87b1a955428e78398fcf64e9508e5769f182d25db0daf03630b94f9d2a2eed"
assert health["status"] == "BLOCKED" and health["outcomes"]["HOST_READY"] == "BLOCKED"
assert health["contracts"]["tests"] == health["contracts"]["passed"] == 282
assert health["contracts"]["failed"] == health["contracts"]["rc"] == 0
assert health["artifacts"]["contracts_xml"] == "5b5c9ab884882acb1450d3cc2d7c1afb57da346508984f4a3157d40dc179f994"
assert health["prior_xml"]["all_names_preserved"] and health["prior_xml"]["previous_failure_now_passed"]
assert health["inputs"]["files"]["baseline.tar.gz"] == old["baseline_sha256"]
assert health["inputs"]["files"]["candidate.tar.gz"] == old["archive_sha256"]
gate = health["readiness"]
assert gate["rc"] == 3 and gate["seconds"] == 427
assert gate["health_window"]["reason"] == "XGW_GATEWAY_NOT_HEALTHY"
assert gate["health_window"]["idle_resets"] == 4 and gate["health_window"]["busy_reads"] == 12
assert gate["snapshot"]["state"] == "DEGRADED" and gate["snapshot"]["members"] == dict(alive=4, dead=1, unmeasured=0)
assert gate["snapshot"]["rotation"]["watchdog_phase"] == "checks"
assert gate["snapshot"]["rotation"]["assembly_state"] == "ready"
assert old["precondition"]["readiness_status"] == "BLOCKED" and old["outcomes"]["CONSOLE"] == "SKIPPED"
assert old["update_started"] is False and old["rollback_required"] is False
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=67)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-checkpoint-2026-12-28-42829222", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="da87b1a955428e78398fcf64e9508e5769f182d25db0daf03630b94f9d2a2eed", prior_report_sha="c3ad7712e43cf449e6c1ceb8c3128a6e50542a07", prior_task_sha="2a9be426f07fb1d18a833182748c1a6f0518ca99",
    prior_report_md_sha256="e487fc3aa475e5beeead5d9724b02f8f71cea83697fd4f33d8a7b2296ee2b6bd", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="365058de307e6c2eee4c9034a81fce4bd8c423ed", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. Относительно родителя изменены только наблюдатель и его тесты. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к наблюдению.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта 365058de, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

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
    copy_input "$PRIOR_XML" prior.xml 5b5c9ab884882acb1450d3cc2d7c1afb57da346508984f4a3157d40dc179f994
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
import sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 288 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 54, "test_release_stable_health": 83,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 20,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 282 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() <= cases.keys()
    added = cases.keys() - old.keys()
    assert len(added) == 6 and all("test_release_health_watch" in name for name in added)
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=282/282")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны 288/288, успешная сверка представленных XML и оба архива. При неверной сумме архива отметьте INPUTS=FAIL и не запускайте C. При ошибке сохраните первое свидетельство и перейдите к D. В группе наблюдения проверьте все 54 случая, включая 6 новых. В группе стабильности подтвердите 83 случая, включая test_cli_passes_wait_for_members. В группе архивов подтвердите все 22 случая, включая 10 проверок мобильного режима. Если передан XML успешного прогона 365058de, все его 282 случая должны сохраниться.

## C. Пассивное наблюдение и отдельный преддопуск

Сначала 20 минут наблюдайте за штатными снимками с шагом 10 с. Используйте один запуск наблюдателя и штатные счётчики журнала. Учитывайте только интервалы одного процесса. При недоступном журнале укажите его фактический статус, сохранив результаты чтения снимков. Наблюдение не заменяет преддопуск и не засчитывает время в его окно.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-checkpoint.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
mkdir -m 700 "$pin/observe"
observe_rc=0
date -u +%FT%TZ >"$pin/observe/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 15s 22m /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --rotation-journal >"$pin/observe/result.json" 2>"$pin/observe/read.log" || observe_rc=$?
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
if observed["status"] == "OBSERVED":
    assert len(observed["samples"]) == 121
if observed["start_fresh_check"]:
    assert observed["status"] == "OBSERVED" and observed["last_complete"]["state"] == "HEALTHY"
    assert not observed["last_complete"]["issues"] and not observed["last"]["issues"]
print("OBSERVATION", observed["status"], "START_FRESH_CHECK", observed["start_fresh_check"])
print("CHECKPOINT_FAILURES", counts)
PY
fi
~~~

При start_fresh_check=true и RC=0 переходите к следующему блоку. Иначе сохраните результаты и переходите к D с READINESS=SKIPPED и HOST_READY=BLOCKED. Один участник, замеченный недоступным в нескольких checks, учитывается один раз до следующего отличающегося complete. В checkpoint_failures укажите его состояние при завершении цикла. alive означает доступность на следующем complete, dead означает повторное подтверждение отказа, removed означает отсутствие в составе, unmeasured означает отсутствие измерения. gap отмечает разрыв, pending означает отсутствие следующего завершённого измерения. События между завершёнными измерениями указывайте отдельно. Наблюдение не позволяет установить судьбу конкретного участника из предыдущего отчёта.

Запустите один строгий преддопуск в сессии владельца с обычным HOME и XDG. Снимки берутся заново. Сохраните исходные результаты и новый журнал только локально.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-checkpoint.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
[[ $observe_rc == 0 ]]
(cd "$pin/observe" && sha256sum --strict -c observe.sha256)
/usr/bin/python3 -I -B - "$pin/observe/result.json" <<'PY'
import json, sys
from pathlib import Path
observation = json.loads(Path(sys.argv[1]).read_bytes())
assert observation["status"] == "OBSERVED" and observation["start_fresh_check"] is True
PY
test ! -e "$pin/ready"
base=ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
new=2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
[[ $(stat -c %s "$pin/input/baseline.tar.gz") = 2210773 ]]
[[ $(stat -c %s "$pin/input/candidate.tar.gz") = 2231692 ]]
printf '%s  %s\n' "$base" "$pin/input/baseline.tar.gz" "$new" "$pin/input/candidate.tar.gz" | sha256sum --strict -c -
mkdir -m 700 "$pin/ready"
start=$SECONDS
rc=0
date -u +%FT%TZ >"$pin/ready/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    XDG_DATA_HOME="${XDG_DATA_HOME:-}" XDG_DATA_DIRS="${XDG_DATA_DIRS:-}" TMPDIR="$pin/ready" \
    timeout -k 15s 35m /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --root / --archive "$pin/input/candidate.tar.gz" --sha256 "$new" \
    --baseline-archive "$pin/input/baseline.tar.gz" --baseline-sha256 "$base" \
    --systemd --systemd-recheck --unit-directives --desktop-entrypoints \
    --session-desktop-entrypoint --require-measured-health --require-stable-health \
    --strict-window --mobile-group --wait-for-idle-window --wait-for-fresh-members >"$pin/ready/result.json" 2>"$pin/ready/read.log" || rc=$?
date -u +%FT%TZ >"$pin/ready/end"
printf 'READINESS RC=%s seconds=%s\n' "$rc" "$((SECONDS-start))" | tee "$pin/ready/rc.log"
(cd "$pin/ready" && sha256sum result.json read.log rc.log start end >ready.sha256)
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
if [[ $rc == 0 || $rc == 3 ]]; then
    /usr/bin/python3 -I -B - "$pin/ready/result.json" "$rc" "$base" "$new" <<'PY'
import json, sys
from pathlib import Path
path, rc, base, new = sys.argv[1:]
data = json.loads(Path(path).read_bytes())
assert data["archives"] == dict(baseline_sha256=base, upgrade_sha256=new)
gate, health = data["window_check"], data["health_window"]
assert not gate["missing_checks"] and data["snapshot"]["measured_health_required"]
assert health["required_s"] == 300
assert 0 <= health["idle_resets"] <= health["busy_reads"]
assert 0 <= health["measurement_resets"] <= health["unmeasured_reads"]
assert health["longest_idle_s"] >= min(health["observed_s"], health["measurement_span_s"])
assert (gate["state"], bool(data["blocked_by"])) == (
    ("CHECKS_PASSED", False) if rc == "0" else ("BLOCKED", True))
assert gate["reload_pending_only"] == (data["blocked_by"] == ["SYSTEMD_RELOAD_PENDING"])
if gate["reload_pending_only"] or rc == "0":
    assert data["daemon_snapshot"] == "current" and data["systemd_recheck"]["state"] == "STABLE"
    assert health["stable"] and min(health["observed_s"], health["measurement_span_s"]) >= 300
    assert health["completed"] >= 2 and data["snapshot"]["state"] == "HEALTHY"
    assert data["snapshot"]["ready"] and data["snapshot"]["members"]["alive"] > 0
    assert data["snapshot"]["members"]["dead"] == data["snapshot"]["members"]["unmeasured"] == 0
    assert data["snapshot"]["rotation"]["assembly_state"] == "idle"
    assert data["systemd"]["confirmed"] == data["systemd_recheck"]["second"]["confirmed"] == 5
    assert data["session_desktop_entrypoint"]["state"] == "MATCH"
    assert all(value == "MATCH" for value in data["desktop_entrypoints"].values())
    assert data["installed"]["state"] == "BASELINE"
    assert data["installed"]["expected"] == data["installed"]["matched_baseline"] == 636
    assert data["installed"]["changed"] == 37 and data["installed"]["matched_candidate"] == 599
    assert data["registered_units"]["expected"] == data["registered_units"]["matched"] == 10
    assert data["systemd"]["checked"] == data["systemd_recheck"]["second"]["checked"] == 5
    assert data["release_bundle"]["source"] == "VALID"
    assert data["release_bundle"]["target"] == "MATCH"
print("WINDOW_CHECK=" + gate["state"], "RELOAD_ONLY=" + str(gate["reload_pending_only"]))
PY
fi
~~~

Один запуск до 30 минут. При queued, building, ready или явном alive=null у участника обнуляются оба интервала и число зачтённых завершённых измерений. Начните отсчёт с первого нового завершённого измерения всех участников в idle. Повтор той же метки health_observed и промежуточные записи не увеличивают зачёт. При одновременной сборке и пропуске учитываются оба чтения, сброс относится к сборке. Недоступность, отсутствующее поле alive, неверный тип, неизвестная сборка, смена состава или процесса, устаревшие данные и разрыв измерений блокируют проход. При отсутствии непрерывного окна сохраните RC=3. Не запускайте проверку повторно ради PASS.

* RC=0 допускает HOST_READY=PASS только после проверки JSON, совпадения двух архивов, 636/636 файлов базы, 10/10 юнитов, пакета, команды запуска и ярлыков, актуального процесса, двух наблюдений systemd и стабильного HEALTHY минимум 300 с. Проверьте 37 отличий установленного дерева с кандидатом. Из 38 файлов архива только README.md не входит в /opt. Отдельно укажите фактические числа. Несовпадение или неполный результат блокируют обновление.
* RC=3 означает штатную блокировку. Перечислите коды blocked_by. Укажите число ожидающих перечитывания юнитов до и после, состояние systemd_recheck, reload_pending_only и отдельно health_window. Если единственный код SYSTEMD_RELOAD_PENDING, для следующего шага требуется отдельное решение владельца. При других причинах сначала разберите их. Без действий с systemd в этом задании.
* RC=2, тайм-аут, сбой окружения или несовместимый JSON не подтверждают готовность. Для недоступных данных укажите BLOCKED и первую обезличенную причину, для ошибки кода или противоречивых данных FAIL. Оценивайте результаты диагностики и фактическую готовность раздельно.
* Запишите интервал в UTC, длительность, число завершённых проверок, повторов и промежуточных записей, оба временных интервала и причину остановки. Укажите числа живых, недоступных и неизмеренных участников, состояние демона и ярлыков без адресов и идентификаторов. Проверку необходимо повторить непосредственно перед согласованным обновлением.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-checkpoint-2026-12-28-42829222.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-checkpoint-2026-12-28-42829222 <<'PY'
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

Для каждого обязательного этапа укажите PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, OBSERVATION, READINESS, HOST_READY и OVERALL. Передайте observation со статусом, длительностью, start_fresh_check, числами чтений, completed_states, completed_decisions, events, checkpoint_failures, blockers, last и last_complete. Укажите статус журнала, счётчики сборки, ротации и apply_sources по доступным данным. SHA-256 исходного observe/result.json укажите в artifacts.observation_result. Не публикуйте всю временную ленту. Передайте все группы, число прежних и новых случаев, фактический RC сравнения, контрольные суммы JUnit и источников. В readiness передайте длительность, обе шкалы времени, health_window.busy_reads, idle_resets, unmeasured_reads, measurement_resets, longest_idle_s, completed, checkpoints, repeated и причину остановки. Укажите состав, состояние и свежесть последнего снимка, обе проверки systemd, дерево установки, комплект и ярлыки. Если преддопуск пропущен, сохраните доступные результаты наблюдения и отметьте пропущенные фазы. Если условия не выполнены, установите BLOCKED или FAIL по фактической причине. При успешном завершении опубликуйте отчёт и сразу переходите к следующему ТЗ на установку из NEXT_STEP. При BLOCKED или FAIL остановитесь до применения.

Для этого отчёта укажите APPLY=SKIPPED, HOST_SUDO=SKIPPED, PRIORITY_CHANGE=SKIPPED, HOST_RELOAD=SKIPPED, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, install_possible=false. Установку и её результат оформляйте только по следующему ТЗ. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните весь каталог pin до завершения установки или отчёта о блокировке.
