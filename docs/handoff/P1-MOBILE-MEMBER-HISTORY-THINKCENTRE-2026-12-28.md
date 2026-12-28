# ThinkCentre · P1 · Смена состава участников в окне готовности R2

**Flash · задание `p1-mobile-member-history-2026-12-28-188de37b` · 28 декабря 2026 года.**

[Преддопуск](https://github.com/1521572-lang/xgw/blob/b83006f86e3ab875247ba818c2c4c99d8a452a4c/docs/reports/p1-mobile-r2-window-2026-12-28-75272266.md) завершился с BLOCKED. Наблюдение подтвердило 309,999 с покоя и пять живых участников. В отдельном строгом окне зафиксированы XGW_MEMBERS_CHANGED и XGW_MEMBERS_UNMEASURED. После 414 с последнее чтение показало HEALTHY, 4 живых, 0 мёртвых, 1 неизмеренный. [Установка](https://github.com/1521572-lang/xgw/blob/bf5b28a4dd38a1c878454d1c6fb74f09e7b544c1/docs/reports/p1-mobile-apply-r11-2026-12-28-75272266.md) не началась. Проверьте уже завершившийся интервал по событиям xgw.service. Выясните, какие применения, ротации и перестановки по рейтингу совпали со строгим окном. Сохраните сведения об исходе применения и времени относительно начала интервала. При отсутствии однозначного события укажите, что источник смены состава не установлен.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/188de37b866c4835dc6ad536f616997a04e618aa) | `188de37b866c4835dc6ad536f616997a04e618aa` |
| Родитель и основа бандла | `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| Ref | `refs/heads/codex/mobile-member-history-20261228` |
| SHA-256 бандла | `18d3b7975742f9181aa66f0806da73c1e6841f7ec7a82ba236e0b8b370cbfea4` |
| candidate.tar | `5283479a6d6f510cb4f6959c4c455b2e0112c33c6b612817487a8d2e6f43db09` |
| parent.tar | `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Отчёт установки и ТЗ | `bf5b28a4dd38a1c878454d1c6fb74f09e7b544c1` / `d65b69c63e1a03f68bf95bf4e1366e8952f68bbd` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Отчёт преддопуска и ТЗ | `b83006f86e3ab875247ba818c2c4c99d8a452a4c` / `d848c96ea0af8a67988efffd6593257436999bd0` |
| Контрольный JUnit | `62e0406e0d1a5bad67d863af2fa94fb0e1c422b15d1fc2063b999e8d8de4bcc5` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Разрешены чтение Git, локальные тесты с подменами, чтение идентичности xgw.service и ограниченный по времени подсчёт событий его журнала только за завершившийся интервал. Без чтения статуса, конфигураций, БД, подписок, внешних проб и изменений шлюза. Без запуска наблюдения, преддопуска, установки, отката, служб, сборки архива, выпуска, CI и слияния. Идентификаторы, тексты сообщений, имена, адреса и пути не публикуйте. Разрешение на R2 сохраняется для отдельной успешной приёмки.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=188de37b866c4835dc6ad536f616997a04e618aa
parent=75272266c322da657b2b4d0071f8a2691d01f4b0
base=75272266c322da657b2b4d0071f8a2691d01f4b0
ref=refs/heads/codex/mobile-member-history-20261228
prev=bf5b28a4dd38a1c878454d1c6fb74f09e7b544c1
prior=d65b69c63e1a03f68bf95bf4e1366e8952f68bbd
pair=docs/reports/p1-mobile-apply-r11-2026-12-28-75272266
card=docs/handoff/P1-MOBILE-MEMBER-HISTORY-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-member-history.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-member-history.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = b83006f86e3ab875247ba818c2c4c99d8a452a4c
test "$(git rev-parse "$prev^^")" = 2187904961b08ea0200004609a14f53a1eb30f28
test "$(git rev-parse "$prev^^^")" = "$prior"
test "$(git rev-parse "$prior^")" = d848c96ea0af8a67988efffd6593257436999bd0
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$task" -- "$bundle")" = "$task"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-APPLY-R11-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '12442a138d2d41ec029d954c580a4872c2a7cbb651b326781d31a05dedf2e69d  -'
git show "$prior^:docs/handoff/P1-MOBILE-R2-WINDOW-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx 'f625b7ca8d8b9b8138265142cdfbfed67a6996979213b8522adc7ee121200f03  -'
git show "176ba6f0ff1590da47faf0736d8cd42d6ae9b7bc:docs/handoff/artifacts/xgw-p1-mobile-profile-history.bundle" | sha256sum | grep -Fx 'bf465248d6ec314ed9567ffe6d2c34c43c830598c4f23e9a167db9a26ca2941b  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx 'a709997743d97aac91e82ccaad46515a7b0405c3f468d05735f6f3a88eb88d3e  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
18d3b7975742f9181aa66f0806da73c1e6841f7ec7a82ba236e0b8b370cbfea4  code.bundle
99013e98413a1a0ba899f298ce9980a2a0eefdd02717a6c9fba4db39a3fb0179  previous.json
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
for suffix in md json; do
    test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-r2-window-2026-12-28-75272266.$suffix)" = b83006f86e3ab875247ba818c2c4c99d8a452a4c
