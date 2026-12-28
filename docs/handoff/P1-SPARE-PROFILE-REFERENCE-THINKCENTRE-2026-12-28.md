# ThinkCentre · P1 · Раздельные измерения на старой версии демона

**Flash · задание `p1-spare-profile-reference-2026-12-28-a9958bd2` · 28 декабря 2026 года.**

[Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/94352c192555904b0bd79cdd7faceaa46b0e2916/docs/reports/p1-spare-profile-clock-2026-12-28-a9958bd2.md) подтвердил CADENCE 12/12 у кандидата. Измерены все 12 строк, включая два ранее пропущенных случая с 36 запасными. REFERENCE на 75272266 завершился с RC=124 после 900 с. В логе есть десять отметок отказа, два случая остались незавершёнными. Общий JUnit отсутствует. По этим отметкам нельзя установить причину каждого отказа.

Получите двенадцать отдельных результатов на старом коде. Сначала измерьте шесть сценариев со сборкой 68 с. Затем сверяйте шесть сценариев со сборкой 6 с по [отчёту 3d291e7a](https://github.com/1521572-lang/xgw/blob/3d291e7a49cc588ea6b2452aadad4b79a9626cd3/docs/reports/p1-spare-profile-cadence-2026-12-28-373edfb8.md). Используйте отдельные процессы, каталоги и JUnit. Для кандидата возьмите проверенные строки из отчёта 94352c19. Повторный запуск кандидата, SERIES, FOCUS, CONTRACTS и NATIVE не требуется. Исходный бандл и код закреплены за ТЗ e3560cda.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/a9958bd217da6244c13e276330e49ffaf7cc3823) | `a9958bd217da6244c13e276330e49ffaf7cc3823` |
| Родитель и основа бандла | `373edfb81d68407457ec6ae0bbd0da85fca132cd` |
| Ref | `refs/heads/codex/spare-profile-clock-20261228` |
| [Бандл](https://github.com/1521572-lang/xgw/blob/e3560cda92608c46b74da7cc42342282044a7755/docs/handoff/artifacts/xgw-p1-spare-profile-clock.bundle) | `d682dbab420038ee5b5ba0bd46cfc375e945ed77e38d7df35ef951eebcf406bd` |
| candidate.tar | `e8ad7cf4fd4dbe9fff297b267b2a9bfe78414574484c07b60830744c4ac649ed` |
| parent.tar | `adc95092bf25c81ab353f99e7f7ee8a8a2726fd2ffd9556885aca39f4b7c5a23` |
| Старая версия | `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| reference.tar | `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Отчёт и ТЗ для CADENCE | `94352c192555904b0bd79cdd7faceaa46b0e2916` / `e3560cda92608c46b74da7cc42342282044a7755` |
| Контрольный JUnit CADENCE | `98824f9ddd88082e0e152021255881d0ca116ffadf9146308d3fb39af720a320` |
| Отчёт по шести коротким сборкам | `94352c192555904b0bd79cdd7faceaa46b0e2916` |
| Согласованный R2 · справочно | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |

**Границы.** Только Flash на ThinkCentre в изолированных каталогах от обычного пользователя без sudo. Используйте подменённые ядра, подписки, часы и сеть из тестов. Разрешены только чтение Git и локальные тесты на временных данных. Не читать рабочие файлы XGW, журнал, настройки, БД или подписки. Без проб внешних серверов, действий на шлюзе, установок, запуска служб, изменения порогов, CI, сборки архива поставки, выпуска или слияния. Сохраните локальные свидетельства до обработки отчёта.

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
prev=94352c192555904b0bd79cdd7faceaa46b0e2916
prior=e3560cda92608c46b74da7cc42342282044a7755
pair=docs/reports/p1-spare-profile-clock-2026-12-28-a9958bd2
card=docs/handoff/P1-SPARE-PROFILE-REFERENCE-THINKCENTRE-2026-12-28.md
bundle=docs/handoff/artifacts/xgw-p1-spare-profile-clock.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-spare-reference.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 1ef65ef31460c46a44166187c723ea5fbb6903c0
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$base^")" = 8a6def8365d1d6b77fb9979e6ac5e28ae3f78975
test "$(git rev-parse "$prev^^^")" = 3d291e7a49cc588ea6b2452aadad4b79a9626cd3
test "$(git rev-parse "$prev^^^^")" = 6e30828e50c422e0882ab63386432dc0d87663c5
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$task" -- "$bundle")" = "$prior"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-SPARE-PROFILE-CLOCK-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '60e9dda89a3e689d5b516fa263200fd0bcf86f94f328272a943c5791d1a801cd  -'
git show "$prior:$bundle" | sha256sum | grep -Fx 'd682dbab420038ee5b5ba0bd46cfc375e945ed77e38d7df35ef951eebcf406bd  -'
git show "$prev^^^:docs/handoff/P1-SPARE-PROFILE-CADENCE-THINKCENTRE-2026-12-28.md" | sha256sum | grep -Fx '954ac3dd267592a2598d3328d68790b47d47881cffaa41da5021d59bfa176fd9  -'
git show "$prev^^^:docs/handoff/artifacts/xgw-p1-spare-profile-cadence.bundle" | sha256sum | grep -Fx '3dad4be00014d6aaf4312f06799b6b1949ff8275ab6509c623bc5841b3d7a633  -'
git show "$prev^^^:docs/reports/p1-spare-profile-cadence-2026-12-28-373edfb8.md" | sha256sum | grep -Fx '895cd07ace9211f8ae2bb038f12fcabbf82cde5b69dc1c776c2fcc56ebe35611  -'
git show "$prev^^^:docs/reports/p1-spare-profile-cadence-2026-12-28-373edfb8.json" >"$pin/short.json"
printf '%s  %s\n' 7ff2c4b9759cf4377c4a1de5fe879d18464ebb930ef6a3ef798ae72878f54332 "$pin/short.json" | sha256sum --strict -c -
git show "$prev:$pair.md" | sha256sum | grep -Fx '8f3882b49f4ae2e2e7b2d50bebcd31b5c0177783c6c7c29df9f09dfc4b9db6c3  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$prior:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
d682dbab420038ee5b5ba0bd46cfc375e945ed77e38d7df35ef951eebcf406bd  code.bundle
12333d396a079ebd3b5d0e540ead98e430b7c44b817afcf93d8cdb17bd4c338a  previous.json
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
short = json.loads(read("short.json"))
assert old["job_id"] == "p1-spare-profile-clock-2026-12-28-a9958bd2" and old["candidate"] == code
assert old["parent"] == old["bundle_base"] == parent == base and old["bundle_ref"] == ref
assert old["task_sha"] == "e3560cda92608c46b74da7cc42342282044a7755" and old["card_sha256"] == old["task_sha256"] == "60e9dda89a3e689d5b516fa263200fd0bcf86f94f328272a943c5791d1a801cd"
assert old["bundle_sha256"] == digest("code.bundle")
assert old["candidate_tar_sha256"] == digest("candidate.tar") and old["parent_tar_sha256"] == digest("parent.tar")
assert old["reference_sha"] == "75272266c322da657b2b4d0071f8a2691d01f4b0" and old["reference_tar_sha256"] == digest("reference.tar")
assert old["prior_report_sha"] == "3d291e7a49cc588ea6b2452aadad4b79a9626cd3" and old["prior_report_json_sha256"] == digest("short.json")
assert old["prior_task_sha"] == short["task_sha"] == "cebb2ae7234cfaccfe0841a5820ad1739a3aef9a"
assert short["candidate"] == parent and short["candidate_tar_sha256"] == digest("parent.tar")
assert short["reference_tar_sha256"] == digest("reference.tar")
assert short["reference_run"]["valid_metric_rows"] == 6 and short["reference_run"]["timeout_rows"] == 6
assert old["reference_run"]["rc"] == 124 and old["reference_run"]["junit_sha256"] is None
assert old["reference_run"]["completed_failures_observed"] == 10 and old["reference_run"]["unfinished"] == 2
assert old["reference_run"]["log_sha256"] == "c7616059964ea0b4dadab69ece634124e9973905edc79bdeefabe7de120921ec"
assert old["outcomes"]["CADENCE"] == "PASS" and old["outcomes"]["COMPARE"] == "BLOCKED"
assert old["cadence_run"]["passed"] == old["cadence_run"]["tests"] == 12
assert old["cadence_run"]["skipped"] == old["cadence_run"]["failed"] == 0
assert old["cadence_run"]["junit_sha256"] == old["artifacts"]["cadence_xml"] == "98824f9ddd88082e0e152021255881d0ca116ffadf9146308d3fb39af720a320"
assert old["compare"]["candidate_prior_matched"] == 10 and old["compare"]["candidate_new_measured"] == 2
assert old["status"] == "BLOCKED" and old["install_possible"] is False
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
assert old["reference_r2_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert len(read("names").splitlines()) == 38 and read("release-files") == b""
print(json.dumps(dict(schema=1, job_id="p1-spare-profile-reference-2026-12-28-a9958bd2", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="adc95092bf25c81ab353f99e7f7ee8a8a2726fd2ffd9556885aca39f4b7c5a23", prior_report_sha="94352c192555904b0bd79cdd7faceaa46b0e2916", prior_task_sha="e3560cda92608c46b74da7cc42342282044a7755",
    prior_report_md_sha256="8f3882b49f4ae2e2e7b2d50bebcd31b5c0177783c6c7c29df9f09dfc4b9db6c3", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), names_sha256=digest("names"),
    release_changed=[], reference_r2_sha256=old["reference_r2_sha256"],
    reference_sha=old["reference_sha"], reference_tar_sha256=digest("reference.tar"),
    bundle_task_sha=old["task_sha"], cadence_junit_sha256=old["cadence_run"]["junit_sha256"],
    short_report_sha="3d291e7a49cc588ea6b2452aadad4b79a9626cd3", short_report_json_sha256=digest("short.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS. Задание использует прежний кандидат a9958bd2 и прежний бандл. В reference добавлен только закреплённый тестовый файл кандидата. Относительно родителя изменён только tests/test_spare_profile_series.py, дельта поставки нулевая. Относительно v0.2.0 остаются 38 имён. Сохраните identity.json, heads, files, release-files и names. При расхождении SHA, родителя, цели или дерева прекратите проверку.

Обе целевые ветки должны указывать на 30bff0ad. Сверьте точное имя integration/proton-ui-20261211 с удалённым ref. При ошибке привязки не переходите к тестам.

## B. Отдельный процесс для каждого сценария старого демона

В том же сеансе Bash используйте готовый TEST_PY с pytest. На каждый сценарий действует прежний предел 15 минут реального времени. Лимит одного логического часа внутри теста сохраняется. Один процесс проверяет ровно один узел pytest. Сначала запускаются шесть длинных сборок, включая две с 36 запасными. При таймауте сохраните RC, длительность и лог, затем продолжите остальные независимые случаи. Не повторяйте завершённый случай. Все прогоны работают с одним проверенным деревом reference и отдельными HOME, TMPDIR, XGW_ROOT и базами pytest.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-reference.* ]]
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && -x "$test_py" ]]
mkdir -m 700 "$pin/input"
install -m 0400 "$pin/candidate.tar" "$pin/parent.tar" "$pin/reference.tar" "$pin/short.json" "$pin/names" "$pin/files" \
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
for build in 68 6; do
    for size in 36 12 3; do
        for gap in 0.25 1.25; do
            phase="reference-$build-$size-${gap/./}"
            node="tests/test_spare_profile_series.py::test_spare_profile_cadence[$gap-$build-$size]"
            run_suite "$phase" reference "$node"
            (cd "$pin/input" && sha256sum --strict -c sources.sha256)
            cmp "$pin/src/tests/test_spare_profile_series.py" "$pin/reference/tests/test_spare_profile_series.py"
        done
    done
done
~~~

Для каждого размера и интервала сохраните отдельные RC, UTC начала и конца, длительность и SHA-256 лога. Если JUnit не создан, укажите null для его хеша. При остановке отдельного случая по таймауту укажите конкретный узел. Первую ошибку передавайте обезличенно. Ни адреса, ни текст трассировок в отчёт не включайте.

## C. Сопоставление сырых измерений с принятым кандидатом

Входы сравнения — 12 отдельных JUnit старого демона и 12 строк cadence_run.rows из отчёта 94352c19. Для каждой пары проверьте число проб, сохранение участников и итоговых профилей, отбрасывания и повторы, число применений, применение в минуту, максимальную внутреннюю паузу от конца сборки до начала следующей и общее время до опустошения очереди. Сверьте результаты старого кода при сборке 6 с по отчёту 3d291e7a. Таймауты публикуйте как отсутствующие метрики.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-spare-reference.* ]]
cd "$pin/src"
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/cadence-check.log"
from datetime import datetime
import hashlib, json, re, sys
from itertools import product
from pathlib import Path
from xml.etree import ElementTree
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
root = pin / "input"
candidate = json.loads((root / "previous.json").read_bytes())["cadence_run"]["rows"]
previous = json.loads((root / "short.json").read_bytes())["compare"]["available_rows"]
keys = list(product((3, 12, 36), (6, 68), (0.25, 1.25)))
fields = ("probes", "builds", "applies", "discards", "learned", "restored",
          "wrong_paths", "repeated", "starts_s", "ends_s", "applies_s", "elapsed_s")
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

