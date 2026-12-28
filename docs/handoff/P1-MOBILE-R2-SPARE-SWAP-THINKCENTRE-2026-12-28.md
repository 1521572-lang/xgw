# ThinkCentre · P1 · Преддопуск R2 после обмена участника с запасным

**Flash · задание `p1-mobile-r2-spare-swap-2026-12-28-3dbb8280` · 28 декабря 2026 года.**

[Предыдущий преддопуск](https://github.com/1521572-lang/xgw/blob/1482222fdb7e8f9d8f278783775884e82c90fc9e/docs/reports/p1-mobile-r2-continuous-2026-12-28-188de37b.md) остановился при смене состава на 670,02 с. [Диагностика](https://github.com/1521572-lang/xgw/blob/f5fa701d3cc3e2ca9fb63f9c6dc26f5c88ad11eb/docs/reports/p1-mobile-roster-replay-2026-12-28-d10394d7.md) подтвердила в новом интервале обмен живого участника с запасным. Вошедший узел оставался неизмеренным на двух завершённых снимках. К концу измерены все пять. Непрерывный покой составил максимум 43,015 с. Смена состава и события журнала относятся к разным наблюдениям. При предыдущем преддопуске в журнале есть применение перестановки по рейтингу. В новом интервале причина смены состава не установлена.

Проведите новое наблюдение и строгую проверку одним блоком без паузы между ними. Сохраните оба результата и длительность перехода. Кандидат 3dbb8280 добавляет отдельное ожидание после подтверждённого обмена. При успешных 383 проверках и полном PASS с HOST_READY=PASS опубликуйте отчёт и сразу переходите к связанному ТЗ установки из NEXT_STEP. При любом другом исходе остановитесь до применения. Установке подлежит только согласованный R2.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/3dbb82805e4528d9b90c91a9c50a002ff25ec60e) | `3dbb82805e4528d9b90c91a9c50a002ff25ec60e` |
| Родитель и основа бандла | `d10394d78ca37abf018820b0c554399057fa9229` |
| Ref | `refs/heads/codex/mobile-spare-swap-20261228` |
| SHA-256 бандла | `48fec2094eea0532ad77bdb50636e0511405f15687a89b6fa2fa1a7156a87f23` |
| candidate.tar | `28d2708aedce73694fdb91b124c047882c9d75c7412ec2a97118b2eedfee729e` |
| parent.tar | `6fb5518e1c5211202509b29391f269008fdcd3ed0fc7ee1c7b3e80c020c78a81` |
| Отчёт и ТЗ комплекта проверок | `f5fa701d3cc3e2ca9fb63f9c6dc26f5c88ad11eb` / `6bab55823482f197ea49678788399532eed05b6b` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Контрольный JUnit | `cf5ed3af9f46ecdc68bdb086bf936b6ff2d1b3be614f3ef029f8fc584dab7eeb` |

