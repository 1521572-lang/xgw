# ThinkCentre · P2 · Параллельное сохранение настроек в двух процессах

Flash, [полная регрессия](https://github.com/1521572-lang/xgw/blob/05e6c9f9aab524c1e40064f71d599e10e313d774/docs/reports/2026-12-21T1340Z_p2-panel-snapshot-ci.md) принята. Два предупреждения Python 3.12 о `fork()` из многопоточного процесса относятся к одному тесту Linux. В `tests/test_zapret2_management_linux.py` оба процесса теперь стартуют через `spawn` и встречаются у барьера после импорта. Проверьте прежний случай с тем же именем, реальной файловой блокировкой и одним исходным ключом версии. Оба ответа должны содержать ключ сохранённой версии. В файле должно остаться значение победителя. Для проверки достаточно трёх модулей, полный Unit and Qt повторять не нужно.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-management-lock-spawn-2026-12-21-7c003751` |
| Предыдущий отчёт и ТЗ | `05e6c9f9aab524c1e40064f71d599e10e313d774` и `42a6495b8f2ee69342b7c2a686dd642689990b5d` |
| Кандидат | `7c0037513ac079218b4b2eaabdfe1fe391e83b83` |
| Родитель и предок бандла | `40759d120535cae2cf5be955139a89db1cbdfc59` |
| Ветка бандла | `refs/heads/codex/management-lock-spawn-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-management-lock-spawn.bundle` |
| SHA-256 бандла | `bab7ecad71c920a31532adf660c775ba36a8c1f04a8c6c97a149ccda475fe812` |
| SHA-256 candidate.tar | `ac20590cc6b9bce829b2b978a5828420462bbb21d3538302bdf65373b52ba4d2` |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ревизия архива и отчёт | `a25e235f6ffe66ff9d935928684194a5c3382c75` и `43812c80063433bc578274d2d8ac5ba72b51b222` |
| SHA-256 принятого архива обновления | `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| SHA-256 parent.tar | `004af22787b54cb561a0bf87dc40b72aae06c995e45840c6020d8054ab436723` |
| SHA-256 итогового junit.xml на `40759d12` | `a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8`, 5 746 случаев |

## A. Закрепление и сверка состава

На хосте в полном тестовом клоне задайте `TASK_SHA` коммита публикации карточки, абсолютные `XGW_NOBLE_IMAGE`, `XGW_QT_CACHE` и `XGW_CI_JUNIT` для сохранённого общего JUnit на `40759d12`. Если JUnit недоступен, оставьте последнюю переменную незаданной и выполните остальные проверки с `BASELINE_CI=BLOCKED`. Не заменяйте его прежним R2. При несовпадении контрольной суммы или нарушении изоляции остановите зависимые шаги. Сохраните кеш, базовый образ и исходные результаты.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=7c0037513ac079218b4b2eaabdfe1fe391e83b83
parent=40759d120535cae2cf5be955139a89db1cbdfc59
accepted=a25e235f6ffe66ff9d935928684194a5c3382c75
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=05e6c9f9aab524c1e40064f71d599e10e313d774
ref=refs/heads/codex/management-lock-spawn-20261221
card=docs/handoff/P2-MANAGEMENT-LOCK-SPAWN-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-management-lock-spawn.bundle
pin=$(mktemp -d /var/tmp/xgw-management-lock-spawn.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor 42a6495b8f2ee69342b7c2a686dd642689990b5d "$report"
test "$(git show -s --format=%P "$task")" = "$report"
test "$(git show -s --format=%P "$report")" = 4debbe12d182ca6125baa63402e499b1cfeac05a
git merge-base --is-ancestor 43812c80063433bc578274d2d8ac5ba72b51b222 "$report"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T1340Z_p2-panel-snapshot-ci.md)" = "$report"
git show "$report:docs/reports/2026-12-21T1340Z_p2-panel-snapshot-ci.md" | sha256sum | grep -Fx '5f8cde9dbdca44f2d18a127aa9e4b548216dbfa144f8a39d79017c9eceb5cb62  -'
git show 42a6495b8f2ee69342b7c2a686dd642689990b5d:docs/handoff/artifacts/xgw-p2-panel-snapshot-ci.bundle | sha256sum | grep -Fx '2b444248050ceedabcc10d8827cd661d0770bea12614448728fa087c4bea9e0e  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' bab7ecad71c920a31532adf660c775ba36a8c1f04a8c6c97a149ccda475fe812 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' tests/test_zapret2_management_linux.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' ac20590cc6b9bce829b2b978a5828420462bbb21d3538302bdf65373b52ba4d2 candidate.tar >"$pin/input/sources.sha256"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
printf '%s  %s\n' 004af22787b54cb561a0bf87dc40b72aae06c995e45840c6020d8054ab436723 parent.tar >>"$pin/input/sources.sha256"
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
if [[ -n "${XGW_CI_JUNIT:-}" ]]; then
    [[ "$XGW_CI_JUNIT" = /* && -f "$XGW_CI_JUNIT" ]]
    install -m 0400 -- "$XGW_CI_JUNIT" "$pin/input/ci.xml"
    printf '%s  %s\n' a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8 ci.xml >>"$pin/input/sources.sha256"
else
    printf 'BASELINE_CI=BLOCKED\n'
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `a25e235f`, история 0/3 от принятого архива и 0/16 от `30bff0ad`. Зафиксируйте фактические головы обеих веток. При изменении отметьте `TARGET_HEADS=CHANGED` и продолжите независимые проверки на закреплённых SHA.

## B. Проверка при работающем втором потоке

Запустите `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с загрузки. Диск входов `$pin/input` подключите с `readonly=on` и смонтируйте `ro,noatime`. Задайте внутри VM `XGW_INPUT_DIR` на этом диске и `TEST_PY` из принятого окружения Python 3.12. Используйте один Bash для команд гостя. Не прерывайте активный прогон по интервалу опроса отчётов. Для извлечения команд из карточки сохраняйте блоки целиком, включая импорты и маркеры heredoc.

Временный плагин держит дополнительный поток до конца теста и останавливает прямой вызов `os.fork` до системного вызова. Для старого теста ожидается один отказ `MULTITHREADED_FORK_BLOCKED`. Три независимых запуска кандидата с тем же плагином должны пройти. Последний прогон трёх модулей выполните без плагина. Предупреждения об устаревших вызовах считаются ошибками. Подменять `flock`, `command` или результат записи нельзя.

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
printf '%s  %s\n' ac20590cc6b9bce829b2b978a5828420462bbb21d3538302bdf65373b52ba4d2 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
printf '%s  %s\n' 004af22787b54cb561a0bf87dc40b72aae06c995e45840c6020d8054ab436723 "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
baseline="$XGW_INPUT_DIR/ci.xml"
if [[ -f "$baseline" ]]; then
    printf '%s  %s\n' a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8 "$baseline" | sha256sum --strict -c -
fi
work=$(mktemp -d /var/tmp/xgw-ci.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
mkdir -- "$work/old" "$work/control"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/old"
target=tests/test_zapret2_management_linux.py
printf '%s  %s\n' ed5c386213713417ec44a66775ce744a170bd87c095f356e1f95da71c7d51dc5 "$target" \
    b2e6746a66d23af1391e12cdeb6226b12e7b072a409a02743feb9f9697eaebc0 "$work/old/$target" | sha256sum --strict -c -
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"

cat >"$work/control/threaded_parent.py" <<'PY'
import multiprocessing
import os
import threading

import pytest


@pytest.fixture(autouse=True)
def threaded_parent(monkeypatch):
    ready, stop = threading.Event(), threading.Event()

    def hold():
        ready.set()
        stop.wait()

    def reject_fork():
        assert worker.is_alive()
        raise AssertionError("MULTITHREADED_FORK_BLOCKED")

    worker = threading.Thread(target=hold, daemon=True)
    worker.start()
    try:
        assert ready.wait(10)
        monkeypatch.setattr(os, "fork", reject_fork)
        yield
    finally:
        stop.set()
        worker.join(timeout=5)
        assert not worker.is_alive()
        assert not multiprocessing.active_children()
PY

run_lock_group() {
    local label=$1 checkout=$2 seed=$3 rc=0
    shift 3
    local state="$work/$label"
    mkdir -m 700 -- "$state" "$state/home" "$state/tmp" "$state/runtime"
    (
        cd -- "$checkout" || exit 125
        env -i HOME="$state/home" TMPDIR="$state/tmp" XDG_RUNTIME_DIR="$state/runtime" \
            PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$state/root" \
            PYTHONPATH=".:src:tests:$work/control" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            PYTHONHASHSEED="$seed" QT_QPA_PLATFORM=offscreen COVERAGE_FILE="$state/coverage" \
            timeout -k 10s 5m "$TEST_PY" -B -P -u -m coverage run --branch \
            --source=src/xgw,vpn_ui -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
            -W error::DeprecationWarning --junitxml="$work/$label.xml" "$@"
    ) >"$work/$label.log" 2>&1 || rc=$?
    printf '%s %s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
run_lock_group CONTROL "$work/old" 1 -p threaded_parent "$target"
for seed in 1 2 3; do
    run_lock_group "TARGET$seed" "$work/src" "$seed" -p threaded_parent "$target"
done
run_lock_group REGRESSION "$work/src" 4 tests/test_managed.py tests/test_zapret2_management.py "$target"
~~~

## C. Сверка без изменения JUnit

Используйте тот же Bash внутри гостя. Отрицательный контроль засчитывается только при RC=1 и указанном маркере в единственном отказе. Кандидат должен дать по одному успеху в TARGET1–3 и 72/72 в REGRESSION. Сравните точные имена с параметрами в обоих направлениях. Наличие 96 пропусков в общей базе не разрешает пропустить какой-либо из этих 72 случаев.

~~~bash
audit_rc=0
env -i HOME="$work/home" TMPDIR="$work/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH=.:src:tests "$TEST_PY" -B -P - "$work" "$baseline" <<'PY' || audit_rc=$?
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from docs.helpers.acceptance_test_gate import read
from docs.helpers.release_ci_summary import check_focus

work, baseline = map(Path, sys.argv[1:])
root = Path.cwd()
runs = ["TARGET1", "TARGET2", "TARGET3", "REGRESSION"]
assert (work / "rc.log").read_text().splitlines() == ["CONTROL 1", *(f"{run} 0" for run in runs)]
control = read(work / "CONTROL.xml", root)
assert len(control) == 1
node, case = next(iter(control.items()))
assert node.split("::")[0].rsplit(".", 1)[-1] == "test_zapret2_management_linux"
assert node.split("::")[1:] == ["test_processes_compare_revision_inside_file_lock"]
assert case["outcome"] == "failure"
failure = ET.parse(work / "CONTROL.xml").find(".//testcase/failure")
assert failure is not None and "MULTITHREADED_FORK_BLOCKED" in failure.get("message", "")
print("CONTROL=PASS")
modules = {"test_managed": 36, "test_zapret2_management": 35, "test_zapret2_management_linux": 1}

def module(key):
    return key.split("::", 1)[0].rsplit(".", 1)[-1]

for run in runs:
    cases = read(work / (run + ".xml"), root)
    assert all(c["outcome"] == "passed" for c in cases.values()), run
    if run == "REGRESSION":
        assert Counter(map(module, cases)) == modules and node in cases
        regression = set(cases)
    else:
        assert set(cases) == {node}, run
    log = (work / (run + ".log")).read_text(errors="replace")
    for marker in ("DeprecationWarning", "PytestUnraisableExceptionWarning", "resource_tracker:",
                   "MULTITHREADED_FORK_BLOCKED", "Exception ignored in", "Traceback (most recent call last)"):
        assert marker not in log, (run, marker)
    print(run, "PASS", len(cases))

if baseline.is_file():
    combined = read(baseline, root)
    assert Counter(c["outcome"] for c in combined.values()) == {"passed": 5650, "skipped": 96}
    assert {key for key in combined if module(key) in modules} == regression
    for run in runs:
        result = check_focus(combined, root, [work / (run + ".xml")])
        assert result["ok"], result
    print("BASELINE_CI=PASS MATCH=72/72")
else:
    print("BASELINE_CI=BLOCKED")
PY
printf 'AUDIT RC=%s\n' "$audit_rc"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
test "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id"
sha256sum "$work"/*.xml "$work"/*.log >"$work/evidence.sha256"
~~~

При отказе сохраните первый результат, RC и обезличенную причину по каждой фазе. Даже при RC=0 для AUDIT отсутствие базы означает частичную проверку. Не подгоняйте число примеров и не отключайте предупреждения. Убедитесь, что после выхода Python в госте нет оставшихся дочерних процессов `spawn_main`, `resource_tracker`, pytest или coverage. Сохраните локально исходный JUnit общей регрессии, результаты этой проверки и их контрольные суммы отдельно от временного каталога.

## D. Завершение и один отчёт

Выключите гостя при любом исходе. После сохранения результатов удалите только временные материалы задания. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM. Сохраните оверлей и входы до конца проверок ниже.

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

Опубликуйте в `docs/thinkcentre-updates` один обезличенный `docs/reports/<UTC>_p2-management-lock-spawn.md` при любом исходе. Укажите ID, полные SHA ТЗ, кандидата, родителя и отчёта общей регрессии, SHA-256 бандла, обоих tar, образа, кеша, базового и пяти новых JUnit и последовательного журнала. Укажите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, CONTROL, TARGET1–3, REGRESSION, BASELINE_CI, AUDIT, CLEANUP и SHUTDOWN. Для каждой группы приведите RC, длительность, число успешных, пропусков, ошибок, отказов и предупреждений. Отразите фактические HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, локальные пути, ключи версии и XML не публикуйте. Удалите временные диски после проверки. Реестр и следующее ТЗ обновит разработчик.
