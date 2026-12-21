# ThinkCentre · P1 · Повторная сверка systemd перед рабочим обновлением

Flash, по [отчёту системной репетиции](https://github.com/1521572-lang/xgw/blob/cda4a0ff4c31610159e2e59b9af8fa7d2a0e1725/docs/reports/2026-12-21T0005Z_p1-youtube-selective-system.md) обновление и откат `12868960…` приняты в VM. В последнем чтении на ThinkCentre `snapshot.ready=true` при `SYSTEMD_RELOAD_PENDING` у пяти из пяти проверенных юнитов. Нужно различать здоровье шлюза и результат всех запрошенных проверок. Проверьте новый режим помощника на фикстурах и в одноразовой Ubuntu 24.04 VM. Для разработки изменены только помощник и тесты. Сборку и принятую репетицию установки не повторять.

**Рабочая машина исключена из проверки systemd.** На хосте выполняются только подготовка тестового клона и дисков, запуск и проверка VM, сбор отчёта. Никаких команд systemd, sudo и обращений к рабочим службам, панели, настройкам, логам или трафику хоста. Все действия разделов B и C выполняются исключительно в госте без сетевого адаптера. Запускать XGW и ядра не нужно. `HOST_RELOAD=SKIPPED` и `APPLY=SKIPPED`. Даже успешный тест не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-systemd-readiness-recheck-2026-12-21-01ff4be9` |
| Предыдущий отчёт | `cda4a0ff4c31610159e2e59b9af8fa7d2a0e1725` |
| Предыдущее ТЗ | `f1c32be538c12f43ce6621a605b8839b7428cde8` |
| Кандидат | `01ff4be903de2e0a05e79898e46d8bd4ffba8fdc` |
| Родитель и предок бандла | `1b08c49c77ef3680c0c64b9ef42a7ba181878669` |
| Ветка бандла | `refs/heads/codex/systemd-readiness-recheck-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p1-systemd-readiness-recheck.bundle` |
| SHA-256 бандла | `cae245687af727e4666e0a66bf56a03d58eaca559167421103ff97c864d849cc` |
| SHA-256 candidate.tar | `f7013d24d0a9d1b75be7bda94406d6c01784bf5b596ba927b3292ef38f7ac25c` |
| SHA-256 parent.tar | `4d2124e5c841f8c3da91cb593d32751f6ab2b196aeb15a2ba373ecafc050e4ed` |
| Принятый архив на будущее окно | `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |

## A. Закрепление на хосте

В тестовом клоне задайте полный `TASK_SHA` по NEXT_STEP и абсолютный `XGW_NOBLE_IMAGE`. Создайте новый дочерний образ. Используйте тот же набор инструментов Python и pytest, что в [приёмке помощника](../reports/2026-12-19T1248Z_p1-gui-session-desktop-readiness.md). Входы передайте на отдельном диске с `readonly=on`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
code=01ff4be903de2e0a05e79898e46d8bd4ffba8fdc
parent=1b08c49c77ef3680c0c64b9ef42a7ba181878669
report=cda4a0ff4c31610159e2e59b9af8fa7d2a0e1725
ref=refs/heads/codex/systemd-readiness-recheck-20261221
card=docs/handoff/P1-SYSTEMD-READINESS-RECHECK-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p1-systemd-readiness-recheck.bundle
pin=$(mktemp -d /var/tmp/xgw-systemd-recheck.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor f1c32be538c12f43ce6621a605b8839b7428cde8 "$report"
git merge-base --is-ancestor "$report" "$task"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T0005Z_p1-youtube-selective-system.md)" = "$report"
git show f1c32be538c12f43ce6621a605b8839b7428cde8:docs/handoff/artifacts/xgw-p1-youtube-selective-system.bundle | sha256sum | grep -Fx 'da57f2ca0f589c3f99578596394adb74b37d7ee58358aa08525ebc1771393719  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' cae245687af727e4666e0a66bf56a03d58eaca559167421103ff97c864d849cc "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/release_archive_window_readiness.py tests/test_release_systemd_recheck.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
printf '%s  %s\n' f7013d24d0a9d1b75be7bda94406d6c01784bf5b596ba927b3292ef38f7ac25c candidate.tar \
    4d2124e5c841f8c3da91cb593d32751f6ab2b196aeb15a2ba373ecafc050e4ed parent.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$XGW_NOBLE_IMAGE" "$pin/system.qcow2"
printf 'PIN=PASS IMAGE=PASS INPUT_DIR=%s\n' "$pin/input"
~~~

## B. Контракты в одноразовом госте

Запустите измерительный гость с `-nic none`, смонтируйте входы с `ro,noatime`. Задайте `TEST_PY` и `XGW_INPUT_DIR`. В госте используйте обычного пользователя. Запускайте группы независимо, сохраните JUnit и RC каждой.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
work=$(mktemp -d /var/tmp/xgw-systemd-recheck.XXXXXXXX)
for tree in candidate parent; do
    mkdir "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest | tee "$work/PACKAGES.log"
export work TEST_PY XGW_INPUT_DIR
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
(
    cd "$work/parent"
    "$TEST_PY" -B -P -m docs.helpers.release_archive_window_readiness --help >"$work/parent-help"
    if grep -Fq -- '--systemd-recheck' "$work/parent-help"; then exit 1; fi
)
"$TEST_PY" -B -P -m docs.helpers.release_archive_window_readiness --help >"$work/candidate-help"
grep -F -- '--systemd-recheck' "$work/candidate-help"
run_readiness_group() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
    return "$rc"
}
target_rc=0
legacy_rc=0
regression_rc=0
run_readiness_group TARGET tests/test_release_systemd_recheck.py || target_rc=$?
run_readiness_group LEGACY tests/test_release_archive_window_readiness.py || legacy_rc=$?
run_readiness_group REGRESSION tests/test_install_code_readiness.py \
    tests/test_install_code_runtime.py tests/test_zapret2_bundle.py || regression_rc=$?