**Границы.** Только Flash на рабочем ThinkCentre. Обычный пользователь без sudo. Нужны временные файлы и чтение штатного снимка, состояния systemd, ограниченных счётчиков журнала xgw.service за период наблюдения и файлов для штатного преддопуска. Не читать рабочие конфигурации, БД или подписки. Не изменять приоритеты, службы, сеть, правила, режим, настройки, пороги ротации и действующие копии. Не запускать GUI, запросы панели, дополнительные пробы, проверку скорости или серверов, принудительную ротацию, daemon-reload, перезапуск, установку, откат, выпуск или слияние. VM, повторение CI, сборок и осмотра не нужны. Разрешение владельца на установку действует только по отдельному ТЗ после PASS этого преддопуска.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=3dbb82805e4528d9b90c91a9c50a002ff25ec60e
parent=d10394d78ca37abf018820b0c554399057fa9229
base=d10394d78ca37abf018820b0c554399057fa9229
ref=refs/heads/codex/mobile-spare-swap-20261228
prev=f5fa701d3cc3e2ca9fb63f9c6dc26f5c88ad11eb
prior=6bab55823482f197ea49678788399532eed05b6b
pair=docs/reports/p1-mobile-roster-replay-2026-12-28-d10394d7
card=docs/handoff/P1-MOBILE-R2-SPARE-SWAP-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-spare-swap.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-r2-spare-swap.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 877564e5c40aec525bdab24ef5b49ba3c6046522
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$prior^")" = d66ab4f5ac9d7789b2a3d32ef87d8443ca4390e9
git merge-base --is-ancestor "$prev" "$task"
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$task" -- "$bundle")" = "$task"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-ROSTER-REPLAY-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '5d44937369cdaf8f34e2bfed7a494d3211bed38e3ecf2272f526ea4c1a3e451a  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-mobile-roster-replay.bundle" | sha256sum | grep -Fx 'cacf574eeb2e50f16b4be9228ebda379c9e7a55df2008786ebffcf09aba02eb2  -'
git show "e3aafffe976e4703a7043b603db140c766449fd4:docs/handoff/P1-MOBILE-R2-CONTINUOUS-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx 'cec165aa8740ae668661abb10ac5c982253bba5dcbbff8efa268e2eb55d8a28b  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '04612badc2e2f0c14663691e42fe9011f5e558316b4754f77d25d48c84a9e85b  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
48fec2094eea0532ad77bdb50636e0511405f15687a89b6fa2fa1a7156a87f23  code.bundle
6421473b807755567fea15077305dc867cda0f12814638aba1b7db489ae12e41  previous.json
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
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-r2-continuous-2026-12-28-188de37b.json)" = 1482222fdb7e8f9d8f278783775884e82c90fc9e
git show "$prev:docs/reports/p1-mobile-r2-continuous-2026-12-28-188de37b.md" | sha256sum | grep -Fx 'aa2fa1d188866a6c7a1c0795cc5a10a9f724267dad29b19f02a07e75480e5e44  -'
git show "$prev:docs/reports/p1-mobile-r2-continuous-2026-12-28-188de37b.json" >"$pin/health.json"
printf '%s  %s\n' 483d3cfda493ff41da5b7c175cd14c5d52150851f264facebbae0b2641cb27d0 "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '6fb5518e1c5211202509b29391f269008fdcd3ed0fc7ee1c7b3e80c020c78a81  -'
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
28d2708aedce73694fdb91b124c047882c9d75c7412ec2a97118b2eedfee729e  candidate.tar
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
assert old["job_id"] == "p1-mobile-roster-replay-2026-12-28-d10394d7" and old["candidate"] == parent == base
assert old["parent"] == old["bundle_base"] == "1eef06d996e81bc9bca5e29d824e6cdf1c6f3945" and old["bundle_ref"] == "refs/heads/codex/mobile-roster-replay-20261228"
assert old["task_sha"] == "6bab55823482f197ea49678788399532eed05b6b" and old["card_sha256"] == old["task_sha256"] == "5d44937369cdaf8f34e2bfed7a494d3211bed38e3ecf2272f526ea4c1a3e451a"
assert old["bundle_sha256"] == "cacf574eeb2e50f16b4be9228ebda379c9e7a55df2008786ebffcf09aba02eb2" and old["candidate_tar_sha256"] == "6fb5518e1c5211202509b29391f269008fdcd3ed0fc7ee1c7b3e80c020c78a81"
assert old["parent_tar_sha256"] == "6732a09a2e11210458c46e6341d278280e862ae2f2715f31323f60fda7b5e8b5"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["inputs"]["files"]["baseline.tar.gz"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert old["health_report_sha"] == "1482222fdb7e8f9d8f278783775884e82c90fc9e" and old["health_report_json_sha256"] == digest("health.json")
assert old["prior_report_sha"] == "d66ab4f5ac9d7789b2a3d32ef87d8443ca4390e9" and old["prior_task_sha"] == "a29bf105cbdc93d232a1e8e13069614ff8bcc682"
assert old["apply_report_sha"] == "4d00baffc5e94696930fe5e2e09e3b487f567aeb" and old["apply_task_sha"] == "8bcfd96094c651d45c96c070184ab0d9d4c19ffd"
assert old["status"] == old["outcomes"]["HISTORY"] == old["outcomes"]["CONTRACTS"] == "PASS"
assert old["outcomes"]["TRACE"] == old["outcomes"]["TRACE_JOURNAL"] == old["outcomes"]["REPLAY"] == "PASS"
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["install_possible"] is False and old["contracts"]["passed"] == 372
assert old["artifacts"]["contracts_xml"] == "cf5ed3af9f46ecdc68bdb086bf936b6ff2d1b3be614f3ef029f8fc584dab7eeb"
assert old["artifacts"]["history_result"] == "f7ae47938f8d9fa543dda97ba4f9c4457d4fb90743c25b84251262b610b15755"
assert old["artifacts"]["trace_result"] == "006549924b8d562743da41f108da06ebd610434173603027244da37eafba135d"
assert old["history"]["counts"]["records"] == 314 and old["history"]["counts"]["apply_sources"]["rating_rebalance_apply"] == {"api": 1}
assert old["trace"]["start_fresh_check"] is False and old["trace"]["profile_activity"]["longest_s"] == 43.015
assert old["trace"]["roster_transitions"] == [dict(from_us=396682657, to_us=404810743, added={"unmeasured": 1},
    added_from_spares=1, removed={"alive": 1}, retained={"alive": 4}, removed_to_spares=1, next_complete={"unmeasured": 1})]
assert old["analysis"]["trace_transition"]["source"] == "NOT_ESTABLISHED"
health = json.loads(read("health.json"))
assert health["status"] == health["outcomes"]["HOST_READY"] == "BLOCKED"
assert health["observation"]["profile_activity"]["longest_s"] == 190.021
assert health["observation"]["reason"] == "XGW_MEMBERS_CHANGED" and health["observation"]["elapsed_s"] == 670.02
assert health["observation"]["last"]["members"] == dict(alive=4, dead=0, unmeasured=1)
assert health["readiness"]["executed"] is False and health["transition_s"] is None
tree = json.loads(read("tree.json"))
assert old["tree_sha256"] == "cf789d2a24969e317152d8653920c6cd7d49ed81903fbb4f6774fe46ca1497ee"
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=79)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-r2-spare-swap-2026-12-28-3dbb8280", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="6fb5518e1c5211202509b29391f269008fdcd3ed0fc7ee1c7b3e80c020c78a81", prior_report_sha="f5fa701d3cc3e2ca9fb63f9c6dc26f5c88ad11eb", prior_task_sha="6bab55823482f197ea49678788399532eed05b6b",
    prior_report_md_sha256="04612badc2e2f0c14663691e42fe9011f5e558316b4754f77d25d48c84a9e85b", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="1482222fdb7e8f9d8f278783775884e82c90fc9e", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. Относительно родителя изменены только наблюдатель и его тесты. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к наблюдению.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта f5fa701d, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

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
    copy_input "$PRIOR_XML" prior.xml cf5ed3af9f46ecdc68bdb086bf936b6ff2d1b3be614f3ef029f8fc584dab7eeb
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
assert len(cases) == 383 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 126, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 34,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
added = {name for name in cases if "test_release_health_watch::test_stable_roster_" in name}
assert len(added) == 11
print("SPARE_SWAP=PASS", sorted(added))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 372 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - added
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=372/372")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны 383/383, успешно сверенные входы и оба архива. Проверьте 126 случаев наблюдения и 34 случая журнала. Укажите результаты всех 11 новых случаев test_stable_roster_, включая четыре параметра отказа. Если передан XML успешного прогона f5fa701d, все 372 прежних имени и исхода должны совпасть. При ошибке сохраните первое свидетельство и перейдите к D.

