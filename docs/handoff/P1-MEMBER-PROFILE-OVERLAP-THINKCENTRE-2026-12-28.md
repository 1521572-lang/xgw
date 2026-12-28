# ThinkCentre · P1 · Причина применения при объединении перестановки и смены профиля

**Flash · задание `p1-member-profile-overlap-2026-12-28-3476904d` · 28 декабря 2026 года.**

[Диагностика](https://github.com/1521572-lang/xgw/blob/43533f4a6eb9bc3fa60f4ef2251bed1cf4b3ae62/docs/reports/p1-mobile-member-history-2026-12-28-188de37b.md) показала 74 события, в строгом окне одно предложение по рейтингу на +395,123 с, отбрасывание сборки на +400,714 с и применение профиля через API на +411,084 с. Подтверждённых замен и применений перестановки по рейтингу нет. Причина смены состава на ThinkCentre остаётся неизвестной.

В коде _rebuild может унаследовать prefer от запроса перестановки и записать причину последнего запроса профиля. Проверьте этот механизм на двух подменённых ядрах. Сравните три версии. Для исходного демона 75272266 смена профиля запасного может перезапустить сборку с сохранённым составом. На 68d36d35 запрос запасного ждёт, но срочный профиль участника может объединиться с перестановкой. Кандидат сохраняет причину выбора состава при таком объединении. Сверьте фактический состав, причину в журнале, число применений, срочность и запись пробы в каждом случае. Отдельно проверьте, что при самостоятельном применении профиля причина остаётся прежней.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/3476904d6bed9c31e1e2bd440666961ea4370eee) | `3476904d6bed9c31e1e2bd440666961ea4370eee` |
| Родитель и основа бандла | `68d36d354bc9804d5c9f1c1a5e3da769fde80fe4` |
| Ref | `refs/heads/codex/member-profile-overlap-20261228` |
| SHA-256 бандла | `e90ca242551fce2ec1cbd9935e533cdc6462f5c2de2826b2ae4329f8d5d05c38` |
| candidate.tar | `806f5b8d47275dcd393f29d39e7cd590d2e24bb2aa20a1c1b3b8f30a770b8f68` |
| parent.tar | `bcd2b7ea18b072280f61448c1bcf3a93d768179d6ae269bb7ed19032518dd3e9` |
| Отчёт диагностики и ТЗ | `43533f4a6eb9bc3fa60f4ef2251bed1cf4b3ae62` / `0ece08466b06e51a03a0023a275d29c17727918f` |
| Архив кода для воспроизведения 75272266 | `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Отчёт родителя и ТЗ | `1496fcab72bb99efb991cbfb8a4a21850d5c2ce4` / `4d6103ceb9cd9c3fd8101d507b55ec0af78a5e33` |
| JUnit CADENCE родителя | `3d6a86681389480b2407b7dcde83c4b2733c8cb46418bbf6f09754033c191d50` |
| Xray-linux-64.zip | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |
| Xray 26.11.9 · Linux amd64 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| geoip.dat | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |
| geosite.dat | `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| Согласованный R2 · справочно | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Используйте подменённые ядра, подписки, часы и сеть из тестов. Разрешены только чтение Git и локальные тесты на временных данных. Для проверки конфигураций разрешены version и run -test у локальной копии Xray из принятого комплекта. Не читать рабочие файлы XGW, журнал, настройки, БД или подписки. Без проб внешних серверов, действий на шлюзе, установок, запуска служб, изменения порогов, CI, сборки архива поставки, выпуска или слияния. Сохраните локальные свидетельства до обработки отчёта.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=3476904d6bed9c31e1e2bd440666961ea4370eee
parent=68d36d354bc9804d5c9f1c1a5e3da769fde80fe4
base=68d36d354bc9804d5c9f1c1a5e3da769fde80fe4
ref=refs/heads/codex/member-profile-overlap-20261228
prev=43533f4a6eb9bc3fa60f4ef2251bed1cf4b3ae62
prior=0ece08466b06e51a03a0023a275d29c17727918f
pair=docs/reports/p1-mobile-member-history-2026-12-28-188de37b
historical=75272266c322da657b2b4d0071f8a2691d01f4b0
card=docs/handoff/P1-MEMBER-PROFILE-OVERLAP-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-member-profile-overlap.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-member-overlap.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target" "$historical" 188de37b866c4835dc6ad536f616997a04e618aa
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = e567b9bb1a0b1eb7a0a348e47365aa214ebdc9b4
test "$(git rev-parse "$prev^^")" = 4d5c9b65fc80b6d11e035510da670ed26fc61b34
test "$(git rev-parse "$prev^^^")" = "$prior"
test "$(git rev-parse "$base^")" = 209ec958a022a5cbb5a6efd0f47d0513919b5971
test "$(git rev-parse "$prior^")" = bf5b28a4dd38a1c878454d1c6fb74f09e7b544c1
git merge-base --is-ancestor 1496fcab72bb99efb991cbfb8a4a21850d5c2ce4 "$prev"
git merge-base --is-ancestor "$historical" "$base"
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$task" -- "$bundle")" = "$task"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-MEMBER-HISTORY-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '69535fdc0fe55149d5dbe4cb4494173dd698fb18617f977d7ef238c051c7546f  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-mobile-member-history.bundle" | sha256sum | grep -Fx '18d3b7975742f9181aa66f0806da73c1e6841f7ec7a82ba236e0b8b370cbfea4  -'
git show "4d6103ceb9cd9c3fd8101d507b55ec0af78a5e33:docs/handoff/P1-SPARE-PROFILE-FOLLOWUP-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '45b436ba58a12c4161868277c1bc81350a8616ad7bbf5430b2cd1de55ac77506  -'
git show "4d6103ceb9cd9c3fd8101d507b55ec0af78a5e33:docs/handoff/artifacts/xgw-p1-spare-profile-followup.bundle" | sha256sum | grep -Fx '8ac57f27fb919884d4f040cc0cede6dda7d49837346930884624d79f76fb37f8  -'
git show "1496fcab72bb99efb991cbfb8a4a21850d5c2ce4:docs/reports/p1-spare-profile-followup-2026-12-28-68d36d35.md" | sha256sum | grep -Fx 'b5e62c0ab670fdce3631608767ed4fac8a7c3a11b82d01d98e982ca6ced41cab  -'
git show "1496fcab72bb99efb991cbfb8a4a21850d5c2ce4:docs/reports/p1-spare-profile-followup-2026-12-28-68d36d35.json" >"$pin/cadence.json"
git show "$prev:$pair.md" | sha256sum | grep -Fx 'd83f8f0dc6a25b1e0edff37486840bd46b3b6a94561d602d872726ebf7ce6d9c  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
e90ca242551fce2ec1cbd9935e533cdc6462f5c2de2826b2ae4329f8d5d05c38  code.bundle
db46631ef60ba7b8af55e9540ec11ef0dba3d86aeb8fd22e55711e72cc5eb3f8  previous.json
f407a4200f7eb4ac2624fca46a49d315e8226898742605dd539ca89aa61b573a  cadence.json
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
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'bcd2b7ea18b072280f61448c1bcf3a93d768179d6ae269bb7ed19032518dd3e9  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
test "$(wc -l <"$pin/files")" -eq 2
grep -Fx src/xgw/daemon.py "$pin/files"
grep -Fx tests/test_dualcore.py "$pin/files"
git diff --name-only "$base" "$code" -- "${ship[@]}" >"$pin/release-files"
test "$(cat "$pin/release-files")" = src/xgw/daemon.py
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t84')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
806f5b8d47275dcd393f29d39e7cd590d2e24bb2aa20a1c1b3b8f30a770b8f68  candidate.tar
b8bd5899e109f7562b5a079cfd33d2211b3d729c80a76e2a332e72685ceb7605  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
printf '%s  %s\n' bcd2b7ea18b072280f61448c1bcf3a93d768179d6ae269bb7ed19032518dd3e9 "$pin/parent.tar" | sha256sum --strict -c -
mkdir "$pin/parent"
tar -xf "$pin/parent.tar" -C "$pin/parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/historical.tar" "$historical"
printf '%s  %s\n' d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b "$pin/historical.tar" | sha256sum --strict -c -
mkdir "$pin/repro" "$pin/historical"
tar -xf "$pin/parent.tar" -C "$pin/repro"
tar -xf "$pin/historical.tar" -C "$pin/historical"
for dir in repro historical; do
    install -m 0400 "$pin/src/tests/test_dualcore.py" "$pin/$dir/tests/"
    cmp "$pin/src/tests/test_dualcore.py" "$pin/$dir/tests/test_dualcore.py"
