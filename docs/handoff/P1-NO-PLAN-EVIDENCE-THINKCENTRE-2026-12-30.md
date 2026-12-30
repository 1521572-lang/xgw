# ThinkCentre · P1 · Диагностика no_plan по сохранённым измерениям R2

**Flash · задание `p1-no-plan-evidence-2026-12-30-f41ca174` · 30 декабря 2026 года.**

[Преддопуск R4](https://github.com/1521572-lang/xgw/blob/384df9185ad76326383ab38771785c26cea6ebd6/docs/reports/p1-no-plan-evidence-2026-12-30-f41ca174.md) остановлен на 40,033 с из 300 при двух живых и одном недоступном участнике. Последнее полное измерение после отказа подтвердило no_plan и 40 подходящих запасных. В отдельном предшествующем наблюдении зарегистрированы 16 полных решений no_plan, тогда как два эпизода отказа включают 4 и 13 показаний по участникам. Нужно разделить число решений и число наблюдений недоступных участников, посчитать одновременные отказы и выяснить, сколько раз при no_plan действительно отмечался запас на другом пути. Возраст недоступности в 6,9 с из отдельного наблюдения к этим 16 показаниям не прибавляйте.

**Границы.** Только Flash. Выполните привязку в Git и передайте проверенные входы только для чтения в изолированную VM без сети. Синтетические проверки, отдельная повторная обработка уже обезличенного наблюдения при наличии файла. Не обращаться к рабочему шлюзу, его статусу, журналам, DNS, службам, панели, настройкам, БД и подпискам. Не искать файлы по диску. Не запускать наблюдение, строгий преддопуск, прокси, сеть, CI, обновление, возврат или резервное копирование. В кандидат входят только инструмент анализа и тесты. Поставка R4 остаётся прежней. Разрешение на R2 использовано.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `f41ca174342a0e533ef09ec7cc06c4d6ee4fb2e9` |
| Родитель и основа | `aae69cd148c6dd0e71151812dfbb5b9e71209e9d` |
| Ref | `refs/heads/codex/no-plan-evidence-20261230` |
| SHA-256 бандла | `79fdf811814ea7dbd53a6907fb003968ee8e07973fbfdf8e7d0df405bb282bdc` |
| candidate.tar | `11d67191c108a38c54a8d12df7c328eb78311cb9f1b71174b0f66975c559a075` |
| parent.tar | `d1fc6c9f69221ea4c77bc493f2a135de03cff25b343692727d5a99d0eef872d4` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R4 · 2 232 428 байта | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| Отчёт о блокировке R4 | `384df9185ad76326383ab38771785c26cea6ebd6` |
| SHA-256 исходного observe/result.json | `58a09aa1eba6f0492193193ec7e4a6d33308e907a8d86fcd9d73251484e3ff57` |
| SHA-256 предыдущего JUnit | `aba0c79cc555a1526aa3d110c6a55bb968d57a9a0d56f5b4bb673af940da3c88` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=f41ca174342a0e533ef09ec7cc06c4d6ee4fb2e9
parent=aae69cd148c6dd0e71151812dfbb5b9e71209e9d
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/no-plan-evidence-20261230
card=docs/handoff/P1-NO-PLAN-EVIDENCE-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-no-plan-evidence.bundle
pin=$(mktemp -d /var/tmp/xgw-no-plan.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-no-plan-evidence-2026-12-30-f41ca174' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-no-plan-evidence-2026-12-30-f41ca174.{md,json})"
test "$(git rev-parse "$task^")" = 384df9185ad76326383ab38771785c26cea6ebd6
test "$(git rev-parse "$task^^")" = 40ec7d88050116cb33558eb4d95353542e8e9a09
test "$(git rev-parse "$task^^^")" = eb13e8133cd4f8a14d5a2f23d065edca2afb03c1
test "$(git rev-parse "$task^^^^")" = a82f35739424fd4d6124d263b64513a6af682696
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "eb13e8133cd4f8a14d5a2f23d065edca2afb03c1:docs/handoff/P1-GUI-SUBSCRIPTION-READINESS-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '0c8c3b811d940ec11cf041451e3891ca1633e96bdf857f83c2fe49fdaf817304  -'
git show "eb13e8133cd4f8a14d5a2f23d065edca2afb03c1:docs/handoff/artifacts/xgw-p1-gui-subscription-readiness.bundle" | sha256sum | grep -Fx '777a48545ed24c791b8ea3400983d8e122396e7ef38ec46d20b378e789fcf819  -'
git show "384df9185ad76326383ab38771785c26cea6ebd6:docs/reports/p1-gui-subscription-readiness-2026-12-30-aae69cd1.md" | sha256sum | grep -Fx '7eed875c6732eaa3c9d1f52073c9939b60f5ca886e3f2a5f9cae82a6ab69ef34  -'
git show "384df9185ad76326383ab38771785c26cea6ebd6:docs/reports/p1-gui-subscription-readiness-2026-12-30-aae69cd1.json" | sha256sum | grep -Fx 'a7979594cf4983d95e305956dab25a2e1630881cd3216d41f3e9c9fc76f762f8  -'
git show "25b5372b0ab3b7e41d6dfc47321ca3ce1dc6a9cb:docs/handoff/P1-GUI-SUBSCRIPTION-ROLLBACK-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '478892d23eee9cfd6daa2c46ea66144e4b5b107ed0d9d639b8b3c35f73fecb58  -'
git show "25b5372b0ab3b7e41d6dfc47321ca3ce1dc6a9cb:docs/handoff/artifacts/xgw-p1-gui-subscription-rollback.bundle" | sha256sum | grep -Fx '8d60a4d796096fb4130eb65d7e4391c77dd1585aec9e6172e3266e4d496c22a1  -'
git show "a82f35739424fd4d6124d263b64513a6af682696:docs/reports/p1-gui-subscription-rollback-2026-12-29-bd7db509.md" | sha256sum | grep -Fx '5a49036d43e45b85d267d190e41568908c51972518c356842e796ddf88acd6ef  -'
git show "a82f35739424fd4d6124d263b64513a6af682696:docs/reports/p1-gui-subscription-rollback-2026-12-29-bd7db509.json" | sha256sum | grep -Fx 'f166a1f45ecbb721fe2ebb6a256fd3603e01bee30f43eae9aa2681dba7057382  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t108')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t48')"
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
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
79fdf811814ea7dbd53a6907fb003968ee8e07973fbfdf8e7d0df405bb282bdc  code.bundle
11d67191c108a38c54a8d12df7c328eb78311cb9f1b71174b0f66975c559a075  candidate.tar
d1fc6c9f69221ea4c77bc493f2a135de03cff25b343692727d5a99d0eef872d4  parent.tar
a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
PINS
~~~

Сверьте обе части отчёта, задачу, бандл и возврат R4 к R2 по отчёту стенда. Изменены два файла вне состава поставки. Кандидат не меняет src, GUI, планировщик, критерии допуска или состав пакета. Запишите OVERALL=BLOCKED при несовпадении привязки.

## B. Входы и контракты в автономной VM

Используйте только абсолютные пути, явно заданные как PRIOR_XML для contracts.xml по `aae69cd1` и OBSERVE_JSON для сохранённого observe/result.json того же прогона. При отсутствии каждого из них укажите NOT_AVAILABLE. Нельзя брать последнюю копию без проверки хеша. При отсутствии обоих входов остаются все контракты и обязательная синтетическая сверка. Нужен TEST_PY из подготовленного окружения. В A сохраните candidate.tar, delta, names. Проверьте прежний отчёт по привязке в A. Не используйте файл ready/result.json вместо observe/result.json. Оригиналы оставьте на месте. Передайте только проверенные входы через носитель только для чтения. Зафиксируйте SHA-256 образа VM и нового sources.sha256. Блоки B–C выполняйте в одной сессии из нового приватного каталога pin внутри изолированной VM.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /* && $(ls /sys/class/net) = lo ]]
systemd-detect-virt --vm --quiet
cd "$pin"
printf '%s  candidate.tar\n' 11d67191c108a38c54a8d12df7c328eb78311cb9f1b71174b0f66975c559a075 | sha256sum --strict -c -
mkdir -m 700 input candidate contract-home contract-tmp fixture-root
sha256sum --strict -c - <<'INPUT'
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
INPUT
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
if [[ -n ${OBSERVE_JSON:-} ]]; then
    copy_input "$OBSERVE_JSON" observation.json 58a09aa1eba6f0492193193ec7e4a6d33308e907a8d86fcd9d73251484e3ff57
    test -f input/observation.json
fi
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml aba0c79cc555a1526aa3d110c6a55bb968d57a9a0d56f5b4bb673af940da3c88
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
assert len(cases) == 498 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 185, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 43,
    "test_release_window_archives": 51, "test_release_backup_window": 18,
}
added = {name for name in cases if "test_release_health_watch::test_no_plan_evidence_" in name}
assert len(added) == 18
assert sum("test_subscription_picker_requires_exact_r2_to_r4_transition" in name for name in cases) == 18
print("NO_PLAN_EVIDENCE=PASS", sorted(added))
assert sum("test_mobile_status_requires_exact_r2_to_r3_transition" in name for name in cases) == 11
print("SUBSCRIPTION_PICKER=PASS PREVIOUS=18/18")
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 480 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - added
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=480/480")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

## C. Повторный разбор без сети

Сначала синтетический сценарий с тем же количеством завершений и перекрытием, что в отчёте. Число запасных и сведения об их путях на промежуточных чтениях заданы искусственно. Настоящие значения берите исключительно из проверенного сохранённого файла.

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
[[ $contract_rc == 0 ]]
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src \
    TMPDIR="$pin/contract-tmp" /usr/bin/python3 -B -P - "$pin/input" <<'PY' | tee "$pin/evidence.log"
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
from docs.helpers.release_health_watch import summarize_no_plan

def reading(dead, kind="complete", choice="no_plan"):
    return {
        "kind": kind, "members": {"dead": dead}, "spares": {"total": 58},
        "rotation": {"decision": choice, "eligible_spares": 40, "eligible_paths": 32,
                     "other_eligible_paths": 31, "dead_member_ages_known": dead,
                     "oldest_dead_s": 6.9, "note": "fixture-private"},
    }

def audit(rows, label):
    before = json.dumps(rows, sort_keys=True, allow_nan=False)
    assert Counter(row["kind"] for row in rows) == {"complete": 45, "checkpoint": 13, "repeat": 51}
    completed = [row for row in rows if row["kind"] == "complete"]
    assert Counter(row["rotation"]["decision"] for row in completed) == {
        "no_plan": 16, "state_not_eligible": 29,
    }
    result = summarize_no_plan(rows)
    assert json.dumps(rows, sort_keys=True, allow_nan=False) == before
    assert result["completions"] == 16 and result["dead_member_readings"] == 17
    assert result["multi_dead_completions"] == 1
    assert sum(result["reserve"].values()) == 16
    assert result["reserve"].keys() <= {
        "different_path", "shared_paths_only", "no_spares", "paths_only", "unknown",
    }
    assert set(result) == {"completions", "dead_member_readings", "multi_dead_completions",
                           "reserve", "fully_aged_completions", "max_fully_measured_age_s"}
    assert 0 <= result["fully_aged_completions"] <= 16
    assert (result["max_fully_measured_age_s"] is None) == (result["fully_aged_completions"] == 0)
    assert "fixture-private" not in json.dumps(result) and "start_fresh_check" not in result
    print(label, json.dumps(result, sort_keys=True, allow_nan=False))
    return result

rows = [reading(1) for _ in range(15)] + [reading(2)]
rows += [reading(0, choice="state_not_eligible") for _ in range(29)]
rows += [reading(1, kind) for kind, count in (("checkpoint", 13), ("repeat", 51)) for _ in range(count)]
fixture = audit(rows, "FIXTURE")
assert fixture["reserve"] == {"different_path": 16}
assert fixture["fully_aged_completions"] == 16 and fixture["max_fully_measured_age_s"] == 6.9
print("FIXTURE=PASS")
path = Path(sys.argv[1]) / "observation.json"
if path.is_file():
    body = path.read_bytes()
    assert hashlib.sha256(body).hexdigest() == "58a09aa1eba6f0492193193ec7e4a6d33308e907a8d86fcd9d73251484e3ff57"
    report = json.loads(body)
    assert report["status"] == "OBSERVED" and report["completed"] == 45
    assert report["checkpoints"] == 13 and report["repeated"] == 51
    assert sorted(e["dead_reads"] for group in report["member_episodes"] for e in group) == [4, 13]
    assert len(report["samples"]) == 109
    audit(report["samples"], "RECORDED")
    print("RECORDED=PASS")
else:
    print("RECORDED=NOT_AVAILABLE")
PY
sha256sum "$pin/evidence.log" "$pin/contract-check.log" "$pin/input/sources.sha256"
~~~

**Критерии.** Требуются 498/498, включая 18/18 новых, 480/480 прежних, тесты переходов для статуса R3 и подписок R4. Убедитесь, что промежуточные проверки и повторы не становятся новыми решениями, смена демона удаляет статистику, ложные и противоречивые счётчики не создают положительное свидетельство. Два одновременных отказа дают одно решение и два показания. Проверьте конфиденциальность и сохранение действующей блокировки. Все проверки проводите в VM без сети. Сохраните коды завершения и штатное выключение.

**Границы вывода.** Различайте число завершений, число показаний участников и число уникальных серверов. Возраст берётся только из полных измерений, где известен возраст всех недоступных участников. `paths_only` означает отсутствие счётчика других путей при известном положительном запасе, `shared_paths_only` означает явный ноль других путей. Счётчики относятся к моменту публикации снимка. Не выводите из них причину no_plan, параметры таймера, доступность конкретного сервера или готовность. Для текущей блокировки отдельно укажите followup=OBSERVED, measurement=same и строгое окно BLOCKED по опубликованному отчёту. Объединять два окна нельзя. При отсутствии ранее сохранённого файла не запрашивайте его у владельца, оставьте RECORDED=NOT_AVAILABLE. Несовпадение хеша — BLOCKED.

## D. Отчёт

Опубликуйте `docs/reports/p1-no-plan-evidence-2026-12-30-f41ca174.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Приложите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256. Укажите UTC, версии, PIN, TARGET_HEADS, INPUTS, CONTRACTS, NO_PLAN_EVIDENCE, PRIOR_XML, FIXTURE, RECORDED, SHUTDOWN и OVERALL, RC всех этапов, первую ошибку и полные SHA-256 входов, XML и журналов. Публикуйте только агрегаты. При успешной синтетике и отсутствии сохранённых данных допустим OVERALL=PASS с явным RECORDED=NOT_AVAILABLE. Отдельно укажите HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, DIRECTORY=NOT_RECHECKED. Не публикуйте журналы, приватные пути, необработанные JSON, XML, имена участников, их отпечатки, адреса и ключи. После публикации остановитесь.