done
git show "$prev:docs/reports/p1-mobile-r2-window-2026-12-28-75272266.md" | sha256sum | grep -Fx '7bdffd0c477c0d3a22a68908ce38f001baec3c7d339a02366363009bc77a542b  -'
git show "$prev:docs/reports/p1-mobile-r2-window-2026-12-28-75272266.json" >"$pin/health.json"
printf '%s  %s\n' ced9f55e5abfb28673e59279d0923fb393bf004b60dab28233bbaf1c58c1c426 "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'd3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(wc -l <"$pin/files")" -eq 4
grep -Fx docs/helpers/release_health_watch.py "$pin/files"
grep -Fx tests/test_release_health_watch.py "$pin/files"
grep -Fx docs/helpers/rotation_journal.py "$pin/files"
grep -Fx tests/test_rotation_journal.py "$pin/files"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
5283479a6d6f510cb4f6959c4c455b2e0112c33c6b612817487a8d2e6f43db09  candidate.tar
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
health = json.loads(read("health.json"))
assert old["job_id"] == "p1-mobile-apply-r11-2026-12-28-75272266" and health["job_id"] == "p1-mobile-r2-window-2026-12-28-75272266"
assert old["task_sha"] == "d65b69c63e1a03f68bf95bf4e1366e8952f68bbd" and old["card_sha256"] == "12442a138d2d41ec029d954c580a4872c2a7cbb651b326781d31a05dedf2e69d"
assert health["task_sha"] == old["prior_task_sha"] == "d848c96ea0af8a67988efffd6593257436999bd0"
assert health["card_sha256"] == health["task_sha256"] == "f625b7ca8d8b9b8138265142cdfbfed67a6996979213b8522adc7ee121200f03"
assert old["prior_report_sha"] == "b83006f86e3ab875247ba818c2c4c99d8a452a4c" and old["prior_report_json_sha256"] == digest("health.json")
assert old["prior_report_md_sha256"] == "7bdffd0c477c0d3a22a68908ce38f001baec3c7d339a02366363009bc77a542b"
assert health["prior_report_sha"] == "0d0805a1876b516175e91fe077391fcbcfc85533" and health["prior_task_sha"] == "176ba6f0ff1590da47faf0736d8cd42d6ae9b7bc"
for report in (old, health):
    assert report["candidate"] == parent == base and report["parent"] == report["bundle_base"] == "0c0ae1556dcd9197f5aa4630015ce6c4167ca3ae"
    assert report["bundle_ref"] == "refs/heads/codex/mobile-profile-history-20261228" and report["bundle_sha256"] == "bf465248d6ec314ed9567ffe6d2c34c43c830598c4f23e9a167db9a26ca2941b"
    assert report["candidate_tar_sha256"] == "d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b" and report["parent_tar_sha256"] == "b36479e9eaf0136cff536ed312878a0b3fbf1c64bc5a5eb1ca005df965218eb7"
    assert report["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
    assert report["status"] == report["outcomes"]["HOST_READY"] == "BLOCKED"
    assert report["outcomes"]["APPLY"] == "SKIPPED" and report["install_possible"] is False
assert old["confirmed_version"] == "b5cbbdeb" and old["confirmed_bundle_sha256"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert not any(old[key] for key in ("apply_started", "update_started", "rollback_required"))
assert old["outcomes"]["ROLLBACK"] == old["outcomes"]["CONSOLE"] == "SKIPPED"
assert health["outcomes"]["CONTRACTS"] == health["outcomes"]["PRIOR_XML"] == "PASS"
assert health["contracts"]["passed"] == 358 and health["artifacts"]["contracts_xml"] == "62e0406e0d1a5bad67d863af2fa94fb0e1c422b15d1fc2063b999e8d8de4bcc5"
assert health["artifacts"]["observation_result"] == "fd34dcb9eef14e85a84ac7f3cbbb6a6f283fba67ae8305dee04caf53b0c57978"
assert health["artifacts"]["ready_result"] == "e234a6c1cf43730b594d1b21b7acc76574e34b9039bb11c88f8bff944c8f06cc"
assert health["observation"]["start_fresh_check"] is True
assert health["observation"]["profile_activity"]["longest_s"] == 309.999
gate = health["readiness"]
assert gate["rc"] == 3 and gate["health_window"]["reason"] == "XGW_MEMBERS_CHANGED"
assert gate["blocked_by"] == ["XGW_MEMBERS_UNMEASURED", "XGW_MEMBERS_CHANGED"]
assert gate["health_window"]["longest_idle_s"] == 43.435 and gate["health_window"]["completed"] == 0
assert gate["snapshot"]["members"] == dict(alive=4, dead=0, unmeasured=1)
assert gate["started_utc"] == "2026-12-28T17:04:27Z" and gate["ended_utc"] == "2026-12-28T17:11:21Z"
tree = json.loads(read("tree.json"))
assert health["tree_sha256"] == "b8740de1b84d1154388491983464ef56072b85bc8699cd3fe27d27c9e0fc9cbc"
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=76)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-member-history-2026-12-28-188de37b", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b", prior_report_sha="bf5b28a4dd38a1c878454d1c6fb74f09e7b544c1", prior_task_sha="d65b69c63e1a03f68bf95bf4e1366e8952f68bbd",
    prior_report_md_sha256="a709997743d97aac91e82ccaad46515a7b0405c3f468d05735f6f3a88eb88d3e", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="b83006f86e3ab875247ba818c2c4c99d8a452a4c", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. Относительно родителя изменены только наблюдатель, разбор журнала и их тесты. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к наблюдению.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта b83006f8, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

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
    copy_input "$PRIOR_XML" prior.xml 62e0406e0d1a5bad67d863af2fa94fb0e1c422b15d1fc2063b999e8d8de4bcc5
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
assert len(cases) == 364 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 107, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 34,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 358 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() <= cases.keys()
    added = cases.keys() - old.keys()
    assert len(added) == 6
    assert Counter(name.split("::")[0].split(".")[-1] for name in added) == {
        "test_release_health_watch": 4, "test_rotation_journal": 2,
    }
    assert all("member_history" in name or "timeline" in name
               or "test_profile_history_preserves_independent_limits[--member-history" in name
               for name in added)
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=358/358")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны 364/364, успешно сверенные входы и оба архива. Проверьте 107 случаев наблюдения и 34 случая журнала. При наличии прежнего JUnit b83006f8 совпадают все 358 прежних имён и исходов, добавлены 4 и 2 случая соответственно. В отчёте явно укажите результат для каждого из шести новых случаев. При ошибке сохраните первое свидетельство и перейдите к D.

## C. События в интервале проверки

Только после B получите одну сводку из журнала за полуоткрытый интервал 16:43:19–17:11:22 UTC 28 декабря 2026 года. Конец включает последнюю секунду строгого преддопуска. Не добавляйте более поздние события. Сохраняйте границы отдельно для наблюдения, промежутка между этапами и строгой проверки. Сверьте один и тот же процесс на обеих границах чтения. При недоступном или неполном журнале, смене процесса, ошибках времени или противоречивых счётчиках не делайте выводов о причинах.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-member-history.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
mkdir -m 700 "$pin/history"
start=$(date -u -d '2026-12-28T16:43:19Z' +%s)
end=$(date -u -d '2026-12-28T17:11:22Z' +%s)
test "$((end-start))" -eq 1683
rc=0
date -u +%FT%TZ >"$pin/history/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 10s 60s /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --member-history "$start" "$end" >"$pin/history/result.json" 2>"$pin/history/read.log" || rc=$?
date -u +%FT%TZ >"$pin/history/end"
printf 'HISTORY RC=%s\n' "$rc" | tee "$pin/history/rc.log"
(cd "$pin/history" && sha256sum result.json read.log rc.log start end >history.sha256)
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
test "$rc" -eq 0
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/history-check.log"
import json, sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from docs.helpers.rotation_journal import APPLY_SOURCES, EVENTS, RELATED_OUTCOMES

pin = Path(sys.argv[1])
raw = json.loads((pin / "history/result.json").read_bytes())
assert raw["status"] == "OBSERVED"
counts = raw["counts"]
assert counts["records"] == counts["timestamped_records"] > 0
assert counts["invalid_json"] == counts["window"]["records_without_timestamp"] == 0
assert counts["window"]["outside_records"] == 0 and counts["window"]["duration_s"] == 1683
assert counts["assembly_intervals"]["clock_regressions"] == 0
assert 1 <= raw["reads"]["slices"] <= raw["reads"]["requests"] <= 31
gate = json.loads((pin / "input/health.json").read_bytes())
origin = datetime.fromisoformat(gate["observation"]["started_utc"])
def offset(value):
    return int((datetime.fromisoformat(value) - origin).total_seconds()) * 1_000_000
before = offset(gate["observation"]["ended_utc"]) + 1_000_000
strict = offset(gate["readiness"]["started_utc"])
end = offset(gate["readiness"]["ended_utc"]) + 1_000_000
assert (before, strict, end) == (903_000_000, 1_268_000_000, 1_683_000_000)
segments = {"observation": [], "between": [], "strict": []}
sources = {}
events = Counter()
last = -1
for row in counts["timeline"]:
    stamp = row["offset_us"]
    assert type(stamp) is int and last <= stamp < end and stamp >= 0
    last = stamp
    kind = row["event"]
    if kind == "apply":
        assert set(row) == {"offset_us", "event", "source", "outcome"}
        assert row["source"] in {*APPLY_SOURCES.values(), "other"}
        assert row["outcome"] in {*RELATED_OUTCOMES, "unknown"}
        sources.setdefault(row["source"], Counter())[row["outcome"]] += 1
    else:
        assert set(row) == {"offset_us", "event"}
        assert kind in {*EVENTS, "rating_rebalance_proposed"}
        events[kind] += 1
    section = "observation" if stamp < before else "between" if stamp < strict else "strict"
    segments[section].append(row)
assert sources == counts["apply_sources"]
assert all(events[name] == count for name, count in counts["events"].items())
assert events["rating_rebalance_proposed"] == counts["related_changes"]["rating_rebalance_proposals"]
assert len(counts["timeline"]) == sum(map(len, segments.values()))
result = {"start_utc": gate["observation"]["started_utc"], "end_exclusive_utc": "2026-12-28T17:11:22Z",
          "strict_start_us": strict, "segments": segments}
(pin / "segments.json").write_text(json.dumps(result, indent=2))
for name, rows in segments.items():
    print(name, len(rows), dict(Counter(row["event"] for row in rows)))
    for row in rows:
        if row["event"] == "apply" or row["event"] in ("rotation_committed", "rating_rebalance_proposed"):
            stamp = origin + timedelta(microseconds=row["offset_us"])
            print(stamp.isoformat(), row["event"], row.get("source"), row.get("outcome"))
print("HISTORY=PASS")
PY
sha256sum "$pin/history/result.json" "$pin/segments.json" "$pin/history-check.log"
~~~

В отчёте отдельно покажите число завершений, отбрасываний, предложений по рейтингу, подтверждённых замен и применений по источнику и исходу. Для каждой перестановки, ротации, перевода в работу, изменения подписки и неизвестного применения укажите время относительно старта строгого окна. Учтите, что старое наблюдение читало 900 с по своим часам, а новый отрезок observation охватывает 903 с по UTC. Объясните различия без подгонки количества событий. Время остановки известно с точностью до секунды. Не приписывайте смену состава конкретному применению только по близости времени. Особенно различайте предложение по рейтингу, успешное применение через API и подтверждённую замену. При обрыве границ сборки не подставляйте вымышленные начало или конец. Сохраните сведения об открытых сборках, неоднозначных применениях и непарных границах.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-member-history-2026-12-28-188de37b.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-member-history-2026-12-28-188de37b <<'PY'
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
assert data["outcomes"]["HOST_READY"] == "BLOCKED" and data["install_possible"] is False
assert data["outcomes"]["READINESS"] == data["outcomes"]["APPLY"] == "SKIPPED"
assert data["outcomes"]["HOST_SUDO"] == "SKIPPED"
assert files["candidate.tar.gz"] == data["archive_sha256"]
assert files["baseline.tar.gz"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert files["previous.json"] == data["prior_report_json_sha256"]
assert files["health.json"] == data["health_report_json_sha256"]
if data["outcomes"]["HISTORY"] == "PASS":
    assert data["outcomes"]["OVERALL"] == "PASS" and data["outcomes"]["CONTRACTS"] == "PASS"
    assert data["outcomes"]["PRIOR_XML"] in ("PASS", "NOT_AVAILABLE")
    assert data["contracts"]["passed"] == data["contracts"]["tests"] == 364
    assert data["contracts"]["failed"] == data["contracts"]["skipped"] == 0
    assert data["history"]["rc"] == 0 and data["history"]["status"] == "OBSERVED"
    history = json.loads((pin / "history/result.json").read_bytes())
    assert data["history"]["counts"] == history["counts"]
    assert data["history"]["reads"] == history["reads"]
    assert data["history"]["segments"] == json.loads((pin / "segments.json").read_bytes())["segments"]
    for name, path in (("history_result", "history/result.json"), ("segments", "segments.json"),
                       ("contracts_xml", "contracts.xml")):
        assert data["artifacts"][name] == hashlib.sha256((pin / path).read_bytes()).hexdigest()
print("REPORT_PINS=PASS")
PY
~~~

Укажите PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, HISTORY и OVERALL. Передайте историю в history с фактическим RC, статусом, границами UTC, reads и counts из history/result.json, а также segments из segments.json. Укажите SHA-256 в artifacts.history_result, artifacts.segments, artifacts.contracts_xml и для остальных локальных свидетельств. Сохраните локально исходные входы, отчёты, JUnit, логи и результаты до обработки отчёта. Публикуйте только счётчики, обезличенные метки событий, относительные времена и проверочные данные. Для отсутствующего журнала, отброшенного результата или неподтверждённого процесса укажите BLOCKED и первую причину. При противоречии или ошибке кода укажите FAIL. Если история достоверна, но источник смены состава не установлен, укажите это явно. Успех диагностики подтверждает только корректность разбора.

Во всех исходах укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Ранее закрытые задания d848c96e и d65b69c6 не повторяйте. Никаких действий на шлюзе по этому ТЗ.
