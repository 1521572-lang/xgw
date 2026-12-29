# ThinkCentre · P1 · Доступность входов проекции DNS и восстановление участника

**Flash · задание `p1-mobile-r3-projection-inputs-2026-12-29-c4ce53cd` · 29 декабря 2026 года.**

[Отчёт 12cdc514](https://github.com/1521572-lang/xgw/blob/c2e94d161459d79554bda32f575b0b25fdfb296a/docs/reports/p1-mobile-r3-dns-projection-2026-12-29-12cdc514.md) подтвердил 44/44 контракта. При сравнении DNS получен общий код XRAY_PROJECTION_UNAVAILABLE. Во время проверки 14:23:00–14:24:25 UTC снимок показал DEGRADED, один участник недоступен. Проверьте доступность входов без открытия файлов. По журналу установите, в каком состоянии находился шлюз в этом интервале и было ли восстановление.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Контракты в приватном временном дереве с отдельным XGW_ROOT. На рабочем шлюзе допустимы один снимок, чтение свойств systemd и ограниченной истории xgw.service, проверка метаданных четырёх входов. Только если все обязательные входы доступны и нет недоступных дополнительных, разрешено одно сравнение штатным помощником --dns-projection в пределах прав того же пользователя. При отказе зафиксируйте код и завершите сравнение. Без sudo, экспорта и копирования конфигураций, чтения БД, запросов панели, подписок и дополнительных проб. Без перезапусков, установки, отката, сборки, CI и выпуска. Разрешение на R2 использовано. В архиве R3 относительно R2 меняется только watch/status.py. Диагностический кандидат в поставку не входит.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `c4ce53cd0d967feda7626bb744f495c429bf9d0f` |
| Родитель и основа | `12cdc51423719a9c9632a669af03dd3b267cdbe2` |
| Ref | `refs/heads/codex/mobile-r3-projection-inputs-20261229` |
| SHA-256 бандла | `bc82de1bc5e3cc7760d57fd8ebf3bb21b2fc78e1c62b4bf465b35bfa6c5a4b14` |
| candidate.tar | `4549add995e2d4d30f85dcdb602575f71a9ae1009d0dd7f2fd8a7da6f1c28fd9` |
| parent.tar | `3fb0827fcafd0d6c8043903311fb129b7fba2e26a2f0ad04566fd5cdd0beea3c` |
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
code=c4ce53cd0d967feda7626bb744f495c429bf9d0f
parent=12cdc51423719a9c9632a669af03dd3b267cdbe2
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/mobile-r3-projection-inputs-20261229
card=docs/handoff/P1-MOBILE-R3-PROJECTION-INPUTS-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-r3-projection-inputs.bundle
pin=$(mktemp -d /var/tmp/xgw-r3-projection-inputs.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-mobile-r3-projection-inputs-2026-12-29-c4ce53cd' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-mobile-r3-projection-inputs-2026-12-29-c4ce53cd.{md,json})"
test "$(git rev-parse "$task^")" = c2e94d161459d79554bda32f575b0b25fdfb296a
test "$(git rev-parse "$task^^")" = ec815d3c04ad8b932ff1682842dcdf316db068b9
test "$(git rev-parse "$task^^^")" = a4c9ee434d789108227c8eb945483ec9c6fe7985
test "$(git rev-parse "$task^^^^")" = 0ad335e318495d2b8776302b88cd7be9aed6336e
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "a4c9ee434d789108227c8eb945483ec9c6fe7985:docs/handoff/P1-MOBILE-R3-DNS-PROJECTION-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'd181d31d6f5dca15c4279ebd9e5b4bb59e9be57d7a2cf57c31c072b1424a979c  -'
git show "a4c9ee434d789108227c8eb945483ec9c6fe7985:docs/handoff/artifacts/xgw-p1-mobile-r3-dns-projection.bundle" | sha256sum | grep -Fx 'c3eb1412f38b505df3f51c73c741642736ef95e290e277d9c16f4d57632b3fb0  -'
git show "c2e94d161459d79554bda32f575b0b25fdfb296a:docs/reports/p1-mobile-r3-dns-projection-2026-12-29-12cdc514.md" | sha256sum | grep -Fx '6409c3ae7ce42290aadad1ae0c08f614f1ed8051d494a59e586ae0afb3434b26  -'
git show "c2e94d161459d79554bda32f575b0b25fdfb296a:docs/reports/p1-mobile-r3-dns-projection-2026-12-29-12cdc514.json" | sha256sum | grep -Fx '6d7b53037712b2fafdf8b307fca8cf62408f48c8b35781a0d41581ca26ecdd83  -'
git show "0ad335e318495d2b8776302b88cd7be9aed6336e:docs/reports/p1-mobile-r3-prepare-history-fix-2026-12-29-353ab8c6.json" | sha256sum | grep -Fx '1200fe68201caf6c5127a3f40676fe5a44233c5f53b4b15e978903c7ef39ae94  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t96')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t36')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/xray_restart_sections.py\ntests/test_xray_restart_sections.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
bc82de1bc5e3cc7760d57fd8ebf3bb21b2fc78e1c62b4bf465b35bfa6c5a4b14  code.bundle
4549add995e2d4d30f85dcdb602575f71a9ae1009d0dd7f2fd8a7da6f1c28fd9  candidate.tar
3fb0827fcafd0d6c8043903311fb129b7fba2e26a2f0ad04566fd5cdd0beea3c  parent.tar
307a531f851a63aa7cc38c05d7a5130cd294ee2e443e8e5afb84a04651feda5d  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R3_ARCHIVE. При наличии сохранённого XML проверки 12cdc514 задайте PRIOR_XML, иначе укажите NOT_AVAILABLE. Используйте готовый TEST_PY. При недоступности архива выполняйте только контракты и отмечайте зависимые стадии BLOCKED. Прежняя проверка журнала закрыта.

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
    copy_input "$PRIOR_XML" prior.xml c0f24ac06e5dca95ee18255eefd0915f26ac758306e39d9466426f53df0c4374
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
    --junitxml="$pin/contracts.xml" tests/test_diff.py \
    tests/test_xray_restart_sections.py \
    tests/test_singbox_generations.py::test_dns_projection_prepare_rejects_resolver_drift_before_start \
    tests/test_singbox_generations.py::test_prepare_reports_restart_sections_before_starting_candidate \
    tests/test_singbox_generations.py::test_candidate_cannot_require_xray_restart \
    tests/test_generator.py::test_explicit_dns_strategy_is_independent_of_dns_routing_and_ipv6_capture \
    tests/test_generator.py::test_intercepted_dns_refuses_raw_forwarding_and_controls_discovery \
    tests/test_generator.py::test_dns_servers_with_custom_port \
    -k 'test_diff or test_dns_input_ or test_dns_projection_ or test_projection_ or test_rotation_preflight_ or test_prepare_reports_restart_sections_before_starting_candidate or test_candidate_cannot_require_xray_restart or test_explicit_dns_strategy_is_independent_of_dns_routing_and_ipv6_capture or test_intercepted_dns_refuses_raw_forwarding_and_controls_discovery or test_dns_servers_with_custom_port' \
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
assert len(cases) == 53 and all(row["outcome"] == "passed" for row in cases.values())
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_xray_restart_sections": 35, "test_diff": 12,
    "test_singbox_generations": 3, "test_generator": 3,
}
added = [name for name in cases if "::test_dns_projection_" in name]
assert len(added) == 9
assert sum("test_xray_restart_sections" in name for name in added) == 8
assert sum("test_singbox_generations" in name for name in added) == 1
print("DNS_PROJECTION=PASS", sorted(added))
inputs = {name for name in cases if "::test_dns_input_" in name}
assert len(inputs) == 9 and all("test_xray_restart_sections" in name for name in inputs)
print("DNS_INPUTS=PASS", sorted(inputs))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 44 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - inputs
    print("PRIOR_XML=PASS PREVIOUS=44/44")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