def measure(row, key):
    size, build, gap = key
    assert (row["spares"], row["build_s"], row["gap_s"]) == key
    assert row["learned"] == 2 * size // 3 and row["restored"] == size // 3
    assert row["out_of_order"] == 0 and row["probes"] == 11 * size // 3 + row["repeated"]
    assert 0 <= row["wrong_paths"] <= row["repeated"]
    assert bool(row["wrong_paths"]) == bool(row["repeated"])
    starts, ends, applied = row["starts_s"], row["ends_s"], row["applies_s"]
    assert row["builds"] == len(starts) == len(ends) == row["applies"] + row["discards"]
    assert len(applied) == row["applies"] and set(applied) <= set(ends)
    assert sum(row["probes_per_tick"]) == row["probes"]
    assert all(end - start >= build for start, end in zip(starts, ends, strict=True))
    gaps = [start - end for end, start in zip(ends[:-1], starts[1:], strict=True)]
    assert all(value >= 0 for value in gaps)
    assert 0 < ends[-1] <= row["elapsed_s"] <= 3600
    return dict(row, max_idle_s=max(gaps, default=0), idle_ge_300=sum(g >= 300 for g in gaps),
                applies_per_minute=round(60 * len(applied) / row["elapsed_s"], 4),
                ticks=len(row["probes_per_tick"]), max_probes=max(row["probes_per_tick"]))

