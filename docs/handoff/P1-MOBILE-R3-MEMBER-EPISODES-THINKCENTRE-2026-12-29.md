# ThinkCentre · P1 · Повторные отказы участника перед R3

**Flash · задание `p1-mobile-r3-member-episodes-2026-12-29-df2d0f22` · 29 декабря 2026 года.**

[Отчёт afe72dd9](https://github.com/1521572-lang/xgw/blob/354213b2f8c4914aeca9a58a12631323991fc970/docs/reports/p1-mobile-r3-completion-gap-2026-12-29-afe72dd9.md) подтвердил исправление разрыва и 442/442 контрактов. При наблюдении 10:22:15–10:47:17 UTC один участник трижды стал недоступен и восстановился без замены. Интервалы по чтениям 120, 180 и 70 с. В этом окне не было сборок и смен профилей. В отдельной строгой проверке после 298,178 с измерений снова DEGRADED 2/1/0. Через 20 с следующее полное измерение подтвердило отказ с возрастом 25,5 с, решением no_plan, 41 подходящим запасным на 30 путях. Проверьте динамику отказов и решения о замене. Совпадение отказов с событиями журнала не доказывает причинную связь.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Контракты в приватном временном дереве с отдельным XGW_ROOT. На рабочем шлюзе только чтение установленных файлов, ярлыков, снимка, свойств systemd и ограниченной истории xgw.service через штатные помощники. Без sudo, запросов панели, дополнительных проб, чтения БД, конфигов, подписок и резервных копий. Без перезапусков, установки, отката, сборки, CI и выпуска. Разрешение на R2 использовано. Результат проверки R3 передайте владельцу для отдельного решения. В поставке R3 относительно R2 меняется только watch/status.py. В установленном R2 фактические 3/58 при 5/243 в nodes. Считайте участников и запасных по спискам members и spares.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `df2d0f22a50cc564a2edce350458ba51b3e897af` |
| Родитель и основа | `afe72dd976323b3af7afce1d8150b27ab8b27701` |
| Ref | `refs/heads/codex/mobile-r3-member-episodes-20261229` |
| SHA-256 бандла | `962de5ffc2ee9120fb3050abdcbb67d7efe8efa11e58c097f5cc0ceb33b35833` |
| candidate.tar | `f2e7654a88e30a986aeca2d5115cebca0de3e42b4e26a51ad26c168bcc78df67` |
| parent.tar | `6fca615356bd2d1685a1285f9414f172598e24251856d4178315d69ee56655b3` |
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
code=df2d0f22a50cc564a2edce350458ba51b3e897af
parent=afe72dd976323b3af7afce1d8150b27ab8b27701
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/mobile-r3-member-episodes-20261229
card=docs/handoff/P1-MOBILE-R3-MEMBER-EPISODES-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-r3-member-episodes.bundle
pin=$(mktemp -d /var/tmp/xgw-r3-member-episodes.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-mobile-r3-member-episodes-2026-12-29-df2d0f22' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-mobile-r3-member-episodes-2026-12-29-df2d0f22.{md,json})"
test "$(git rev-parse "$task^")" = 354213b2f8c4914aeca9a58a12631323991fc970
test "$(git rev-parse "$task^^")" = 8afc1af1c4db33bed5c5332a9d8b0919b161f063
test "$(git rev-parse "$task^^^")" = 632211f1c7457f26528e9bba2529acbdc70e9721
test "$(git rev-parse "$task^^^^")" = 31903b64f6581f2f5cca42ae04f4c03883a80b50
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "632211f1c7457f26528e9bba2529acbdc70e9721:docs/handoff/P1-MOBILE-R3-COMPLETION-GAP-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '7169d6db61a1404eaa49eb21cabda240a5dea5bbc10b6033ad670474ec06f63a  -'
git show "632211f1c7457f26528e9bba2529acbdc70e9721:docs/handoff/artifacts/xgw-p1-mobile-r3-completion-gap.bundle" | sha256sum | grep -Fx '5a3d55742797aafacde2b84c880d61291f5d8749d79f47bf6db151ad5b71f916  -'
git show "354213b2f8c4914aeca9a58a12631323991fc970:docs/reports/p1-mobile-r3-completion-gap-2026-12-29-afe72dd9.md" | sha256sum | grep -Fx 'bc20f5ed45386b48d77add4646a8e778d96bafbf2524ea8c5a4b6f0374fbc314  -'
git show "354213b2f8c4914aeca9a58a12631323991fc970:docs/reports/p1-mobile-r3-completion-gap-2026-12-29-afe72dd9.json" | sha256sum | grep -Fx '9c78135e2647ba7c42cc73fc15790263b8bbe094c1b16a7364518aa63b5f5d68  -'
git show "31903b64f6581f2f5cca42ae04f4c03883a80b50:docs/reports/p1-mobile-r3-roster-window-fix-2026-12-29-473af9a0.json" | sha256sum | grep -Fx '4a32e5a855a70cf9b97b985e5485ee568ca61c83e624d4875560ccae19985029  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t91')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t31')"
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
962de5ffc2ee9120fb3050abdcbb67d7efe8efa11e58c097f5cc0ceb33b35833  code.bundle
f2e7654a88e30a986aeca2d5115cebca0de3e42b4e26a51ad26c168bcc78df67  candidate.tar
6fca615356bd2d1685a1285f9414f172598e24251856d4178315d69ee56655b3  parent.tar
a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R3_ARCHIVE. При наличии сохранённого JUnit проверки afe72dd9 задайте PRIOR_XML. При отсутствии укажите NOT_AVAILABLE. Используйте готовый TEST_PY. Оба архива должны совпасть с принятыми хешами. При недоступности архива выполняйте только контракты и отмечайте зависимые стадии BLOCKED.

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
    copy_input "$PRIOR_XML" prior.xml bdf8997f1911ffab33f71b84225d86beb6f7f13e60e61cbf5ad6d8cbd746b95f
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
assert len(cases) == 448 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 159, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 37,
    "test_release_window_archives": 33, "test_release_backup_window": 18,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 21 and all("test_release_window_archives" in name for name in mobile)
added = {name for name in cases if "::test_member_episodes_" in name}
assert len(added) == 6 and all("test_release_health_watch" in name for name in added)
assert sum("::test_completion_gap_" in name for name in cases) == 6
assert sum("::test_roster_quiet_" in name for name in cases) == 5
assert sum("::test_failure_timeline_" in name for name in cases) == 3
assert sum(name.endswith("::test_member_history_reads_one_past_window") for name in cases) == 1
print("MEMBER_EPISODES=PASS", sorted(added))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 442 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - added
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=442/442")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~


Для C нужны 448/448 без пропусков. Проверьте шесть новых случаев, включая повторение отказа, промежуточные записи, замену, неизвестное состояние, одновременные отказы, разрыв и наличие временной шкалы в журнале режима ожидания. При расхождении остановитесь до наблюдения.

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

## C. История и диагностика повторных отказов

Прочитайте историю 10:22:15–11:01:18 UTC, конец исключён. Сопоставьте временные отметки журнала с прежними тремя эпизодами на 280–400, 540–720 и 800–870 с, границей строгой проверки на 1502 с и её окончанием на 2166 с. Проверьте восстановление после последнего отказа. Учитывайте округление и различие между отметками журнала и моментом чтения снимка. Предыдущий режим ожидания запрашивал только счётчики журнала, поэтому отсутствие временной шкалы в прежнем отчёте не доказывает отсутствия переходов. При недоступной истории укажите причину и проведите только новое наблюдение.

Выполните одно 20-минутное пассивное наблюдение. Учитывайте только полные измерения для длительности отказов. Группы member_episodes относятся к отдельным участникам только внутри этого прохода. Сопоставьте решения ротации с возрастом отказа, числом запасных и путей. Интервал между первым измерением отказа и первым подтверждённым восстановлением отличается от точной длительности сбоя. Не связывайте идентичность участника между разными проходами. Если отказов не было, укажите отсутствие наблюдавшихся эпизодов. Смена состава, неизвестное состояние и разрыв не подтверждают восстановление.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-r3-member-episodes.* ]]
cd "$pin/candidate"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/DELTA-R2-R3.log"
[[ $contract_rc == 0 ]]
history_start=$(date -u -d '2026-12-29 10:22:15' +%s)
history_end=$(date -u -d '2026-12-29 11:01:18' +%s)
test "$((history_end - history_start))" -eq 2343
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
    assert counts["window"]["duration_s"] == 2343
    print("HISTORY", counts["records"], counts["events"])
    print("TIMELINE", counts["timeline"])
    print("FAILURES", counts["failure_timeline"])
