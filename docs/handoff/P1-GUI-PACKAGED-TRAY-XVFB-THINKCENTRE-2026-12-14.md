# ThinkCentre · P1 · Проверка трея из принятого GUI-пакета в Xvfb

Flash, из принятого Linux-архива `06fbbf65` проверьте регистрацию временного значка, открытие панели быстрых действий средним щелчком и закрытие клавишей Esc. В прежней репетиции архива фаза трея была заблокирована отсутствием области уведомлений. Новый помощник поднимает собственные Xvfb и шину D-Bus, запускает trayer и передаёт ввод только в созданную сессию. [Предыдущая репетиция пакета](https://github.com/1521572-lang/xgw/blob/b959523cb65b3b58274420f203ea4570c2bb66f7/docs/reports/2026-12-14T0612Z_p1-gui-release-degraded.md) · [Руководство Xvfb](https://manpages.ubuntu.com/manpages/noble/man1/xvfb-run.1.html) · [Руководство trayer](https://manpages.ubuntu.com/manpages/noble/man1/trayer.1.html).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-tray-xvfb-2026-12-14-83242d2f` |
| Кандидат, помощник стенда | `83242d2fccf28303aaf040f28d8c1b22f04a0759` |
| Родитель и предок бандла | `1a3a25d8d116a96d3ad3a4f3bcda8a62252b3b45` |
| Ветка бандла | `refs/heads/test/p1-gui-packaged-tray-xvfb-20261214` |
| SHA-256 бандла | `fe4976ad0a66cdfc6951b8e249ed12d5964eb31d665343a688af5d9b52577be3` |
| Последний отчёт очереди | `8eaca22f7424d9b1dd5dfe4ae418b0ea4595c80a` |
| Принимаемый архив GUI | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| SHA-256 архива GUI | `2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273` |
| Исходная установка для возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA, абсолютные XGW_ACCEPTED_VM_IMAGE и XGW_ACCEPTED_GUI_ARCHIVE. Если архив отсутствует в локальном кеше, воспроизведите прежнюю сборку на закреплённой ревизии и сверьте хеш. Передайте все три архива и манифест локальным диском в одноразовую Noble VM. [ТЗ принятого GUI-пакета](https://github.com/1521572-lang/xgw/blob/f34e874eae815bb312aadc383b922663c8009e96/docs/handoff/P1-GUI-RELEASE-DEGRADED-THINKCENTRE-2026-12-14.md).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
gui_archive=${XGW_ACCEPTED_GUI_ARCHIVE:?Укажите принятый архив GUI}
[[ "$image" = /* && -f "$image" && "$gui_archive" = /* && -f "$gui_archive" ]]
code=83242d2fccf28303aaf040f28d8c1b22f04a0759
parent=1a3a25d8d116a96d3ad3a4f3bcda8a62252b3b45
report=8eaca22f7424d9b1dd5dfe4ae418b0ea4595c80a
ref=refs/heads/test/p1-gui-packaged-tray-xvfb-20261214
card=docs/handoff/P1-GUI-PACKAGED-TRAY-XVFB-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-packaged-tray-xvfb.bundle
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-tray-xvfb-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report" "$baseline"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' fe4976ad0a66cdfc6951b8e249ed12d5964eb31d665343a688af5d9b52577be3 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py \
    tests/test_gui_dashboard_prefix.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "$baseline"
printf '%s  %s\n' 2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273 \
    "$gui_archive" | sha256sum --strict -c -
install -m 0600 -- "$gui_archive" "$pin_dir/accepted-gui.tar.gz"
(cd "$pin_dir" && sha256sum candidate.tar installed-base.tar accepted-gui.tar.gz >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-tray-xvfb.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Стенд в Noble VM

На одноразовой копии требуются PyQt6, модуль QtSvg и X11-инструменты `xvfb`, `xauth`, `dbus-daemon`, `trayer` и `xdotool`. Если их нет, установите эти пакеты из подписанных репозиториев Ubuntu только внутри одноразовой копии, затем выключите её и запустите без сетевого адаптера. Запишите версии пакетов. Тесты запускаются обычным пользователем при единственном интерфейсе lo. Для HELPER ожидаются 12 проверок. PACKED должен подтвердить WAN и переходы состояния на фикстуре, затем реальные события X11 и точный возврат временного префикса.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-tray-xvfb.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' 2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273 \
    "$XGW_INPUT_DIR/accepted-gui.tar.gz" | sha256sum --strict -c -
mkdir -m 700 -- "$work/candidate" "$work/installed-base" "$work/unpacked" \
    "$work/home" "$work/tmp" "$work/runtime" "$work/root"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xf "$XGW_INPUT_DIR/installed-base.tar" -C "$work/installed-base"
"$TEST_PY" -B - "$XGW_INPUT_DIR/accepted-gui.tar.gz" "$work/unpacked" <<'PY'
import sys
import tarfile

with tarfile.open(sys.argv[1]) as archive:
    archive.extractall(sys.argv[2], filter="data")
PY
test -d "$work/unpacked/xgw"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh
run() {
    local phase=$1 rc=0
    shift
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen "$@" \
        >"$work/$phase.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run HELPER timeout -k 10s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q --junitxml="$work/HELPER.xml" tests/test_gui_dashboard_prefix.py
run TRAY_CONTRACTS timeout -k 10s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q --junitxml="$work/TRAY_CONTRACTS.xml" tests/test_tray.py
run PACKED timeout -k 15s 12m "$TEST_PY" -B -P -m docs.helpers.gui_dashboard_prefix \
    "$work/installed-base" --source "$work/unpacked/xgw" --fixture-wan --fixture-status --tray-auto
~~~

Для PACKED нужны `MANIFEST=MATCH FILES=635`, `TRAY_ICON=DOCKED`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0` и `RESTORE=PASS`. Зафиксируйте отдельные коды фаз, если запуск X11 или регистрация значка не подтвердились. Домашний каталог, X11 и шина принадлежат стенду. Для рабочего стола и установки действует отдельное окно.

## C. Отчёт

После выключения VM повторно сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте `docs/reports/<UTC>_p1-gui-packaged-tray-xvfb.md` с SHA карточки, кандидата, родителя и предыдущего отчёта, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, HELPER, TRAY_CONTRACTS, PACKED, регистрацию, события и возврат. Рабочие службы, конфигурации и desktop-сессия в стенде не участвуют.