def read_reference(path, key, name, rc):
    cases = read(path, pin / "reference")
    assert len(cases) == 1 and next(iter(cases)).endswith("::" + name)
    case, = ElementTree.parse(path).iter("testcase")
    assert case.get("name") == name
    assert not case.findall("error") and not case.findall("skipped")
    prop, = case.findall("./properties/property[@name='profile_cadence']")
    row = measure(json.loads(prop.get("value")), key)
    failure = case.find("failure")
    expected = bool(row["discards"] or row["repeated"])
    assert (failure is not None) == expected and rc == int(expected)
    if expected:
        message = (failure.text or "") + failure.get("message", "")
        check = 'metrics["discards"] == 0' if row["discards"] else "wrong_paths == repeated == 0"
        assert re.search(r"^\s*>\s*assert " + re.escape(check) + r"\s*$", message, re.MULTILINE)
    return row

def stamp(phase, suffix):
    return (pin / (phase + suffix)).read_text().strip()

assert len(candidate) == 12
pairs, evidence = [], []
preserved = {"reference": 0, "cadence": 0}
for key in keys:
    size, build, gap = key
    name = f"test_spare_profile_cadence[{gap}-{build}-{size}]"
    phase = f"reference-{build}-{size}-{str(gap).replace('.', '')}"
    path = pin / (phase + ".xml")
    start, end = stamp(phase, ".start"), stamp(phase, ".end")
    rc = int(stamp(phase, ".rc"))
    item = dict(name=name, rc=rc, start_utc=start, end_utc=end,
                seconds=(datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds(),
                junit_sha256=digest(path), log_sha256=digest(pin / (phase + ".log")))
    evidence.append(item)
    new = measure(candidate[name], key)
    assert new["discards"] == new["wrong_paths"] == new["repeated"] == 0
    for field in ("max_idle_s", "idle_ge_300", "applies_per_minute", "ticks", "max_probes"):
        assert new[field] == candidate[name][field], (name, field)
    if "probes" in previous["cadence"][name]:
        assert all(new[k] == previous["cadence"][name][k] for k in fields)
        preserved["cadence"] += 1
    if rc not in (0, 1) or not path.is_file():
        item["status"] = "BLOCKED"
        item["reason"] = "timeout" if rc == 124 else "missing_or_incomplete_junit"
        continue
    try:
        old = read_reference(path, key, name, rc)
        if build == 6:
            prior = previous["reference"][name]
            assert all(old[k] == prior[k] for k in fields), "short_run_mismatch"
            preserved["reference"] += 1
    except (AssertionError, KeyError, ValueError, TypeError, ElementTree.ParseError) as exc:
        item["status"] = "BLOCKED"
        item["reason"] = "short_run_mismatch" if str(exc) == "short_run_mismatch" else "unexpected_result"
        continue
    item["status"] = "PASS"
    pairs.append(dict(size=size, build_s=build, gap_s=gap, old=old, new=new,
                      delta_applies=new["applies"] - old["applies"],
                      delta_rate=round(new["applies_per_minute"] - old["applies_per_minute"], 4),
                      delta_probes=new["probes"] - old["probes"]))
    print(json.dumps(pairs[-1], sort_keys=True))
(pin / "cases.json").write_text(json.dumps(evidence, indent=2))
(pin / "pairs.json").write_text(json.dumps(pairs, indent=2))
print("PRESERVED", preserved, "PAIRS", len(pairs))
assert preserved == {"reference": 6, "cadence": 10}
assert len(pairs) == 12 and len(evidence) == 12
assert all(item["status"] == "PASS" for item in evidence)
print("REFERENCE=PASS COMPARE=PASS")
PY
sha256sum "$pin/cases.json" "$pin/pairs.json" "$pin/cadence-check.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

На старом коде допустимы только два подтверждённых вида отказа. При отбрасываниях ожидается отказ на metrics["discards"] == 0. При отсутствии отбрасываний и наличии повторов ожидается отказ на wrong_paths == repeated == 0. Убедитесь, что после удаления повторов порядок первых проб и итоговые профили совпали, участники сохранены, а проб ровно на число повторов больше. Если нет отбрасываний и повторов, случай должен пройти. Любую ошибку вне этих условий укажите отдельно. Даже при неполном сопоставлении сохраните доступные пары и отдельные исходы. При нарушении условия укажите этап, конкретный узел и первое нарушенное требование.

## D. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-spare-profile-reference-2026-12-28-a9958bd2.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-spare-profile-reference-2026-12-28-a9958bd2 <<'PY'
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
assert files["short.json"] == data["short_report_json_sha256"]
assert data["bundle_task_sha"] == data["prior_task_sha"] == "e3560cda92608c46b74da7cc42342282044a7755"
for source, field in (("cases", "reference_cases"), ("pairs", "pairs")):
    path = pin / (source + ".json")
    if path.is_file():
        payload = path.read_bytes()
        assert data["compare"][field] == json.loads(payload)
        assert data["compare"][field + "_sha256"] == hashlib.sha256(payload).hexdigest()
if data["outcomes"]["COMPARE"] == "PASS":
    assert len(data["compare"]["pairs"]) == len(data["compare"]["reference_cases"]) == 12
    assert data["outcomes"]["REFERENCE"] == "PASS"
    assert all(case["status"] == "PASS" for case in data["compare"]["reference_cases"])
    assert data["cadence_source"]["report_sha"] == data["prior_report_sha"]
    assert data["cadence_source"]["junit_sha256"] == data["cadence_junit_sha256"]
    assert data["cadence_source"]["passed"] == 12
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

Укажите PIN, TREE, TARGET_HEADS, INPUTS, REFERENCE, COMPARE и OVERALL. В cadence_source передайте report_sha, junit_sha256 и passed из отчёта 94352c19. В compare.reference_cases и compare.pairs перенесите содержимое cases.json и pairs.json, в compare.reference_cases_sha256 и compare.pairs_sha256 их SHA-256. Укажите длительности старых сценариев и хеши свидетельств. Сохраните все доступные строки, включая результаты отдельных отказов. В MD приведите таблицу по 12 парам с числом проб, повторов, сборок, отбрасываний, применений, применениями в минуту, максимальной паузой и длительностью каждой серии. Укажите, при каких сочетаниях интервалов частота выросла, снизилась или осталась прежней. Разделяйте время стенда и фактическую длительность теста.

Для полного PASS нужны 12 разобранных отдельных исходов старой версии, 6/6 совпадений с короткими сборками и 12 пар, включая 10/10 совпадений и две новые строки кандидата из предыдущего отчёта. Если хотя бы один случай не завершён или отсутствуют данные для сравнения, укажите BLOCKED и первое препятствие. Если подтверждён дефект кандидата, укажите FAIL. Проверки CADENCE, SERIES, FOCUS, CONTRACTS, XRAY и NATIVE относятся к отчёту 94352c19. Отразите их как ранее выполненные. Выводы ограничены моделью одного планового круга.

Для всех исходов укажите READINESS=SKIPPED, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, install_possible=false. Установку по этому ТЗ не выполнять. Не публикуйте локальные пути, идентификаторы, адреса, настройки, токены, исходные логи, XML или частные снимки. Сохраните каталог pin до обработки отчёта.
