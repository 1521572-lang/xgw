# ThinkCentre · P1 · Измеренное здоровье перед обновлением шлюза

Flash, по [отчёту `3b6ea2ba`](https://github.com/1521572-lang/xgw/blob/3b6ea2ba30d7fa48dd234017417c7eb8084dc3de/docs/reports/p2-ci-xml-inventory-2026-12-22-d2db74a3.md) закрыта сверка манифеста. Следующий шаг касается [условий возврата к рабочему обновлению](https://github.com/1521572-lang/xgw/blob/20357d0b5b6213290b03813d468fa56f131ab973/docs/handoff/P1-ROTATION-FLAPPING-HEALTH-THINKCENTRE-2026-12-19.md#L95) и [ожидания завершения сборки](https://github.com/1521572-lang/xgw/blob/dd484753ce3036d98750ca8ee832b25af2a66e8f/docs/handoff/P1-WORKING-GATEWAY-B5CBBDEB-UPDATE-THINKCENTRE-2026-12-19.md#L138). Эти ссылки поясняют критерии. Прежние задания на хосте не выполнять.

[Watchdog](https://github.com/1521572-lang/xgw/blob/d2db74a3632f36186e60ca1e5b628845efbd5bf8/tests/test_states.py#L82-L91) допускает HEALTHY в ожидании первых измерений. Для допуска к обновлению нужны завершённый цикл без отметки отказа, свежие измерения всех участников и отсутствие текущей сборки. Проверьте опцию `--require-measured-health` на синтетических снимках. Сравните с родителем и прежним интерфейсом. Возраст `watchdog.health_observed` измеряется монотонными часами той же системы, `updated` — по системному времени. Предел 180 секунд включительно, как у текущего снимка. Одиночная проверка не доказывает устойчивость во времени.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-measured-health-2026-12-22-69145965` |
| Предыдущий отчёт и ТЗ | `3b6ea2ba30d7fa48dd234017417c7eb8084dc3de` и `23af35f793578f92329451ee2a5b6ed9a4f73747` |
| Кандидат и родитель | `691459650408bd38a73d48d6402095c2e33a8aa9` и `d2db74a3632f36186e60ca1e5b628845efbd5bf8` |
| Ветка бандла | `refs/heads/codex/measured-health-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p1-measured-health.bundle` |
| SHA-256 бандла | `7c904051cee8656ac82be8ff8585c1489aaf2ef9a0f6cf25af552596cd73cdad` |
| SHA-256 candidate.tar | `dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5` |
| SHA-256 parent.tar | `623c908f90c22ef5a96bee6e8a9dea40c9fe4e4d72324511588873f7bfd0aef5` |
| Источник обновления и отчёт репетиции | `2c511d828a6972327407b59480b124e3420a3794` и [`3d82b624c58a83b994be010b698f3876e45f0f11`](https://github.com/1521572-lang/xgw/blob/3d82b624c58a83b994be010b698f3876e45f0f11/docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md) |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| SHA-256 обновления, 2 214 124 байта | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03` |
| SHA-256 отката, 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Закрепление на хосте

До регистрации рецептуры и подписанной карточки запуск ручной. В полном тестовом клоне задайте `TASK_SHA` коммита публикации ТЗ и бандла из NEXT_STEP, абсолютные `XGW_NOBLE_IMAGE`, `XGW_QT_CACHE`, `XGW_BASELINE_ARCHIVE` (v0.2.0) и `XGW_UPGRADE_ARCHIVE` (выборочная маршрутизация R2). При недоступности пары архивов пропустите только PAIR с отметкой BLOCKED. Не подставляйте другой архив и не пересобирайте входы. При несовпадении сумм сохраните первый отказ и остановите зависимые фазы.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=691459650408bd38a73d48d6402095c2e33a8aa9
parent=d2db74a3632f36186e60ca1e5b628845efbd5bf8
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=3b6ea2ba30d7fa48dd234017417c7eb8084dc3de
ref=refs/heads/codex/measured-health-20261222
card=docs/handoff/P1-MEASURED-HEALTH-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p1-measured-health.bundle
pin=$(mktemp -d /var/tmp/xgw-measured-health.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 7ffca5d5f0839054922f1cf1acca9881ddb99729
test "$(git rev-parse "$report^^")" = 23af35f793578f92329451ee2a5b6ed9a4f73747
test "$(git rev-parse "$parent^")" = f2cd28b8d1b6860f40aec74de02465c0ec106502
pair=docs/reports/p2-ci-xml-inventory-2026-12-22-d2db74a3
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '2912c5f3d69b30e0d542a474757a13c1c02e1ba5d16fc0b19f21771f5cc4d60e  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '6d59161d1c7ba909baeed318acc46b639468b27fcbf8e4d89d7a3078fc09993d  -'
git show 23af35f793578f92329451ee2a5b6ed9a4f73747:docs/handoff/P2-CI-XML-INVENTORY-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx '87eeefe14bfc09632aefdcf0b77f032b61d8e10680e0c0bf01a4ba89e6c7e2f8  -'
git show 23af35f793578f92329451ee2a5b6ed9a4f73747:docs/handoff/artifacts/xgw-p2-ci-xml-inventory.bundle | sha256sum | grep -Fx 'fdc2ecf99b91657d27da6b8baf39c71554e78611b71a7470a56df9f52e6e6b0f  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 7c904051cee8656ac82be8ff8585c1489aaf2ef9a0f6cf25af552596cd73cdad "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/release_archive_window_readiness.py tests/test_release_measured_health.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5 candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' 623c908f90c22ef5a96bee6e8a9dea40c9fe4e4d72324511588873f7bfd0aef5 parent.tar >>"$pin/input/sources.sha256"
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/4 от принятого архива и 0/29 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

## B. Изолированная VM и проверки на фикстурах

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
printf '%s  %s\n' dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5 "$XGW_INPUT_DIR/candidate.tar" \
    623c908f90c22ef5a96bee6e8a9dea40c9fe4e4d72324511588873f7bfd0aef5 "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-health.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
2cd3c4f5b6dc593c0effe588311851934f713c420a03ebfb9e86426395e0e000  docs/helpers/release_archive_window_readiness.py
1ec7ec58a2e46e30dd3d3e681c8ae3aaed65865cf961fdaeb6f7044e84b7f600  tests/test_release_measured_health.py
FILES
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
run_focus_group TARGET tests/test_release_measured_health.py
run_focus_group WINDOW tests/test_release_archive_window_readiness.py
run_focus_group SYSTEMD tests/test_release_systemd_recheck.py
run_focus_group ARCHIVES tests/test_release_window_archives.py
run_focus_group SOURCE tests/test_states.py::test_unknown_members_are_not_dead \
    tests/test_daemon.py::test_watchdog_failure_preserves_last_snapshot_until_tick_recovers \
    tests/test_daemon.py::test_fresh_health_is_published_before_optional_work_without_faking_new_observation
~~~

| Фаза | Критерий |
| --- | --- |
| TARGET | 38/38. Состояние HEALTHY при запуске с нулём, одним и пятью ожидающими измерений участниками. Совместное сохранение причин блокировки, обработка недоступных участников, неполных строк, устаревшего измерения и ошибок watchdog. |
| WINDOW | 53/53. Обратная совместимость интерфейса и проверки снимка, файлов и ярлыков. |
| SYSTEMD | 18/18. Регистрация до и после снимка, смена демона, состояние неполной проверки. Все вызовы к менеджеру служб подменены в тестах. |
| ARCHIVES | 12/12. Независимые суммы и отклонение неверной пары до чтения состояния. |
| SOURCE | 4/4. Поведение самой машины состояний, два варианта отметки ошибки и промежуточный снимок до завершения цикла. |

Сверьте каждый JUnit с RC. Ожидается 125 успешных случаев без ошибок и пропусков. При отказе сохраните первый результат, модуль, параметры и обезличенную строку ошибки. Продолжите независимые проверки.

## C. Пара принятых архивов и снимки в каталоге гостя

Тестовая обвязка готовит временное дерево и записывает в него только искусственные снимки. Сравнивайте содержимое дерева до и после каждого вызова помощника. Реальные снимки, юниты systemd и рабочую сеть не использовать. Для сравнения родителя и кандидата используйте одну VM, один и тот же снимок и одинаковые архивы.

~~~bash
set -euo pipefail
pair_rc=0
if [[ -f "$XGW_INPUT_DIR/baseline.tar.gz" && -f "$XGW_INPUT_DIR/upgrade.tar.gz" ]]; then
    env -i HOME="$work/home" TMPDIR="$work/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=.:src:tests XGW_ROOT="$work/pair-root" \
        timeout -k 5s 5m "$TEST_PY" -B -P - "$work" "$XGW_INPUT_DIR" \
        >"$work/PAIR.log" 2>&1 <<'PY' || pair_rc=$?
import json
import shutil
import subprocess
import sys
import tarfile
import time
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
status = root / "run/xgw/status.json"
status.parent.mkdir(parents=True)
def fingerprint():
    return {p.relative_to(root): files.digest(p) for p in root.rglob("*") if p.is_file()}

def sample(*, waiting=False, phase="complete", failed=False, age=0, assembly="idle"):
    snapshot = {
        "updated": time.time(), "state": "HEALTHY", "daemon": True, "pending_restart": False,
        "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"},
        "members": [{"alive": True, "tag": f"private-{i}"} for i in range(5)],
        "watchdog": {"phase": phase, "health_observed": time.monotonic() - age,
                     "tick_failed_at": time.time() if failed else None},
        "assembly": {"state": assembly},
    }
    if waiting:
        snapshot["members"][0]["alive"] = None
    status.write_text(json.dumps(snapshot), encoding="utf-8")

def observe(label, expected, *, checkout="src", strict=True):
    prior = fingerprint()
    args = [sys.executable, "-B", "-P", "-m", "docs.helpers.release_archive_window_readiness",
            "--root", str(root), "--archive", str(new), "--sha256", after,
            "--baseline-archive", str(old), "--baseline-sha256", before]
    if strict:
        args.append("--require-measured-health")
    proc = subprocess.run(args, cwd=work / checkout, capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0 and prior == fingerprint(), label
    assert not list((work / "tmp").glob("xgw-release-window-*")), label
    assert "private-" not in proc.stdout and "private-" not in proc.stderr, label
    row = json.loads(proc.stdout)
    assert "systemd" not in row and "window_check" not in row
    assert row["archives"] == {"baseline_sha256": before, "upgrade_sha256": after}
    assert row["release_bundle"]["source"] == "VALID"
    assert row["registered_units"]["matched"] == 10
    assert row["installed"] == {
        "state": "BASELINE", "code_only": False, "expected": 636, "changed": 16,
        "missing": 0, "extra": 0, "drift": 0, "matched_baseline": 636, "matched_candidate": 620,
    }
    summary = row["snapshot"]
    assert summary["state"] == "HEALTHY" and summary["snapshot_time_state"] == "fresh", label
    assert summary["reasons"] == row["blocked_by"] == expected, label
    assert summary["ready"] is (not expected), label
    assert summary.get("measured_health_required") is (True if strict else None)
    if not strict:
        assert "measured_health_required" not in summary
    waiting = int(label in {"PARENT", "LEGACY", "WAITING"})
    assert summary["members"] == {"alive": 5 - waiting, "dead": 0, "unmeasured": waiting}
    print(label, summary["members"], summary["ready"], row["blocked_by"])
    summary.pop("snapshot_age_s")
    return row

sample(waiting=True)
parent = observe("PARENT", [], checkout="parent", strict=False)
assert parent == observe("LEGACY", [], strict=False)
observe("WAITING", ["XGW_MEMBERS_UNMEASURED"])
sample()
observe("MEASURED", [])
sample(phase="checks")
observe("CHECKPOINT", ["XGW_WATCHDOG_INCOMPLETE"])
sample(failed=True)
observe("FAILED_TICK", ["XGW_WATCHDOG_TICK_FAILED"])
sample(age=240)
observe("STALE", ["XGW_HEALTH_OBSERVATION_NOT_FRESH"])
sample(assembly="building")
observe("BUILDING", ["XGW_ASSEMBLY_IDLE_UNCONFIRMED"])
sample()
observe("RECOVERED", [])
print("PAIR=PASS CHECKS=9 FILES=636 CHANGED=16 SYSTEMD=SKIPPED")
PY
    printf 'PAIR RC=%s\n' "$pair_rc" | tee -a "$work/rc.log"
else
    printf 'PAIR=BLOCKED\n' | tee -a "$work/rc.log"
fi
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

Сравните девять результатов. PARENT и LEGACY подтверждают прежнюю трактовку HEALTHY при 4/5 и одном ещё неизвестном результате. WAITING должен остановить допуск при том же снимке. MEASURED и RECOVERED проходят при 5/5, прочие четыре случая блокируются с точной причиной. Успешный RC=0 означает, что измерение выполнено. Для вывода используйте `blocked_by` и `snapshot.ready`. Совместное действие с `SYSTEMD_RELOAD_PENDING` проверяется фикстурами TARGET. Для реального обращения к шлюзу это ТЗ не предназначено.

## D. Выключение и один отчёт

Сохраните JUnit, JSON, логи и коды отдельно. Проверьте отсутствие остатков процессов, временных файлов и установки XGW в госте. Сохраните сведения об очистке и совпадении boot_id без самого значения. Выключите гостя при любом исходе. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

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

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p1-measured-health-2026-12-22-69145965.json` и `docs/reports/p1-measured-health-2026-12-22-69145965.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/3b6ea2ba30d7fa48dd234017417c7eb8084dc3de/docs/reports/p2-ci-xml-inventory-2026-12-22-d2db74a3.json) с `schema=1`. Для общего PASS нужны все пять целевых групп, PAIR, успешная изоляция, очистка и выключение. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p1-measured-health-2026-12-22-69145965`, `candidate`, `parent`, `task_sha` (коммит этой карточки и бандла), `bundle_sha256`, `prior_report_sha=3b6ea2ba30d7fa48dd234017417c7eb8084dc3de`, `prior_task_sha=23af35f793578f92329451ee2a5b6ed9a4f73747`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `baseline_sha256`, `upgrade_sha256`, `status`, `overall`, модель, версию обвязки, `outcomes` и `phases` с фактическими RC и длительностями. При недоступности материалов укажите null для отсутствующих данных.

В Markdown нужны SHA задания, кандидата, родителя и отчётов, полные SHA-256 бандла, обоих tar, двух архивов, образа, кеша, пяти JUnit и последовательного журнала. Укажите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, TARGET, WINDOW, SYSTEMD, ARCHIVES, SOURCE, PAIR (все девять наблюдений, сохранность файлов), CLEANUP, SHUTDOWN. Перечислите фактические HOST_SUDO, PRIORITY_CHANGE, HOST_READY, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, снимки, XML, локальные пути, идентификаторы участников и конфигурации остаются локально. Удалите только временные материалы этого задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p1-measured-health-2026-12-22-69145965.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "691459650408bd38a73d48d6402095c2e33a8aa9"
assert row["parent"] == "d2db74a3632f36186e60ca1e5b628845efbd5bf8" and row["prior_report_sha"] == "3b6ea2ba30d7fa48dd234017417c7eb8084dc3de"
assert row["bundle_sha256"] == "7c904051cee8656ac82be8ff8585c1489aaf2ef9a0f6cf25af552596cd73cdad"
assert row["prior_task_sha"] == "23af35f793578f92329451ee2a5b6ed9a4f73747" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
for key, expected in (("baseline_sha256", "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"),
                      ("upgrade_sha256", "efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03")):
    if row[key] is not None or row["overall"] == "PASS":
        assert row[key] == expected and row[key] in md
def utc(key):
    return datetime.strptime(row[key], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
start, end = utc("started_at_utc"), utc("finished_at_utc")
assert start <= end <= datetime.now(timezone.utc)
if row["qemu_exit_at_utc"] is not None or row["overall"] == "PASS":
    assert start <= utc("qemu_exit_at_utc") <= end
print("PUBLIC_FIELDS=PASS")
PY
~~~
