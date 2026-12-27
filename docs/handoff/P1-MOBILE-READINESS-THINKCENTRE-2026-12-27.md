# ThinkCentre · P1 · Преддопуск архива с группой «Мобильный интернет»

**Flash · одно задание `p1-mobile-readiness-2026-12-27-3b33258b` · 27 декабря 2026 года.**

[Нативная сборка](https://github.com/1521572-lang/xgw/blob/9f2517b64a09726aab3f66acc645c43c4d65955e/docs/reports/p1-mobile-native-2026-12-27-4a2b6445.md) подтвердила архив R2 и закрыла пропуск в регрессии. [Последнее наблюдение](https://github.com/1521572-lang/xgw/blob/7def03878381cbbf53af8cbef1ee466a5a60b723/docs/reports/p1-subscription-health-watch-r2-2026-12-27-2f85e6b0.md) завершилось DEGRADED с четырьмя живыми участниками и одним недоступным. Проверьте текущее состояние и только при восстановлении проведите новый строгий преддопуск. Архив для проверки должен совпасть с принятым в VM и с обеими нативными сборками.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/3b33258b71041fbe5ba92128764275b5094577ee) | `3b33258b71041fbe5ba92128764275b5094577ee` |
| Родитель и основа бандла | `4a2b644533651a0f0c4e22b2bdc34f15b43c5f96` |
| Ref | `refs/heads/codex/mobile-readiness-20261227` |
| SHA-256 бандла | `5f77b08795b0f588c675f20712d7a72a654eaa12d2a71b8e64ca2f179c10c12d` |
| candidate.tar | `64ca01ea0e5cdcf3ff6df71a5f7a6c76bc3815d3b3471f11d632a0c04b97710e` |
| parent.tar | `990807fc5e9333a9a4283266a91865d1c9c3b51161196f91e82256b61d5be3df` |
| Отчёт и ТЗ | `9f2517b64a09726aab3f66acc645c43c4d65955e` / `0a23fa320f86496515cf05d78509e846197960bb` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Контрольный JUnit наблюдения | `79bde8f3786ed5689902070146229b3c1dc709a097ceb45a2fd510bbb3206352` |

**Границы.** Только Flash на рабочем ThinkCentre. Обычный пользователь без sudo. Нужны временные файлы и чтение штатного снимка, состояния systemd, ограниченных счётчиков журнала xgw.service за период наблюдения и файлов для штатного преддопуска. Не читать рабочие конфигурации, БД или подписки. Не изменять приоритеты, службы, сеть, правила, режим, настройки, пороги ротации и действующие копии. Не запускать GUI, запросы панели, дополнительные пробы, проверку скорости или серверов, принудительную ротацию, daemon-reload, перезапуск, установку, откат, выпуск или слияние. VM, повторение CI, сборок и осмотра не нужны. Согласованного окна нет.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=3b33258b71041fbe5ba92128764275b5094577ee
parent=4a2b644533651a0f0c4e22b2bdc34f15b43c5f96
base=4a2b644533651a0f0c4e22b2bdc34f15b43c5f96
ref=refs/heads/codex/mobile-readiness-20261227
prev=9f2517b64a09726aab3f66acc645c43c4d65955e
prior=0a23fa320f86496515cf05d78509e846197960bb
pair=docs/reports/p1-mobile-native-2026-12-27-4a2b6445
card=docs/handoff/P1-MOBILE-READINESS-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-readiness.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-mobile-ready.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 9e85beae2d8bcf552236212387025d8bbd57cad0
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$prev^^^")" = 475faa044ada2cda8995bdf90293ab11a609ba2b
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-NATIVE-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx 'c1aed549ba11195834abb8cf936986ef561f7816a41b5b1c0ea2ac5e37e74d95  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-mobile-native.bundle" | sha256sum | grep -Fx 'c41a2dc102a5211f6643c5d049c4fe2584d836c53750f29a102849f8ba57f748  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx 'a71e52c5e9b40636527225284b8da2a1ebac711099e699bfcf8e654f08e1d9b1  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
5f77b08795b0f588c675f20712d7a72a654eaa12d2a71b8e64ca2f179c10c12d  code.bundle
cc477ec18bad859572b6db7ef10cf57d082a52915a54ca3806337b26dc2aee65  previous.json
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
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-subscription-health-watch-r2-2026-12-27-2f85e6b0.json)" = 7def03878381cbbf53af8cbef1ee466a5a60b723
git show "$prev:docs/reports/p1-subscription-health-watch-r2-2026-12-27-2f85e6b0.md" | sha256sum | grep -Fx '5d5c352a22c010987e032f1b917d97488ea88c9057bacc92dfda791f9bd312b2  -'
git show "$prev:docs/reports/p1-subscription-health-watch-r2-2026-12-27-2f85e6b0.json" >"$pin/health.json"
printf '%s  %s\n' 2217e16995eb43ca11f77879b90def560be020277db1c885932a525a2560bce2 "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '990807fc5e9333a9a4283266a91865d1c9c3b51161196f91e82256b61d5be3df  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(wc -l <"$pin/files")" -eq 2
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
64ca01ea0e5cdcf3ff6df71a5f7a6c76bc3815d3b3471f11d632a0c04b97710e  candidate.tar
8457be56adcd004c6b73fdcc88f852af54bff58891072e788aed161946a2e4fb  files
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
assert old["job_id"] == "p1-mobile-native-2026-12-27-4a2b6445" and old["candidate"] == parent == base
assert old["task_sha"] == "0a23fa320f86496515cf05d78509e846197960bb" and old["card_sha256"] == "c1aed549ba11195834abb8cf936986ef561f7816a41b5b1c0ea2ac5e37e74d95"
assert old["bundle_sha256"] == "c41a2dc102a5211f6643c5d049c4fe2584d836c53750f29a102849f8ba57f748" and old["candidate_tar_sha256"] == "990807fc5e9333a9a4283266a91865d1c9c3b51161196f91e82256b61d5be3df"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["names_sha256"] == "3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8"
assert old["status"] == "PASS" and old["full_pass"] is True
assert old["contracts"]["passed"] == 42 and old["retry"]["passed"] == 1
assert old["retry"]["source"] == "parent 48d4a69f7a47e5c84da0aff166d28004309f56e2"
assert old["compare"]["original_compare_rc"] == 1 and old["compare"]["rc"] == 0
assert old["compare"]["added_skipped"] == old["compare"]["retry_passed"] == [
    "tests.test_subscription_browser_recovery::test_rebuild_uses_accepted_base_in_new_directory"]
