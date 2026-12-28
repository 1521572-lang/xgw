# ThinkCentre · P1 · Состав пула при смене участника и первом измерении

**Flash · задание `p1-mobile-roster-replay-2026-12-28-d10394d7` · 28 декабря 2026 года.**

[Отчёт d66ab4f5](https://github.com/1521572-lang/xgw/blob/d66ab4f5ac9d7789b2a3d32ef87d8443ca4390e9/docs/reports/p1-mobile-roster-trace-2026-12-28-1eef06d9.md) зафиксировал один отказ из 372 проверок. В тесте test_roster_trace_ignores_checks_rewrites_and_order промежуточный снимок получил health_observed=510, а затем повтор получил 500. Наблюдатель остановил серию по XGW_HEALTH_TIME_REGRESSED. В новом кандидате оба промежуточных снимка сохраняют отметку последнего complete. Проверьте два complete, один checkpoint, один repeat и отсутствие ложной смены состава. Новая проверка выполняется по исправленному коммиту. В прошлой попытке обе части C пропущены.

[Преддопуск](https://github.com/1521572-lang/xgw/blob/1482222fdb7e8f9d8f278783775884e82c90fc9e/docs/reports/p1-mobile-r2-continuous-2026-12-28-188de37b.md) остановился в наблюдении через 670,02 с с XGW_MEMBERS_CHANGED. Последний завершённый снимок HEALTHY 4/0/1 содержал один неизмеренный узел. [Установка](https://github.com/1521572-lang/xgw/blob/4d00baffc5e94696930fe5e2e09e3b487f567aeb/docs/reports/p1-mobile-apply-r12-2026-12-28-188de37b.md) не началась. Проверьте два отдельных интервала. В первом восстановите события журнала за прошедшее наблюдение. Во втором сопоставьте соседние завершённые снимки и события нового наблюдения. Определите, у кого не было измерения при смене состава и что показал следующий завершённый снимок. Результат нового наблюдения относится только к его собственному интервалу.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/d10394d78ca37abf018820b0c554399057fa9229) | `d10394d78ca37abf018820b0c554399057fa9229` |
| Родитель и основа бандла | `1eef06d996e81bc9bca5e29d824e6cdf1c6f3945` |
| Ref | `refs/heads/codex/mobile-roster-replay-20261228` |
| SHA-256 бандла | `cacf574eeb2e50f16b4be9228ebda379c9e7a55df2008786ebffcf09aba02eb2` |
| candidate.tar | `6fb5518e1c5211202509b29391f269008fdcd3ed0fc7ee1c7b3e80c020c78a81` |
| parent.tar | `6732a09a2e11210458c46e6341d278280e862ae2f2715f31323f60fda7b5e8b5` |
| Отчёт диагностики и ТЗ | `d66ab4f5ac9d7789b2a3d32ef87d8443ca4390e9` / `a29bf105cbdc93d232a1e8e13069614ff8bcc682` |
| SHA-256 исходного JUnit 371/372 | `4426471571f742ee969ab47c51452b008d458f50370fe00a4883547373a502d4` |
| Отчёт установки и ТЗ | `4d00baffc5e94696930fe5e2e09e3b487f567aeb` / `8bcfd96094c651d45c96c070184ab0d9d4c19ffd` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Отчёт преддопуска и ТЗ | `1482222fdb7e8f9d8f278783775884e82c90fc9e` / `e3aafffe976e4703a7043b603db140c766449fd4` |
| Контрольный JUnit | `ed4acea7b07923b1518943cdc0fd19e8b1e606f895fe240e081459f011870631` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Разрешены чтение Git, локальные тесты с подменами, один ограниченный запрос истории за прошедший интервал и одно пассивное наблюдение за состоянием xgw.service через штатный помощник с ограниченным чтением его журнала. Без чтения конфигураций, БД, подписок, внешних проб, изменений шлюза, преддопуска, установки, отката, управления службами, сборки архива, выпуска, CI и слияния. Идентификаторы, тексты сообщений, имена, адреса и пути не публикуйте. Разрешение на R2 сохраняется для отдельной успешной приёмки.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=d10394d78ca37abf018820b0c554399057fa9229
parent=1eef06d996e81bc9bca5e29d824e6cdf1c6f3945
base=1eef06d996e81bc9bca5e29d824e6cdf1c6f3945
ref=refs/heads/codex/mobile-roster-replay-20261228
failed=d66ab4f5ac9d7789b2a3d32ef87d8443ca4390e9
prev=4d00baffc5e94696930fe5e2e09e3b487f567aeb
prior=8bcfd96094c651d45c96c070184ab0d9d4c19ffd
pair=docs/reports/p1-mobile-apply-r12-2026-12-28-188de37b
card=docs/handoff/P1-MOBILE-ROSTER-REPLAY-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-roster-replay.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-roster-replay.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$failed"
test "$(git rev-parse "$failed^")" = 8ef1f671e87941ce92c46d33b697684e924978e0
test "$(git rev-parse "$failed^^")" = a29bf105cbdc93d232a1e8e13069614ff8bcc682
test "$(git rev-parse "$failed^^^")" = "$prev"
test "$(git rev-parse "$prev^")" = 1482222fdb7e8f9d8f278783775884e82c90fc9e
test "$(git rev-parse "$prev^^")" = a3d70da8db7c44d3ae9e5cee63515087db38b2e1
test "$(git rev-parse "$prev^^^")" = "$prior"
test "$(git rev-parse "$prior^")" = e3aafffe976e4703a7043b603db140c766449fd4
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$task" -- "$bundle")" = "$task"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "a29bf105cbdc93d232a1e8e13069614ff8bcc682:docs/handoff/P1-MOBILE-ROSTER-TRACE-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '697fa4eb82929f7dbb7f480589320df8e2f060aa85c785f4a688f559d0f9de5a  -'
git show "a29bf105cbdc93d232a1e8e13069614ff8bcc682:docs/handoff/artifacts/xgw-p1-mobile-roster-trace.bundle" | sha256sum | grep -Fx '4a529d9fe0e9a2abeaf5a1bc55771fbc97679a2e49d17754442d1b045da45c56  -'
git show "$failed:docs/reports/p1-mobile-roster-trace-2026-12-28-1eef06d9.md" | sha256sum | grep -Fx '08bdaf88b98bbae2389680d2a6f2d39868657b76b9c6f8ef30bf7d323a20e592  -'
git show "$failed:docs/reports/p1-mobile-roster-trace-2026-12-28-1eef06d9.json" >"$pin/replay.json"
for suffix in md json; do
    test "$(git log -1 --format=%H "$failed" -- docs/reports/p1-mobile-roster-trace-2026-12-28-1eef06d9.$suffix)" = "$failed"
done
git show "$prior:docs/handoff/P1-MOBILE-APPLY-R12-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '7940549e1844f9046337845e023be14b41e5e5c1cfdd2730a3b0a8e5e86e3894  -'
git show "$prior^:docs/handoff/P1-MOBILE-R2-CONTINUOUS-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx 'cec165aa8740ae668661abb10ac5c982253bba5dcbbff8efa268e2eb55d8a28b  -'
git show "0ece08466b06e51a03a0023a275d29c17727918f:docs/handoff/artifacts/xgw-p1-mobile-member-history.bundle" | sha256sum | grep -Fx '18d3b7975742f9181aa66f0806da73c1e6841f7ec7a82ba236e0b8b370cbfea4  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '6bff3302db856c41fe61a428009ed45d5d9a3571076710fcd781355d13d6f726  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
cacf574eeb2e50f16b4be9228ebda379c9e7a55df2008786ebffcf09aba02eb2  code.bundle
2f7c3a7b1c71892c7bdda6f28cdc5239e2ed78042e86712b7c2070b85afc0c56  replay.json
f974506307d10e1d401a02020ccad9c4828000c81703bb20e9f47568a2d7c6f1  previous.json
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
    test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-r2-continuous-2026-12-28-188de37b.$suffix)" = 1482222fdb7e8f9d8f278783775884e82c90fc9e
done
git show "$prev:docs/reports/p1-mobile-r2-continuous-2026-12-28-188de37b.md" | sha256sum | grep -Fx 'aa2fa1d188866a6c7a1c0795cc5a10a9f724267dad29b19f02a07e75480e5e44  -'
git show "$prev:docs/reports/p1-mobile-r2-continuous-2026-12-28-188de37b.json" >"$pin/health.json"
printf '%s  %s\n' 483d3cfda493ff41da5b7c175cd14c5d52150851f264facebbae0b2641cb27d0 "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '6732a09a2e11210458c46e6341d278280e862ae2f2715f31323f60fda7b5e8b5  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(wc -l <"$pin/files")" -eq 1
git diff --exit-code "$base" "$code" -- docs/helpers
grep -Fx tests/test_release_health_watch.py "$pin/files"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
6fb5518e1c5211202509b29391f269008fdcd3ed0fc7ee1c7b3e80c020c78a81  candidate.tar
49a715f1eb41bae8046ff1e78644bfdb8e7f465e3bead43e5330fe7f6cbd2bd0  files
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
failed = json.loads(read("replay.json"))
assert failed["job_id"] == "p1-mobile-roster-trace-2026-12-28-1eef06d9" and failed["task_sha"] == "a29bf105cbdc93d232a1e8e13069614ff8bcc682"
assert failed["task_sha256"] == failed["card_sha256"] == "697fa4eb82929f7dbb7f480589320df8e2f060aa85c785f4a688f559d0f9de5a"
assert failed["candidate"] == parent == base and failed["parent"] == failed["bundle_base"] == "188de37b866c4835dc6ad536f616997a04e618aa"
assert failed["bundle_sha256"] == "4a529d9fe0e9a2abeaf5a1bc55771fbc97679a2e49d17754442d1b045da45c56" and failed["bundle_ref"] == "refs/heads/codex/mobile-roster-trace-20261228"
assert failed["candidate_tar_sha256"] == "6732a09a2e11210458c46e6341d278280e862ae2f2715f31323f60fda7b5e8b5" and failed["parent_tar_sha256"] == "5283479a6d6f510cb4f6959c4c455b2e0112c33c6b612817487a8d2e6f43db09"
assert failed["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and failed["names_sha256"] == digest("names")
assert failed["files_sha256"] == "a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117" and failed["tree_sha256"] == "b860ce09e0c51e3d61915f6b0595f34d5fc06f8a8296e821545fcb5dbf04ecaa"
assert failed["prior_report_sha"] == "4d00baffc5e94696930fe5e2e09e3b487f567aeb" and failed["prior_report_json_sha256"] == digest("previous.json")
assert failed["prior_task_sha"] == "8bcfd96094c651d45c96c070184ab0d9d4c19ffd" and failed["prior_report_md_sha256"] == "6bff3302db856c41fe61a428009ed45d5d9a3571076710fcd781355d13d6f726"
assert failed["health_report_sha"] == "1482222fdb7e8f9d8f278783775884e82c90fc9e" and failed["health_report_json_sha256"] == digest("health.json")
assert failed["outcomes"]["OVERALL"] == failed["outcomes"]["CONTRACTS"] == "FAIL"
assert failed["outcomes"]["HOST_READY"] == "BLOCKED" and not failed["install_possible"]
assert all(failed["outcomes"][k] == "SKIPPED" for k in ("HISTORY", "TRACE", "TRACE_JOURNAL", "READINESS", "APPLY"))
assert failed["contracts"]["tests"] == 372 and failed["contracts"]["passed"] == 371
assert failed["contracts"]["failed"] == 1 and failed["contracts"]["skipped"] == 0
assert failed["contracts"]["failed_cases"] == ["test_roster_trace_ignores_checks_rewrites_and_order"]
assert failed["artifacts"]["contracts_xml"] == "4426471571f742ee969ab47c51452b008d458f50370fe00a4883547373a502d4"
old = json.loads(read("previous.json"))
health = json.loads(read("health.json"))
assert old["job_id"] == "p1-mobile-apply-r12-2026-12-28-188de37b" and health["job_id"] == "p1-mobile-r2-continuous-2026-12-28-188de37b"
assert old["task_sha"] == "8bcfd96094c651d45c96c070184ab0d9d4c19ffd" and old["card_sha256"] == old["task_sha256"] == "7940549e1844f9046337845e023be14b41e5e5c1cfdd2730a3b0a8e5e86e3894"
assert health["task_sha"] == old["prior_task_sha"] == "e3aafffe976e4703a7043b603db140c766449fd4"
assert health["card_sha256"] == health["task_sha256"] == "cec165aa8740ae668661abb10ac5c982253bba5dcbbff8efa268e2eb55d8a28b"
assert old["prior_report_sha"] == "1482222fdb7e8f9d8f278783775884e82c90fc9e" and old["prior_report_json_sha256"] == digest("health.json")
assert old["prior_report_md_sha256"] == "aa2fa1d188866a6c7a1c0795cc5a10a9f724267dad29b19f02a07e75480e5e44"
assert health["prior_report_sha"] == "43533f4a6eb9bc3fa60f4ef2251bed1cf4b3ae62" and health["prior_task_sha"] == "0ece08466b06e51a03a0023a275d29c17727918f"
for report in (old, health):
    assert report["candidate"] == failed["parent"] and report["parent"] == report["bundle_base"] == "75272266c322da657b2b4d0071f8a2691d01f4b0"
    assert report["bundle_ref"] == "refs/heads/codex/mobile-member-history-20261228" and report["bundle_sha256"] == "18d3b7975742f9181aa66f0806da73c1e6841f7ec7a82ba236e0b8b370cbfea4"
    assert report["candidate_tar_sha256"] == "6732a09a2e11210458c46e6341d278280e862ae2f2715f31323f60fda7b5e8b5" and report["parent_tar_sha256"] == "d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b"
    assert report["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
    assert report["status"] == report["outcomes"]["HOST_READY"] == "BLOCKED"
    assert report["outcomes"]["APPLY"] == "SKIPPED" and report["install_possible"] is False
assert old["confirmed_version"] == "b5cbbdeb" and old["confirmed_bundle_sha256"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert not any(old[key] for key in ("apply_started", "update_started", "rollback_required"))
assert all(old["outcomes"][k] == "SKIPPED" for k in ("UPDATE", "ROLLBACK", "CONSOLE", "FINAL_HOST_READY"))
assert health["outcomes"]["CONTRACTS"] == health["outcomes"]["PRIOR_XML"] == "PASS"
assert health["contracts"]["passed"] == 364 and health["artifacts"]["contracts_xml"] == "ed4acea7b07923b1518943cdc0fd19e8b1e606f895fe240e081459f011870631"
assert health["artifacts"]["observation_result"] == "d5da193caebf10d3204b84c6ef8035cd6ceb38db9195dc7e87107d8da1419633"
assert health["transition_s"] is None and health["artifacts"]["transition_log"] is None
assert health["readiness"]["executed"] is False and health["outcomes"]["READINESS"] == "SKIPPED"
obs = health["observation"]
assert obs["rc"] == 3 and obs["reason"] == "XGW_MEMBERS_CHANGED" and not obs["start_fresh_check"]
assert obs["events"]["roster_changes"] == 1 and obs["elapsed_s"] == 670.02
assert obs["profile_activity"]["longest_s"] == 190.021 and obs["profile_activity"]["builds"] == 6
assert obs["last"]["members"] == dict(alive=4, dead=0, unmeasured=1)
assert obs["last"]["issues"] == ["XGW_MEMBERS_UNMEASURED"]
assert obs["started_utc"] == "2026-12-28T18:52:31Z" and obs["ended_utc"] == "2026-12-28T19:03:43Z"
tree = json.loads(read("tree.json"))
assert health["tree_sha256"] == "00f5228a673596184e209ab6e1a3829a75761d0a2062839921bfd03b5970e69f"
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=78)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-roster-replay-2026-12-28-d10394d7", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="6732a09a2e11210458c46e6341d278280e862ae2f2715f31323f60fda7b5e8b5", prior_report_sha="d66ab4f5ac9d7789b2a3d32ef87d8443ca4390e9", prior_task_sha="a29bf105cbdc93d232a1e8e13069614ff8bcc682",
    prior_report_md_sha256="08bdaf88b98bbae2389680d2a6f2d39868657b76b9c6f8ef30bf7d323a20e592", prior_report_json_sha256=digest("replay.json"),
    apply_report_sha="4d00baffc5e94696930fe5e2e09e3b487f567aeb", apply_task_sha="8bcfd96094c651d45c96c070184ab0d9d4c19ffd",
    apply_report_md_sha256="6bff3302db856c41fe61a428009ed45d5d9a3571076710fcd781355d13d6f726", apply_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="1482222fdb7e8f9d8f278783775884e82c90fc9e", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. Относительно родителя изменён только тест в tests/test_release_health_watch.py. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к наблюдению.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта 1482222f, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. Если сохранён JUnit отчёта d66ab4f5, задайте FAILED_XML с его абсолютным путём. В противном случае укажите FAILED_XML=NOT_AVAILABLE и сравните восемь случаев с replay.json. Не подменяйте один из этих входов другим. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

~~~bash
set -euo pipefail
umask 077
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/names" "$pin/previous.json" "$pin/health.json" "$pin/replay.json" "$pin/input/"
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
    copy_input "$PRIOR_XML" prior.xml ed4acea7b07923b1518943cdc0fd19e8b1e606f895fe240e081459f011870631
fi
if [[ -n ${FAILED_XML:-} ]]; then
    copy_input "$FAILED_XML" failed.xml 4426471571f742ee969ab47c51452b008d458f50370fe00a4883547373a502d4
    test -f "$pin/input/failed.xml"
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
assert len(cases) == 372 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 115, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 34,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
replay = json.loads((pin / "input/replay.json").read_bytes())
prior_cases = {row["name"]: row["outcome"] for row in replay["contracts"]["new_cases"]}
current = {name.split("::")[-1]: row["outcome"] for name, row in cases.items()
           if "test_release_health_watch::test_roster_trace_" in name}
assert len(current) == len(prior_cases) == 8 and current.keys() == prior_cases.keys()
changed = [name for name, outcome in current.items() if outcome != prior_cases[name]]
assert changed == ["test_roster_trace_ignores_checks_rewrites_and_order"]
assert prior_cases[changed[0]] == "failed" and current[changed[0]] == "passed"
print("REPLAY=PASS", changed[0], "FAIL_TO_PASS", "OTHER=7/7")
failed = pin / "input/failed.xml"
if failed.is_file():
    before = read(failed, Path.cwd())
    assert before.keys() == cases.keys()
    differences = [name for name in cases if cases[name] != before[name]]
    assert len(differences) == 1 and differences[0].endswith("::" + changed[0])
    assert before[differences[0]]["outcome"] == "failure"
    print("FAILED_XML=PASS PREVIOUS=371/372 CURRENT=372/372")
else:
    print("FAILED_XML=NOT_AVAILABLE")
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 364 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() <= cases.keys()
    added = cases.keys() - old.keys()
    assert len(added) == 8
    assert all("test_release_health_watch::test_roster_trace_" in name for name in added)
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=364/364")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны REPLAY=PASS, 372/372, успешно сверенные входы и оба архива. Проверьте 115 случаев наблюдения и 34 случая журнала. При наличии прежнего JUnit 1482222f сверяйте все 364 прежних имени и исхода. В отчёте явно укажите результат для каждого из восьми случаев test_roster_trace_ и единственное изменение исхода относительно d66ab4f5. Сверьте 371 прежний успешный исход по FAILED_XML при его наличии. При отсутствии обоих XML укажите сравнение восьми случаев по отчёту и новых итогов по группам. При ошибке сохраните первое свидетельство и перейдите к D.

## C. Два независимых интервала

После B прочитайте журнал за 18:52:31–19:03:44 UTC 28 декабря 2026 года, включая секунду остановки наблюдения. При недоступной истории сохраните её исход и выполните вторую часть C после успешного B. В новом наблюдении читайте снимки раз в 10 секунд в течение 20 минут и сопоставьте их с журналом того же процесса. В каждом случае предусмотрен один запуск. Не продлевайте окно для получения смены состава.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-roster-replay.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
mkdir -m 700 "$pin/history"
start=$(date -u -d '2026-12-28T18:52:31Z' +%s)
end=$(date -u -d '2026-12-28T19:03:44Z' +%s)
test "$((end-start))" -eq 673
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
from pathlib import Path
from docs.helpers.rotation_journal import APPLY_SOURCES, EVENTS, RELATED_OUTCOMES

pin = Path(sys.argv[1])
raw = json.loads((pin / "history/result.json").read_bytes())
assert raw["status"] == "OBSERVED"
counts = raw["counts"]
assert counts["records"] == counts["timestamped_records"] > 0
assert counts["invalid_json"] == counts["window"]["records_without_timestamp"] == 0
assert counts["window"]["outside_records"] == 0 and counts["window"]["duration_s"] == 673
assert counts["assembly_intervals"]["clock_regressions"] == 0
assert 1 <= raw["reads"]["slices"] <= raw["reads"]["requests"] <= 31
gate = json.loads((pin / "input/health.json").read_bytes())["observation"]
assert gate["started_utc"] == "2026-12-28T18:52:31Z" and gate["ended_utc"] == "2026-12-28T19:03:43Z"
sources = {}
events = Counter()
last = -1
for row in counts["timeline"]:
    stamp = row["offset_us"]
    assert type(stamp) is int and last <= stamp < 673_000_000 and stamp >= 0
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
assert sources == counts["apply_sources"]
assert all(events[name] == count for name, count in counts["events"].items())
assert events["rating_rebalance_proposed"] == counts["related_changes"]["rating_rebalance_proposals"]
print("HISTORY=PASS", dict(events))
PY
sha256sum "$pin/history/result.json" "$pin/history-check.log"
~~~

Сопоставьте шесть сборок, пять изменений профиля одного запасного, пять завершённых снимков с changed_config и одну смену состава из 1482222f с журналом. Для последних 30 секунд отдельно перечислите предложения по рейтингу, отбрасывания, успешные применения через API, подтверждённые замены и остальные источники. Отметьте начало или конец сборки за пределами выборки. Учтите, что 673 с по UTC включают последнюю секунду, а 670,02 с измерены монотонными часами. Сравните с [предыдущим окном](https://github.com/1521572-lang/xgw/blob/43533f4a6eb9bc3fa60f4ef2251bed1cf4b3ae62/docs/reports/p1-mobile-member-history-2026-12-28-188de37b.md), где предложение по рейтингу предшествовало отброшенной сборке и применению профиля. Укажите совпадения и различия. Близость по времени сама по себе не доказывает причину.

### C2. Новое наблюдение за составом

Откройте отдельный блок Bash в том же окружении после B. При BLOCKED истории сохраните её RC и свидетельства и выполните эту часть. При нарушении целостности входов остановитесь.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-roster-replay.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
mkdir -m 700 "$pin/trace"
rc=0
date -u +%FT%TZ >"$pin/trace/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 10s 22m /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --profile-trace --rotation-journal >"$pin/trace/result.json" 2>"$pin/trace/read.log" || rc=$?
date -u +%FT%TZ >"$pin/trace/end"
printf 'TRACE RC=%s\n' "$rc" | tee "$pin/trace/rc.log"
(cd "$pin/trace" && sha256sum result.json read.log rc.log start end >trace.sha256)
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
test "$rc" -eq 0
/usr/bin/python3 -I -B - "$pin" <<'PY' | tee "$pin/trace-check.log"
import json, sys
from pathlib import Path
pin = Path(sys.argv[1])
raw = json.loads((pin / "trace/result.json").read_bytes())
assert raw["status"] == "OBSERVED" and raw["start_fresh_check"] is False
assert raw["profile_trace_limit_s"] == 1200
assert raw["completed"] + raw["checkpoints"] + raw["repeated"] == len(raw["samples"]) == 121
assert raw["profile_activity"]["samples"] == 121 and raw["completed"] > 0
assert not raw["events"].get("completion_gaps")
changes = raw["roster_transitions"]
assert len(changes) == raw["events"].get("roster_changes", 0)
assert sum(c["removed"].get("dead", 0) for c in changes) == raw["events"].get("removed_while_dead", 0)
last = None
for change in changes:
    start, end = change["from_us"], change["to_us"]
    assert type(start) is type(end) is int and start <= end
    assert last is None or last <= start
    last = end
    sizes = {}
    for key in ("added", "removed", "retained", "next_complete"):
        counts = change[key]
        if key == "next_complete" and counts is None:
            continue
        allowed = {"alive", "dead", "unmeasured", "unknown"}
        if key == "next_complete":
            allowed.add("absent")
        assert counts.keys() <= allowed
        assert all(type(n) is int and n > 0 for n in counts.values())
        sizes[key] = sum(counts.values())
    assert sizes["added"] + sizes["removed"] > 0
    assert 0 <= change["added_from_spares"] <= sizes["added"]
    assert 0 <= change["removed_to_spares"] <= sizes["removed"]
    if "next_complete" in sizes:
        assert sizes["next_complete"] == sizes["added"] > 0
journal = raw["journal"]
if journal["status"] == "OBSERVED":
    counts = journal["counts"]
    assert counts["records"] == counts["timestamped_records"] > 0
    assert counts["invalid_json"] == counts["window"]["records_without_timestamp"] == 0
    offsets = [row["offset_us"] for row in counts["timeline"]]
    assert offsets == sorted(offsets) and all(t >= 0 for t in offsets)
    for change in changes:
        matching = [row for row in counts["timeline"]
                    if change["from_us"] < row["offset_us"] <= change["to_us"]]
        print("INTERVAL", change["from_us"], change["to_us"], len(matching))
print("TRACE=PASS", "ROSTER_CHANGES", len(changes), "JOURNAL", journal["status"])
PY
sha256sum "$pin/trace/result.json" "$pin/trace-check.log"
~~~

Сравнивайте только соседние свежие complete. Повторы и checkpoints не считаются отдельными измерениями. from_us и to_us отсчитываются от начала чтения по времени записи снимка. Первое значение может быть отрицательным. Для каждого изменения приведите added, removed, retained, added_from_spares, removed_to_spares и next_complete. Последнее поле показывает состояние новых участников на следующем завершённом снимке. null означает отсутствие следующего измерения или отсутствие новых участников. Значение absent означает, что узел уже вышел из состава. Пропущенный или некорректный alive учитывается как unknown, явный null как unmeasured.

Покажите события по относительному времени в интервале (from_us, to_us] и совпадения на его границах отдельно. При неполном покрытии, равных метках времени, отсутствии журнала или его смене укажите ограничение. Отдельно отметьте, если не было смены состава, и не переносите выводы с нового наблюдения на R12. Сохраните локально исходные результаты, сроки и хеши, без публикации отдельных снимков.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-roster-replay-2026-12-28-d10394d7.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-roster-replay-2026-12-28-d10394d7 <<'PY'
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
assert files["replay.json"] == data["prior_report_json_sha256"]
assert files["previous.json"] == data["apply_report_json_sha256"]
assert files["health.json"] == data["health_report_json_sha256"]
if data["outcomes"]["HISTORY"] == "PASS":
    assert data["history"]["rc"] == 0 and data["history"]["status"] == "OBSERVED"
    history = json.loads((pin / "history/result.json").read_bytes())
    assert data["history"]["counts"] == history["counts"]
    assert data["history"]["reads"] == history["reads"]
    assert data["artifacts"]["history_result"] == hashlib.sha256((pin / "history/result.json").read_bytes()).hexdigest()
if data["outcomes"]["TRACE"] == "PASS":
    trace = json.loads((pin / "trace/result.json").read_bytes())
    assert data["trace"]["rc"] == 0 and trace["status"] == "OBSERVED"
    assert trace["start_fresh_check"] is False
    for key in ("status", "completed", "checkpoints", "repeated", "completed_states", "completed_decisions",
                "events", "checkpoint_failures", "profile_activity", "roster_transitions", "journal",
                "start_fresh_check", "profile_trace_limit_s", "blockers"):
        assert data["trace"][key] == trace[key], key
    assert "samples" not in data["trace"]
    assert data["artifacts"]["trace_result"] == hashlib.sha256((pin / "trace/result.json").read_bytes()).hexdigest()
    assert data["outcomes"]["TRACE_JOURNAL"] == ("PASS" if trace["journal"]["status"] == "OBSERVED" else "BLOCKED")
if data["outcomes"]["OVERALL"] == "PASS":
    assert all(data["outcomes"][k] == "PASS" for k in ("PIN", "TREE", "INPUTS", "CONTRACTS", "HISTORY", "TRACE", "TRACE_JOURNAL"))
    assert data["outcomes"]["TARGET_HEADS"] == "MATCH"
    assert data["outcomes"]["PRIOR_XML"] in ("PASS", "NOT_AVAILABLE")
    assert data["outcomes"]["FAILED_XML"] in ("PASS", "NOT_AVAILABLE")
    assert data["outcomes"]["REPLAY"] == "PASS"
    assert data["contracts"]["failed_cases"] == []
    assert len(data["contracts"]["new_cases"]) == 8
    assert all(row["outcome"] == "passed" for row in data["contracts"]["new_cases"])
    assert data["contracts"]["passed"] == data["contracts"]["tests"] == 372
    assert data["contracts"]["failed"] == data["contracts"]["skipped"] == 0
    assert data["artifacts"]["contracts_xml"] == hashlib.sha256((pin / "contracts.xml").read_bytes()).hexdigest()
print("REPORT_PINS=PASS")
PY
~~~

Укажите PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, FAILED_XML, REPLAY, HISTORY, TRACE, TRACE_JOURNAL и OVERALL. В contracts.new_cases приведите восемь объектов с name и outcome, как в d66ab4f5. Заполните contracts.failed_cases именами отказов или пустым списком. В history передайте фактический RC, статус, границы UTC, reads и counts. В trace передайте RC, начало и конец, агрегаты, переходы и журнал из trace/result.json по списку выше. Укажите SHA-256 в artifacts.history_result, artifacts.trace_result, artifacts.contracts_xml и для остальных локальных свидетельств. Сохраните локально исходные входы, отчёты, JUnit, логи и результаты до обработки отчёта. Публикуйте только счётчики, обезличенные метки событий, относительные времена и проверочные данные.

Если журнал недоступен, наблюдение прервано или процесс сменился, укажите BLOCKED и первую причину. При противоречии или ошибке кода укажите FAIL. Сохраните результат второй части C и при блокировке первой. Если оба интервала доступны, диагностика может завершиться PASS даже без новой смены состава. В таком случае источник остаётся неустановленным. Успех диагностики подтверждает только корректность разбора.

Во всех исходах укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Ранее закрытые задания a29bf105, e3aafffe и 8bcfd960 не повторяйте. Никаких действий по установке на шлюзе по этому ТЗ.
