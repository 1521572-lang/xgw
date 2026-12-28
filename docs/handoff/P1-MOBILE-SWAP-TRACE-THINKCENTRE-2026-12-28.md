# ThinkCentre · P1 · Смена состава на промежуточном снимке

**Flash · задание `p1-mobile-swap-trace-2026-12-28-6942e697` · 28 декабря 2026 года.**

[Преддопуск R13](https://github.com/1521572-lang/xgw/blob/9d299a95097ed765658841fca7f0f0f556838908/docs/reports/p1-mobile-r2-spare-swap-2026-12-28-3dbb8280.md) завершился BLOCKED через 4930,01 с. Первые два обмена с запасными сбросили отсчёт. На следующей смене состава в checkpoint проверка остановилась. Последний complete и сам checkpoint показывали HEALTHY 5/5. В момент остановки сборка шла, подтверждённого обмена один к одному не было. Поэтому связанное ТЗ установки a55bfe64 закрыто до начала применения.

Восстановите историю этого интервала по журналу. Отдельно в новом наблюдении проверьте историю смены состава между любыми соседними чтениями и на ближайшем complete. Различайте смену между завершёнными снимками и изменение только в checkpoint или repeat. При отсутствии обмена за время наблюдения зафиксируйте этот факт.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/6942e697c6fc955dfa88f25457f445d58a675ecc) | `6942e697c6fc955dfa88f25457f445d58a675ecc` |
| Родитель и основа бандла | `3dbb82805e4528d9b90c91a9c50a002ff25ec60e` |
| Ref | `refs/heads/codex/mobile-swap-trace-20261228` |
| SHA-256 бандла | `44c32a5362133f52ccfc8bc628e57138535446a744ecb669ca9fd88eba06b095` |
| candidate.tar | `119b896280d2bce057d34818b9d014ead4ed50e665326ab3ad5cef081acf5f75` |
| parent.tar | `28d2708aedce73694fdb91b124c047882c9d75c7412ec2a97118b2eedfee729e` |
| Отчёт и ТЗ комплекта проверок | `9d299a95097ed765658841fca7f0f0f556838908` / `68049e426378b3c7aeef33a6992b1790d51c6ff3` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Контрольный JUnit | `8b9b50b101b8948fd118c2c6737a5060a28b0d418632266c6ef36b2514788115` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Разрешены чтение Git, локальные тесты с подменами, один подсчёт истории за прошедший интервал, отдельное чтение его последних 900 с и одно пассивное наблюдение за состоянием xgw.service через штатный помощник с ограниченным чтением его журнала. Без чтения конфигураций, БД, подписок, внешних проб, изменений шлюза, преддопуска, установки, отката, управления службами, сборки архива, выпуска, CI и слияния. Идентификаторы, тексты сообщений, имена, адреса и пути не публикуйте. Разрешение на R2 сохраняется для отдельной успешной приёмки.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=6942e697c6fc955dfa88f25457f445d58a675ecc
parent=3dbb82805e4528d9b90c91a9c50a002ff25ec60e
base=3dbb82805e4528d9b90c91a9c50a002ff25ec60e
ref=refs/heads/codex/mobile-swap-trace-20261228
prev=9d299a95097ed765658841fca7f0f0f556838908
prior=68049e426378b3c7aeef33a6992b1790d51c6ff3
pair=docs/reports/p1-mobile-r2-spare-swap-2026-12-28-3dbb8280
card=docs/handoff/P1-MOBILE-SWAP-TRACE-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-swap-trace.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-swap-trace.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 220ac9a376f4a15909b1ac5e948bb5c55483b8df
test "$(git rev-parse "$prev^^")" = a55bfe641845c849bf7e26594dc583fdfc1e31e2
test "$(git rev-parse "$prev^^^")" = "$prior"
test "$(git rev-parse "$prior^")" = f5fa701d3cc3e2ca9fb63f9c6dc26f5c88ad11eb
git merge-base --is-ancestor "$prev" "$task"
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$task" -- "$bundle")" = "$task"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-R2-SPARE-SWAP-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx 'e6f57d89fc2df7fdf1ba1ce3bfd6648464312f4c9941559ba9568968b0ac6619  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-mobile-spare-swap.bundle" | sha256sum | grep -Fx '48fec2094eea0532ad77bdb50636e0511405f15687a89b6fa2fa1a7156a87f23  -'
git show "a55bfe641845c849bf7e26594dc583fdfc1e31e2:docs/handoff/P1-MOBILE-APPLY-R13-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '69fa3f6a72eb98e21a6562b9b21448c0364d1cae6a5ad2898ee99aa673d0b7f8  -'
git show "f5fa701d3cc3e2ca9fb63f9c6dc26f5c88ad11eb:docs/reports/p1-mobile-roster-replay-2026-12-28-d10394d7.json" | sha256sum | grep -Fx '6421473b807755567fea15077305dc867cda0f12814638aba1b7db489ae12e41  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx 'a5876378d73b60f1aba169312ad479a4d9aea5796f2f1c5fe5e53aca4f104367  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
44c32a5362133f52ccfc8bc628e57138535446a744ecb669ca9fd88eba06b095  code.bundle
0329f2e8a35ffccc79383a594cd4a6c9ab46d3f37af3fb39a8ae45967f2f9b98  previous.json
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
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '28d2708aedce73694fdb91b124c047882c9d75c7412ec2a97118b2eedfee729e  -'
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
119b896280d2bce057d34818b9d014ead4ed50e665326ab3ad5cef081acf5f75  candidate.tar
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
assert old["job_id"] == "p1-mobile-r2-spare-swap-2026-12-28-3dbb8280" and old["candidate"] == parent == base
assert old["parent"] == old["bundle_base"] == "d10394d78ca37abf018820b0c554399057fa9229" and old["bundle_ref"] == "refs/heads/codex/mobile-spare-swap-20261228"
assert old["task_sha"] == "68049e426378b3c7aeef33a6992b1790d51c6ff3" and old["card_sha256"] == old["task_sha256"] == "e6f57d89fc2df7fdf1ba1ce3bfd6648464312f4c9941559ba9568968b0ac6619"
assert old["bundle_sha256"] == "48fec2094eea0532ad77bdb50636e0511405f15687a89b6fa2fa1a7156a87f23" and old["candidate_tar_sha256"] == "28d2708aedce73694fdb91b124c047882c9d75c7412ec2a97118b2eedfee729e"
assert old["parent_tar_sha256"] == "6fb5518e1c5211202509b29391f269008fdcd3ed0fc7ee1c7b3e80c020c78a81"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["inputs"]["files"]["baseline.tar.gz"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert old["health_report_sha"] == "1482222fdb7e8f9d8f278783775884e82c90fc9e" and old["health_report_json_sha256"] == digest("health.json")
assert old["prior_report_sha"] == "f5fa701d3cc3e2ca9fb63f9c6dc26f5c88ad11eb" and old["prior_task_sha"] == "6bab55823482f197ea49678788399532eed05b6b"
assert old["prior_report_json_sha256"] == "6421473b807755567fea15077305dc867cda0f12814638aba1b7db489ae12e41"
assert old["status"] == old["outcomes"]["HOST_READY"] == old["outcomes"]["OBSERVATION"] == "BLOCKED"
assert old["outcomes"]["READINESS"] == old["outcomes"]["APPLY"] == old["outcomes"]["HOST_SUDO"] == "SKIPPED"
assert old["install_possible"] is False and old["contracts"]["passed"] == 383
assert old["artifacts"]["contracts_xml"] == "8b9b50b101b8948fd118c2c6737a5060a28b0d418632266c6ef36b2514788115"
assert old["artifacts"]["observation_result"] == "83b90aa941588211d8857a600071d2ee9c64f0ee32f60bc2301f47c0b23773a9"
assert old["transition_s"] is None and old["readiness"]["executed"] is False
obs = old["observation"]
assert obs["started_utc"] == "2026-12-28T21:23:03Z" and obs["ended_utc"] == "2026-12-28T22:45:15Z"
assert obs["rc"] == 3 and obs["reason"] == "XGW_MEMBERS_CHANGED" and not obs["start_fresh_check"]
assert obs["elapsed_s"] == 4930.01 and obs["roster_resets"] == 2 and obs["last_roster_reset_s"] == 4280.01
assert obs["profile_activity"]["longest_s"] == 160.001 and obs["profile_activity"]["builds"] == 80
assert obs["last"]["kind"] == "checkpoint" and obs["last"]["rotation"]["assembly_state"] == "building"
assert obs["last_complete"]["kind"] == "complete" and obs["last_complete"]["rotation"]["assembly_state"] == "idle"
assert obs["last"]["members"] == obs["last_complete"]["members"] == dict(alive=5, dead=0, unmeasured=0)
health = json.loads(read("health.json"))
assert health["status"] == health["outcomes"]["HOST_READY"] == "BLOCKED"
assert health["observation"]["reason"] == "XGW_MEMBERS_CHANGED" and health["observation"]["elapsed_s"] == 670.02
assert health["readiness"]["executed"] is False and health["transition_s"] is None
tree = json.loads(read("tree.json"))
assert old["tree_sha256"] == "5c9e8898954566203f1b496ab601d891acf09f25f60a285f29587c7c1f44203f"
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=80)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-swap-trace-2026-12-28-6942e697", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="28d2708aedce73694fdb91b124c047882c9d75c7412ec2a97118b2eedfee729e", prior_report_sha="9d299a95097ed765658841fca7f0f0f556838908", prior_task_sha="68049e426378b3c7aeef33a6992b1790d51c6ff3",
    prior_report_md_sha256="a5876378d73b60f1aba169312ad479a4d9aea5796f2f1c5fe5e53aca4f104367", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="1482222fdb7e8f9d8f278783775884e82c90fc9e", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. Относительно родителя изменены только наблюдатель и его тесты. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к наблюдению.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта 9d299a95, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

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
    copy_input "$PRIOR_XML" prior.xml 8b9b50b101b8948fd118c2c6737a5060a28b0d418632266c6ef36b2514788115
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
assert len(cases) == 391 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 134, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 34,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
added = {name for name in cases if "test_release_health_watch::test_swap_trace_" in name}
assert len(added) == 8
print("SWAP_TRACE=PASS", sorted(added))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 383 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - added
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=383/383")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны 391/391, успешно сверенные входы и оба архива. Проверьте 134 случая наблюдения и 34 случая журнала. Укажите результаты всех восьми новых случаев test_swap_trace_, включая три параметра отказа. Если передан XML успешного прогона 9d299a95, все 383 прежних имени и исхода должны совпасть. При ошибке сохраните первое свидетельство и перейдите к D.