assert old["compare"]["retry_xml_sha256"] == "fec12b88b96fc28a983b6182944f30ecead6d67521921c2694a13aabffa23add"
assert old["inputs"]["qa"]["files"]["baseline.xml"] == "b38ec7bdd484098f742727bb6274ab06f1b38358150a0f7c89adfc7fa0158448"
assert old["inputs"]["qa"]["files"]["full.xml"] == "3fb1295de7e1360b25d9c4b10b3a10d734c05fe4b28d4628dacbfa2e4312f791"
assert old["control"]["archive_sha256"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert old["first"]["archive_sha256"] == old["second"]["archive_sha256"] == old["archive_sha256"]
assert old["first"]["archive_bytes"] == old["second"]["archive_bytes"] == 2231692
assert old["audit"]["reference_members"] == 766 and old["audit"]["reference_changes"] == 38
for label in ("control", "first", "second"):
    assert old["audit"][label]["changed_members"] == 0 and old["audit"][label]["sidecar_ok"]
for phase in ("TOOLCHAIN", "CONTROL_REFERENCE", "REPRODUCIBLE", "FIRST_REFERENCE",
              "SECOND_REFERENCE", "AUDIT", "CLEANUP_QA", "CLEANUP_NATIVE",
              "SHUTDOWN_QA", "SHUTDOWN_NATIVE"):
    assert old["outcomes"][phase] == "PASS"
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
health = json.loads(read("health.json"))
assert health["contracts"]["junit_sha256"] == "79bde8f3786ed5689902070146229b3c1dc709a097ceb45a2fd510bbb3206352"
assert health["observation"]["last_complete"]["state"] == "DEGRADED"
assert health["observation"]["start_fresh_check"] is False
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=63)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-readiness-2026-12-27-3b33258b", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="990807fc5e9333a9a4283266a91865d1c9c3b51161196f91e82256b61d5be3df", prior_report_sha="9f2517b64a09726aab3f66acc645c43c4d65955e", prior_task_sha="0a23fa320f86496515cf05d78509e846197960bb",
    prior_report_md_sha256="a71e52c5e9b40636527225284b8da2a1ebac711099e699bfcf8e654f08e1d9b1", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    health_report_sha="7def03878381cbbf53af8cbef1ee466a5a60b723", health_report_json_sha256=digest("health.json"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

В прошлой сводке в имени integration повторилась опечатка с месяцем 11. Фактический SHA-256 списка refs `242d919a4e5537c5fb66bcb2f6e22b5ab634b03c366db8cee10ec573601d4355` совпадает с GitHub для main, integration/proton-ui-20261211 и ветки 4a2b6445. В A сверяйте именно integration/proton-ui-20261211. При ошибке привязки остановитесь до наблюдения. При отсутствии архивов доступны B и C, а D остаётся BLOCKED. Не подменяйте входы.

## B. Входы и изолированные контракты

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым v0.2.0 и R2. Если есть исходный contracts.xml отчёта 7def0387, задайте PRIOR_XML. При отсутствии оставьте переменную пустой и отметьте PRIOR_XML=NOT_AVAILABLE. При несовпадении представленного файла сохраните FAIL. Сырые данные храните только в частном каталоге. Без установки зависимостей используйте готовый TEST_PY с pytest. Ни один тест не должен читать реальное состояние шлюза.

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
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml 79bde8f3786ed5689902070146229b3c1dc709a097ceb45a2fd510bbb3206352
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
assert len(cases) == 243 and all(row["outcome"] == "passed" for row in cases.values())
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 35, "test_release_stable_health": 58,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 19,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 221 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() <= cases.keys()
    assert all("test_release_window_archives" in name for name in cases.keys() - old.keys())
    print("PRIOR_XML=PASS PREVIOUS=221/221")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Для C нужны 243/243 и успешная сверка представленных XML. Для D дополнительно обязательны оба архива. При неверной сумме архива отметьте INPUTS=FAIL и не запускайте D. При ошибке сохраните первое свидетельство и перейдите к E. В 22 проверках пары архивов должны пройти 10 новых сценариев, включая отказ от другой пары, отсутствующего комплекта и несовпадающей установки. Если передан предыдущий XML, все его 221 имя должны сохраниться.

## C. Одно наблюдение на рабочем ThinkCentre

От обычного пользователя без подмены статуса или запуска сервиса. В одном процессе 20 минут через 10 секунд, при штатном завершении 121 чтение. Время выбрано с запасом относительно порога 15 минут по умолчанию в b5cbbdeb. Настроенный порог на этой машине в задании не считывается. Первый сбой не перезаписывайте новым запуском. В журнале разрешена только агрегация за тот же интервал и для того же экземпляра xgw.service через `--rotation-journal`. При ограничении доступа не повышайте права. Если журнал читать нельзя, исключите этот ключ и укажите SKIPPED. Журнал не является условием запуска D.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-mobile-ready.* ]]
[[ $contract_rc == 0 ]]
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
mkdir -m 700 "$pin/observe"
watch_rc=0
start=$SECONDS
date -u +%FT%TZ >"$pin/observe/start"
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONNOUSERSITE=1 \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src timeout -k 15s 22m \
    /usr/bin/python3 -B -P -m docs.helpers.release_health_watch --rotation-journal \
    >"$pin/observe/result.json" 2>"$pin/observe/read.log" || watch_rc=$?