if [[ -f "$pin/contract-check.log" ]]; then sha256sum "$pin/contract-check.log"; fi
~~~


Для C нужны 53/53 без пропусков. Подтвердите прежние 44 проверки и девять новых. Проверьте отсутствие чтения содержимого в режиме метаданных, отсутствие обязательного и дополнительного входа, отказ доступа, ошибку stat, нестандартный тип, несовместимость режимов и три безопасных кода отказа проекции. При расхождении остановитесь до чтения шлюза.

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
PYTHONPATH=.:src /usr/bin/python3 -B -P - <<'PY' >"$pin/live-counts.json"
from pathlib import Path
import json
from xgw.paths import Paths
from xgw.watch.status import read_status
from docs.helpers.install_code_runtime import snapshot_summary
import time

snapshot = read_status(Paths(root=Path("/")), max_age=180)
if snapshot is None or any(not isinstance(snapshot.get(key), list) for key in ("members", "spares")):
    print(json.dumps({"status": "BLOCKED"}))
else:
    counts = {key: len(snapshot[key]) for key in ("members", "spares")}
    nodes = snapshot.get("nodes")
    reported = {key: nodes.get(key) if isinstance(nodes, dict) else None for key in counts}
    summary = snapshot_summary(snapshot, time.time(), include_rotation=True)
    print(json.dumps({"status": "OBSERVED", "actual": counts, "reported": reported,
                      "summary": summary,
                      "match": counts == reported, "state": snapshot.get("state")}))
