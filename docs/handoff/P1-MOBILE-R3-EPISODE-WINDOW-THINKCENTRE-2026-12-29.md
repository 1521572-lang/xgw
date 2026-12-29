# ThinkCentre · P1 · Преддопуск R3 с учётом повторных отказов

**Flash · задание `p1-mobile-r3-episode-window-2026-12-29-081d2df8` · 29 декабря 2026 года.**

[Отчёт df2d0f22](https://github.com/1521572-lang/xgw/blob/2c5b22ea6cac70c325992233b0ed6dc0634f631d/docs/reports/p1-mobile-r3-member-episodes-2026-12-29-df2d0f22.md) подтвердил 448/448 контрактов. В истории 10:22:15–11:01:18 UTC пять переходов в DEGRADED, четыре восстановления, последний отказ с 11:00:19 остался открытым на границе окна. При наблюдении 11:12:06–11:32:08 UTC отказов участников не было. Одна подготовка Xray завершилась отказом по DNS без перехода в DEGRADED. Непрерывный покой 600 с, последнее чтение repeat. Установите время восстановления в журнале и проверьте отдельное окно с полностью измеренным составом.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Контракты в приватном временном дереве с отдельным XGW_ROOT. На рабочем шлюзе только чтение установленных файлов, ярлыков, снимка, свойств systemd и ограниченной истории xgw.service через штатные помощники. Без sudo, запросов панели, дополнительных проб, чтения БД, конфигов, подписок и резервных копий. Без перезапусков, установки, отката, сборки, CI и выпуска. Разрешение на R2 использовано. Результат проверки R3 передайте владельцу для отдельного решения. В поставке R3 относительно R2 меняется только watch/status.py. В установленном R2 фактические 3/58 при 5/243 в nodes. Считайте участников и запасных по спискам members и spares.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `081d2df8fc30bcad86b6605ff1bc62eba05eaf85` |
| Родитель и основа | `df2d0f22a50cc564a2edce350458ba51b3e897af` |
| Ref | `refs/heads/codex/mobile-r3-episode-window-20261229` |
| SHA-256 бандла | `9a1ed1902f4d1b2a70c26bb73e0390b1ce561cc6f7432557b3a63a14d00ee2c7` |
| candidate.tar | `529c30a34c3869a735df6f0e9cca97b24b4117b07771d7952708d4cfae865d64` |
| parent.tar | `f2e7654a88e30a986aeca2d5115cebca0de3e42b4e26a51ad26c168bcc78df67` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R3 · 2 231 833 байта | `9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R3 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=081d2df8fc30bcad86b6605ff1bc62eba05eaf85
parent=df2d0f22a50cc564a2edce350458ba51b3e897af
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/mobile-r3-episode-window-20261229
card=docs/handoff/P1-MOBILE-R3-EPISODE-WINDOW-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-r3-episode-window.bundle
pin=$(mktemp -d /var/tmp/xgw-r3-episode-window.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-mobile-r3-episode-window-2026-12-29-081d2df8' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-mobile-r3-episode-window-2026-12-29-081d2df8.{md,json})"
test "$(git rev-parse "$task^")" = 2c5b22ea6cac70c325992233b0ed6dc0634f631d
test "$(git rev-parse "$task^^")" = b1ead9f34d3b7f923e61d75955d97175a1506ffd
test "$(git rev-parse "$task^^^")" = 3200f72cc7fae1adf34e96ef37d66e9c06e1081d
test "$(git rev-parse "$task^^^^")" = 354213b2f8c4914aeca9a58a12631323991fc970
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "3200f72cc7fae1adf34e96ef37d66e9c06e1081d:docs/handoff/P1-MOBILE-R3-MEMBER-EPISODES-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '3a23378263ca6aed516e6ea04410c1bed292e176f30ca1e3d6130fd25ade6988  -'
git show "3200f72cc7fae1adf34e96ef37d66e9c06e1081d:docs/handoff/artifacts/xgw-p1-mobile-r3-member-episodes.bundle" | sha256sum | grep -Fx '962de5ffc2ee9120fb3050abdcbb67d7efe8efa11e58c097f5cc0ceb33b35833  -'
git show "2c5b22ea6cac70c325992233b0ed6dc0634f631d:docs/reports/p1-mobile-r3-member-episodes-2026-12-29-df2d0f22.md" | sha256sum | grep -Fx '17b75730b746b8fdb2e5af9913dd952cb53248efbc571edde776c90513fab1f8  -'
git show "2c5b22ea6cac70c325992233b0ed6dc0634f631d:docs/reports/p1-mobile-r3-member-episodes-2026-12-29-df2d0f22.json" | sha256sum | grep -Fx 'f436077cc99faaabc1984b9292c8fdc5667093d5918be3c7f7ad9159cb0739ec  -'
git show "354213b2f8c4914aeca9a58a12631323991fc970:docs/reports/p1-mobile-r3-completion-gap-2026-12-29-afe72dd9.json" | sha256sum | grep -Fx '9c78135e2647ba7c42cc73fc15790263b8bbe094c1b16a7364518aa63b5f5d68  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t92')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t32')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_health_watch.py\ntests/test_release_health_watch.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
9a1ed1902f4d1b2a70c26bb73e0390b1ce561cc6f7432557b3a63a14d00ee2c7  code.bundle
529c30a34c3869a735df6f0e9cca97b24b4117b07771d7952708d4cfae865d64  candidate.tar
f2e7654a88e30a986aeca2d5115cebca0de3e42b4e26a51ad26c168bcc78df67  parent.tar
a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R3_ARCHIVE. При наличии сохранённого JUnit проверки df2d0f22 задайте PRIOR_XML. При отсутствии укажите NOT_AVAILABLE. Используйте готовый TEST_PY. Оба архива должны совпасть с принятыми хешами. При недоступности архива выполняйте только контракты и отмечайте зависимые стадии BLOCKED.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input candidate contract-home contract-tmp fixture-root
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
copy_input "${XGW_R2_ARCHIVE:-}" baseline.tar.gz 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
copy_input "${XGW_R3_ARCHIVE:-}" candidate.tar.gz 9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b
if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then
    copy_input "$PRIOR_XML" prior.xml f46987d7d2f9a903eeaf0dd4144450cff83973b35abb119886fe80dd667f219f
fi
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
    tests/test_rotation_journal.py tests/test_release_window_archives.py tests/test_release_backup_window.py \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
if [[ $contract_rc == 0 ]]; then
    if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then test -f "$pin/input/prior.xml"; fi
    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 453 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 164, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 37,
    "test_release_window_archives": 33, "test_release_backup_window": 18,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 21 and all("test_release_window_archives" in name for name in mobile)
added = {name for name in cases if "::test_roster_episodes_" in name}
assert len(added) == 5 and all("test_release_health_watch" in name for name in added)
assert sum("::test_member_episodes_" in name for name in cases) == 6
assert sum("::test_completion_gap_" in name for name in cases) == 6
assert sum("::test_roster_quiet_" in name for name in cases) == 5
assert sum("::test_failure_timeline_" in name for name in cases) == 3
assert sum(name.endswith("::test_member_history_reads_one_past_window") for name in cases) == 1
print("ROSTER_EPISODES=PASS", sorted(added))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 448 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - added
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=448/448")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~


Для C нужны 453/453 без пропусков. Проверьте пять новых случаев учёта отказов при ожидании устойчивого состава. Повторные отказы, тайм-аут, замена, разрыв измерений и смена процесса должны обрабатываться без раскрытия идентификаторов. При расхождении остановитесь до наблюдения.

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2231692
test "$(stat -c %s "$pin/input/candidate.tar.gz")" = 2231833
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/baseline.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$pin/input/candidate.tar.gz" --sha256 9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b \
    --source "$pin/candidate" src/xgw/watch/status.py | tee "$pin/DELTA-R2-R3.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/DELTA-R2-R3.log"
sha256sum "$pin/DELTA-R2-R3.log"
PYTHONPATH=src /usr/bin/python3 -B -P - <<'PY' >"$pin/live-counts.json"
from pathlib import Path
import json
from xgw.paths import Paths
from xgw.watch.status import read_status

snapshot = read_status(Paths(root=Path("/")), max_age=180)
if snapshot is None or any(not isinstance(snapshot.get(key), list) for key in ("members", "spares")):
    print(json.dumps({"status": "BLOCKED"}))
else:
    counts = {key: len(snapshot[key]) for key in ("members", "spares")}
    nodes = snapshot.get("nodes")
    reported = {key: nodes.get(key) if isinstance(nodes, dict) else None for key in counts}
    print(json.dumps({"status": "OBSERVED", "actual": counts, "reported": reported,
                      "match": counts == reported, "state": snapshot.get("state")}))
PY
sha256sum "$pin/live-counts.json"
~~~

## C. Наблюдение и отдельная строгая проверка

Запустите C одним блоком в графической сессии владельца с обычными HOME и XDG. Сначала прочитайте историю предыдущего наблюдения. При недоступной истории укажите причину и проведите только новое наблюдение. Проверьте восстановление после перехода в DEGRADED в 11:00:19 UTC. Сверьте последующие переходы и событие DNS в 11:21:23 UTC. Учитывайте округление времени. При недостатке данных укажите, какие выводы недоступны. Затем один проход наблюдения до 90 минут с шагом 10 с. Порог пассивного наблюдения для этого задания 1200 с непрерывного покоя после последней помехи. Это длительность последней диагностики без потерь участников. Учитывайте изменения состава и профилей на каждом чтении. При подтверждённом обмене один к одному начните отсчёт заново после свежего complete. При неподтверждённой смене остановитесь. При DEGRADED с недоступным участником дождитесь восстановления. При разрыве полных измерений сохраните completion_gaps и заново отсчитайте 1200 с. При разрыве часов, смене процесса или невалидном снимке остановитесь. Сохраните swap_attempts, roster_resets, last_roster_reset_s, checkpoint_failures, events, журнал и максимум покоя. Укажите состав по фактическим участникам в последнем complete и в последнем чтении. Запрещено публиковать идентификаторы участников.

Только после непрерывных 1200 с покоя и свежего complete HEALTHY со всеми измеренными живыми участниками и idle запустите отдельный строгий преддопуск с нуля. В строгом окне обязательны 300 с непрерывного HEALTHY с полным набором измерений в пределах 1800 с. При занятой сборке или явном alive=null начните отсчёт заново. Смена участников, недоступность, смена процесса и разрыв измерений блокируют окно. Сохраните результат первого прохода. При отказе на checkpoint допустимо только предусмотренное помощником наблюдение за ближайшим complete, оно не меняет блокировку.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-r3-episode-window.* ]]
cd "$pin/candidate"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
history_start=$(date -u -d '2026-12-29 11:00:00' +%s)
history_end=$(date -u -d '2026-12-29 11:32:08' +%s)
test "$((history_end - history_start))" -eq 1928
history_rc=0
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 15s 90s /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --member-history "$history_start" "$history_end" >"$pin/history.json" 2>"$pin/history.log" || history_rc=$?
printf 'HISTORY RC=%s\n' "$history_rc"
sha256sum "$pin/history.json" "$pin/history.log"
[[ $history_rc == 0 || $history_rc == 3 ]]
/usr/bin/python3 -I -B - "$pin/history.json" "$history_rc" <<'PY'
import json, sys
from pathlib import Path
history = json.loads(Path(sys.argv[1]).read_bytes())
assert (history["status"] == "OBSERVED") == (sys.argv[2] == "0")
if history["status"] == "OBSERVED":
    counts = history["counts"]
    assert counts["window"]["duration_s"] == 1928
    print("HISTORY", counts["records"], counts["events"])
    print("TIMELINE", counts["timeline"])
    print("FAILURES", counts["failure_timeline"])
else:
    print("HISTORY", history["status"], history.get("reason"))
PY
mkdir -m 700 "$pin/observe"
observe_rc=0
date -u +%FT%TZ >"$pin/observe/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 15s 92m /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --rotation-journal --wait-for-stable-roster --roster-quiet-seconds 1200 --restart-after-completion-gap >"$pin/observe/result.json" 2>"$pin/observe/read.log" || observe_rc=$?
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
gaps = observed["completion_gaps"]
assert len(gaps) == observed["events"].get("completion_gaps", 0)
for gap in gaps:
    assert gap["after_s"] > gap["before_s"] >= 0
    assert max(gap["read_gap_s"], gap["measurement_gap_s"]) >= 180
    assert abs(gap["read_gap_s"] - gap["after_s"] + gap["before_s"]) <= 0.002
    if observed["start_fresh_check"]:
        assert observed["last"]["elapsed_s"] - gap["after_s"] >= 1200
activity = observed["profile_activity"]
groups = observed["member_episodes"]
if observed["status"] == "OBSERVED" or observed["reason"] == "XGW_PROFILE_QUIET_TIMEOUT":
    assert len(groups) == activity["unavailable_distinct"]
    episodes = [e for group in groups for e in group]
    assert sum(e["dead_reads"] for e in episodes) == sum(
        row["members"]["dead"] for row in observed["samples"] if row["kind"] == "complete")
    for episode in episodes:
        assert episode["first_dead_s"] <= episode["last_dead_s"]
        assert sum(episode["decisions"].values()) == episode["dead_reads"]
        if episode["outcome"] == "recovered":
            assert episode["duration_s"] == round(episode["end_s"] - episode["first_dead_s"], 2)
        else:
            assert episode["duration_s"] is None
    if observed["start_fresh_check"]:
        assert all(e["outcome"] != "open" for e in episodes)
        assert all(observed["last"]["elapsed_s"] - e["end_s"] >= 1200 for e in episodes)
    print("MEMBER_EPISODES", groups)
else:
    assert not groups
resets, last_reset = observed["roster_resets"], observed["last_roster_reset_s"]
assert type(resets) is int and 0 <= resets <= len(observed["samples"])
assert (resets == 0) == (last_reset is None)
attempts = observed["swap_attempts"]
assert isinstance(attempts, list)
assert sum(entry["paired"] for entry in attempts) == resets
for entry in attempts:
    assert entry["from_us"] <= entry["to_us"]
    assert entry["before_kind"] in ("complete", "checkpoint", "repeat")
    assert entry["kind"] in ("complete", "checkpoint", "repeat")
    assert entry["before_count"] - entry["removed"] + entry["added"] == entry["after_count"]
    assert 0 <= entry["from_spares"] <= entry["added"]
    assert 0 <= entry["to_spares"] <= entry["removed"]
    assert entry["paired"] is (entry["added"] == entry["removed"] == entry["from_spares"] == entry["to_spares"] == 1)
    if entry["next_complete"] is not None:
        assert entry["next_complete"]["offset_us"] >= entry["to_us"]
        assert type(entry["next_complete"]["same_roster"]) is bool
if observed["reason"] == "XGW_MEMBERS_CHANGED":
    assert len(attempts) == resets + 1 and not attempts[-1]["paired"]
    assert attempts[-1]["kind"] == observed["last"]["kind"] and attempts[-1]["next_complete"] is None
    assert attempts[-1]["members"] == observed["last"]["members"]
    assert attempts[-1]["assembly_state"] == observed["last"]["rotation"]["assembly_state"]
    assert activity["samples"] + 1 == len(observed["samples"])
    assert not observed["start_fresh_check"]
else:
    assert len(attempts) == resets
if observed["reason"] == "SYSTEMD_DAEMON_CHANGED_DURING_READ":
    assert not attempts and not resets and not observed["samples"]
if sys.argv[2] == "0" and resets:
    assert observed["last"]["elapsed_s"] - last_reset >= 1200
assert observed["profile_quiet_limit_s"] == 5400 and len(observed["samples"]) <= 541
assert activity["required_s"] == 1200 and activity["samples"] <= len(observed["samples"])
assert 0 <= activity["current_s"] <= activity["longest_s"] <= 5400
assert activity["changes"].keys() <= {"members", "spares"}
assert activity["unavailable_complete_reads"] <= observed["completed"]
assert activity["unavailable_with_profile_changes"] <= min(
    activity["unavailable_distinct"], activity["distinct"]["members"])
for role in ("members", "spares"):
    assert 0 <= activity["distinct"][role] <= activity["changes"].get(role, 0)
if observed["status"] == "OBSERVED":
    assert activity["current_s"] >= 1200 and activity["samples"] == len(observed["samples"])
if observed["status"] == "OBSERVED":
    assert observed["start_fresh_check"] is True and len(observed["samples"]) >= 2
    assert observed["last"]["kind"] == "complete" and observed["last"] == observed["last_complete"]
    assert observed["last"]["rotation"]["assembly_state"] == "idle"
    assert observed["last"]["elapsed_s"] <= 5400
    assert observed["last"]["members"]["alive"] > 0
    assert observed["last"]["members"]["dead"] == observed["last"]["members"]["unmeasured"] == 0
if observed["start_fresh_check"]:
    assert observed["status"] == "OBSERVED" and observed["last_complete"]["state"] == "HEALTHY"
    assert not observed["last_complete"]["issues"] and not observed["last"]["issues"]
print("OBSERVATION", observed["status"], "START_FRESH_CHECK", observed["start_fresh_check"])
print("CHECKPOINT_FAILURES", counts)
PY
fi
# Only a successful observation can open a fresh strict window.
[[ $observe_rc == 0 ]]
(cd "$pin/observe" && sha256sum --strict -c observe.sha256)
/usr/bin/python3 -I -B - "$pin/observe/result.json" <<'PY'
import json, sys
from pathlib import Path
observation = json.loads(Path(sys.argv[1]).read_bytes())
assert observation["status"] == "OBSERVED" and observation["start_fresh_check"] is True
members = observation["last"]["members"]
assert members["alive"] > 0 and members["dead"] == members["unmeasured"] == 0
assert observation["last"]["kind"] == "complete" and not observation["last"]["issues"]
assert observation["profile_activity"]["current_s"] >= 1200
assert len(observation["swap_attempts"]) == observation["roster_resets"]
assert all(entry["paired"] for entry in observation["swap_attempts"])
assert observation["last"]["state"] == "HEALTHY" and observation["last"]["rotation"]["assembly_state"] == "idle"
PY
test ! -e "$pin/ready"
base=2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
new=9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b
[[ $(stat -c %s "$pin/input/baseline.tar.gz") = 2231692 ]]
[[ $(stat -c %s "$pin/input/candidate.tar.gz") = 2231833 ]]
printf '%s  %s\n' "$base" "$pin/input/baseline.tar.gz" "$new" "$pin/input/candidate.tar.gz" | sha256sum --strict -c -
mkdir -m 700 "$pin/ready"
start=$SECONDS
rc=0
date -u +%FT%TZ >"$pin/ready/start"
gap_s=$(( $(date -u -d "$(cat "$pin/ready/start")" +%s) - $(date -u -d "$(cat "$pin/observe/end")" +%s) ))
test "$gap_s" -ge 0
printf 'TRANSITION seconds=%s\n' "$gap_s" | tee "$pin/transition.log"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    XDG_DATA_HOME="${XDG_DATA_HOME:-}" XDG_DATA_DIRS="${XDG_DATA_DIRS:-}" TMPDIR="$pin/ready" \
    timeout -k 15s 35m /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --root / --archive "$pin/input/candidate.tar.gz" --sha256 "$new" \
    --baseline-archive "$pin/input/baseline.tar.gz" --baseline-sha256 "$base" \
    --systemd --systemd-recheck --unit-directives --desktop-entrypoints \
    --session-desktop-entrypoint --require-measured-health --require-stable-health \
    --strict-window --mobile-status --wait-for-idle-window --wait-for-fresh-members --follow-member-failure >"$pin/ready/result.json" 2>"$pin/ready/read.log" || rc=$?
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
if data.get("member_followup") is not None:
    follow = data["member_followup"]
    assert rc == "3" and gate["state"] == "BLOCKED" and not health["stable"]
    assert data["snapshot"]["members"]["dead"] > 0
    assert data["snapshot"]["rotation"]["watchdog_phase"] == "checks"
    assert follow["status"] in ("OBSERVED", "BLOCKED")
    if follow["status"] == "OBSERVED":
        assert follow["measurement"] in ("same", "new")
        assert 2 <= follow["reads"] <= 13 and 0 <= follow["elapsed_s"] <= 120
        assert follow["completion"]["kind"] == "complete"
        assert follow["checkpoint_failures"].keys() <= {"alive", "dead", "unmeasured", "removed"}
        assert sum(follow["checkpoint_failures"].values()) >= data["snapshot"]["members"]["dead"]
    print("MEMBER_FOLLOWUP", follow["status"], follow.get("checkpoint_failures"))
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
    assert health["observed_s"] <= 1800 and health["longest_idle_s"] >= 300
    assert health["completed"] >= 2 and data["snapshot"]["state"] == "HEALTHY"
    assert data["snapshot"]["ready"] and data["snapshot"]["members"]["alive"] > 0
    assert data["snapshot"]["members"]["dead"] == data["snapshot"]["members"]["unmeasured"] == 0
    assert data["snapshot"]["rotation"]["assembly_state"] == "idle"
    assert data["systemd"]["confirmed"] == data["systemd_recheck"]["second"]["confirmed"] == 5
    assert data["session_desktop_entrypoint"]["state"] == "MATCH"
    assert all(value == "MATCH" for value in data["desktop_entrypoints"].values())
    assert data["installed"]["state"] == "BASELINE"
    assert data["installed"]["expected"] == data["installed"]["matched_baseline"] == 636
    assert data["installed"]["code_only"] is True
    assert data["installed"]["changed"] == 1 and data["installed"]["matched_candidate"] == 635
    assert all(data["installed"][k] == 0 for k in ("missing", "extra", "drift"))
    assert data["registered_units"]["expected"] == data["registered_units"]["matched"] == 10
    assert data["systemd"]["checked"] == data["systemd_recheck"]["second"]["checked"] == 5
    assert data["release_bundle"]["source"] == "VALID"
    assert data["release_bundle"]["target"] == "MATCH" and data["release_bundle"]["version"] == "1.0.9"
print("WINDOW_CHECK=" + gate["state"], "RELOAD_ONLY=" + str(gate["reload_pending_only"]))
PY
fi
~~~

Укажите время перехода между проверками. Сравните число фактических участников в конце наблюдения и строгой проверки. При расхождении отметьте смену состава и HOST_READY=BLOCKED. При отсутствии полного измеренного состава сохраните блокировку. Отдельно укажите число повторных отказов того же участника, время восстановления, сбросы и фактическую длину непрерывного окна. Сверьте события DNS, переходы состояния и попытки замены по журналу, если он доступен. Для допуска обязательны 636/636 файлов R2, 635 совпадений с R3, одна замена status.py, 10/10 юнитов, два стабильных чтения systemd 5/5, совпадение комплекта и ярлыков. В случае RC=3 перечислите blocked_by и состояние reload_pending_only. При RC=2, тайм-ауте или ошибке входов укажите первый сбой. Не повторяйте ожидание.

## D. Отчёт и передача результата

Опубликуйте `docs/reports/p1-mobile-r3-episode-window-2026-12-29-081d2df8.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, CONTRACTS, ROSTER_EPISODES, PRIOR_XML, DELTA_R2, LIVE_COUNTS, HISTORY, OBSERVATION, READINESS, HOST_READY и OVERALL укажите исход и первую причину отказа. Укажите SHA-256 предыдущего XML, если доступен, нового XML, history.json и history.log. Для HISTORY приведите время восстановления после 11:00:19 UTC, события подготовки, сборок и смен состояния, относительное время и исход. Для OBSERVATION укажите все границы completion_gaps, длительность покоя после последнего разрыва, группы member_episodes с исходами и решениями ротации. При отказе участника в строгой проверке укажите его состояние и результат member_followup при наличии. Не сопоставляйте идентичность между разными проходами. При блокировке наблюдения укажите READINESS=NOT_RUN, HOST_READY=BLOCKED. Для наблюдения сохраните обезличенные записи обменов, число живых, мёртвых и неизмеренных участников, количество запасных, длительности, повторы, промежуточные записи, сбросы и период покоя. Для преддопуска укажите все поля health_window, window_check, systemd_recheck и результат сравнения установленного дерева. Укажите APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Даже при HOST_READY=PASS завершите задание после отчёта. Для установки R3 понадобятся отдельное согласование владельца, новая проверка непосредственно перед применением, проверенная копия и возможность возврата к R2. Не публикуйте приватные пути, снимки, сырые журналы, XML, настройки и идентификаторы.