date -u +%FT%TZ >"$pin/observe/end"
printf 'OBSERVATION RC=%s seconds=%s\n' "$watch_rc" "$((SECONDS-start))" | tee "$pin/observe/rc.log"
(cd "$pin/observe" && sha256sum result.json read.log rc.log start end >observe.sha256)
if [[ $watch_rc == 0 || $watch_rc == 3 ]]; then
    /usr/bin/python3 -I -B - "$pin/observe/result.json" "$watch_rc" <<'PY'
import json, sys
from collections import Counter
from pathlib import Path
path, rc = sys.argv[1:]
data = json.loads(Path(path).read_bytes())
rows = data["samples"]
counts = Counter(r["kind"] for r in rows)
assert len(rows) == data["completed"] + data["checkpoints"] + data["repeated"]
for field, kind in (("completed", "complete"), ("checkpoints", "checkpoint"), ("repeated", "repeat")):
    assert data[field] == counts[kind]
done = [r for r in rows if r["kind"] == "complete"]
assert data["completed_states"] == dict(Counter(r["state"] for r in done))
assert data["last_complete"] == (done[-1] if done else None)
assert data["last"] == (rows[-1] if rows else None)
assert all(r["rotation"]["decision"] is None for r in rows if r["kind"] == "checkpoint")
assert "ready" not in data and "host_ready" not in data
if rc == "3":
    assert data["status"] == "BLOCKED" and data["reason"] and not data["start_fresh_check"]