~~~

Ожидаются TARGET 18/18, LEGACY 53/53 и REGRESSION 95/95 без пропусков. Подтвердите неизменный JSON без нового флага, два чтения по пять юнитов вокруг снимка с новым флагом и проверку процесса по обе стороны. При одинаковом количестве и разных именах ожидается `CHANGED`. Появление и исчезновение признака внутри одного чтения сохраняют блокировку. Недоступные свойства дают `UNCONFIRMED`. При пропущенной проверке сеанса без других причин итог `INCOMPLETE`. Не публикуйте приватные значения.

## C. Признак перечитывания на тестовых юнитах в госте

Из каталога `$work/candidate` после раздела B запустите блок отдельным сценарием Bash с сохранёнными переменными окружения. Только внутри той же одноразовой VM проверьте, как помощник отражает состояние менеджера systemd при неизменных байтах файлов. Используются четыре временных файла и пять экземпляров с `/usr/bin/sleep`. Пакет XGW в госте отсутствует. При любой ошибке предварительных условий остановите фазу. При наличии чужих юнитов ничего не заменяйте. Перед запуском исключите общие с хостом системные каталоги. Удалите только созданные этим сценарием файлы. Никаких изменений рабочего systemd.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "$PWD" = "${work:?}/candidate" && -x "${TEST_PY:?}" ]]
[[ "$(findmnt -n -o OPTIONS --target "${XGW_INPUT_DIR:?}")" =~ (^|,)ro(,|$) ]]
export PYTHONPATH=.:src:tests
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
[[ "$(findmnt -n -o TARGET --target /etc/systemd/system)" = / ]]
systemctl --no-pager --no-legend list-unit-files >"$work/units-before"
if grep -Eq '^xgw[.@-]' "$work/units-before"; then exit 1; fi
unit_files=(xgw.service xgw-net.service xgw-core.service xgw-core-recover@.service)
units=(xgw.service xgw-net.service xgw-core.service xgw-core-recover@xray.service xgw-core-recover@sing-box.service)
for name in "${unit_files[@]}"; do
    [[ ! -e "/etc/systemd/system/$name" && ! -L "/etc/systemd/system/$name" ]]
done
cat >"$work/fixture.service" <<'UNIT'
[Unit]
Description=Disposable readiness fixture
[Service]
Type=exec
ExecStart=/usr/bin/sleep infinity
UNIT
cat >"$work/observe.py" <<'PY'
import os
import sys
import time
from pathlib import Path
from unittest.mock import patch

from docs.helpers import release_archive_window_readiness as check

assert os.geteuid() != 0
phase = sys.argv[1]
root = Path(sys.argv[2])
def snapshot(_):
    return {"updated": time.time(), "state": "HEALTHY", "daemon": True,
            "pending_restart": False, "xray": {"ok": True},
            "capture": {"mode": "on", "lifecycle": "connected"},
            "members": [{"alive": True}] * 5}

