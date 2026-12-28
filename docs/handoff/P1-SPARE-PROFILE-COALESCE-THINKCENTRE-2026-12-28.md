# ThinkCentre · P1 · Объединение профилей запасных на границе двух шагов скана

**Flash · задание `p1-spare-profile-coalesce-2026-12-28-209ec958` · 28 декабря 2026 года.**

[Последняя проверка](https://github.com/1521572-lang/xgw/blob/fce5eca5833ef055867a4e49dd0e01a1a8611b6a/docs/reports/p1-spare-profile-horizon-2026-12-28-3cc4f025.md) подтвердила 12/12 у родителя. В тяжёлом сценарии с 36 запасными, сборкой 68 с и паузой 1,25 с старый демон сделал 1146 проб, включая 1026 повторов, и не закончил очередь за час. У родителя 132 пробы, 10 применений, 883 с. Для исходного наблюдения используйте JSON. В массиве ends_s 39 завершений, из них 32 применения и 7 отбрасываний. Одна из 40 сборок осталась активной с двумя профилями.

Проверьте, сокращает ли объединение решений запасных на двух смежных шагах число применений. Если плановый скан остановился перед следующей пробой из-за бюджета шага, свежие решения запасных могут подождать одну следующую порцию. Уже отложенные решения передаются в сборку при первой возможности. Решения по участникам и срочные проверки сохраняют приоритет. Проверьте общую длительность и время до первого применения. Ожидается экономия на длинных очередях. Фактический результат укажите для каждого расписания.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/209ec958a022a5cbb5a6efd0f47d0513919b5971) | `209ec958a022a5cbb5a6efd0f47d0513919b5971` |
| Родитель и основа бандла | `3cc4f0258b73cb4a4e1a83f21468e1573a03c088` |
| Ref | `refs/heads/codex/spare-profile-coalesce-20261228` |
| SHA-256 бандла | `cd9fbf131ec2d21abb3478d9fa49728248bd3fc02fca514918dbb9230ab7081b` |
| candidate.tar | `ba0a63f2c3dfd51ec0bce5ab61ee73984a663e6de74d8e22b0504990ac0514a3` |
| parent.tar | `cedd35f73d9c675858a34ab44f8ed9ce5967b4fd3eea6e95984b5953b4dc7ffb` |
| Отчёт и ТЗ для HORIZON | `fce5eca5833ef055867a4e49dd0e01a1a8611b6a` / `41d2cd7ea709e417fcd22e5dafb8b665121a0468` |
| Контрольный JUnit CADENCE | `a8bb36080c6f92bacc97608fc89978f65622abb15e666f7de81f238326411e47` |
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
code=209ec958a022a5cbb5a6efd0f47d0513919b5971
parent=3cc4f0258b73cb4a4e1a83f21468e1573a03c088
base=3cc4f0258b73cb4a4e1a83f21468e1573a03c088
ref=refs/heads/codex/spare-profile-coalesce-20261228
prev=fce5eca5833ef055867a4e49dd0e01a1a8611b6a
prior=41d2cd7ea709e417fcd22e5dafb8b665121a0468
pair=docs/reports/p1-spare-profile-horizon-2026-12-28-3cc4f025
card=docs/handoff/P1-SPARE-PROFILE-COALESCE-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-spare-profile-coalesce.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-spare-coalesce.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 3f5d94793b0aa7b3a333778a898a4982cace8ec1
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$base^")" = a9958bd217da6244c13e276330e49ffaf7cc3823
test "$(git rev-parse "$prev^^^")" = ab05a82b9cf26c72477e01ac5a446ba1e9cf6bee
test "$(git rev-parse "$prev^^^^")" = 5c7369c7f5535f189ae0459a6be294be65976f0a
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$task" -- "$bundle")" = "$task"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-SPARE-PROFILE-HORIZON-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx 'a8d35d431e7ef6f4f0ff93141af01be0f40df28f1ded4cb455d75bc492076daa  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-spare-profile-horizon.bundle" | sha256sum | grep -Fx 'f18d95c0aefa4dd136735efdc0452299fa88305362c9efac34f78b20e4115e28  -'
test "$(git rev-parse "$prev^^^^^")" = 85b0a6cdc249b86112583d689bee2ed60597a573
git show "$prev^^^^^:docs/handoff/P1-SPARE-PROFILE-REFERENCE-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '4d9108764c7676e340da05d767515272987483fa516e7ec9134cdd7536a3545c  -'
git show "$prev^^^:docs/reports/p1-spare-profile-reference-2026-12-28-a9958bd2.json" >"$pin/reference-report.json"
printf '%s  %s\n' c851e30479ec92ab6227f3936a32c0e7c58d6e3930b0db7a777b5fbc21c67499 "$pin/reference-report.json" | sha256sum --strict -c -
git show "94352c192555904b0bd79cdd7faceaa46b0e2916:docs/reports/p1-spare-profile-clock-2026-12-28-a9958bd2.md" | sha256sum | grep -Fx '8f3882b49f4ae2e2e7b2d50bebcd31b5c0177783c6c7c29df9f09dfc4b9db6c3  -'
git show "94352c192555904b0bd79cdd7faceaa46b0e2916:docs/reports/p1-spare-profile-clock-2026-12-28-a9958bd2.json" >"$pin/cadence.json"
printf '%s  %s\n' 12333d396a079ebd3b5d0e540ead98e430b7c44b817afcf93d8cdb17bd4c338a "$pin/cadence.json" | sha256sum --strict -c -
git show "$prev:$pair.md" | sha256sum | grep -Fx '01afe76ff6a4acec0e22be514a46271ead53098a791eabf8936844a5528a1446  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
cd9fbf131ec2d21abb3478d9fa49728248bd3fc02fca514918dbb9230ab7081b  code.bundle
df2f520838dd7ef9acd4c432df5bb1feb99f69fb97310a137ce989c0878cc3e1  previous.json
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
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'cedd35f73d9c675858a34ab44f8ed9ce5967b4fd3eea6e95984b5953b4dc7ffb  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
test "$(wc -l <"$pin/files")" -eq 2
grep -Fx src/xgw/daemon.py "$pin/files"
grep -Fx tests/test_spare_profile_series.py "$pin/files"
git diff --name-only "$base" "$code" -- "${ship[@]}" >"$pin/release-files"
test "$(cat "$pin/release-files")" = src/xgw/daemon.py
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t82')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
ba0a63f2c3dfd51ec0bce5ab61ee73984a663e6de74d8e22b0504990ac0514a3  candidate.tar
6f556a9ecc82080f33b3d6c67a3353f2d41256032c15b0b347acd77121ab7514  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
printf '%s  %s\n' cedd35f73d9c675858a34ab44f8ed9ce5967b4fd3eea6e95984b5953b4dc7ffb "$pin/parent.tar" | sha256sum --strict -c -
mkdir "$pin/parent"
tar -xf "$pin/parent.tar" -C "$pin/parent"
mkdir "$pin/repro"
tar -xf "$pin/parent.tar" -C "$pin/repro"
install -m 0400 "$pin/src/tests/test_spare_profile_series.py" "$pin/repro/tests/"
cmp "$pin/src/tests/test_spare_profile_series.py" "$pin/repro/tests/test_spare_profile_series.py"
cmp "$pin/parent/src/xgw/daemon.py" "$pin/repro/src/xgw/daemon.py"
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
reference = json.loads(read("reference-report.json"))
assert old["job_id"] == "p1-spare-profile-horizon-2026-12-28-3cc4f025" and old["candidate"] == parent == base
assert old["parent"] == old["bundle_base"] == "a9958bd217da6244c13e276330e49ffaf7cc3823" and old["bundle_ref"] == "refs/heads/codex/spare-profile-horizon-20261228"
assert old["task_sha"] == "41d2cd7ea709e417fcd22e5dafb8b665121a0468" and old["task_sha256"] == old["card_sha256"] == "a8d35d431e7ef6f4f0ff93141af01be0f40df28f1ded4cb455d75bc492076daa"
assert old["bundle_sha256"] == "f18d95c0aefa4dd136735efdc0452299fa88305362c9efac34f78b20e4115e28" and old["candidate_tar_sha256"] == digest("parent.tar")
assert old["prior_report_sha"] == "ab05a82b9cf26c72477e01ac5a446ba1e9cf6bee" and old["prior_report_json_sha256"] == digest("reference-report.json")
assert old["prior_task_sha"] == reference["task_sha"] == "85b0a6cdc249b86112583d689bee2ed60597a573"
assert old["cadence_report_sha"] == "94352c192555904b0bd79cdd7faceaa46b0e2916" and old["cadence_report_json_sha256"] == digest("cadence.json")
assert cadence["candidate"] == old["parent"] and cadence["cadence_run"]["passed"] == 12
assert old["status"] == old["outcomes"]["HORIZON"] == old["outcomes"]["COMPARE"] == "PASS"
assert old["cadence_run"]["passed"] == old["cadence_run"]["preserved_rows"] == 12
assert old["cadence_run"]["junit_sha256"] == "a8bb36080c6f92bacc97608fc89978f65622abb15e666f7de81f238326411e47"
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["reference_r2_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["install_possible"] is False
assert len(read("names").splitlines()) == 38 and read("release-files") == b"src/xgw/daemon.py\n"
comparison = old["compare"]
assert comparison["preserved_full_pairs"] == 11 and comparison["preserved_candidate_rows"] == 12
assert old["prior_pairs_sha256"] == reference["compare"]["pairs_sha256"]
assert old["prior_reference_cases_sha256"] == reference["compare"]["reference_cases_sha256"]
assert hashlib.sha256(json.dumps(comparison["horizon"], indent=2).encode()).hexdigest() == "02776e3d3ce928bb9870ccd48756a62a08c969eab97c3f422abedc850e11ac6c"
partial = comparison["horizon"]["old"]
assert len(partial["starts_s"]) == 40 and len(partial["ends_s"]) == 39
assert len(partial["ends_s"]) == partial["applies"] + partial["discards"] == 32 + 7
assert partial["resumed_pending"] == partial["repeated"] == 1026
assert comparison["horizon"]["new"]["elapsed_s"] == 883
print(json.dumps(dict(schema=1, job_id="p1-spare-profile-coalesce-2026-12-28-209ec958", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="cedd35f73d9c675858a34ab44f8ed9ce5967b4fd3eea6e95984b5953b4dc7ffb", prior_report_sha="fce5eca5833ef055867a4e49dd0e01a1a8611b6a", prior_task_sha="41d2cd7ea709e417fcd22e5dafb8b665121a0468",
    prior_report_md_sha256="01afe76ff6a4acec0e22be514a46271ead53098a791eabf8936844a5528a1446", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), names_sha256=digest("names"),
    release_changed=["src/xgw/daemon.py"], reference_r2_sha256=old["reference_r2_sha256"],
    cadence_report_sha=old["cadence_report_sha"], cadence_report_json_sha256=digest("cadence.json"),
    reference_report_sha=old["prior_report_sha"], reference_report_json_sha256=digest("reference-report.json"),
    prior_horizon_sha256=comparison["horizon_sha256"], prior_cadence_junit_sha256=old["cadence_run"]["junit_sha256"],
    xray_version="26.11.9", xray_sha256="e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS. Относительно родителя изменены только src/xgw/daemon.py и tests/test_spare_profile_series.py. Дельта поставки относительно родителя — только демон. Относительно v0.2.0 остаются 38 имён. В repro используется прежний демон и новый тест. При расхождении SHA, родителя, цели или дерева прекратите проверку.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к тестам.

## B. Воспроизведение и регрессия

Используйте готовый TEST_PY с pytest. Выполните все этапы в одном сеансе Bash. В repro находится родитель с единственным скопированным тестовым файлом кандидата. Для воспроизведения запустите только planned. На родителе ожидается применение первого профиля сразу и отказ на проверке сохранения решения первого запасного. На кандидате первая порция остаётся в очереди, следующая применяет оба решения одной сборкой даже при непустой очереди. Срочный запасной проходит сразу. При запросе участника на том же шаге участник получает приоритет. Не меняйте бюджет скана или параметры watchdog.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-coalesce.* ]]
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && -x "$test_py" ]]
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/parent.tar" "$pin/reference-report.json" "$pin/cadence.json" "$pin/names" "$pin/files" \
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
run_suite repro repro 'tests/test_spare_profile_series.py::test_spare_profiles_across_scan_steps[planned]'
run_suite focus src "${focus[@]}"
run_suite series src tests/test_spare_profile_series.py::test_spare_profile_series
run_suite cadence src tests/test_spare_profile_series.py::test_spare_profile_cadence
run_suite parent parent "${suite[@]}"
run_suite regression src "${suite[@]}"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/regression-check.log"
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