## C. Наблюдение за профилями и отдельный преддопуск

Запустите весь блок C одной командой в графической сессии владельца с обычными HOME и XDG. Сразу после проверки результата наблюдения команда запускает отдельный строгий преддопуск. Не делайте пауз между этапами. При RC, отличном от 0, либо при отсутствии свежего complete HEALTHY 5/5 idle сохраните данные, пропустите преддопуск и перейдите к D. При XGW_PROFILE_QUIET_TIMEOUT укажите, какие состояния наблюдались и сколько чтений пришлось на занятые сборки. Не повторяйте ожидание. Сохраните агрегаты checkpoint_failures и events.

Сначала проверьте наличие естественного периода покоя. После успеха наблюдения запустите строгий преддопуск с нуля. Каждая проверка требует собственных непрерывных 300 с. Срок строгого окна 1800 с, интервал опроса 10 с. Внешний тайм-аут 35 минут учитывает подготовку архивов и сохранение диагностики после отказа. Он не продлевает измерение. При достижении 1800 с без результата измерения сохраняйте BLOCKED.

Запустите --wait-for-stable-roster один раз. Пассивное наблюдение длится до 90 минут с шагом 10 с. При недоступности участника, явном alive=null, изменении времени состояния, занятой сборке, увеличении счётчика сборок или смене профиля начните отсчёт заново. Отсчёт начинается с первого нового завершённого измерения после последнего прерывания. Промежуточный снимок и повтор той же метки времени не засчитываются. При DEGRADED с недоступным участником дождитесь восстановления. При обмене один к одному разрешён только новый отсчёт в пассивном наблюдении. Новый участник должен быть среди запасных на предыдущем чтении, а выбывший должен стать запасным. Зафиксируйте roster_resets и last_roster_reset_s. Отсчёт начинается с нового complete после обмена и восстановления полного состава. Другая смена состава, смена процесса, нарушения времени, неизвестные поля, смена режима или другой отказ останавливают наблюдение. Любая смена состава в строгой проверке по-прежнему останавливает её. Для отдельного преддопуска нужен новый complete со всеми пятью участниками в HEALTHY и idle после непрерывных 300 с без изменений. Время наблюдения не засчитывается в преддопуск.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-r2-spare-swap.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
mkdir -m 700 "$pin/observe"
observe_rc=0
date -u +%FT%TZ >"$pin/observe/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 15s 92m /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --rotation-journal --wait-for-stable-roster >"$pin/observe/result.json" 2>"$pin/observe/read.log" || observe_rc=$?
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
activity = observed["profile_activity"]
resets, last_reset = observed["roster_resets"], observed["last_roster_reset_s"]
assert type(resets) is int and 0 <= resets <= len(observed["samples"])
assert (resets == 0) == (last_reset is None)
if sys.argv[2] == "0" and resets:
    assert observed["last"]["elapsed_s"] - last_reset >= 300
