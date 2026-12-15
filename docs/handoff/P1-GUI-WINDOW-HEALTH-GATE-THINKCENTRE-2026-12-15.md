# ThinkCentre · P1 · Единая проверка готовности перед обновлением GUI

Flash, проверьте, что помощник рабочего обновления пользуется теми же условиями, что и предварительный снимок. В отдельной Ubuntu 24.04 VM моделируйте два случая с временным префиксом и заглушками служб. При неподключённом перехвате установка отклоняется до изменения файлов. Если после старта статус перезапуска неизвестен, выполняется точный откат. Затем сравните два чтения на ThinkCentre. На рабочем шлюзе зафиксируйте `APPLY=SKIPPED` при любом состоянии. [Принятые проверки снимка](https://github.com/1521572-lang/xgw/blob/7cee3fd57b3eaa7db0ffefb599faa4760993f33b/docs/reports/2026-12-15T1656Z_p1-gui-snapshot-capture-gate.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-window-health-gate-2026-12-15-c1b08d72` |
| Последний отчёт очереди | `7cee3fd57b3eaa7db0ffefb599faa4760993f33b` |
| Кандидат | `c1b08d723de70138bfec1b833fb6214a945b1143` |
| Родитель и предок бандла | `5c06ffa5e0dfc843d4ada010c34fc725ca2337a8` |
| Ветка бандла | `refs/heads/codex/gui-window-health-gate-20261215` |
| SHA-256 бандла | `0be19f630849fb0443f6eb163fc4389eb323c615cd2a6b76b864e29a106280bd` |
| SHA-256 window.tar | `cc0c94eea34548e171313a850d9c17f8e1a4261217c937d0ce255bf787b55c50` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходника

Укажите полный SHA коммита публикации этой карточки и абсолютный путь к принятому qcow2. Включите запись последовательной консоли с начала запуска VM. Передайте три tar и `sources.sha256` локальным диском гостю.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=c1b08d723de70138bfec1b833fb6214a945b1143
parent=5c06ffa5e0dfc843d4ada010c34fc725ca2337a8
report=7cee3fd57b3eaa7db0ffefb599faa4760993f33b
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
ref=refs/heads/codex/gui-window-health-gate-20261215
card=docs/handoff/P1-GUI-WINDOW-HEALTH-GATE-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-window-health-gate.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-health.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 0be19f630849fb0443f6eb163fc4389eb323c615cd2a6b76b864e29a106280bd "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/install_code_runtime.py docs/helpers/proton_code_live.py tests/test_proton_code_live.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive --format=tar -o "$pin_dir/window.tar" "$code" -- \
    src docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
printf '%s  %s\n' cc0c94eea34548e171313a850d9c17f8e1a4261217c937d0ce255bf787b55c50 "$pin_dir/window.tar" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum parent.tar candidate.tar window.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-window-health.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в отдельной VM

Выполните от обычного пользователя без сетевого адаптера. На родителе ожидаются два отказа новых сценариев, оба из-за отсутствия ожидаемого отклонения. Ошибка импорта или сбой фикстуры воспроизведением не считаются. На кандидате ждём `SNAPSHOT=44` и `WINDOW=52`. Проверьте, что первый сценарий оставляет прежний манифест и не вызывает даже заглушку systemctl, а второй подтверждает `ROLLBACK=PASS`, исходные байты, время файла и порядок запуска, остановки, повторного запуска. Проверьте три граничных случая отметки времени перед запуском. Рабочий шлюз для этой фазы не используется.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-window-health.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in parent candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
cp "$work/candidate/tests/test_proton_code_live.py" "$work/parent/tests/"
run_suite() (
    phase=$1
    tree=$2
    shift 2
    cd "$work/$tree"
    timeout -k 15s 12m env PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -ra --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
parent_rc=0
run_suite PARENT parent tests/test_proton_code_live.py \
    -k requires_the_same_health_as_preflight || parent_rc=$?
printf 'PARENT RC=%s\n' "$parent_rc"
run_suite SNAPSHOT candidate tests/test_install_code_runtime.py || printf 'SNAPSHOT RC=%s\n' "$?"
run_suite WINDOW candidate tests/test_proton_code_live.py tests/test_proton_code_backup.py || printf 'WINDOW RC=%s\n' "$?"
~~~

## C. Чтения ThinkCentre

После B заново сверьте хеш, распакуйте `window.tar` в отдельный пользовательский каталог и сравните предварительный снимок и проверку из помощника рабочего обновления. Команда Python вызывает только `healthy_status` и не запускает установку. Снимки читаются раздельно, поэтому при переходе состояния запишите оба результата и не считайте расхождение дефектом без воспроизведения на одном снимке в VM. Сохраняйте в отчёте только поля помощников, без сырого статуса и частных путей.

~~~bash
set -euo pipefail
umask 077
host=$(mktemp -d /var/tmp/xgw-window-health-host.XXXXXXXX)
printf '%s  %s\n' cc0c94eea34548e171313a850d9c17f8e1a4261217c937d0ce255bf787b55c50 "$pin_dir/window.tar" | sha256sum --strict -c -
tar -xf "$pin_dir/window.tar" -C "$host"
host_env=(env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH="$host:$host/src" /usr/bin/python3 -B -P)
snapshot_rc=0
"${host_env[@]}" -m docs.helpers.install_code_runtime gui-snapshot \
    >"$host/SNAPSHOT.json" 2>"$host/SNAPSHOT.stderr" || snapshot_rc=$?
printf 'SNAPSHOT_HOST RC=%s\n' "$snapshot_rc"
window_rc=0
"${host_env[@]}" - >"$host/WINDOW-HEALTH.log" 2>"$host/WINDOW-HEALTH.stderr" <<'PYTHON' || window_rc=$?
from pathlib import Path
import time

from docs.helpers import proton_code_live as window

try:
    window.healthy_status(Path("/"), not_before=time.time() - 180)
except (window.live.WindowError, OSError, ValueError):
    print("WINDOW_HEALTH=UNREADY")
    raise SystemExit(1) from None
print("WINDOW_HEALTH=READY")
PYTHON
printf 'WINDOW_HEALTH RC=%s\n' "$window_rc"
printf 'APPLY=SKIPPED\n'
~~~

## D. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff` и дождитесь процесса тем же Bash, который запустил QEMU. При превышении 120 с сохраните последовательный журнал и укажите тайм-аут. После завершения выполните:

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-window-health.qcow2"     2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG"     --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc"     | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-window-health-gate.md` с SHA карточки и кандидата, SHA-256 бандла и window.tar, итогами `PIN`, `IMAGE`, `PACKAGES`, `PARENT`, `SNAPSHOT`, `WINDOW`, двумя чтениями `HOST`, `APPLY` и `SHUTDOWN`.
