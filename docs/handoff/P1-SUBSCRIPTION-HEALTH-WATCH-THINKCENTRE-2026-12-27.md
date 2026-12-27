# ThinkCentre · P1 · Наблюдение за участниками VPN перед обновлением

**Flash · одно задание `p1-subscription-health-watch-2026-12-27-4274b088` · 27 декабря 2026 года.**

[Отчёт 5fd1b68f](https://github.com/1521572-lang/xgw/blob/5fd1b68faa0b93524a770c14e2676d6b3ce0b9af/docs/reports/p1-subscription-window-review-2026-12-27-bd7bf2e2.md) закрыл осмотр 24 кадров и проверку интерфейсов. Установка заблокирована. В 08:09–08:10 UTC первая серия закончилась при DEGRADED 4/5. В последнем снимке возраст отказа около 0,5 с, watchdog в фазе checks, доступно 64 запасных и 51 путь. Зафиксировано 4 завершённых измерения за 60,031 с наблюдения, 62,409 с между измерениями. Решение ротации по промежуточному снимку неизвестно. В обеих проверках systemd 5/5, ожидающих перечитывания 0 → 0. Оснований для daemon-reload по этому отчёту нет.

Определите, встречаются ли сейчас отказы в завершённых измерениях, восстанавливается ли тот же участник, повторяется ли отказ, меняется ли состав. Наблюдение начинается после инцидента и не доказывает судьбу того конкретного участника. Сопоставьте счётчики применений и ошибок в том же интервале, если журнал доступен обычному пользователю. Только при подходящем финальном состоянии один раз выполните прежний строгий преддопуск с нуля.

| Вход | Значение |
|---|---|
| [Код](https://github.com/1521572-lang/xgw/commit/4274b088a30001a53bb0b4ac60b566487f240b3c) | `4274b088a30001a53bb0b4ac60b566487f240b3c` |
| Родитель бандла | `bd7bf2e2b0f3ee3201e52077ac29e6179753032f` |
| Ref | `refs/heads/codex/subscription-health-watch-20261227` |
| Bundle SHA-256 | `232d8e72a3cccacad74b79ccf2eec592857e6d555707e43351c60f17e41d066b` |
| candidate.tar SHA-256 | `9c6f98cc739fb2327b12da2531a98ee3aae9924b3a5fd766f4714fb2062f87eb` |
| Отчёт и прежнее ТЗ | `5fd1b68faa0b93524a770c14e2676d6b3ce0b9af` / `255abd5d097a3d0221384cc1db368666798ea27d` |
| Контроль v0.2.0 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Контрольный Linux-архив v0.2.0, 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Архив подписок из репетиции, 2 223 007 байт | `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` |
| parent.tar SHA-256 | `3cad1d2857401f0e36c1fc09b7ea667f7cc708773ee0047235221b437ecfda7b` |

**Границы.** Только Flash на рабочем ThinkCentre. Обычный пользователь без sudo. Нужны временные файлы и чтение штатного снимка, состояния systemd, ограниченных счётчиков журнала xgw.service за период наблюдения и файлов для штатного преддопуска. Не читать рабочие конфигурации, БД или подписки. Не изменять приоритеты, службы, сеть, правила, режим, настройки, пороги ротации и действующие копии. Не запускать GUI, запросы панели, дополнительные пробы, проверку скорости или серверов, принудительную ротацию, daemon-reload, перезапуск, установку, откат, выпуск или слияние. VM, повторение CI, сборок и осмотра не нужны. Согласованного окна нет.

## A. Источники и предыдущий результат

Bash в корне полной копии на хосте. Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP и абсолютные XGW_BASELINE_ARCHIVE, XGW_UPGRADE_ARCHIVE для сохранённых файлов из отчёта 5fd1b68f. Не перезаписывайте входы. Зафиксируйте UTC старта. Перед началом убедитесь, что пары отчётов этого задания ещё нет на GitHub.

~~~bash
set -euo pipefail
umask 077
task=$TASK_SHA
code=4274b088a30001a53bb0b4ac60b566487f240b3c
parent=bd7bf2e2b0f3ee3201e52077ac29e6179753032f
ref=refs/heads/codex/subscription-health-watch-20261227
report=5fd1b68faa0b93524a770c14e2676d6b3ce0b9af
prior=255abd5d097a3d0221384cc1db368666798ea27d
pair=docs/reports/p1-subscription-window-review-2026-12-27-bd7bf2e2
old=a433622221c81fa6270696ac14428bf54b99c929
card=docs/handoff/P1-SUBSCRIPTION-HEALTH-WATCH-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-health-watch.bundle
[[ $EUID != 0 && $task =~ ^[0-9a-f]{40}$ ]]
test "$(git rev-parse --is-shallow-repository)" = false
pool=8510bc167cd52cbfecad5e4c7f388e01c0551397
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$pool" "$target" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^^")" = "$prior"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
for file in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
test "$(git rev-parse "$prior^")" = 179b380c2f2f1840126dfe81fc2de2caa7b8622f
git show "$report:$pair.md" | sha256sum | grep -Fx '350ebc52d1e6efd66a7a9dbfa7439c47e8c3429aee50c9c3c6e374e9dd5f159f  -'
git show "$report:$pair.json" | sha256sum | grep -Fx 'f3e4c42e13af4e016306813274de1da37ed1dd00ed1bdfd7724ae8cdafdc954e  -'
git show "$prior:docs/handoff/P1-SUBSCRIPTION-WINDOW-REVIEW-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx 'eabcd5c79dc1667fe2ad77cbc385200c3876761d0155f597e698653618a952bd  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-subscription-window-review.bundle" | sha256sum | grep -Fx 'b8b7fdc46ed589cd2311b79ed114fa3f10a5b834a32fa5e2d0605b4aa4d8c44c  -'
pin=$(mktemp -d /var/tmp/xgw-health-watch.XXXXXXXX)
mkdir "$pin"/{input,candidate}
git show "$task:$card" | sha256sum | tee "$pin/card.sha256"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 232d8e72a3cccacad74b79ccf2eec592857e6d555707e43351c60f17e41d066b "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git show -s --format=%P "$parent")" = 81a2ef1a7190e353cc3f2bb217151b85a967645b
git diff --name-only "$parent" "$code" >"$pin/helpers"
diff -u - "$pin/helpers" <<'LIST'
docs/helpers/release_health_watch.py
tests/test_release_health_watch.py
LIST
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
sha256sum "$pin/helpers" | grep -Fx "a9503015c86661e8b5e7e6ee76068b24ba1bf43310f6f56202f3962f7ed80117  $pin/helpers"
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '3cad1d2857401f0e36c1fc09b7ea667f7cc708773ee0047235221b437ecfda7b  -'
ship=(README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --exit-code "$parent^" "$code" -- "${ship[@]}"
git diff --name-only "$pool" "$code" -- "${ship[@]}" >"$pin/pool-names"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
git diff --name-only "$old" "$code" -- "${ship[@]}" >"$pin/changed"
(cd "$pin" && sha256sum --strict -c - <<'FILES'
a9d96e10d5f83bab479150f4a7a7f256b176cb4716848c4940b5db144a8f8e6e  changed
2e7028d6d9c4953e8fa54561b15b52b3e70df3b824f4e409b84fc4386ef39764  pool-names
d184065e6badba490184d067e9fdefed5a10f826e643caa01b45102216cc02dd  names
FILES
)
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 9c6f98cc739fb2327b12da2531a98ee3aae9924b3a5fd766f4714fb2062f87eb candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
/usr/bin/python3 -I -B "$pin/candidate/docs/helpers/release_integration_preflight.py" \
    --repo "$(git rev-parse --show-toplevel)" --accepted "$parent" --candidate "$code" \
    --target "$pool" --target "$target" >"$pin/TREE.json"
/usr/bin/python3 -I -B - "$pin" "$code" "$parent" "$pool" "$target" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
code, parent, pool, target = sys.argv[2:]
data = json.loads((root / "TREE.json").read_bytes())
assert data["ok"] is True and data["accepted"] == parent and data["candidate"] == code
assert data["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
for row, rev, ahead in zip([data["accepted_history"], *data["targets"]],
                           (parent, pool, target), (1, 10, 54), strict=True):
    assert row == dict(target=rev, target_only=0, candidate_only=ahead)
print("TREE=PASS FILES=710 CHANGED=0")
PY
git -c http.version=HTTP/1.1 ls-remote --heads origin \
    refs/heads/main refs/heads/integration/proton-ui-20261211 | tee "$pin/target-heads.txt"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" | grep -Fx "$(printf '%s\t%s' "$code" "$ref")"
git show "$report:$pair.json" >"$pin/input/previous.json"
printf '%s  %s\n' f3e4c42e13af4e016306813274de1da37ed1dd00ed1bdfd7724ae8cdafdc954e previous.json >>"$pin/input/sources.sha256"
python3 -I -B - "$pin" "$task" "$code" "$parent" "$ref" "$report" "$prior" "$pair" <<'PY' >"$pin/identity.json"
import hashlib, json, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1])
task, code, parent, ref, report, prior, pair = sys.argv[2:]
def sha(path):
    return hashlib.sha256((root / path).read_bytes()).hexdigest()
def git(*args):
    return subprocess.check_output(["git", *args])
prev = json.loads((root / "input/previous.json").read_bytes())
assert (prev["candidate"], prev["task_sha"]) == (parent, prior)
assert prev["candidate_tar_sha256"] == "3cad1d2857401f0e36c1fc09b7ea667f7cc708773ee0047235221b437ecfda7b"
assert prev["bundle_sha256"] == "b8b7fdc46ed589cd2311b79ed114fa3f10a5b834a32fa5e2d0605b4aa4d8c44c"
assert prev["card_sha256"] == "eabcd5c79dc1667fe2ad77cbc385200c3876761d0155f597e698653618a952bd"
assert prev["status"] == prev["host_ready"]["status"] == "BLOCKED"
assert prev["contracts"]["passed"] == prev["contracts"]["total"] == 178
assert prev["ui_capture"]["frames_saved"] == prev["ui_visual"]["frames_viewed"] == 24
assert prev["outcomes"]["UI_CAPTURE"] == prev["outcomes"]["UI_VISUAL"] == "PASS"
assert prev["outcomes"]["UI_MANUAL"] == "BLOCKED"
ready = prev["readiness"]
assert ready["rc"] == 3 and ready["blocked_by"] == [
    "XGW_GATEWAY_NOT_HEALTHY", "XGW_MEMBERS_UNAVAILABLE", "XGW_WATCHDOG_INCOMPLETE"]
assert ready["snapshot"]["members"] == {"alive": 4, "dead": 1, "unmeasured": 0}
assert ready["systemd_recheck"]["pending_before"] == ready["systemd_recheck"]["pending_after"] == 0
assert ready["systemd_recheck"]["state"] == "STABLE"
assert ready["archives"]["baseline"] == prev["inputs"]["files"]["baseline.tar.gz"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert ready["archives"]["upgrade"] == prev["inputs"]["files"]["candidate.tar.gz"] == "b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e"
assert prev["candidate_tar_sha256"] == prev["inputs"]["files"]["candidate.tar"]
order = ("candidate.tar", "previous.json", "names", "baseline.tar.gz", "candidate.tar.gz", "unit-qt-environment.txt")
manifest = "".join(prev["inputs"]["files"][name] + "  " + name + "\n" for name in order).encode()
expected = "266eb00b066897f6c57ac8a03c71953e4bbe06130853dfe7dab96bdd05326a85"
assert hashlib.sha256(manifest).hexdigest() == prev["inputs"]["sources_sha256"] == expected
files = {"from_old_changed_list": "changed", "pool_names": "pool-names", "names": "names"}
changes = {}
for (key, name), count in zip(files.items(), (18, 24, 33), strict=True):
    assert len((root / name).read_bytes().splitlines()) == count
    changes[key + "_count"] = count
    changes[key + "_sha256"] = sha(name)
print(json.dumps(dict(
    job_id="p1-subscription-health-watch-2026-12-27-4274b088", candidate=code, parent=parent, task_sha=task,
    task_sha256=(root / "card.sha256").read_text().split()[0],
    card_sha256=(root / "card.sha256").read_text().split()[0],
    bundle_ref=ref, bundle_sha256=sha("code.bundle"), candidate_tar_sha256=sha("input/candidate.tar"),
    parent_tar_sha256=prev["candidate_tar_sha256"], prior_report_sha=report, prior_task_sha=prior,
    prior_report_md_sha256=hashlib.sha256(git("show", report + ":" + pair + ".md")).hexdigest(),
    prior_report_json_sha256=sha("input/previous.json"), supply_changes=changes,
    previous_sources_sha256=expected, control_source="30bff0adb238e87b833bdc267fc7cb5741235d5e",
    control_archive_expected_sha256="ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236",
    candidate_archive_expected_sha256="b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e",
    helper_files_sha256=sha("helpers"), tree_sha256=sha("TREE.json")
), indent=2))
PY
cat "$pin/identity.json"
install -m 0400 "$pin/names" "$pin/input/"
printf '%s  %s\n' d184065e6badba490184d067e9fdefed5a10f826e643caa01b45102216cc02dd names >>"$pin/input/sources.sha256"
copy_input() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "$name" | tee -a "$pin/inputs.log"
    elif [[ "$src" = /* ]] && printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -; then
        install -m 0400 -- "$src" "$pin/input/$name"
        printf '%s  %s\n' "$digest" "$name" >>"$pin/input/sources.sha256"
    else
        printf '%s=FAIL\n' "$name" | tee -a "$pin/inputs.log"
    fi
}
copy_input "${XGW_BASELINE_ARCHIVE:-}" baseline.tar.gz ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
copy_input "${XGW_UPGRADE_ARCHIVE:-}" candidate.tar.gz b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
echo SOURCE_PIN=PASS
~~~

Сверьте обе целевые ветки с 30bff0ad. Любое движение запишите отдельно. При ошибке привязки отчёта, исходников или ТЗ остановитесь. При отсутствии архивов доступны тесты и отдельное наблюдение. Любое расхождение архива отразите как FAIL, не подменяйте вход. Без обеих подтверждённых копий раздел D заблокирован.

## B. Изолированные контракты на фикстурах

На синтетических данных. Укажите TEST_PY при наличии готового окружения с pytest. Сохраняйте сырые данные только в приватном временном каталоге. Временная шкала и ввод-вывод в тестах наблюдения подменены. Не используйте для них рабочий статус. Установка зависимостей на хосте не требуется.

~~~bash
cd "$pin/candidate"
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && $EUID != 0 ]]
mkdir -m 700 "$pin/contract-home" "$pin/contract-tmp"
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_release_health_watch.py \
    tests/test_release_stable_health.py tests/test_release_measured_health.py \
    tests/test_release_systemd_recheck.py tests/test_release_archive_window_readiness.py \
    tests/test_rotation_journal.py 2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
if [[ $contract_rc == 0 ]]; then
    /usr/bin/python3 -I -B - "$pin/contracts.xml" <<'PY'
import sys
import xml.etree.ElementTree as ET
cases = ET.parse(sys.argv[1]).findall(".//testcase")
assert cases and not any(c.find(key) is not None for c in cases for key in ("failure","error","skipped"))
groups = {name: sum(c.get("classname", "").split(".")[-1] == name for c in cases)
          for name in ("test_release_health_watch", "test_release_stable_health",
                       "test_release_measured_health", "test_release_systemd_recheck",
                       "test_release_archive_window_readiness", "test_rotation_journal")}
assert groups["test_release_health_watch"] == 34, groups
assert sum(groups.values()) == len(cases) and all(groups.values()), groups
print("CONTRACTS=PASS", groups, "TOTAL", len(cases))
PY
fi
~~~

Проверьте 34 новых сценария, прежний строгий допуск, измерение состояния и учёт применения ротации. Особое внимание к мёртвому участнику, который исчез из списка, к повторному отказу после восстановления, смене процесса, подмене fingerprint одноимённым тегом, пропущенным наблюдениям и отсутствующему журналу. Проверка не должна раскрывать исходные значения. К разделу C переходите только при принятой привязке и успешных контрактах. При недоступности тестового окружения укажите BLOCKED.

## C. Одно наблюдение на рабочем ThinkCentre

От обычного пользователя без подмены статуса или запуска сервиса. В одном процессе 20 минут через 10 секунд, при штатном завершении 121 чтение. Время выбрано с запасом относительно порога 15 минут по умолчанию в b5cbbdeb. Настроенный порог на этой машине в задании не считывается. Первый сбой не перезаписывайте новым запуском. В журнале разрешена только агрегация за тот же интервал и для того же экземпляра xgw.service через `--rotation-journal`. При ограничении доступа не повышайте права. Если журнал читать нельзя, исключите этот ключ и укажите SKIPPED. Журнал не является условием запуска D.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-health-watch.* ]]
cd "$pin/candidate"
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
[[ $EUID != 0 && $pin = /var/tmp/xgw-health-watch.* ]]
cd "$pin/candidate"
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
new=b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e
[[ $(stat -c %s "$pin/input/baseline.tar.gz") = 2210773 ]]
[[ $(stat -c %s "$pin/input/candidate.tar.gz") = 2223007 ]]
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
    --strict-window >"$pin/ready/result.json" 2>"$pin/ready/read.log" || rc=$?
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
    assert data["registered_units"]["expected"] == data["registered_units"]["matched"] == 10
    assert data["systemd"]["checked"] == data["systemd_recheck"]["second"]["checked"] == 5
    assert data["release_bundle"]["source"] == "VALID"
    assert data["release_bundle"]["target"] == "MATCH"
print("WINDOW_CHECK=" + gate["state"], "RELOAD_ONLY=" + str(gate["reload_pending_only"]))
PY
fi
~~~

Проверка ждёт до 30 минут. Учитываются разные завершённые наблюдения одного процесса при неизменном составе участников. Повторы и промежуточные записи не увеличивают зачёт. При первом нарушении сохраните исходный результат, без повторного запуска ради PASS.

* RC=0 допускает HOST_READY=PASS только после проверки JSON, совпадения двух архивов, 636/636 файлов базы, 10/10 юнитов, пакета, команды запуска и ярлыков, актуального процесса, двух наблюдений systemd и стабильного HEALTHY минимум 300 с. Сравните ожидаемые 32 отличия установленного дерева с кандидатом (README.md в /opt не входит). Отдельно укажите фактические числа. Несовпадение или неполный результат блокируют обновление.
* RC=3 означает штатную блокировку. Перечислите коды blocked_by. Укажите число ожидающих перечитывания юнитов до и после, состояние systemd_recheck, reload_pending_only и отдельно health_window. Если единственный код SYSTEMD_RELOAD_PENDING, для следующего шага требуется отдельное решение владельца. При других причинах сначала разберите их. Никаких действий с systemd.
* RC=2, тайм-аут, сбой окружения или несовместимый JSON не подтверждают готовность. Для недоступных данных укажите BLOCKED и первую обезличенную причину, для ошибки кода или противоречивых данных FAIL. Оценивайте результаты диагностики и фактическую готовность раздельно.
* Запишите интервал в UTC, длительность, число завершённых проверок, повторов и промежуточных записей, оба временных интервала и причину остановки. Укажите числа живых, недоступных и неизмеренных участников, состояние демона и ярлыков без адресов и идентификаторов. Проверку придётся обновить перед будущей установкой.

## E. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-subscription-health-watch-2026-12-27-4274b088.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-subscription-health-watch-2026-12-27-4274b088 <<'PY'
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

Отдельно укажите PIN, TREE, TARGET_HEADS, CONTRACTS, OBSERVATION, WD_CYCLES, MEMBER_PATTERN, ROTATION_DELTA, READINESS, HOST_READY и общую оценку. Для C приведите значения из сводки помощника, без samples. Для D запишите фактические коды и причины или отметьте пропуск. Укажите доступность журнала, UTC начала и конца каждого раздела, фактическое число запусков, длительность и SHA-256 закрытых свидетельств, включая JUnit и манифесты. Сохраните локально исходные обезличенные данные. Если сохранилась пара ready.sha256 и result.json от 5fd1b68f, отдельно сравните их SHA-256 с `3d9d75d87016e287fd96beafed65e1c85b4c1c661d3aad427c27a1246f9068ef` и `7b956f0cefc936acf9129fb32d6ca7763ef02c900c8d8f7793c7c50191223dec`. При её отсутствии укажите PRIOR_LOCAL=NOT_AVAILABLE. Старые свидетельства не меняйте.

PASS по заданию требует принятой привязки и контрактов, полной серии наблюдения и успешного строгого HOST_READY с обоими архивами. При недоступной обязательной фазе или естественной блокировке укажите BLOCKED, при дефекте кода, нарушении целостности или противоречии результатов — FAIL. Оценивайте возможность установить отдельно от корректности помощника. При стабильном HEALTHY и HOST_READY=PASS разработчик подготовит актуальное ТЗ на обновление с проверкой и откатом. Для установки требуется отдельное решение владельца и резервная местная консоль.

HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY остаются SKIPPED. LIVE_RUSTDESK, LIVE_YOUTUBE и DAY_SELECTIVE остаются NOT_RUN. Не публикуйте XML, логи, снимки статуса, отдельные замеры, файлы готовности, пути, имена, идентификаторы, адреса, настройки и ключи. Планы и код не правьте.