assert observed["profile_quiet_limit_s"] == 5400 and len(observed["samples"]) <= 541
assert activity["required_s"] == 300 and activity["samples"] <= len(observed["samples"])
assert 0 <= activity["current_s"] <= activity["longest_s"] <= 5400
assert activity["changes"].keys() <= {"members", "spares"}
assert activity["unavailable_complete_reads"] <= observed["completed"]
assert activity["unavailable_with_profile_changes"] <= min(
    activity["unavailable_distinct"], activity["distinct"]["members"])
for role in ("members", "spares"):
    assert 0 <= activity["distinct"][role] <= activity["changes"].get(role, 0)
if observed["status"] == "OBSERVED":
    assert activity["current_s"] >= 300 and activity["samples"] == len(observed["samples"])
if observed["status"] == "OBSERVED":
    assert observed["start_fresh_check"] is True and len(observed["samples"]) >= 2
    assert observed["last"]["kind"] == "complete" and observed["last"] == observed["last_complete"]
    assert observed["last"]["rotation"]["assembly_state"] == "idle"
    assert observed["last"]["elapsed_s"] <= 5400
    assert observed["last"]["members"]["alive"] == 5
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
assert observation["last"]["members"] == dict(alive=5, dead=0, unmeasured=0)
assert observation["last"]["kind"] == "complete" and not observation["last"]["issues"]
assert observation["profile_activity"]["current_s"] >= 300
assert observation["last"]["state"] == "HEALTHY" and observation["last"]["rotation"]["assembly_state"] == "idle"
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
    --strict-window --mobile-group --wait-for-idle-window --wait-for-fresh-members --follow-member-failure >"$pin/ready/result.json" 2>"$pin/ready/read.log" || rc=$?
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
if "member_followup" in data:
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
    assert data["snapshot"]["ready"] and data["snapshot"]["members"]["alive"] == 5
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

