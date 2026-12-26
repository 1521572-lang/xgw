# ThinkCentre · P1 · Полная регрессия для архива FreePool Qt

Обе сборки архива с фильтром «Отвечают» совпали побайтно. В стенде прошли 81 проверка, 53 проверки Qt из архива, 16 этапов установленного комплекта и оба вида отката к v0.2.0. Отчёт принят по SHA ТЗ, бандла и исходников. [Отчёт Flash 8b12d141](https://github.com/1521572-lang/xgw/blob/8b12d1417f46ea2e72c4c91500ff2a1bad316567/docs/reports/p1-freepool-qt-archive-2026-12-22-f6e5b045.md).

Проверьте полный Unit and Qt на закреплённом кандидате в одноразовой Ubuntu 24.04 VM без внешней сети. Выделенная группа Qt должна выполнить 53 проверки фильтра, а новый аудит должен принимать историческую структуру только с явным флагом `--legacy-qt-groups`. Проверьте два уже сохранённых архива и их состав по SHA-256. Установка и работа шлюза относятся к отдельному этапу. На хосте нужны только тестовый клон, сохранённые архивы и управление VM под обычным пользователем.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-freepool-qt-ci-2026-12-26-8510bc16` |
| Кандидат и родитель | `8510bc167cd52cbfecad5e4c7f388e01c0551397` и `f6e5b0455847aafe9669dac2778f59561fb8ae54` |
| ТЗ и отчёт репетиции | `84d8fbe51c8f0dd14281e851ea75a48441ab52f2` и `8b12d1417f46ea2e72c4c91500ff2a1bad316567` |
| Ветка бандла | `refs/heads/codex/freepool-qt-ci-20261226` |
| Бандл и SHA-256 | `docs/handoff/artifacts/xgw-p1-freepool-qt-ci.bundle` · `1b62032b08a322a8de2d5520e9d7525fff56971f03740acc45c7c0994d4b7e13` |
| SHA-256 candidate.tar и parent.tar | `8cb0fc9de744022b4fc563eff23222fe122ded75b464cb2aa249f9f304aba597` · `ec64812b35fddeb6f678db99100f4ee1d8fe4cc18cfdeafae4bb8d8ffe809353` |
| Архив с FreePool Qt | `5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa` · 2 214 763 байта · Qt `91ea801b12aa92b0` |
| Контрольный v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` · 2 210 773 байта |
| SHA-256 базового JUnit | `1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b` |
| Источник базового JUnit | [Сверка XML](https://github.com/1521572-lang/xgw/blob/3b6ea2ba30d7fa48dd234017417c7eb8084dc3de/docs/reports/p2-ci-xml-inventory-2026-12-22-d2db74a3.json). 5 844 случая, включая 96 штатных пропусков. |
| Неизменившийся сценарий CI | `90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30` |

## A. Закрепление исходников и входов

Задайте `TASK_SHA` по NEXT_STEP, `XGW_NOBLE_IMAGE` и `XGW_QT_CACHE` для принятых образов. `XGW_FREEPOOL_QT_ARCHIVE` и `XGW_BASELINE_ARCHIVE` указывают на сохранённые поставки. `XGW_CI_BASELINE_XML` указывает на неизменённый `junit.xml` из предыдущего полного прогона, подтверждённый сверкой `3b6ea2ba`. При недоступном файле выполните независимые фазы, а зависимые отметьте BLOCKED. Несовпадение контрольной суммы означает FAIL. По результатам предыдущего ENOSPC проверьте свободное место для оверлея и сохранения выбранных артефактов. При запуске через cloud-init используйте новый instance-id для нового оверлея.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ из NEXT_STEP}
code=8510bc167cd52cbfecad5e4c7f388e01c0551397
parent=f6e5b0455847aafe9669dac2778f59561fb8ae54
report=8b12d1417f46ea2e72c4c91500ff2a1bad316567
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/freepool-qt-ci-20261226
card=docs/handoff/P1-FREEPOOL-QT-CI-THINKCENTRE-2026-12-26.md
bundle=docs/handoff/artifacts/xgw-p1-freepool-qt-ci.bundle
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = cdaaa7b6d4925fc228c55fe72df900ff9786ab64
test "$(git rev-parse "$report^^")" = 84d8fbe51c8f0dd14281e851ea75a48441ab52f2
pair=docs/reports/p1-freepool-qt-archive-2026-12-22-f6e5b045
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '2647101e20292f38f1fe655b9c9874ec0baceacd2d26acbd1a429d5cd4ba2f06  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '88abdeaa34a371a1db71715e29e59e72e7dfc4ebccb591c6b92badc9e2afdc09  -'
git show 84d8fbe51c8f0dd14281e851ea75a48441ab52f2:docs/handoff/P1-FREEPOOL-QT-ARCHIVE-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx '0a544151ad1bc026c9a027c77bb9acb066de94b6b137d9d954804dceaff85819  -'
git show 84d8fbe51c8f0dd14281e851ea75a48441ab52f2:docs/handoff/artifacts/xgw-p1-freepool-qt-archive.bundle | sha256sum | grep -Fx 'c47b06154f7d25a327098d711478f1ff1b697ce41c49e07533646becff1a5369  -'
git show 3b6ea2ba30d7fa48dd234017417c7eb8084dc3de:docs/reports/p2-ci-xml-inventory-2026-12-22-d2db74a3.json \
    | sha256sum | grep -Fx '6d59161d1c7ba909baeed318acc46b639468b27fcbf8e4d89d7a3078fc09993d  -'
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$task" -- "$bundle")" = "$task"
ci_pin=$(mktemp -d /var/tmp/xgw-freepool-ci.XXXXXXXX)
mkdir -- "$ci_pin/input"
git show "$task:$bundle" >"$ci_pin/code.bundle"
printf '%s  %s\n' 1b62032b08a322a8de2d5520e9d7525fff56971f03740acc45c7c0994d4b7e13 "$ci_pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$ci_pin/code.bundle"
test "$(git bundle list-heads "$ci_pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$ci_pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git -c tar.umask=0002 archive --format=tar "$parent" \
    | sha256sum | grep -Fx 'ec64812b35fddeb6f678db99100f4ee1d8fe4cc18cfdeafae4bb8d8ffe809353  -'
git diff --name-only "$parent" "$code" >"$ci_pin/changed"
diff - "$ci_pin/changed" <<'CHANGED'
docs/helpers/release_ci_evidence.py
docs/helpers/release_ci_summary.py
tests/test_release_ci_evidence.py
CHANGED
ship=(README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
git diff --exit-code "$parent" "$code" -- "${ship[@]}" tests/run_unit_ci.sh .github/workflows/unit.yml
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$ci_pin/input/package-delta.txt"
diff - "$ci_pin/input/package-delta.txt" <<'SHIP'
src/xgw/generator/builder.py
src/xgw/gui/listing.py
src/xgw/gui/operations.py
src/xgw/gui/pages.py
src/xgw/gui/zapret2.py
src/xgw/ui/app.css
src/xgw/ui/app.js
src/xgw/ui/index.html
src/xgw/ui/zapret2.css
src/xgw/ui/zapret2.html
src/xgw/ui/zapret2.js
src/xgw/watch/panel.py
src/xgw/watch/panel_netcheck.py
src/xgw/watch/zapret2_control.py
src/xgw/watch/zapret2_management.py
src/xgw/zapret2.py
vpn_ui/xgw/catalog.py
vpn_ui/xgw/sidebar.py
SHIP
git -c tar.umask=0002 archive --format=tar -o "$ci_pin/input/candidate.tar" "$code"
printf '%s  %s\n' 8cb0fc9de744022b4fc563eff23222fe122ded75b464cb2aa249f9f304aba597 candidate.tar >"$ci_pin/input/sources.sha256"
printf '%s  %s\n' "$(sha256sum "$ci_pin/input/package-delta.txt" | cut -d' ' -f1)" package-delta.txt \
    >>"$ci_pin/input/sources.sha256"
tar -xOf "$ci_pin/input/candidate.tar" docs/helpers/release_integration_preflight.py >"$ci_pin/tree.py"
/usr/bin/python3 -I -B "$ci_pin/tree.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$parent" --candidate "$code" --target "$target" | tee "$ci_pin/TREE.json"
git -c http.version=HTTP/1.1 ls-remote --heads origin \
    refs/heads/main refs/heads/integration/proton-ui-20261211 | tee "$ci_pin/target-heads.txt"
copy_input() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "$name" | tee -a "$ci_pin/inputs.log"
    elif [[ "$src" = /* ]] && printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -; then
        install -m 0400 -- "$src" "$ci_pin/input/$name"
        printf '%s  %s\n' "$digest" "$name" >>"$ci_pin/input/sources.sha256"
    else
        printf '%s=FAIL\n' "$name" | tee -a "$ci_pin/inputs.log"
    fi
}
copy_input "${XGW_CI_BASELINE_XML:-}" baseline.xml 1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b
copy_input "${XGW_FREEPOOL_QT_ARCHIVE:-}" upgrade.tar.gz 5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa
copy_input "${XGW_BASELINE_ARCHIVE:-}" baseline.tar.gz ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
[[ "${XGW_QT_CACHE:?}" = /* ]]
df -h -- "$ci_pin" "$XGW_QT_CACHE"
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$ci_pin/image.sha256"
sha256sum --strict -c "$ci_pin/image.sha256"
printf '%s  %s\n' \
    5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb "$XGW_QT_CACHE/unit-qt-base.qcow2" \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 "$XGW_QT_CACHE/unit-qt-base.json" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_QT_CACHE/unit-qt-environment.txt" >"$ci_pin/cache.sha256"
sha256sum --strict -c "$ci_pin/cache.sha256"
install -m 0400 -- "$XGW_QT_CACHE/unit-qt-environment.txt" "$ci_pin/input/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$ci_pin/input/sources.sha256"
(cd "$ci_pin/input" && sha256sum --strict -c sources.sha256)
printf 'PIN=PASS\n'
mkdir "$ci_pin/tools"
tar -xf "$ci_pin/input/candidate.tar" -C "$ci_pin/tools" \
    docs/helpers/noble_vm_shutdown.py docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$ci_pin/tools/docs/helpers/noble_vm_shutdown.py" \
    | sha256sum --strict -c -
(
    cd "$ci_pin/tools"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
        --cache "$XGW_QT_CACHE" --work "$ci_pin/guest" \
        --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
        --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
) | tee "$ci_pin/IMAGE.json"
test -s "$ci_pin/guest/trial.qcow2"
~~~

TREE ожидается 710/710, разница с принятым кандидатом 0/1 по истории, с `30bff0ad` 0/44. Если головы на GitHub сдвинулись, отметьте TARGET_HEADS=CHANGED и используйте закреплённые SHA. Все блоки A и C используйте в одном Bash хоста. Блок B исполняйте целиком в одном Bash гостя, включая аудит после pytest. Перед запуском сверьте файлы входов. Отдельно запишите факт совпадения контрольной суммы образа и свободное место в обезличенном виде, если оно повлияло на задачу.

## B. Архивы, целевые проверки и полная регрессия

Загрузите `trial.qcow2` с `-nic none` и последовательным журналом. Подключите диск из `$ci_pin/input` с `readonly=on` и смонтируйте `ro,noatime`. Задайте в госте `XGW_INPUT_DIR` на этом диске и `TEST_PY` из принятого окружения. Для тестов используются локальные фикстуры и loopback гостя. При сбое отдельной проверки сохраните её первый результат и доведите остальные доступные фазы до конца.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 8cb0fc9de744022b4fc563eff23222fe122ded75b464cb2aa249f9f304aba597 "$XGW_INPUT_DIR/candidate.tar" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
ci_work=$(mktemp -d /var/tmp/xgw-freepool-ci.XXXXXXXX)
mkdir -m 700 -- "$ci_work/src" "$ci_work/home" "$ci_work/tmp" "$ci_work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$ci_work/src"
cd "$ci_work/src"
sha256sum --strict -c - <<'FILES'
0fb133a9577568d72b39869e4b72816ca042ff7a93bd40cc3a3cec254012be95  docs/helpers/release_ci_evidence.py
04cef4a922a61ce6f0b0154839675094299e29cd4b3a0ea3abbf10caadcf234d  docs/helpers/release_ci_summary.py
02b160a063f729f4d358ceca6b77799d01b2faa5db40b0c95e50892cf59f1b0b  tests/test_release_ci_evidence.py
90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30  tests/run_unit_ci.sh
FILES
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest | tee "$ci_work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$ci_work/environment-before.txt"
cmp -- "$ci_work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
if [[ -f "$XGW_INPUT_DIR/upgrade.tar.gz" && -f "$XGW_INPUT_DIR/baseline.tar.gz" ]]; then
    pair_rc=0
    mapfile -t changes <"$XGW_INPUT_DIR/package-delta.txt"
    (
        test "$(stat -c %s "$XGW_INPUT_DIR/upgrade.tar.gz")" = 2214763 || exit 1
        test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773 || exit 1
        PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
            --previous "$XGW_INPUT_DIR/baseline.tar.gz" --previous-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
            --archive "$XGW_INPUT_DIR/upgrade.tar.gz" --sha256 5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa \
            --source "$ci_work/src" "${changes[@]}"
    ) >"$ci_work/PAIR.log" 2>&1 || pair_rc=$?
    grep -Fxq 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=18' "$ci_work/PAIR.log" || pair_rc=1
    printf 'PAIR RC=%s\n' "$pair_rc" | tee -a "$ci_work/rc.log"
else
    printf 'PAIR=BLOCKED\n' | tee -a "$ci_work/rc.log"
fi

focus() {
    local label=$1 rc=0
    shift
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$ci_work/home" TMPDIR="$ci_work/tmp" \
        XDG_RUNTIME_DIR="$ci_work/runtime" PYTHONPATH=.:src:tests XGW_ROOT="$ci_work/root-$label" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        timeout -k 10s 30m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -v --tb=short --junitxml="$ci_work/$label.xml" "$@" >"$ci_work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$ci_work/rc.log"
}
focus POOL tests/test_gui_pool_replies.py
focus CORE \
    tests/test_media_range_proof.py tests/test_playback_seek_flow.py tests/test_playback_seek_replay.py \
    tests/test_release_ci_evidence.py tests/test_release_measured_health.py \
    tests/test_release_pool_replies_probe.py tests/test_release_stable_health.py \
    tests/test_selective_day_evidence.py tests/test_selective_fallback_evidence.py \
    tests/test_selective_split_evidence.py tests/test_selective_vpn_return.py tests/test_selective_vpn_seek.py \
    tests/test_release_ci_summary.py tests/test_release_web_rollback.py \
    tests/test_selective_admission.py tests/test_standalone_cdn_compare.py
ci_rc=0
XGW_CI_QT_TIMEOUT=30m timeout -k 30s 300m bash tests/run_unit_ci.sh "$TEST_PY" "$ci_work/unit-qt" \
    >"$ci_work/UNIT-QT.log" 2>&1 || ci_rc=$?
printf 'UNIT_QT RC=%s\n' "$ci_rc" | tee -a "$ci_work/rc.log"

baseline="$XGW_INPUT_DIR/baseline.xml"
args=(--require-passed "$ci_work/POOL.xml" --require-passed "$ci_work/CORE.xml")
if [[ -f "$baseline" ]]; then
    printf '%s  %s\n' 1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b "$baseline" | sha256sum --strict -c -
    args+=(--baseline "$baseline" --require-added-in-focus 640)
    printf 'BASELINE_JUNIT=PASS\n' | tee -a "$ci_work/rc.log"
else
    printf 'BASELINE_JUNIT=BLOCKED\n' | tee -a "$ci_work/rc.log"
fi
summary_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_ci_summary "$ci_work/unit-qt" "${args[@]}" \
    >"$ci_work/UNIT_SUMMARY.json" || summary_rc=$?
printf 'UNIT_SUMMARY RC=%s\n' "$summary_rc" | tee -a "$ci_work/rc.log"

audit_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P - "$ci_work" <<'PY' >"$ci_work/AUDIT.log" 2>&1 || audit_rc=$?
import json
import sys
from collections import Counter
from pathlib import Path

from docs.helpers.acceptance_test_gate import read
from docs.helpers.release_ci_summary import SUITES
from docs.helpers.release_ci_evidence import main as evidence_main
from docs.helpers.noble_image_cache import digest

root = Path(sys.argv[1])
source = Path.cwd()
summary = json.loads((root / "UNIT_SUMMARY.json").read_bytes())
rc = (root / "rc.log").read_text().splitlines()
for label in ("POOL", "CORE", "UNIT_QT", "UNIT_SUMMARY"):
    assert [line for line in rc if line.startswith(label + " ")] == [f"{label} RC=0"], label
assert summary["ok"] and summary["focus"]["ok"]
assert summary["focus"]["cases"] == 768 and summary["focus"]["reports"] == 2

def module(name):
    return name.partition("::")[0].rsplit(".", 1)[-1]

added = {
    "test_gui_pool_replies": 53, "test_media_range_proof": 33,
    "test_playback_seek_flow": 57, "test_playback_seek_replay": 46,
    "test_release_ci_evidence": 37, "test_release_measured_health": 38,
    "test_release_pool_replies_probe": 18, "test_release_stable_health": 44,
    "test_selective_day_evidence": 76, "test_selective_fallback_evidence": 91,
    "test_selective_split_evidence": 76, "test_selective_vpn_return": 31,
    "test_selective_vpn_seek": 40,
}
pool = read(root / "POOL.xml", source)
core = read(root / "CORE.xml", source)
suite = read(root / "unit-qt/junit-test_gui_pool_replies.xml", source)
assert pool == suite and len(pool) == 53 and pool.keys().isdisjoint(core)
assert Counter(map(module, core | pool)) == added | {
    "test_release_ci_summary": 43, "test_release_web_rollback": 20,
    "test_selective_admission": 23, "test_standalone_cdn_compare": 42,
}
if baseline := summary.get("baseline"):
    assert baseline["baseline_cases"] == 5844
    assert not baseline["missing_tests"] and not baseline["new_skips"]
    expected = {name for name in core.keys() | pool.keys() if module(name) in added}
    assert set(baseline["added_tests"]) == expected
assert summary["total"] == {"passed": 6388, "failure": 0, "error": 0, "skipped": 96}
assert summary["suites"]["test_gui_pool_replies"]["passed"] == 53
assert set(summary["suites"]) == set(SUITES) and len(SUITES) == 8

names = [f"unit-qt/junit-{suite}.xml" for suite in SUITES] + [
    "unit-qt/junit.xml", "unit-qt/coverage.xml", "POOL.xml", "CORE.xml",
]
manifest = root / "JUNIT.sha256"
hashes = {name: digest(root / name) for name in names}
manifest.write_text("".join(f"{sha}  {name}\n" for name, sha in hashes.items()))
print("MANIFEST_SHA256=" + digest(manifest))
assert evidence_main([
    str(root / "unit-qt"), "--manifest", str(manifest), "--manifest-sha256", digest(manifest),
    "--focus-sha256", "POOL=" + hashes["POOL.xml"],
    "--focus-sha256", "CORE=" + hashes["CORE.xml"],
]) == 0
print(f"AUDIT=PASS GROUPS={len(SUITES)} FOCUS=768 FILES={len(names)}")
PY
printf 'AUDIT RC=%s\n' "$audit_rc" | tee -a "$ci_work/rc.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$ci_work/environment-after.txt"
cmp -- "$ci_work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

Ожидаются POOL 53/53 и CORE 715/715. В полном прогоне ожидаются 6 388 успешных, 96 штатных пропусков и ноль ошибок. Разберите каждое отличие и сохраните первый результат. Должны совпасть 640 дополнительных наименований с параметрами по сравнению с сохранённым JUnit из 5 844 случаев, все проходят также в целевых группах. Аудит по 8 группам, 2 итоговым XML и 2 целевым XML ожидает 12 уникальных имён. Если предыдущий JUnit отсутствует, опубликуйте выводы по доступным фазам. Если нужно повторить только аудит, используйте оригинальные XML и журналы. Выполненные фазы pytest и сборки повторять для этого не нужно.

## C. Сохранение свидетельств и выключение

Сохраните обе суммы архивов, фактическое время выхода QEMU, XML, манифест, журналы и первый результат. Копируйте только выбранные результаты и не архивируйте весь оверлей. При любом исходе проверьте отсутствие остатков процессов и установки в госте, выключите гостя одним `sudo -n systemctl poweroff` и дождитесь завершения QEMU. После выхода QEMU укажите на хосте фактический `QEMU_RC` и абсолютный `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$ci_pin/guest/trial.qcow2" \
    2>&1 | tee "$ci_pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$ci_pin/tools/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$ci_pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$ci_pin/image.sha256" "$ci_pin/cache.sha256"
(cd "$ci_pin/input" && sha256sum --strict -c sources.sha256)
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
test "$QEMU_RC:$image_rc:$shutdown_rc" = 0:0:0
~~~

## D. Отчёт

Опубликуйте `docs/reports/p1-freepool-qt-ci-2026-12-26-8510bc16.{md,json}` одним коммитом в `docs/thinkcentre-updates`. Используйте [формат schema=1](https://github.com/1521572-lang/xgw/blob/8b12d1417f46ea2e72c4c91500ff2a1bad316567/docs/reports/p1-freepool-qt-archive-2026-12-22-f6e5b045.json). Укажите `job_id`, `candidate`, `parent`, `task_sha`, `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha`, `prior_task_sha`, `release_sha256`, `baseline_junit_sha256`, `junit_sha256`, `coverage_sha256`, `manifest_sha256`, `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc`. Для интервала ожидаются начало, выход QEMU и завершение в таком порядке. Если VM не запускалась, укажите null для её времени выхода. При недоступном входе укажите null для его непроверенной суммы.

В `outcomes` и `phases` отразите фактические коды и длительности PIN, TREE, TARGET_HEADS, IMAGE, OFFLINE_GUEST, ENVIRONMENT, PAIR, BASELINE_JUNIT, POOL, CORE, UNIT_QT, UNIT_SUMMARY, AUDIT, CLEANUP и SHUTDOWN. Укажите числа total, passed, failed, errors и skipped для трёх групп тестов и результаты по всем восьми группам CI. Запишите итог сохранения исходных материалов и точный SHA-256 Markdown/JSON предыдущего отчёта. Публикуйте только обезличенные данные. Привилегированные действия хоста и применение архива обозначьте SKIPPED. Живой этап YouTube и суточное наблюдение сохраняют статус NOT_RUN.

Для общего PASS нужны обе поставки и исходный JUnit с закреплёнными суммами, успешные TREE, PAIR, POOL, CORE, UNIT_QT, UNIT_SUMMARY, AUDIT, CLEANUP и SHUTDOWN. Отсутствие входа при успешных независимых фазах даёт BLOCKED. Любой подтверждённый сбой даёт FAIL. Указывайте полный SHA коммита публикации ТЗ и бандла в `task_sha`. Значения `prior_report_sha` и `prior_task_sha` берите из таблицы в начале задания.
