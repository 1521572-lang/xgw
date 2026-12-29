# ThinkCentre · P1 · Диагностика недоступного участника и отказов DNS перед R3

**Flash · задание `p1-mobile-r3-dns-trace-2026-12-29-29b405d2` · 29 декабря 2026 года.**

[Преддопуск 58dd987f](https://github.com/1521572-lang/xgw/blob/1eaccffc3ac13e3a36cd281ef46d6ffe2a1afcf9/docs/reports/p1-mobile-r3-readiness-2026-12-29-58dd987f.md) завершился BLOCKED. Во время наблюдения 08:05:45–08:23:27 UTC зафиксированы восемь отказов подготовки поколения из-за необходимости перезапуска Xray при изменении DNS. Последний полный снимок показал HEALTHY 3/0/0. В отдельном строгом окне 08:23:27–08:27:41 UTC через 240,083 с непрерывного HEALTHY один участник стал недоступен. Последний снимок DEGRADED 2/1/0, возраст отказа 2,1 с, решение no_plan, 40 подходящих запасных на 29 путях. Проверьте последовательность событий, восстановление и возможные повторения. Время чтения снимка и время события в журнале могут различаться.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Контракты в приватном временном дереве с отдельным XGW_ROOT. На рабочем шлюзе только чтение снимка, свойств systemd и ограниченной истории xgw.service через штатный помощник. Без sudo, запросов панели, дополнительных проб, чтения БД, конфигов, подписок и резервных копий. Без перезапусков, установки, отката, сборки, CI и строгого преддопуска. Разрешение на R2 использовано. Для R3 нужны отдельное решение владельца, новое строгое окно и свежая проверенная копия. Код диагностики остаётся во временном дереве.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `29b405d27219d566e52e91b0a01519ff2f60d0ef` |
| Родитель и основа | `58dd987f128c10b22d4bed8d336724ab2349d412` |
| Ref | `refs/heads/codex/mobile-r3-dns-trace-20261229` |
| SHA-256 бандла | `9916981891b8f7bbd2428cf5226ecdd53e6ef2d0ecc7326ad1a197e39a28bbaf` |
| candidate.tar | `b7af218b9e5bb7f703358d185b9bd23b17d6e0404661c8b6d15db04673ce234e` |
| parent.tar | `5bb7f7cf034dc32af2ef46348b093254f2ce86a2eafa8e9f629ab57e295f7afe` |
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
code=29b405d27219d566e52e91b0a01519ff2f60d0ef
parent=58dd987f128c10b22d4bed8d336724ab2349d412
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/mobile-r3-dns-trace-20261229
card=docs/handoff/P1-MOBILE-R3-DNS-TRACE-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-r3-dns-trace.bundle
pin=$(mktemp -d /var/tmp/xgw-r3-dns-trace.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-mobile-r3-dns-trace-2026-12-29-29b405d2' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-mobile-r3-dns-trace-2026-12-29-29b405d2.{md,json})"
test "$(git rev-parse "$task^")" = 1eaccffc3ac13e3a36cd281ef46d6ffe2a1afcf9
test "$(git rev-parse "$task^^")" = 5e32d24b3e3ceadb51971bc55582894596822646
test "$(git rev-parse "$task^^^")" = 23d0cb88cb9e8b7019a4bc05e7cca822e83dec0e
test "$(git rev-parse "$task^^^^")" = 0f44e7c6309ffb70f2e41d6353583dce3488a8f9
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "23d0cb88cb9e8b7019a4bc05e7cca822e83dec0e:docs/handoff/P1-MOBILE-R3-READINESS-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b7bfe0a9962b032c013f5cf6032ca78a8eb719bd469ccf8e973770b023657d76  -'
git show "23d0cb88cb9e8b7019a4bc05e7cca822e83dec0e:docs/handoff/artifacts/xgw-p1-mobile-r3-readiness.bundle" | sha256sum | grep -Fx '7fc7b26290b62266e25d2ba3f8015a661d4c8c2a0a4237bf6bd0dfa830f11209  -'
git show "1eaccffc3ac13e3a36cd281ef46d6ffe2a1afcf9:docs/reports/p1-mobile-r3-readiness-2026-12-29-58dd987f.md" | sha256sum | grep -Fx 'e17e8dd93810f94eb4b2c07844673b1fb2a85fc78ddbcc2d432ba33cc36c4f94  -'
git show "1eaccffc3ac13e3a36cd281ef46d6ffe2a1afcf9:docs/reports/p1-mobile-r3-readiness-2026-12-29-58dd987f.json" | sha256sum | grep -Fx '2231aa63dbab64477b3ca4fe4d3382014e2e581cf7c04eaecc1050c3b4218ba5  -'
git show "0f44e7c6309ffb70f2e41d6353583dce3488a8f9:docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.json" | sha256sum | grep -Fx '9d024567966514a72cadf6e6d7617f342e2f7909d75de70ec58e0d7e8e709e36  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t87')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t27')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/rotation_journal.py\ntests/test_release_health_watch.py\ntests/test_rotation_journal.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
9916981891b8f7bbd2428cf5226ecdd53e6ef2d0ecc7326ad1a197e39a28bbaf  code.bundle
b7af218b9e5bb7f703358d185b9bd23b17d6e0404661c8b6d15db04673ce234e  candidate.tar
5bb7f7cf034dc32af2ef46348b093254f2ce86a2eafa8e9f629ab57e295f7afe  parent.tar
cbeb6e109cb3f9383c5c19e4aad7e9418b44351b33e08a47c51ad12be5934f3b  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R3_ARCHIVE. При наличии сохранённого JUnit предыдущего преддопуска 58dd987f задайте PRIOR_XML. При отсутствии укажите PRIOR_XML=NOT_AVAILABLE. Используйте готовый TEST_PY. Оба архива должны совпасть с принятыми хешами. При недоступности архива выполняйте только контракты и отмечайте зависимые стадии BLOCKED.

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
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml 5ed4089e60bbc0d6b1e3329d6109776094394e66f634ea61ed8eeaee276be965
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
    if [[ -n ${PRIOR_XML:-} ]]; then test -f "$pin/input/prior.xml"; fi
    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 431 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 142, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 37,
    "test_release_window_archives": 33, "test_release_backup_window": 18,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 21 and all("test_release_window_archives" in name for name in mobile)
added = {name for name in cases if "::test_failure_timeline_" in name}
assert len(added) == 3 and all("test_rotation_journal" in name for name in added)
assert sum(name.endswith("::test_member_history_reads_one_past_window") for name in cases) == 1
print("FAILURE_TIMELINE=PASS", sorted(added))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 428 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - added
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=428/428")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~


Для C нужны 431/431 без пропусков. Проверьте три новых случая хронологии и расширенный тест --member-history. Старый список timeline сохраняет прежний формат. События с неизвестными полями, чужими идентификаторами и вне окна не должны раскрывать исходный текст. При расхождении остановитесь до наблюдения.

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

## C. История отказа и отдельное наблюдение

Выполните один раз. История охватывает 08:05:45–08:42:41 UTC, конец исключён. Отсчёт в микросекундах от начала интервала. Сопоставьте первые 1 060 000 000 мкс с прежними 215 записями и восемью отказами. Отметьте границу строгого окна на 1 062 000 000 мкс и его конец на 1 316 000 000 мкс. Учитывайте округление времени запуска до секунды и возможную разницу границ чтения. Сохраните отдельный перечень переходов состояний и отказов подготовки из failure_timeline. В старом timeline проверьте сборки, отброшенные попытки, смены поколения, замены участников и применения. При недоступной истории сохраните причину и проведите только новое наблюдение. При нарушении привязки, ошибке контракта или ошибке выполнения остановитесь.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-r3-dns-trace.* ]]
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/DELTA-R2-R3.log"
start=$(date -u -d '2026-12-29 08:05:45' +%s)
end=$(date -u -d '2026-12-29 08:42:41' +%s)
test "$((end - start))" -eq 2216
watch_once() {
    local phase=$1 limit=$2 rc=0
    shift 2
    mkdir -m 700 "$pin/$phase"
    date -u +%FT%TZ >"$pin/$phase/start"
    env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
        timeout -k 15s "$limit" /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
        "$@" >"$pin/$phase/result.json" 2>"$pin/$phase/read.log" || rc=$?
    date -u +%FT%TZ >"$pin/$phase/end"
    printf '%s RC=%s\n' "$phase" "$rc" | tee "$pin/$phase/rc.log"
    (cd "$pin/$phase" && sha256sum result.json read.log rc.log start end >evidence.sha256)
    [[ $rc == 0 || $rc == 3 ]]
    /usr/bin/python3 -I -B - "$pin/$phase/result.json" "$phase" "$rc" <<'PY'
import json, sys
from pathlib import Path
result = json.loads(Path(sys.argv[1]).read_text())
phase, rc = sys.argv[2:]
assert (result["status"] == "OBSERVED") == (rc == "0")
if phase == "trace":
    assert result["start_fresh_check"] is False
journal = result if phase == "history" else result["journal"]
if journal["status"] == "OBSERVED":
    counts = journal["counts"]
    events = counts["failure_timeline"]
    if phase == "history":
        assert all(0 <= row["offset_us"] < 2_216_000_000 for row in events)
    failed = [row for row in events if row["event"] == "generation_prepare_failed"]
    assert len(failed) == counts["events"]["generation_prepare_failed"]
    restart = [row for row in failed if row["reason"] == "xray_restart_required"]
    assert len(restart) == counts["generation_prepare_failures"]["xray_restart_required"]
    sections = counts["xray_restart_required_sections"]
    assert sum("dns" in row["sections"] for row in restart) == sections["counts"]["dns"]
    assert sum(row["unclassified_section"] for row in restart) == sections["unclassified_records"]
    print(phase, "RECORDS", counts["records"], "FAILURES", len(failed), "DNS", sections["counts"]["dns"])
else:
    print(phase, "JOURNAL", journal["status"], journal.get("reason"))
PY
}
watch_once history 90s --member-history "$start" "$end"
watch_once trace 22m --profile-trace --rotation-journal
sha256sum "$pin"/{history,trace}/evidence.sha256 "$pin"/{history,trace}/result.json
~~~