PY
sha256sum "$pin/live-counts.json"
~~~

## C. Доступность входов и история восстановления

После B выполните блок в той же сессии. Используйте один снимок из B. Сначала прочитайте журнал за 14:20:00–14:40:00 UTC, включая интервал предыдущего задания. Затем проверьте доступность входов. Если журнал недоступен, всё равно выполните проверку метаданных. При отказе доступа к входам проектирование не запускайте.

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/DELTA-R2-R3.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
history_rc=0
PYTHONPATH=.:src timeout -k 5s 70s /usr/bin/python3 -B -P -m docs.helpers.release_health_watch \
    --preparation-history 1798554000 1798555200 >"$pin/history.json" 2>"$pin/history.log" || history_rc=$?
printf 'HISTORY RC=%s\n' "$history_rc"
sha256sum "$pin/history.json" "$pin/history.log"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src \
    timeout -k 5s 45s /usr/bin/python3 -B -P -m docs.helpers.xray_restart_sections \
    --root / --dns-input-status >"$pin/access.json" 2>"$pin/access.log"
sha256sum "$pin/access.json" "$pin/access.log"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY'
import json
from pathlib import Path
import sys
pin = Path(sys.argv[1])
result = json.loads((pin / "access.json").read_text())
assert set(result) == {"inputs", "eligible"}
inputs = result["inputs"]
assert set(inputs) == {"settings", "panel", "xray", "probe_fallback"}
assert set(inputs.values()) <= {"readable", "missing", "denied", "not_regular", "unknown"}
eligible = all(state == "readable" or (state == "missing" and name in {"panel", "probe_fallback"})
               for name, state in inputs.items())
assert result["eligible"] is eligible
print("HOST_INPUTS=OBSERVED", json.dumps(result, sort_keys=True))
if eligible:
    (pin / "inputs.ready").touch()
PY
if [[ -f "$pin/inputs.ready" ]]; then
    projection_rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src \
        timeout -k 5s 45s /usr/bin/python3 -B -P -m docs.helpers.xray_restart_sections \
        --root / --dns-projection >"$pin/projection.json" 2>"$pin/projection.log" || projection_rc=$?
    printf 'HOST_PROJECTION RC=%s\n' "$projection_rc"
    sha256sum "$pin/projection.json" "$pin/projection.log"
    if [[ $projection_rc == 0 ]]; then
        PYTHONPATH=. /usr/bin/python3 -B -P - "$pin/projection.json" <<'PY'
