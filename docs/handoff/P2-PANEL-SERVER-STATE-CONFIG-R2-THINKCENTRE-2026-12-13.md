# ThinkCentre · P2 · согласованность списка серверов панели · R2

Flash, выполните повторную проверку на Noble VM. Первый проход подтвердил согласованность основного сервера, участников и каталога в текущем и следующем ответах `/api/state`. В PANEL три старых теста завершились отсоединением из-за подмен `_core` со старой сигнатурой. PHONE, TRAY, QT, DASHBOARD и WEB прошли. [Отчёт первого прохода](https://github.com/1521572-lang/xgw/blob/365d5e34eaa45b05753422c08ae2f6b9c7ce43fe/docs/reports/2026-12-13T1505Z_p2-panel-server-state-config.md).

В R2 исправлены тестовые подмены в `tests/test_panel.py` и `tests/test_zapret2_panel.py`. Прикладной код совпадает с первым кандидатом. Проверьте прежние утверждения о конфигурации LAN, обработке замены демона и применённого режима при одиночном замере, а также о выдаче карточки zapret2.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-server-state-config-r2-2026-12-13-3386b88c` |
| Кандидат | `3386b88c4624c88481f1ea0ed0ca2518d075287d` |
| Родитель и предок бандла | `d90c41e26763fbcfaadee4aceb180e31568fb31d` |
| Кандидат первого прохода | `3552ac0e8b7b05ba14f4856ce7e20e0e480a5547` |
| Ветка бандла | `refs/heads/test/p2-panel-server-state-config-r2-20261213` |
| SHA-256 бандла | `9c38a1e3f142a5a86652d46f54ca34edd6011aadb6402bd0a42a01d9c9698d5a` |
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
code=3386b88c4624c88481f1ea0ed0ca2518d075287d
parent=d90c41e26763fbcfaadee4aceb180e31568fb31d
previous=3552ac0e8b7b05ba14f4856ce7e20e0e480a5547
ref=refs/heads/test/p2-panel-server-state-config-r2-20261213
card=docs/handoff/P2-PANEL-SERVER-STATE-CONFIG-R2-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-server-state-config-r2.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-state-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 9c38a1e3f142a5a86652d46f54ca34edd6011aadb6402bd0a42a01d9c9698d5a \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$code" -- src android vpn_ui packaging pyproject.toml .github
expected=$(printf '%s\n' tests/test_panel.py tests/test_zapret2_panel.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-server-state-r2-test.qcow2"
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

На нетронутой распаковке родителя воспроизведите три сбоя PANEL и ошибку подмены карточки zapret2. Ожидается RC=1 и четыре ошибки, связанные с аргументом `cfg`. На кандидате эти четыре случая и исходная проверка согласованности должны пройти 5/5. Сверьте, что второй ответ показывает новое значение настройки и отключённый сервер с `pending=true`, а байты снимка сохранены.

~~~bash
fixture_cases=(
    tests/test_panel.py::test_state_uses_one_device_config_during_reload
    tests/test_panel.py::test_panel_speed_one_uses_current_state_after_target_lookup
    tests/test_zapret2_panel.py::test_panel_state_wires_card_to_real_response
)
run_suite BASELINE parent 8m "${fixture_cases[@]}"
run_suite READ candidate 8m "${fixture_cases[@]}" \
    tests/test_panel.py::test_state_uses_one_server_config_when_settings_reload_during_the_read
~~~

## C. Регрессии

Выполните группы независимо. Четыре из пяти случаев READ входят в PANEL, один в ZAPRET2. В PANEL проверьте список, смену приоритета, включение и отключение сервера, выбор для устройства и одиночный замер. В ZAPRET2 проверяется выдача карточки на фикстурах. PHONE проверяет прежнюю проекцию состояния и команды локальными фикстурами, TRAY — принятый GET и HEAD, QT и DASHBOARD — отображение. Для PHONE допускается прежний штатный пропуск живого Xray. Укажите причины пропусков или отсутствия инструмента.

~~~bash
run_suite PANEL candidate 45m tests/test_panel.py
run_suite ZAPRET2 candidate 20m tests/test_zapret2_panel.py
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

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-panel-server-state-config-r2.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, BASELINE, READ, PANEL, ZAPRET2, PHONE, TRAY, QT, DASHBOARD и WEB. Сохраните локально логи и JUnit. В отчёт передайте счётчики по группам, первое сообщение при сбое и обезличенный результат сравнения родителя с кандидатом. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
