# ThinkCentre · P2 · Полная регрессия Unit и Qt для архива с выборочной маршрутизацией YouTube

Flash, по [отчёту `3d82b624`](https://github.com/1521572-lang/xgw/blob/3d82b624c58a83b994be010b698f3876e45f0f11/docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md) принята репетиция обновления и отката в VM. Сохраните обе сборки. Проверьте уже собранный архив и v0.2.0 на временном дереве. Сравните результаты Unit и Qt с [базой `b49bec2b`](https://github.com/1521572-lang/xgw/blob/b49bec2b31d535ef7eed50a63c262e0e3aefed30/docs/reports/p2-freepool-web-ci-2026-12-21-16c0e437.md). В кандидате изменились только помощник сверки JUnit и его тесты. Дополнительный режим `--require-added-list` проверяет полный список имён и параметров новых случаев в двух прогонах.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-youtube-ci-2026-12-21-28b7e78f` |
| Отчёт репетиции и ТЗ | `3d82b624c58a83b994be010b698f3876e45f0f11` и `09c0a77d6409939cb3fc130bd97104661bb4278b` |
| Кандидат | `28b7e78f0f19597d709069451b0e5ec9fd47562b` |
| Родитель и источник принятого архива | `2c511d828a6972327407b59480b124e3420a3794` |
| Ветка бандла | `refs/heads/codex/selective-youtube-ci-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-selective-youtube-ci.bundle` |
| SHA-256 бандла | `561f9005d5b1cf2dae11ee479b2fce0916d7fb78ec6247f7d0f6b763b49dbb57` |
| SHA-256 candidate.tar | `356ea53b1dd0b399a9b1968e59c7d0a0614c180c06fa15f847d68372caf1563f` |
| Список 46 новых случаев | `docs/handoff/artifacts/xgw-p2-selective-youtube-ci-added.txt` |
| SHA-256 списка | `24a2d4bc6d4fa14fdfbb40f4da6a05ee8ff5e5e01aab54597fa9eb6cc10dda9b` |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| SHA-256 обновления, 2 214 124 байта | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03` |
| SHA-256 отката, 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Кандидат базы JUnit, отчёт и ТЗ | `16c0e437e02f275a1e04410e9df90b36e2a19cf6`, `b49bec2b31d535ef7eed50a63c262e0e3aefed30` и `8ff4a20c982add0743b91988db7b7f408465bb63` |
| SHA-256 итогового junit.xml | `4cc3882117d1a18f69ebd4d7a868d1b4b961c657645860bb91310d4a9803ff5d`, 5 798 случаев |

## A. Закрепление и сверка состава

Ручное задание до регистрации рецептуры и подписанной карточки на ThinkCentre. В полном тестовом клоне задайте `TASK_SHA` коммита публикации ТЗ и бандла из NEXT_STEP, абсолютные `XGW_NOBLE_IMAGE`, `XGW_QT_CACHE`, `XGW_BASELINE_ARCHIVE` (v0.2.0), `XGW_UPGRADE_ARCHIVE` (выборочная маршрутизация R2) и `XGW_BASELINE_JUNIT` для сохранённого итогового junit.xml из `b49bec2b`. Не подставляйте промежуточный архив `8d80e276…`. При отсутствии JUnit или пары архивов оставьте соответствующие переменные незаданными. Выполните независимые фазы, отметив недоступные как BLOCKED. При ошибке контрольной суммы или изоляции остановите зависимые шаги. Не меняйте кеш, базовый образ и сохранённые результаты.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=28b7e78f0f19597d709069451b0e5ec9fd47562b
parent=2c511d828a6972327407b59480b124e3420a3794
accepted=$parent
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=3d82b624c58a83b994be010b698f3876e45f0f11
ref=refs/heads/codex/selective-youtube-ci-20261221
card=docs/handoff/P2-SELECTIVE-YOUTUBE-CI-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-selective-youtube-ci.bundle
manifest=docs/handoff/artifacts/xgw-p2-selective-youtube-ci-added.txt
pin=$(mktemp -d /var/tmp/xgw-selective-ci.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 16a08e45076d57c7209c4acfec74e692cfc764ce
test "$(git rev-parse "$report^^")" = 09c0a77d6409939cb3fc130bd97104661bb4278b
test "$(git rev-parse "$parent^")" = d48d219a000af5a0d30f029aadd88ded966073be
test "$(git rev-parse b49bec2b31d535ef7eed50a63c262e0e3aefed30^^)" = 8ff4a20c982add0743b91988db7b7f408465bb63
git merge-base --is-ancestor b49bec2b31d535ef7eed50a63c262e0e3aefed30 "$report"
git merge-base --is-ancestor 16c0e437e02f275a1e04410e9df90b36e2a19cf6 "$accepted"
pair=docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
git show 09c0a77d6409939cb3fc130bd97104661bb4278b:docs/handoff/P1-SELECTIVE-YOUTUBE-ARCHIVE-THINKCENTRE-2026-12-21.md | sha256sum | grep -Fx '1e58142978dd67244f36b9419402ace79ea9a09fe9a0e70eb6a0cd027dc30acb  -'
git show 09c0a77d6409939cb3fc130bd97104661bb4278b:docs/handoff/artifacts/xgw-p1-selective-youtube-archive.bundle | sha256sum | grep -Fx '0719d12d71d0f874eba576728e696aca27cca3ff9eeab25feb55e38234d71264  -'
git show b49bec2b31d535ef7eed50a63c262e0e3aefed30:docs/reports/p2-freepool-web-ci-2026-12-21-16c0e437.md | sha256sum | grep -Fx 'd198b3117b88c55ab486b75f1ed9de06b799080b29b6cdafa1fff806b014feda  -'
git show b49bec2b31d535ef7eed50a63c262e0e3aefed30:docs/reports/p2-freepool-web-ci-2026-12-21-16c0e437.json | sha256sum | grep -Fx 'e62ec8a8ba62f297e3506c93574614588c1ec434b11bcb9c8e8d647b31e3180f  -'
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'f7f06691f5b21967ccbe2796714e13fd9d8b94cd5d495e9a68ca16d090a0f447  -'
for path in "$card" "$bundle" "$manifest"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 561f9005d5b1cf2dae11ee479b2fce0916d7fb78ec6247f7d0f6b763b49dbb57 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/release_ci_summary.py tests/test_release_ci_summary.py | diff - "$pin/changed"
git show "$task:$manifest" >"$pin/input/added.txt"
test "$(wc -l <"$pin/input/added.txt")" -eq 46
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 356ea53b1dd0b399a9b1968e59c7d0a0614c180c06fa15f847d68372caf1563f candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' 24a2d4bc6d4fa14fdfbb40f4da6a05ee8ff5e5e01aab54597fa9eb6cc10dda9b added.txt >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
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
        efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03 upgrade.tar.gz >>"$pin/input/sources.sha256"
else
    printf 'PAIR=BLOCKED\n'
fi
if [[ -n "${XGW_BASELINE_JUNIT:-}" ]]; then
    [[ "$XGW_BASELINE_JUNIT" = /* && -f "$XGW_BASELINE_JUNIT" ]]
    install -m 0400 -- "$XGW_BASELINE_JUNIT" "$pin/input/baseline.xml"
    printf '%s  %s\n' 4cc3882117d1a18f69ebd4d7a868d1b4b961c657645860bb91310d4a9803ff5d baseline.xml >>"$pin/input/sources.sha256"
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/1 от принятого архива и 0/26 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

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
printf '%s  %s\n' 356ea53b1dd0b399a9b1968e59c7d0a0614c180c06fa15f847d68372caf1563f "$XGW_INPUT_DIR/candidate.tar" \
    24a2d4bc6d4fa14fdfbb40f4da6a05ee8ff5e5e01aab54597fa9eb6cc10dda9b "$XGW_INPUT_DIR/added.txt" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
baseline="$XGW_INPUT_DIR/baseline.xml"
if [[ -f "$baseline" ]]; then
    printf '%s  %s\n' 4cc3882117d1a18f69ebd4d7a868d1b4b961c657645860bb91310d4a9803ff5d "$baseline" | sha256sum --strict -c -
fi
work=$(mktemp -d /var/tmp/xgw-ci.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
c5eb801baa27deca1dc1399afdb4b329f0949d3192f04c8777c843cddda638a1  docs/helpers/release_ci_summary.py
46ede5cc9bd1ac31e17691c3a1f894d165dfa041f6e1390cd85a94f8cb6fb067  tests/test_release_ci_summary.py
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
before, after = "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236", "efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03"
for archive, expected, size in ((old, before, 2210773), (new, after, 2214124)):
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
    "state": "BASELINE", "code_only": False, "expected": 636, "changed": 16,
    "missing": 0, "extra": 0, "drift": 0, "matched_baseline": 636, "matched_candidate": 620,
}
observe("SWAPPED", ["--baseline-archive", str(new), "--baseline-sha256", before], old, 2)
observe("WRONG_UPGRADE", pair, old, 2)
with tarfile.open(new, "r:gz") as payload:
    payload.extractall(work / "new", filter="data")
upgrade = work / "new/xgw"
route_files = {files.PACKAGE / "generator/builder.py", files.PACKAGE / "zapret2.py"}
paths = {}
for src, dst in files.LAYOUT:
    for source in files.files(upgrade / src):
        path = dst / source.relative_to(upgrade / src)
        if files.digest(source) != files.digest(root / path):
            paths[path] = source
assert len(paths) == 16 and route_files <= paths.keys()

def verify_tree(label, state, old_count, new_count):
    seen = observe(label, pair, new)
    assert seen["archives"] == pins
    assert seen["installed"] == {**current["installed"], "state": state,
                                  "matched_baseline": old_count, "matched_candidate": new_count}
    assert seen["blocked_by"] == ["BASELINE_FILES_NOT_MATCHED", "XGW_SNAPSHOT_UNREADABLE"]

builder = files.PACKAGE / "generator/builder.py"
shutil.copyfile(paths[builder], root / builder)
verify_tree("ONLY_BUILDER", "MIXED", 635, 621)
shutil.copyfile(previous / "src/xgw/generator/builder.py", root / builder)
for path in paths.keys() - route_files:
    shutil.copyfile(paths[path], root / path)
verify_tree("WITHOUT_ROUTES", "MIXED", 622, 634)
for path in route_files:
    shutil.copyfile(paths[path], root / path)
verify_tree("ALREADY_UPGRADED", "CANDIDATE", 620, 636)
print("PAIR=PASS CHECKS=7 FILES=636 CHANGED=16 SYSTEMD=SKIPPED")
PY
    printf 'PAIR RC=%s\n' "$pair_rc" | tee -a "$work/rc.log"
else
    printf 'PAIR=BLOCKED\n' | tee -a "$work/rc.log"
fi
~~~

Проверяется только созданное в `$work` дерево. В нём нет снимка работающего демона. Для BASELINE и LEGACY ожидается `XGW_SNAPSHOT_UNREADABLE`, для трёх изменённых деревьев также `BASELINE_FILES_NOT_MATCHED`. Дерево без двух правок маршрутизации имитирует прошлую версию с фильтром FreePool. Для двух отрицательных контролей требуется RC=2 по причине несовпадения SHA-256. Сохраните первый результат и продолжите независимые проверки. Успешная сверка не подтверждает готовность хоста.

## C. Одиннадцать целевых групп и полный Unit and Qt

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
run_focus_group SUMMARY tests/test_release_ci_summary.py
run_focus_group ROUTES tests/test_zapret2.py tests/test_zapret2_management.py tests/test_zapret2_panel.py
run_focus_group CARRIER tests/test_freepool_traffic.py::test_whole_house_requires_the_unrestricted_carrier \
    tests/test_freepool_traffic.py::test_the_working_config_follows_the_mode
run_focus_group PROBE tests/test_release_selective_probe.py
run_focus_group ROLLBACK tests/test_release_web_rollback.py
run_focus_group TARGET tests/test_release_window_archives.py
run_focus_group WINDOW tests/test_release_archive_window_readiness.py
run_focus_group SYSTEMD tests/test_release_systemd_recheck.py
run_focus_group POLL -s "$poll"
run_focus_group GUI tests/test_gui_qt.py::test_zapret2_primary_keeps_vpn_and_separates_gateway_actions \
    tests/test_gui_qt.py::test_zapret2_youtube_presets_only_edit_the_draft
run_focus_group DASHBOARD tests/test_vpn_ui_dashboard.py::test_pool_sidebar_defaults_to_fresh_replies \
    tests/test_vpn_ui_dashboard.py::test_preview_renders_zapret2_on_open_and_refresh

ci_rc=0
XGW_CI_QT_TIMEOUT=30m timeout -k 30s 300m bash tests/run_unit_ci.sh "$TEST_PY" "$work/unit-qt" \
    >"$work/UNIT-QT.log" 2>&1 || ci_rc=$?
printf 'UNIT_QT RC=%s\n' "$ci_rc" | tee -a "$work/rc.log"

groups=(SUMMARY ROUTES CARRIER PROBE ROLLBACK TARGET WINDOW SYSTEMD POLL GUI DASHBOARD)
all_focus=()
partial_focus=()
for label in "${groups[@]}"; do
    all_focus+=(--require-passed "$work/$label.xml")
    if [[ "$label" != PROBE ]]; then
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
    added="$XGW_INPUT_DIR/added.txt"
    sed 's/preserves_scoped_tcp_rules\[scope1\]/preserves_scoped_tcp_rules[scope9]/' \
        "$added" >"$work/switched.txt"
    test "$(wc -l <"$work/switched.txt")" -eq 46
    grep -Fxq 'tests.test_zapret2::test_selective_priority_preserves_scoped_tcp_rules[scope9]' "$work/switched.txt"
    summarize_ci NUMBER --baseline "$baseline" "${all_focus[@]}" --require-added-in-focus 46
    summarize_ci UNIT_SUMMARY --baseline "$baseline" "${all_focus[@]}" --require-added-list "$added"
    summarize_ci OMITTED --baseline "$baseline" "${partial_focus[@]}" --require-added-list "$added"
    summarize_ci COUNT --baseline "$baseline" "${all_focus[@]}" --require-added-list "$added" \
        --require-added-in-focus 45
    summarize_ci SWITCHED --baseline "$baseline" "${all_focus[@]}" --require-added-list "$work/switched.txt"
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
| SUMMARY | 43/43, включая 12 новых проверок списка, параметров и совместимости. |
| ROUTES, CARRIER | 217/217 и 10/10. Выборочная маршрутизация, правила подписок, режим всего дома и диагностика. |
| PROBE, ROLLBACK | 10/10 и 20/20. Проверка поведения и свидетельств восстановления только на фикстурах. |
| TARGET | 12/12. Независимые суммы, одноимённые архивы, совместимость с каталогом, сохранение блокировки, очистка и отклонение неверных входов до обращения к состоянию. |
| WINDOW, SYSTEMD | 53/53 и 18/18. Старый интерфейс и повторная сверка регистрации на фикстурах. Без вызовов systemd хоста. |
| POLL, GUI, DASHBOARD | 2/2, 2/2, 3/3 в отдельных процессах. Оба варианта остановки опроса подписок, кнопки YouTube с VPN в Qt, список ответивших серверов и обе темы. |
| UNIT_QT | Все семь групп RC=0, полный JUnit и coverage.xml. Ожидается 5 844 случая, включая 5 748 успешных (5 528 unit и 220 Qt) и 96 штатных пропусков. Разберите каждое отличие. Используйте неизменённый кеш Qt. |
| LEGACY | RC=0, без поля focus, девять обязательных регрессий прошли, baseline_cases=5798. Нет пропавших тестов и новых пропусков. |
| FOCUSED | RC=0. В 11 целевых отчётах 390 уникальных случаев, успешных в обеих выборках. |
| NUMBER | RC=0. Прежняя сверка по количеству и присутствию каждого из 46 новых случаев в целевых группах. |
| UNIT_SUMMARY | RC=0, `ok=true`, в `focus.added` значения expected и actual равны 46, списки not_in_focus, missing и unexpected пусты. |
| OMITTED | RC=2. При исключении из аргументов только PROBE ровно 10 новых тестов вне целевой выборки. |
| COUNT | RC=2. Закреплён список из 46 имён, указано неверное количество 45. |
| SWITCHED | RC=2. В копии списка заменён один `scope1` на `scope9` при тех же 46 строках. Ожидаются ровно один missing и один unexpected. |

## D. Сверка результатов в том же госте

Сохраните первый результат каждой фазы. Отрицательные контроли используют исходные XML без повторных прогонов. При ошибке сверки списка сохраните различия. Подгонять список под фактическую выдачу pytest нельзя. Если отсутствует базовый JUnit, укажите BLOCKED и сохраните независимые результаты.

~~~bash
set -euo pipefail
if [[ -f "$baseline" ]]; then
    audit_rc=0
    "$TEST_PY" -I -B - "$work" "$XGW_INPUT_DIR/added.txt" >"$work/audit.log" 2>&1 <<'PY' || audit_rc=$?
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
counts = {"SUMMARY": 43, "ROUTES": 217, "CARRIER": 10, "PROBE": 10, "ROLLBACK": 20,
          "TARGET": 12, "WINDOW": 53, "SYSTEMD": 18, "POLL": 2, "GUI": 2, "DASHBOARD": 3}
rc = (root / "rc.log").read_text().splitlines()
checks = ("LEGACY", "FOCUSED", "NUMBER", "UNIT_SUMMARY", "OMITTED", "COUNT", "SWITCHED")
for name in (*counts, "UNIT_QT", *checks):
    expected = 2 if name in ("OMITTED", "COUNT", "SWITCHED") else 0
    assert [s for s in rc if s.startswith(name + " ")] == [f"{name} RC={expected}"], name
for name, count in counts.items():
    cases = ET.parse(root / f"{name}.xml").findall(".//testcase")
    assert len(cases) == count, name
    assert not any(c.find(tag) is not None for c in cases
                   for tag in ("failure", "error", "skipped")), name

def load(name):
    return json.loads((root / (name + ".json")).read_text())

legacy, focused, number, strict, omitted, count, switched = map(load, checks)
assert legacy["ok"] and "focus" not in legacy
assert legacy == {k: v for k, v in focused.items() if k != "focus"}
assert focused["focus"] == {"ok": True, "reports": 11, "cases": 390, "missing_tests": [],
                            "focus_not_passed": [], "combined_not_passed": []}
assert number["ok"] and number["focus"].pop("added") == {
    "expected": 46, "actual": 46, "not_in_focus": []}
assert number == focused
valid = {"expected": 46, "actual": 46, "not_in_focus": [], "missing": [], "unexpected": []}
assert strict["ok"] and strict["focus"].pop("added") == valid and strict == focused
assert legacy["total"] == {"passed": 5748, "failure": 0, "error": 0, "skipped": 96}
assert legacy["suites"]["unit"]["passed"] == 5528
base = legacy["baseline"]
assert base["baseline_cases"] == 5798 and not base["missing_tests"] and not base["new_skips"]
assert base["added_tests"] == sorted(Path(sys.argv[2]).read_text().splitlines())
def module(node):
    return node.split("::", 1)[0].rsplit(".", 1)[-1]
assert Counter(map(module, base["added_tests"])) == {
    "test_release_ci_summary": 12, "test_release_selective_probe": 10,
    "test_freepool_traffic": 9, "test_zapret2": 9, "test_zapret2_management": 6,
}
missing = [node for node in base["added_tests"] if module(node) == "test_release_selective_probe"]
node = "tests.test_zapret2::test_selective_priority_preserves_scoped_tcp_rules[scope1]"
for row, delta in (
    (omitted, {"not_in_focus": missing}),
    (count, {"expected": 45}),
    (switched, {"missing": [node.replace("scope1", "scope9")], "unexpected": [node]}),
):
    assert row["ok"] is False and row["focus"]["ok"] is False
    assert row["focus"]["added"] == {**valid, **delta}
    assert row["baseline"] == base
    for field in ("missing_tests", "focus_not_passed", "combined_not_passed"):
        assert not row["focus"][field]
print("AUDIT=PASS BASELINE=5798 ADDED=46 FOCUS=390 OMITTED=10 SWITCHED=1")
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

Опубликуйте при любом исходе в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-selective-youtube-ci-2026-12-21-28b7e78f.json` и `docs/reports/p2-selective-youtube-ci-2026-12-21-28b7e78f.md` в одном коммите. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/3d82b624c58a83b994be010b698f3876e45f0f11/docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json) с `schema=1`. Укажите `job_id=p2-selective-youtube-ci-2026-12-21-28b7e78f`, `candidate`, `parent`, `task_sha` (полный SHA коммита публикации ТЗ и бандла), `bundle_sha256`, `baseline_sha256` (v0.2.0), `upgrade_sha256` (архив с выборочной маршрутизацией R2), `status`, `overall`, время UTC, модель, версию обвязки, `outcomes` и `phases` с фактическими RC и длительностями.

Укажите в Markdown полные SHA ТЗ, кандидата, родителя, отчёта репетиции и отчёта базы JUnit. Нужны SHA-256 бандла, tar, обоих архивов, образа, кеша, базового и итогового JUnit, одиннадцати целевых JUnit, added.txt, coverage и последовательного журнала. Перечислите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PAIR (все семь наблюдений и отсутствие записей помощника), BASELINE_JUNIT, все фазы таблицы, AUDIT, CLEANUP и SHUTDOWN. Для семи групп отдельно приведите коды, длительности, успешные, пропуски, ошибки и отказы. Укажите покрытие строк и ветвей. Отразите фактические HOST_SUDO, PRIORITY_CHANGE, HOST_READY, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, XML, конфигурации и локальные пути оставьте локально, сохраните итоговый JUnit для следующей приёмки. Удалите только временные материалы этого задания. Ход работ и новое ТЗ обновит разработчик.

Запишите `started_at_utc` и `finished_at_utc` по фактическим часам UTC на хосте. Перед коммитом проверьте, что момент выхода QEMU входит в указанный интервал, а время окончания не позже текущего UTC. Используйте время фактического завершения проверки. Не меняйте часы хоста или VM.
