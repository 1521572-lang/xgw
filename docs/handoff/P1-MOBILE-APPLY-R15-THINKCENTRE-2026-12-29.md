# ThinkCentre · P1 · Установка XGW с группой «Мобильный интернет»

**Flash · задание `p1-mobile-apply-r15-2026-12-29-ef1021ee` · 29 декабря 2026 года.**

Владелец поручил установить обновление на рабочий XGW сразу после успешных тестов. [R14](https://github.com/1521572-lang/xgw/blob/79551afd074db3d40d95dcfeafbc93bffbd75c40/docs/reports/p1-mobile-apply-r14-2026-12-29-49eb6c9a.md) завершился до запуска установщика. За 846 с повторной проверки четыре файла изменились относительно копии, снятой до неё. Задания a9cf4bef и 92e6727f закрыты. Однократное разрешение на установку указанного архива R2 с группой «Мобильный интернет» и возврат исходной версии при отказе сохраняется.

После полного PASS по ТЗ 6ae180d7 с HOST_READY=PASS опубликуйте отчёт и сразу переходите к этому заданию. Подтверждение разработчика и повторное согласование не требуются. При BLOCKED, FAIL, пропуске обязательного этапа или отсутствии отчёта остановитесь до применения. Если установщик уже запускался, остановитесь и сверяйте фактическое состояние. Подготовьте новый закрытый каталог. Копию создайте непосредственно после успешной повторной строгой проверки. Сверьте все файлы, включая конфигурации Xray, sing-box, поколение и last-good. При расхождении остановитесь до применения.

| Поле | Закреплённое значение |
| --- | --- |
| [Преддопуск](https://github.com/1521572-lang/xgw/blob/6ae180d775bc12a781b2e054f657c325ceb8b1e4/docs/handoff/P1-MOBILE-R2-BACKUP-WINDOW-THINKCENTRE-2026-12-29.md) | `6ae180d775bc12a781b2e054f657c325ceb8b1e4` |
| SHA-256 карточки преддопуска | `2a73c71de49d3dd587aea21ab122743f43cd412eb81e8958c508083b51feeb55` |
| Кандидат проверки | `ef1021ee30ed00043e88d4d327949dbb5a099212` |
| Родитель и основа бандла | `49eb6c9a7615a1780ad7bc1f06eed017b3ae4a9d` |
| Ветка | `refs/heads/codex/mobile-r2-backup-window-20261229` |
| Бандл | `docs/handoff/artifacts/xgw-p1-mobile-r2-backup-window.bundle` |
| SHA-256 бандла | `226598ff41487fdec96c5b9a48da22a4e98ef3dfc2560ca1043d0af6b3318e98` |
| candidate.tar | `efc576840f0c533e69774a7f51d3828c72bddb10afd455ac0bdc0300656498bc` |
| parent.tar | `c8a93fe4ff026d8cb9529278feef11588e2418884db76eeededf9ee9c5cf2037` |
| Рабочая версия b5cbbdeb, v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Новый архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| Отпечаток GUI до и после | `567839ff1b755248` → `0ca812dfc4852181` |

[Группа и два интерфейса](https://github.com/1521572-lang/xgw/blob/359730283e1b5ed9e78252677b28d2207998e72b/docs/reports/p0-mobile-subscription-group-r2-2026-12-27-cf36f302.md) · [Репетиция и откат](https://github.com/1521572-lang/xgw/blob/475faa044ada2cda8995bdf90293ab11a609ba2b/docs/reports/p1-mobile-archive-2026-12-27-48d4a69f.md) · [Нативная сборка и закрытие пропуска](https://github.com/1521572-lang/xgw/blob/9f2517b64a09726aab3f66acc645c43c4d65955e/docs/reports/p1-mobile-native-2026-12-27-4a2b6445.md).

**Условия.** Используйте локальную консоль ThinkCentre с доступом к восстановлению при потере сети и графическую сессию владельца. Сначала точная команда с sudo -n. Если нужен пароль, запросите его только в местном окне. При отсутствии консоли, прав, времени на откат или проверенной копии остановитесь до применения. Штатный установщик может перезапустить XGW, сетевые службы и ядра. Сохраните существующие настройки, версии ядер, режимы, маршруты и пользовательские данные. Без --force, uninstall, обновления пакетов или ядер, принудительной ротации, изменения подписок, закрепления серверов, переключения zapret2, изменения политики RustDesk, публикации сборки, слияния и выпуска. Разрешены проверки действующего маршрута, установка, проверка и необходимый откат в одном окне. При любом результате сохраните первое свидетельство. Не повторяйте установку.

## A. Привязка к опубликованной приёмке

В корне полной копии Git задайте APPLY_TASK_SHA и APPLY_TASK_SHA256 из NEXT_STEP, READY_DIR как абсолютный путь к приватному каталогу `pin` из 6ae180d7. Используйте Bash от обычного пользователя. Запишите UTC начала. Запускайте только после публикации обеих частей отчёта преддопуска. Сохраните идентификатор его коммита, а также обе контрольные суммы. Сверьте отсутствие отчёта установки и параллельной операции. При наличии предыдущей попытки сначала проверьте её фактический исход.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${READY_DIR:?} = /var/tmp/xgw-r2-backup-window.* ]]
[[ ${APPLY_TASK_SHA:?} =~ ^[0-9a-f]{40}$ && ${APPLY_TASK_SHA256:?} =~ ^[0-9a-f]{64}$ ]]
pin_dir=$(mktemp -d /var/tmp/xgw-mobile-apply.XXXXXXXX)
task=$APPLY_TASK_SHA
card=docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md
pair=docs/reports/p1-mobile-r2-swap-evidence-2026-12-29-49eb6c9a
result=docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee
ref=refs/heads/codex/mobile-r2-backup-window-20261229
code=ef1021ee30ed00043e88d4d327949dbb5a099212
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
git -c http.version=HTTP/1.1 fetch --no-tags origin refs/heads/docs/thinkcentre-updates
head=$(git rev-parse FETCH_HEAD)
git merge-base --is-ancestor "$task" "$head"
test "$(git rev-parse "$task^")" = 6ae180d775bc12a781b2e054f657c325ceb8b1e4
test "$(git rev-parse "$task^^")" = 79551afd074db3d40d95dcfeafbc93bffbd75c40
test "$(git rev-parse "$task^^^")" = c589a367d7b559da82360bb25f6f6815fcb429a1
test "$(git rev-parse "$task^^^^")" = e665bd433649ea67f3083bd944a1c35bbcb7f9ea
git show a9cf4bef95a227b491141f48887e0d06f330eacc:docs/handoff/artifacts/xgw-p1-mobile-r2-swap-evidence.bundle | sha256sum | grep -Fx '03a7df105061f74ca49a1f4563b5a9e0fb0244392786efe9b56bc235189ae519  -'
git show a9cf4bef95a227b491141f48887e0d06f330eacc:docs/handoff/P1-MOBILE-R2-SWAP-EVIDENCE-THINKCENTRE-2026-12-29.md | sha256sum | grep -Fx 'f4f88dc94a2c05ee90b89366563d90d2379f3212d03e2785c994aa538d911bd3  -'
git show 92e6727f20aa39bd9627e78e54daf4c09457a0bb:docs/handoff/P1-MOBILE-APPLY-R14-THINKCENTRE-2026-12-29.md | sha256sum | grep -Fx 'd4009976cd80c7399f6d2cb55f61620fda3048c6b58db7c169b17d3a1bd2c987  -'
git show c589a367d7b559da82360bb25f6f6815fcb429a1:docs/reports/p1-mobile-r2-swap-evidence-2026-12-29-49eb6c9a.json | sha256sum | grep -Fx 'd0bbdca58ba5229933a3d9eef9dc4c61937954078800ed162cd51853c4abbda8  -'
git show c589a367d7b559da82360bb25f6f6815fcb429a1:docs/reports/p1-mobile-r2-swap-evidence-2026-12-29-49eb6c9a.md | sha256sum | grep -Fx 'b69251b1e571a6f795654c01844025f660a7f1d1a7ff9d8c8ddbfe8dd019721b  -'
git show 79551afd074db3d40d95dcfeafbc93bffbd75c40:docs/reports/p1-mobile-apply-r14-2026-12-29-49eb6c9a.json | sha256sum | grep -Fx '9442b2a562e1caeb5a4bf6833b9126d2f167232151430dc79651be8e40d63d1f  -'
git show 79551afd074db3d40d95dcfeafbc93bffbd75c40:docs/reports/p1-mobile-apply-r14-2026-12-29-49eb6c9a.md | sha256sum | grep -Fx '6fb187f752a127db33864fd03998aad9fda61e7173c1d773cc89cfec3178b052  -'
git merge-base --is-ancestor 79551afd074db3d40d95dcfeafbc93bffbd75c40 "$task"
test "$(git log -1 --format=%H "$head" -- "$card")" = "$task"
git show "$task:$card" | sha256sum | grep -Fx "$APPLY_TASK_SHA256  -"
git show "$head:docs/handoff/NEXT_STEP.md" | grep -F "$task" | grep -F "$APPLY_TASK_SHA256"
for suffix in md json; do
    if git cat-file -e "$head:$result.$suffix" 2>/dev/null; then exit 1; fi
done
prior=$(git log -1 --format=%H "$head" -- "$pair.json")
[[ "$prior" =~ ^[0-9a-f]{40}$ ]]
test "$(git log -1 --format=%H "$head" -- "$pair.md")" = "$prior"
git merge-base --is-ancestor "$task" "$prior"
test "$head" = "$prior"
test "$(git rev-parse "$prior^")" = "$(git log -1 --format=%H "$head" -- docs/handoff/NEXT_STEP.md)"
git show "$prior:$pair.json" >"$pin_dir/readiness.json"
git show "$prior:$pair.md" >"$pin_dir/readiness.md"
git show 6ae180d775bc12a781b2e054f657c325ceb8b1e4:docs/handoff/P1-MOBILE-R2-BACKUP-WINDOW-THINKCENTRE-2026-12-29.md | sha256sum | grep -Fx '2a73c71de49d3dd587aea21ab122743f43cd412eb81e8958c508083b51feeb55  -'
git show 6ae180d775bc12a781b2e054f657c325ceb8b1e4:docs/handoff/artifacts/xgw-p1-mobile-r2-backup-window.bundle >"$pin_dir/code.bundle"
printf '%s  %s\n' 226598ff41487fdec96c5b9a48da22a4e98ef3dfc2560ca1043d0af6b3318e98 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
test "$(git show -s --format=%P "$code")" = 49eb6c9a7615a1780ad7bc1f06eed017b3ae4a9d
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin_dir/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin_dir/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin_dir/heads"
done
(cd "$READY_DIR/input" && sha256sum --strict -c sources.sha256)
(cd "$READY_DIR/ready" && sha256sum --strict -c ready.sha256)
(cd "$READY_DIR/observe" && sha256sum --strict -c observe.sha256)
grep -Fx CONTRACTS=PASS "$READY_DIR/contracts.pass"
grep -E '^READINESS RC=0 seconds=[0-9]+$' "$READY_DIR/ready/rc.log"
install -m 0400 "$READY_DIR/input/"{candidate.tar,baseline.tar.gz,candidate.tar.gz,names} "$pin_dir/"
cd "$pin_dir"
cat >sources.sha256 <<'PINS'
efc576840f0c533e69774a7f51d3828c72bddb10afd455ac0bdc0300656498bc  candidate.tar
ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236  baseline.tar.gz
2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e  candidate.tar.gz
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
sha256sum --strict -c sources.sha256
test "$(stat -c %s baseline.tar.gz)" = 2210773
test "$(stat -c %s candidate.tar.gz)" = 2231692
/usr/bin/python3 -I -B - "$READY_DIR" "$task" "$APPLY_TASK_SHA256" "$prior" <<'PY' >identity.json
import hashlib, json, sys
from pathlib import Path
root = Path(sys.argv[1])
task, card, previous = sys.argv[2:]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
report = json.loads(Path("readiness.json").read_bytes())
identity = json.loads((root / "identity.json").read_bytes())
assert report["schema"] == 1 and report["job_id"] == "p1-mobile-r2-backup-window-2026-12-29-ef1021ee"
for key, value in identity.items():
    assert report[key] == value, key
assert report["candidate"] == "ef1021ee30ed00043e88d4d327949dbb5a099212" and report["task_sha"] == "6ae180d775bc12a781b2e054f657c325ceb8b1e4"
assert report["card_sha256"] == "2a73c71de49d3dd587aea21ab122743f43cd412eb81e8958c508083b51feeb55" and report["bundle_sha256"] == "226598ff41487fdec96c5b9a48da22a4e98ef3dfc2560ca1043d0af6b3318e98"
assert report["candidate_tar_sha256"] == "efc576840f0c533e69774a7f51d3828c72bddb10afd455ac0bdc0300656498bc" and report["parent_tar_sha256"] == "c8a93fe4ff026d8cb9529278feef11588e2418884db76eeededf9ee9c5cf2037"
assert report["prior_report_sha"] == "c589a367d7b559da82360bb25f6f6815fcb429a1" and report["prior_task_sha"] == "a9cf4bef95a227b491141f48887e0d06f330eacc"
assert report["health_report_sha"] == "79551afd074db3d40d95dcfeafbc93bffbd75c40"
assert report["parent"] == report["bundle_base"] == "49eb6c9a7615a1780ad7bc1f06eed017b3ae4a9d"
assert report["bundle_ref"] == "refs/heads/codex/mobile-r2-backup-window-20261229"
assert report["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert report["inputs"]["sources_sha256"] == sha(root / "input/sources.sha256")
assert report["contracts"]["tests"] == report["contracts"]["passed"] == 413 and report["contracts"]["rc"] == 0
assert report["contracts"]["groups"]["test_release_stable_health"] == 92
assert report["contracts"]["groups"]["test_release_health_watch"] == 142
assert report["contracts"]["groups"]["test_release_backup_window"] == 14
assert report["contracts"]["groups"]["test_rotation_journal"] == 34
assert report["tree"]["release_inputs"]["changed"] == [] and report["tree"]["candidate_only"] == 82
assert report["contracts"]["failed"] == report["contracts"]["skipped"] == 0
assert report["readiness"]["rc"] == 0 and report["install_possible"] is True
assert report["artifacts"]["contracts_xml"] == sha(root / "contracts.xml")
assert report["artifacts"]["ready_result"] == sha(root / "ready/result.json")
assert report["artifacts"]["observation_result"] == sha(root / "observe/result.json")
observation = json.loads((root / "observe/result.json").read_bytes())
assert observation["status"] == "OBSERVED" and observation["start_fresh_check"] is True
assert report["observation"]["checkpoint_failures"] == observation["checkpoint_failures"]
assert report["observation"]["start_fresh_check"] is True and report["observation"]["rc"] == 0
assert observation["profile_quiet_limit_s"] == 5400 and 2 <= len(observation["samples"]) <= 541
assert observation["profile_activity"]["current_s"] >= 300
assert observation["profile_activity"]["required_s"] == 300 and observation["last"]["elapsed_s"] <= 5400
assert observation["profile_activity"]["samples"] == len(observation["samples"])
assert report["observation"]["profile_activity"] == observation["profile_activity"]
for key in ("roster_resets", "last_roster_reset_s", "swap_attempts"):
    assert report["observation"][key] == observation[key]
resets, last_reset = observation["roster_resets"], observation["last_roster_reset_s"]
assert type(resets) is int and 0 <= resets <= len(observation["samples"])
assert (resets == 0) == (last_reset is None)
attempts = observation["swap_attempts"]
assert isinstance(attempts, list) and len(attempts) == resets
assert all(entry["paired"] is True and
           entry["added"] == entry["removed"] == entry["from_spares"] == entry["to_spares"] == 1
           for entry in attempts)
if resets:
    assert observation["last"]["elapsed_s"] - last_reset >= 300
assert observation["last"]["kind"] == "complete" and observation["last"] == observation["last_complete"]
assert observation["last"]["rotation"]["assembly_state"] == "idle"
assert observation["last"]["state"] == "HEALTHY" and not observation["last"]["issues"]
assert observation["last"]["members"]["alive"] == 5
assert observation["last"]["members"]["dead"] == observation["last"]["members"]["unmeasured"] == 0
for name in ("baseline.tar.gz", "candidate.tar.gz", "candidate.tar", "names"):
    assert report["inputs"]["files"][name] == sha(Path(name))
outcomes = report["outcomes"]
assert outcomes["PRIOR_XML"] in ("PASS", "NOT_AVAILABLE")
if outcomes["PRIOR_XML"] == "PASS":
    assert sha(root / "input/prior.xml") == "c5da8af62137b04f2f53dc51835f155b84304f2f0d9cce7973a9eceb836d6738"
assert outcomes["OBSERVATION"] in ("PASS", "OBSERVED")
for phase in ("PIN", "TREE", "INPUTS", "CONTRACTS", "READINESS", "HOST_READY"):
    assert outcomes[phase] == "PASS", phase
assert outcomes["TARGET_HEADS"] == "MATCH" and outcomes["OVERALL"] == "PASS"
assert outcomes["APPLY"] == outcomes["HOST_SUDO"] == "SKIPPED"
assert "FAIL" not in outcomes.values()
from xml.etree import ElementTree
contracts = ElementTree.parse(root / "contracts.xml").findall(".//testcase")
assert len(contracts) == 413 and len({(case.get("classname"), case.get("name")) for case in contracts}) == 413
assert sum(case.get("name", "").startswith("test_backup_window_") for case in contracts) == 14
assert not any(case.find(tag) is not None for case in contracts for tag in ("error", "failure", "skipped"))
assert sha(root / "input/previous.json") == "d0bbdca58ba5229933a3d9eef9dc4c61937954078800ed162cd51853c4abbda8"
assert sha(root / "input/health.json") == "9442b2a562e1caeb5a4bf6833b9126d2f167232151430dc79651be8e40d63d1f"
prior = json.loads((root / "input/previous.json").read_bytes())
assert prior["status"] == prior["outcomes"]["HOST_READY"] == prior["outcomes"]["READINESS"] == "PASS"
assert prior["install_possible"] is True and prior["candidate"] == report["parent"]
assert prior["task_sha"] == report["prior_task_sha"] and prior["card_sha256"] == "f4f88dc94a2c05ee90b89366563d90d2379f3212d03e2785c994aa538d911bd3"
assert prior["bundle_sha256"] == "03a7df105061f74ca49a1f4563b5a9e0fb0244392786efe9b56bc235189ae519" and prior["candidate_tar_sha256"] == report["parent_tar_sha256"]
assert prior["archive_sha256"] == report["archive_sha256"] and prior["contracts"]["passed"] == 399
assert prior["artifacts"]["contracts_xml"] == "c5da8af62137b04f2f53dc51835f155b84304f2f0d9cce7973a9eceb836d6738"
assert prior["tree_sha256"] == "cf4d7f364bd564321a5cca8e9089b6ce3adea3f3423cdd2ee50b4e9b6fabad80"
assert report["tree_sha256"] == sha(root / "tree.json")
assert prior["tree"]["release_inputs"]["changed"] == []
assert prior["artifacts"]["observation_result"] == "4a7f1bbaaee6f7f696702cbe1cd58497d83edda013f2060188d814a913a36e43"
assert prior["artifacts"]["ready_result"] == "e4116aa6f0fbfffa2999559961e8f94a19abeae08f09db0bc5b638b4d5e13682"
assert prior["artifacts"]["transition_log"] == "100ce398e2a99e60df7710ccf1d75aacf433aec16adaf678ef60cf78e049645a"
assert prior["readiness"]["health_window"]["measurement_span_s"] == 311.328
assert prior["observation"]["roster_resets"] == 1 and prior["observation"]["swap_attempts"][0]["paired"] is True
health = json.loads((root / "input/health.json").read_bytes())
assert health["status"] == "BLOCKED" and health["outcomes"]["HOST_READY"] == "PASS"
assert health["task_sha"] == "92e6727f20aa39bd9627e78e54daf4c09457a0bb" and health["card_sha256"] == "d4009976cd80c7399f6d2cb55f61620fda3048c6b58db7c169b17d3a1bd2c987"
assert health["candidate"] == report["parent"] and health["bundle_sha256"] == prior["bundle_sha256"]
assert health["archive_sha256"] == report["archive_sha256"] and health["confirmed_bundle_sha256"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert health["prior_report_sha"] == report["prior_report_sha"] and health["prior_task_sha"] == prior["task_sha"]
assert health["prior_report_md_sha256"] == "b69251b1e571a6f795654c01844025f660a7f1d1a7ff9d8c8ddbfe8dd019721b" and health["prior_report_json_sha256"] == sha(root / "input/previous.json")
assert health["artifacts"]["final_readiness_json"] == "9815ea46c7550715db84033e42a8596b465ce183cce5e011c6d66a41eb5667f0"
assert health["artifacts"]["payload_tar"] == "f75d0e6d6531290ce5671ef447edc42823ab955f47da6b3bfab127f81c4d3262"
assert health["artifacts"]["state_db_backup"] == "6dd5b00023a19322c483c484a8d9233fb5a6041281875b6af099bfb5ec3ca4ee"
assert health["pre_apply_final_readiness"]["rc"] == 0 and health["pre_apply_final_readiness"]["measurement_span_s"] == 319.134
assert health["first_error"]["code"] == "PAYLOAD_DRIFT" and health["first_error"]["drifted_files_count"] == 4
assert health["first_error"]["saved_compare_rc"] == 0 and health["first_error"]["live_compare_rc"] == 1
assert health["confirmed_version"] == "b5cbbdeb" and health["outcomes"]["APPLY"] == "SKIPPED"
assert health["apply_started"] is health["update_started"] is health["rollback_required"] is False
assert report["artifacts"]["transition_log"] == sha(root / "transition.log")
assert (root / "transition.log").read_text().strip() == f"TRANSITION seconds={report['transition_s']}"
assert type(report["transition_s"]) is int and report["transition_s"] >= 0
assert report["prior_report_json_sha256"] == sha(root / "input/previous.json")
assert report["prior_report_json_sha256"] == "d0bbdca58ba5229933a3d9eef9dc4c61937954078800ed162cd51853c4abbda8"
assert report["prior_report_md_sha256"] == "b69251b1e571a6f795654c01844025f660a7f1d1a7ff9d8c8ddbfe8dd019721b"
assert report["health_report_json_sha256"] == sha(root / "input/health.json")
assert sum(case.get("name") == "test_cli_passes_wait_for_members"
           and case.get("classname", "").endswith("test_release_stable_health")
           for case in contracts) == 1
print(json.dumps(dict(schema=1, job_id="p1-mobile-apply-r15-2026-12-29-ef1021ee", task_sha=task, task_sha256=card,
    card_sha256=card, candidate=report["candidate"], parent=report["parent"],
    bundle_base=report["bundle_base"], bundle_ref=report["bundle_ref"],
    bundle_sha256=report["bundle_sha256"], candidate_tar_sha256=report["candidate_tar_sha256"],
    parent_tar_sha256=report["parent_tar_sha256"], archive_sha256=report["archive_sha256"],
    baseline_sha256=sha(Path("baseline.tar.gz")), prior_report_sha=previous,
    prior_task_sha=report["task_sha"], prior_report_md_sha256=sha(Path("readiness.md")),
    prior_report_json_sha256=sha(Path("readiness.json"))), indent=2))
PY
cat >check-ready.py <<'PY'
import hashlib, json, sys
from pathlib import Path
root = Path(__file__).resolve().parent
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
gate = json.loads(Path(sys.argv[1]).read_bytes())
assert gate["archives"] == dict(baseline_sha256=sha(root / "baseline.tar.gz"),
                                upgrade_sha256=sha(root / "candidate.tar.gz"))
assert gate["window_check"]["state"] == "CHECKS_PASSED" and not gate["blocked_by"]
assert "member_followup" not in gate
assert not gate["window_check"]["missing_checks"] and gate["daemon_snapshot"] == "current"
assert gate["health_window"]["required_s"] == 300
assert gate["health_window"]["stable"] and gate["health_window"]["completed"] >= 2
assert gate["health_window"]["longest_idle_s"] >= 300
assert 0 <= gate["health_window"]["idle_resets"] <= gate["health_window"]["busy_reads"]
assert 0 <= gate["health_window"]["measurement_resets"] <= gate["health_window"]["unmeasured_reads"]
assert min(gate["health_window"]["observed_s"], gate["health_window"]["measurement_span_s"]) >= 300
assert gate["health_window"]["observed_s"] <= 1800
assert gate["health_window"]["reason"] is None
assert gate["snapshot"]["state"] == "HEALTHY" and gate["snapshot"]["ready"]
assert gate["snapshot"]["measured_health_required"]
assert gate["snapshot"]["rotation"]["assembly_state"] == "idle"
members = gate["snapshot"]["members"]
assert members["alive"] == 5 and not members["dead"] and not members["unmeasured"]
installed = gate["installed"]
assert installed["state"] == "BASELINE" and installed["expected"] == installed["matched_baseline"] == 636
assert installed["matched_candidate"] == 599 and installed["changed"] == 37
assert gate["registered_units"]["matched"] == gate["registered_units"]["expected"] == 10
assert gate["systemd"]["confirmed"] == gate["systemd_recheck"]["second"]["confirmed"] == 5
assert gate["systemd_recheck"]["state"] == "STABLE"
assert gate["systemd"]["checked"] == gate["systemd_recheck"]["second"]["checked"] == 5
assert gate["release_bundle"]["source"] == "VALID" and gate["release_bundle"]["target"] == "MATCH"
assert gate["session_desktop_entrypoint"]["state"] == "MATCH"
assert gate["desktop_entrypoints"] and all(v == "MATCH" for v in gate["desktop_entrypoints"].values())
print("STRICT_WINDOW=PASS")
PY
/usr/bin/python3 -I -B check-ready.py "$READY_DIR/ready/result.json"
sha256sum check-ready.py >check-ready.sha256
mkdir -m 700 candidate
tar -xf candidate.tar -C candidate
cd candidate
mapfile -t changes <"$pin_dir/names"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin_dir/baseline.tar.gz" --previous-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --archive "$pin_dir/candidate.tar.gz" --sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --source "$pin_dir/candidate" "${changes[@]}" | tee "$pin_dir/DELTA.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=38' "$pin_dir/DELTA.log"
~~~

Сопоставьте сохранённые результаты с отчётом по SHA-256, включая contracts.xml, результат наблюдения и готовность. Для условий B сохраните и сверьте хеши этих файлов с опубликованными свидетельствами. Для контрактов нужны 413/413 без пропусков, включая test_cli_passes_wait_for_members, 142 проверки наблюдения и 34 проверки журнала. Сверьте все 14 новых test_backup_window_ и массив swap_attempts с наблюдением R15. При любом неподтверждённом обмене остановитесь до применения. При смене процесса, деградации или изменении установки после преддопуска не используйте прежний PASS. Если отсутствует хотя бы одно обязательное свидетельство, завершите задание без применения. Окончательная проверка непосредственно перед установкой проводится в C.

## B. Местная консоль и подготовка закрытого каталога

В B подготовьте проверенные архивы и проверьте исходное состояние. Резервную копию снимите в C после успешного повторного строгого преддопуска. Проверьте доступность локальной консоли и сохранение доступа в случае пропадания сети. Подтвердите работающую сессию владельца, достаточное место для копии, её распаковки и возврата. Сохраните локально исходную картину служб, активного поколения, сетевых ролей LAN/WAN, DHCP, маршрутов, защиты и подключённых клиентов. Сверьте настройки и убедитесь в отсутствии незавершённых операций. До и после проверьте HTTPS через штатный прокси и обычный клиентский путь. Для контроля обычного пути используйте штатный vpn_control, с привязкой к выходу. Выполняйте только эту проверку в текущем режиме и без переключения маршрутов. При недоступной атрибуции остановитесь до обновления.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin_dir = /var/tmp/xgw-mobile-apply.* ]]
test -s "$pin_dir/identity.json"
test ! -e "$pin_dir/APPLY.started"
verify_route() {
    local phase=$1
    sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
        PYTHONPATH=/opt/xgw/lib /usr/bin/python3 -B -P -m xgw.desync.vpn_control \
        --live --route >"$pin_dir/vpn-$phase.json" || return 1
    /usr/bin/python3 -I -B - "$pin_dir/vpn-$phase.json" <<'PY'
import json, sys
from pathlib import Path
result = json.loads(Path(sys.argv[1]).read_bytes())
ordinary = result["paths"]["http_in"]
assert ordinary["http"] == 200 and ordinary["bytes"] > 0
route = ordinary["accepted_route"]
assert route["state"] == "observed" and route["group"] in ("xray", "sing-box")
print("VPN=PASS", route["group"])
PY
}
verify_route before
stage=$(sudo -n mktemp -d /var/backups/xgw-mobile-r2.XXXXXXXX)
sudo -n chmod 0700 "$stage"
sudo -n install -m 0600 -- "$pin_dir/candidate.tar" "$pin_dir/baseline.tar.gz" \
    "$pin_dir/candidate.tar.gz" "$pin_dir/names" "$pin_dir/sources.sha256" "$stage/"
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    /bin/bash -se -- "$stage" "$HOME" <<'ROOT'
set -euo pipefail
umask 077
stage=$1
gui_home=$2
[[ "$stage" == /var/backups/xgw-mobile-r2.* && "$gui_home" = /* ]]
cd "$stage"
sha256sum --strict -c -- sources.sha256
sha256sum --strict -c - <<'FIXED'
efc576840f0c533e69774a7f51d3828c72bddb10afd455ac0bdc0300656498bc  candidate.tar
ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236  baseline.tar.gz
2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e  candidate.tar.gz
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
FIXED
mkdir -m 700 -- candidate baseline unpacked saved
tar -xf candidate.tar -C candidate
tar -xzf baseline.tar.gz -C baseline
tar -xzf candidate.tar.gz -C unpacked
test -f baseline/xgw/packaging/install.sh
test -f unpacked/xgw/packaging/install.sh
export PYTHONPATH="$stage/candidate:$stage/candidate/src"
# Проверить версии, зависимости и отсутствие уже начатой операции обновления.
python3 -B -P - "$stage/unpacked/xgw" <<'PY'
import sys
import hashlib
import json
import time
from pathlib import Path
from xgw import config, cores
from xgw.install import Installer
from xgw.paths import Paths
from docs.helpers.install_code_readiness import PENDING
from docs.helpers import install_code_runtime as runtime, install_code_live as live
from docs.helpers.release_archive_window_readiness import daemon_identity, _measured_health_reasons, _member_keys
from docs.helpers import install_code_readiness as files

paths = Paths(Path("/"))
cfg, _ = config.load(paths.config_file)
installer = Installer(cfg, paths, source_root=Path(sys.argv[1]))
facts = installer.facts()
assert not facts.packages and not installer.problems(facts)
assert cfg.managed.mobile_lists is False
installed = files.readiness(Path("baseline/xgw"), Path("unpacked/xgw"), paths.root)
assert installed["state"] == "BASELINE" and installed["matched_baseline"] == 636
assert installed["changed"] == 37 and installed["matched_candidate"] == 599
assert files.release_bundle_status(Path("unpacked/xgw"), paths.root)["target"] == "MATCH"
assert installer._xray_fits(facts.xray_version) and installer._singbox_fits(facts.singbox_version)
assert not cores.pending_updates(paths)
assert not any(path.exists() for path in (paths.api_dirty_file, paths.pending_config_file,
              paths.singbox_pending_file, paths.cores_request_file))
assert not any((paths.root / path).exists() or (paths.root / path).is_symlink()
               for path in PENDING)
assert not cfg.panel.enabled or installer.has_qt()
identity = daemon_identity()
assert identity is not None
snapshot = runtime.read_snapshot(paths.root)
assert runtime.snapshot_time_state(snapshot.get("updated"), time.time(),
                                   not_before=identity.started) == "fresh"
assert not runtime.snapshot_reasons(snapshot, fresh=True)
assert not _measured_health_reasons(snapshot, allow_checkpoint=True)
slot, port = runtime.runtime(paths.root, time.time())
live.https(port)
settings = runtime.settings(paths.root)
with paths.xray_bin.open("rb") as stream:
    xray_sha = hashlib.file_digest(stream, "sha256").hexdigest()
with paths.singbox_bin.open("rb") as stream:
    singbox_sha = hashlib.file_digest(stream, "sha256").hexdigest()
assert daemon_identity() == identity
assert not snapshot.get("pending_restart")
assert snapshot.get("capture", {}).get("mode") == "on"
keys = _member_keys(snapshot["members"])
assert keys is not None and len(keys) == 5
Path("runtime-opening.json").write_text(json.dumps({
    "invocation": identity.invocation, "slot": slot, "port": port,
    "since": snapshot["since"], "alive": len(snapshot["members"]),
    "members": sorted(map(list, keys)),
    "settings": settings, "xray_sha256": xray_sha, "singbox_sha256": singbox_sha,
}))
print("INSTALL_PREREQUISITES=PASS")
PY
sha256sum -- runtime-opening.json >opening.sha256
df -h -- "$stage" /opt/xgw /var/lib/xgw
printf 'STAGE=PASS\n'
ROOT
printf '%s\n' "$stage" >"$pin_dir/stage.path"
~~~

Сверьте контекст сеанса, готовность к возврату и доступность нужных полномочий. В B зафиксируйте состояние служб и маршрут до обновления. Не используйте каталог прежней попытки.

## C. Применение в согласованном окне

Запустите блок C целиком в одном сеансе. Повторите строгий преддопуск с нуля, используя исходный XDG графического пользователя. После его успешной проверки сразу снимите свежую резервную копию в новом каталоге. В начале и конце копирования проверьте процесс, измерения, состав и счётчик сборок. Сохраните все десять юнитов, включая два шаблона, действующее поколение sing-box, сетевые настройки, систему, ярлыки и отдельную согласованную копию БД. Сверьте каждую запись payload.tar с живой системой и с распакованной копией. При дрейфе, изменении счётчика сборок, невозможности сверки или отказе любого шага остановитесь до применения. Не повторяйте копирование ради PASS. При queued, building, ready или явном alive=null требуется новый непрерывный интервал 300 секунд с полным набором измерений. Общий предел наблюдения 30 минут. Проверьте срок действия прав в местной консоли перед началом и при необходимости подтвердите их там же. Приведённый ниже блок определяет функцию проверки и для последующего отката. При первом отказе преддопуска сохраните исходный результат и остановитесь до применения. При наличии member_followup включите дополнительные данные в отчёт, сохранив исходный BLOCKED. Убедитесь, что все предыдущие этапы прошли. Сверьте контекст сеанса и целостность копии перед единственным запуском. На время установки держите локальную консоль открытой. Сохраните время начала и код выхода. При зависании проверьте состояние транзакции и не запускайте второй установщик.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $stage = /var/backups/xgw-mobile-r2.* ]]
test ! -e "$pin_dir/APPLY.started"
test ! -e "$pin_dir/FINAL-READINESS.json"
test ! -e "$pin_dir/BACKUP.start"
(cd "$pin_dir" && sha256sum --strict -c sources.sha256)
cd "$pin_dir/candidate"
verify_installed() {
post_rc=0
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage/candidate:$stage/candidate/src" \
    /usr/bin/python3 -B -P - "$stage" "$1" <<'PY' >"$pin_dir/$1.log" 2>&1 || post_rc=$?
import hashlib
import json
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

from xgw.install import UNIT_FILES
from xgw.paths import Paths
from docs.helpers import install_code_readiness as files
from docs.helpers import install_code_runtime as runtime, install_code_live as live
from docs.helpers.release_archive_window_readiness import daemon_identity, systemd_registration
from docs.helpers import release_archive_window_readiness as window
from xgw import config, cores

stage = Path(sys.argv[1])
before = json.loads((stage / "runtime-before.json").read_text())
paths = Paths(Path("/"))
rollback = sys.argv[2] == "rollback"
source = stage / ("baseline/xgw" if rollback else "unpacked/xgw")
installed = files.readiness(stage / "baseline/xgw", stage / "unpacked/xgw", paths.root)
assert installed["state"] == ("BASELINE" if rollback else "CANDIDATE")
assert installed["expected"] == 636 and installed["changed"] == 37
assert installed["matched_baseline" if rollback else "matched_candidate"] == 636
assert not any(
    installed[key] for key in ("missing", "extra", "drift")
)
units = files.registered_units(source, paths.root, list(UNIT_FILES))
assert units["matched"] == 10 and not units["missing"] and not units["modified"]
bundle = files.release_bundle_status(source, paths.root)
assert bundle == {"source": "VALID", "target": "MATCH", "version": "1.0.9"}
registration = systemd_registration()
assert registration["checked"] == registration["confirmed"] == 5
assert not cores.pending_updates(paths)
assert not any(path.exists() for path in (paths.api_dirty_file, paths.pending_config_file,
              paths.singbox_pending_file, paths.cores_request_file))
if not rollback:
    cfg, _ = config.load(paths.config_file)
    assert cfg.managed.mobile_lists is False
deadline = time.monotonic() + 180
while True:
    identity = daemon_identity()
    try:
        snapshot = runtime.read_snapshot(paths.root)
        if (identity is None or identity.invocation == before["invocation"]
                or runtime.snapshot_time_state(snapshot.get("updated"), time.time(),
                                               not_before=identity.started) != "fresh"
                or runtime.snapshot_reasons(snapshot, fresh=True)
                or window._measured_health_reasons(snapshot)):
            raise runtime.StateError("post-update snapshot unready")
        slot, port = runtime.runtime(paths.root, time.time())
        if daemon_identity() != identity:
            raise runtime.StateError("daemon changed during verification")
    except (OSError, ValueError, KeyError, TypeError) as error:
        if time.monotonic() >= deadline:
            raise RuntimeError("no fresh healthy daemon after update") from error
        time.sleep(2)
    else:
        break
assert slot == before["slot"] and port == before["port"]
settings = runtime.settings(paths.root)
for key in ("etc/xgw/config.toml", "etc/xgw/panel.json"):
    assert settings[key] == before["settings"][key], key
for core, path in (("xray", paths.xray_bin), ("singbox", paths.singbox_bin)):
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == before[core + "_sha256"]
metadata = json.loads((stage / "db-metadata.json").read_text())
with closing(sqlite3.connect(paths.db_file.as_uri() + "?mode=ro", uri=True, timeout=5)) as db:
    assert db.execute("PRAGMA quick_check").fetchall() == [("ok",)]
    assert db.execute("PRAGMA user_version").fetchone()[0] == metadata["version"]
live.https(port)
assert daemon_identity() == identity
assert runtime.gui_snapshot(paths.root)["ready"]
assert not any((paths.root / path).exists() for path in files.PENDING)
with (stage / "packages.txt").open() as pkg:
    import subprocess
    current = subprocess.check_output(
        ["dpkg-query", "-W", "-f=${binary:Package} ${Version}\\n"], text=True)
    assert sorted(current.splitlines()) == sorted(pkg.read().splitlines())
assert window.systemd_registration() == registration
assert all(value == "MATCH" for value in window.desktop_entrypoints(paths.root).values())
first_observed = snapshot["watchdog"]["health_observed"]
until = time.monotonic() + 180
while True:
    current = runtime.read_snapshot(paths.root)
    assert daemon_identity() == identity
    assert not runtime.snapshot_reasons(
        current, fresh=runtime.snapshot_time_state(current.get("updated"), time.time()) == "fresh")
    assert not window._measured_health_reasons(current, allow_checkpoint=True)
    if (current["watchdog"]["phase"] == "complete"
            and current["watchdog"]["health_observed"] > first_observed):
        break
    if time.monotonic() >= until:
        raise RuntimeError("no second complete health observation")
    time.sleep(2)
print("HEALTH=PASS", "ALIVE", len(current["members"]), "DEAD 0 UNMEASURED 0")
print("POST_FILES=PASS FILES=636 UNITS=10 BUNDLE=1.0.9")
print("POST_RUNTIME=PASS CORES=MATCH SETTINGS=MATCH DB=OK")
PY
printf 'POST %s RC=%s\n' "$1" "$post_rc"
return "$post_rc"
}
final_rc=0
final_started=$SECONDS
env -i HOME="$HOME" LANG=C.UTF-8 PATH=/usr/bin:/bin PYTHONPATH=.:src PYTHONNOUSERSITE=1 \
    XDG_DATA_HOME="${XDG_DATA_HOME:-}" XDG_DATA_DIRS="${XDG_DATA_DIRS:-}" TMPDIR="$pin_dir" \
    timeout -k 15s 35m /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --root / --archive "$pin_dir/candidate.tar.gz" --sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --baseline-archive "$pin_dir/baseline.tar.gz" --baseline-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --systemd --systemd-recheck --unit-directives --desktop-entrypoints \
    --session-desktop-entrypoint --require-measured-health --require-stable-health \
    --strict-window --mobile-group --wait-for-idle-window --wait-for-fresh-members --follow-member-failure >"$pin_dir/FINAL-READINESS.json" 2>"$pin_dir/FINAL-READINESS.log" || final_rc=$?
printf 'FINAL_READINESS RC=%s seconds=%s\n' "$final_rc" "$((SECONDS-final_started))" | tee "$pin_dir/FINAL-READINESS.rc"
test "$final_rc" -eq 0
(cd "$pin_dir" && sha256sum --strict -c check-ready.sha256)
/usr/bin/python3 -I -B "$pin_dir/check-ready.py" "$pin_dir/FINAL-READINESS.json"
printf 'FINAL_STRICT=PASS\n'
date -u +%FT%TZ >"$pin_dir/BACKUP.start"
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    /bin/bash -se -- "$stage" "$HOME" <<'ROOT'
set -euo pipefail
umask 077
stage=$1
gui_home=$2
[[ "$stage" == /var/backups/xgw-mobile-r2.* && "$gui_home" = /* ]]
cd "$stage"
sha256sum --strict -c -- sources.sha256 opening.sha256
test ! -e payload.tar
test ! -e state.db.backup
test ! -e runtime-before.json
test ! -e backup-boundary.json
export PYTHONPATH="$stage/candidate:$stage/candidate/src"
/usr/bin/python3 -B -P - <<'PY'
import json
from pathlib import Path
from docs.helpers import release_backup_window as backup

opening = json.loads(Path("runtime-opening.json").read_bytes())
anchor = backup.sample(Path("/"), opening)
Path("backup-boundary.json").write_text(json.dumps(anchor))
Path("runtime-before.json").write_text(json.dumps(dict(opening, settings=anchor["settings"])))
print("BACKUP_START=PASS")
PY
# Файлы всех десяти юнитов, в том числе локально отличающиеся.
python3 -B -P - <<'PY' >unit-paths.txt
from xgw.install import UNIT_FILES
for unit in UNIT_FILES:
    print("etc/systemd/system/" + unit)
PY
mapfile -t units <unit-paths.txt
test "${#units[@]}" -eq 10
for relative in "${units[@]}"; do
    unit=${relative##*/}
    if [[ "$unit" == *@.service ]]; then
        printf '%s TEMPLATE\n' "$unit"
        continue
    fi
    systemctl show "$unit" -p LoadState -p ActiveState -p UnitFileState -p NeedDaemonReload
done >unit-status.txt
dpkg-query -W -f='${binary:Package} ${Version}\n' | LC_ALL=C sort >packages.txt
paths=(opt/xgw etc/xgw usr/local/bin/xgw usr/local/share/applications/xgw-panel.desktop
       var/lib/xgw/backup "${units[@]}")
for relative in "${paths[@]}"; do test -e "/$relative"; done
optional=(etc/sysctl.d/90-xgw.conf etc/dnsmasq.d/xgw.conf etc/xdg/autostart/xgw-tray.desktop
          var/lib/xgw/cores.json var/lib/xgw/last-good.json var/lib/xgw/panel-token
          var/lib/xgw/status-token "${gui_home#/}/.config/xgw/tray.json")
for relative in "${optional[@]}"; do
    if [[ -e "/$relative" || -L "/$relative" ]]; then
        paths+=("$relative")
    else
        printf '%s\n' "$relative" >>absent-before.txt
    fi
done
if [[ ! -e /opt/xgw/zapret2/1.0.9 && ! -L /opt/xgw/zapret2/1.0.9 ]]; then
    printf '%s\n' opt/xgw/zapret2/1.0.9 >>absent-before.txt
fi
# Отдельные сетевые резервные копии для восстановления только затронутых настроек.
network=()
for relative in etc/NetworkManager/system-connections etc/ufw; do
    if [[ -d "/$relative" ]]; then network+=("$relative"); fi
done
if (( ${#network[@]} )); then
    tar --create --acls --xattrs --numeric-owner --file network.tar --directory=/ -- "${network[@]}"
    tar --compare --acls --xattrs --numeric-owner --file network.tar --directory=/
fi
printf '%s\n' "${paths[@]}" >payload-paths.txt
du -sh -- /opt/xgw /etc/xgw /var/lib/xgw
df -h -- "$stage" /opt/xgw /var/lib/xgw
tar --create --format=pax --acls --xattrs --numeric-owner --exclude='__pycache__' --file payload.tar --directory=/ -- "${paths[@]}"
tar --compare --acls --xattrs --numeric-owner --file payload.tar --directory=/
tar --extract --acls --xattrs --numeric-owner --same-owner --same-permissions \
    --delay-directory-restore --file payload.tar --directory saved
tar --compare --acls --xattrs --numeric-owner --file payload.tar --directory saved
# SQLite Online Backup API: отдельная согласованная копия, без копирования WAL/SHM.
timeout -k 5s 120s /usr/bin/python3 -I -B - <<'PY'
import json
import os
import sqlite3
import stat
from contextlib import closing
from pathlib import Path

source = Path("/var/lib/xgw/state.db")
target = Path("state.db.backup")
assert not target.exists()
with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True, timeout=5)) as db:
    assert db.execute("PRAGMA quick_check").fetchall() == [("ok",)]
    version = db.execute("PRAGMA user_version").fetchone()[0]
    with closing(sqlite3.connect(target)) as backup:
        db.backup(backup)
        assert backup.execute("PRAGMA quick_check").fetchall() == [("ok",)]
        assert backup.execute("PRAGMA user_version").fetchone()[0] == version
metadata = source.stat()
Path("db-metadata.json").write_text(json.dumps({
    "uid": metadata.st_uid, "gid": metadata.st_gid,
    "mode": stat.S_IMODE(metadata.st_mode), "version": version,
}))
os.chmod(target, 0o600)
print("DATABASE_BACKUP=PASS")
PY
sha256sum -- payload.tar state.db.backup db-metadata.json unit-paths.txt payload-paths.txt \
    runtime-opening.json opening.sha256 runtime-before.json backup-boundary.json unit-status.txt packages.txt >backup.sha256
for optional_file in network.tar absent-before.txt; do
    if [[ -f "$optional_file" ]]; then sha256sum -- "$optional_file" >>backup.sha256; fi
done
sha256sum --strict -c -- backup.sha256
sync -f "$stage"
printf 'BACKUP=PASS\n'
ROOT
date -u +%FT%TZ >"$pin_dir/BACKUP.end"
sudo -n /bin/bash -ec 'cd "$1"; sha256sum --strict -c -- sources.sha256 backup.sha256
    tar --compare --acls --xattrs --numeric-owner --file payload.tar --directory=saved
    if [[ -f network.tar ]]; then tar --compare --acls --xattrs --numeric-owner --file network.tar --directory=/; fi
    if [[ -f absent-before.txt ]]; then
        while IFS= read -r path; do test ! -e "/$path" && test ! -L "/$path" || exit 1; done <absent-before.txt
    fi
    tar --compare --acls --xattrs --numeric-owner --file payload.tar --directory=/' bash "$stage"
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage/candidate:$stage/candidate/src" \
    /usr/bin/python3 -B -P - "$stage" <<'PY'
import json
import sys
from pathlib import Path
from docs.helpers import release_backup_window as backup
from docs.helpers.release_archive_window_readiness import systemd_registration
from docs.helpers import install_code_readiness as files
from xgw import cores
from xgw.install import UNIT_FILES
from xgw.paths import Paths

root = Path("/")
stage = Path(sys.argv[1])
before = json.loads((stage / "runtime-before.json").read_text())
anchor = json.loads((stage / "backup-boundary.json").read_text())
assert anchor["settings"] == before["settings"]
assert not cores.pending_updates(Paths(root))
assert not any((root / key).exists() for key in files.PENDING)
assert files.readiness(stage / "baseline/xgw", stage / "unpacked/xgw", root)["state"] == "BASELINE"
assert files.registered_units(stage / "baseline/xgw", root, list(UNIT_FILES))["matched"] == 10
assert files.release_bundle_status(stage / "unpacked/xgw", root)["target"] == "MATCH"
assert systemd_registration()["confirmed"] == 5
assert not any(path.exists() for path in (Paths(root).api_dirty_file,
    Paths(root).pending_config_file, Paths(root).singbox_pending_file, Paths(root).cores_request_file))
backup.sample(root, before, previous=anchor)
print("BACKUP_END=PASS")
print("FINAL_HOST_READY=PASS")
PY
apply_rc=0
printf 'APPLY_STARTED %s\n' "$(date -u +%FT%TZ)" >"$pin_dir/APPLY.started"
sudo -n /usr/bin/sh "$stage/unpacked/xgw/packaging/install.sh" --yes \
    >"$pin_dir/INSTALL.log" 2>&1 || apply_rc=$?
printf 'INSTALL RC=%s\n' "$apply_rc" | tee "$pin_dir/apply.rc"
~~~

Если установщик вернул ненулевой код или не завершил транзакцию, переходите к E. Если он завершился с RC=0, сразу выполните D. При неудаче любой обязательной проверки после изменения установки переходите к E в том же окне. Не подменяйте результат дополнительными попытками установки.

## D. Приёмка установленного XGW

~~~bash
test "$apply_rc" -eq 0
verify_installed upgrade
verify_route after
~~~

Проверьте все обязательные службы и отсутствие неожиданных перезапусков. Подтвердите свежий HEALTHY в двух разных завершённых измерениях нового процесса, доступность Xray и действующего поколения sing-box, отсутствие перехода на прямой выход. Сравните состояние LAN/WAN, DHCP, клиентский HTTPS, активные правила и защиту с исходным состоянием. Сопоставьте фактические версии и хеши ядер, состояние комплектов и учётных данных, настройки и целостность SQLite. Сверьте системный и пользовательский ярлыки. Рост статистики и журнала в SQLite допустим.

Из графической сессии владельца проверьте точный отпечаток установленного Qt из нового кода.

~~~bash
/usr/bin/python3 -I -B - <<'PY'
import sys
from pathlib import Path
lib = Path("/opt/xgw/lib")
sys.path[:0] = [str(lib), str(lib / "xgw/_desktop")]
from vpn_ui import main_xgw
from xgw.gui import app
assert Path(app.__file__).resolve() == lib / "xgw/gui/app.py"
assert Path(main_xgw.__file__).resolve() == lib / "xgw/_desktop/vpn_ui/main_xgw.py"
assert main_xgw._instance_stamp(False) == "0ca812dfc4852181"
print("GUI_STAMP=PASS")
PY
~~~

Откройте штатное окно XGW от имени владельца. Проверьте обновление окна, трей, список отвечающих серверов и метрики. Обновите веб-панель без кеша. Сверьте ответы /, /zapret2 и /api/state, загрузку app.js, app.css и index.html с установленными файлами. Используйте действующую локальную сессию без публикации кода входа или данных подписок. Проверьте, что /api/state возвращает `mobile_lists=false` и массив `mobile_servers`. При наличии строк с пометками «белые списки», «бел. списки» и мобильными списками проверьте их отдельную группу и блокировку выбора в Qt и веб-панели. В обычных списках, среди действующих участников и запасных их быть не должно. Сверьте также псевдонимы по отпечатку. При пустой группе зафиксируйте ноль и результаты принятой проверки на синтетических данных. Не добавляйте записи в подписки и не включайте разрешение для мобильной группы. При успешном завершении оставьте новую версию работающей и сохраните путь отката. Укажите APPLY=PASS, UPDATE=PASS, ROLLBACK=AVAILABLE.

## E. Возврат к b5cbbdeb при отказе

Сохраните первичную ошибку, состояние служб и результаты сверки файлов. Если установка не началась или штатный установщик уже восстановил исходное состояние, проверьте его и исключите лишний перезапуск. При частичном обновлении дождитесь завершения установщика. Если есть незавершённая транзакция файлов, используйте принятый `recover_pending` из `docs.helpers.proton_code_live` с распакованным R2 после остановки xgw.service и подтверждения отсутствия параллельной операции. При неясном состоянии сохраните свидетельства и остановитесь до выяснения причин.

Перед возвратом подтвердите SHA-256 исходного архива и копии. Изменённые config.toml и panel.json восстановите по проверенной резервной копии с владельцами, правами и метаданными. При совместимой исправной БД сохраните текущие данные. При повреждении или несовместимости сначала остановите всех писателей, изолируйте отклонённую БД и связанные WAL, SHM и journal, затем восстановите проверенную копию через атомарную замену с исходными UID, GID и mode. Не заменяйте сетевые настройки целиком.

~~~bash
set -euo pipefail
[[ $EUID != 0 && $stage = /var/backups/xgw-mobile-r2.* ]]
test -s "$pin_dir/APPLY.started"
sudo -n /bin/bash -ec 'cd "$1"
    sha256sum --strict -c -- sources.sha256 backup.sha256
    tar --compare --acls --xattrs --numeric-owner --file payload.tar --directory=saved' bash "$stage"
restore_rc=0
sudo -n /usr/bin/sh "$stage/baseline/xgw/packaging/install.sh" --yes \
    >"$pin_dir/ROLLBACK-INSTALL.log" 2>&1 || restore_rc=$?
printf 'ROLLBACK_INSTALL RC=%s\n' "$restore_rc"
test "$restore_rc" -eq 0
sudo -n /bin/bash -ec 'cd "$1"
    tar --compare --acls --xattrs --numeric-owner --file payload.tar \
        --directory=/ --files-from unit-paths.txt' bash "$stage"
verify_installed rollback
verify_route restored
~~~

При расхождении локальных юнитов восстановите только изменённые файлы и их исходные метаданные из payload.tar. Сверьте enablement и при изменении фрагментов выполните штатное перечитывание и возврат эффективных служб с местной консоли. Проверьте исходные 636 файлов, 10 юнитов, настройки, БД, комплект 1.0.9, режимы, контрольные HTTPS, LAN/WAN и отпечаток GUI `567839ff1b755248`. Убедитесь в работоспособности панели и в двух завершённых измерениях HEALTHY. Если штатный возврат не завершился, сохраните копию и сведения для восстановления. Не запускайте повторное обновление. Укажите ROLLBACK=PASS только после подтверждения работоспособности исходной версии. При частичном возврате или отказе сразу сообщите владельцу фактическое состояние и сохраните резервную копию.

## F. Отчёт

В ветке docs/thinkcentre-updates одним коммитом добавьте только `docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.{md,json}`. Используйте поля identity.json на верхнем уровне, укажите UTC начала и конца, SHA отчёта о преддопуске, обе его контрольные суммы, фактический архив, результаты по фазам и первую ошибку. Укажите в pre_apply_final_readiness код, время начала и завершения, длительность, причину остановки, member_followup при наличии, оба интервала, busy_reads, idle_resets, unmeasured_reads, measurement_resets, longest_idle_s, completed, checkpoints, repeated и сводку последнего снимка. В backup_window передайте времена UTC начала и конца новой копии, её длительность, статусы BACKUP_START и BACKUP_END, совпадение счётчика сборок, результаты сравнения saved и live. Зафиксируйте порядок FINAL_STRICT → BACKUP → FINAL_HOST_READY → APPLY. Для копии и сверок передайте SHA-256 payload.tar, state.db.backup, backup.sha256, backup-boundary.json и FINAL-READINESS.json. Сохраните отдельно результат повторной строгой проверки даже при блокировке на последующем этапе. Если установка не началась, укажите отсутствие APPLY.started, фактическое состояние служб, версии и проверенного маршрута. При любом расхождении укажите первый код и обезличенные категории файлов. Отдельно укажите PIN, CONTRACTS, HOST_READY, CONSOLE, FINAL_STRICT, BACKUP, DB_BACKUP, BACKUP_START, BACKUP_END, FINAL_HOST_READY, APPLY, POST_FILES, SERVICES, VPN, LAN_WAN, DATABASE, GUI, WEB, MOBILE_GROUP, UPDATE и ROLLBACK. Для невыполненных этапов используйте SKIPPED или BLOCKED с причиной. При незавершённом обновлении укажите реально работающую версию или UNKNOWN. При успешной установке укажите R2 и отпечаток Qt. Передайте apply_started, update_started, rollback_required, подтверждённую версию и SHA-256 фактического архива. Отдельно укажите, был ли возврат полным. Сохраните доказательства и резервную копию локально. Не публикуйте содержимое БД, конфигов, журналов, пути, имена подписок, адреса, идентификаторы, ключи или коды авторизации. Не редактируйте планы, карточки и предыдущие отчёты.