repro = load("repro", "repro", 1)
assert len(repro) == 1
case, failure = next(iter(repro.items()))
assert case.endswith("test_spare_profile_series::test_spare_profiles_across_scan_steps[planned]")
assert failure["outcome"] == "failure"
assert "set(dual._profile_wanted) == {first.fingerprint}" in (pin / "repro.log").read_text()
focus = load("focus", "src")
assert len(focus) == 16 and all(case["outcome"] == "passed" for case in focus.values())
series = load("series", "src")
assert len(series) == 3 and all(case["outcome"] == "passed" for case in series.values())
parent = load("parent", "parent")
current = load("regression", "src")
assert len(parent) == len(current) == 552 and parent.keys() == current.keys()
assert all(current[name]["outcome"] == old["outcome"] for name, old in parent.items())
skipped = {name.split("::")[-1] for name, case in current.items() if case["outcome"] == "skipped"}
assert skipped == {"test_xray_accepts_the_config_with_fragmenting",
                   "test_xray_accepts_managed_finalmask_and_xhttp_xmux"}
assert sum(row["outcome"] == "passed" for row in current.values()) == 550
print("REPRO=PASS FOCUS=16/16 SERIES=3/3 PARENT=550/552 REGRESSION=550/552")
PY
~~~

В PARENT и REGRESSION используются те же семь групп без переменной XGW_XRAY_BIN. Оба нативных теста отдельно выполняются в E с закреплённой версией Xray. Для SERIES ожидаются восемь сборок и восемь применений без отбрасываний на каждом размере. При отказе отдельного теста сохраните первое свидетельство и выполните независимые этапы C, D и E при исправном окружении. Не повторяйте проверку ради PASS.

