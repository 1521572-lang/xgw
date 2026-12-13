# ThinkCentre · P2 · согласованность списка серверов панели

Flash, проверьте `GET /api/state` на локальном стенде при замене настроек в момент чтения выбора Xray. Признак основного сервера, список участников и каталог должны использовать один экземпляр настроек на запрос. Первый ответ сохраняет прежние признаки и статусы строк, следующий отражает выключение основного и отключение сервера. Формат JSON и вход браузера сохраняются. [Отчёт по смежному чтению трея](https://github.com/1521572-lang/xgw/blob/7f084b2be1dcd782a5ec396529786ab8403b5ed8/docs/reports/2026-12-13T1424Z_p2-tray-status-read.md).

В этом задании смена настроек происходит только в локальной фикстуре. Проверьте прежний Web, Qt и телефонный ответ, команды каталога и принятый контракт трея.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-server-state-config-2026-12-13-3552ac0e` |
| Кандидат | `3552ac0e8b7b05ba14f4856ce7e20e0e480a5547` |
| Родитель и предок бандла | `6a43b6b7a4b602549d81ecb583e7be9ad8540765` |
| Принятый кандидат чтения трея | `d6485016a2512478de1d571e23ffd6f0e3c48229` |
| Ветка бандла | `refs/heads/test/p2-panel-server-state-config-20261213` |
| SHA-256 бандла | `69269a25a8539ae167359710fdb7c3ea877c9d82a695224d8275e75fc09e6379` |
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
code=3552ac0e8b7b05ba14f4856ce7e20e0e480a5547
parent=6a43b6b7a4b602549d81ecb583e7be9ad8540765
accepted=d6485016a2512478de1d571e23ffd6f0e3c48229
ref=refs/heads/test/p2-panel-server-state-config-20261213
card=docs/handoff/P2-PANEL-SERVER-STATE-CONFIG-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-server-state-config.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-state-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 69269a25a8539ae167359710fdb7c3ea877c9d82a695224d8275e75fc09e6379 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$accepted" "$parent"
git -C "$repo" diff --quiet "$accepted" "$parent" -- src android vpn_ui tests packaging
expected=$(printf '%s\n' src/xgw/watch/panel.py tests/test_panel.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-server-state-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-state.XXXXXXXX)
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

Перенесите только новый тестовый файл в распаковку родителя. Ожидается один отказ по признаку `main` в первом ответе. На кандидате проверьте одинаковые значения настройки, строки участника и каталога, сохранение выбора Xray, применение новых настроек в следующем запросе и сохранность байтов снимка. Второй ответ должен показать уже отключённый сервер с `pending=true`, пока он остаётся в снимке демона.

~~~bash
cp -- "$work/candidate/tests/test_panel.py" "$work/parent/tests/test_panel.py"
run_suite BASELINE parent 5m \
    tests/test_panel.py::test_state_uses_one_server_config_when_settings_reload_during_the_read
run_suite READ candidate 5m \
    tests/test_panel.py::test_state_uses_one_server_config_when_settings_reload_during_the_read
~~~

## C. Регрессии

Выполните группы независимо. READ входит в PANEL. В PANEL проверьте список, смену приоритета, включение и отключение сервера, выбор для устройства и одиночный замер. PHONE проверяет прежнюю проекцию состояния и команды локальными фикстурами, TRAY — принятый GET и HEAD, QT и DASHBOARD — отображение. Для PANEL допускается прежний штатный пропуск живого Xray. Укажите причины пропусков или отсутствия инструмента.

~~~bash
run_suite PANEL candidate 45m tests/test_panel.py
run_suite PHONE candidate 20m tests/test_appapi.py
run_suite TRAY candidate 12m tests/test_tray.py
run_suite QT candidate 20m tests/test_gui_qt.py
run_suite DASHBOARD candidate 12m tests/test_vpn_ui_dashboard.py

web_rc=0
(cd "$work/candidate" && timeout -k 10s 5m node --test tests/test_panel_reads_web.cjs) \
    >"$work/WEB.log" 2>&1 || web_rc=$?
printf 'WEB RC=%s\n' "$web_rc"
~~~

В WEB ожидаются 39/39. При отсутствии Node в госте выполните тот же файл из проверенного `candidate.tar` в отдельной временной распаковке ThinkCentre обычным пользователем. Укажите среду и версию Node.

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-panel-server-state-config.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, BASELINE, READ, PANEL, PHONE, TRAY, QT, DASHBOARD и WEB. Сохраните локально логи и JUnit. В отчёт передайте счётчики по группам, первое сообщение при сбое и обезличенный результат сравнения родителя с кандидатом. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