import json
import sys
from pathlib import Path
result = json.loads(Path(sys.argv[1]).read_text())
assert set(result) == {"restart_required", "hosts_deferred", "fields", "servers", "encrypted_servers"}
assert set(result["fields"]) <= {"servers", "queryStrategy", "other"}
assert type(result["restart_required"]) is bool and type(result["hosts_deferred"]) is bool
assert result["restart_required"] == bool(result["fields"])
servers = result["servers"]
assert set(servers) == {"before_count", "after_count", "fields", "change"}
assert all(type(servers[key]) is int and servers[key] >= 0 for key in ("before_count", "after_count"))
assert servers["change"] in {"unchanged", "count", "order", "content"}
assert set(servers["fields"]) <= {"address", "port", "tag", "domains", "skipFallback", "format", "other"}
assert ("servers" in result["fields"]) == (servers["change"] != "unchanged")
assert set(result["encrypted_servers"]) == {"applied", "projected"}
assert all(type(value) is bool for value in result["encrypted_servers"].values())
print("HOST_PROJECTION=OBSERVED", json.dumps(result, sort_keys=True))
PY
    else
        printf '%s\n' HOST_PROJECTION=BLOCKED
    fi
else
    printf '%s\n' 'HOST_PROJECTION=BLOCKED INPUTS_UNAVAILABLE'
fi
~~~

**HISTORY.** Сохраните границы и время переходов HEALTHY и DEGRADED, число сборок, отказы подготовки, подтверждённые операции и смены состава. Если весь интервал 14:23:00–14:24:25 UTC попал в один эпизод DEGRADED, укажите его границы и длительность при наличии обоих переходов. При нескольких эпизодах или неполных границах сохраните неопределённость. Не связывайте участников между запусками. Для LIVE_COUNTS укажите фактические и старые счётчики, свежесть, фазу watchdog, число недоступных участников, возраст отказа, решение ротации и запасные. Снимок и журнал не дают допуска к установке.

**HOST_INPUTS.** При eligible=false укажите имя и состояние каждого недоступного входа. Для отсутствующих panel и probe_fallback действует штатная подстановка. Доступность на момент проверки не доказывает причину прежнего отказа. При eligible=true сравните DNS только один раз. Проверьте, совпадает ли `restart_required` с непустым списком `fields`. При расхождении укажите первый нарушенный контракт. При изменении `servers` укажите изменение количества, порядка или содержимого. При различии содержимого укажите только категории полей. Не публикуйте значения, имена сетей и адреса. Для `encrypted_servers` укажите оба логических значения. Это проверка формата адресов, без сетевого запроса. Для `hosts_deferred` укажите, что проекция использует пустой набор адресов подписок. Одно это отличие не объясняет отказ подготовки.

При RC=2 передайте только безопасный код `XRAY_CONFIG_UNREADABLE`, `XRAY_PROJECTION_UNAVAILABLE`, `XRAY_DNS_UNREADABLE`, `XRAY_SETTINGS_UNREADABLE`, `XRAY_SETTINGS_LOAD_FAILED`, `XRAY_DNS_BUILD_FAILED`, `XRAY_INPUT_ACCESS_DENIED` или `INPUTS_CHANGED`, если он установлен. Если сравнение заблокировано, сохраните результаты контрактов и явно укажите, что источник различия текущей конфигурации не установлен. Не повторяйте с другими правами. Если `restart_required=false`, укажите, что текущее сравнение не воспроизводит прошлый отказ. Даже при совпадении с прежней секцией DNS не приписывайте конкретное поле десяти прошлым сборкам без их исходных данных.

## D. Отчёт и передача результата

Опубликуйте `docs/reports/p1-mobile-r3-projection-inputs-2026-12-29-c4ce53cd.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, delta_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и полные SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, CONTRACTS, DNS_PROJECTION, DNS_INPUTS, PRIOR_XML, DELTA_R2, LIVE_COUNTS, HISTORY, HOST_INPUTS, HOST_PROJECTION и OVERALL укажите исход и первую причину отказа. Укажите SHA-256 sources.sha256, XML, журналов, history.json, history.log, access.json, access.log и при наличии projection.json и projection.log. Сохраните сведения об использованных входах проекции только в виде признаков доступности. Укажите OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. При недоступной проекции укажите OVERALL=BLOCKED. Итог PASS относится только к сравнению. Не публикуйте приватные пути, снимки, сырые журналы, XML, настройки и идентификаторы.
