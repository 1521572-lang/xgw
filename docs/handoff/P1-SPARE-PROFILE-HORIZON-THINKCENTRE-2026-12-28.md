# ThinkCentre · P1 · Состояние очереди запасных на границе модельного часа

**Flash · задание `p1-spare-profile-horizon-2026-12-28-3cc4f025` · 28 декабря 2026 года.**

[Сравнение ThinkCentre](https://github.com/1521572-lang/xgw/blob/ab05a82b9cf26c72477e01ac5a446ba1e9cf6bee/docs/reports/p1-spare-profile-reference-2026-12-28-a9958bd2.md) дало 11 полных пар. Для 36 запасных, сборки 68 с и паузы между пробами 1,25 с старый демон не завершил очередь до начала следующего шага за пределами часа. Тест остановился до записи метрик. Кандидат завершил очередь за 883 с, выполнил 132 пробы и 10 применений без повторов и отбрасываний. Сохраните сведения о последнем завершённом шаге старой версии, не меняя предел 3600 с. Сравните с исправленным демоном на том же входе.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/3cc4f0258b73cb4a4e1a83f21468e1573a03c088) | `3cc4f0258b73cb4a4e1a83f21468e1573a03c088` |
| Родитель и основа бандла | `a9958bd217da6244c13e276330e49ffaf7cc3823` |
| Ref | `refs/heads/codex/spare-profile-horizon-20261228` |
| SHA-256 бандла | `f18d95c0aefa4dd136735efdc0452299fa88305362c9efac34f78b20e4115e28` |
| candidate.tar | `cedd35f73d9c675858a34ab44f8ed9ce5967b4fd3eea6e95984b5953b4dc7ffb` |
| parent.tar | `e8ad7cf4fd4dbe9fff297b267b2a9bfe78414574484c07b60830744c4ac649ed` |
| Старая версия | `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| reference.tar | `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Отчёт и ТЗ для REFERENCE | `ab05a82b9cf26c72477e01ac5a446ba1e9cf6bee` / `85b0a6cdc249b86112583d689bee2ed60597a573` |
| SHA-256 11 пар | `476b3dd311a3f9cd1e0785f132fef364cd55b106ea92939ece85c1314e47997c` |
| SHA-256 12 отдельных исходов | `c167be5fef6e07fb5085cbd66440d645b73e9adfe4fa2005819fe818af4f8eb7` |
| [Первичный результат кандидата](https://github.com/1521572-lang/xgw/blob/94352c192555904b0bd79cdd7faceaa46b0e2916/docs/reports/p1-spare-profile-clock-2026-12-28-a9958bd2.md) · JUnit | `98824f9ddd88082e0e152021255881d0ca116ffadf9146308d3fb39af720a320` |
| Согласованный R2 · справочно | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Используйте подменённые ядра, подписки, часы и сеть из тестов. Разрешены только чтение Git и локальные тесты на временных данных. Не читать рабочие файлы XGW, журнал, настройки, БД или подписки. Без проб внешних серверов, действий на шлюзе, установок, запуска служб, изменения порогов, CI, сборки архива поставки, выпуска или слияния. Сохраните локальные свидетельства до обработки отчёта.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=3cc4f0258b73cb4a4e1a83f21468e1573a03c088
parent=a9958bd217da6244c13e276330e49ffaf7cc3823
base=a9958bd217da6244c13e276330e49ffaf7cc3823
ref=refs/heads/codex/spare-profile-horizon-20261228
prev=ab05a82b9cf26c72477e01ac5a446ba1e9cf6bee
prior=85b0a6cdc249b86112583d689bee2ed60597a573
pair=docs/reports/p1-spare-profile-reference-2026-12-28-a9958bd2
card=docs/handoff/P1-SPARE-PROFILE-HORIZON-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-spare-profile-horizon.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-spare-horizon.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 5c7369c7f5535f189ae0459a6be294be65976f0a
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$base^")" = 373edfb81d68407457ec6ae0bbd0da85fca132cd
test "$(git rev-parse "$prev^^^")" = 94352c192555904b0bd79cdd7faceaa46b0e2916
test "$(git rev-parse "$prev^^^^")" = 1ef65ef31460c46a44166187c723ea5fbb6903c0
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$task" -- "$bundle")" = "$task"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-SPARE-PROFILE-REFERENCE-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '4d9108764c7676e340da05d767515272987483fa516e7ec9134cdd7536a3545c  -'
git show "$prev^^^^^:docs/handoff/artifacts/xgw-p1-spare-profile-clock.bundle" | sha256sum | grep -Fx 'd682dbab420038ee5b5ba0bd46cfc375e945ed77e38d7df35ef951eebcf406bd  -'
test "$(git rev-parse "$prev^^^^^")" = e3560cda92608c46b74da7cc42342282044a7755
git show "$prev^^^^^:docs/handoff/P1-SPARE-PROFILE-CLOCK-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '60e9dda89a3e689d5b516fa263200fd0bcf86f94f328272a943c5791d1a801cd  -'
git show "$prev^^^:docs/reports/p1-spare-profile-clock-2026-12-28-a9958bd2.md" | sha256sum | grep -Fx '8f3882b49f4ae2e2e7b2d50bebcd31b5c0177783c6c7c29df9f09dfc4b9db6c3  -'
git show "$prev^^^:docs/reports/p1-spare-profile-clock-2026-12-28-a9958bd2.json" >"$pin/cadence.json"
printf '%s  %s\n' 12333d396a079ebd3b5d0e540ead98e430b7c44b817afcf93d8cdb17bd4c338a "$pin/cadence.json" | sha256sum --strict -c -
git show "$prev:$pair.md" | sha256sum | grep -Fx '78a6418ab8ebc2aaa3960c45631a14c04d1631b1f90996e903bcb6e34cdaf8ab  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
f18d95c0aefa4dd136735efdc0452299fa88305362c9efac34f78b20e4115e28  code.bundle
c851e30479ec92ab6227f3936a32c0e7c58d6e3930b0db7a777b5fbc21c67499  previous.json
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
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'e8ad7cf4fd4dbe9fff297b267b2a9bfe78414574484c07b60830744c4ac649ed  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
test "$(wc -l <"$pin/files")" -eq 1
grep -Fx tests/test_spare_profile_series.py "$pin/files"
git diff --name-only "$base" "$code" -- "${ship[@]}" >"$pin/release-files"
test ! -s "$pin/release-files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t81')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
cedd35f73d9c675858a34ab44f8ed9ce5967b4fd3eea6e95984b5953b4dc7ffb  candidate.tar
9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
printf '%s  %s\n' e8ad7cf4fd4dbe9fff297b267b2a9bfe78414574484c07b60830744c4ac649ed "$pin/parent.tar" | sha256sum --strict -c -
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
assert old["job_id"] == "p1-spare-profile-reference-2026-12-28-a9958bd2" and old["candidate"] == parent == base
assert old["parent"] == old["bundle_base"] == "373edfb81d68407457ec6ae0bbd0da85fca132cd" and old["bundle_ref"] == "refs/heads/codex/spare-profile-clock-20261228"
assert old["task_sha"] == "85b0a6cdc249b86112583d689bee2ed60597a573" and old["task_sha256"] == old["card_sha256"] == "4d9108764c7676e340da05d767515272987483fa516e7ec9134cdd7536a3545c"
assert old["bundle_sha256"] == "d682dbab420038ee5b5ba0bd46cfc375e945ed77e38d7df35ef951eebcf406bd" and old["bundle_task_sha"] == "e3560cda92608c46b74da7cc42342282044a7755"
assert old["candidate_tar_sha256"] == digest("parent.tar")
assert old["reference_sha"] == "75272266c322da657b2b4d0071f8a2691d01f4b0" and old["reference_tar_sha256"] == digest("reference.tar")
assert old["prior_report_sha"] == "94352c192555904b0bd79cdd7faceaa46b0e2916" and old["prior_report_json_sha256"] == digest("cadence.json")
assert old["prior_task_sha"] == cadence["task_sha"] == "e3560cda92608c46b74da7cc42342282044a7755"
assert cadence["candidate"] == parent and cadence["candidate_tar_sha256"] == digest("parent.tar")
assert cadence["cadence_run"]["passed"] == 12 and cadence["cadence_run"]["junit_sha256"] == "98824f9ddd88082e0e152021255881d0ca116ffadf9146308d3fb39af720a320"
assert old["cadence_source"]["report_sha"] == old["prior_report_sha"]
assert old["cadence_junit_sha256"] == cadence["cadence_run"]["junit_sha256"]
assert old["status"] == old["outcomes"]["COMPARE"] == "BLOCKED" and old["install_possible"] is False
assert old["reference_run"]["timeouts"] == 0 and old["reference_run"]["passed_cases"] == 11
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["reference_r2_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert len(read("names").splitlines()) == 38 and read("release-files") == b""
comparison = old["compare"]
assert comparison["preserved"] == {"reference": 6, "cadence": 10}
for key, count in (("reference_cases", 12), ("pairs", 11)):
    assert len(comparison[key]) == count
    raw = json.dumps(comparison[key], indent=2).encode()
    assert hashlib.sha256(raw).hexdigest() == comparison[key + "_sha256"]
assert comparison["pairs_sha256"] == "476b3dd311a3f9cd1e0785f132fef364cd55b106ea92939ece85c1314e47997c"
assert comparison["reference_cases_sha256"] == "c167be5fef6e07fb5085cbd66440d645b73e9adfe4fa2005819fe818af4f8eb7"
blocked, = [case for case in comparison["reference_cases"] if case["status"] == "BLOCKED"]
assert blocked["name"] == "test_spare_profile_cadence[1.25-68-36]" and blocked["rc"] == 1
assert blocked["junit_sha256"] == "805a49d1c8e0bf1099e30807b59232ed43fc8f242dc290aa0c65c58f742506d9"
assert blocked["log_sha256"] == "0334e2420a384017aa4b7afedf6f0206418f826788efd4ef77f61aaa657ffa0a"
print(json.dumps(dict(schema=1, job_id="p1-spare-profile-horizon-2026-12-28-3cc4f025", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="e8ad7cf4fd4dbe9fff297b267b2a9bfe78414574484c07b60830744c4ac649ed", prior_report_sha="ab05a82b9cf26c72477e01ac5a446ba1e9cf6bee", prior_task_sha="85b0a6cdc249b86112583d689bee2ed60597a573",
    prior_report_md_sha256="78a6418ab8ebc2aaa3960c45631a14c04d1631b1f90996e903bcb6e34cdaf8ab", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), names_sha256=digest("names"),
    release_changed=[], reference_r2_sha256=old["reference_r2_sha256"],
    reference_sha=old["reference_sha"], reference_tar_sha256=digest("reference.tar"),
    cadence_report_sha=old["prior_report_sha"], cadence_report_json_sha256=digest("cadence.json"),
    cadence_junit_sha256=old["cadence_junit_sha256"], prior_pairs_sha256=comparison["pairs_sha256"],
    prior_reference_cases_sha256=comparison["reference_cases_sha256"]), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS. Код демона кандидата совпадает с a9958bd2. Новый тест сохраняет частичные счётчики при достижении границы часа. В reference добавлен только закреплённый тестовый файл кандидата. Относительно родителя изменён только tests/test_spare_profile_series.py, дельта поставки нулевая. Относительно v0.2.0 остаются 38 имён. Сохраните identity.json, heads, files, release-files и names. При расхождении SHA, родителя, цели или дерева прекратите проверку.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к тестам.

## B. Один граничный сценарий и проверка кандидата

Запустите один сценарий старого кода с отдельным JUnit. Повторите 12 сценариев кандидата, чтобы проверить, что наблюдение за восстановлением проб не изменило порядок, число проб или время. Для каждого прогона используйте отдельные HOME, TMPDIR, XGW_ROOT и базу pytest. Лимит настоящего времени для процесса — 15 минут. В модели остаётся прежний предел одного часа. Не продолжайте отложенную сборку после предела и не запускайте повторно 11 разобранных сценариев старой версии.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-horizon.* ]]
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && -x "$test_py" ]]
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/parent.tar" "$pin/reference.tar" "$pin/cadence.json" "$pin/names" "$pin/files" \
    "$pin/release-files" "$pin/previous.json" "$pin/input/"
