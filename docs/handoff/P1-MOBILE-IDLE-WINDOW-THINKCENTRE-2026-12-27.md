# ThinkCentre · P1 · Непрерывное окно готовности для архива R2

**Flash · задание `p1-mobile-idle-window-2026-12-27-b87a8081` · 27 декабря 2026 года.**

[Преддопуск](https://github.com/1521572-lang/xgw/blob/5c10e8c7b5b3bc0835cd77efad03bc4986976b56/docs/reports/p1-mobile-readiness-2026-12-27-3b33258b.md) завершился при HEALTHY 5/5, но на 120-й секунде конфигурация была готова к применению. [Установка](https://github.com/1521572-lang/xgw/blob/78a453db3978ab1951173f173b4f06655652fce3/docs/reports/p1-mobile-apply-2026-12-27-3b33258b.md) не началась. Проверка приёмки ожидала 243 случая, хотя в родителе уже было ещё 14. Новая сверка учитывает все 257 ранее пройденных случаев и 15 дополнительных. Предыдущий отчёт закрыт. Владелец разрешил однократное обновление R2 сразу после успешных тестов и преддопуска. Сохраните локальные свидетельства для немедленного перехода к установке по следующей карточке.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/b87a8081d8f857e65bad7670f72db63302d22d58) | `b87a8081d8f857e65bad7670f72db63302d22d58` |
| Родитель и основа бандла | `3b33258b71041fbe5ba92128764275b5094577ee` |
| Ref | `refs/heads/codex/mobile-idle-window-20261227` |
| SHA-256 бандла | `159f94ef91d83aec90c2c4580339e8a6666e0bc65129e6f607c2df9e139c81b4` |
| candidate.tar | `70debb240f33c1462dfc7c351b0ffd23107a9cd5aa4c0a62c59241738aa6b3cd` |
| parent.tar | `64ca01ea0e5cdcf3ff6df71a5f7a6c76bc3815d3b3471f11d632a0c04b97710e` |
| Отчёт и ТЗ | `78a453db3978ab1951173f173b4f06655652fce3` / `bf88f3524146f70ac1e1f3ed3672cc1da673304b` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Контрольный JUnit | `bab29b3df734d280b9fe8127a276ab0b53ce85fc1f82d312f4116a072dd22ecf` |

**Границы.** Только Flash на рабочем ThinkCentre. Обычный пользователь без sudo. Нужны временные файлы и чтение штатного снимка, состояния systemd, ограниченных счётчиков журнала xgw.service за период наблюдения и файлов для штатного преддопуска. Не читать рабочие конфигурации, БД или подписки. Не изменять приоритеты, службы, сеть, правила, режим, настройки, пороги ротации и действующие копии. Не запускать GUI, запросы панели, дополнительные пробы, проверку скорости или серверов, принудительную ротацию, daemon-reload, перезапуск, установку, откат, выпуск или слияние. VM, повторение CI, сборок и осмотра не нужны. Разрешение владельца на установку действует только по отдельному ТЗ после PASS этого преддопуска.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=b87a8081d8f857e65bad7670f72db63302d22d58
parent=3b33258b71041fbe5ba92128764275b5094577ee
base=3b33258b71041fbe5ba92128764275b5094577ee
ref=refs/heads/codex/mobile-idle-window-20261227
prev=78a453db3978ab1951173f173b4f06655652fce3
prior=bf88f3524146f70ac1e1f3ed3672cc1da673304b
pair=docs/reports/p1-mobile-apply-2026-12-27-3b33258b
card=docs/handoff/P1-MOBILE-IDLE-WINDOW-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-idle-window.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-idle-window.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 5c10e8c7b5b3bc0835cd77efad03bc4986976b56
test "$(git rev-parse "$prev^^")" = 321483d64c9b800b4166753520345ca5aa46cfa3
test "$(git rev-parse "$prev^^^")" = "$prior"
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-APPLY-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx 'b631bb5672968d5483e254066c327f41ccb5865b86aa663d19e5d2430c45771d  -'
git show 453c30c6b129c8f513dd80e0dff13be4ab84a8ac:docs/handoff/artifacts/xgw-p1-mobile-readiness.bundle | sha256sum | grep -Fx '5f77b08795b0f588c675f20712d7a72a654eaa12d2a71b8e64ca2f179c10c12d  -'
git show 453c30c6b129c8f513dd80e0dff13be4ab84a8ac:docs/handoff/P1-MOBILE-READINESS-THINKCENTRE-2026-12-27.md | sha256sum | grep -Fx '4c8678ee0b8e41cf12545b5dc12bb7def60028659e511f77cd714c0c683cf077  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx 'de91f91bc1721e2e9e8a51ee73b449b931d284aeb4a8afd67747f11e943e04c4  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
159f94ef91d83aec90c2c4580339e8a6666e0bc65129e6f607c2df9e139c81b4  code.bundle
caf4918e3a101ccd1be6e0e88704b2adadb356b070cf737908d35e2dd0ac321e  previous.json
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
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-readiness-2026-12-27-3b33258b.json)" = 5c10e8c7b5b3bc0835cd77efad03bc4986976b56
git show "$prev:docs/reports/p1-mobile-readiness-2026-12-27-3b33258b.md" | sha256sum | grep -Fx 'c32464c4af200fbc5a01b9a2b07117e7092815d44a9a9e9194eb881dfc2339a1  -'
git show "$prev:docs/reports/p1-mobile-readiness-2026-12-27-3b33258b.json" >"$pin/health.json"
printf '%s  %s\n' a2f5f760303f1f17af090a277ef128378901fbdddc05056f1d46d90a0dfc70ea "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '64ca01ea0e5cdcf3ff6df71a5f7a6c76bc3815d3b3471f11d632a0c04b97710e  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(wc -l <"$pin/files")" -eq 2
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
70debb240f33c1462dfc7c351b0ffd23107a9cd5aa4c0a62c59241738aa6b3cd  candidate.tar
348ad0a6172963b06d5d601665aeb47267700d186a3ea4f780df3f53e9499325  files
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
assert old["job_id"] == "p1-mobile-apply-2026-12-27-3b33258b" and old["candidate"] == parent == base
assert old["task_sha"] == "bf88f3524146f70ac1e1f3ed3672cc1da673304b" and old["card_sha256"] == "b631bb5672968d5483e254066c327f41ccb5865b86aa663d19e5d2430c45771d"
assert old["bundle_sha256"] == "5f77b08795b0f588c675f20712d7a72a654eaa12d2a71b8e64ca2f179c10c12d" and old["candidate_tar_sha256"] == "64ca01ea0e5cdcf3ff6df71a5f7a6c76bc3815d3b3471f11d632a0c04b97710e"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["baseline_sha256"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert old["prior_report_sha"] == "5c10e8c7b5b3bc0835cd77efad03bc4986976b56" and old["prior_task_sha"] == "453c30c6b129c8f513dd80e0dff13be4ab84a8ac"
assert old["prior_report_md_sha256"] == "c32464c4af200fbc5a01b9a2b07117e7092815d44a9a9e9194eb881dfc2339a1"
assert old["prior_report_json_sha256"] == digest("health.json")
assert old["status"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["apply_started"] is False and old["host_touched"] is False
health = json.loads(read("health.json"))
assert health["job_id"] == "p1-mobile-readiness-2026-12-27-3b33258b" and health["candidate"] == parent
assert health["task_sha"] == "453c30c6b129c8f513dd80e0dff13be4ab84a8ac" and health["card_sha256"] == "4c8678ee0b8e41cf12545b5dc12bb7def60028659e511f77cd714c0c683cf077"
assert health["bundle_sha256"] == "5f77b08795b0f588c675f20712d7a72a654eaa12d2a71b8e64ca2f179c10c12d" and health["candidate_tar_sha256"] == "64ca01ea0e5cdcf3ff6df71a5f7a6c76bc3815d3b3471f11d632a0c04b97710e"
assert health["contracts"]["passed"] == 257 and health["contracts"]["card_script_rc"] == 1
assert health["artifacts"]["contracts_xml"] == "bab29b3df734d280b9fe8127a276ab0b53ce85fc1f82d312f4116a072dd22ecf"
assert health["observation"]["reads"] == 121 and health["observation"]["last_complete"]["state"] == "HEALTHY"
assert health["readiness"]["rc"] == 3 and health["readiness"]["blocked_by"] == ["XGW_ASSEMBLY_IDLE_UNCONFIRMED"]
assert health["readiness"]["snapshot"]["rotation"]["assembly_state"] == "ready"
assert health["readiness"]["health_window"]["observed_s"] == 120.102
assert health["readiness"]["installed"]["matched_baseline"] == 636
assert health["readiness"]["archives"] == dict(baseline_sha256=old["baseline_sha256"],
                                              upgrade_sha256=old["archive_sha256"])
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=64)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-idle-window-2026-12-27-b87a8081", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="64ca01ea0e5cdcf3ff6df71a5f7a6c76bc3815d3b3471f11d632a0c04b97710e", prior_report_sha="78a453db3978ab1951173f173b4f06655652fce3", prior_task_sha="bf88f3524146f70ac1e1f3ed3672cc1da673304b",
    prior_report_md_sha256="de91f91bc1721e2e9e8a51ee73b449b931d284aeb4a8afd67747f11e943e04c4", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="5c10e8c7b5b3bc0835cd77efad03bc4986976b56", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

Обе целевые ветки должны указывать на 30bff0ad. В предыдущем отчёте имя integration напечатано с месяцем 11, а хеш сохранённого списка соответствует integration/proton-ui-20261211. При ошибке привязки не переходите к наблюдению.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта 5c10e8c7, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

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
copy_input "${XGW_BASELINE_ARCHIVE:-}" baseline.tar.gz ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0257236
copy_input "${XGW_R2_ARCHIVE:-}" candidate.tar.gz 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml bab29b3df734d280b9fe8127a276ab0b53ce85fc1f82d312f4116a072dd22ecf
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
assert len(cases) == 272 and all(row["outcome"] == "passed" for row in cases.values())
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 48, "test_release_stable_health": 73,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 20,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 257 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() <= cases.keys()
    added = cases.keys() - old.keys()
    assert len(added) == 15 and all("test_release_stable_health" in name for name in added)
    print("PRIOR_XML=PASS PREVIOUS=257/257")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны 272/272, успешная сверка представленных XML и оба архива. При неверной сумме архива отметьте INPUTS=FAIL и не запускайте C. При ошибке сохраните первое свидетельство и перейдите к D. В группе стабильности проверьте 15 новых случаев. В группе архивов подтвердите все 22 случая, включая 10 проверок мобильного режима. Если передан предыдущий XML, все его 257 случаев должны сохраниться.

## C. Поиск непрерывного окна

Предыдущий 20-минутный диагностический сбор завершился HEALTHY 5/5. В этом задании сразу используйте новый строгий преддопуск, без повторения диагностической серии и без зачёта её времени. Снимки берутся заново. Запустите один раз в сессии владельца с обычным HOME и XDG. Сохраните исходные результаты и новый журнал только локально.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-idle-window.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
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
    --strict-window --mobile-group --wait-for-idle-window >"$pin/ready/result.json" 2>"$pin/ready/read.log" || rc=$?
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
assert health["longest_idle_s"] >= min(health["observed_s"], health["measurement_span_s"])
assert (gate["state"], bool(data["blocked_by"])) == (
    ("CHECKS_PASSED", False) if rc == "0" else ("BLOCKED", True))
assert gate["reload_pending_only"] == (data["blocked_by"] == ["SYSTEMD_RELOAD_PENDING"])
if gate["reload_pending_only"] or rc == "0":
    assert data["daemon_snapshot"] == "current" and data["systemd_recheck"]["state"] == "STABLE"
    assert health["stable"] and min(health["observed_s"], health["measurement_span_s"]) >= 300
    assert health["completed"] >= 2 and data["snapshot"]["state"] == "HEALTHY"
    assert data["snapshot"]["ready"] and data["snapshot"]["members"]["alive"] > 0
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

Один запуск до 30 минут. При queued, building или ready обнуляются оба интервала и число зачтённых завершённых измерений. Отсчёт начинается с первого нового завершённого измерения в idle. Повторы и промежуточные записи не увеличивают зачёт. Любая недоступность, неизвестная сборка, смена состава или процесса, устаревшие данные и разрыв измерений блокируют проход. При отсутствии непрерывного окна сохраните RC=3. Не запускайте проверку повторно ради PASS.

* RC=0 допускает HOST_READY=PASS только после проверки JSON, совпадения двух архивов, 636/636 файлов базы, 10/10 юнитов, пакета, команды запуска и ярлыков, актуального процесса, двух наблюдений systemd и стабильного HEALTHY минимум 300 с. Проверьте 37 отличий установленного дерева с кандидатом. Из 38 файлов архива только README.md не входит в /opt. Отдельно укажите фактические числа. Несовпадение или неполный результат блокируют обновление.
* RC=3 означает штатную блокировку. Перечислите коды blocked_by. Укажите число ожидающих перечитывания юнитов до и после, состояние systemd_recheck, reload_pending_only и отдельно health_window. Если единственный код SYSTEMD_RELOAD_PENDING, для следующего шага требуется отдельное решение владельца. При других причинах сначала разберите их. Без действий с systemd в этом задании.
* RC=2, тайм-аут, сбой окружения или несовместимый JSON не подтверждают готовность. Для недоступных данных укажите BLOCKED и первую обезличенную причину, для ошибки кода или противоречивых данных FAIL. Оценивайте результаты диагностики и фактическую готовность раздельно.
* Запишите интервал в UTC, длительность, число завершённых проверок, повторов и промежуточных записей, оба временных интервала и причину остановки. Укажите числа живых, недоступных и неизмеренных участников, состояние демона и ярлыков без адресов и идентификаторов. Проверку необходимо повторить непосредственно перед согласованным обновлением.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-idle-window-2026-12-27-b87a8081.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-idle-window-2026-12-27-b87a8081 <<'PY'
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

Укажите PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, READINESS, HOST_READY и OVERALL. Передайте все группы, число прежних и новых случаев, фактический RC сравнения, контрольные суммы JUnit и источников. В readiness передайте длительность, обе шкалы времени, health_window.busy_reads, idle_resets, longest_idle_s, completed, checkpoints, repeated и причину остановки. Укажите состав, состояние и свежесть последнего снимка, обе проверки systemd, дерево установки, комплект и ярлыки. Если условия не выполнены, установите BLOCKED или FAIL по фактической причине. При успешном завершении опубликуйте отчёт и сразу переходите к следующему ТЗ на установку из NEXT_STEP. При BLOCKED или FAIL остановитесь до применения.

Для этого отчёта укажите APPLY=SKIPPED, HOST_SUDO=SKIPPED, PRIORITY_CHANGE=SKIPPED, HOST_RELOAD=SKIPPED, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, install_possible=false. Установку и её результат оформляйте только по следующему ТЗ. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните весь каталог pin до завершения установки или отчёта о блокировке.
