# ThinkCentre · P1 · Один экземпляр GUI при одновременном запуске

Flash, проверьте одновременные запуски `xgw gui` из отдельной Ubuntu 24.04 VM. Перед доработкой второй процесс после неудачного `listen()` мог удалить действующий локальный сокет. Теперь проверка сокета и повторный bind проходят под общей блокировкой. Если окно уже открыто, CLI передаёт ему команду показа и выходит с 0. Если занять сокет и обратиться к окну невозможно, CLI возвращает 2, чтобы сработал переход в браузер. Проверка предыдущего пакета на средний щелчок и Esc принята. [Документация Qt](https://doc.qt.io/qt-6/qlocalserver.html#removeServer) · [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/d697088f6f8c9276eb00ce275793f9f95e5ad906/docs/reports/2026-12-14T1726Z_p1-gui-packaged-tray-xvfb.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-single-instance-startup-2026-12-14-78432813` |
| Кандидат | `7843281366019e59c0cfcef4074d6112cd1e49e7` |
| Родитель и предок бандла | `b1f53ea9de179d1a3b1c8db0e12f06b79dd6b89f` |
| Ветка бандла | `refs/heads/test/p1-gui-single-instance-startup-20261214` |
| SHA-256 бандла | `22899268b9258d6894d62b85ed9f08816795dd0775da0e17728f70710efe4d35` |
| Последний отчёт очереди | `d697088f6f8c9276eb00ce275793f9f95e5ad906` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте оба tar и `sources.sha256` локальным диском в одноразовую копию принятого образа. Сверьте исходный qcow2 ещё раз после выключения копии.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=7843281366019e59c0cfcef4074d6112cd1e49e7
parent=b1f53ea9de179d1a3b1c8db0e12f06b79dd6b89f
report=d697088f6f8c9276eb00ce275793f9f95e5ad906
ref=refs/heads/test/p1-gui-single-instance-startup-20261214
card=docs/handoff/P1-GUI-SINGLE-INSTANCE-STARTUP-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-single-instance-startup.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-ipc-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 22899268b9258d6894d62b85ed9f08816795dd0775da0e17728f70710efe4d35 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' src/xgw/gui/app.py tests/test_gui_qt.py vpn_ui/main_xgw.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-ipc.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Запускайте команды от обычного пользователя без сетевого адаптера. Для Qt нужны PyQt6 и QtSvg, для X11 — Xvfb, xauth, trayer, xdotool и рабочий плагин xcb. При отсутствии пакетов установите их из подписанных репозиториев Ubuntu в одноразовой копии и после выключения загрузите её без адаптера. Зафиксируйте версии Python, pytest, PyQt6, Qt и X11-пакетов. На родительском коде выполните только один новый тест из файла кандидата. Ожидается падение на `assert not second.listen(...)` с TRUE от старого `listen`. Код pytest 1 вместе с таким сообщением означает, что гонка воспроизведена.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-ipc.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/parent" "$work/home" "$work/tmp" "$work/runtime" "$work/root"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
(cd "$work/candidate" && bash docs/helpers/noble_vm_baseline.sh)
run() (
    phase=$1 checkout=$2
    shift 2
    cd "$checkout"
    timeout --kill-after=10s 12m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        "$TEST_PY" -B -m pytest -ra --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
cp -- "$work/candidate/tests/test_gui_qt.py" "$work/parent/tests/test_gui_qt.py"
baseline_rc=0
run BASELINE "$work/parent" tests/test_gui_qt.py::test_live_gui_socket_survives_startup_collision || baseline_rc=$?
test "$baseline_rc" -eq 1
grep -F 'assert not second.listen' "$work/BASELINE.log"
grep -F 'assert not True' "$work/BASELINE.log"
printf 'BASELINE=REPRODUCED\n'
run IPC "$work/candidate" tests/test_gui_qt.py -k 'startup_collision or stale_socket or socket_path or second_start or new_version_replaces or launcher_default'
run BUILTIN "$work/candidate" tests/test_gui_qt.py
run PROTON "$work/candidate" tests/test_vpn_ui_window.py
run TRAY "$work/candidate" tests/test_tray.py
~~~

`IPC` должен дать шесть PASS без пропусков. Строки `BUILTIN`, `PROTON`, `TRAY` запускать отдельными процессами pytest, зафиксировать полные итоги JUnit.

## C. Два реальных сценария запуска в Xvfb

В том же гостевом терминале выполните следующий блок. Для каждого варианта проверяются четыре наложившихся запуска. Три процесса должны выйти с 0. У оставшегося процесса должно быть видно ровно одно окно. При следующем вызове сохраняются PID владельца и X11 Window ID.

~~~bash
cd "$work/candidate"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
    XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src \
    QT_QPA_PLATFORM=xcb timeout --kill-after=5s 90s xvfb-run -a -s '-screen 0 1280x800x24' \
    "$TEST_PY" -B - <<'PY'
import os
import subprocess
import sys
import time

for name, options in (("builtin", ["--builtin"]), ("proton", [])):
    env = {**os.environ, "XGW_GUI_INSTANCE": f"xgw-ipc-{name}-{os.getpid()}"}
    command = [sys.executable, "-B", "-m", "xgw", "gui", *options]
    with open(f"../X11-{name}.log", "w", encoding="utf-8") as log:
        children = [
            subprocess.Popen(command, env=env, stdout=log, stderr=log)
            for _ in range(4)
        ]
        try:
            deadline = time.monotonic() + 20
            visible = []
            while time.monotonic() < deadline:
                codes = [child.poll() for child in children]
                assert all(code in (None, 0) for code in codes), (name, codes)
                if codes.count(None) == 1:
                    owner = children[codes.index(None)]
                    query = ["xdotool", "search", "--onlyvisible", "--pid", str(owner.pid)]
                    windows = subprocess.run(query, capture_output=True, text=True, timeout=3)
                    visible = windows.stdout.split()
                    if windows.returncode == 0 and visible:
                        break
                time.sleep(0.1)
            assert len(visible) == 1, (name, visible)
            subprocess.run(command, env=env, stdout=log, stderr=log, check=True, timeout=8)
            assert owner.poll() is None, name
            assert subprocess.check_output(query, text=True, timeout=3).split() == visible
            print(f"X11_{name.upper()}=PASS OWNER={owner.pid} WINDOW={visible[0]}", flush=True)
        finally:
            for child in children:
                if child.poll() is None:
                    child.terminate()
            for child in children:
                try:
                    child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=3)
PY
~~~

Проверьте обычный левый клик в ещё одной приватной Xvfb-сессии с trayer и своей шиной D-Bus. Возьмите получение геометрии значка из `docs/helpers/gui_dashboard_session.py`, отправьте `xdotool click 1` и оставьте реальные `TrayApp.clicked`, `TrayApp.do` и `tray.open_window`. Для `xgw tray --run` запишите фиктивные порт и токен в приватный `$HOME/.config/xgw/tray.json`. Создайте исполняемый лаунчер `$XGW_ROOT/usr/local/bin/xgw`, который запускает `-B -m xgw "$@"` в отдельном дочернем процессе с абсолютным путём к `TEST_PY` и `PYTHONPATH` кандидата. Лаунчер пишет PID дочернего процесса, дожидается его завершения и записывает и возвращает его код выхода. Первый клик из пустой сессии должен открыть окно. Повторный клик отправляйте после освобождения блокировки запуска трея. Проверьте `ACTIVATION=Trigger`, запись двух запусков лаунчера, выход второго PID с 0 и совпадение PID и Window ID у исходного окна. Отдельно укажите, если окружение заблокировало эту фазу.

## D. Отчёт

Сохраните отчёт `docs/reports/<UTC>_p1-gui-single-instance-startup.md` в `docs/thinkcentre-updates`. Запишите SHA карточки, кандидата, родителя и бандла, хеш образа до и после, итоги `BASELINE`, `IPC`, `BUILTIN`, `PROTON`, `TRAY`, `X11_BUILTIN`, `X11_PROTON` и левого клика. При таймауте или невозможности запустить фазу приложите код выхода, последнюю строку, состояние процесса и статус `FAIL` или `BLOCKED`. Все запуски выполняются из временного checkout. Рабочие службы, `/opt/xgw` и рабочую desktop-сессию оставьте за пределами стенда.