Один запуск строгого преддопуска до 30 минут. При отказе участника в checks помощник отдельно наблюдает до 120 с за ближайшим завершённым измерением того же процесса. Сохраните исходные коды отказа и снимок. Дополнительные чтения не меняют RC=3 и не открывают окно заново. При отказе в complete дополнительное наблюдение не требуется. При queued, building, ready или явном alive=null у участника обнуляются оба интервала и число зачтённых завершённых измерений. Начните отсчёт с первого нового завершённого измерения всех участников в idle. Повтор той же метки health_observed и промежуточные записи не увеличивают зачёт. При одновременной сборке и пропуске учитываются оба чтения, сброс относится к сборке. Недоступность, отсутствующее поле alive, неверный тип, неизвестная сборка, смена состава или процесса, устаревшие данные и разрыв измерений блокируют проход. При отсутствии непрерывного окна сохраните RC=3. Не запускайте проверку повторно ради PASS.

* RC=0 допускает HOST_READY=PASS только после проверки JSON, совпадения двух архивов, 636/636 файлов базы, 10/10 юнитов, пакета, команды запуска и ярлыков, актуального процесса, двух наблюдений systemd и стабильного HEALTHY минимум 300 с. Проверьте 37 отличий установленного дерева с кандидатом. Из 38 файлов архива только README.md не входит в /opt. Отдельно укажите фактические числа. Несовпадение или неполный результат блокируют обновление.
* RC=3 означает штатную блокировку. Перечислите коды blocked_by. Укажите число ожидающих перечитывания юнитов до и после, состояние systemd_recheck, reload_pending_only и отдельно health_window. Если единственный код SYSTEMD_RELOAD_PENDING, для следующего шага требуется отдельное решение владельца. При других причинах сначала разберите их. Без действий с systemd в этом задании.
* RC=2, тайм-аут, сбой окружения или несовместимый JSON не подтверждают готовность. Для недоступных данных укажите BLOCKED и первую обезличенную причину, для ошибки кода или противоречивых данных FAIL. Оценивайте результаты диагностики и фактическую готовность раздельно.
* Запишите интервал в UTC, длительность, число завершённых проверок, повторов и промежуточных записей, оба временных интервала и причину остановки. Укажите числа живых, недоступных и неизмеренных участников, состояние демона и ярлыков без адресов и идентификаторов. Проверку необходимо повторить непосредственно перед согласованным обновлением.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-r2-spare-swap-2026-12-28-3dbb8280.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-r2-spare-swap-2026-12-28-3dbb8280 <<'PY'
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
if (pin / "transition.log").is_file():
    transition = (pin / "transition.log").read_bytes()
    assert data["artifacts"]["transition_log"] == hashlib.sha256(transition).hexdigest()
    assert transition.decode().strip() == f"TRANSITION seconds={data['transition_s']}"
    assert type(data["transition_s"]) is int and data["transition_s"] >= 0