## C. История R13 и новое наблюдение

Запустите три блока отдельно после успешного B. При недоступном журнале сохраните RC и первую причину, затем выполните оставшиеся части. При нарушении целостности входов остановитесь. Каждый интервал читается один раз.

### C1. Профили и сборки за 4933 с

Сверьте события за 21:23:03–22:45:16 UTC 28 декабря 2026 года, включая секунду остановки наблюдения.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-swap-trace.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
mkdir -m 700 "$pin/profile"
start=$(date -u -d '2026-12-28T21:23:03Z' +%s)
end=$(date -u -d '2026-12-28T22:45:16Z' +%s)
test "$((end-start))" -eq 4933
rc=0
date -u +%FT%TZ >"$pin/profile/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 10s 60s /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --profile-history "$start" "$end" >"$pin/profile/result.json" 2>"$pin/profile/read.log" || rc=$?
date -u +%FT%TZ >"$pin/profile/end"
printf 'PROFILE_HISTORY RC=%s\n' "$rc" | tee "$pin/profile/rc.log"
(cd "$pin/profile" && sha256sum result.json read.log rc.log start end >profile.sha256)
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
test "$rc" -eq 0
/usr/bin/python3 -I -B - "$pin" <<'PY' | tee "$pin/profile-check.log"
import json, sys
from pathlib import Path
pin = Path(sys.argv[1])
raw = json.loads((pin / "profile/result.json").read_bytes())
assert raw["status"] == "OBSERVED"
counts = raw["counts"]
assert counts["records"] == counts["timestamped_records"] > 0
assert counts["invalid_json"] == counts["window"]["records_without_timestamp"] == 0
assert counts["window"]["outside_records"] == 0 and counts["window"]["duration_s"] == 4933
assert counts["assembly_intervals"]["clock_regressions"] == 0
assert 1 <= raw["reads"]["slices"] <= raw["reads"]["requests"] <= 31
assert "notices" in counts["profile_history"]
print("PROFILE_HISTORY=PASS", counts["events"], counts["apply_sources"], counts["profile_history"]["notices"])
PY
sha256sum "$pin/profile/result.json" "$pin/profile-check.log"
~~~