В новом наблюдении используйте только полные измерения для вывода о восстановлении. Укажите число complete, checkpoint и повторных чтений, последнее полное состояние, смены состава, восстановление тех же участников и изменения профиля. Разделите восстановление после отказа и замену участника. Для каждого перехода в DEGRADED укажите ближайшую предшествующую и следующую попытки подготовки, их результат, интервал до восстановления и наличие смены поколения. Если журнал не покрывает границу или переход отсутствует, укажите, какие выводы остались недоступны. Совпадение по времени само по себе не доказывает причинную связь.

## D. Отчёт и передача результата

Опубликуйте одну пару `docs/reports/p1-mobile-r3-dns-trace-2026-12-29-29b405d2.md` и `docs/reports/p1-mobile-r3-dns-trace-2026-12-29-29b405d2.json` в `docs/thinkcentre-updates` одним коммитом с `[skip ci]`. Укажите SHA ТЗ, SHA-256 карточки, SHA кандидата, родителя и бандла, SHA-256 обеих TAR, файлов, дельты и списков, оба архива и привязку к отчёту `1eaccffc3ac13e3a36cd281ef46d6ffe2a1afcf9` с SHA-256 MD и JSON. Укажите время UTC, RC, первый отказ и результат каждого этапа PIN, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, DELTA_R2, LIVE_COUNTS, HISTORY, TRACE, OVERALL. Для HISTORY и TRACE укажите состояние журнала, границы, числа записей, разрешённые поля failure_timeline, переходы и агрегаты. Сохраните полные SHA-256 sources.sha256, XML, журналов контрактов, дельты, live-counts.json, обоих result.json и evidence.sha256. При отсутствии прежнего XML укажите NOT_AVAILABLE. При отсутствии доказательств укажите PARTIAL и причину. При сбое проверки укажите BLOCKED и остановленный этап. PASS означает только полноту диагностики.

Не публикуйте тексты журнала, содержимое снимка, адреса, имена серверов, идентификаторы участников, подписки, пути пользователя и секреты. Обязательно укажите READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Сохраните локальные артефакты приватно. Не повторяйте преддопуск 58dd987f. Передайте результат для решения по следующему шагу.