else:
    assert data["status"] == "OBSERVED" and data["reason"] is None
    assert len(rows) == 121 and 1199 <= rows[-1]["elapsed_s"] <= 1210 and done
    if data["start_fresh_check"]:
        assert all(r["state"] == "HEALTHY" and not r["issues"] for r in (done[-1], rows[-1]))
        assert not done[-1]["members"]["dead"] and not done[-1]["members"]["unmeasured"]
print("OBSERVATION=" + data["status"], "START_FRESH_CHECK=" + str(data["start_fresh_check"]))
PY
fi
~~~

Разберите локальные данные. В GitHub передайте только агрегаты.

* `RC=0` означает завершение диагностики. При сохраняющемся DEGRADED возможен успешный сбор данных и BLOCKED по готовности. `RC=3` при разрыве наблюдения означает недостаток надёжных данных. При смене процесса последовательность отбрасывается. Иной код означает сбой или тайм-аут. Не делайте выводов о стабильности по неполной серии.
* Отдельно сосчитайте завершённые измерения, промежуточные записи и повторы. Покажите распределение состояний и решений ротации по завершённым измерениям. Сопоставьте число промежуточных DEGRADED с числом завершённых DEGRADED. Для каждого типа укажите максимальный известный возраст отказа и число наблюдений с неизвестным возрастом. Зафиксируйте агрегаты последнего снимка и последнего завершённого измерения. Укажите доступные запасные и пути, состояние сборки и код решения при отказе. Не считайте отсутствие решения в checks отказом ротации.
* Для соседних завершённых измерений укажите `alive_to_dead`, `dead_to_alive`, `failed_again_after_recovery`, `roster_changes`, `removed_while_dead`, `completion_gaps`. В полной серии отсутствующие ключи events означают 0. Исчезновение участника, неизвестный результат и подтверждённое восстановление различайте. Длительность отказа из dead_since сообщайте только при доступном значении. Перестановка строк при том же составе не означает замены. Источник идентичности остаётся локальным.
* В `journal` укажите статус, число видимых записей и счётчики применения ротации, рейтинга, профиля, смен поколения, ошибок подготовки и watchdog. Не связывайте события причинно на основании одного совпадения времени. UNAVAILABLE, NO_VISIBLE_RECORDS, TRUNCATED, INCOMPLETE и SKIPPED не подтверждают нулевое число событий. Помощник ограничивает анализ 2000 записями. Не делайте вывод, что сбой вызван Xray, подпиской, сетевым режимом или RustDesk, без подтверждения.
* Если в C `start_fresh_check=false`, укажите READINESS=SKIPPED, HOST_READY=BLOCKED и причину. Не повторяйте наблюдение ради подходящего момента. Если `true`, обе копии архивов подтверждены и контроль C успешен, сразу выполните D один раз. В наблюдении нет разрешения на изменение системы.

## D. Новый строгий преддопуск, если выполнены условия C