done
cmp "$pin/parent/src/xgw/daemon.py" "$pin/repro/src/xgw/daemon.py"
git show "$historical:src/xgw/daemon.py" | cmp - "$pin/historical/src/xgw/daemon.py"
git show "$historical:src/xgw/daemon.py" | cmp - <(git show 188de37b866c4835dc6ad536f616997a04e618aa:src/xgw/daemon.py)
git show "$code:src/xgw/daemon.py" | cmp - "$pin/src/src/xgw/daemon.py"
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
cadence = json.loads(read("cadence.json"))

assert old["job_id"] == "p1-mobile-member-history-2026-12-28-188de37b" and old["candidate"] == "188de37b866c4835dc6ad536f616997a04e618aa"
assert old["parent"] == old["bundle_base"] == "75272266c322da657b2b4d0071f8a2691d01f4b0" and old["bundle_ref"] == "refs/heads/codex/mobile-member-history-20261228"
assert old["task_sha"] == "0ece08466b06e51a03a0023a275d29c17727918f" and old["task_sha256"] == old["card_sha256"] == "69535fdc0fe55149d5dbe4cb4494173dd698fb18617f977d7ef238c051c7546f"
assert old["bundle_sha256"] == "18d3b7975742f9181aa66f0806da73c1e6841f7ec7a82ba236e0b8b370cbfea4" and old["candidate_tar_sha256"] == "5283479a6d6f510cb4f6959c4c455b2e0112c33c6b612817487a8d2e6f43db09"
assert old["parent_tar_sha256"] == digest("historical.tar")
assert old["prior_report_sha"] == "bf5b28a4dd38a1c878454d1c6fb74f09e7b544c1" and old["health_report_sha"] == "b83006f86e3ab875247ba818c2c4c99d8a452a4c"
assert old["outcomes"]["HISTORY"] == old["outcomes"]["CONTRACTS"] == "PASS"
assert old["contracts"]["passed"] == 364 and old["outcomes"]["PRIOR_XML"] == "NOT_AVAILABLE"
assert old["artifacts"]["history_result"] == "c14dc50b9b68a009c1e81a326a27add7a5a8d6843d3c68ca7bf50a99b5b9dc9b"
assert old["artifacts"]["segments"] == "b7f18f5e26c7cb2986d39b81717374dd9375e5ec1894f70c4d65fe2f4ded8364"
assert old["history"]["counts"]["events"]["rotation_committed"] == 0
assert old["history"]["counts"]["related_changes"]["rating_rebalance_proposals"] == 1
assert old["history"]["counts"]["apply_sources"] == {"profile_apply": {"api": 24}}
assert old["analysis"]["member_change_source"] == "NOT_ESTABLISHED"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["install_possible"] is False
assert cadence["candidate"] == parent == base and cadence["parent"] == "209ec958a022a5cbb5a6efd0f47d0513919b5971"
assert cadence["task_sha"] == "4d6103ceb9cd9c3fd8101d507b55ec0af78a5e33" and cadence["card_sha256"] == "45b436ba58a12c4161868277c1bc81350a8616ad7bbf5430b2cd1de55ac77506"
assert cadence["bundle_sha256"] == "8ac57f27fb919884d4f040cc0cede6dda7d49837346930884624d79f76fb37f8" and cadence["candidate_tar_sha256"] == digest("parent.tar")
assert cadence["cadence_run"]["passed"] == 12 and cadence["outcomes"]["COMPARE"] == "PASS"
assert cadence["cadence_run"]["junit_sha256"] == "3d6a86681389480b2407b7dcde83c4b2733c8cb46418bbf6f09754033c191d50"
assert len(read("names").splitlines()) == 38 and read("release-files") == b"src/xgw/daemon.py\n"
comparison = cadence["compare"]
pairs = comparison["pairs"]
assert len(pairs) == 12 and len({p["name"] for p in pairs}) == 12
assert hashlib.sha256(json.dumps(pairs, indent=2).encode()).hexdigest() == comparison["pairs_sha256"] == "579a1bd7f45080f93126ac08d8ea93ed26889301de262182094ee1a33241603c"
assert sum(p["new"]["applies"] for p in pairs) == 124
print(json.dumps(dict(schema=1, job_id="p1-member-profile-overlap-2026-12-28-3476904d", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256=digest("parent.tar"), prior_report_sha="43533f4a6eb9bc3fa60f4ef2251bed1cf4b3ae62", prior_task_sha="0ece08466b06e51a03a0023a275d29c17727918f",
    prior_report_md_sha256="d83f8f0dc6a25b1e0edff37486840bd46b3b6a94561d602d872726ebf7ce6d9c", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), names_sha256=digest("names"),
    release_changed=["src/xgw/daemon.py"], reference_r2_sha256=old["archive_sha256"],
    cadence_report_sha="1496fcab72bb99efb991cbfb8a4a21850d5c2ce4", cadence_report_json_sha256=digest("cadence.json"),
    historical_candidate="75272266c322da657b2b4d0071f8a2691d01f4b0", historical_tar_sha256=digest("historical.tar"),
    prior_history_sha256=old["artifacts"]["history_result"], prior_segments_sha256=old["artifacts"]["segments"],
    prior_pairs_sha256=comparison["pairs_sha256"], prior_cadence_junit_sha256=cadence["cadence_run"]["junit_sha256"],
    xray_version="26.11.9", xray_sha256="e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS. Относительно родителя изменены только src/xgw/daemon.py и tests/test_dualcore.py. Дельта поставки относительно родителя — только демон. Относительно v0.2.0 остаются 38 имён. В repro и historical скопирован только новый файл тестов. Демоны сохранены в исходном виде. При расхождении SHA, родителя, цели или дерева прекратите проверку.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к тестам.

## B. Воспроизведение и регрессия

Используйте готовый TEST_PY с pytest. Выполните все этапы в одном сеансе Bash. В historical проверьте только spare на 75272266. В repro проверьте только member на 68d36d35. Ожидается, что каждый вариант воспроизведёт смену состава с одним применением и ошибочной причиной «профиль обхода». В обоих случаях ожидается отказ на проверке metrics["rating"] == 1. Если результат другой, сохраните фактическое свидетельство. В FOCUS проверьте оба варианта на кандидате, включая отдельную сборку запасного и срочный профиль участника. Перед сравнением регрессии не заменяйте тесты в parent. Сохраните все значения profile_overlap из JUnit. Проверки в historical и repro должны идти с отдельными входами, а в parent и regression нужны оригинальные тесты каждой версии. При недоступном или несовместимом окружении зафиксируйте BLOCKED. При ошибке тестовой фикстуры укажите первое несовпавшее условие.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-member-overlap.* ]]
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && -x "$test_py" ]]
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/parent.tar" "$pin/historical.tar" "$pin/cadence.json" "$pin/names" "$pin/files" \
    "$pin/release-files" "$pin/previous.json" "$pin/input/"