(cd "$pin/input" && sha256sum -- * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum "$pin/input/sources.sha256"
run_suite() {
    local phase=$1 checkout=$2 rc=0
    shift 2
    mkdir -m 700 "$pin/$phase-home" "$pin/$phase-tmp" "$pin/$phase-root"
    test ! -e "$pin/pytest-$phase"
    date -u +%FT%TZ >"$pin/$phase.start"
    (cd "$pin/$checkout" && env -i HOME="$pin/$phase-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        XGW_ROOT="$pin/$phase-root" TMPDIR="$pin/$phase-tmp" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 10s 15m "$test_py" -B -P -m pytest \
        --basetemp="$pin/pytest-$phase" -o addopts= -o junit_family=xunit1 -p no:cacheprovider -ra --tb=long --junitxml="$pin/$phase.xml" "$@") \
        >"$pin/$phase.log" 2>&1 || rc=$?
    date -u +%FT%TZ >"$pin/$phase.end"
    printf '%s\n' "$rc" >"$pin/$phase.rc"
    printf '%s RC=%s\n' "$phase" "$rc"
    sha256sum "$pin/$phase.log"
    if test -f "$pin/$phase.xml"; then sha256sum "$pin/$phase.xml"; fi
}
run_suite reference reference 'tests/test_spare_profile_series.py::test_spare_profile_cadence[1.25-68-36]'
run_suite cadence src tests/test_spare_profile_series.py::test_spare_profile_cadence
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
cmp "$pin/src/tests/test_spare_profile_series.py" "$pin/reference/tests/test_spare_profile_series.py"
~~~

В reference ожидается RC=1 на прежней проверке предела часа, теперь с единственным свойством profile_limit. В cadence ожидается RC=0, 12/12 без пропусков. При сбое отдельного прогона сохраните его свидетельства и выполните независимый этап. Не запускайте тест повторно ради PASS.

## C. Сопоставление на одном и том же входе

Используйте 11 полных пар из отчёта ab05a82b. Для двенадцатого случая сохраняйте отдельную запись о незавершённой очереди. Не присваивайте ей длительность полной серии. При расчёте частоты на старом коде используйте фактическое время до конца последнего обработанного шага. Время следующего шага покажите отдельно. Счётчик resumed_pending отражает восстановление проб из сохранённой записи, если для того же сервера уже есть решение в текущей или следующей сборке. Число повторных проб считается по парам сервер и профиль.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-horizon.* ]]
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/horizon-check.log"
import json, sys
from pathlib import Path
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
root = pin / "input"
previous = json.loads((root / "previous.json").read_bytes())["compare"]
cadence = json.loads((root / "cadence.json").read_bytes())["cadence_run"]["rows"]
name = "test_spare_profile_cadence[1.25-68-36]"
fields = ("probes", "builds", "applies", "discards", "learned", "restored",
          "wrong_paths", "repeated", "starts_s", "ends_s", "applies_s", "elapsed_s",
          "probes_per_tick", "out_of_order")