# Only systemd properties and daemon identity are real. No actual gateway is queried.
with (
    patch.object(check.files, "readiness", return_value={"state": "BASELINE"}),
    patch.object(check.files, "registered_units", return_value={
        "missing": [], "modified": [], "differences": {"installed_unreadable": []}}),
    patch.object(check.files, "release_bundle_status", return_value={"source": "VALID", "target": "MATCH"}),
    patch.object(check.runtime, "read_snapshot", side_effect=snapshot),
    patch.object(check, "desktop_entrypoints", return_value={"launcher": "MATCH", "desktop_file": "MATCH"}),
    patch.object(check, "session_desktop_entrypoint", return_value={"state": "MATCH"}),
):
    data = check.assess(root, root, root, inspect_systemd=True, recheck_systemd=True,
                        inspect_unit_directives=True, inspect_desktop_entrypoints=True,
                        desktop_data_dirs=(root,))
pair = data["systemd_recheck"]
window = data["window_check"]
print(phase, pair["pending_before"], pair["pending_after"], pair["state"],
      window["state"], data["blocked_by"], flush=True)
assert data["snapshot"]["ready"] and data["daemon_snapshot"] == "current"
assert pair["state"] == "STABLE" and not pair["changed_units"]
assert pair["pending_before"] == pair["pending_after"]
pending = phase == "PENDING"
assert pair["pending_before"] == (5 if pending else 0)
assert data["blocked_by"] == (["SYSTEMD_RELOAD_PENDING"] if pending else [])
assert window["reload_pending_only"] is pending
assert window["state"] == ("BLOCKED" if pending else "CHECKS_PASSED")
PY
(
    set -euo pipefail
    created=()
    cleanup_fixture_units() {
        local file
        if (( ${#created[@]} )); then
            sudo -n systemctl stop "${units[@]}" || true
            for file in "${created[@]}"; do sudo -n rm -- "$file"; done
            sudo -n systemctl daemon-reload
        fi
    }
    trap cleanup_fixture_units EXIT
    for name in "${unit_files[@]}"; do
        file="/etc/systemd/system/$name"
        sudo -n install -m 0644 -- "$work/fixture.service" "$file"
        created+=("$file")
    done
    sudo -n systemctl daemon-reload
    sudo -n systemctl start "${units[@]}"
    sha256sum -- "${created[@]}" >"$work/unit-bytes"
    for phase in INITIAL PENDING RELOADED; do
        if [[ "$phase" = PENDING ]]; then
            sleep 2
            sudo -n touch -- "${created[@]}"
        elif [[ "$phase" = RELOADED ]]; then
            sudo -n systemctl daemon-reload
        fi
        sha256sum --strict -c -- "$work/unit-bytes" >/dev/null
        for name in "${units[@]}"; do
            systemctl is-active --quiet "$name"
            systemctl show "$name" -p MainPID -p InvocationID -p NRestarts
        done >"$work/identity-$phase"
        cmp -- "$work/identity-INITIAL" "$work/identity-$phase"
        "$TEST_PY" -B -P "$work/observe.py" "$phase" "$work"
    done
) >"$work/FIXTURE.log" 2>&1
cat "$work/FIXTURE.log"
~~~

Выполняйте блок с `set -euo pipefail` отдельным сценарием и сохраните его код снаружи. Если фаза прервана, всё равно выполните завершение гостя. Ожидается `INITIAL` 0/0, `PENDING` 5/5 с `BLOCKED` даже при здоровой фикстуре и `RELOADED` 0/0. В каждой паре показания стабильны. Сравните идентичность процессов, счётчики перезапусков и хеши файлов. После очистки проверьте отсутствие четырёх тестовых файлов и пяти запущенных экземпляров. Если при смене времени модификации флаг не появился, укажите версию systemd и фактический результат. Не меняйте способ воспроизведения для получения PASS. Эта модель не устанавливает причину флага на ThinkCentre.

## D. Завершение и отчёт

Сохраните JUnit, логи и код каждой фазы. До и после выключения сверьте входы. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/system.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
~~~

Опубликуйте в `docs/thinkcentre-updates` один обезличенный `docs/reports/<UTC>_p1-systemd-readiness-recheck.md`. Укажите полные SHA ТЗ, предыдущего отчёта, кандидата, родителя и SHA-256 бандла и обоих tar. Отразите `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `LEGACY`, `REGRESSION`, `INITIAL`, `PENDING`, `RELOADED`, `IDENTITY`, `CLEANUP` и `SHUTDOWN`, причины всех пропусков и ошибок. Обязательно `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`. В отчёт выносите только агрегаты и классификации. Не публикуйте локальные пути, идентификаторы процессов, содержимое файлов и журналы. Удалите созданные временные диски после сохранения результатов.