(cd "$pin/input" && sha256sum -- * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum "$pin/input/sources.sha256"
run_suite() {
    local phase=$1 checkout=$2 rc=0
    local -a native_env=()
    if [[ $phase == native ]]; then
        native_env=(XGW_XRAY_BIN="$pin/xray/xray" XRAY_LOCATION_ASSET="$pin/xray")
    fi
    shift 2
    mkdir -m 700 "$pin/$phase-home" "$pin/$phase-tmp" "$pin/$phase-root"
    test ! -e "$pin/pytest-$phase"
    date -u +%FT%TZ >"$pin/$phase.start"
    (cd "$pin/$checkout" && env -i HOME="$pin/$phase-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        XGW_ROOT="$pin/$phase-root" TMPDIR="$pin/$phase-tmp" PYTHONPATH=.:src:tests \
        "${native_env[@]}" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 10s 15m "$test_py" -B -P -m pytest \
        --basetemp="$pin/pytest-$phase" -o addopts= -o junit_family=xunit1 -p no:cacheprovider -ra --tb=short --junitxml="$pin/$phase.xml" "$@") \
        >"$pin/$phase.log" 2>&1 || rc=$?
    date -u +%FT%TZ >"$pin/$phase.end"
    printf '%s\n' "$rc" >"$pin/$phase.rc"
    printf '%s RC=%s\n' "$phase" "$rc"
    sha256sum "$pin/$phase.log"
    if test -f "$pin/$phase.xml"; then sha256sum "$pin/$phase.xml"; fi
}
focus=(
    tests/test_dualcore.py::test_rating_rebalance_keeps_its_reason_when_a_profile_arrives
    tests/test_daemon.py::test_high_spare_that_answers_again_returns_by_rating
    tests/test_daemon.py::test_background_build_coalesces_and_keeps_latest_request
    tests/test_daemon.py::test_background_build_manual_choice_cancels_old_rotation
    tests/test_daemon.py::test_watchdog_schedule_pending_profiles
    tests/test_spare_profile_series.py::test_spare_profiles_across_scan_steps
    tests/test_dualcore.py::test_spare_trials_share_the_next_build_without_discarding_the_first
    tests/test_dualcore.py::test_pending_spare_is_excluded_from_selection_even_with_an_old_success
    tests/test_dualcore.py::test_pending_spare_is_revalidated_before_submission
    tests/test_dualcore.py::test_spare_waits_while_a_member_request_preempts_a_build
    tests/test_dualcore.py::test_pending_spare_is_cleared_if_auto_mode_is_disabled
    tests/test_dualcore.py::test_pending_spare_is_not_submitted_on_top_of_an_existing_queue
    tests/test_dualcore.py::test_pending_profile_recheck_waits_for_current_assembly
    tests/test_dualcore.py::test_saved_trial_is_not_replayed_during_a_profile_build
    tests/test_dualcore.py::test_rejected_spare_batch_does_not_record_an_unapplied_trial
    tests/test_dualcore.py::test_spare_scan_during_assembly_preserves_the_next_trial
)
suite=(tests/test_dualcore.py tests/test_fragment.py tests/test_tspu.py tests/test_scan_pacing.py
       tests/test_daemon.py tests/test_daemon_main.py tests/test_singbox_generations.py)
run_suite historical historical 'tests/test_dualcore.py::test_rating_rebalance_keeps_its_reason_when_a_profile_arrives[spare]'
run_suite repro repro 'tests/test_dualcore.py::test_rating_rebalance_keeps_its_reason_when_a_profile_arrives[member]'
run_suite focus src "${focus[@]}"
run_suite series src tests/test_spare_profile_series.py::test_spare_profile_series
run_suite cadence src tests/test_spare_profile_series.py::test_spare_profile_cadence
run_suite parent parent "${suite[@]}"
run_suite regression src "${suite[@]}"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/regression-check.log"
import json
from xml.etree import ElementTree
from collections import Counter
from pathlib import Path
import sys
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
def load(phase, checkout, rc=0):
    cases = read(pin / (phase + ".xml"), pin / checkout)
    print(phase, len(cases), dict(Counter(row["outcome"] for row in cases.values())))
    assert (pin / (phase + ".rc")).read_text().strip() == str(rc)
    return cases

def overlap(phase):
    rows = {}
    for case in ElementTree.parse(pin / (phase + ".xml")).iter("testcase"):
        if not case.get("name").startswith("test_rating_rebalance_keeps_its_reason_when_a_profile_arrives["):
            continue
        value, = case.findall("./properties/property[@name='profile_overlap']")
        row = json.loads(value.get("value"))
        assert row["role"] not in rows
        rows[row["role"]] = row
    return rows

reproductions = {}
for phase, role in (("historical", "spare"), ("repro", "member")):
    result = load(phase, phase, 1)
    assert len(result) == 1
    case, failure = next(iter(result.items()))
    assert case.endswith(f"test_dualcore::test_rating_rebalance_keeps_its_reason_when_a_profile_arrives[{role}]")
    assert failure["outcome"] == "failure"
    assert 'metrics["rating"] == 1' in (pin / (phase + ".log")).read_text()
    rows = overlap(phase)
    assert set(rows) == {role}
    expected = dict(role=role, deferred=False, discarded=True, builds=2, applies=1,
                    urgent=[role == "member"], proposals=1, rating=0, profile=1, members_changed=True)
    assert rows[role] == expected, (phase, rows)
    reproductions[phase] = rows[role]
focus = load("focus", "src")
assert len(focus) == 26 and all(case["outcome"] == "passed" for case in focus.values())
rows = overlap("focus")
assert set(rows) == {"spare", "member"}
assert rows["spare"] == dict(role="spare", deferred=True, discarded=False, builds=2, applies=2,
                            urgent=[False, False], proposals=1, rating=1, profile=1, members_changed=True)
assert rows["member"] == dict(role="member", deferred=False, discarded=True, builds=2, applies=1,
                             urgent=[True], proposals=1, rating=1, profile=0, members_changed=True)
(pin / "overlap.json").write_text(json.dumps(dict(**reproductions, candidate=rows), indent=2))
series = load("series", "src")
assert len(series) == 3 and all(case["outcome"] == "passed" for case in series.values())
parent = load("parent", "parent")
current = load("regression", "src")
assert len(parent) == 557 and len(current) == 559 and parent.keys() <= current.keys()
extra = current.keys() - parent.keys()
assert len(extra) == 2
assert {key.split("::")[-1] for key in extra} == {
    f"test_rating_rebalance_keeps_its_reason_when_a_profile_arrives[{case}]"
    for case in ("spare", "member")
}
assert all(current[key]["outcome"] == "passed" and key in focus for key in extra)
assert all(current[name]["outcome"] == old["outcome"] for name, old in parent.items())
skipped = {name.split("::")[-1] for name, case in current.items() if case["outcome"] == "skipped"}
assert skipped == {"test_xray_accepts_the_config_with_fragmenting",
                   "test_xray_accepts_managed_finalmask_and_xhttp_xmux"}
assert sum(row["outcome"] == "passed" for row in current.values()) == 557
print("HISTORICAL=PASS REPRO=PASS FOCUS=26/26 SERIES=3/3 PARENT=555/557 REGRESSION=557/559")
PY
sha256sum "$pin/overlap.json" "$pin/regression-check.log"
~~~

Сверьте SHA-256 overlap.json. В PARENT и REGRESSION используются те же семь групп без переменной XGW_XRAY_BIN. Оба нативных теста отдельно выполняются в E с закреплённой версией Xray. Для SERIES ожидаются восемь сборок и восемь применений без отбрасываний на каждом размере. При отказе отдельного теста сохраните первое свидетельство и выполните независимые этапы C, D и E при исправном окружении. Не повторяйте проверку ради PASS.

## C. Сравнение расписания с родителем

Сравните 12 сценариев кандидата с 12 строками 68d36d35 из отчёта 1496fcab. Для каждого сценария нужны прежние число проб, время первого применения, число применений, активность в минуту, максимальная пауза и время до завершения очереди. Сама коррекция причины в журнале не должна сдвигать расписание или менять состав.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-member-overlap.* ]]
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/cadence-check.log"
import json, sys
from pathlib import Path
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
previous = json.loads((pin / "input/cadence.json").read_bytes())["compare"]["pairs"]
prior = {p["name"]: p["new"] for p in previous}
assert len(prior) == len(previous) == 12
path = pin / "cadence.xml"
cases = read(path, pin / "src")
assert (pin / "cadence.rc").read_text().strip() == "0"
assert len(cases) == len(prior) == 12 and all(row["outcome"] == "passed" for row in cases.values())
pairs = []
names = set()
for case in ElementTree.parse(path).iter("testcase"):
    name = case.get("name")
    assert name in prior and name not in names
    names.add(name)
    value, = case.findall("./properties/property[@name='profile_cadence']")
    new = json.loads(value.get("value"))
    old = prior[name]
    size = new["spares"]
    for field in ("spares", "gap_s", "build_s", "probes", "learned", "restored"):
        assert new[field] == old[field], (name, field)
    assert new["probes"] == 11 * size // 3 and new["learned"] == 2 * size // 3
    assert new["restored"] == size // 3 and new["probes"] == sum(new["probes_per_tick"])
    assert new["wrong_paths"] == new["out_of_order"] == new["resumed_pending"] == 0
    assert new["repeated"] == new["discards"] == 0
    starts, ends, applied = new["starts_s"], new["ends_s"], new["applies_s"]
    assert starts and len(starts) == len(ends) == len(applied) == new["applies"] == new["builds"]
    assert ends == applied and all(end - start >= new["build_s"] for start, end in zip(starts, ends, strict=True))
    gaps = [start - end for end, start in zip(ends[:-1], starts[1:], strict=True)]
    assert all(gap >= 0 for gap in gaps)
    assert 0 < ends[-1] <= new["elapsed_s"] <= 3600
    new["max_idle_s"] = max(gaps, default=0)
    new["applies_per_minute"] = round(60 * len(applied) / new["elapsed_s"], 4)
    pair = dict(name=name, old=old, new=new, matches=old == new)
    pairs.append(pair)
    print(json.dumps(pair, sort_keys=True))
