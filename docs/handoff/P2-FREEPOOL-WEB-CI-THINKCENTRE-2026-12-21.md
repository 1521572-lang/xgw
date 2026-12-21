# ThinkCentre · P2 · Сверка архивов отката и обновления, регрессия FreePool

Flash, [репетиция установки и отката](https://github.com/1521572-lang/xgw/blob/bbf9a2a1bc8853f49a8b31d9950990e2e23d7442/docs/reports/p1-freepool-web-rollback-2026-12-21-fd0bcdb4.md) принята. Два сохранённых архива имеют одинаковое имя. В помощнике `release_archive_window_readiness` можно независимо указать файл и SHA-256 для каждого. Проверьте прежний режим с каталогом, новый режим с двумя архивами и защиту от перестановки входов. Выполните независимую проверку Unit and Qt относительно [предыдущего полного JUnit](https://github.com/1521572-lang/xgw/blob/05e6c9f9aab524c1e40064f71d599e10e313d774/docs/reports/2026-12-21T1340Z_p2-panel-snapshot-ci.md). Код поставки не менялся.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-freepool-web-ci-2026-12-21-16c0e437` |
| Отчёт репетиции и ТЗ | `bbf9a2a1bc8853f49a8b31d9950990e2e23d7442` и `5a16402b6bf36d9f3afb5be68c2f2b85a6396f01` |
| Кандидат | `16c0e437e02f275a1e04410e9df90b36e2a19cf6` |
| Родитель и предок бандла | `fd0bcdb4c342b5a33bdc51d48b91e52d881379d3` |
| Ветка бандла | `refs/heads/codex/freepool-web-ci-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-freepool-web-ci.bundle` |
| SHA-256 бандла | `04cb4d1701346d78fa6a2d3f8bc519a2abfc0ab79ebb68d517f99510c24451d7` |
| SHA-256 candidate.tar | `e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425` |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Кандидат архива, отчёты | `bcb802ca4678ee87d10c05cf91ba3ee2e4a75764`, `3438f4649edaf3035e18496dcf444c1d7766ef58` и `288ad6c45132f4a7d05ef78f16b9bdc2f8d165fc` |
| SHA-256 обновления, 2 213 829 байт | `8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389` |
| SHA-256 отката, 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Кандидат базы JUnit, отчёт и ТЗ | `40759d120535cae2cf5be955139a89db1cbdfc59`, `05e6c9f9aab524c1e40064f71d599e10e313d774` и `42a6495b8f2ee69342b7c2a686dd642689990b5d` |
| SHA-256 итогового junit.xml | `a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8`, 5 746 случаев |

## A. Закрепление и сверка состава

Ручное задание до регистрации рецептуры и подписанной карточки на ThinkCentre. В полном тестовом клоне задайте `TASK_SHA` коммита публикации ТЗ и бандла из NEXT_STEP, абсолютные `XGW_NOBLE_IMAGE`, `XGW_QT_CACHE`, `XGW_BASELINE_ARCHIVE` (v0.2.0), `XGW_UPGRADE_ARCHIVE` (веб-фильтр) и `XGW_PANEL_JUNIT` для сохранённого итогового junit.xml из `05e6c9f9`. Не подставляйте промежуточный архив `7925cdf1…`. При отсутствии JUnit или пары архивов оставьте соответствующие переменные незаданными. Выполните независимые фазы, отметив недоступные как BLOCKED. При ошибке контрольной суммы или изоляции остановите зависимые шаги. Не меняйте кеш, базовый образ и сохранённые результаты.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=16c0e437e02f275a1e04410e9df90b36e2a19cf6
parent=fd0bcdb4c342b5a33bdc51d48b91e52d881379d3
accepted=bcb802ca4678ee87d10c05cf91ba3ee2e4a75764
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=bbf9a2a1bc8853f49a8b31d9950990e2e23d7442
ref=refs/heads/codex/freepool-web-ci-20261221
card=docs/handoff/P2-FREEPOOL-WEB-CI-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-freepool-web-ci.bundle
pin=$(mktemp -d /var/tmp/xgw-freepool-web-ci.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$report^")" = 7c790246f8055d9805ea4ba0b45133a9ce711187
test "$(git rev-parse "$report^^")" = 5a16402b6bf36d9f3afb5be68c2f2b85a6396f01
test "$(git rev-parse "$parent^")" = "$accepted"
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor 42a6495b8f2ee69342b7c2a686dd642689990b5d 05e6c9f9aab524c1e40064f71d599e10e313d774
git merge-base --is-ancestor 05e6c9f9aab524c1e40064f71d599e10e313d774 "$report"
git merge-base --is-ancestor 40759d120535cae2cf5be955139a89db1cbdfc59 "$accepted"
pair=docs/reports/p1-freepool-web-rollback-2026-12-21-fd0bcdb4
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '9770a2cf59517a6d181b0da76ca43a6af64e35b83ca650a8cab58592880f9de5  -'
git show "$report:$pair.json" | sha256sum | grep -Fx 'd6c5d247534a8ef6471e3dabb82e038de6e0667ffb7225ef4e27df262432def0  -'
git show 5a16402b6bf36d9f3afb5be68c2f2b85a6396f01:docs/handoff/artifacts/xgw-p1-freepool-web-rollback.bundle | sha256sum | grep -Fx '1e84cb9d39be9868a9955a86d4ee1eceb7dc6f2f9355dc2a728535d01bc083a6  -'
git show 05e6c9f9aab524c1e40064f71d599e10e313d774:docs/reports/2026-12-21T1340Z_p2-panel-snapshot-ci.md | sha256sum | grep -Fx '5f8cde9dbdca44f2d18a127aa9e4b548216dbfa144f8a39d79017c9eceb5cb62  -'
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '689221358e2fa1791ce79484d6686b869768dc42049a54cda716453504c0cd0c  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 04cb4d1701346d78fa6a2d3f8bc519a2abfc0ab79ebb68d517f99510c24451d7 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/release_archive_window_readiness.py tests/test_release_window_archives.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425 candidate.tar >"$pin/input/sources.sha256"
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
if [[ -n "${XGW_BASELINE_ARCHIVE:-}" && -n "${XGW_UPGRADE_ARCHIVE:-}" ]]; then
    [[ "$XGW_BASELINE_ARCHIVE" = /* && "$XGW_UPGRADE_ARCHIVE" = /* ]]
    install -m 0400 -- "$XGW_BASELINE_ARCHIVE" "$pin/input/baseline.tar.gz"
    install -m 0400 -- "$XGW_UPGRADE_ARCHIVE" "$pin/input/upgrade.tar.gz"
    printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 baseline.tar.gz \
        8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389 upgrade.tar.gz >>"$pin/input/sources.sha256"
else
    printf 'PAIR=BLOCKED\n'
fi
if [[ -n "${XGW_PANEL_JUNIT:-}" ]]; then
    [[ "$XGW_PANEL_JUNIT" = /* && -f "$XGW_PANEL_JUNIT" ]]
    install -m 0400 -- "$XGW_PANEL_JUNIT" "$pin/input/panel.xml"
    printf '%s  %s\n' a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8 panel.xml >>"$pin/input/sources.sha256"
else
    printf 'BASELINE_JUNIT=BLOCKED\n'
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `bcb802ca`, история 0/2 от принятого архива и 0/22 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA.

## B. Два архива в одноразовой VM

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
printf '%s  %s\n' e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
baseline="$XGW_INPUT_DIR/panel.xml"
if [[ -f "$baseline" ]]; then
    printf '%s  %s\n' a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8 "$baseline" | sha256sum --strict -c -
fi
work=$(mktemp -d /var/tmp/xgw-ci.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
ce2f90e801b08fbd61cfbdb51b76ae736d0f88c7ef4c7b9ec6f0b1983eb5f9e6  docs/helpers/release_archive_window_readiness.py
ae888fc7ae2d4140e69326e299ed3f801921e6fce5ce9e6127ed7e03781035f2  tests/test_release_window_archives.py
FILES
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"

pair_rc=0
if [[ -f "$XGW_INPUT_DIR/baseline.tar.gz" && -f "$XGW_INPUT_DIR/upgrade.tar.gz" ]]; then
    env -i HOME="$work/home" TMPDIR="$work/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=.:src:tests XGW_ROOT="$work/pair-root" \
        timeout -k 5s 5m "$TEST_PY" -B -P - "$work" "$XGW_INPUT_DIR" \
        >"$work/PAIR.log" 2>&1 <<'PY' || pair_rc=$?
import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

from docs.helpers import install_code_readiness as files
from xgw.install import UNIT_FILES

work, inputs = map(Path, sys.argv[1:])
old, new = inputs / "baseline.tar.gz", inputs / "upgrade.tar.gz"
before, after = "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236", "8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389"
for archive, expected, size in ((old, before, 2210773), (new, after, 2213829)):
    assert archive.stat().st_size == size and files.digest(archive) == expected
root = work / "pair-root"
root.mkdir()
with tarfile.open(old, "r:gz") as payload:
    payload.extractall(work / "old", filter="data")
previous = work / "old/xgw"
for source, dest in files.LAYOUT:
    shutil.copytree(previous / source, root / dest)
shutil.copyfile(previous / "config.example.toml", root / files.EXAMPLE)
(root / files.SYSTEMD).mkdir(parents=True)
for name in UNIT_FILES:
    shutil.copyfile(previous / "packaging" / name, root / files.SYSTEMD / name)
assert len(UNIT_FILES) == 10

def fingerprint():
    return {p.relative_to(root): files.digest(p) for p in root.rglob("*") if p.is_file()}

def observe(label, baseline_args, candidate, rc=0):
    prior = fingerprint()
    args = [sys.executable, "-B", "-P", "-m", "docs.helpers.release_archive_window_readiness",
            "--root", str(root), "--archive", str(candidate), "--sha256", after, *baseline_args]
    proc = subprocess.run(args, capture_output=True, text=True, timeout=60)
    assert proc.returncode == rc and prior == fingerprint(), label
    assert not list((work / "tmp").glob("xgw-release-window-*")), label
    if rc:
        assert not proc.stdout and "archive SHA-256 differs" in proc.stderr, label
        print(label, "REJECTED RC=2")
        return
    row = json.loads(proc.stdout)
    assert "systemd" not in row and "window_check" not in row
    assert row["release_bundle"]["source"] == "VALID"
    assert row["registered_units"]["matched"] == 10
    print(label, row["installed"], row["blocked_by"])
    return row

pair = ["--baseline-archive", str(old), "--baseline-sha256", before]
pins = {"baseline_sha256": before, "upgrade_sha256": after}
current = observe("BASELINE", pair, new)
assert current.pop("archives") == pins
assert current == observe("LEGACY", ["--baseline", str(previous)], new)
assert current["blocked_by"] == ["XGW_SNAPSHOT_UNREADABLE"]
assert current["installed"] == {
    "state": "BASELINE", "code_only": False, "expected": 636, "changed": 14,
    "missing": 0, "extra": 0, "drift": 0, "matched_baseline": 636, "matched_candidate": 622,
}
observe("SWAPPED", ["--baseline-archive", str(new), "--baseline-sha256", before], old, 2)
observe("WRONG_UPGRADE", pair, old, 2)
css = root / files.PACKAGE / "ui/app.css"
with tarfile.open(new, "r:gz") as payload:
    data = payload.extractfile("xgw/src/xgw/ui/app.css").read()
assert hashlib.sha256(data).hexdigest() == "57af2e0da6f0a265dd145dc7cceaa50ae86906402944f76d83a921baa125a544"
css.write_bytes(data)
mixed = observe("MIXED", pair, new)
assert mixed["archives"] == pins
assert mixed["installed"] == {**current["installed"], "state": "MIXED",
                              "matched_baseline": 635, "matched_candidate": 623}
assert mixed["blocked_by"] == ["BASELINE_FILES_NOT_MATCHED", "XGW_SNAPSHOT_UNREADABLE"]
print("PAIR=PASS CHECKS=5 FILES=636 CHANGED=14 SYSTEMD=SKIPPED")
PY
    printf 'PAIR RC=%s\n' "$pair_rc" | tee -a "$work/rc.log"
else
    printf 'PAIR=BLOCKED\n' | tee -a "$work/rc.log"
fi
~~~

Проверяется только созданное в `$work` дерево. В нём нет снимка работающего демона. Для BASELINE и LEGACY ожидается `XGW_SNAPSHOT_UNREADABLE`, для MIXED также `BASELINE_FILES_NOT_MATCHED`. Код 0 при успешном чтении не означает допуск рабочего шлюза. Для двух отрицательных контролей требуется RC=2 по причине несовпадения SHA-256. Сохраните первый результат и продолжите независимые проверки.

## C. Десять целевых групп и полный Unit and Qt

~~~bash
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
run_focus_group TARGET tests/test_release_window_archives.py
run_focus_group WINDOW tests/test_release_archive_window_readiness.py
run_focus_group SYSTEMD tests/test_release_systemd_recheck.py
run_focus_group DELTA tests/test_release_archive_delta.py
run_focus_group WEB tests/test_release_archive_web.py
run_focus_group ROLLBACK tests/test_release_web_rollback.py
run_focus_group LOCK tests/test_zapret2_management_linux.py
run_focus_group POLL -s "$poll"
run_focus_group GUI tests/test_gui_qt.py::test_zapret2_primary_keeps_vpn_and_separates_gateway_actions \
    tests/test_gui_qt.py::test_zapret2_youtube_presets_only_edit_the_draft
run_focus_group DASHBOARD tests/test_vpn_ui_dashboard.py::test_pool_sidebar_defaults_to_fresh_replies \
    tests/test_vpn_ui_dashboard.py::test_preview_renders_zapret2_on_open_and_refresh

ci_rc=0
XGW_CI_QT_TIMEOUT=30m timeout -k 30s 300m bash tests/run_unit_ci.sh "$TEST_PY" "$work/unit-qt" \
    >"$work/UNIT-QT.log" 2>&1 || ci_rc=$?
printf 'UNIT_QT RC=%s\n' "$ci_rc" | tee -a "$work/rc.log"

groups=(TARGET WINDOW SYSTEMD DELTA WEB ROLLBACK LOCK POLL GUI DASHBOARD)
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
    summarize_ci UNIT_SUMMARY --baseline "$baseline" "${all_focus[@]}" --require-added-in-focus 52
    summarize_ci OMITTED --baseline "$baseline" "${partial_focus[@]}" --require-added-in-focus 52
    summarize_ci COUNT --baseline "$baseline" "${all_focus[@]}" --require-added-in-focus 51
else
    summarize_ci FOCUSED "${all_focus[@]}"
    printf 'BASELINE_JUNIT=BLOCKED\n' | tee -a "$work/rc.log"
fi
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

| Фаза | Критерий |
| --- | --- |
| TARGET | 12/12. Независимые суммы, одноимённые архивы, совместимость с каталогом, сохранение блокировки, очистка и отклонение неверных входов до обращения к состоянию. |
| WINDOW, SYSTEMD | 53/53 и 18/18. Старый интерфейс и повторная сверка регистрации на фикстурах. Без вызовов systemd хоста. |
| DELTA, WEB, ROLLBACK | 17/17, 12/12, 20/20. Контракты сравнения архивов, запуска браузеров и аудита отката. |
| LOCK | 1/1. Пара процессов, одна сохранённая ревизия. В общем прогоне отдельно проверьте, остались ли предупреждения о fork из этого теста. |
| POLL, GUI, DASHBOARD | 2/2, 2/2, 3/3 в отдельных процессах. Оба варианта остановки опроса подписок, кнопки YouTube с VPN в Qt, список ответивших серверов и обе темы. |
| UNIT_QT | Все семь групп RC=0, полный JUnit и coverage.xml. Ожидается 5 798 случаев. При 96 штатных пропусках это 5 702 успешных, из них 5 482 в unit и 220 в шести группах Qt. Разберите каждое отличие. Используйте неизменённый кеш Qt для сравнимости с базой. Пять проверок qcow2 в нём остаются штатными пропусками, отдельно они пройдены в `288ad6c4`. |
| LEGACY | RC=0, `ok=true`, нет поля `focus`. Девять обязательных регрессий прошли, `baseline_cases=5746`, пустые `missing_tests` и `new_skips`. |
| FOCUSED | RC=0, `focus.ok=true`, 10 отчётов и 140 случаев без пропусков, нет поля `focus.added`. Все целевые сценарии прошли в обеих выборках. |
| UNIT_SUMMARY | RC=0, `ok=true`. Совпадает с FOCUSED после исключения только `focus.added`. В `focus.added` поля expected и actual равны 52, `not_in_focus=[]`. |
| OMITTED | RC=2 при исключении только целевого ROLLBACK из аргументов. В полном отчёте 52 новых, в `not_in_focus` ровно 20 новых случаев `test_release_web_rollback`. |
| COUNT | RC=2 при неизменных файлах. Ожидался 51, обнаружено 52, `not_in_focus=[]`. |

## D. Сверка отчётов в том же госте

При наличии базы и полного набора сохраните результат сверки. Команда не запускает тесты заново. При отсутствии JUnit 40759d12 сохраните результаты независимых проверок для последующего сравнения. Ни одну контрольную ошибку нельзя засчитать по отсутствующему файлу, неверным входам или общему коду 2 без проверяемой причины.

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
counts = {"TARGET": 12, "WINDOW": 53, "SYSTEMD": 18, "DELTA": 17, "WEB": 12,
          "ROLLBACK": 20, "LOCK": 1, "POLL": 2, "GUI": 2, "DASHBOARD": 3}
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
assert focused["focus"] == {"ok": True, "reports": 10, "cases": 140, "missing_tests": [],
                            "focus_not_passed": [], "combined_not_passed": []}
assert strict["ok"] and strict["focus"].pop("added") == {
    "expected": 52, "actual": 52, "not_in_focus": []}
assert strict == focused
assert sum(legacy["total"].values()) == 5798
assert legacy["total"]["skipped"] == 96
base = legacy["baseline"]
assert base["baseline_cases"] == 5746 and not base["missing_tests"] and not base["new_skips"]
def module(node):
    return node.split("::", 1)[0].rsplit(".", 1)[-1]
assert Counter(map(module, base["added_tests"])) == {
    "test_release_archive_delta": 17, "test_release_archive_web": 3,
    "test_release_web_rollback": 20, "test_release_window_archives": 12,
}
missing = sorted(node for node in base["added_tests"] if module(node) == "test_release_web_rollback")
for row, expected, uncovered in ((omitted, 52, missing), (count, 51, [])):
    assert row["ok"] is False and row["focus"]["ok"] is False
    assert row["focus"]["added"] == {"expected": expected, "actual": 52, "not_in_focus": uncovered}
    assert row["baseline"] == base
    for field in ("missing_tests", "focus_not_passed", "combined_not_passed"):
        assert not row["focus"][field]
print("AUDIT=PASS BASELINE=5746 ADDED=52 FOCUS=140 OMITTED=20")
PY
    printf 'AUDIT RC=%s\n' "$audit_rc"
fi
~~~

При реальном отказе сохраните первый результат, модуль, имя с параметрами и обезличенную строку ошибки. Не меняйте пороги, приоритеты, состав набора и исходные XML. Укажите результаты всех независимых фаз при любом исходе. Для новых параметров требуется совпадение полного имени, включая значения в скобках. Восстановившийся прежний пропуск разберите отдельно при несовпадении ожидаемого количества.

## E. Завершение и один отчёт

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

Опубликуйте при любом исходе в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-freepool-web-ci-2026-12-21-16c0e437.json` и `docs/reports/p2-freepool-web-ci-2026-12-21-16c0e437.md` в одном коммите. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/bbf9a2a1bc8853f49a8b31d9950990e2e23d7442/docs/reports/p1-freepool-web-rollback-2026-12-21-fd0bcdb4.json) с `schema=1`. Укажите `job_id=p2-freepool-web-ci-2026-12-21-16c0e437`, `candidate`, `parent`, `task_sha` (полный SHA коммита публикации ТЗ и бандла), `bundle_sha256`, `baseline_sha256` (v0.2.0), `upgrade_sha256` (архив FreePool), `status`, `overall`, время UTC, модель, версию обвязки, `outcomes` и `phases` с фактическими RC и длительностями.

Укажите в Markdown полные SHA ТЗ, кандидата, родителя, отчёта репетиции и отчёта базы JUnit. Нужны SHA-256 бандла, tar, обоих архивов, образа, кеша, базового и итогового JUnit, десяти целевых JUnit, coverage и последовательного журнала. Перечислите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PAIR (все пять наблюдений и отсутствие записей помощника), BASELINE_JUNIT, все фазы таблицы, AUDIT, CLEANUP и SHUTDOWN. Для семи групп отдельно приведите коды, длительности, успешные, пропуски, ошибки и отказы. Укажите покрытие строк и ветвей. Отразите фактические HOST_SUDO, PRIORITY_CHANGE, HOST_READY, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, XML, конфигурации и локальные пути оставьте локально, сохраните итоговый JUnit для следующей приёмки. Удалите только временные материалы этого задания. Ход работ и новое ТЗ обновит разработчик.