else:
    print("HISTORY", history["status"], history.get("reason"))
PY
mkdir -m 700 "$pin/trace"
trace_rc=0
date -u +%FT%TZ >"$pin/trace/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 15s 22m /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --profile-trace --rotation-journal >"$pin/trace/result.json" 2>"$pin/trace/read.log" || trace_rc=$?
date -u +%FT%TZ >"$pin/trace/end"
printf 'TRACE RC=%s\n' "$trace_rc" | tee "$pin/trace/rc.log"
(cd "$pin/trace" && sha256sum result.json read.log rc.log start end >evidence.sha256)
sha256sum "$pin/trace/result.json" "$pin/trace/evidence.sha256"
[[ $trace_rc == 0 || $trace_rc == 3 ]]
/usr/bin/python3 -I -B - "$pin/trace/result.json" "$trace_rc" <<'PY'
import json, sys
from pathlib import Path
result = json.loads(Path(sys.argv[1]).read_bytes())
assert (result["status"] == "OBSERVED") == (sys.argv[2] == "0")
assert result["start_fresh_check"] is False
assert result["profile_trace_limit_s"] == 1200
samples = result["samples"]
assert len(samples) == sum(result[k] for k in ("completed", "checkpoints", "repeated"))
groups = result["member_episodes"]
if result["status"] == "OBSERVED":
    assert len(groups) == result["profile_activity"]["unavailable_distinct"]
    episodes = [e for group in groups for e in group]
    assert sum(e["dead_reads"] for e in episodes) == sum(
        row["members"]["dead"] for row in samples if row["kind"] == "complete")
    assert sum(e["outcome"] == "recovered" for e in episodes) == result["events"].get("dead_to_alive", 0)
    for episode in episodes:
        assert episode["first_dead_s"] <= episode["last_dead_s"]
        assert sum(episode["decisions"].values()) == episode["dead_reads"]
        if episode["outcome"] == "recovered":
            assert episode["duration_s"] == round(episode["end_s"] - episode["first_dead_s"], 2)
        else:
            assert episode["duration_s"] is None
    print("MEMBER_EPISODES", groups)
    if result["journal"]["status"] == "OBSERVED":
        print("TRANSITIONS", result["journal"]["counts"]["failure_timeline"])
else:
    assert not groups
print("TRACE", result["status"], result["reason"])
PY
~~~

## D. Отчёт и передача результата

Опубликуйте `docs/reports/p1-mobile-r3-member-episodes-2026-12-29-df2d0f22.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, CONTRACTS, MEMBER_EPISODES, PRIOR_XML, DELTA_R2, LIVE_COUNTS, HISTORY, TRACE и OVERALL укажите исход и первую причину отказа. Сохраните полные SHA-256 XML, журналов контрактов, входов, дельты, live-counts.json, history.json, history.log, trace/result.json и trace/evidence.sha256. Укажите границы истории и наблюдения, полноту журнала, изменения состава, профилей и сборок, промежуточные отказы, время восстановления и обезличенные группы member_episodes. При недоступных данных укажите ограничение. Отметьте, выполнялись ли замены или только восстановление прежнего участника. Успех означает полноту диагностики.

Укажите READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Преддопуск не повторяйте. Для установки R3 понадобятся отдельное согласование владельца, новая проверка непосредственно перед применением, проверенная копия и возможность возврата к R2. Не публикуйте приватные пути, снимки, сырые журналы, XML, настройки и идентификаторы.
