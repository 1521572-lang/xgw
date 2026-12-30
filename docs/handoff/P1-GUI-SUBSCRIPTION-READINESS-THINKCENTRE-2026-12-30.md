# ThinkCentre · P1 · Преддопуск R4 на установленном R2

**Flash · задание `p1-gui-subscription-readiness-2026-12-30-aae69cd1` · 30 декабря 2026 года.**

[Отчёт стенда R4](https://github.com/1521572-lang/xgw/blob/a82f35739424fd4d6124d263b64513a6af682696/docs/reports/p1-gui-subscription-rollback-2026-12-29-bd7db509.md) подтвердил чистую установку, обновление и два способа возврата в одноразовой VM, включая 11 отказов неполной поставки. В фазах FRESH и UPGRADE вторая подписка сохраняется в каталоге при нуле ответов. На рабочем ThinkCentre остаётся R2. Задача — проверить соответствие установленной базы и готовность к отдельному решению владельца. Ранее на R2 строгую проверку R3 остановила недоступность одного участника на 240-й секунде. Используйте свежие измерения. Этот результат R3 не переносится на R4.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Контракты в приватном временном дереве с отдельным XGW_ROOT. На рабочем шлюзе разрешено только чтение файлов установки, ярлыков, снимка состояния, свойств systemd и ограниченных счётчиков журнала xgw.service через штатные помощники. Без sudo, без чтения БД, подписок, конфигураций и резервных копий. Не запускать GUI, запросы панели, дополнительные пробы, сборку, CI, перезапуск, установку, откат, слияние или выпуск. Разрешение на R2 использовано. Результат проверки R4 передайте владельцу для отдельного решения. Не считывать каталог подписок и config.toml. Не восстанавливать ранее убранный источник. Кандидат содержит только помощник проверки и контракты. Никаких изменений файлов установки, настроек, состояния служб и сетевых правил.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `aae69cd148c6dd0e71151812dfbb5b9e71209e9d` |
| Родитель и основа | `bd7db5096bd5e89d73625d618e2bc06cd36da648` |
| Ref | `refs/heads/codex/gui-subscription-readiness-20261230` |
| SHA-256 бандла | `777a48545ed24c791b8ea3400983d8e122396e7ef38ec46d20b378e789fcf819` |
| candidate.tar | `d1fc6c9f69221ea4c77bc493f2a135de03cff25b343692727d5a99d0eef872d4` |
| parent.tar | `54bc7f71b33dcc5d1afce94c2ff0f91b6f2f92eaeca35a5033b37cb77fa35dd3` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R4 · 2 232 428 байта | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R4 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| SHA-256 sidecar R4 | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| Отчёт стенда R4 | `a82f35739424fd4d6124d263b64513a6af682696` |
| Qt R2 → R4 → R2 в VM | `0ca812dfc4852181 → 8a10ed936a9ecde5 → 0ca812dfc4852181` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=aae69cd148c6dd0e71151812dfbb5b9e71209e9d
parent=bd7db5096bd5e89d73625d618e2bc06cd36da648
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/gui-subscription-readiness-20261230
card=docs/handoff/P1-GUI-SUBSCRIPTION-READINESS-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-gui-subscription-readiness.bundle
pin=$(mktemp -d /var/tmp/xgw-r4-readiness.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-gui-subscription-readiness-2026-12-30-aae69cd1' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-gui-subscription-readiness-2026-12-30-aae69cd1.{md,json})"
test "$(git rev-parse "$task^")" = a82f35739424fd4d6124d263b64513a6af682696
test "$(git rev-parse "$task^^")" = 62b24c77eebaccbec80c3b6b392a25c4a95211be
test "$(git rev-parse "$task^^^")" = 25b5372b0ab3b7e41d6dfc47321ca3ce1dc6a9cb
test "$(git rev-parse "$task^^^^")" = 99d9505f82e682fe6cce13f351123fb663d3987c
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "25b5372b0ab3b7e41d6dfc47321ca3ce1dc6a9cb:docs/handoff/P1-GUI-SUBSCRIPTION-ROLLBACK-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '478892d23eee9cfd6daa2c46ea66144e4b5b107ed0d9d639b8b3c35f73fecb58  -'
git show "25b5372b0ab3b7e41d6dfc47321ca3ce1dc6a9cb:docs/handoff/artifacts/xgw-p1-gui-subscription-rollback.bundle" | sha256sum | grep -Fx '8d60a4d796096fb4130eb65d7e4391c77dd1585aec9e6172e3266e4d496c22a1  -'
git show "a82f35739424fd4d6124d263b64513a6af682696:docs/reports/p1-gui-subscription-rollback-2026-12-29-bd7db509.md" | sha256sum | grep -Fx '5a49036d43e45b85d267d190e41568908c51972518c356842e796ddf88acd6ef  -'
git show "a82f35739424fd4d6124d263b64513a6af682696:docs/reports/p1-gui-subscription-rollback-2026-12-29-bd7db509.json" | sha256sum | grep -Fx 'f166a1f45ecbb721fe2ebb6a256fd3603e01bee30f43eae9aa2681dba7057382  -'
git show "dc81c79ad66f71202f291575f4f9d70c490d79c3:docs/handoff/P1-GUI-SUBSCRIPTION-ARCHIVE-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b8b6cff16dbd75799353b580939b0d272069cf6bc282227b09e1ed475cbb3248  -'
git show "99d9505f82e682fe6cce13f351123fb663d3987c:docs/reports/p1-gui-subscription-archive-2026-12-29-ac5ce458.md" | sha256sum | grep -Fx 'e6a842d38e0c6b1962508f2dc9036187564beedc708ad74fa9a11c85267b6adb  -'
git show "99d9505f82e682fe6cce13f351123fb663d3987c:docs/reports/p1-gui-subscription-archive-2026-12-29-ac5ce458.json" | sha256sum | grep -Fx '52f0db1b91fd16184c835c97573df2dacffce529f687108403ea69d09d7900b3  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git show "1eaccffc3ac13e3a36cd281ef46d6ffe2a1afcf9:docs/reports/p1-mobile-r3-readiness-2026-12-29-58dd987f.json" | sha256sum | grep -Fx '2231aa63dbab64477b3ca4fe4d3382014e2e581cf7c04eaecc1050c3b4218ba5  -'
git show "0ad335e318495d2b8776302b88cd7be9aed6336e:docs/reports/p1-mobile-r3-prepare-history-fix-2026-12-29-353ab8c6.json" | sha256sum | grep -Fx '1200fe68201caf6c5127a3f40676fe5a44233c5f53b4b15e978903c7ef39ae94  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t107')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t47')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_archive_window_readiness.py\ntests/test_release_window_archives.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
777a48545ed24c791b8ea3400983d8e122396e7ef38ec46d20b378e789fcf819  code.bundle
d1fc6c9f69221ea4c77bc493f2a135de03cff25b343692727d5a99d0eef872d4  candidate.tar
54bc7f71b33dcc5d1afce94c2ff0f91b6f2f92eaeca35a5033b37cb77fa35dd3  parent.tar
8457be56adcd004c6b73fdcc88f852af54bff58891072e788aed161946a2e4fb  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
PINS
~~~

Сверьте возврат к R2 по отчёту стенда и семь изменений относительно исходной установки. В новом коммите поставка R4 идентична принятой. Заменены только помощник проверки и файл его контрактов. Снимки состояния R3 и отпечаток R3 не подходят для приёмки R4.

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R4_ARCHIVE для тех же архивов, что приняты в VM. Для XML из принятого прогона 353ab8c6 укажите PRIOR_XML или оставьте переменную пустой и запишите NOT_AVAILABLE. Используйте готовый TEST_PY. При отсутствии архивов выполняйте только контракты, остальные стадии BLOCKED.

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
copy_input "${XGW_R4_ARCHIVE:-}" candidate.tar.gz d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml e3c9967aa013f01da3012291601759c2e84ee738e8d9810604928aca484738b2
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
assert len(cases) == 480 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 167, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 43,
    "test_release_window_archives": 51, "test_release_backup_window": 18,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 21 and all("test_release_window_archives" in name for name in mobile)
added = {name for name in cases if
         "test_release_window_archives::test_subscription_picker_requires_exact_r2_to_r4_transition" in name}
assert len(added) == 18
assert sum("test_mobile_status_requires_exact_r2_to_r3_transition" in name for name in cases) == 11
print("SUBSCRIPTION_PICKER=PASS", sorted(added))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 462 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - added
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=462/462")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~


До C требуются 480/480. В восьми модулях прежние 462 случая дополнены 18 проверками новой пары. Прогон должен отклонить неправильную основу, посторонний архив, совмещение режимов, подмену одного из семи путей с сохранением числа файлов, одиночную правку R3, частичную установку, отсутствие комплекта и прочие нарушения. Существующая блокировка при недоступном участнике сохраняется. Сравните наборы с предыдущим XML, если он доступен. Для контрактов разрешены только фикстуры.

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2231692
test "$(stat -c %s "$pin/input/candidate.tar.gz")" = 2232428
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
mapfile -t delta <"$pin/input/delta"
test "${#delta[@]}" = 7
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/baseline.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$pin/input/candidate.tar.gz" --sha256 d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee \
    --source "$pin/candidate" "${delta[@]}" | tee "$pin/DELTA-R2-R4.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=7' "$pin/DELTA-R2-R4.log"
sha256sum "$pin/DELTA-R2-R4.log"
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src \
    TMPDIR="$pin/contract-tmp" /usr/bin/python3 -B -P - "$pin/input" <<'PY' | tee "$pin/pair.log"
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from docs.helpers import release_archive_window_readiness as check
from docs.helpers.release_native_audit import MOBILE_REHEARSAL

source = Path(sys.argv[1])
with TemporaryDirectory() as work:
    old, new = Path(work) / "old", Path(work) / "new"
    old.mkdir()
    new.mkdir()
    check.prepare_archive(source / "baseline.tar.gz", MOBILE_REHEARSAL, old)
    check.prepare_archive(source / "candidate.tar.gz", check.SUBSCRIPTION_PICKER_SHA256, new)
    check.check_archive_changes(old / "xgw", new / "xgw", check.SUBSCRIPTION_PICKER_CHANGES,
                                "subscription")
    assert len(check.SUBSCRIPTION_PICKER_CHANGES) == 7
    print("PAIR_LAYOUT=PASS FILES=636 UNCHANGED=629 CHANGED=7")
PY
grep -Fx 'PAIR_LAYOUT=PASS FILES=636 UNCHANGED=629 CHANGED=7' "$pin/pair.log"
printf '%s\n' PAIR_LAYOUT=PASS >"$pin/pair.pass"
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

До C проверьте PIN=PASS, TARGET_HEADS=MATCH, INPUTS=PASS, CONTRACTS=PASS, DELTA_R2=PASS и PAIR_LAYOUT=PASS. На установленном R2 разрешено одно пассивное наблюдение. При отсутствии прав чтения остановитесь с BLOCKED. Запустите C одним блоком в графической сессии владельца с обычными HOME и XDG. Сначала один проход наблюдения до 90 минут с шагом 10 с. Учитывайте изменения состава и профилей на каждом чтении. При подтверждённом обмене один к одному начните отсчёт заново после свежего complete. При неподтверждённой смене остановитесь. При DEGRADED с недоступным участником дождитесь восстановления. Сохраните swap_attempts, roster_resets, last_roster_reset_s, checkpoint_failures, events, журнал и максимум покоя. Укажите состав по фактическим участникам в последнем complete и в последнем чтении. Запрещено публиковать идентификаторы участников.

Только после непрерывных 300 с покоя и свежего complete HEALTHY со всеми измеренными живыми участниками и idle запустите отдельный строгий преддопуск с нуля. В строгом окне обязательны 300 с непрерывного HEALTHY с полным набором измерений в пределах 1800 с. При занятой сборке или явном alive=null начните отсчёт заново. Смена участников, недоступность, смена процесса и разрыв измерений блокируют окно. Сохраните результат первого прохода. При отказе на checkpoint допустимо только предусмотренное помощником наблюдение за ближайшим complete, оно не меняет блокировку.

~~~bash
set -euo pipefail
umask 077
grep -Fx PAIR_LAYOUT=PASS "$pin/pair.pass"
[[ $EUID != 0 && $pin = /var/tmp/xgw-r4-readiness.* ]]
cd "$pin/candidate"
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
assert observation["profile_activity"]["current_s"] >= 300
assert len(observation["swap_attempts"]) == observation["roster_resets"]
assert all(entry["paired"] for entry in observation["swap_attempts"])
assert observation["last"]["state"] == "HEALTHY" and observation["last"]["rotation"]["assembly_state"] == "idle"
PY
test ! -e "$pin/ready"
base=2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
new=d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
[[ $(stat -c %s "$pin/input/baseline.tar.gz") = 2231692 ]]
[[ $(stat -c %s "$pin/input/candidate.tar.gz") = 2232428 ]]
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
    --strict-window --subscription-picker --wait-for-idle-window --wait-for-fresh-members --follow-member-failure >"$pin/ready/result.json" 2>"$pin/ready/read.log" || rc=$?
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
    assert data["snapshot"]["ready"] and data["snapshot"]["members"]["alive"] > 0
    assert data["snapshot"]["members"]["dead"] == data["snapshot"]["members"]["unmeasured"] == 0
    assert data["snapshot"]["rotation"]["assembly_state"] == "idle"
    assert data["systemd"]["confirmed"] == data["systemd_recheck"]["second"]["confirmed"] == 5
    assert data["session_desktop_entrypoint"]["state"] == "MATCH"
    assert all(value == "MATCH" for value in data["desktop_entrypoints"].values())
    assert data["installed"]["state"] == "BASELINE"
    assert data["installed"]["expected"] == data["installed"]["matched_baseline"] == 636
    assert data["installed"]["code_only"] is False
    assert data["installed"]["changed"] == 7 and data["installed"]["matched_candidate"] == 629
    assert all(data["installed"][k] == 0 for k in ("missing", "extra", "drift"))
    assert data["registered_units"]["expected"] == data["registered_units"]["matched"] == 10
    assert data["systemd"]["checked"] == data["systemd_recheck"]["second"]["checked"] == 5
    assert data["release_bundle"]["source"] == "VALID"
    assert data["release_bundle"]["target"] == "MATCH" and data["release_bundle"]["version"] == "1.0.9"
print("WINDOW_CHECK=" + gate["state"], "RELOAD_ONLY=" + str(gate["reload_pending_only"]))
PY
fi
~~~

Укажите время перехода между проверками. Сопоставьте итоговые числа из members, фактическое число ответов, а также начало и конец каждого окна. Разницу со сводными nodes на R2 запишите отдельно. При расхождении отметьте смену состава и HOST_READY=BLOCKED. При отсутствии полного измеренного состава сохраните блокировку. Для допуска обязательны 636/636 файлов R2, 629 совпадений с R4, семь изменений по сверенной дельте, code_only=false из-за четырёх модулей рабочего стола, 10/10 юнитов, два стабильных чтения systemd 5/5, совпадение комплекта и ярлыков. В случае RC=3 перечислите blocked_by и состояние reload_pending_only. При RC=2, тайм-ауте или ошибке входов укажите первый сбой. Не повторяйте ожидание.

## D. Отчёт и передача результата

Опубликуйте `docs/reports/p1-gui-subscription-readiness-2026-12-30-aae69cd1.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, DELTA_R2, PAIR_LAYOUT, LIVE_COUNTS, OBSERVATION, READINESS, HOST_READY и OVERALL укажите исход и первую причину отказа. Для наблюдения сохраните обезличенные записи обменов, число живых, мёртвых и неизмеренных участников, количество запасных, длительности, повторы, промежуточные записи, сбросы и период покоя. Укажите SHA-256 sources.sha256, contracts.xml и обоих журналов дельты и пары, два архивных хеша, состав дельты и все числовые поля installed. Для преддопуска укажите все поля health_window, window_check, systemd_recheck и результат сравнения установленного дерева. Укажите APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Даже при HOST_READY=PASS завершите задание после отчёта. Для установки R4 понадобятся отдельное согласование владельца, новая проверка непосредственно перед применением, проверенная копия и возможность возврата к R2. Не публикуйте приватные пути, снимки, сырые журналы, XML, настройки и идентификаторы. Для отчёта достаточно обезличенных чисел. DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED. Отклонение строгой проверки фиксируйте как BLOCKED, включая причину. Полное наблюдение и строгая проверка относятся к одной попытке. При смене состава между ними проставьте HOST_READY=BLOCKED.