## C. Измерение эффекта объединения

Сравните все 12 сценариев кандидата с 12 завершёнными строками родителя из 94352c19. Данные прежней версии 75272266 относятся к исторической диагностике. Измерьте время первого применения, число применений за весь круг, частоту в минуту и максимальную внутреннюю паузу. Для каждой комбинации отдельно покажите, насколько изменилось время до завершения очереди. Не меняйте модель времени.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-coalesce.* ]]
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/cadence-check.log"
import json, sys
from pathlib import Path
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
prior = json.loads((pin / "input/cadence.json").read_bytes())["cadence_run"]["rows"]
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
    pair = dict(name=name, old=old, new=new, delta_applies=new["applies"] - old["applies"],
                delta_rate=round(new["applies_per_minute"] - old["applies_per_minute"], 4),
                delta_elapsed_s=new["elapsed_s"] - old["elapsed_s"],
                delta_first_s=applied[0] - old["applies_s"][0],
                delta_max_idle_s=new["max_idle_s"] - old["max_idle_s"])
    pairs.append(pair)
    print(json.dumps(pair, sort_keys=True))
assert names == set(prior)
pairs.sort(key=lambda pair: pair["name"])
(pin / "pairs.json").write_text(json.dumps(pairs, indent=2))
print("CADENCE=PASS 12/12 COMPARE=PASS")
print("APPLIES", sum(p["old"]["applies"] for p in pairs), sum(p["new"]["applies"] for p in pairs))
print("FEWER", sum(p["delta_applies"] < 0 for p in pairs),
      "EQUAL", sum(p["delta_applies"] == 0 for p in pairs),
      "MORE", sum(p["delta_applies"] > 0 for p in pairs))
