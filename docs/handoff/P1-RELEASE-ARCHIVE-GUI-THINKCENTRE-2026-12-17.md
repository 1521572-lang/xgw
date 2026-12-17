# ThinkCentre · P1 · Подсказки GUI из принятого Linux-архива

Закройте оставшуюся фазу `PACKED_GUI` для архива `5709e261`. Для него уже прошли 6 целевых и 727 регрессионных проверок, две одинаковые сборки и установка во временный префикс. Прежний прогон остановился перед GUI из-за отсутствия Xvfb. Используйте один из тех же архивов и подготовьте X11 в одноразовой копии VM. Рабочий шлюз вне этого задания. [Отчёт об архиве](https://github.com/1521572-lang/xgw/blob/d6197f2c602c987052d8c416a59956a65b05995b/docs/reports/2026-12-17T0650Z_p1-release-archive-payload.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-gui-2026-12-17-294f2a28` |
| Предыдущий отчёт очереди | `d6197f2c602c987052d8c416a59956a65b05995b` |
| Предыдущее ТЗ сборки | `0809697dd84504c64f71e498e8cf9c1d9cb1d21f` |
| Кандидат с помощником | `294f2a28a32eded66e203fa427eac2a425200a1f` |
| Родитель и предок бандла | `236049233aaae85855ae458078d47b0af9b795ec` |
| Ветка бандла | `refs/heads/codex/release-archive-gui-20261217` |
| SHA-256 бандла | `a4159ff73007ed20fa7f86c73d12fe98917bab8011654decf7b9c4e25c446660` |
| SHA-256 candidate.tar | `2e2ad004990a1955263f9b3a8632dad5d64efb03a9115e5e6f4468728410020b` |
| SHA-256 списка изменённых путей | `e80268efa9ba7f3fd46113758bd98556cbb8c8795318bb24798dac12dc310cfc` |
| Исходный коммит Linux-архива | `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e` |
| SHA-256 принятого Linux-архива | `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников и готового архива

На хосте задайте полный `TASK_SHA` коммита публикации карточки, абсолютный `XGW_ACCEPTED_VM_IMAGE` и `PACKED_ARCHIVE`. Возьмите любую из двух сборок предыдущего прогона. Если оба файла утрачены, допускается сборка во временном каталоге по разделу C прежней карточки из дерева `5709e261`. Для него SHA-256 `candidate.tar` равен `71fe88b0f018a0e1a4da991c1c7a9a8814e4d4ebc7737e4c786cff9835d2daf9`. Примите архив только при совпадении с хешем из предыдущего отчёта. Если точные байты недоступны, укажите `ARCHIVE=BLOCKED` с фактической причиной. [ТЗ сборки](https://github.com/1521572-lang/xgw/blob/0809697dd84504c64f71e498e8cf9c1d9cb1d21f/docs/handoff/P1-RELEASE-ARCHIVE-PAYLOAD-THINKCENTRE-2026-12-17.md).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
archive=${PACKED_ARCHIVE:?Укажите принятый Linux-архив}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
[[ "$archive" = /* && -f "$archive" ]]
code=294f2a28a32eded66e203fa427eac2a425200a1f
parent=236049233aaae85855ae458078d47b0af9b795ec
report=d6197f2c602c987052d8c416a59956a65b05995b
ref=refs/heads/codex/release-archive-gui-20261217
card=docs/handoff/P1-RELEASE-ARCHIVE-GUI-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-release-archive-gui.bundle
pin_dir=$(mktemp -d /tmp/xgw-release-gui-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a4159ff73007ed20fa7f86c73d12fe98917bab8011654decf7b9c4e25c446660 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' e80268efa9ba7f3fd46113758bd98556cbb8c8795318bb24798dac12dc310cfc "$pin_dir/changed-files.txt" | sha256sum --strict -c -
test "$(cat "$pin_dir/changed-files.txt")" = docs/helpers/release_archive_gui.py
git diff --exit-code 5709e26133742f4f1f1cc59b257eb0d1c7e2f38e "$code" -- \
    tests/conftest.py tests/test_vpn_ui_dashboard.py tests/fixtures/gui/state-work.json
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 2e2ad004990a1955263f9b3a8632dad5d64efb03a9115e5e6f4468728410020b candidate.tar >"$pin_dir/sources.sha256"
printf '%s  %s\n' f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c "$archive" | sha256sum --strict -c -
cp -- "$archive" "$pin_dir/release.tar.gz"
printf '%s  %s\n' f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c release.tar.gz >>"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-gui.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Передайте `candidate.tar`, `release.tar.gz` и `sources.sha256` только измеримому гостю на отдельном диске только для чтения.

## B. Подготовка X11 в одноразовой копии

Проверьте наличие `xvfb-run`, `Xvfb`, `xauth` и `dbus-run-session`. Если их нет, загрузите только копию `noble-release-gui.qcow2` с временным сетевым адаптером. В гостевой консоли подтвердите `systemd-detect-virt --vm --quiet` и Ubuntu 24.04 amd64. Выполните в госте `sudo -n apt-get update` и `sudo -n apt-get install -y xvfb xauth dbus-x11 libxcb-cursor0 libxcb-xinerama0` с проверкой подписей штатными средствами APT. Сохраните коды команд и версии установленных пакетов. Выключите гостя одним `sudo -n systemctl poweroff`, дождитесь QEMU, проверьте копию через `qemu-img check` и запустите её без сетевого адаптера. Проверьте сумму принятого qcow2 на хосте. [Предыдущая приёмка с таким способом подготовки](https://github.com/1521572-lang/xgw/blob/d0f9a63408651b1e8fcb5d68cd90507a922da79c/docs/reports/2026-12-16T0637Z_p1-gui-packaged-tooltip-mouse-handoff.md).

Если X11 подготовить не удаётся, выполните раздел C в копии без адаптера. Помощник отдельно запускает четыре сценария подсказки статуса в режиме offscreen. Зафиксируйте фактическую причину, по которой не получены три результата X11.

## C. Прогон из временного префикса

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest и PyQt6, `XGW_INPUT_DIR` на каталог с диска входов. Ведите последовательный журнал с загрузки. Ожидаются отказ на неверной контрольной сумме и семь успешных сценариев без пропусков. Подтвердите импорт из временного префикса по строке `IMPORTS=INSTALLED_PREFIX` в каждом логе.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-release-gui.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
packages_rc=0
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log" || packages_rc=$?
printf 'PACKAGES RC=%s\n' "$packages_rc"
archive=$XGW_INPUT_DIR/release.tar.gz
check=f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c
printf -v wrong '%064d' 0
reject_rc=0
PYTHONPATH="$work/candidate" "$TEST_PY" -B -P -m docs.helpers.release_archive_gui \
    --archive "$archive" --sha256 "$wrong" --output "$work/rejected" \
    2>&1 | tee "$work/REJECT.log" || reject_rc=$?
test "$reject_rc" -eq 1
grep -Fqx 'PACKED_GUI=FAIL archive SHA-256 differs from the accepted report' "$work/REJECT.log"
test -z "$(ls -A -- "$work/rejected")"
printf 'REJECT=PASS\n'
gui_rc=0
PYTHONPATH="$work/candidate" "$TEST_PY" -B -P -m docs.helpers.release_archive_gui \
    --archive "$archive" --sha256 "$check" --output "$work/gui-results" \
    2>&1 | tee "$work/GUI.log" || gui_rc=$?
printf 'PACKED_GUI RC=%s\n' "$gui_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

`PACKED_DEGRADED` включает известные результаты, незавершённые проверки, пустую статистику и повреждённый список. Во всех сценариях проверяется очистка подсказки при устаревании или восстановлении статуса. `PACKED_MOUSE_HANDOFF` проверяет переход от F1 при наведении на ту же кнопку, другую кнопку и элемент без подсказки. Ожидаются `PACKED_DEGRADED=PASS CASES=4`, `PACKED_MOUSE_HANDOFF=PASS CASES=3` и `PACKED_GUI=PASS` с кодом 0. Код 77 означает, что одна из зависимостей X11 отсутствует и результаты offscreen при этом сохранены. Сохраните `GUI.log`, оба лога и JUnit из `gui-results`. Полный прошлый прогон и сборку повторять не требуется.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-gui.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-archive-gui.md` при любом исходе. Укажите SHA ТЗ, кандидата, его родителя и исходного коммита архива, SHA-256 бандла, `candidate.tar` и Linux-архива. Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `X11_SETUP`, `REJECT`, `ARCHIVE`, `PREFIX`, `PACKED_DEGRADED`, `PACKED_MOUSE_HANDOFF`, `PACKED_GUI`, `SHUTDOWN` и `APPLY=SKIPPED`. Для незавершённых фаз укажите первую недоступную зависимость или первый отказ.