if data["outcomes"]["HOST_READY"] == "PASS":
    assert (pin / "transition.log").is_file()
    assert data["outcomes"]["OVERALL"] == "PASS" and data["outcomes"]["READINESS"] == "PASS"
    assert data["contracts"]["passed"] == data["contracts"]["tests"] == 383
    obs = json.loads((pin / "observe/result.json").read_bytes())
    for key in ("roster_resets", "last_roster_reset_s"):
        assert data["observation"][key] == obs[key]
    assert data["observation"]["start_fresh_check"] is True and data["readiness"]["rc"] == 0
    assert data["outcomes"]["OBSERVATION"] in ("PASS", "OBSERVED")
    assert data["outcomes"]["PRIOR_XML"] in ("PASS", "NOT_AVAILABLE")
    assert data["outcomes"]["APPLY"] == "SKIPPED" and data["outcomes"]["HOST_SUDO"] == "SKIPPED"
    assert data["install_possible"] is True
    assert files["candidate.tar.gz"] == data["archive_sha256"]
    assert files["baseline.tar.gz"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
    assert data["artifacts"]["contracts_xml"] == hashlib.sha256((pin / "contracts.xml").read_bytes()).hexdigest()
    for name, path in (("ready_result", "ready/result.json"), ("observation_result", "observe/result.json")):
        assert data["artifacts"][name] == hashlib.sha256((pin / path).read_bytes()).hexdigest()
print("REPORT_PINS=PASS")
PY
~~~

Для каждого обязательного этапа укажите PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, OBSERVATION, READINESS, HOST_READY и OVERALL. Передайте observation с roster_resets, last_roster_reset_s, статусом, длительностью, profile_quiet_limit_s, profile_activity, start_fresh_check, числами чтений, completed_states, completed_decisions, events, checkpoint_failures, blockers, last и last_complete. Передайте число завершённых снимков с отказом, число разных недоступных участников и пересечение со сменой профилей. Укажите статус журнала, счётчики сборки, ротации и apply_sources по доступным данным. SHA-256 исходного observe/result.json укажите в artifacts.observation_result. Не публикуйте всю временную ленту. Передайте число сборок, число изменений и разных серверов по каждой роли, сбросы, текущую и максимальную длительность периода покоя. Передайте все группы, число прежних и новых случаев, фактический RC сравнения, контрольные суммы JUnit и источников. Укажите в transition_s разность между ready/start и observe/end в целых секундах. Сохраните SHA-256 transition.log в artifacts.transition_log. Если строгая проверка не началась, укажите transition_s=null. В artifacts.ready_result укажите SHA-256 исходного ready/result.json. В readiness передайте длительность, обе шкалы времени, health_window.busy_reads, idle_resets, unmeasured_reads, measurement_resets, longest_idle_s, completed, checkpoints, repeated и причину остановки. Укажите состав, состояние и свежесть последнего снимка, обе проверки systemd, дерево установки, комплект и ярлыки. Если есть member_followup, передайте его в readiness без замены исходного снимка. Укажите статус, причину, число чтений, длительность, состояние и решение на ближайшем complete, checkpoint_failures и measurement. Значение same означает ту же метку измерения, new означает более позднюю. Сохраните исходный BLOCKED даже при восстановлении участника. Если раздел отсутствует, укажите, почему он не потребовался. Если преддопуск пропущен, сохраните доступные результаты наблюдения и отметьте пропущенные фазы. Если условия не выполнены, установите BLOCKED или FAIL по фактической причине. При полном PASS с HOST_READY=PASS отметьте install_possible=true. Для всех прочих исходов укажите install_possible=false. Здесь APPLY=SKIPPED и HOST_SUDO=SKIPPED. При полном PASS опубликуйте отчёт, получите его SHA и сразу переходите к p1-mobile-apply-r13-2026-12-28-3dbb8280 по APPLY_TASK_SHA и APPLY_TASK_SHA256 из NEXT_STEP. Сохраните каталог pin для установки. При BLOCKED или FAIL остановитесь до применения. Невыполненную установку не запускайте отдельным заданием.

Для этого отчёта укажите APPLY=SKIPPED, HOST_SUDO=SKIPPED, PRIORITY_CHANGE=SKIPPED, HOST_RELOAD=SKIPPED, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Установку и её результат оформляйте только по следующему ТЗ. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните весь каталог pin до завершения установки или отчёта о блокировке.