def prop(case, key):
    value, = case.findall(f"./properties/property[@name='{key}']")
    return json.loads(value.get("value"))

path = pin / "cadence.xml"
cases = read(path, pin / "src")
assert (pin / "cadence.rc").read_text().strip() == "0"
assert len(cases) == len(cadence) == 12 and all(row["outcome"] == "passed" for row in cases.values())
observed = {}
for case in ElementTree.parse(path).iter("testcase"):
    key = case.get("name")
    assert key in cadence and key not in observed
    row = prop(case, "profile_cadence")
    assert all(row[field] == cadence[key][field] for field in fields), key
    assert row["resumed_pending"] == row["repeated"] == row["discards"] == 0
    assert row["out_of_order"] == row["wrong_paths"] == 0
    assert row["probes"] == row["spares"] * 11 // 3
    assert row["learned"] == row["spares"] * 2 // 3 and row["restored"] == row["spares"] // 3
    observed[key] = row
assert observed.keys() == cadence.keys()
for pair in previous["pairs"]:
    key = f'test_spare_profile_cadence[{pair["gap_s"]}-{pair["build_s"]}-{pair["size"]}]'
    assert key != name and all(observed[key][field] == pair["new"][field] for field in fields)
new = observed[name]
assert new["elapsed_s"] == 883 and new["applies"] == new["builds"] == 10 and new["probes"] == 132
print("CADENCE=PASS 12/12 PRESERVED=12/12")