Используйте тот же Bash и исходное окружение владельца для ярлыков XDG. Счётчик стабильного окна начинается с нуля. Для каждого запуска только чтение. Никаких действий с systemd. Без архивов или успешного C пропустите этот раздел.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-mobile-ready.* ]]
cd "$pin/src"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
[[ $watch_rc == 0 ]]
(cd "$pin/observe" && sha256sum --strict -c observe.sha256)
/usr/bin/python3 -I -B - "$pin/observe/result.json" <<'PY'
import json, sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_bytes())
assert data["status"] == "OBSERVED" and data["start_fresh_check"] is True
PY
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
    --strict-window --mobile-group >"$pin/ready/result.json" 2>"$pin/ready/read.log" || rc=$?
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

Проверка ждёт до 30 минут. Учитываются разные завершённые наблюдения одного процесса при неизменном составе участников. Повторы и промежуточные записи не увеличивают зачёт. При первом нарушении сохраните исходный результат, без повторного запуска ради PASS.

* RC=0 допускает HOST_READY=PASS только после проверки JSON, совпадения двух архивов, 636/636 файлов базы, 10/10 юнитов, пакета, команды запуска и ярлыков, актуального процесса, двух наблюдений systemd и стабильного HEALTHY минимум 300 с. Проверьте 37 отличий установленного дерева с кандидатом. Из 38 файлов архива только README.md не входит в /opt. Отдельно укажите фактические числа. Несовпадение или неполный результат блокируют обновление.
* RC=3 означает штатную блокировку. Перечислите коды blocked_by. Укажите число ожидающих перечитывания юнитов до и после, состояние systemd_recheck, reload_pending_only и отдельно health_window. Если единственный код SYSTEMD_RELOAD_PENDING, для следующего шага требуется отдельное решение владельца. При других причинах сначала разберите их. Никаких действий с systemd.
* RC=2, тайм-аут, сбой окружения или несовместимый JSON не подтверждают готовность. Для недоступных данных укажите BLOCKED и первую обезличенную причину, для ошибки кода или противоречивых данных FAIL. Оценивайте результаты диагностики и фактическую готовность раздельно.
* Запишите интервал в UTC, длительность, число завершённых проверок, повторов и промежуточных записей, оба временных интервала и причину остановки. Укажите числа живых, недоступных и неизмеренных участников, состояние демона и ярлыков без адресов и идентификаторов. Проверку необходимо повторить непосредственно перед согласованным обновлением.

## E. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-mobile-readiness-2026-12-27-3b33258b.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-mobile-readiness-2026-12-27-3b33258b <<'PY'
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

Отдельно укажите PIN, TREE, TARGET_HEADS, CONTRACTS, PRIOR_XML, OBSERVATION, WD_CYCLES, MEMBER_PATTERN, ROTATION_DELTA, READINESS, HOST_READY и общую оценку. Для C приведите значения из сводки помощника, без samples. Для D запишите фактические коды и причины или отметьте пропуск. Укажите доступность журнала, UTC начала и конца каждого раздела, фактическое число запусков, длительность и SHA-256 закрытых свидетельств, включая JUnit и манифесты. Сохраните локально исходные обезличенные данные. Для B укажите числа по семи группам, 10 новых сценариев, доступность предыдущего XML и число совпавших тестов. Для D приведите результаты проверки 37 отличий, 599 совпадений с R2, комплекта и обоих чтений systemd. Укажите точные SHA-256 архивов и флаг --mobile-group. Сохраните прежние свидетельства без изменений.

PASS по заданию требует принятой привязки и контрактов, полной серии наблюдения и успешного строгого HOST_READY с обоими архивами. При недоступной обязательной фазе или естественной блокировке укажите BLOCKED, при дефекте кода, нарушении целостности или противоречии результатов — FAIL. Оценивайте возможность установить отдельно от корректности помощника. При стабильном HEALTHY и HOST_READY=PASS разработчик подготовит актуальное ТЗ на обновление с проверкой и откатом. Для установки требуется отдельное решение владельца и резервная местная консоль. Даже после PASS укажите install_possible=false до согласования окна.

HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY остаются SKIPPED. Нативная сборка и CI уже приняты по 9f2517b6, повторять их не требуется. LIVE_RUSTDESK, LIVE_YOUTUBE и DAY_SELECTIVE остаются NOT_RUN. Не публикуйте XML, логи, снимки статуса, отдельные замеры, файлы готовности, пути, имена, идентификаторы, адреса, настройки и ключи. Планы и код не правьте.
