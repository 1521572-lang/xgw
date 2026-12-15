# ThinkCentre · P1 · Повторная проверка готовности после HTTPS перед обновлением GUI

Flash, проверьте, как помощник обновления реагирует на переход `HEALTHY → DEGRADED` во время успешной контрольной HTTPS-пробы. В отдельной Ubuntu 24.04 VM смоделируйте смену снимка до записи файлов и после старта новой версии. Затем сравните доступные чтения на ThinkCentre. На рабочем шлюзе зафиксируйте `APPLY=SKIPPED` при любом состоянии. [Принятая проверка готовности](https://github.com/1521572-lang/xgw/blob/b9f9c7b82a30560b84e26ffe2e06a91095abcd51/docs/reports/2026-12-15T1715Z_p1-gui-window-health-gate.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-window-health-after-https-2026-12-15-cc758401` |
| Последний отчёт очереди | `b9f9c7b82a30560b84e26ffe2e06a91095abcd51` |
| Кандидат | `cc758401f1842d2e5e6292be822a7adff1359217` |
| Родитель и предок бандла | `273390107e8b226a7332705dad0464c6a1f0884c` |
| Ветка бандла | `refs/heads/codex/gui-window-health-after-https-20261215` |
| SHA-256 бандла | `8740d88d54e4558985e7abdfed8b0640c23ad3633b5973857a298be71ad21eab` |
| SHA-256 window.tar | `9cfa80507c7119614fd92a0c2d360cf77de02a6306d8c9879885babdbc788c1b` |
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
code=cc758401f1842d2e5e6292be822a7adff1359217
parent=273390107e8b226a7332705dad0464c6a1f0884c
report=b9f9c7b82a30560b84e26ffe2e06a91095abcd51
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
ref=refs/heads/codex/gui-window-health-after-https-20261215
card=docs/handoff/P1-GUI-WINDOW-HEALTH-AFTER-HTTPS-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-gui-window-health-after-https.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-health-after-https.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 8740d88d54e4558985e7abdfed8b0640c23ad3633b5973857a298be71ad21eab "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/proton_code_live.py tests/test_proton_code_live.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive --format=tar -o "$pin_dir/window.tar" "$code" -- \
    src docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
printf '%s  %s\n' 9cfa80507c7119614fd92a0c2d360cf77de02a6306d8c9879885babdbc788c1b "$pin_dir/window.tar" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum parent.tar candidate.tar window.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-window-health-after-https.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в отдельной VM

Выполните от обычного пользователя без сетевого адаптера. На родителе ожидаются два отказа: оба сценария завершаются установкой вместо ожидаемого отклонения. Ошибка импорта или сбой фикстуры воспроизведением не считаются. На кандидате ждём `SNAPSHOT=44` и `WINDOW=54`. Если шлюз переходит в `DEGRADED` во время успешной пробы до установки, помощник отклоняет обновление с `XGW_STATUS_UNREADY`, оставляет прежний манифест и не вызывает заглушку systemctl. Такой же переход во время пробы после старта даёт `XGW_STATUS_UNREADY` и `ROLLBACK=PASS`. Сверьте исходные байты, время файла и порядок запуска, остановки, повторного запуска. Обычная успешная установка и прежние сценарии отката проходят в полной группе.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-window-health-after-https.XXXXXXXX)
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
    -k rechecks_health_after_https || parent_rc=$?
printf 'PARENT RC=%s\n' "$parent_rc"
run_suite SNAPSHOT candidate tests/test_install_code_runtime.py || printf 'SNAPSHOT RC=%s\n' "$?"
run_suite WINDOW candidate tests/test_proton_code_live.py tests/test_proton_code_backup.py || printf 'WINDOW RC=%s\n' "$?"
~~~

## C. Чтения ThinkCentre

После B заново сверьте хеш, распакуйте `window.tar` в отдельный пользовательский каталог и сравните предварительный снимок и проверку из помощника рабочего обновления. Команда Python вызывает только `healthy_status` и не запускает установку. Снимки читаются раздельно, поэтому при переходе состояния запишите оба результата и не считайте расхождение дефектом без воспроизведения на одном снимке в VM. Сохраняйте в отчёте только поля помощников, без сырого статуса и частных путей.

~~~bash
set -euo pipefail
umask 077
host=$(mktemp -d /var/tmp/xgw-window-health-after-https-host.XXXXXXXX)
printf '%s  %s\n' 9cfa80507c7119614fd92a0c2d360cf77de02a6306d8c9879885babdbc788c1b "$pin_dir/window.tar" | sha256sum --strict -c -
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
qemu-img check -f qcow2 "$pin_dir/noble-window-health-after-https.qcow2"     2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG"     --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc"     | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-gui-window-health-after-https.md` с SHA карточки и кандидата, SHA-256 бандла и window.tar, итогами `PIN`, `IMAGE`, `PACKAGES`, `PARENT`, `SNAPSHOT`, `WINDOW`, двумя чтениями `HOST`, `APPLY` и `SHUTDOWN`.