PY
sha256sum "$pin/pairs.json" "$pin/cadence-check.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

Укажите отдельно экономию на длинных очередях и возможное увеличение задержки первого применения. В случае 36 запасных, сборки 6 с и паузы 1,25 с у родителя 35 применений за 968,75 с, первая отметка 8,25 с. При сборке 68 с для тех же запасных и паузы у родителя 10 применений за 883 с. Отметьте знак изменения по всем 12 случаям. Если число применений не сократилось или время выросло, укажите это явно, сохранив полные измерения. Успех сравнения означает полноту данных и сохранение поведения проб. Эффект оптимизации оценивается по фактическим результатам.

## D. Сохранение прежних контрактов наблюдения

Повторите 358 проверок из отчёта 94352c19 в том же изолированном checkout кандидата. Сверьте число случаев по каждой группе. Используйте тот же набор из семи групп. Укажите результаты всех случаев и SHA-256 JUnit.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-coalesce.* ]]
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
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-coalesce.* ]]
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

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-spare-profile-coalesce-2026-12-28-209ec958.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-spare-profile-coalesce-2026-12-28-209ec958 <<'PY'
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
assert files["reference-report.json"] == data["reference_report_json_sha256"]
if data["outcomes"]["COMPARE"] == "PASS":
    pairs = (pin / "pairs.json").read_bytes()
    assert data["compare"]["pairs"] == json.loads(pairs)
    assert len(data["compare"]["pairs"]) == 12
    assert data["compare"]["pairs_sha256"] == hashlib.sha256(pairs).hexdigest()
    assert data["outcomes"]["CADENCE"] == "PASS"
    assert data["cadence_run"]["tests"] == data["cadence_run"]["passed"] == 12
    assert data["cadence_run"]["skipped"] == data["cadence_run"]["failed"] == 0
    assert sum(pair["old"]["applies"] for pair in data["compare"]["pairs"]) == 132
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