Сопоставьте 80 сборок, 80 изменений профиля у 21 запасного, 67 решений changed_config, 13 сбросов покоя и две подтверждённые смены состава с журналом. Отдельно укажите незамкнутые границы, неизвестные причины, предложения по рейтингу, применения и отбрасывания. Укажите число и длительность пауз между сборками. Время монотонного наблюдения 4930,01 с, интервал журнала 4933 с. Эти величины не должны совпадать.

### C2. Последние 900 с наблюдения

Получите временную последовательность за 22:30:16–22:45:16 UTC. Этот отрезок входит в C1. Его счётчики не прибавляйте к результату C1.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-swap-trace.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
mkdir -m 700 "$pin/history"
start=$(date -u -d '2026-12-28T22:30:16Z' +%s)
end=$(date -u -d '2026-12-28T22:45:16Z' +%s)
test "$((end-start))" -eq 900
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
assert counts["window"]["outside_records"] == 0 and counts["window"]["duration_s"] == 900
assert counts["assembly_intervals"]["clock_regressions"] == 0
assert 1 <= raw["reads"]["slices"] <= raw["reads"]["requests"] <= 31
gate = json.loads((pin / "input/previous.json").read_bytes())["observation"]
assert gate["started_utc"] == "2026-12-28T21:23:03Z" and gate["ended_utc"] == "2026-12-28T22:45:15Z"
sources = {}
events = Counter()
last = -1
for row in counts["timeline"]:
    stamp = row["offset_us"]
    assert type(stamp) is int and last <= stamp < 900_000_000 and stamp >= 0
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

