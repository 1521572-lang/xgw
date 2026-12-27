# ThinkCentre · P1 · Подписки и RustDesk · осмотр экранов и проверка готовности шлюза

**Flash · одно задание `p1-subscription-window-review-2026-12-27-bd7bf2e2` · 27 декабря 2026 года.**

[Нативная сборка](https://github.com/1521572-lang/xgw/blob/179b380c2f2f1840126dfe81fc2de2caa7b8622f/docs/reports/p1-subscription-native-archive-2026-12-27-81a2ef1a.md) принята. Два экземпляра архива совпали с [репетицией установки и отката](https://github.com/1521572-lang/xgw/blob/6ed5f48112db126d3ad94b88e5cc734676cefe32/docs/reports/p1-subscription-access-2026-12-26-aac0ed94.md). Полная автоматическая проверка интерфейсов [8/8](https://github.com/1521572-lang/xgw/blob/b8a2beadb5326f18dd89c02ab60a5f018ce02f00/docs/reports/p1-subscription-browser-recovery-2026-12-27-9d1ceeea.md) закрыта. В прежних VM не было интерактивного рабочего стола. Осмотрите снимки виджетов и веб-панели из временной установки на синтетических данных. Отдельно проверьте готовность ThinkCentre к обновлению. Состояние шлюза и результат осмотра независимы.

| Вход | Значение |
|---|---|
| [Код](https://github.com/1521572-lang/xgw/commit/bd7bf2e2b0f3ee3201e52077ac29e6179753032f) | `bd7bf2e2b0f3ee3201e52077ac29e6179753032f` |
| Родитель бандла | `81a2ef1a7190e353cc3f2bb217151b85a967645b` |
| Ref | `refs/heads/codex/subscription-window-review-20261227` |
| Bundle SHA-256 | `b8b7fdc46ed589cd2311b79ed114fa3f10a5b834a32fa5e2d0605b4aa4d8c44c` |
| candidate.tar SHA-256 | `3cad1d2857401f0e36c1fc09b7ea667f7cc708773ee0047235221b437ecfda7b` |
| Отчёт и прежнее ТЗ | `179b380c2f2f1840126dfe81fc2de2caa7b8622f` / `20927c67b2133a0d0202b8c129c40c1bcae69684` |
| Контроль v0.2.0 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Контрольный Linux-архив v0.2.0, 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Архив подписок из репетиции, 2 223 007 байт | `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` |
| Принятый базовый Noble | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| parent.tar SHA-256 | `20c4c1d4c57c82f18949f4bf73aba2a6951f040a861fffaab079ed64714f3c4a` |
| Браузерный образ из b8a2bead | `7ae7f78f1ab5926b2e26a8e84c2c8c51ccc49ee8156f747ef5b45b4e11849489` |
| Запись образа | `009d95badd1603fa85a6fad24e89129861c3c762192d40118391a2b65719c5b2` |

**Границы.** На ThinkCentre разрешены работа с временными материалами и однократное чтение по разделу F обычным пользователем. Без sudo, изменения приоритетов или прав доступа к рабочим файлам, подключения к живой панели, запуска GUI хоста, чтения рабочих подписок, конфигурации, БД или журналов. Не выполнять daemon-reload, перезапуск, установку, откат, переключение режимов, обращения к внешним серверам VPN, RustDesk и YouTube. Не менять сеть, правила, DNS и действующие копии. Не публиковать бинарники, тег или снимки. Не повторять полный CI, сборку и системную репетицию. Нет согласованного окна. Даже PASS не разрешает изменений. Стендовые действия и выключение с привилегиями допустимы только внутри одноразовых VM.

## A. Источники и предыдущий результат

Bash в корне полной копии на хосте. Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP и абсолютные XGW_BASELINE_ARCHIVE, XGW_UPGRADE_ARCHIVE для сохранённых файлов из отчёта 179b380c. Не перезаписывайте входы. Зафиксируйте UTC старта. Перед началом убедитесь, что пары отчётов этого задания ещё нет на GitHub.

~~~bash
set -euo pipefail
umask 077
task=$TASK_SHA
code=bd7bf2e2b0f3ee3201e52077ac29e6179753032f
parent=81a2ef1a7190e353cc3f2bb217151b85a967645b
ref=refs/heads/codex/subscription-window-review-20261227
report=179b380c2f2f1840126dfe81fc2de2caa7b8622f
prior=20927c67b2133a0d0202b8c129c40c1bcae69684
pair=docs/reports/p1-subscription-native-archive-2026-12-27-81a2ef1a
old=a433622221c81fa6270696ac14428bf54b99c929
card=docs/handoff/P1-SUBSCRIPTION-WINDOW-REVIEW-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-window-review.bundle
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
test "$(git rev-parse "$prior^")" = b8a2beadb5326f18dd89c02ab60a5f018ce02f00
git show "$report:$pair.md" | sha256sum | grep -Fx 'cda261a0c0a5c3175a611c39f832141869af4219f5b127fed30b39abb3fb0b2f  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '8d527d097fa1854b6bca065b8a2698b31bbd54dd8a35040b81a714dbf42b4eb6  -'
git show "$prior:docs/handoff/P1-SUBSCRIPTION-NATIVE-ARCHIVE-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx 'e7902785d79a32dd743c7ec2c2760d2d7a5a9914f7ed5d5d5331eedfe73ff743  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-subscription-native-archive.bundle" | sha256sum | grep -Fx '0dd8473c75b8616ee976611beb62e0d987845a30abeb0c36ced80dd9d4bd19ab  -'
pin=$(mktemp -d /var/tmp/xgw-window-review.XXXXXXXX)
mkdir "$pin"/{input,tools,candidate}
git show "$task:$card" | sha256sum | tee "$pin/card.sha256"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' b8b7fdc46ed589cd2311b79ed114fa3f10a5b834a32fa5e2d0605b4aa4d8c44c "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git show -s --format=%P "$parent")" = 9d1ceeeac464ddfdf30c44f74f78cca138a9866b
git diff --name-only "$parent" "$code" >"$pin/helpers"
diff -u - "$pin/helpers" <<'LIST'
docs/helpers/release_archive_window_readiness.py
docs/helpers/release_subscription_ui.py
docs/helpers/subscription_ui_session.py
tests/test_release_stable_health.py
tests/test_subscription_review.py
LIST
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
sha256sum "$pin/helpers" | grep -Fx "c4fb6e1d74e72c9e3c7d5d5745ef01ac5f6b15aa49a081678cde265c50a8bc82  $pin/helpers"
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '20c4c1d4c57c82f18949f4bf73aba2a6951f040a861fffaab079ed64714f3c4a  -'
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
printf '%s  %s\n' 3cad1d2857401f0e36c1fc09b7ea667f7cc708773ee0047235221b437ecfda7b candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" docs/helpers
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
                           (parent, pool, target), (1, 9, 53), strict=True):
    assert row == dict(target=rev, target_only=0, candidate_only=ahead)
print("TREE=PASS FILES=710 CHANGED=0")
PY
git -c http.version=HTTP/1.1 ls-remote --heads origin \
    refs/heads/main refs/heads/integration/proton-ui-20261211 | tee "$pin/target-heads.txt"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" | grep -Fx "$(printf '%s\t%s' "$code" "$ref")"
git show "$report:$pair.json" >"$pin/input/previous.json"
printf '%s  %s\n' 8d527d097fa1854b6bca065b8a2698b31bbd54dd8a35040b81a714dbf42b4eb6 previous.json >>"$pin/input/sources.sha256"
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
assert prev["candidate_tar_sha256"] == "20c4c1d4c57c82f18949f4bf73aba2a6951f040a861fffaab079ed64714f3c4a"
assert prev["bundle_sha256"] == "0dd8473c75b8616ee976611beb62e0d987845a30abeb0c36ced80dd9d4bd19ab"
assert prev["card_sha256"] == "e7902785d79a32dd743c7ec2c2760d2d7a5a9914f7ed5d5d5331eedfe73ff743"
assert prev["native_build"] == prev["audit"]["status"] == "PASS"
assert prev["audit"]["ok"] and prev["audit"]["reproducible"]
assert prev["audit"]["reference_members"] == 766 and prev["audit"]["reference_changes"] == 33
assert prev["inputs"]["files"]["candidate.tar"] == prev["candidate_tar_sha256"]
for label, name, size in (("control", "baseline.tar.gz", 2210773),
                          ("first", "rehearsal.tar.gz", 2223007),
                          ("second", "rehearsal.tar.gz", 2223007)):
    digest = prev["inputs"]["files"][name]
    assert prev["builds"][label]["archive_sha256"] == prev["audit"][label]["sha256"] == digest
    assert prev["builds"][label]["bytes"] == size
    assert prev["audit"][label]["changed_members"] == 0
assert prev["inputs"]["files"]["baseline.tar.gz"] == "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
assert prev["inputs"]["files"]["rehearsal.tar.gz"] == "b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e"
order = ("candidate.tar", "previous.json", "control.tar", "names", "baseline.tar.gz", "rehearsal.tar.gz")
manifest = "".join(prev["inputs"]["files"][name] + "  " + name + "\n" for name in order).encode()
expected = "04eb6e441f86ddcdbae7ba190ef05c5076f399bc2ddee9481f548091e51dae27"
assert hashlib.sha256(manifest).hexdigest() == prev["inputs"]["sources_sha256"] == expected
files = {"from_old_changed_list": "changed", "pool_names": "pool-names", "names": "names"}
changes = {}
for (key, name), count in zip(files.items(), (18, 24, 33), strict=True):
    assert len((root / name).read_bytes().splitlines()) == count
    changes[key + "_count"] = count
    changes[key + "_sha256"] = sha(name)
print(json.dumps(dict(
    job_id="p1-subscription-window-review-2026-12-27-bd7bf2e2", candidate=code, parent=parent, task_sha=task,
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

Сверьте обе целевые ветки с 30bff0ad. Любое движение запишите отдельно. Ошибка идентичности останавливает работу с этими входами. При недоступности архива v0.2.0 остаются контракты и кадры кандидата. Если нет архива кандидата, остаются контракты. При нехватке гостевого кеша продолжайте остальные группы и независимый раздел F. Не заменяйте отсутствующие материалы сборкой.

## B. Изолированные контракты на фикстурах

На хосте используйте уже имеющийся Python 3.12 с pytest, временный HOME и только указанные группы. В тестах чтение systemd и серии состояний подменены фикстурами. При отсутствии pytest тот же блок можно исполнить из копии candidate.tar в Qt-госте с его TEST_PY, каталогом вывода в госте и последующим включением доказательств в манифест. До успешных контрактов чтение состояния ThinkCentre пропустите.

~~~bash
cd "$pin/candidate"
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && $EUID != 0 ]]
mkdir -m 700 "$pin/contract-home" "$pin/contract-tmp"
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_subscription_review.py \
    tests/test_release_stable_health.py tests/test_release_measured_health.py \
    tests/test_release_systemd_recheck.py tests/test_release_archive_window_readiness.py \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
if [[ $contract_rc == 0 ]]; then
    /usr/bin/python3 -I -B - "$pin/contracts.xml" <<'PY'
import sys
import xml.etree.ElementTree as ET
cases = ET.parse(sys.argv[1]).findall(".//testcase")
assert cases and not any(c.find(key) is not None for c in cases for key in ("failure","error","skipped"))
for name, count in (("test_frame_set_is_complete_private_and_never_merged", 4),
                    ("test_incomplete_or_unexpected_output_stays_private", 7),
                    ("test_readable_local_unit_during_stable_health", 5),
                    ("test_strict_cli_exit_preserves_json", 4),
                    ("test_strict_cli_rejects_partial_checks", 5)):
    assert sum(c.get("name", "").split("[")[0] == name for c in cases) == count
print(f"CONTRACTS=PASS NEW=25 TOTAL={len(cases)}")
PY
fi
~~~

Ожидаются 11 новых проверок кадров и 14 для преддопуска, плюс все прежние в этих группах без пропусков. Прежний интерфейс проверки сохраняет RC=0 при успешной диагностике блокировки. Строгий вызов требует всех ключей, отличает блокировку и не пропускает читаемый локальный юнит с изменениями относительно обеих версий.

## C. Три независимые VM

Задайте абсолютный XGW_NOBLE_IMAGE, XGW_QT_CACHE и BROWSER_CACHE_DIR. Используйте сохранённый кеш браузеров, восстановленный по ТЗ 83c149f0. Передайте только комплект из b8a2bead. После создания дисков зафиксируйте общий sources.sha256. Если одна из групп недоступна, не меняйте уже переданный манифест. Выполняйте два блока независимо в том же Bash после A. Не заменяйте отсутствующие кеши сетевой установкой. При недоступности одного кеша поставьте BLOCKED только его группе, при несовпадении суммы — FAIL. Используйте отдельную оболочку для каждого блока, чтобы сбой одного не пропустил другой. Завершите подготовку всех доступных дисков до создания общего носителя входов.

**Qt**

~~~bash
(
set -euo pipefail
[[ ${XGW_NOBLE_IMAGE:?} = /* && ${XGW_QT_CACHE:?} = /* ]]
df -h "$pin" "$XGW_QT_CACHE"
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/image.sha256"
printf '%s  %s\n' \
    56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$XGW_QT_CACHE/unit-qt-base.qcow2" \
    db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c "$XGW_QT_CACHE/unit-qt-base.json" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_QT_CACHE/unit-qt-environment.txt" >"$pin/qt.sha256"
sha256sum --strict -c "$pin/image.sha256"
sha256sum --strict -c "$pin/qt.sha256"
install -m 0400 "$XGW_QT_CACHE/unit-qt-environment.txt" "$pin/input/"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
create_guest() (
    cd "$pin/tools"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
        --cache "$XGW_QT_CACHE" --work "$pin/$1" \
        --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b \
        --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
)
create_guest qt | tee "$pin/OVERLAY-qt.json"
)
~~~

**Firefox и Chromium**

~~~bash
(
set -euo pipefail
accepted_sha=b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747
image=$XGW_NOBLE_IMAGE
printf '%s  %s\n' "$accepted_sha" "$image" >"$pin/image.sha256"
cache=${BROWSER_CACHE_DIR:?Укажите каталог кеша браузеров}
[[ "$cache" = /* && -d "$cache" ]]
printf '%s  %s\n' "$accepted_sha" "$image" \
    7ae7f78f1ab5926b2e26a8e84c2c8c51ccc49ee8156f747ef5b45b4e11849489 "$cache/browser-base.qcow2" \
    009d95badd1603fa85a6fad24e89129861c3c762192d40118391a2b65719c5b2 "$cache/browser-base.json" >"$pin/browser.sha256"
sha256sum --strict -c -- "$pin/browser.sha256"
(
    cd "$pin/candidate"
    for engine in firefox chromium; do
        PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_browser_image overlay \
            --accepted-sha256 "$accepted_sha" --cache "$cache" --work "$pin/$engine" \
            | tee "$pin/OVERLAY-$engine.json"
    done
)
/usr/bin/python3 -I -B - "$cache/browser-base.json" <<'PY'
import json
import sys
from pathlib import Path

record = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print("BROWSER_ROOT=" + record["browser_root"])
PY
)
~~~

По очереди загрузите доступные `$pin/{qt,firefox,chromium}/trial.qcow2` в KVM, Ubuntu Noble x86_64, 4 vCPU, 4096 МБ. Для каждого свой instance-id, serial log с момента загрузки и новый пустой диск результатов. Виртуальная сеть отключена `-nic none`, общих каталогов нет. Подключите содержимое `$pin/input` через readonly=on, смонтируйте ro,noatime. Укажите гостю абсолютные XGW_INPUT_DIR и XGW_RESULT_DIR. PASS_ID равен qt, firefox или chromium. Браузерным гостям передайте BROWSER_ROOT из сверенной записи кеша. Сохраните сведения об образах до и после. При любом исходе выполните E для каждой поднятой VM.

## D. Изолированная проверка

Внутри соответствующего гостя, как обычный пользователь, запустите в Bash. При нарушении изоляции остановите проверки в этом госте. При ошибке одного сценария сохраните его исходный лог и продолжайте независимые. Лимит каждой сессии 8 минут с запасом на раскладку архива. Общий лимит VM учитывает все сессии и выключение.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]]
[[ ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
case "${PASS_ID:?}" in
    qt) TEST_PY="$HOME/dns-env/bin/python"; views=(builtin proton); extra=() ;;
    firefox|chromium)
        [[ ${BROWSER_ROOT:?} = /var/tmp/xgw-* ]]
        TEST_PY="$BROWSER_ROOT/venv/bin/python"
        views=("$PASS_ID")
        extra=(--browser-root "$BROWSER_ROOT")
        ;;
    *) exit 2 ;;
esac
test -x "$TEST_PY"
inputs=$XGW_INPUT_DIR
(cd "$inputs" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 3cad1d2857401f0e36c1fc09b7ea667f7cc708773ee0047235221b437ecfda7b "$inputs/candidate.tar" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-subscription-ui.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-window-review-2026-12-27-bd7bf2e2-$PASS_ID"
mkdir "$out" "$work/src" "$work"/{home,tmp,runtime}
tar -xf "$inputs/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$out/OFFLINE.log"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
ip netns list >"$out/ns-before"
test ! -s "$out/ns-before"
if [[ $PASS_ID = qt ]]; then
    bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/before.txt"
    cmp "$out/before.txt" "$inputs/unit-qt-environment.txt"
fi
: >"$out/rc.log"
if [[ -f $inputs/baseline.tar.gz && -f $inputs/candidate.tar.gz ]]; then
    mapfile -t changed <"$inputs/names"
    test "${#changed[@]}" -eq 33
    rc=0
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
        --previous "$inputs/baseline.tar.gz" --previous-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
        --archive "$inputs/candidate.tar.gz" --sha256 b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e \
        --source "$work/src" "${changed[@]}" >"$out/delta.log" 2>&1 || rc=$?
    printf 'DELTA RC=%s\n' "$rc" >>"$out/rc.log"
else
    echo DELTA=BLOCKED >>"$out/rc.log"
fi
role=candidate
for view in "${views[@]}"; do
    if [[ ! -f $inputs/$role.tar.gz ]]; then
        echo "$role-$view=BLOCKED" >>"$out/rc.log"
        continue
    fi
    log="$out/$role-$view.log"
    rc=0
    start=$SECONDS
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        XDG_RUNTIME_DIR="$work/runtime" PYTHONPATH=.:src \
        timeout -k 10s 8m "$TEST_PY" -B -P -m docs.helpers.release_subscription_ui \
        --review-dir "$out/$view" --role "$role" --view "$view" --archive "$inputs/$role.tar.gz" \
        "${extra[@]}" >"$log" 2>&1 || rc=$?
    printf '%s-%s RC=%s seconds=%s\n' "$role" "$view" "$rc" "$((SECONDS-start))" >>"$out/rc.log"
    cat "$log"
done
cat "$out/rc.log"
~~~

**Критерии для каждой VM**

* Если доступны обе версии, нужен `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=33`. В каждом виде обязателен маркер ARCHIVE=PASS с полным SHA-256 b555e481… и `MANIFEST=MATCH FILES=636`, затем `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`, `REVIEW_FRAMES=4` для каждого Qt или 8 для каждого браузера, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=…`. Проверяйте RC и полные маркеры. Для результатов используйте диск с правами POSIX, приватные каталоги вне исходников и без общих каталогов хоста. По одному логу на вид.
* В «Отвечают» остаются Active и Slow. «Все» открывает ещё Offline, Expired, Disabled и Waiting. «Белые списки» отсутствуют в обоих списках. Проверьте переход в бесплатный пул, сохранение выбора, пустое состояние и восстановление двух ответов. Встроенный Qt использует светлую тему, Proton — боковую панель настоящего окна с тёмной темой. В обоих случаях отдельно снята всплывающая подсказка «Отвечают».
* Для каждого браузерного лога нужны BROWSER_CACHE=PASS, версия движка, два `SERVED_ASSETS=PASS FILES=8` и по одному `VIEWPORT=1280 RESULT=PASS`, `VIEWPORT=390 RESULT=PASS`. В каждом размере отдельный контекст. У кандидата учитываются aria-pressed, фокус, подсказки, Escape, Tab, Space, групповые действия, обновление счётчиков с 2 до 0 и обратно по данным демо. Запросы записи и ошибки страницы недопустимы. Ответ FreePool имитируется. Проверки загрузки внешних серверов здесь нет. Ожидаются Firefox 162.0 и Chromium 160.0.8195.19. Подсказка «Все» показана после Tab.

## E. Сохранение свидетельств и выключение

Сначала закройте демо, завершите процессы стенда и все записи в журналы. Проверьте отсутствие остатков в `$work/tmp`, работающих процессов XGW и браузеров. Выполняйте только доступные шаги при раннем отказе, отметив пропуски. Сбой проверки или сохранения не должен помешать штатному выключению гостя.

~~~bash
set +e
if [[ $PASS_ID = qt ]]; then
    bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/after.txt"
    cmp "$out/before.txt" "$out/after.txt"
    echo "ENVIRONMENT RC=$?" >>"$out/rc.log"
else
cleanup_rc=0
/usr/bin/python3 -I -B - "$BROWSER_ROOT" <<'PY' | tee "$out/browser-cleanup.log" || cleanup_rc=$?
import sys
import time
from pathlib import Path

root = Path(sys.argv[1]).resolve(strict=True)
names = {"firefox", "firefox-bin", "chromium", "chrome", "chrome-headless",
         "headless_shell", "playwright", "chrome_crashpad"}


def remaining():
    count = 0
    for task in Path("/proc").glob("[0-9]*"):
        try:
            if task.joinpath("comm").read_text().strip() in names:
                count += 1
            elif task.joinpath("exe").readlink().is_relative_to(root):
                count += 1
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
    return count


start = time.monotonic()
first = left = remaining()
while left and time.monotonic() - start < 15:
    time.sleep(0.25)
    left = remaining()
elapsed = time.monotonic() - start
print(f"CLEANUP_FIRST={first} CLEANUP_FINAL={left} WAIT_S={elapsed:.2f}")
sys.exit(1 if left else 0)
PY
    echo "BROWSER_CLEANUP RC=$cleanup_rc" >>"$out/rc.log"
fi
(
    set -e
    [[ "$(ls /sys/class/net)" = lo ]]
    [[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
    [[ -z $(find "$work/tmp" -maxdepth 1 -name 'xgw-sub-ui-*' -print -quit) ]]
    ip netns list >"$out/ns-after"
    diff -u "$out/ns-before" "$out/ns-after"
    test "$(cat "$out/boot-id")" = "$(cat /proc/sys/kernel/random/boot_id)"
    (cd "$inputs" && sha256sum --strict -c sources.sha256)
) >"$out/cleanup.log" 2>&1
echo "CLEANUP RC=$?" >>"$out/rc.log"
(
    set -euo pipefail
    cd "$out"
    test ! -e results.sha256
    find . -type f ! -path ./results.sha256 -print0 | LC_ALL=C sort -z \
        | xargs -0 -r sha256sum >results.sha256
    sha256sum --strict -c results.sha256
    sha256sum results.sha256
)
echo "MANIFEST RC=$?"
sync
sudo -n systemctl poweroff
~~~

Статус MANIFEST пишите только в serial log. После формирования results.sha256 запрещена дозапись даже в rc.log. Сохраните исходные файлы и первую ошибку без правок. При проблеме выключения зафиксируйте фактический исход. На хосте после выхода QEMU задайте для каждой VM PASS_ID, QEMU_RC, XGW_SERIAL_LOG и абсолютный RESULT_COPY с копией каталога результатов, извлечённой без изменения содержимого.

~~~bash
[[ $PASS_ID = qt || $PASS_ID = firefox || $PASS_ID = chromium ]]
[[ $EUID != 0 && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/tools/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/image.sha256"
case "$PASS_ID" in
    qt) sha256sum --strict -c "$pin/qt.sha256" ;;
    *) sha256sum --strict -c "$pin/browser.sha256" ;;
esac
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
[[ ${RESULT_COPY:?} = /* ]]
(cd "$RESULT_COPY" && sha256sum --strict -c results.sha256 && sha256sum results.sha256)
~~~

Убедитесь, что у всех поднятых VM разные boot-id, остающиеся неизменными во время каждой проверки. Идентификаторы оставьте локально. Сверьте хеши манифестов с serial log и отдельно сохраните исходы CLEANUP и SHUTDOWN каждого гостя.

**Визуальная проверка после извлечения результатов**

Откройте изображения локально доступным средством просмотра без отправки в сторонние сервисы. Просматривайте только захваченные окна демо. Не подключайте к гостю графическую сессию хоста. По шести наборам (builtin, proton, Firefox и Chromium при 1280 и 390) должны быть четыре файла с суффиксами `-responding.png`, `-tip.png`, `-all.png`, `-empty.png`. Проверьте каждый набор. Укажите число действительно просмотренных кадров и раздельный итог для каждого размера.

1. Читаемы ли подписи «Отвечают» и «Все», различимы ли выбранный фильтр и клавиатурный фокус. Нет ли наложений, потери русских символов и обрезанных кнопок.
2. Умещается ли текст подсказки. В Qt кадр содержит только саму подсказку и не подтверждает её положение относительно главного окна. В браузерах при обеих ширинах проверьте границы и привязку к кнопке.
3. Проверьте видимость строк и групповых действий в области просмотра, подсказку пустого списка. Для полного состава используйте отдельные проверки данных и элементов, поскольку список может прокручиваться.
4. Для дефекта укажите вид, размер, состояние и краткое наблюдение. Разделите ошибку стенда и недостаток продукта. Подтвердите возможность открыть PNG. Хеши, размеры и количество файлов не заменяют осмотр.

`UI_CAPTURE=PASS` требует всех 24 кадров, проверок трёх VM и подтверждения манифестов. `UI_VISUAL=PASS` требует просмотра всех кадров и отсутствия обнаруженных дефектов. При отсутствии инструмента укажите BLOCKED и сохраните комплект локально для просмотра. В `UI_MANUAL` отмечайте только самостоятельную интерактивную проверку в госте. При отсутствии локального графического сеанса укажите BLOCKED, даже если просмотрели все кадры.

## F. Преддопуск ThinkCentre только для чтения

Этот этап выполняет Flash один раз от обычного пользователя рабочего ThinkCentre, после остановки VM. При недоступном визуальном осмотре всё равно выполните F, если приняты PIN, TREE, контракты и сверены оба архива. Отсутствие обязательного входа даёт HOST_READY=BLOCKED. Не выполняйте этот блок внутри VM или на другой машине. Используйте окружение владельца для проверки ярлыка XDG. Результат диагностики, коды и stderr остаются в приватном временном каталоге. При ограничении на чтение остановитесь без sudo. Никаких активных сетевых проб.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $pin = /var/tmp/xgw-window-review.* ]]
cd "$pin/candidate"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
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

## G. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates опубликуйте только `docs/reports/p1-subscription-window-review-2026-12-27-bd7bf2e2.md` и одноимённый JSON. Сохраните schema=1, job_id, поля identity.json на верхнем уровне, UTC начала и конца, версии, модель исполнителя, outcomes и phases с реальными RC, длительностями, первой ошибкой и SHA-256 свидетельств. Отсутствующие данные оставьте null. Имена и хеши входов возьмите из фактического sources.sha256. Проверьте согласованность обоих файлов из корня ветки отчётов, если есть identity.json.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-subscription-window-review-2026-12-27-bd7bf2e2 <<'PY'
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

Отразите PIN, TREE, TARGET_HEADS, CONTRACTS, CACHE, OFFLINE_GUEST, ARCHIVE_DELTA, четыре сессии, шесть размеров, UI_CAPTURE, UI_VISUAL, UI_MANUAL, CLEANUP, MANIFEST и SHUTDOWN для каждой VM, READINESS и HOST_READY. В отчёт включите итоги по каждому набору, число сохранённых и фактически просмотренных кадров. Полный PASS по заданию требует успешных обязательных проверок, UI_VISUAL и HOST_READY. Дефект означает FAIL, недоступная фаза или штатная блокировка означают BLOCKED при отсутствии отказов. UI_MANUAL учитывается отдельно. Не переносите результаты предыдущих запусков как новые. HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY остаются SKIPPED. LIVE_RUSTDESK, LIVE_YOUTUBE и DAY_SELECTIVE остаются NOT_RUN.

Не публикуйте кадры, XML, исходный JSON готовности, пути, снимки статуса, сырые журналы, конфигурацию, имена устройств или участников, адреса, ключи, boot-id, архивы и образы. Сохраните исходные материалы и кеши приватно. Не правьте старые отчёты, планы, задание или код.