Укажите PIN, TREE, TARGET_HEADS, INPUTS, REPRO, FOCUS, SERIES, CADENCE, PARENT, REGRESSION, COMPARE, CONTRACTS, XRAY, NATIVE и OVERALL. Для каждого этапа передайте RC, длительность, число прошедших, отказов и пропусков, SHA-256 JUnit и логов. Для CADENCE укажите счётчики в поле cadence_run, включая tests, passed, failed и skipped. В compare.pairs перенесите весь массив из pairs.json, в compare.pairs_sha256 его SHA-256. В MD приведите таблицу по 12 парам с числом проб, применений, применениями в минуту, максимальной паузой, временем первого применения и завершения серии. Отдельно укажите суммарное число применений у родителя и кандидата, количество случаев со снижением, ростом и равенством. Укажите результаты planned, urgent и member.

Для SERIES дайте метрики отдельно по трём размерам. В xray.version укажите фактическую версию, в native передайте tests, passed, failed, skipped, checks по размерам и checked_configs. Отдельно укажите исход каждого из двух тестов test_fragment.py. Значения xray_version и xray_sha256 из identity.json обозначают ожидаемые параметры. На полном PASS нужны REPRO с ожидаемым отказом, FOCUS 16/16, SERIES 3/3, CADENCE 12/12, 12 полных пар, PARENT и REGRESSION 550/552 с совпадением всех исходов, CONTRACTS 358/358, XRAY=PASS и NATIVE 5/5 с 24 проверенными конфигурациями. При пропуске обязательного этапа укажите BLOCKED, при подтверждённой ошибке кандидата FAIL. Результат ограничен моделью одного планового круга и не подтверждает 300 секунд покоя на шлюзе.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
