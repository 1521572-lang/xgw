# ThinkCentre · P1 · Продолжительность сборок и результаты проб профилей

**Flash · задание `p1-mobile-profile-history-2026-12-28-75272266` · 28 декабря 2026 года.**

[Преддопуск](https://github.com/1521572-lang/xgw/blob/787b6c57094b18847d844641aab5a76cd46a8ed2/docs/reports/p1-mobile-recovered-quiet-2026-12-28-0c0ae155.md) прошёл 346 проверок. За 90 минут начаты 115 сборок, завершены 100, отброшены 15. У 36 запасных 143 смены профиля. Максимальный непрерывный покой 160,003 с. [Установка](https://github.com/1521572-lang/xgw/blob/a4681b411d6719e5ceef4ffad1d3c1e2fb1001e4/docs/reports/p1-mobile-apply-r10-2026-12-28-0c0ae155.md) остановилась до действий на шлюзе. Выясните, сколько времени заняли сборки, насколько часто они следовали одна за другой и какие исходы проб зафиксировал демон.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/75272266c322da657b2b4d0071f8a2691d01f4b0) | `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| Родитель и основа бандла | `0c0ae1556dcd9197f5aa4630015ce6c4167ca3ae` |
| Ref | `refs/heads/codex/mobile-profile-history-20261228` |
| SHA-256 бандла | `bf465248d6ec314ed9567ffe6d2c34c43c830598c4f23e9a167db9a26ca2941b` |
| candidate.tar | `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| parent.tar | `b36479e9eaf0136cff536ed312878a0b3fbf1c64bc5a5eb1ca005df965218eb7` |
| Отчёт и ТЗ | `a4681b411d6719e5ceef4ffad1d3c1e2fb1001e4` / `02afd4f9c5df4a2bb38d5467b35da3be3b687fb6` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Контрольный JUnit | `5db506364d860b3eb2fc4157d129de444ec2f212799062a9af8065e2c6fe0340` |

**Границы.** Только Flash на ThinkCentre. Обычный пользователь без sudo. Разрешены временные файлы, изолированные тесты, чтение состояния xgw.service и подсчёт событий его журнала за уже завершённый интервал 06:22:59–07:53:03 UTC. Не читать рабочие конфигурации, БД или подписки. Не изменять приоритеты, службы, сеть, правила, режим, настройки, пороги ротации и действующие копии. Не запускать GUI, запросы панели, дополнительные пробы, проверку скорости или серверов, принудительную ротацию, daemon-reload, перезапуск, новый преддопуск, установку, откат, выпуск или слияние. Сохраните локально только агрегаты. После отчёта ожидайте следующего задания.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=75272266c322da657b2b4d0071f8a2691d01f4b0
parent=0c0ae1556dcd9197f5aa4630015ce6c4167ca3ae
base=0c0ae1556dcd9197f5aa4630015ce6c4167ca3ae
ref=refs/heads/codex/mobile-profile-history-20261228
prev=a4681b411d6719e5ceef4ffad1d3c1e2fb1001e4
prior=02afd4f9c5df4a2bb38d5467b35da3be3b687fb6
pair=docs/reports/p1-mobile-apply-r10-2026-12-28-0c0ae155
card=docs/handoff/P1-MOBILE-PROFILE-HISTORY-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-profile-history.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-profile-history.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 787b6c57094b18847d844641aab5a76cd46a8ed2
test "$(git rev-parse "$prev^^")" = 5b08a73d83ab16aa34da910954aa5dd3fff58415
test "$(git rev-parse "$prev^^^")" = "$prior"
test "$(git rev-parse "$prior^")" = e167d5b263b3a4af7061a41646d6d3247d753d4b
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-APPLY-R10-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '76886c108f34fc31ab37352a0c490718681751232514cd345e161199cd0602e7  -'
git show e167d5b263b3a4af7061a41646d6d3247d753d4b:docs/handoff/artifacts/xgw-p1-mobile-recovered-quiet.bundle | sha256sum | grep -Fx 'b76087cd9f2ad025d46edca8aa7e8b83f379639cf28aa0c1cda563a6f672e24c  -'
git show e167d5b263b3a4af7061a41646d6d3247d753d4b:docs/handoff/P1-MOBILE-RECOVERED-QUIET-THINKCENTRE-2026-12-28.md | sha256sum | grep -Fx 'a731f82c0f66be5b9010b2ebb0562aeb08b22398f951b6f25fd11776d6802e5b  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '869ae868cf6d6dd76acb2fa9cb5b1e5fdce28e93fa27cddd995e680283ac0cd4  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
bf465248d6ec314ed9567ffe6d2c34c43c830598c4f23e9a167db9a26ca2941b  code.bundle
5acecbfc4f798c010f61baf6d31fb45f8b4009f8814904da39428f3064d89216  previous.json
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
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'b36479e9eaf0136cff536ed312878a0b3fbf1c64bc5a5eb1ca005df965218eb7  -'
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
d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b  candidate.tar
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
assert old["job_id"] == "p1-mobile-apply-r10-2026-12-28-0c0ae155" and old["candidate"] == parent == base
assert old["task_sha"] == "02afd4f9c5df4a2bb38d5467b35da3be3b687fb6" and old["card_sha256"] == "76886c108f34fc31ab37352a0c490718681751232514cd345e161199cd0602e7"
assert old["bundle_sha256"] == "b76087cd9f2ad025d46edca8aa7e8b83f379639cf28aa0c1cda563a6f672e24c" and old["candidate_tar_sha256"] == "b36479e9eaf0136cff536ed312878a0b3fbf1c64bc5a5eb1ca005df965218eb7"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["baseline_sha256"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert old["prior_report_sha"] == "787b6c57094b18847d844641aab5a76cd46a8ed2" and old["prior_task_sha"] == "e167d5b263b3a4af7061a41646d6d3247d753d4b"
assert old["prior_report_md_sha256"] == "09ca3d0a56d053d77719dcc3f6187da811a4a2b4a9e38b29165b37d8b20088bf"
assert old["prior_report_json_sha256"] == digest("health.json")
assert old["status"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["apply_started"] is False and old["host_touched"] is False
health = json.loads(read("health.json"))
assert health["job_id"] == "p1-mobile-recovered-quiet-2026-12-28-0c0ae155" and health["candidate"] == parent
assert health["task_sha"] == "e167d5b263b3a4af7061a41646d6d3247d753d4b" and health["card_sha256"] == "a731f82c0f66be5b9010b2ebb0562aeb08b22398f951b6f25fd11776d6802e5b"
assert health["bundle_sha256"] == "b76087cd9f2ad025d46edca8aa7e8b83f379639cf28aa0c1cda563a6f672e24c" and health["candidate_tar_sha256"] == "b36479e9eaf0136cff536ed312878a0b3fbf1c64bc5a5eb1ca005df965218eb7"
assert health["status"] == "BLOCKED" and health["outcomes"]["HOST_READY"] == "BLOCKED"
assert health["contracts"]["tests"] == health["contracts"]["passed"] == 346
assert health["contracts"]["failed"] == health["contracts"]["skipped"] == health["contracts"]["rc"] == 0
assert health["prior_xml"]["all_preserved"] and health["prior_xml"]["added_tests"] == 12
assert health["artifacts"]["contracts_xml"] == "5db506364d860b3eb2fc4157d129de444ec2f212799062a9af8065e2c6fe0340"
assert health["inputs"]["files"]["baseline.tar.gz"] == old["baseline_sha256"]
assert health["inputs"]["files"]["candidate.tar.gz"] == old["archive_sha256"]
assert health["artifacts"]["observe_result"] == "f5d983cb9b5ff50e54fd9c4288505405aa52e370ff72e209a808e675fdb7ae10"
obs = health["observation"]
assert obs["rc"] == 3 and obs["reads"] == 541 and obs["completed"] == 166
assert obs["reason"] == "XGW_PROFILE_QUIET_TIMEOUT" and obs["start_fresh_check"] is False
assert obs["start_utc"] == "2026-12-28T06:22:59Z" and obs["end_utc"] == "2026-12-28T07:53:03Z"
assert obs["completed_states"] == dict(HEALTHY=164, DEGRADED=2)
assert obs["events"] == dict(alive_to_dead=2, dead_to_alive=2, failed_again_after_recovery=1)
assert obs["last_complete"]["members"] == dict(alive=5, dead=0, unmeasured=0)
activity = obs["profile_activity"]
assert activity["samples"] == 540 and activity["builds"] == 115 and activity["resets"] == 7
assert activity["longest_s"] == 160.003 and activity["current_s"] == 0
assert activity["changes"] == dict(spares=143) and activity["distinct"] == dict(members=0, spares=36)
assert activity["unavailable_distinct"] == 1 and activity["unavailable_with_profile_changes"] == 0
journal = obs["journal"]
assert journal["status"] == "OBSERVED" and journal["records"] == 3955
assert journal["events"]["build_started"] == 115 and journal["events"]["build_discarded"] == 15
assert journal["events"]["build_finished"] == journal["apply_sources"]["profile_apply"]["api"] == 100
assert health["readiness"]["status"] == "SKIPPED" and old["precondition"]["readiness_status"] == "BLOCKED"
assert old["precondition"]["readiness_report_commit"] == old["prior_report_sha"]
assert old["precondition"]["observation"]["longest_quiet_s"] == activity["longest_s"]
assert old["outcomes"]["CONSOLE"] == "SKIPPED"
assert old["update_started"] is False and old["rollback_required"] is False
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=75)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-profile-history-2026-12-28-75272266", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="b36479e9eaf0136cff536ed312878a0b3fbf1c64bc5a5eb1ca005df965218eb7", prior_report_sha="a4681b411d6719e5ceef4ffad1d3c1e2fb1001e4", prior_task_sha="02afd4f9c5df4a2bb38d5467b35da3be3b687fb6",
    prior_report_md_sha256="869ae868cf6d6dd76acb2fa9cb5b1e5fdce28e93fa27cddd995e680283ac0cd4", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="787b6c57094b18847d844641aab5a76cd46a8ed2", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. Относительно родителя изменены только наблюдатель, счётчики журнала и их тесты. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к наблюдению.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта 787b6c57, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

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
    copy_input "$PRIOR_XML" prior.xml 5db506364d860b3eb2fc4157d129de444ec2f212799062a9af8065e2c6fe0340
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
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 346 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() <= cases.keys()
    added = cases.keys() - old.keys()
    assert len(added) == 12
    assert Counter(name.split("::")[0].split(".")[-1] for name in added) == {
        "test_release_health_watch": 5, "test_rotation_journal": 7,
    }
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=346/346")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны 358/358, включая 346 предыдущих и 12 новых проверок. Сверьте обе копии архивов и сохраните SHA-256 JUnit. При ошибке привязки, входов или тестов остановитесь и опубликуйте отчёт.

## C. Журнал за завершённое наблюдение Журнал за интервал строгой проверки

Прочитайте только события xgw.service за полуоткрытый интервал 28 декабря 2026 года от 06:22:59 включительно до 07:53:03 UTC исключительно. Сверьте границы с отчётом 787b6c57. Одно чтение истории с проверкой идентификатора демона до и после. При смене процесса, недоступном или неполном журнале сохраните фактическую причину. Не подменяйте этот период более поздним.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-profile-history.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
mkdir -m 700 "$pin/history"
start=1798438979
end=1798444383
[[ $((end-start)) == 5404 ]]
history_rc=0
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 5s 90s /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --profile-history "$start" "$end" >"$pin/history/result.json" 2>"$pin/history/read.log" || history_rc=$?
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
    assert counts["window"]["duration_s"] == 5404
    assert counts["records"] == counts["timestamped_records"] > 0
    assert counts["invalid_json"] == counts["window"]["records_without_timestamp"] == 0
    intervals = counts["assembly_intervals"]
    events = counts["events"]
    assert sum(intervals["finished_by_source"].values()) <= events["build_finished"]
    assert 0 <= intervals["gaps_at_least_300s"] <= intervals["gaps"] <= events["build_started"]
    if intervals["gaps"]:
        assert 0 <= intervals["min_gap_us"] <= intervals["max_gap_us"] <= 5_404_000_000
    else:
        assert intervals["min_gap_us"] is None and intervals["max_gap_us"] is None
    details = counts["profile_history"]
    assert sum(details["gap_buckets"].values()) == intervals["gaps"]
    assert details["gap_buckets"]["at_least_300s"] == intervals["gaps_at_least_300s"]
    assert details["after_discard"]["count"] <= events["build_discarded"]
    assert details["notices"].keys() <= {
        "next_trial", "exhausted", "kept", "base_restored", "failed_recheck",
        "fragment_return", "member_failure", "other",
    }
    assert all(type(count) is int and count >= 0 for count in details["notices"].values())
    for name in ("build_finished", "build_discarded"):
        item = details["durations"][name]
        assert 0 <= item["count"] <= events[name]
        if item["count"]:
            assert 0 <= item["min_us"] <= item["max_us"] <= item["total_us"] <= 5_404_000_000
        else:
            assert item["min_us"] is None and item["max_us"] is None and item["total_us"] == 0
    print("PROFILE_HISTORY", details)
    print("ASSEMBLY_INTERVALS", intervals)
    print("APPLY_SOURCES", counts["apply_sources"])
PY
fi
~~~

Сопоставьте 115 начатых, 100 завершённых и 15 отброшенных сборок, 100 применений profile_apply через API и шесть смен поколения с опубликованными счётчиками. Проверьте непарные границы, открытую сборку, неоднозначные применения и регрессии часов. Приведите длительность в микросекундах отдельно для завершённых и отброшенных сборок, суммарное время в парных границах, число и максимум пауз после отбрасывания. Для всех внутренних пауз укажите минимум, максимум и распределение по трём диапазонам. Время между границами событий журнала включает ожидание и применение. Это время не является загрузкой CPU или подтверждением готовности шлюза.

При наличии сообщений о пробах отдельно укажите переходы к следующему профилю, исчерпание вариантов, успех, возврат на базу, неудачную перепроверку, отказы работающих участников, возврат после дробления и прочие события. Считайте сообщения без идентификаторов. Число событий не равно числу серверов. Если сообщений нет, пометьте классификацию как недоступную. При различии с 3955 записями ранее учтите, что границы отчёта округлены до секунд. Укажите расхождения и не приписывайте их конкретному серверу. Если границы сборок или источники несопоставимы, укажите BLOCKED и сохраните доступные агрегаты.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-profile-history-2026-12-28-75272266.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-profile-history-2026-12-28-75272266 <<'PY'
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

Укажите PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, HISTORY и OVERALL. Передайте все группы, число прежних и новых случаев, фактические RC и SHA-256 JUnit, входов, history/result.json и history/history.sha256. В history сохраните статус, границы UTC, длительность, число видимых записей и доступные агрегаты events, apply_sources, assembly_intervals, profile_history. Сверьте полноту журнала и явно укажите, какие выводы можно сделать. При недоступном журнале, смене процесса или неполном интервале укажите BLOCKED и фактическую причину. При ошибке кода укажите FAIL. При успешном чтении и сверке укажите HISTORY=PASS.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
