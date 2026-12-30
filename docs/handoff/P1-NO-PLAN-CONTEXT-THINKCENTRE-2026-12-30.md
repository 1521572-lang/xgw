# ThinkCentre · P1 · Учёт состояния шлюза при разборе no_plan

**Flash · задание `p1-no-plan-context-2026-12-30-dc1b982a` · 30 декабря 2026 года.**

[Предыдущая проверка](https://github.com/1521572-lang/xgw/blob/060b95045d6948632d3db1766a67060ffc616a1b/docs/reports/p1-no-plan-delay-2026-12-30-13b6a5e9.md) подтвердила 534/534 и сравнение с 900 с на обычных синтетических входах. В аварийных режимах демон передаёт планировщику нулевую задержку. В начале RESERVE он вообще пропускает вызов. Старый анализатор применял общий интервал ко всем завершениям no_plan. Проверьте разделение состояний на снимках и независимо перехватите аргумент настоящего метода _rotate на стендовой подмене из tests/test_daemon.py. Цель для подписок — сохранить строгий допуск R4 до отдельного решения владельца.

**Границы.** Только Flash. Привязка в Git и передача сверенных входов по носителю только для чтения в изолированную VM без сети. Синтетические проверки, отдельная повторная обработка уже обезличенных снимков при наличии. Рабочий шлюз исключён из задания. Запрещены чтение его состояния, журналов и конфигурации, работа с подписками, сеть, CI, смена таймеров, новый проход наблюдения или допуска, установка, откат, выпуск и слияние. Время строгой проверки 300 с не связано с интервалом ротации. Строгая проверка R4 остаётся заблокированной. Установка потребует отдельного решения владельца.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `dc1b982a278afc482a0b6ea4a52686a7e8d42138` |
| Родитель и основа | `13b6a5e90b50823d39b3284970c9270735dec92f` |
| Ref | `refs/heads/codex/no-plan-context-20261230` |
| SHA-256 бандла | `09e540f4229473db06dfc8a49b738acc44d9f0afbecf172b37cedecb15f7ae34` |
| candidate.tar | `221994fd8f1f16094ef62628313b80bc78179562d1d5fd940304d2317b20f1d1` |
| parent.tar | `c79345815883c9e1b5e0610e1ddc7c645620883671e13fc821423b76832b0047` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R4 · 2 232 428 байта | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| Отчёт о штатной задержке | `060b95045d6948632d3db1766a67060ffc616a1b` |
| Отчёт о запасных | `719c5c170f9464e17b5e807c8c63b9261ae9a5c5` |
| SHA-256 исходного observe/result.json | `58a09aa1eba6f0492193193ec7e4a6d33308e907a8d86fcd9d73251484e3ff57` |
| SHA-256 предыдущего JUnit | `b8e20111350af17607ce4f4d9cd582aa3aa7653a0ec9af154aa625b435535330` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=dc1b982a278afc482a0b6ea4a52686a7e8d42138
parent=13b6a5e90b50823d39b3284970c9270735dec92f
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/no-plan-context-20261230
card=docs/handoff/P1-NO-PLAN-CONTEXT-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-no-plan-context.bundle
pin=$(mktemp -d /var/tmp/xgw-no-plan-context.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-no-plan-context-2026-12-30-dc1b982a' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-no-plan-context-2026-12-30-dc1b982a.{md,json})"
test "$(git rev-parse "$task^")" = 060b95045d6948632d3db1766a67060ffc616a1b
test "$(git rev-parse "$task^^")" = 1294b1eb763afcdf542da0fe7fbebcf8ce4434d7
test "$(git rev-parse "$task^^^")" = 9aa1557c4faca9337a63209169dfd4aeb85b7856
test "$(git rev-parse "$task^^^^")" = 719c5c170f9464e17b5e807c8c63b9261ae9a5c5
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "9aa1557c4faca9337a63209169dfd4aeb85b7856:docs/handoff/P1-NO-PLAN-DELAY-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'a9534232b2e62f00a3570f2d90093fcb5bc01bd38f07bdefb3dda53d73b57c07  -'
git show "9aa1557c4faca9337a63209169dfd4aeb85b7856:docs/handoff/artifacts/xgw-p1-no-plan-delay.bundle" | sha256sum | grep -Fx '7deccf2c2113871f5058be5dca313b5413a39189c43a1bc0bc516d1b2f27f3c5  -'
git show "060b95045d6948632d3db1766a67060ffc616a1b:docs/reports/p1-no-plan-delay-2026-12-30-13b6a5e9.md" | sha256sum | grep -Fx 'a9da06e2dabcf9f99e5daba6230fb7abc092e026ac91013bee6507dd4c5b1f65  -'
git show "060b95045d6948632d3db1766a67060ffc616a1b:docs/reports/p1-no-plan-delay-2026-12-30-13b6a5e9.json" | sha256sum | grep -Fx '819ca4f294efe4e018e6680c1b4af14942e96a3832e3e44ea96bfd630f921904  -'
git show "d2c0ed5bbf52182ff6ac0706da324e7fd5624510:docs/handoff/P1-NO-PLAN-EVIDENCE-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '473f04e448528658a1ec8b163382ef521a318082a071de08fd1222c3ce38493b  -'
git show "d2c0ed5bbf52182ff6ac0706da324e7fd5624510:docs/handoff/artifacts/xgw-p1-no-plan-evidence.bundle" | sha256sum | grep -Fx '79fdf811814ea7dbd53a6907fb003968ee8e07973fbfdf8e7d0df405bb282bdc  -'
git show "719c5c170f9464e17b5e807c8c63b9261ae9a5c5:docs/reports/p1-no-plan-evidence-2026-12-30-f41ca174.md" | sha256sum | grep -Fx 'a71b964dfecffbb976554b3105af9cd49b6722720985d2182288033a083b394b  -'
git show "719c5c170f9464e17b5e807c8c63b9261ae9a5c5:docs/reports/p1-no-plan-evidence-2026-12-30-f41ca174.json" | sha256sum | grep -Fx '784bb25dfa0addb6de8649f03b07f279ec15a3ad718e72c519cb9978abda33a5  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t110')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t50')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_health_watch.py\ntests/test_daemon.py\ntests/test_release_health_watch.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --exit-code "$source_r2" "$code" -- src/xgw/config.py src/xgw/apply/rotation.py src/xgw/daemon.py
git diff --exit-code "$parent" "$code" -- src/xgw/config.py src/xgw/apply/rotation.py
git show "$code:src/xgw/config.py" | grep -Fx '    rotate_after_min: int = 15'
git show "$code:src/xgw/apply/rotation.py" | grep -F '>= rotate_after'
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
09e540f4229473db06dfc8a49b738acc44d9f0afbecf172b37cedecb15f7ae34  code.bundle
221994fd8f1f16094ef62628313b80bc78179562d1d5fd940304d2317b20f1d1  candidate.tar
c79345815883c9e1b5e0610e1ddc7c645620883671e13fc821423b76832b0047  parent.tar
7f552120f82b3142ddc6142d6b3657a6e31a45eed898c970ecf6f0a4c9260e55  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
PINS
~~~

Проверьте оба предыдущих отчёта, их ТЗ и бандлы. Изменены три файла вне поставки. Сравните с R2 реализацию _rotate, исходную настройку и планировщик. При любом расхождении остановитесь.

## B. Входы и контракты в автономной VM

Используйте только абсолютные пути, явно заданные как PRIOR_XML для contracts.xml по `13b6a5e9` и OBSERVE_JSON для сохранённого observe/result.json из преддопуска R4. При отсутствии каждого из них укажите NOT_AVAILABLE. Нельзя брать последнюю копию без проверки хеша. При отсутствии обоих входов остаются все контракты и обязательная синтетическая сверка. Нужен TEST_PY из подготовленного окружения. В A сохраните candidate.tar, delta, names. Проверьте прежний отчёт по привязке в A. Не используйте файл ready/result.json вместо observe/result.json. Оригиналы оставьте на месте. Передайте только проверенные входы через носитель только для чтения. Зафиксируйте SHA-256 образа VM и нового sources.sha256. Блоки B–C выполняйте в одной сессии из нового приватного каталога pin внутри изолированной VM.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /* && $(ls /sys/class/net) = lo ]]
systemd-detect-virt --vm --quiet
cd "$pin"
printf '%s  candidate.tar\n' 221994fd8f1f16094ef62628313b80bc78179562d1d5fd940304d2317b20f1d1 | sha256sum --strict -c -
mkdir -m 700 input candidate contract-home contract-tmp fixture-root
sha256sum --strict -c - <<'INPUT'
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
INPUT
install -m 0400 candidate.tar delta names input/
copy_input() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "$name" | tee -a inputs.log
        return
    fi
    [[ "$src" = /* && ! -L "$src" ]]
    printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -
    install -m 0400 -- "$src" "input/$name"
}
if [[ -n ${OBSERVE_JSON:-} ]]; then
    copy_input "$OBSERVE_JSON" observation.json 58a09aa1eba6f0492193193ec7e4a6d33308e907a8d86fcd9d73251484e3ff57
    test -f input/observation.json
fi
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml b8e20111350af17607ce4f4d9cd582aa3aa7653a0ec9af154aa625b435535330
fi
if [[ -n ${PRIOR_XML:-} ]]; then test -f input/prior.xml; fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
tar -xf input/candidate.tar -C candidate
cd "$pin/candidate"
test_py=$TEST_PY
[[ "$test_py" = /* && -x "$test_py" ]]
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_release_health_watch.py \
    tests/test_release_stable_health.py tests/test_release_measured_health.py \
    tests/test_release_systemd_recheck.py tests/test_release_archive_window_readiness.py \
    tests/test_rotation_journal.py tests/test_release_window_archives.py tests/test_release_backup_window.py tests/test_rotation.py \
    tests/test_daemon.py::test_no_plan_context_planner_delay_by_state \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
if [[ $contract_rc == 0 ]]; then
    if [[ -n ${PRIOR_XML:-} ]]; then test -f "$pin/input/prior.xml"; fi
    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 552 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 214, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 43,
    "test_release_window_archives": 51, "test_release_backup_window": 18,
    "test_rotation": 21, "test_daemon": 4,
}
added = {name for name in cases if "test_release_health_watch::test_no_plan_delay_reference_" in name}
rotation = {name for name in cases if "test_rotation::test_no_plan_delay_planner_" in name}
existing = {name for name in cases if "test_release_health_watch::test_no_plan_evidence_" in name}
assert len(added) == 15 and len(rotation) == 8 and len(existing) == 18
print("REFERENCE=PASS NEW=15 ORIGINAL=18")
print("PLANNER=PASS BASE=13 NEW=8")
context = {name for name in cases if "::test_no_plan_context_" in name}
assert len(context) == 18
assert sum("test_daemon::test_no_plan_context_planner_delay_by_state" in name for name in context) == 4
print("CONTEXT=PASS REPORT=14 DAEMON=4")
assert sum("test_mobile_status_requires_exact_r2_to_r3_transition" in name for name in cases) == 11
assert sum("test_subscription_picker_requires_exact_r2_to_r4_transition" in name for name in cases) == 18
print("SUBSCRIPTION_PICKER=PASS PREVIOUS=18/18")
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 534 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - context
    assert added | rotation | existing <= old.keys()
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=534/534")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

## C. Сверка режимов планировщика на сохранённых данных

Внутри VM проверьте смешанную серию и прежнюю синтетическую последовательность. Сохранённые данные сравните отдельно по тем же завершениям. При наличии только агрегатов используйте RECORDED=NOT_AVAILABLE.

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src:tests \
    TMPDIR="$pin/contract-tmp" "$test_py" -B -P - "$pin/input" <<'PY' | tee "$pin/evidence.log"
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
from docs.helpers.release_health_watch import summarize_no_plan, compare_no_plan_delay
from xgw.config import Config
import xgw.apply.rotation as planner
import xgw.config as config

root = Path.cwd().resolve()
assert Path(planner.__file__).resolve() == root / "src/xgw/apply/rotation.py"
assert Path(config.__file__).resolve() == root / "src/xgw/config.py"
interval_s = Config().filters.rotate_after_min * 60
assert type(interval_s) is int and interval_s == 900
print("SOURCE_DEFAULT=PASS INTERVAL_S=900")

def reading(dead, kind="complete", choice="no_plan"):
    return {"state": "DEGRADED",
        "kind": kind, "members": {"dead": dead}, "spares": {"total": 58},
        "rotation": {"decision": choice, "eligible_spares": 40, "eligible_paths": 32,
                     "other_eligible_paths": 31, "dead_member_ages_known": dead,
                     "oldest_dead_s": 6.9, "note": "fixture-private"},
    }

def audit(rows, label):
    before = json.dumps(rows, sort_keys=True, allow_nan=False)
    assert Counter(row["kind"] for row in rows) == {"complete": 45, "checkpoint": 13, "repeat": 51}
    completed = [row for row in rows if row["kind"] == "complete"]
    assert Counter(row["rotation"]["decision"] for row in completed) == {
        "no_plan": 16, "state_not_eligible": 29,
    }
    result = summarize_no_plan(rows)
    assert json.dumps(rows, sort_keys=True, allow_nan=False) == before
    assert result["completions"] == 16 and result["dead_member_readings"] == 17
    assert result["multi_dead_completions"] == 1
    assert sum(result["reserve"].values()) == 16
    assert result["reserve"].keys() <= {
        "different_path", "shared_paths_only", "no_spares", "paths_only", "unknown",
    }
    assert set(result) == {"completions", "dead_member_readings", "multi_dead_completions",
                           "reserve", "fully_aged_completions", "max_fully_measured_age_s"}
    assert 0 <= result["fully_aged_completions"] <= 16
    assert (result["max_fully_measured_age_s"] is None) == (result["fully_aged_completions"] == 0)
    assert "fixture-private" not in json.dumps(result) and "start_fresh_check" not in result
    contexts = Counter(row.get("state") if row.get("state") in (
        "DEGRADED", "HEALTHY", "LEAK", "ALL_DEAD", "RESERVE") else "unknown"
        for row in completed if row["rotation"]["decision"] == "no_plan")
    assert sum(contexts.values()) == 16
    print(label + "_STATES", json.dumps(contexts, sort_keys=True))
    for delay_s in (240, 300, interval_s):
        summary = compare_no_plan_delay(rows, delay_s)
        counts, paths = summary["completions"], summary["different_path"]
        assert set(summary) == {"reference_s", "completions", "different_path"}
        assert summary["reference_s"] == delay_s and sum(counts.values()) == 16
        assert set(counts) <= {"emergency", "exception", "unknown", "below", "boundary", "reached"}
        assert paths == counts
        assert counts.get("emergency", 0) == contexts["ALL_DEAD"] + contexts["RESERVE"]
        assert counts.get("exception", 0) == contexts["HEALTHY"] + contexts["LEAK"]
        assert counts.get("unknown", 0) == contexts["unknown"]
        if delay_s == interval_s and contexts["DEGRADED"] == 16:
            assert counts == {"below": 16}
        if label == "RECORDED" and delay_s >= 300:
            assert counts.get("below", 0) == contexts["DEGRADED"]
        if label == "RECORDED" and delay_s == 240 and contexts["DEGRADED"] == 16:
            assert counts == {"below": 14, "reached": 2}
        assert "fixture-private" not in json.dumps(summary)
        print(label + "_DELAY", json.dumps(summary, sort_keys=True, allow_nan=False))
    assert json.dumps(rows, sort_keys=True, allow_nan=False) == before
    print(label, json.dumps(result, sort_keys=True, allow_nan=False))
    return result

mixed = [reading(1) for _ in range(7)]
for row, state in zip(mixed, ("DEGRADED", "ALL_DEAD", "RESERVE", "HEALTHY", "LEAK",
                              "fixture-private", None), strict=True):
    row["state"] = state
grace = reading(1, choice="reserve_grace")
grace["state"] = "RESERVE"
mixed += [grace, reading(1, "checkpoint"), reading(1, "repeat")]
assert summarize_no_plan(mixed)["completions"] == 7
for seconds in (240, 300, 900):
    split = compare_no_plan_delay(mixed, seconds)
    assert split["completions"] == split["different_path"] == {
        "below": 1, "emergency": 2, "exception": 2, "unknown": 2,
    }
    assert "fixture-private" not in json.dumps(split)
print("STATE_MATRIX=PASS")
rows = [reading(1) for _ in range(15)] + [reading(2)]
rows += [reading(0, choice="state_not_eligible") for _ in range(29)]
rows += [reading(1, kind) for kind, count in (("checkpoint", 13), ("repeat", 51)) for _ in range(count)]
for idx, age in enumerate((239.9, 240, 240.1, 287, 300, 300.1, 899.9)):
    rows[idx]["rotation"]["oldest_dead_s"] = age
fixture = audit(rows, "FIXTURE")
assert compare_no_plan_delay(rows, 240)["completions"] == {"below": 10, "boundary": 1, "reached": 5}
assert compare_no_plan_delay(rows, 300)["completions"] == {"below": 13, "boundary": 1, "reached": 2}
assert fixture["reserve"] == {"different_path": 16}
assert fixture["fully_aged_completions"] == 16 and fixture["max_fully_measured_age_s"] == 899.9
print("FIXTURE=PASS")
path = Path(sys.argv[1]) / "observation.json"
if path.is_file():
    body = path.read_bytes()
    assert hashlib.sha256(body).hexdigest() == "58a09aa1eba6f0492193193ec7e4a6d33308e907a8d86fcd9d73251484e3ff57"
    report = json.loads(body)
    assert report["status"] == "OBSERVED" and report["completed"] == 45
    assert report["checkpoints"] == 13 and report["repeated"] == 51
    assert sorted(e["dead_reads"] for group in report["member_episodes"] for e in group) == [4, 13]
    assert len(report["samples"]) == 109
    actual = audit(report["samples"], "RECORDED")
    assert actual["reserve"] == {"different_path": 16}
    assert actual["fully_aged_completions"] == 16 and actual["max_fully_measured_age_s"] == 287.0
    print("RECORDED=PASS")
else:
    print("RECORDED=NOT_AVAILABLE")
PY
sha256sum "$pin/evidence.log" "$pin/contract-check.log" "$pin/input/sources.sha256"
~~~

**Критерии.** Требуются 552/552. Сравните 534 прежних ключа с переданным XML. В 14 новых проверках разбора подтвердите границы состояний, неполное измерение, сохранение привязки пути к завершению, исключение повторов, промежуточных чтений и reserve_grace. Ещё четыре проверки используют Harness с подменёнными службами, часами и планировщиком. При настройке 7 минут DEGRADED передаёт 7, ALL_DEAD передаёт 0. За секунду до конца RESERVE_GRACE вызова нет, ровно на границе RESERVE передаёт 0. После каждого сценария исходная настройка равна 7. Запускать рабочий сервис запрещено.

**Интерпретация.** Сопоставьте число завершений по состояниям и срезам возраста. Для неизвестных состояний публикуйте только unknown. При наличии исходных данных повторно сверьте 16 завершений, 17 чтений участников, один одновременный отказ и максимум 287 с. Только для DEGRADED сравнивайте возраст со стандартным интервалом. Для ALL_DEAD и RESERVE после паузы используется emergency, для HEALTHY и LEAK действует особое условие входа exception. Факт смены сервера, причину отсутствия замены и реальную настройку по снимку определить нельзя. Отдельное чтение с возрастом 6,9 с к серии добавлять нельзя.

## D. Отчёт и остановка

Опубликуйте `docs/reports/p1-no-plan-context-2026-12-30-dc1b982a.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 (по `060b95045d6948632d3db1766a67060ffc616a1b`). Запишите UTC, версии, SHA-256 образа и входов, PIN, TARGET_HEADS, INPUTS, CONTRACTS, CLI_REGRESSION, NO_PLAN_EVIDENCE, REFERENCE, PLANNER, CONTEXT, STATE_MATRIX, PRIOR_XML, SOURCE_DEFAULT, FIXTURE, RECORDED, SHUTDOWN и OVERALL, RC всех этапов, первую ошибку и полные SHA-256 XML и журналов. Публикуйте только агрегаты и четыре синтетических результата передачи интервала. Если контракты и модель прошли, а сохранённого файла нет, допустим OVERALL=PASS с RECORDED=NOT_AVAILABLE. Любое несовпадение хеша блокирует этап и дальнейший разбор. Укажите `actual_delay=UNKNOWN`, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, DIRECTORY=NOT_RECHECKED. Не публикуйте приватные пути, необработанные JSON, XML, имена, отпечатки участников, адреса, настройки и ключи. Остановитесь после публикации.
