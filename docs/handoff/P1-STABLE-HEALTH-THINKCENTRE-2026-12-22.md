# ThinkCentre · P1 · Устойчивость HEALTHY по завершённым циклам watchdog

Flash, по [отчёту `83042a49`](https://github.com/1521572-lang/xgw/blob/83042a494bd1579e88ce421e833b84c9e92d749c/docs/reports/p1-measured-health-2026-12-22-69145965.md) одиночная проверка принята. Теперь проверьте `--require-stable-health` в дополнение к `--require-measured-health` и `--systemd-recheck`. [Критерий устойчивости](https://github.com/1521572-lang/xgw/blob/20357d0b5b6213290b03813d468fa56f131ab973/docs/handoff/P1-ROTATION-FLAPPING-HEALTH-THINKCENTRE-2026-12-19.md#L49) взят из наблюдения за краткими восстановлениями. Старое ТЗ на хосте не выполнять.

Нужны минимум 300 секунд между первым и последним разными завершёнными измерениями и столько же по времени самого наблюдения. Шаг 10 секунд, предел 1800 секунд, до первого отказа. Здоровый промежуточный снимок `checks` и повтор завершённого измерения не продвигают счётчик. Проверка останавливается при смене состояния `since`, состава участников или разрыве в наблюдениях свыше 180 секунд. Начальный и конечный экземпляры демона должны совпасть. Значение `health_window.stable` описывает только наблюдаемую последовательность, включая доступные отметки смены состояния. Оно не подтверждает каждый сетевой запрос, непрерывную доступность вне наблюдений или разрешение на установку. Все часы и ответы systemd для этой серии моделируются в госте.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-stable-health-2026-12-22-86f35609` |
| Предыдущий отчёт и ТЗ | `83042a494bd1579e88ce421e833b84c9e92d749c` и `a9f95fe7a9761e72ad3389ba25b9cbc229fb1593` |
| Кандидат и родитель | `86f356091e893f76cfcd255be22286f68cf5737d` и `691459650408bd38a73d48d6402095c2e33a8aa9` |
| Ветка бандла | `refs/heads/codex/stable-health-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p1-stable-health.bundle` |
| SHA-256 бандла | `b9723bb25178835852da5712de838fcee6ced9699ed00c282597536245c7a4a5` |
| SHA-256 candidate.tar | `bd8fadb93a6436b59da8c1b6484ef3095fb7483a8644afe6f707673a360b5b7a` |
| SHA-256 parent.tar | `dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5` |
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
code=86f356091e893f76cfcd255be22286f68cf5737d
parent=691459650408bd38a73d48d6402095c2e33a8aa9
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=83042a494bd1579e88ce421e833b84c9e92d749c
ref=refs/heads/codex/stable-health-20261222
card=docs/handoff/P1-STABLE-HEALTH-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p1-stable-health.bundle
pin=$(mktemp -d /var/tmp/xgw-stable-health.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 983f0d61dbf844642093dd40637f1a4777f001b9
test "$(git rev-parse "$report^^")" = a9f95fe7a9761e72ad3389ba25b9cbc229fb1593
test "$(git rev-parse "$parent^")" = d2db74a3632f36186e60ca1e5b628845efbd5bf8
pair=docs/reports/p1-measured-health-2026-12-22-69145965
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx 'd8fbd042d38312afa4738b3854a2c22406565107e55d36495d0b2eb5b36ba4ee  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '2114a82b33631d33886cdf05ae3d4002ebd993a20989f09f3b0ebdec992e14d8  -'
git show a9f95fe7a9761e72ad3389ba25b9cbc229fb1593:docs/handoff/P1-MEASURED-HEALTH-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx '5c29ca42e63b807564c4ec6e1c144e8a55d4284f3ce1fbed6e216e7c28aea5d9  -'
git show a9f95fe7a9761e72ad3389ba25b9cbc229fb1593:docs/handoff/artifacts/xgw-p1-measured-health.bundle | sha256sum | grep -Fx '7c904051cee8656ac82be8ff8585c1489aaf2ef9a0f6cf25af552596cd73cdad  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' b9723bb25178835852da5712de838fcee6ced9699ed00c282597536245c7a4a5 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/release_archive_window_readiness.py tests/test_release_stable_health.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' bd8fadb93a6436b59da8c1b6484ef3095fb7483a8644afe6f707673a360b5b7a candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5 parent.tar >>"$pin/input/sources.sha256"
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/5 от принятого архива и 0/30 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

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
printf '%s  %s\n' bd8fadb93a6436b59da8c1b6484ef3095fb7483a8644afe6f707673a360b5b7a "$XGW_INPUT_DIR/candidate.tar" \
    dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5 "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-health.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
60dfca9047499c56580711e3ea9c6c6815497c553a1d53f21cb5eea901f6919f  docs/helpers/release_archive_window_readiness.py
6827a9f0f35e91d9030286de88fc0cf3682f597684bd5b8ad284d37a1b6a49aa  tests/test_release_stable_health.py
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
run_focus_group TARGET tests/test_release_stable_health.py
run_focus_group MEASURED tests/test_release_measured_health.py
run_focus_group WINDOW tests/test_release_archive_window_readiness.py
run_focus_group SYSTEMD tests/test_release_systemd_recheck.py
run_focus_group ARCHIVES tests/test_release_window_archives.py
run_focus_group SOURCE tests/test_states.py::test_unknown_members_are_not_dead \
    tests/test_daemon.py::test_watchdog_failure_preserves_last_snapshot_until_tick_recovers \
    tests/test_daemon.py::test_fresh_health_is_published_before_optional_work_without_faking_new_observation
~~~

| Фаза | Критерий |
| --- | --- |
| TARGET | 44/44. Раздельные часы наблюдения и измерений, повторы и промежуточные снимки, ошибки цикла, смена состава, перезапуск, разрыв, истечение срока, независимые причины блокировки и аргументы CLI. |
| MEASURED | 38/38. Состояние HEALTHY при запуске с нулём, одним и пятью ожидающими измерений участниками. Совместное сохранение причин блокировки, обработка недоступных участников, неполных строк, устаревшего измерения и ошибок watchdog. |
| WINDOW | 53/53. Обратная совместимость интерфейса и проверки снимка, файлов и ярлыков. |
| SYSTEMD | 18/18. Регистрация до и после снимка, смена демона, состояние неполной проверки. Все вызовы к менеджеру служб подменены в тестах. |
| ARCHIVES | 12/12. Независимые суммы и отклонение неверной пары до чтения состояния. |
| SOURCE | 4/4. Поведение самой машины состояний, два варианта отметки ошибки и промежуточный снимок до завершения цикла. |

Сверьте каждый JUnit с RC. Ожидается 169 успешных случаев без ошибок и пропусков. При отказе сохраните первый результат, модуль, параметры и обезличенную строку ошибки. Продолжите независимые проверки.

## C. Два архива и моделирование последовательностей в каталоге гостя

Сначала сравните родителя и кандидата на одном искусственном снимке в прежнем режиме. Затем проверьте шесть последовательностей на той же копии файлов с моделью часов и менеджера служб. Входы готовятся отдельно, помощник только читает их. Вызовы настоящих служб запрещены. Ярлыки и директивы здесь пропущены намеренно, при отсутствии блокировок ожидается `INCOMPLETE`. Полный набор проверок готовности с подменой системных вызовов покрыт группой TARGET.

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
from types import SimpleNamespace
from unittest.mock import patch

from docs.helpers import install_code_readiness as files
from docs.helpers import release_archive_window_readiness as check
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

def sample(wall, observed):
    return {
        "updated": wall, "since": 1500, "daemon": True, "state": "HEALTHY",
        "xray": {"ok": True}, "capture": {"mode": "on", "lifecycle": "connected"},
        "members": [{"alive": True, "fingerprint": f"private-{i}"} for i in range(5)],
        "watchdog": {"phase": "complete", "tick_failed_at": None, "health_observed": observed},
        "assembly": {"state": "idle"},
    }

status.write_text(json.dumps(sample(time.time(), time.monotonic())), encoding="utf-8")
prior = fingerprint()
def one_shot(checkout):
    args = [sys.executable, "-B", "-P", "-m", "docs.helpers.release_archive_window_readiness",
            "--root", str(root), "--archive", str(new), "--sha256", after,
            "--baseline-archive", str(old), "--baseline-sha256", before, "--require-measured-health"]
    proc = subprocess.run(args, cwd=work / checkout, capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0 and prior == fingerprint(), checkout
    assert "private-" not in proc.stdout + proc.stderr
    row = json.loads(proc.stdout)
    assert row["archives"] == {"baseline_sha256": before, "upgrade_sha256": after}
    assert row["blocked_by"] == [] and row["snapshot"]["ready"]
    assert row["snapshot"]["measured_health_required"] and "health_window" not in row
    row["snapshot"].pop("snapshot_age_s")
    return row

parent = one_shot("parent")
assert one_shot("src") == parent
assert not list((work / "tmp").glob("xgw-release-window-*"))
print("ONE_SHOT=IDENTICAL")
(work / "upgrade").mkdir()
check.prepare_archive(new, after, work / "upgrade")
daemon = check.DaemonIdentity("private-invocation", 321, 1000)
read = check.runtime.read_snapshot

def run(label, expected, stop, count):
    clock = SimpleNamespace(t=0)
    clock.time = lambda: 2000 + clock.t
    clock.monotonic = lambda: 500 + clock.t
    def advance(seconds):
        assert seconds == 10 and clock.t < stop, label
        clock.t += seconds
    clock.sleep = advance
    fixture = work / label
    for t in range(0, stop + 1, 10):
        row = sample(2000 + t, 500 + t - t % 20)
        if t % 20:
            row["members"].reverse()
        if label == "FROZEN":
            row["watchdog"]["health_observed"] = 500
        if label == "FLAP" and t == 120:
            row["since"] = 2115
        if label == "REPLACED" and t == 120:
            row["members"][0]["fingerprint"] = "private-replacement"
        path = fixture / str(t) / "run/xgw/status.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(row), encoding="utf-8")

    def get_snapshot(request):
        assert request == root
        return read(fixture / str(clock.t))

    def registration():
        result = {k: [] for k in check.SYSTEMD_BLOCKERS}
        if label == "PENDING":
            result["reload_pending"] = list(check.SYSTEMD_FRAGMENTS)
        return result

    final = daemon._replace(invocation="private-new") if label == "RESTART" else daemon
    with (
        patch.object(check, "time", clock),
        patch.object(check, "_unit_properties", side_effect=AssertionError("unexpected systemd")),
        patch.object(check, "daemon_identity", side_effect=[daemon, final]) as identities,
        patch.object(check, "systemd_registration", side_effect=registration) as registrations,
        patch.object(check.runtime, "read_snapshot", side_effect=get_snapshot) as reads,
    ):
        result = check.assess(previous, work / "upgrade/xgw", root,
                              inspect_systemd=True, recheck_systemd=True,
                              require_measured_health=True, require_stable_health=True)
    assert identities.call_count == registrations.call_count == 2, label
    assert reads.call_count == stop // 10 + 1 and clock.t == stop, label
    assert "private-" not in json.dumps(result) and prior == fingerprint(), label
    assert result["installed"] == parent["installed"] == {
        "state": "BASELINE", "code_only": False, "expected": 636, "changed": 16,
        "missing": 0, "extra": 0, "drift": 0, "matched_baseline": 636, "matched_candidate": 620,
    }
    assert result["registered_units"]["matched"] == 10
    assert result["release_bundle"]["source"] == "VALID"
    window = result["health_window"]
    assert window["completed"] == count and window["required_s"] == 300, label
    assert window["stable"] is (label in ("STABLE", "PENDING")), label
    assert window["reason"] == (None if window["stable"] else expected[0]), label
    assert result["blocked_by"] == expected, label
    assert result["window_check"]["state"] == ("BLOCKED" if expected else "INCOMPLETE")
    assert result["snapshot"]["ready"] is (label != "FROZEN"), label
    if stop == 300:
        assert window["repeated"] == 15 and window["checkpoints"] == 0
        assert window["observed_s"] == window["measurement_span_s"] == 300
    print(label, stop, window, result["blocked_by"], result["window_check"]["state"])

run("STABLE", [], 300, 16)
run("PENDING", ["SYSTEMD_RELOAD_PENDING"], 300, 16)
run("FROZEN", ["XGW_HEALTH_OBSERVATION_NOT_FRESH"], 190, 1)
run("FLAP", ["XGW_HEALTH_STATE_CHANGED"], 120, 6)
run("REPLACED", ["XGW_MEMBERS_CHANGED"], 120, 6)
run("RESTART", ["SYSTEMD_DAEMON_CHANGED_DURING_READ"], 300, 16)
print("PAIR=PASS ONE_SHOT=IDENTICAL SERIES=6 FILES=636 CHANGED=16 SYSTEMD=SIMULATED")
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

Для STABLE и PENDING нужны 16 завершённых наблюдений и 15 повторов. В PENDING сохраняется отдельная блокировка systemd. В FROZEN меняется только `updated`, серия останавливается на 190-й секунде. В FLAP и REPLACED последний одиночный снимок готов, серия отклонена на 120-й секунде. В RESTART чтение в конце подтверждает смену экземпляра демона. В отчёте приведите оба результата одиночного вызова и по каждой серии время модели, число завершённых измерений, повторов и промежуточных снимков, `stable`, `reason`, `blocked_by` и состояние `window_check`. Время выполнения VM укажите отдельно.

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

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p1-stable-health-2026-12-22-86f35609.json` и `docs/reports/p1-stable-health-2026-12-22-86f35609.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/83042a494bd1579e88ce421e833b84c9e92d749c/docs/reports/p1-measured-health-2026-12-22-69145965.json) с `schema=1`. Для общего PASS нужны все шесть целевых групп, PAIR, успешная изоляция, очистка и выключение. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p1-stable-health-2026-12-22-86f35609`, `candidate`, `parent`, `task_sha` (коммит этой карточки и бандла), `bundle_sha256`, `prior_report_sha=83042a494bd1579e88ce421e833b84c9e92d749c`, `prior_task_sha=a9f95fe7a9761e72ad3389ba25b9cbc229fb1593`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `baseline_sha256`, `upgrade_sha256`, `status`, `overall`, модель, версию обвязки, `outcomes` и `phases` с фактическими RC и длительностями. При недоступности материалов укажите null для отсутствующих данных.

В Markdown нужны SHA задания, кандидата, родителя и отчётов, полные SHA-256 бандла, обоих tar, двух архивов, образа, кеша, шести JUnit и последовательного журнала. Укажите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, TARGET, MEASURED, WINDOW, SYSTEMD, ARCHIVES, SOURCE, PAIR (два одиночных вызова и шесть серий, сохранность файлов), CLEANUP, SHUTDOWN. Перечислите фактические HOST_SUDO, PRIORITY_CHANGE, HOST_READY, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, снимки, XML, локальные пути, идентификаторы участников и конфигурации остаются локально. Удалите только временные материалы этого задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p1-stable-health-2026-12-22-86f35609.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "86f356091e893f76cfcd255be22286f68cf5737d"
assert row["parent"] == "691459650408bd38a73d48d6402095c2e33a8aa9" and row["prior_report_sha"] == "83042a494bd1579e88ce421e833b84c9e92d749c"
assert row["bundle_sha256"] == "b9723bb25178835852da5712de838fcee6ced9699ed00c282597536245c7a4a5"
assert row["prior_task_sha"] == "a9f95fe7a9761e72ad3389ba25b9cbc229fb1593" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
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