Укажите, какие события совпали с последним подтверждённым обменом около 22:34:23 UTC и остановкой в 22:45:15 UTC. Отдельно покажите последние 30 с. Сравните с последним complete на 4920,01 с и checkpoint на 4930,01 с от начала наблюдения. В обоих снимках было пять живых, число запасных осталось 253. Не считайте смену состава доказанной по одному предложению или применению. При отсутствии прямого свидетельства укажите, что причину отказа проверки обмена в R13 установить по журналу не удалось.

### C3. Новое наблюдение за составом

Одно пассивное наблюдение до 90 минут с шагом 10 с. Помощник останавливается после первой неподтверждённой смены состава и следующего complete либо на границе срока. При отсутствии такой смены завершите на границе срока. Не повторяйте и не продлевайте окно. Результат OBSERVED подтверждает только диагностику.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-swap-trace.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
mkdir -m 700 "$pin/trace"
rc=0
date -u +%FT%TZ >"$pin/trace/start"
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    timeout -k 10s 92m /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --swap-trace --rotation-journal >"$pin/trace/result.json" 2>"$pin/trace/read.log" || rc=$?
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
assert raw["profile_trace_limit_s"] == 5400
assert raw["completed"] + raw["checkpoints"] + raw["repeated"] == len(raw["samples"]) <= 541
assert raw["profile_activity"]["samples"] == len(raw["samples"]) and raw["completed"] > 0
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
attempts = raw["swap_attempts"]
previous = None
for event in attempts:
    assert event["kind"] in {"complete", "checkpoint", "repeat"}
    assert event["before_kind"] in {"complete", "checkpoint", "repeat"}
    assert event["from_us"] <= event["to_us"]
    assert previous is None or previous <= event["from_us"]
    previous = event["to_us"]
    added, removed = event["added"], event["removed"]
    assert added + removed > 0
    assert event["before_count"] + added - removed == event["after_count"]
    assert 0 <= event["from_spares"] <= min(added, event["spares_before"])
    assert 0 <= event["to_spares"] <= min(removed, event["spares_after"])
    assert event["paired"] is (added == removed == event["from_spares"] == event["to_spares"] == 1)
    assert sum(event["members"].values()) == event["after_count"]
    if event["next_complete"] is not None:
        assert event["next_complete"]["offset_us"] >= event["to_us"]
        assert type(event["next_complete"]["same_roster"]) is bool
if len(raw["samples"]) < 541:
    assert raw["last"]["kind"] == "complete"
    assert any(not row["paired"] and row["next_complete"] is not None for row in attempts)
journal = raw["journal"]
if journal["status"] == "OBSERVED":
    counts = journal["counts"]
    assert counts["records"] == counts["timestamped_records"] > 0
    assert counts["invalid_json"] == counts["window"]["records_without_timestamp"] == 0
    offsets = [row["offset_us"] for row in counts["timeline"]]
    assert offsets == sorted(offsets) and all(t >= 0 for t in offsets)
    for change in attempts:
        matching = [row for row in counts["timeline"]
                    if change["from_us"] < row["offset_us"] <= change["to_us"]]
        print("INTERVAL", change["from_us"], change["to_us"], len(matching))
print("TRACE=PASS", "READ_CHANGES", len(attempts), "ROSTER_CHANGES", len(changes), "JOURNAL", journal["status"])
PY
sha256sum "$pin/trace/result.json" "$pin/trace-check.log"
~~~