path = pin / "reference.xml"
cases = read(path, pin / "reference")
assert (pin / "reference.rc").read_text().strip() == "1"
assert len(cases) == 1 and next(iter(cases)).endswith("::" + name)
assert next(iter(cases.values()))["outcome"] == "failure"
case, = ElementTree.parse(path).iter("testcase")
assert case.get("name") == name
failure = case.find("failure")
assert "profile queue did not drain within one simulated hour" in (
    (failure.text or "") + failure.get("message", ""))
assert not case.findall("./properties/property[@name='profile_cadence']")
old = prop(case, "profile_limit")
assert old["limit_s"] == 3600 and old["build_s"] == 68 and old["gap_s"] == 1.25
assert 0 <= old["last_tick_start_s"] < 3600 <= old["next_tick_s"]
assert old["last_tick_start_s"] <= old["elapsed_s"] <= old["next_tick_s"]
assert old["probes"] == sum(old["probes_per_tick"]) == old["unique_probes"] + old["repeated"]
assert 0 < old["unique_probes"] <= 132
assert old["builds"] == len(old["starts_s"])
assert len(old["ends_s"]) == old["applies"] + old["discards"]
assert len(old["applies_s"]) == old["applies"] and set(old["applies_s"]) <= set(old["ends_s"])
assert old["builds"] - len(old["ends_s"]) == int(old["active_profiles"] > 0)
assert any(old[field] > 0 for field in ("active_profiles", "next_profiles", "wanted", "trials", "queued"))
assert old["resumed_pending"] >= 0 and old["repeated"] >= 0
assert all(end - start >= 68 for start, end in zip(old["starts_s"], old["ends_s"]))
gaps = [start - end for end, start in zip(old["ends_s"], old["starts_s"][1:])]
assert all(gap >= 0 for gap in gaps)
old["max_idle_s"] = max(gaps, default=0)
old["applies_per_minute"] = round(60 * old["applies"] / old["elapsed_s"], 4)
new["max_idle_s"] = cadence[name]["max_idle_s"]
new["applies_per_minute"] = cadence[name]["applies_per_minute"]
comparison = dict(size=36, build_s=68, gap_s=1.25, old_complete=False, new_complete=True,
                  old=old, new=new, preserved_full_pairs=11, preserved_candidate_rows=12)
