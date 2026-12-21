# ThinkCentre · P2 · Полная регрессия панели, YouTube с VPN и FreePool

Flash, [репетиция установки и отката](https://github.com/1521572-lang/xgw/blob/ad16064f0894fd4b1e998defec5b016a3799c0eb/docs/reports/2026-12-21T1100Z_p1-panel-snapshot-rollback.md) уже принята в VM, [решение внесено в план](https://github.com/1521572-lang/xgw/commit/18cb16e1ace2b591a5208d17532545bac83c9c26). Повторять её не нужно. Проверьте общую регрессию после `3b892a6d` по [сохранённому JUnit R2](https://github.com/1521572-lang/xgw/blob/3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7/docs/reports/2026-12-21T0650Z_p2-combined-ci-evidence-r2.md). В кандидате изменены только `docs/helpers/release_ci_summary.py` и его тесты. Режим `--require-added-in-focus 98` требует, чтобы каждый новый случай с точным именем, модулем и параметрами прошёл отдельно и в полном наборе. Обычная сводка сохраняет прежний формат.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-snapshot-ci-2026-12-21-40759d12` |
| Предыдущий отчёт и ТЗ | `ad16064f0894fd4b1e998defec5b016a3799c0eb` и `2b4416ca18b91a4ce8e1c5d1099bbe9d08bfed47` |
| Кандидат | `40759d120535cae2cf5be955139a89db1cbdfc59` |
| Родитель и предок бандла | `908d8683115d649937ee6997076a9820c1950e3a` |
| Ветка бандла | `refs/heads/codex/panel-snapshot-ci-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-panel-snapshot-ci.bundle` |
| SHA-256 бандла | `2b444248050ceedabcc10d8827cd661d0770bea12614448728fa087c4bea9e0e` |
| SHA-256 candidate.tar | `004af22787b54cb561a0bf87dc40b72aae06c995e45840c6020d8054ab436723` |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ревизия архива и отчёт | `a25e235f6ffe66ff9d935928684194a5c3382c75` и `43812c80063433bc578274d2d8ac5ba72b51b222` |
| SHA-256 принятого архива обновления | `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| База R2, отчёт и ТЗ | `3b892a6d0e6e2cad7d7f4ddc02afac7bcb1f0a7f`, `3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7` и `9a7fa59a7af54e75a5b2d351be2127886831cb35` |
| SHA-256 итогового junit.xml R2 | `e8e6d9f7f3612185bebaa3afff04e1fc75f4fdc18fa2763aa55a00a7ad9c7481`, 5 648 случаев |

## A. Закрепление и сверка состава

На хосте в полном тестовом клоне задайте `TASK_SHA` коммита публикации карточки, абсолютные `XGW_NOBLE_IMAGE`, `XGW_QT_CACHE` и `XGW_R2_JUNIT` для сохранённого итогового junit.xml из R2. Файл R1 и исторический набор из 5 539 случаев как замена не подходят. При отсутствии именно JUnit R2 оставьте переменную незаданной и выполните независимые фазы, отметив сравнение как BLOCKED. При ошибке контрольной суммы или изоляции остановите зависимые шаги. Не менять кеш, базовый образ и сохранённые результаты.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=40759d120535cae2cf5be955139a89db1cbdfc59
parent=908d8683115d649937ee6997076a9820c1950e3a
accepted=a25e235f6ffe66ff9d935928684194a5c3382c75
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=ad16064f0894fd4b1e998defec5b016a3799c0eb
ref=refs/heads/codex/panel-snapshot-ci-20261221
card=docs/handoff/P2-PANEL-SNAPSHOT-CI-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-panel-snapshot-ci.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-snapshot-ci.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor 2b4416ca18b91a4ce8e1c5d1099bbe9d08bfed47 "$report"
git merge-base --is-ancestor "$report" 18cb16e1ace2b591a5208d17532545bac83c9c26
git merge-base --is-ancestor 18cb16e1ace2b591a5208d17532545bac83c9c26 "$task"
git merge-base --is-ancestor 43812c80063433bc578274d2d8ac5ba72b51b222 "$report"
git merge-base --is-ancestor 9a7fa59a7af54e75a5b2d351be2127886831cb35 3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7
git merge-base --is-ancestor 3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7 "$task"
git merge-base --is-ancestor 3b892a6d0e6e2cad7d7f4ddc02afac7bcb1f0a7f "$accepted"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T1100Z_p1-panel-snapshot-rollback.md)" = "$report"
git show "$report:docs/reports/2026-12-21T1100Z_p1-panel-snapshot-rollback.md" | sha256sum | grep -Fx 'dfccab8bbfbef7c63ad37fd9b5d19494cd9a8c58d60d95cad3b39c78ce901e1a  -'
git show 2b4416ca18b91a4ce8e1c5d1099bbe9d08bfed47:docs/handoff/artifacts/xgw-p1-panel-snapshot-rollback.bundle | sha256sum | grep -Fx '660c5884bfda8a80916082493d9816290a92f780fde36dddf24c7b9c07db5d79  -'
git show 3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7:docs/reports/2026-12-21T0650Z_p2-combined-ci-evidence-r2.md | sha256sum | grep -Fx '0d518364dc3fddb70db2576ca8c86a702c91d30cc06ddb101f1058e4257eaec3  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 2b444248050ceedabcc10d8827cd661d0770bea12614448728fa087c4bea9e0e "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/release_ci_summary.py tests/test_release_ci_summary.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 004af22787b54cb561a0bf87dc40b72aae06c995e45840c6020d8054ab436723 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
    | tee "$pin/target-heads.txt"
tar -xOf "$pin/input/candidate.tar" docs/helpers/release_integration_preflight.py >"$pin/tree.py"
tree_rc=0
/usr/bin/python3 -I -B "$pin/tree.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$accepted" --candidate "$code" --target "$target" \
    >"$pin/TREE.json" || tree_rc=$?
printf 'PIN=PASS TREE_RC=%s\n' "$tree_rc"
tar -xOf "$pin/input/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
[[ "${XGW_QT_CACHE:?}" = /* ]]
printf '%s  %s\n' \
    5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb unit-qt-base.qcow2 \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 unit-qt-base.json \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt \
    >"$pin/cache.sha256"
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
install -m 0400 -- "$XGW_QT_CACHE/unit-qt-environment.txt" "$pin/input/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
if [[ -n "${XGW_R2_JUNIT:-}" ]]; then
    [[ "$XGW_R2_JUNIT" = /* && -f "$XGW_R2_JUNIT" ]]
    install -m 0400 -- "$XGW_R2_JUNIT" "$pin/input/r2.xml"
    printf '%s  %s\n' e8e6d9f7f3612185bebaa3afff04e1fc75f4fdc18fa2763aa55a00a7ad9c7481 r2.xml >>"$pin/input/sources.sha256"
else
    printf 'BASELINE_R2=BLOCKED\n'
fi
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
mkdir "$pin/tools"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" \
    docs/helpers/noble_vm_shutdown.py docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py
(cd "$pin/tools" && env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=. \
    /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$XGW_QT_CACHE" --work "$pin/guest" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
    --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89)
test -f "$pin/guest/trial.qcow2"
~~~

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `a25e235f`, история 0/2 от принятого архива и 0/15 от `30bff0ad`. Зафиксируйте фактические головы обеих веток. При изменении отметьте `TARGET_HEADS=CHANGED` и продолжите независимые проверки на закреплённых SHA.

## B. Восемь целевых групп и полный Unit and Qt

Запустите `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с загрузки. Диск входов `$pin/input` подключите с `readonly=on` и смонтируйте `ro,noatime`. Задайте внутри VM `XGW_INPUT_DIR` на этом диске и `TEST_PY` из принятого окружения Python 3.12. Используйте один Bash для команд гостя. Не прерывайте активный прогон по интервалу опроса отчётов. Для извлечения команд из карточки сохраняйте блоки целиком, включая импорты и маркеры heredoc.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' 004af22787b54cb561a0bf87dc40b72aae06c995e45840c6020d8054ab436723 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
baseline="$XGW_INPUT_DIR/r2.xml"
if [[ -f "$baseline" ]]; then
    printf '%s  %s\n' e8e6d9f7f3612185bebaa3afff04e1fc75f4fdc18fa2763aa55a00a7ad9c7481 "$baseline" | sha256sum --strict -c -
fi
work=$(mktemp -d /var/tmp/xgw-ci.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
printf '%s  %s\n' d02fbe652c9eb71d0c8473500190476f096a399b6c0d3372dde854c8fd7dda83 docs/helpers/release_ci_summary.py \
    b6bfedc4f242d81b3c196a6790328f99aa8e0269c3c2fcca777e0b3af52ff607 tests/test_release_ci_summary.py | sha256sum --strict -c -
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"

run_focus_group() {
    local label=$1 rc=0
    shift
    env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        XGW_ROOT="$work/root-$label" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 20m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q --tb=short --junitxml="$work/$label.xml" "$@" >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
poll=tests/test_daemon.py::test_stop_during_a_subscription_poll_ends_it_at_once
run_focus_group TARGET tests/test_release_ci_summary.py
run_focus_group PROFILE tests/test_panel_state_profile.py
run_focus_group ARCHIVE tests/test_release_archive_panel.py
run_focus_group ROLLBACK tests/test_release_panel_snapshot.py
PYTHONPATH=.:src:tests "$TEST_PY" -B -P - >"$work/panel-cases" <<'PY'
from docs.helpers.release_archive_panel import CASES

for module, names in CASES.items():
    for name in names:
        print(f"tests/{module}.py::{name}")
PY
mapfile -t panel_cases <"$work/panel-cases"
[[ "${#panel_cases[@]}" = 18 ]]
run_focus_group PANEL "${panel_cases[@]}"
run_focus_group POLL -s "$poll"
run_focus_group GUI tests/test_gui_qt.py::test_zapret2_primary_keeps_vpn_and_separates_gateway_actions \
    tests/test_gui_qt.py::test_zapret2_youtube_presets_only_edit_the_draft
run_focus_group DASHBOARD tests/test_vpn_ui_dashboard.py::test_pool_sidebar_defaults_to_fresh_replies \
    tests/test_vpn_ui_dashboard.py::test_preview_renders_zapret2_on_open_and_refresh

ci_rc=0
XGW_CI_QT_TIMEOUT=30m timeout -k 30s 300m bash tests/run_unit_ci.sh "$TEST_PY" "$work/unit-qt" \
    >"$work/UNIT-QT.log" 2>&1 || ci_rc=$?
printf 'UNIT_QT RC=%s\n' "$ci_rc" | tee -a "$work/rc.log"

groups=(TARGET PROFILE ARCHIVE ROLLBACK PANEL POLL GUI DASHBOARD)
all_focus=()
partial_focus=()
for label in "${groups[@]}"; do
    all_focus+=(--require-passed "$work/$label.xml")
    if [[ "$label" != ROLLBACK ]]; then
        partial_focus+=(--require-passed "$work/$label.xml")
    fi
done
summarize_ci() {
    local label=$1 rc=0
    shift
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" PYTHONPATH=.:src:tests \
        "$TEST_PY" -B -P -m docs.helpers.release_ci_summary "$work/unit-qt" "$@" \
        >"$work/$label.json" 2>"$work/$label.err" || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
if [[ -f "$baseline" ]]; then
    summarize_ci LEGACY --baseline "$baseline"
    summarize_ci FOCUSED --baseline "$baseline" "${all_focus[@]}"
    summarize_ci UNIT_SUMMARY --baseline "$baseline" "${all_focus[@]}" --require-added-in-focus 98
    summarize_ci OMITTED --baseline "$baseline" "${partial_focus[@]}" --require-added-in-focus 98
    summarize_ci COUNT --baseline "$baseline" "${all_focus[@]}" --require-added-in-focus 97
else
    summarize_ci FOCUSED "${all_focus[@]}"
    printf 'BASELINE_R2=BLOCKED\n' | tee -a "$work/rc.log"
fi
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

| Фаза | Критерий |
| --- | --- |
| TARGET | 31/31 для помощника сводки, включая 14 новых проверок. |
| PROFILE, ARCHIVE, ROLLBACK | 40/40, 18/18 и 23/23. Проверяются помощники. Повторять системную установку не требуется. |
| PANEL | 18/18 из исходников, по точному списку `CASES` (12 панели и 6 диагностики). Включены оба журнала SQLite с писателем. |
| POLL, GUI, DASHBOARD | 2/2, 2/2, 3/3 в отдельных процессах. Оба варианта остановки опроса подписок, кнопки YouTube с VPN в Qt, список ответивших серверов и обе темы. |
| UNIT_QT | Все семь групп RC=0, полный JUnit и coverage.xml. Ожидается 5 746 случаев, при сохранении 96 штатных пропусков — 5 650 успешных. В unit это 5 430 успешных, в шести группах Qt суммарно 220. Разберите каждое отличие. |
| LEGACY | RC=0, `ok=true`, нет поля `focus`. Девять обязательных регрессий прошли, `baseline_cases=5648`, пустые `missing_tests` и `new_skips`. |
| FOCUSED | RC=0, `focus.ok=true`, 8 отчётов и 137 случаев без пропусков, нет поля `focus.added`. Все целевые сценарии прошли в обеих выборках. |
| UNIT_SUMMARY | RC=0, `ok=true`. Совпадает с FOCUSED после исключения только `focus.added`. В `focus.added` поля expected и actual равны 98, `not_in_focus=[]`. |
| OMITTED | RC=2 при исключении только целевого ROLLBACK из аргументов. В полном отчёте 98 новых, в `not_in_focus` ровно 23 новых случая `test_release_panel_snapshot`. |
| COUNT | RC=2 при неизменных файлах. Ожидалось 97, обнаружено 98, `not_in_focus=[]`. |

## C. Сверка отчётов в том же госте

При наличии базы и полного набора сохраните результат сверки. Команда не запускает тесты заново. При отсутствии JUnit R2 сохраните результаты независимых проверок для последующего сравнения. Ни одну контрольную ошибку нельзя засчитать по отсутствующему файлу, неверным входам или общему коду 2 без проверяемой причины.

~~~bash
set -euo pipefail
if [[ -f "$baseline" ]]; then
    audit_rc=0
    "$TEST_PY" -I -B - "$work" >"$work/audit.log" 2>&1 <<'PY' || audit_rc=$?
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
counts = {"TARGET": 31, "PROFILE": 40, "ARCHIVE": 18, "ROLLBACK": 23, "PANEL": 18,
          "POLL": 2, "GUI": 2, "DASHBOARD": 3}
rc = (root / "rc.log").read_text().splitlines()
for name in (*counts, "UNIT_QT", "LEGACY", "FOCUSED", "UNIT_SUMMARY", "OMITTED", "COUNT"):
    expected = 2 if name in ("OMITTED", "COUNT") else 0
    assert [s for s in rc if s.startswith(name + " ")] == [f"{name} RC={expected}"], name
for name, count in counts.items():
    cases = ET.parse(root / f"{name}.xml").findall(".//testcase")
    assert len(cases) == count, name
    assert not any(c.find(tag) is not None for c in cases
                   for tag in ("failure", "error", "skipped")), name

def load(name):
    return json.loads((root / (name + ".json")).read_text())

legacy, focused, strict, omitted, count = map(
    load, ("LEGACY", "FOCUSED", "UNIT_SUMMARY", "OMITTED", "COUNT")
)
assert legacy["ok"] and "focus" not in legacy
assert legacy == {k: v for k, v in focused.items() if k != "focus"}
assert focused["focus"] == {"ok": True, "reports": 8, "cases": 137, "missing_tests": [],
                            "focus_not_passed": [], "combined_not_passed": []}
assert strict["ok"] and strict["focus"].pop("added") == {
    "expected": 98, "actual": 98, "not_in_focus": []}
assert strict == focused
assert sum(legacy["total"].values()) == 5746
assert legacy["total"]["skipped"] == 96
base = legacy["baseline"]
assert base["baseline_cases"] == 5648 and not base["missing_tests"] and not base["new_skips"]
def module(node):
    return node.split("::", 1)[0].rsplit(".", 1)[-1]
assert Counter(map(module, base["added_tests"])) == {
    "test_panel": 3, "test_panel_state_profile": 40, "test_release_archive_panel": 18,
    "test_release_panel_snapshot": 23, "test_release_ci_summary": 14,
}
missing = sorted(node for node in base["added_tests"] if module(node) == "test_release_panel_snapshot")
for row, expected, uncovered in ((omitted, 98, missing), (count, 97, [])):
    assert row["ok"] is False and row["focus"]["ok"] is False
    assert row["focus"]["added"] == {"expected": expected, "actual": 98, "not_in_focus": uncovered}
    assert row["baseline"] == base
    for field in ("missing_tests", "focus_not_passed", "combined_not_passed"):
        assert not row["focus"][field]
print("AUDIT=PASS BASELINE=5648 ADDED=98 FOCUS=137 OMITTED=23")
PY
    printf 'AUDIT RC=%s\n' "$audit_rc"
fi
~~~

При реальном отказе сохраните первый результат, модуль, имя с параметрами и обезличенную строку ошибки. Не меняйте пороги, приоритеты, состав набора и исходные XML. Укажите результаты всех независимых фаз при любом исходе. Для новых параметров требуется совпадение полного имени, включая значения в скобках. Восстановившийся прежний пропуск разберите отдельно при несовпадении ожидаемого количества.

## D. Завершение и один отчёт

Сохраните JUnit, JSON, coverage.xml, логи и коды отдельно. Проверьте отсутствие остатков процессов, временных файлов и установки XGW в госте. Сохраните сведения об очистке и совпадении boot_id без самого значения. Выключите гостя при любом исходе. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum -- "$XGW_SERIAL_LOG" >"$pin/serial.sha256"
image_rc=0
qemu-img check -f qcow2 "$pin/guest/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
sha256sum --strict -c "$pin/serial.sha256"
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
[[ "$QEMU_RC" = 0 && "$image_rc" = 0 && "$shutdown_rc" = 0 ]]
~~~

В `docs/thinkcentre-updates` опубликуйте один `docs/reports/<UTC>_p2-panel-snapshot-ci.md`. Укажите полные SHA ТЗ, кандидата, родителя, отчёта репетиции и отчёта R2, SHA-256 бандла, tar, образа, кеша, базового и итогового JUnit, восьми целевых JUnit, coverage и последовательного журнала. Укажите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, BASELINE_R2, все фазы таблицы, AUDIT, CLEANUP и SHUTDOWN. Для семи групп отдельно приведите коды, длительности, успешные, пропуски, ошибки и отказы. Укажите покрытие строк и ветвей. Отразите фактические HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY, ожидается SKIPPED. Проверки с нарушением границ не закрывают задание. Сырые журналы, XML, конфигурации и локальные пути оставьте локально, сохраните итоговый JUnit для следующей приёмки. Удалите только временные материалы этого задания. Ход работ и новое ТЗ обновит разработчик.