assert names == set(prior)
pairs.sort(key=lambda pair: pair["name"])
(pin / "pairs.json").write_text(json.dumps(pairs, indent=2))
assert all(p["matches"] for p in pairs)
assert sum(p["old"]["applies"] for p in pairs) == sum(p["new"]["applies"] for p in pairs) == 124
print("CADENCE=PASS 12/12 COMPARE=PASS APPLIES=124")
PY
sha256sum "$pin/pairs.json" "$pin/cadence-check.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

Сохраните все пары, включая обе строки 36 запасных при паузе 1,25 с. При сборке 6 с ожидается 36 применений за 995 с, при 68 с — 10 применений за 888 с. При любом расхождении укажите поля и сохраните первое свидетельство. Не подгоняйте данные.

## D. Сохранение прежних контрактов наблюдения

Повторите 358 проверок из отчёта 1496fcab в том же изолированном checkout кандидата. Сверьте число случаев по каждой группе. Используйте тот же набор из семи групп. Укажите результаты всех случаев и SHA-256 JUnit.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-member-overlap.* ]]
cd "$pin/src"
test_py=${TEST_PY:-/usr/bin/python3}
mkdir -m 700 "$pin/contract-home" "$pin/contract-tmp" "$pin/fixture-root"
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

    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 358 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 103, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 32,
    "test_release_window_archives": 22,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 10 and all("test_release_window_archives" in name for name in mobile)
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