(pin / "horizon.json").write_text(json.dumps(comparison, indent=2))
print(json.dumps(comparison, sort_keys=True))
print("REFERENCE=PASS HORIZON=PASS COMPARE=PASS")
PY
sha256sum "$pin/horizon.json" "$pin/horizon-check.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

Укажите отдельно наблюдаемое время старого кода, число уникальных проб и повторов, число восстановлений во время незавершённой сборки и состояние очереди. Сравните с завершившейся серией кандидата. Если восстановлений не было, укажите ноль. Сохраните 11 прежних полных пар и один неполный по времени случай. Укажите, что из него нельзя вывести время завершения старой версии или полную разницу числа применений. При отклонениях сохраните все полученные метрики и первый конкретный отказ.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-spare-profile-horizon-2026-12-28-3cc4f025.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-spare-profile-horizon-2026-12-28-3cc4f025 <<'PY'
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
assert files["cadence.json"] == data["cadence_report_json_sha256"]
if data["outcomes"]["COMPARE"] == "PASS":
    payload = (pin / "horizon.json").read_bytes()
    assert data["compare"]["horizon"] == json.loads(payload)
    assert data["compare"]["horizon_sha256"] == hashlib.sha256(payload).hexdigest()
    assert data["compare"]["horizon"]["old_complete"] is False
    assert data["compare"]["horizon"]["new_complete"] is True
    assert data["compare"]["horizon"]["preserved_full_pairs"] == 11
    assert data["compare"]["horizon"]["preserved_candidate_rows"] == 12
    assert data["outcomes"]["REFERENCE"] == data["outcomes"]["HORIZON"] == "PASS"
    assert data["outcomes"]["CADENCE"] == "PASS" and data["cadence_run"]["passed"] == 12
    assert data["reference_run"]["rc"] == 1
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

Укажите PIN, TREE, TARGET_HEADS, INPUTS, REFERENCE, CADENCE, HORIZON, COMPARE и OVERALL. Для двух прогонов передайте RC, длительность, число прошедших, отказов и пропусков, SHA-256 JUnit и логов. Приведите reference_run.rc и cadence_run.passed. В compare.horizon перенесите содержимое horizon.json, в compare.horizon_sha256 его SHA-256. Укажите число сохранённых пар и рядов кандидата, а также частоту применений в минуту для обоих вариантов с фактическим временем наблюдения. При наличии метрик со старой версии отметьте отдельно пробу, восстановленную при уже ожидающем решении, и повторную пробу. Эти счётчики имеют разный смысл.

Итог PASS допустим только при воспроизведении прежнего отказа старого кода на границе одного часа с полной записью profile_limit, успешной проверке 12/12 у кандидата, сохранении всех 12 строк и сопоставлении с 11 полными парами. Это подтверждает диагностический сценарий. Если данных не хватает, укажите BLOCKED и первое препятствие. Если подтверждён дефект кандидата, укажите FAIL. Проверки SERIES, FOCUS, CONTRACTS, XRAY и NATIVE относятся к отчёту 94352c19. Отразите их как ранее выполненные. Выводы ограничены моделью одного планового круга.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
