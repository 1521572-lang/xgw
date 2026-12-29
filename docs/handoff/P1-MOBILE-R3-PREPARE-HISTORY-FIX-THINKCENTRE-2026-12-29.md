# ThinkCentre · P1 · Повтор проверки журнала подготовки sing-box перед R3

**Flash · задание `p1-mobile-r3-prepare-history-fix-2026-12-29-353ab8c6` · 29 декабря 2026 года.**

[Отчёт d901311f](https://github.com/1521572-lang/xgw/blob/6a5727bdf77937e1e6f6f44ebe3d6831d4cb7543/docs/reports/p1-mobile-r3-prepare-history-2026-12-29-d901311f.md) зафиксировал один отказ из 462. Тест ожидал пустой timeline, хотя запись config о замене участника уже давала rotation_build_error в прежнем режиме. В новом режиме она классифицируется как preparation_aborted. Изменён только тест. Сверьте оба режима и продолжите чтение ранее записанного журнала по [отчёту 081d2df8](https://github.com/1521572-lang/xgw/blob/a9599fc4b30346cb207c89955166ced9d0634ab5/docs/reports/p1-mobile-r3-episode-window-2026-12-29-081d2df8.md). Не повторяйте ожидание.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Контракты в приватном временном дереве с отдельным XGW_ROOT. На рабочем шлюзе только чтение установленных файлов, ярлыков, снимка, свойств systemd и ограниченной истории xgw.service через штатные помощники. Без sudo, запросов панели, дополнительных проб, чтения БД, конфигов, подписок и резервных копий. Без перезапусков, установки, отката, сборки, CI и выпуска. Разрешение на R2 использовано. Результат проверки R3 передайте владельцу для отдельного решения. В поставке R3 относительно R2 меняется только watch/status.py. Для сравнения количества участников и запасных используйте списки members и spares. Установленный R2 в предыдущем снимке показывал 3/58 при 5/243 в nodes.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `353ab8c6a05b0c1e833fb213ef2e4c7ef32d1182` |
| Родитель и основа | `d901311f77c67f2c5f86a8f071ab9d522a1b64a4` |
| Ref | `refs/heads/codex/mobile-r3-prepare-history-fix-20261229` |
| SHA-256 бандла | `8dbfe201854e1968535a9310991013e4c1b12a7da40fd7aa164e4914fa52253b` |
| candidate.tar | `e02b57c46b0bc55f2251e8906f0390c5812182f07322bff651c93e7402b044f3` |
| parent.tar | `1e72bc1fa353ab3cd1ac51e87847fa989618dfc617f9184dfdc4f408837c9371` |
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
code=353ab8c6a05b0c1e833fb213ef2e4c7ef32d1182
parent=d901311f77c67f2c5f86a8f071ab9d522a1b64a4
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/mobile-r3-prepare-history-fix-20261229
card=docs/handoff/P1-MOBILE-R3-PREPARE-HISTORY-FIX-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-r3-prepare-history-fix.bundle
pin=$(mktemp -d /var/tmp/xgw-r3-prepare-history-fix.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-mobile-r3-prepare-history-fix-2026-12-29-353ab8c6' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-mobile-r3-prepare-history-fix-2026-12-29-353ab8c6.{md,json})"
test "$(git rev-parse "$task^")" = 6a5727bdf77937e1e6f6f44ebe3d6831d4cb7543
test "$(git rev-parse "$task^^")" = 166bb5c5d4428bfcaaa3f9970a68414843840cbc
test "$(git rev-parse "$task^^^")" = 1b49afc67c534d3a70236e5ecbb5bf143eeef138
test "$(git rev-parse "$task^^^^")" = a9599fc4b30346cb207c89955166ced9d0634ab5
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "1b49afc67c534d3a70236e5ecbb5bf143eeef138:docs/handoff/P1-MOBILE-R3-PREPARE-HISTORY-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'f46715c5221e8e7863155e459b9a68f9328cb4fa190a71921314d0ee40e98b21  -'
git show "1b49afc67c534d3a70236e5ecbb5bf143eeef138:docs/handoff/artifacts/xgw-p1-mobile-r3-prepare-history.bundle" | sha256sum | grep -Fx 'c0a4c8715c96ecf5096e3fd864ae4721cf154151d50cbf962a09d82645b0f766  -'
git show "6a5727bdf77937e1e6f6f44ebe3d6831d4cb7543:docs/reports/p1-mobile-r3-prepare-history-2026-12-29-d901311f.md" | sha256sum | grep -Fx 'e5f074510a95f6b6e52ee7f7cce61ab25700c99b4062b845ac3d854b5b10b7d2  -'
git show "6a5727bdf77937e1e6f6f44ebe3d6831d4cb7543:docs/reports/p1-mobile-r3-prepare-history-2026-12-29-d901311f.json" | sha256sum | grep -Fx 'de602f13ac731ae661340084fbbaa3f351280fb535ed6cc52160a2e97ff14a06  -'
git show "a9599fc4b30346cb207c89955166ced9d0634ab5:docs/reports/p1-mobile-r3-episode-window-2026-12-29-081d2df8.json" | sha256sum | grep -Fx 'a55133f429f7e4c2158b88368089a614f391ca745bc123911bbba35e75d40193  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t94')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t34')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = tests/test_rotation_journal.py
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
8dbfe201854e1968535a9310991013e4c1b12a7da40fd7aa164e4914fa52253b  code.bundle
e02b57c46b0bc55f2251e8906f0390c5812182f07322bff651c93e7402b044f3  candidate.tar
1e72bc1fa353ab3cd1ac51e87847fa989618dfc617f9184dfdc4f408837c9371  parent.tar
3b43035bb73a75049f8b13b1556f5dea066d168db6d19b7decac9c3de5680a2c  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R3_ARCHIVE. При наличии сохранённого JUnit проверки 081d2df8 задайте PRIOR_XML. При наличии сохранённого XML с отказом d901311f задайте отдельный FAILED_XML. Для каждого отсутствующего файла укажите NOT_AVAILABLE. Используйте готовый TEST_PY. Оба архива должны совпасть с принятыми хешами. При недоступности архива выполняйте только контракты и отмечайте зависимые стадии BLOCKED.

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
    copy_input "$PRIOR_XML" prior.xml 3924c67c0e267548668bceed412ae4032363a73a3db55189c4aac2510f48be02
fi
if [[ ${FAILED_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then
    copy_input "$FAILED_XML" failed.xml 03d3053ccd6d3efe96078e0c56982bc58333c41cda0526396066b6fd75a9d13a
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
    if [[ ${FAILED_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then test -f "$pin/input/failed.xml"; fi
    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 462 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 167, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 43,
    "test_release_window_archives": 33, "test_release_backup_window": 18,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 21 and all("test_release_window_archives" in name for name in mobile)
added = {name for name in cases if "::test_preparation_history_" in name}
assert len(added) == 9
assert sum("test_release_health_watch" in name for name in added) == 3
assert sum("test_rotation_journal" in name for name in added) == 6
assert sum("::test_roster_episodes_" in name for name in cases) == 5
assert sum("::test_member_episodes_" in name for name in cases) == 6
assert sum("::test_completion_gap_" in name for name in cases) == 6
assert sum("::test_roster_quiet_" in name for name in cases) == 5
assert sum("::test_failure_timeline_" in name for name in cases) == 3
assert sum(name.endswith("::test_member_history_reads_one_past_window") for name in cases) == 1
print("PREPARATION_HISTORY=PASS", sorted(added))
target = [name for name in added if name.endswith(
    "test_rotation_journal::test_preparation_history_is_opt_in_and_requires_a_window"
)]
assert len(target) == 1 and cases[target[0]]["outcome"] == "passed"
print("TIMELINE_OPT_IN=PASS", target[0])
failed = pin / "input/failed.xml"
if failed.is_file():
    before = read(failed, Path.cwd())
    assert before.keys() == cases.keys()
    assert [name for name, row in before.items() if row["outcome"] != "passed"] == target
    assert before[target[0]]["outcome"] == "failure"
    print("FAILED_XML=PASS PREVIOUS=461/462 FIXED=1")
else:
    print("FAILED_XML=NOT_AVAILABLE")
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 453 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - added
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=453/453")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
if [[ -f "$pin/contract-check.log" ]]; then sha256sum "$pin/contract-check.log"; fi
~~~


Для C нужны 462/462 без пропусков. Проверьте все девять случаев подготовки. В старом режиме ожидается одна запись rotation_build_error. При включённой истории проверьте две записи preparation_aborted и прежний счётчик ошибок ротации. При наличии FAILED_XML подтвердите исправление ровно одного отказа и совпадение остальных 461 проверки. Связывайте отказ с операцией только по явной конечной записи той же сборки. Проверьте обрыв границы, неизвестную причину, два отказа внутри одной сборки, отбрасывание, завершение, регрессию времени и смену процесса. При расхождении остановитесь до чтения шлюза.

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

## C. Два интервала одного журнала

После B выполните этот блок в той же сессии, сохранив обычные HOME и XDG. Снимок для LIVE_COUNTS берётся один раз в B. Никаких дополнительных наблюдений и строгого окна. Если архив отсутствует, выполните только доступные контракты. Если недоступно одно окно истории, сохраните его исход и проверьте второе. Границы интервалов включают начало и исключают конец.

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/DELTA-R2-R3.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
history_window() {
    local phase=$1 from=$2 to=$3 rc=0
    PYTHONPATH=.:src timeout -k 5s 70s /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
        --preparation-history "$from" "$to" >"$pin/$phase.json" 2>"$pin/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc" | tee "$pin/$phase.rc"
    sha256sum "$pin/$phase.json" "$pin/$phase.log" "$pin/$phase.rc"
}
history_window earlier 1798542000 1798543928
history_window observed 1798545133 1798550533
~~~

**EARLIER** охватывает 11:00:00–11:32:08 UTC. Сверьте 151 запись, переход в DEGRADED на 19 186 292 мкс и возврат в HEALTHY на 657 976 376 мкс. Укажите разность 638 790 084 мкс как длительность отказа. Значение 657,976 с в предыдущем отчёте было смещением от начала окна. Проверьте предложение рейтинговой перестановки, начало сборки, отказ подготовки по DNS на 1 285 721 665 мкс и последующую запись о результате. При разнице в метках времени укажите исходные значения и границы.

**OBSERVED_WINDOW** охватывает 11:52:13–13:22:13 UTC. Это 5400 с именно из journal предыдущего отчёта. Наблюдение продолжалось до 13:22:14 UTC. Сверьте 582 записи, 9 начал сборки, 9 отказов подготовки с xray_restart_required и dns, 14 переходов состояния, отсутствие замен и смен поколений. Сравните смещения в мкс с предыдущим JSON.

```text
403441262 558181646 1149089559 1341192244 2872253480 3811245871 4333030309 4741745415 5082721692
```

**Порядок сверки.** Для каждого окна сравните количество записей, границы, журнал переходов, причины и секции. Сохраните все элементы preparation_history.attempts с относительными start_us, failed_us, terminal_us, outcome и source. Сверьте failed_us с failure_timeline. Для каждого отказа найдите предшествующее состояние по последнему видимому переходу. Если перехода не было, укажите unknown. Сравните результаты с предложениями по рейтингу, уведомлениями о профилях, apply_sources, related_changes и счётчиками rotation_apply. Укажите число подтверждённых операций по типу из by_source и число неопределённых. Для каждого aborted должны присутствовать начало, единственный отказ и соответствующее конечное сообщение. При пропуске события, неизвестной операции или нескольких предупреждениях в одной сборке сохраняйте unconfirmed. Для discarded и finished не приписывайте предупреждение конкретной операции. Учитывайте, что прежняя сводка assembly_intervals считает только build_finished и build_discarded. Сверяйте отдельно конечные сообщения preparation_aborted.

Если журнал недоступен, изменился запуск службы, нарушен порядок времени или результаты расходятся с исходным окном, укажите причину и доступные данные. Для расхождений отметьте первый отличающийся счётчик или отметку времени. Заключение о конкретной операции допустимо только при однозначном сопоставлении. Совпадение по времени с отказом участника само по себе не доказывает причинную связь.

## D. Отчёт и передача результата

Опубликуйте `docs/reports/p1-mobile-r3-prepare-history-fix-2026-12-29-353ab8c6.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, delta_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и полные SHA-256 доступных артефактов. Укажите SHA-256 sources.sha256, обоих входных XML при наличии, нового XML, журналов, обоих JSON истории и их файлов RC. Отразите PIN, TARGET_HEADS, INPUTS, CONTRACTS, PREPARATION_HISTORY, TIMELINE_OPT_IN, FAILED_XML, PRIOR_XML, DELTA_R2, LIVE_COUNTS, EARLIER, OBSERVED_WINDOW, OVERALL. Для каждого этапа укажите исход и первую причину отказа. Отдельно укажите, удалось ли определить источник каждого отказа. При отсутствии данных оставьте причину неизвестной. Отметьте OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Для любых результатов это только диагностика. Не публикуйте приватные пути, снимки, сырые журналы, XML, настройки и идентификаторы.