При отказе отдельного теста сохраните первое свидетельство. Если привязки и окружение корректны, завершите независимые группы. Не повторяйте проверку ради PASS.

## E. Нативная проверка Xray

Используйте архив Xray-linux-64.zip из принятого локального комплекта. Укажите его абсолютный путь в XGW_STABLE_ARCHIVE или задайте XGW_INPUT_DIR с этим файлом. Если есть только распакованный комплект, задайте XGW_XRAY_BIN с абсолютным путём к его ELF. Оба файла геоданных должны лежать рядом с ним. Используйте только файлы стенда. При отсутствии комплекта или несовпадении хешей остановите этот этап до запуска Xray, отметьте XRAY=BLOCKED и сохраните итоги B, C и D. Не скачивайте файлы и не используйте рабочие бинарники.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-member-overlap.* ]]
mkdir -m 700 "$pin/xray" "$pin/xray-home" "$pin/xray-tmp"
archive=${XGW_STABLE_ARCHIVE:-}
if [[ -z $archive && -n ${XGW_INPUT_DIR:-} && -f $XGW_INPUT_DIR/Xray-linux-64.zip ]]; then
    archive="$XGW_INPUT_DIR/Xray-linux-64.zip"
fi
if [[ -n $archive ]]; then
    [[ $archive = /* && -f $archive ]]
    install -m 0400 -- "$archive" "$pin/Xray-linux-64.zip"
    (cd "$pin" && sha256sum --strict -c - <<'PINS'
b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82  Xray-linux-64.zip
PINS
    )
    /usr/bin/python3 -I -B - "$pin" <<'PY'
from pathlib import Path
import sys, zipfile

pin = Path(sys.argv[1])
with zipfile.ZipFile(pin / "Xray-linux-64.zip") as archive:
    for name in ("xray", "geoip.dat", "geosite.dat"):
        (pin / "xray" / name).write_bytes(archive.read(name))
PY
else
    [[ ${XGW_XRAY_BIN:-} = /* && -f $XGW_XRAY_BIN ]]
    install -m 0400 -- "$XGW_XRAY_BIN" "$pin/xray/xray"
    for geo in geoip.dat geosite.dat; do
        install -m 0400 -- "${XGW_XRAY_BIN%/*}/$geo" "$pin/xray/$geo"
    done
fi
(cd "$pin/xray" && sha256sum --strict -c - <<'PINS'
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4  geoip.dat
daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7  geosite.dat
PINS
)
chmod 0700 "$pin/xray/xray"
chmod 0400 "$pin/xray/"*.dat
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
install -m 0400 "$pin/xray/"{xray,geoip.dat,geosite.dat} "$pin/input/"
if [[ -n $archive ]]; then install -m 0400 "$pin/Xray-linux-64.zip" "$pin/input/"; fi
(cd "$pin/input" && sha256sum -- *.tar *.json files names release-files xray *.dat >"$pin/sources.sha256"
    if [[ -n $archive ]]; then sha256sum -- Xray-linux-64.zip >>"$pin/sources.sha256"; fi
    mv "$pin/sources.sha256" sources.sha256
    sha256sum --strict -c sources.sha256)
sha256sum "$pin/input/sources.sha256"
(cd "$pin/xray" && env -i HOME="$pin/xray-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
    TMPDIR="$pin/xray-tmp" XRAY_LOCATION_ASSET="$pin/xray" timeout 15s ./xray version) \
    >"$pin/xray-version.log" 2>&1
grep -E '^Xray 26\.11\.9([ (]|$)' "$pin/xray-version.log"
run_suite native src \
    tests/test_spare_profile_series.py::test_xray_accepts_spare_profile_batches \
    tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting \
    tests/test_fragment.py::test_xray_accepts_managed_finalmask_and_xhttp_xmux
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
for f in xray geoip.dat geosite.dat; do cmp "$pin/xray/$f" "$pin/input/$f"; done
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/native-check.log"
from pathlib import Path
import sys
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
path = pin / "native.xml"
cases = read(path, Path.cwd())
assert len(cases) == 5 and all(case["outcome"] == "passed" for case in cases.values())
assert (pin / "native.rc").read_text().strip() == "0"
expected = {
    "test_xray_accepts_the_config_with_fragmenting",
    "test_xray_accepts_managed_finalmask_and_xhttp_xmux",
}
counts = {}
for case in ElementTree.parse(path).iter("testcase"):
    name = case.get("name")
    if name in expected:
        expected.remove(name)
        continue
    size = int(name.split("[")[-1].rstrip("]"))
    assert name == f"test_xray_accepts_spare_profile_batches[{size}]" and size not in counts
    props = case.findall("./properties/property[@name='xray_checks']")
    assert len(props) == 1
    counts[size] = int(props[0].get("value"))
assert not expected and counts == {3: 8, 12: 8, 36: 8}
print("NATIVE=PASS 5/5", counts, "CONFIGS", sum(counts.values()))
PY
sha256sum "$pin/xray-version.log" "$pin/native-check.log"
~~~

В каждой серии проверяйте конфигурации в порядке их применения. Укажите результат для каждого размера и двух отдельных тестов. При отказе укажите номер применения, тип проверки и обезличенную причину. Если Xray не выдал вердикт, укажите BLOCKED. Валидатор XGW в режиме обычного пользователя исключает вход TUN. Результат подтверждает приём конфигураций валидатором, без запуска туннеля и без измерения времени применения на рабочем шлюзе.

## F. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-member-profile-overlap-2026-12-28-3476904d.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-member-profile-overlap-2026-12-28-3476904d <<'PY'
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
assert files["parent.tar"] == data["parent_tar_sha256"]
assert files["cadence.json"] == data["cadence_report_json_sha256"]
assert files["historical.tar"] == data["historical_tar_sha256"]
if data["outcomes"]["FOCUS"] == "PASS" and data["outcomes"]["REPRO"] == "PASS" and data["outcomes"]["HISTORICAL"] == "PASS":
    overlap = (pin / "overlap.json").read_bytes()
    assert data["overlap"] == json.loads(overlap)
    assert data["artifacts"]["overlap"] == hashlib.sha256(overlap).hexdigest()
    assert data["overlap"]["historical"]["rating"] == data["overlap"]["repro"]["rating"] == 0
    assert all(v["rating"] == 1 for v in data["overlap"]["candidate"].values())
if data["outcomes"]["COMPARE"] == "PASS":
    pairs = (pin / "pairs.json").read_bytes()
    assert data["compare"]["pairs"] == json.loads(pairs)
    assert len(data["compare"]["pairs"]) == 12
    assert data["compare"]["pairs_sha256"] == hashlib.sha256(pairs).hexdigest()
    assert data["outcomes"]["CADENCE"] == "PASS"
    assert data["cadence_run"]["tests"] == data["cadence_run"]["passed"] == 12
    assert data["cadence_run"]["skipped"] == data["cadence_run"]["failed"] == 0
    prior = json.loads((pin / "input/cadence.json").read_bytes())["compare"]["pairs"]
    by_name = {row["name"]: row for row in prior}
    assert len(by_name) == 12
    for pair in data["compare"]["pairs"]:
        previous = by_name.pop(pair["name"])
        assert pair["old"] == previous["new"] == pair["new"] and pair["matches"] is True
    assert not by_name
    assert sum(pair["old"]["applies"] for pair in data["compare"]["pairs"]) == 124
    assert sum(pair["new"]["applies"] for pair in data["compare"]["pairs"]) == 124
if data["outcomes"]["XRAY"] == "PASS":
    assert files["xray"] == data["xray_sha256"]
    assert files["geoip.dat"] == "283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4"
    assert files["geosite.dat"] == "daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7"
    if "Xray-linux-64.zip" in files:
        assert files["Xray-linux-64.zip"] == "b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82"
    assert data["xray"]["version"] == data["xray_version"] == "26.11.9"
if data["outcomes"]["NATIVE"] == "PASS":
    assert data["outcomes"]["XRAY"] == "PASS"
    assert data["native"]["passed"] == data["native"]["tests"] == 5
    assert data["native"]["skipped"] == data["native"]["failed"] == 0
    assert data["native"]["checks"] == {"3": 8, "12": 8, "36": 8}
    assert data["native"]["checked_configs"] == 24
assert files["previous.json"] == data["prior_report_json_sha256"]
assert files["files"] == data["files_sha256"] and files["names"] == data["names_sha256"]
assert data["outcomes"]["APPLY"] == "SKIPPED" and data["outcomes"]["HOST_READY"] == "BLOCKED"
assert data["install_possible"] is False
for field in ("candidate", "task_sha", "card_sha256", "bundle_sha256",
              "candidate_tar_sha256", "parent_tar_sha256"):
    assert data[field] in md, field
print("REPORT_PINS=PASS")
PY
~~~

Укажите PIN, TREE, TARGET_HEADS, INPUTS, HISTORICAL, REPRO, FOCUS, SERIES, CADENCE, PARENT, REGRESSION, COMPARE, CONTRACTS, XRAY, NATIVE и OVERALL. Передайте RC, длительность, число прошедших, отказов и пропусков, SHA-256 JUnit и логов. Для HISTORICAL и REPRO успех означает именно ожидаемый отказ на проверке причины при подтверждённой смене состава. В поле overlap передайте весь объект overlap.json и в artifacts.overlap его SHA-256. В compare.pairs перенесите весь массив pairs.json, в compare.pairs_sha256 его SHA-256. Для CADENCE укажите счётчики в cadence_run, включая tests, passed, failed и skipped. Укажите результаты planned, urgent, member и пяти проверок расписания. Для каждой версии покажите число предложений, отбрасываний, применений, наличие срочности и причину в журнале. Отдельно укажите, какие выводы можно сделать только для модели. Даже при совпадении последовательности с историческим журналом не приписывайте ей фактическую смену состава на шлюзе.

Для SERIES дайте метрики отдельно по трём размерам. В xray.version укажите фактическую версию, в native передайте tests, passed, failed, skipped, checks по размерам и checked_configs. Отдельно укажите исход каждого из двух тестов test_fragment.py. Значения xray_version и xray_sha256 из identity.json обозначают ожидаемые параметры. На полном PASS нужны HISTORICAL и REPRO с ожидаемыми отказами, FOCUS 26/26, SERIES 3/3, CADENCE 12/12, 12 совпавших пар, PARENT 555/557 и REGRESSION 557/559 с совпадением 557 общих исходов и двумя новыми успешными случаями, CONTRACTS 358/358, XRAY=PASS и NATIVE 5/5 с 24 проверенными конфигурациями. При пропуске обязательного этапа укажите BLOCKED, при подтверждённой ошибке кандидата FAIL. Результат ограничен моделью одного планового круга и не подтверждает 300 секунд покоя на шлюзе.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
