# ThinkCentre · P1 · Повторное измерение частоты применения профилей на модельных часах

**Flash · задание `p1-spare-profile-clock-2026-12-28-a9958bd2` · 28 декабря 2026 года.**

В [отчёте ThinkCentre](https://github.com/1521572-lang/xgw/blob/3d291e7a49cc588ea6b2452aadad4b79a9626cd3/docs/reports/p1-spare-profile-cadence-2026-12-28-373edfb8.md) при сборке длительностью 68 с стенд прервал шесть сценариев на старом коде и два на исправленном. Причина — ожидание gate.wait(5) по реальным часам в тестовом помощнике. Новый тест сохраняет входы при вызове _start_build и запускает штатную функцию сборки по модельным часам. Выполните обе матрицы заново в новых каталогах. На старом коде при трёх запасных и паузе 0,25 с измерены 17 проб вместо 11, шесть повторов и два нарушенных пути при нуле отбрасываний. Сверьте отдельно отбрасывания и повторы.

[Наблюдение](https://github.com/1521572-lang/xgw/blob/0d0805a1876b516175e91fe077391fcbcfc85533/docs/reports/p1-mobile-profile-history-2026-12-28-75272266.md) показало 115 сборок за 90 минут, из них 100 применений через API и 15 отбрасываний. Длительности завершённых сборок были от 5,922 до 67,659 с. На стенде моделируем 6 и 68 с. Интервалы между плановыми пробами 0,25 и 1,25 с лежат в штатном диапазоне. Рабочий журнал в этом задании не нужен.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/a9958bd217da6244c13e276330e49ffaf7cc3823) | `a9958bd217da6244c13e276330e49ffaf7cc3823` |
| Родитель и основа бандла | `373edfb81d68407457ec6ae0bbd0da85fca132cd` |
| Старая версия для сравнения | `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| reference.tar | `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| [Наблюдение](https://github.com/1521572-lang/xgw/blob/0d0805a1876b516175e91fe077391fcbcfc85533/docs/reports/p1-mobile-profile-history-2026-12-28-75272266.md) · SHA-256 JSON | `bf2d1e4af4a629f3f2f35d98f2e1dfbead55c57ef187f1762e64b42efe103522` |
| Контрольный JUnit Xray | `4d40e886daeee70b8f8a46714a7fd787f6147a09a1c99300ada1dd85965ca840` |
| [Xray-linux-64.zip](https://github.com/1521572-lang/xgw/blob/eea2448ab81e9e8319078036644fc7197503a34f/docs/reports/2026-12-19T1715Z_p1-noble-xray-native-inventory.md) | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |
| Xray 26.11.9 · Linux amd64 | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| geoip.dat | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |
| geosite.dat | `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| Ref | `refs/heads/codex/spare-profile-clock-20261228` |
| SHA-256 бандла | `d682dbab420038ee5b5ba0bd46cfc375e945ed77e38d7df35ef951eebcf406bd` |
| candidate.tar | `e8ad7cf4fd4dbe9fff297b267b2a9bfe78414574484c07b60830744c4ac649ed` |
| parent.tar | `adc95092bf25c81ab353f99e7f7ee8a8a2726fd2ffd9556885aca39f4b7c5a23` |
| Отчёт и ТЗ | `3d291e7a49cc588ea6b2452aadad4b79a9626cd3` / `cebb2ae7234cfaccfe0841a5820ad1739a3aef9a` |
| Ранее согласованный R2 · справочно | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| Контрольный JUnit наблюдения | `4c827755d3809dea969dc44fb9e3251a96be9865a8e5974b02ce6b65e8129953` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Используйте подменённые ядра, подписки, часы и сеть из тестов. Для проверки конфигураций разрешены только команды version и run -test у локальной копии Xray из принятого комплекта. Разрешены только чтение Git и локальные тесты на временных данных. Не читать рабочие файлы XGW, журнал, настройки, БД или подписки. Без проб внешних серверов, действий на шлюзе, установок, запуска служб, изменения порогов, CI, сборки архива, выпуска или слияния. Кандидат наследует исправление демона из 239b938e. Проверка ограничена изолированным стендом. Сохраните приватные результаты до обработки отчёта.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=a9958bd217da6244c13e276330e49ffaf7cc3823
parent=373edfb81d68407457ec6ae0bbd0da85fca132cd
base=373edfb81d68407457ec6ae0bbd0da85fca132cd
ref=refs/heads/codex/spare-profile-clock-20261228
prev=3d291e7a49cc588ea6b2452aadad4b79a9626cd3
prior=cebb2ae7234cfaccfe0841a5820ad1739a3aef9a
pair=docs/reports/p1-spare-profile-cadence-2026-12-28-373edfb8
card=docs/handoff/P1-SPARE-PROFILE-CLOCK-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-spare-profile-clock.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-spare-clock.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 6e30828e50c422e0882ab63386432dc0d87663c5
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$base^")" = 8a6def8365d1d6b77fb9979e6ac5e28ae3f78975
test "$(git rev-parse "$prev^^^")" = 0e1d7f5413c135faca12d4cdf9a59460467bce22
test "$(git rev-parse "$prev^^^^")" = 54fdbf114a8c44a9adef8eff3718a5aff9ad13cb
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-SPARE-PROFILE-CADENCE-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '954ac3dd267592a2598d3328d68790b47d47881cffaa41da5021d59bfa176fd9  -'

git show "$prior:docs/handoff/artifacts/xgw-p1-spare-profile-cadence.bundle" | sha256sum | grep -Fx '3dad4be00014d6aaf4312f06799b6b1949ff8275ab6509c623bc5841b3d7a633  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '895cd07ace9211f8ae2bb038f12fcabbf82cde5b69dc1c776c2fcc56ebe35611  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
d682dbab420038ee5b5ba0bd46cfc375e945ed77e38d7df35ef951eebcf406bd  code.bundle
7ff2c4b9759cf4377c4a1de5fe879d18464ebb930ef6a3ef798ae72878f54332  previous.json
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
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-recovered-quiet-2026-12-28-0c0ae155.json)" = 787b6c57094b18847d844641aab5a76cd46a8ed2
git show "$prev:docs/reports/p1-mobile-recovered-quiet-2026-12-28-0c0ae155.md" | sha256sum | grep -Fx '09ca3d0a56d053d77719dcc3f6187da811a4a2b4a9e38b29165b37d8b20088bf  -'
git show "$prev:docs/reports/p1-mobile-recovered-quiet-2026-12-28-0c0ae155.json" >"$pin/health.json"
printf '%s  %s\n' 5fa30e664373f45f4276a4e0fe2bbcd3e0de2877924d9bad1d3f35e308d49ab7 "$pin/health.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'adc95092bf25c81ab353f99e7f7ee8a8a2726fd2ffd9556885aca39f4b7c5a23  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
test "$(wc -l <"$pin/files")" -eq 1
grep -Fx tests/test_spare_profile_series.py "$pin/files"
git diff --name-only "$base" "$code" -- "${ship[@]}" >"$pin/release-files"
test ! -s "$pin/release-files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t80')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
e8ad7cf4fd4dbe9fff297b267b2a9bfe78414574484c07b60830744c4ac649ed  candidate.tar
9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
printf '%s  %s\n' adc95092bf25c81ab353f99e7f7ee8a8a2726fd2ffd9556885aca39f4b7c5a23 "$pin/parent.tar" | sha256sum --strict -c -
mkdir "$pin/parent"
tar -xf "$pin/parent.tar" -C "$pin/parent"
cmp "$pin/src/src/xgw/daemon.py" "$pin/parent/src/xgw/daemon.py"
git -c tar.umask=0002 archive --format=tar -o "$pin/reference.tar" 75272266c322da657b2b4d0071f8a2691d01f4b0
printf '%s  %s\n' d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b "$pin/reference.tar" | sha256sum --strict -c -
mkdir "$pin/reference"
tar -xf "$pin/reference.tar" -C "$pin/reference"
install -m 0400 "$pin/src/tests/test_spare_profile_series.py" "$pin/reference/tests/"
cmp "$pin/src/tests/test_spare_profile_series.py" "$pin/reference/tests/test_spare_profile_series.py"
git show 75272266c322da657b2b4d0071f8a2691d01f4b0:src/xgw/daemon.py | cmp - "$pin/reference/src/xgw/daemon.py"
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-mobile-profile-history-2026-12-28-75272266.json)" = 0d0805a1876b516175e91fe077391fcbcfc85533
git show "$prev:docs/reports/p1-mobile-profile-history-2026-12-28-75272266.md" | sha256sum | grep -Fx 'b9f7ad9894b426996cf85f37767ad76fb599a0e62a62146cad615ff5a5754de5  -'
git show "$prev:docs/reports/p1-mobile-profile-history-2026-12-28-75272266.json" >"$pin/history.json"
printf '%s  %s\n' bf2d1e4af4a629f3f2f35d98f2e1dfbead55c57ef187f1762e64b42efe103522 "$pin/history.json" | sha256sum --strict -c -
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
assert old["job_id"] == "p1-spare-profile-cadence-2026-12-28-373edfb8"
assert old["candidate"] == parent == base and old["parent"] == "8a6def8365d1d6b77fb9979e6ac5e28ae3f78975"
assert old["task_sha"] == "cebb2ae7234cfaccfe0841a5820ad1739a3aef9a" and old["task_sha256"] == old["card_sha256"] == "954ac3dd267592a2598d3328d68790b47d47881cffaa41da5021d59bfa176fd9"
assert old["bundle_sha256"] == "3dad4be00014d6aaf4312f06799b6b1949ff8275ab6509c623bc5841b3d7a633" and old["bundle_ref"] == "refs/heads/codex/spare-profile-cadence-20261228"
assert old["candidate_tar_sha256"] == digest("parent.tar")
assert old["reference_r2_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert old["health_report_sha"] == "787b6c57094b18847d844641aab5a76cd46a8ed2"
assert old["health_report_json_sha256"] == digest("health.json")
assert old["prior_report_sha"] == "0e1d7f5413c135faca12d4cdf9a59460467bce22" and old["prior_task_sha"] == "fcf3bb95ace530a29852db8622e33da36371f158"
assert old["prior_report_json_sha256"] == "de8c1f9791f64cd76466be59ba6bcae114a97437955a94f1e5ebcaf789885bac"
assert old["status"] == old["outcomes"]["COMPARE"] == "BLOCKED"
assert old["outcomes"]["NATIVE"] == old["outcomes"]["XRAY"] == "PASS"
assert old["reference_run"]["valid_metric_rows"] == 6 and old["reference_run"]["timeout_rows"] == 6
assert old["cadence_run"]["passed"] == 10 and old["cadence_run"]["timeout_rows"] == 2
assert old["compare"]["available_both_rows"] == 6 and old["compare"]["pairs"] is None
sample = old["compare"]["available_rows"]["reference"]["test_spare_profile_cadence[0.25-6-3]"]
assert (sample["probes"], sample["discards"], sample["repeated"], sample["wrong_paths"]) == (17, 0, 6, 2)
assert old["artifacts"]["cadence_xml"] == "101e69e40e5eb99e590d6c05a1c6c08e6b7e19b62b882166fa0ab2df4c9dca53"
assert old["artifacts"]["reference_xml"] == "c453f777eee7103e479c26b4c4b1d2b484ad0a1e5e297e778511f0bcca05ace4"
assert old["reference_sha"] == "75272266c322da657b2b4d0071f8a2691d01f4b0" and old["reference_tar_sha256"] == digest("reference.tar")
assert old["history_report_json_sha256"] == digest("history.json")
assert old["install_possible"] is False
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["contracts"]["passed"] == 358 and old["artifacts"]["contracts_xml"] == "4c827755d3809dea969dc44fb9e3251a96be9865a8e5974b02ce6b65e8129953"
assert old["series_run"]["passed"] == 3 and old["focus_run"]["passed"] == 13
assert old["native"]["passed"] == 5 and old["native"]["failed"] == old["native"]["skipped"] == 0
assert old["native"]["checks"] == {"3": 8, "12": 8, "36": 8} and old["native"]["checked_configs"] == 24
assert old["artifacts"]["native_xml"] == "4d40e886daeee70b8f8a46714a7fd787f6147a09a1c99300ada1dd85965ca840"
assert old["xray"]["version"] == "26.11.9" and old["xray"]["xray_sha256"] == "e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"
assert len(read("names").splitlines()) == 38
assert read("release-files") == b""
print(json.dumps(dict(schema=1, job_id="p1-spare-profile-clock-2026-12-28-a9958bd2", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="adc95092bf25c81ab353f99e7f7ee8a8a2726fd2ffd9556885aca39f4b7c5a23", prior_report_sha="3d291e7a49cc588ea6b2452aadad4b79a9626cd3", prior_task_sha="cebb2ae7234cfaccfe0841a5820ad1739a3aef9a",
    prior_report_md_sha256="895cd07ace9211f8ae2bb038f12fcabbf82cde5b69dc1c776c2fcc56ebe35611", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), names_sha256=digest("names"),
    health_report_sha="787b6c57094b18847d844641aab5a76cd46a8ed2", health_report_json_sha256=digest("health.json"),
    release_changed=[], reference_r2_sha256=old["reference_r2_sha256"],
    reference_sha="75272266c322da657b2b4d0071f8a2691d01f4b0", reference_tar_sha256=digest("reference.tar"),
    history_report_sha="0d0805a1876b516175e91fe077391fcbcfc85533", history_report_json_sha256=digest("history.json"),
    xray_version="26.11.9", xray_sha256="e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS. В текущем изменении заменён механизм ожидания только в тесте CADENCE. В SERIES сохранён прежний помощник для коротких сборок. Относительно родителя изменён только tests/test_spare_profile_series.py, дельта поставки нулевая. Относительно v0.2.0 остаются 38 имён. Сохраните identity.json, heads, files, release-files и names. При расхождении SHA, родителя, цели или дерева прекратите проверку.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к тестам.

## B. Повторение серии и целевых проверок

Выполните все этапы в одном сеансе Bash. Используйте готовый TEST_PY с pytest. Сначала запустите 12 сценариев на каждой версии и повторите три серии и 13 целевых проверок без Xray. Прежние 16 строк с метриками используйте только для сверки. Все 24 строки получите из новых прогонов. Для каждой серии сверьте число проб, сохранение двух участников, порядок переходов, закрепление и возврат запасных к базе. Ожидание восьми сборок и восьми применений относится только к SERIES. Для CADENCE измерьте реальные счётчики стенда.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-clock.* ]]
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && -x "$test_py" ]]
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/parent.tar" "$pin/reference.tar" "$pin/history.json" "$pin/names" "$pin/files" \
    "$pin/release-files" "$pin/previous.json" "$pin/health.json" "$pin/input/"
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
    if test -f "$pin/$phase.xml"; then sha256sum "$pin/$phase.xml" "$pin/$phase.log"; fi
}
focus=(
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
run_suite reference reference tests/test_spare_profile_series.py::test_spare_profile_cadence
run_suite cadence src tests/test_spare_profile_series.py::test_spare_profile_cadence
run_suite series src tests/test_spare_profile_series.py::test_spare_profile_series
run_suite focus src "${focus[@]}"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/series-check.log"
import json, sys
from pathlib import Path
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
for phase, count in (("series", 3), ("focus", 13)):
    cases = read(pin / (phase + ".xml"), Path.cwd())
    assert len(cases) == count and all(case["outcome"] == "passed" for case in cases.values())
    assert (pin / (phase + ".rc")).read_text().strip() == "0"
previous = json.loads((pin / "input/previous.json").read_bytes())["series_run"]["rows"]
sizes = set()
for case in ElementTree.parse(pin / "series.xml").iter("testcase"):
    props = case.findall("./properties/property[@name='profile_series']")
    assert len(props) == 1
    row = json.loads(props[0].get("value"))
    size = row["spares"]
    assert size not in sizes and case.get("name") == f"test_spare_profile_series[{size}]"
    sizes.add(size)
    old = previous[str(size)]
    for key in ("probes", "learned", "restored", "builds", "rounds"):
        assert row[key] == old[key], key
    assert row["applies"] == old["applies"] == 8
    assert row["discards"] == old["discards"] == 0
    print(json.dumps(row, sort_keys=True))
assert sizes == {3, 12, 36}
print("SERIES=PASS 3/3 FOCUS=PASS 13/13")
PY
~~~

Для групп 3, 12 и 36 запасных ожидаются соответственно 11, 44 и 132 пробы, закрепление 2, 8 и 24 профилей, возврат 1, 4 и 12 запасных к базе. Сверьте число сборок по ступеням [2, 2, 2, 1, 1] с предыдущим отчётом. При отдельном отказе сохраните его и выполните независимые этапы D и E при исправном окружении.

## C. Сопоставление расписаний

В reference извлечён старый код 75272266 с единственным добавленным тестовым файлом из кандидата. В src находится исправленный демон. Оба прогона используют одинаковые синтетические подписки, два живых участника, один исходный список запасных и одни и те же ответы. В каждой трети серверов действует свой сценарий. Первая отвечает на первом пробном профиле, вторая на третьем, третья возвращается к базе. После первой очереди демон сам планирует следующие попытки.

В CADENCE отложенный worker исполняет штатный callback в начале первого шага после наступления срока. Время подготовки входов и выполнения callback не включайте в модельное время. Сохраните прежний лимит одного модельного часа. Если очередь не опустела, укажите такой случай отдельно с первой причиной и сохраните доступные данные.

Учитывайте по 0,5 с на пробу, паузы между пробами 0,25 или 1,25 с, сборку 6 или 68 с. Учитывается логическое время стенда. Шаги tick идут через 20 с, во время сборки через 5 с, с ранним пробуждением при завершении. Завершение обрабатывается в начале ближайшего шага. Время проб и пауз расходует бюджет скана. В отчёте отдельно покажите число применений, применение в минуту, максимальную внутреннюю паузу от конца сборки до начала следующей и общее время до опустошения очереди. Не включайте в паузы время до первой или после последней сборки.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-clock.* ]]
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/cadence-check.log"
from itertools import product
import json, sys
from pathlib import Path
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
expected = set(product((3, 12, 36), (6, 68), (0.25, 1.25)))
previous = json.loads((pin / "input/previous.json").read_bytes())["compare"]["available_rows"]
preserved = {"reference": 0, "cadence": 0}
def measure(phase):
    path = pin / (phase + ".xml")
    checkout = pin / ("reference" if phase == "reference" else "src")
    cases = read(path, checkout)
    assert len(cases) == 12
    assert (pin / (phase + ".rc")).read_text().strip() in ("0", "1")
    rows = {}
    for case in ElementTree.parse(path).iter("testcase"):
        props = case.findall("./properties/property[@name='profile_cadence']")
        assert len(props) == 1
        row = json.loads(props[0].get("value"))
        size, build, gap = key = row["spares"], row["build_s"], row["gap_s"]
        assert key not in rows and key in expected
        assert case.get("name") == f"test_spare_profile_cadence[{gap}-{build}-{size}]"
        assert not case.findall("error") and not case.findall("skipped")
        failure = case.find("failure")
        assert row["learned"] == 2 * size // 3 and row["restored"] == size // 3
        assert row["out_of_order"] == 0 and row["probes"] == 11 * size // 3 + row["repeated"]
        assert 0 <= row["wrong_paths"] <= row["repeated"]
        assert bool(row["wrong_paths"]) == bool(row["repeated"])
        if phase == "reference":
            expected_failure = bool(row["discards"] or row["repeated"])
            assert (failure is not None) == expected_failure
            if expected_failure:
                message = (failure.text or "") + failure.get("message", "")
                check = 'metrics["discards"] == 0' if row["discards"] else "wrong_paths == repeated == 0"
                assert check in message
        else:
            assert failure is None and row["discards"] == row["wrong_paths"] == row["repeated"] == 0
        prior = previous[phase][case.get("name")]
        if "probes" in prior:
            for field in ("probes", "builds", "applies", "discards", "learned", "restored",
                          "wrong_paths", "repeated", "starts_s", "ends_s", "applies_s", "elapsed_s"):
                assert row[field] == prior[field], (phase, key, field)
            preserved[phase] += 1
        starts, ends, applied = row["starts_s"], row["ends_s"], row["applies_s"]
        assert row["builds"] == len(starts) == len(ends) == row["applies"] + row["discards"]
        assert len(applied) == row["applies"] and set(applied) <= set(ends)
        assert sum(row["probes_per_tick"]) == row["probes"]
        assert all(end - start >= build for start, end in zip(starts, ends, strict=True))
        gaps = [start - end for end, start in zip(ends[:-1], starts[1:], strict=True)]
        assert all(value >= 0 for value in gaps)
        assert 0 < ends[-1] <= row["elapsed_s"] <= 3600
        rows[key] = dict(row, max_idle_s=max(gaps, default=0), idle_ge_300=sum(g >= 300 for g in gaps),
                         applies_per_minute=round(60 * len(applied) / row["elapsed_s"], 4),
                         ticks=len(row["probes_per_tick"]), max_probes=max(row["probes_per_tick"]))
    assert set(rows) == expected
    return rows

reference = measure("reference")
candidate = measure("cadence")
assert (pin / "cadence.rc").read_text().strip() == "0"
assert preserved == {"reference": 6, "cadence": 10}
assert (pin / "reference.rc").read_text().strip() == str(int(any(
    r["discards"] or r["repeated"] for r in reference.values()
)))
assert reference[3, 6, 0.25]["repeated"] == 6 and reference[3, 6, 0.25]["discards"] == 0
print("PRESERVED", preserved)
pairs = []
for key in sorted(expected):
    old, new = reference[key], candidate[key]
    pairs.append(dict(size=key[0], build_s=key[1], gap_s=key[2], old=old, new=new,
                      delta_applies=new["applies"] - old["applies"],
                      delta_rate=round(new["applies_per_minute"] - old["applies_per_minute"], 4),
                      delta_probes=new["probes"] - old["probes"]))
    print(json.dumps(pairs[-1], sort_keys=True))
(pin / "pairs.json").write_text(json.dumps(pairs, indent=2))
print("REFERENCE=PASS CADENCE=PASS 12/12 COMPARE=PASS")
PY
sha256sum "$pin/pairs.json" "$pin/cadence-check.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

На старом коде допустимы только два подтверждённых вида отказа. При отбрасываниях ожидается отказ на metrics["discards"] == 0. При отсутствии отбрасываний и наличии повторов ожидается отказ на wrong_paths == repeated == 0. Число проб должно равняться ожидаемому плюс повторные пробы. После удаления повторов порядок первых проб должен совпадать с ожидаемым, а итоговые профили и оба участника должны сохраниться. Если нет отбрасываний и повторов, случай должен пройти. Сохраните фактический исход каждого случая. Для кандидата нужны 12/12 без отбрасываний, повторов или потери стадий. При расхождении отметьте первое нарушенное условие, сохраните доступные числа и завершите остальные независимые проверки. Не повторяйте прогон ради PASS.

## D. Сохранение прежних контрактов наблюдения

Повторите 358 проверок из отчёта 3d291e7a в том же изолированном checkout кандидата. Сверьте число случаев по каждой группе. Используйте тот же набор из семи групп. Укажите результаты всех случаев и SHA-256 JUnit.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-clock.* ]]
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

Используйте архив Xray-linux-64.zip из принятого локального комплекта. Укажите его абсолютный путь в XGW_STABLE_ARCHIVE или задайте XGW_INPUT_DIR с этим файлом. Если есть только распакованный комплект, задайте XGW_XRAY_BIN с абсолютным путём к его ELF. Оба файла геоданных должны лежать рядом с ним. Используйте только файлы стенда. При отсутствии комплекта или несовпадении хешей остановите этот этап до запуска Xray, отметьте XRAY=BLOCKED и сохраните итоги B и C. Не скачивайте файлы и не используйте рабочие бинарники.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-clock.* ]]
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

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-spare-profile-clock-2026-12-28-a9958bd2.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-spare-profile-clock-2026-12-28-a9958bd2 <<'PY'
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
assert files["reference.tar"] == data["reference_tar_sha256"]
assert files["history.json"] == data["history_report_json_sha256"]
if data["outcomes"]["COMPARE"] == "PASS":
    pairs = (pin / "pairs.json").read_bytes()
    assert data["compare"]["pairs"] == json.loads(pairs)
    assert len(data["compare"]["pairs"]) == 12
    assert data["compare"]["pairs_sha256"] == hashlib.sha256(pairs).hexdigest()
    assert data["outcomes"]["REFERENCE"] == data["outcomes"]["CADENCE"] == "PASS"
    assert data["cadence"]["tests"] == data["cadence"]["passed"] == 12
    assert data["cadence"]["skipped"] == data["cadence"]["failed"] == 0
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
assert files["health.json"] == data["health_report_json_sha256"]
assert files["files"] == data["files_sha256"] and files["names"] == data["names_sha256"]
assert data["outcomes"]["APPLY"] == "SKIPPED" and data["outcomes"]["HOST_READY"] == "BLOCKED"
assert data["install_possible"] is False
for field in ("candidate", "task_sha", "card_sha256", "bundle_sha256",
              "candidate_tar_sha256", "parent_tar_sha256"):
    assert data[field] in md, field
print("REPORT_PINS=PASS")
PY
~~~

Укажите PIN, TREE, TARGET_HEADS, INPUTS, REFERENCE, CADENCE, COMPARE, SERIES, FOCUS, CONTRACTS, XRAY, NATIVE и OVERALL. Для каждого этапа передайте RC, длительность, число прошедших, отказов и пропусков, SHA-256 JUnit и логов. Для CADENCE укажите итоговые счётчики в поле cadence, включая tests, passed, failed и skipped. Для REFERENCE и CADENCE укажите число случаев с отбрасываниями. Укажите число совпавших строк из прежних 6 и 10, фактическое число новых измерений из ожидаемых 6 и 2 и все расхождения. При успешном сопоставлении перенесите в compare.pairs весь массив из pairs.json и в compare.pairs_sha256 его SHA-256. В MD приведите таблицу по 12 парам с числом проб, повторов, сборок, отбрасываний, применений, применениями в минуту, максимальной паузой и длительностью каждой серии. Укажите, при каких сочетаниях интервалов частота выросла, снизилась или осталась прежней. Разделяйте время стенда и фактическую длительность теста.

Для SERIES дайте метрики отдельно по трём размерам. В xray.version укажите фактическую версию, в native передайте tests, passed, failed, skipped, checks по размерам и checked_configs. Отдельно укажите исход каждого из двух тестов test_fragment.py. Значения xray_version и xray_sha256 из identity.json обозначают ожидаемые параметры. На полном PASS нужны REFERENCE и COMPARE по 12 парам, CADENCE 12/12, SERIES 3/3, FOCUS 13/13, CONTRACTS 358/358, XRAY=PASS и NATIVE 5/5 с 24 проверенными конфигурациями. При пропуске обязательного этапа укажите BLOCKED, при подтверждённой ошибке кандидата FAIL. Результат ограничен моделью одного планового круга и не подтверждает 300 секунд покоя на шлюзе.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