В swap_attempts каждая запись относится к соседним чтениям, включая checkpoint и repeat. Отдельно в roster_transitions сравнивайте соседние свежие complete. Повторы и checkpoints не считаются отдельными измерениями. from_us и to_us отсчитываются от начала чтения по времени записи снимка. Первое значение может быть отрицательным. Для каждого изменения между чтениями приведите before_kind, kind, before_count, after_count, added, removed, from_spares, to_spares, spares_before, spares_after, paired, assembly_state, members и next_complete. Отметьте конкретное условие, которое не выполнено при paired=false. Укажите, сохранился ли этот состав на ближайшем complete по same_roster, и все ли участники получили измерения. Для roster_transitions приведите added, removed, retained, added_from_spares, removed_to_spares и next_complete. Последнее поле показывает состояние новых участников на следующем завершённом снимке. null означает отсутствие следующего измерения или отсутствие новых участников. Значение absent означает, что узел уже вышел из состава. Пропущенный или некорректный alive учитывается как unknown, явный null как unmeasured.

Покажите события по относительному времени в интервале (from_us, to_us] и совпадения на его границах отдельно. При неполном покрытии, равных метках времени, отсутствии журнала или его смене укажите ограничение. Отдельно отметьте, если не было смены состава, и не переносите выводы с нового наблюдения на R13. Сохраните локально исходные результаты, сроки и хеши, без публикации отдельных снимков.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-swap-trace-2026-12-28-6942e697.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-swap-trace-2026-12-28-6942e697 <<'PY'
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
if data["outcomes"]["PROFILE_HISTORY"] == "PASS":
    assert data["profile_history"]["rc"] == 0 and data["profile_history"]["status"] == "OBSERVED"
    profile = json.loads((pin / "profile/result.json").read_bytes())
    assert data["profile_history"]["counts"] == profile["counts"]
    assert data["profile_history"]["reads"] == profile["reads"]
    assert data["artifacts"]["profile_result"] == hashlib.sha256((pin / "profile/result.json").read_bytes()).hexdigest()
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
                "events", "checkpoint_failures", "profile_activity", "roster_transitions", "swap_attempts", "journal",
                "start_fresh_check", "profile_trace_limit_s", "blockers"):
        assert data["trace"][key] == trace[key], key
    assert "samples" not in data["trace"]
    assert data["artifacts"]["trace_result"] == hashlib.sha256((pin / "trace/result.json").read_bytes()).hexdigest()
    assert data["outcomes"]["TRACE_JOURNAL"] == ("PASS" if trace["journal"]["status"] == "OBSERVED" else "BLOCKED")
if data["outcomes"]["OVERALL"] == "PASS":
    assert all(data["outcomes"][k] == "PASS" for k in ("PIN", "TREE", "INPUTS", "CONTRACTS", "PROFILE_HISTORY", "HISTORY", "TRACE", "TRACE_JOURNAL"))
    assert data["outcomes"]["TARGET_HEADS"] == "MATCH"
    assert data["outcomes"]["PRIOR_XML"] in ("PASS", "NOT_AVAILABLE")
    assert data["contracts"]["passed"] == data["contracts"]["tests"] == 391
    assert len(data["contracts"]["new_cases"]) == 8
    assert all(row["outcome"] == "passed" for row in data["contracts"]["new_cases"])
    assert data["contracts"]["failed"] == data["contracts"]["skipped"] == 0
    assert data["artifacts"]["contracts_xml"] == hashlib.sha256((pin / "contracts.xml").read_bytes()).hexdigest()
print("REPORT_PINS=PASS")
PY
~~~

Укажите PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, PRIOR_XML, PROFILE_HISTORY, HISTORY, TRACE, TRACE_JOURNAL и OVERALL. В contracts.new_cases приведите восемь объектов с name и outcome, как в 9d299a95. Заполните contracts.failed_cases именами отказов или пустым списком. В profile_history и history передайте фактический RC, статус, границы UTC, reads и counts. В trace передайте RC, начало и конец, агрегаты, переходы и журнал из trace/result.json по списку выше. Укажите SHA-256 в artifacts.profile_result, artifacts.history_result, artifacts.trace_result, artifacts.contracts_xml и для остальных локальных свидетельств. Сохраните локально исходные входы, отчёты, JUnit, логи и результаты до обработки отчёта. Публикуйте только счётчики, обезличенные метки событий, относительные времена и проверочные данные.

Если журнал недоступен, наблюдение прервано или процесс сменился, укажите BLOCKED и первую причину. При противоречии или ошибке кода укажите FAIL. Сохраните результат каждой части C при блокировке другой. Если все интервалы доступны, диагностика может завершиться PASS даже без новой смены состава. В таком случае источник остаётся неустановленным. Успех диагностики подтверждает только корректность разбора.

Во всех исходах укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Ранее закрытые задания 68049e42 и a55bfe64 не повторяйте. Установка по этому ТЗ запрещена.
