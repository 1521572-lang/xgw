# ThinkCentre · P2 · Занятость трея при смене демона

Flash, проверьте `GET /api/tray` при смене демона и настроек во время чтения ручного выбора сервера. Первый ответ сохраняет выбранный сервер и занятость того демона, с которого началось чтение. Следующий показывает новые настройки и занятость нового демона либо свободные кнопки, если экземпляра больше нет. [Принятый отчёт по WAN и заявкам панели](https://github.com/1521572-lang/xgw/blob/a5119cf6355b15b039709e27e43287f44a2a47d8/docs/reports/2026-12-13T1625Z_p2-panel-wan-daemon-state.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-tray-daemon-state-2026-12-13-62d8aebf` |
| Кандидат | `62d8aebfda3f8585836d6beca94ba02567dc131c` |
| Родитель и предок бандла | `c1d5b56b91ad4320596a321dfc5e7cc00cdb9305` |
| Принятый кандидат по WAN | `5bb9d86ee19fd1199fe4e764018508a8643d102a` |
| Ветка бандла | `refs/heads/test/p2-tray-daemon-state-20261213` |
| SHA-256 бандла | `fd10392ea46e139dd59f61b857e00507ed218374058f869545d98199c51e4c0a` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки и `XGW_ACCEPTED_VM_IMAGE` с абсолютным путём к принятому qcow2. После закрепления перенесите в гостя два архива и `sources.sha256`. Запустите производный диск без сетевого адаптера, например с `-nic none`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=62d8aebfda3f8585836d6beca94ba02567dc131c
parent=c1d5b56b91ad4320596a321dfc5e7cc00cdb9305
previous=5bb9d86ee19fd1199fe4e764018508a8643d102a
ref=refs/heads/test/p2-tray-daemon-state-20261213
card=docs/handoff/P2-TRAY-DAEMON-STATE-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-tray-daemon-state.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-tray-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' fd10392ea46e139dd59f61b857e00507ed218374058f869545d98199c51e4c0a \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github
expected=$(printf '%s\n' src/xgw/watch/panel.py tests/test_tray.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-tray-daemon-test.qcow2"
printf 'IMAGE=PASS\n'
~~~

В госте задайте `XGW_INPUT_DIR` с абсолютным путём к переданным файлам и `TEST_PY` из принятой среды Python 3.12 с pytest и PyQt6/QtSvg. Локальный HTTP работает через loopback. Каждая группа запускается в своём процессе и временном окружении.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?Укажите абсолютный путь к Python}" = /* && -x "$TEST_PY" ]]
[[ "${XGW_INPUT_DIR:?Укажите абсолютный путь к архивам}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-tray.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent; do
    mkdir "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"

run_suite() {
    local suite=$1 tree=$2 budget=$3 rc=0 envdir="$work/$1-env"
    shift 3
    mkdir -p -- "$envdir/home" "$envdir/tmp" "$envdir/runtime"
    (
        cd "$work/$tree"
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/xgw" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 15s "$budget" "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -q --tb=short --basetemp "$envdir/pytest" --junitxml="$work/$suite.xml" "$@"
    ) >"$work/$suite.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$suite" "$rc"
}
~~~

## B. Контракт и отличие от родителя

Перенесите тестовый файл в распаковку родителя и запустите оба случая. Ожидаются два падения на `first["busy"]`, при замене и исчезновении демона. На кандидате в первом ответе выбран NL-1, проверка ядер занята, замер скорости свободен. Во втором ответе автоназначение основного сервера отключено. Проверка ядер свободна и замер скорости занят при замене. При исчезновении демона оба признака сняты. Дополнительно проверьте чтение снимка и восстановление после повреждённого снимка.

~~~bash
cp -- "$work/candidate/tests/test_tray.py" "$work/parent/tests/test_tray.py"
run_suite BASELINE parent 5m \
    tests/test_tray.py::test_tray_state_uses_one_daemon_for_busy_during_reload
run_suite READ candidate 5m \
    tests/test_tray.py::test_tray_state_uses_one_daemon_for_busy_during_reload \
    tests/test_tray.py::test_tray_reads_saved_status_without_querying_core_selection \
    tests/test_tray.py::test_tray_status_recovers_when_snapshot_is_restored
~~~

## C. Регрессии

Выполните группы независимо. READ входит в TRAY. В TRAY проверьте GET и HEAD, разрешённые действия и чтение сохранённого статуса. В PANEL проверьте предыдущий контракт WAN и заявок при смене демона. В QT_TRAY проверьте обновление состояния меню и быстрых действий.

~~~bash
run_suite TRAY candidate 12m tests/test_tray.py
run_suite PANEL candidate 45m tests/test_panel.py
run_suite QT_TRAY candidate 12m tests/test_gui_qt.py -k tray
~~~

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-tray-daemon-state.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, BASELINE, READ, TRAY, PANEL и QT_TRAY. Сохраните локально логи и JUnit. В отчёт передайте счётчики по группам, первое сообщение при сбое и обезличенный результат сравнения родителя с кандидатом. Используйте временные фикстуры и loopback в госте. Рабочие службы, установка и настройки сохраняются в исходном состоянии. Прогон выполняется без sudo.
