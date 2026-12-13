# ThinkCentre · P2 · Подтверждение действий GUI по состоянию шлюза

Flash, проверьте, как главный экран Proton GUI подтверждает действия после приёма команды панелью. При устаревшем снимке GUI продолжает ждать актуальное состояние. Возврат к автовыбору подтверждается, когда новый снимок явно содержит снятое закрепление. Проверьте обычный сервер и FreePool. [Принятый отчёт по окну выбора FreePool](https://github.com/1521572-lang/xgw/blob/8899c59b4b150124ffafb141c8f52ee1317d7dce/docs/reports/2026-12-13T1730Z_p2-gui-freepool-confirmation.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-action-state-2026-12-13-94732d9b` |
| Кандидат | `94732d9b08c3dd6e57c7626d482323fdc5cde699` |
| Родитель и предок бандла | `b0c9c5a11a76fa75b7cbf85ac4834b8af208f949` |
| Принятый кандидат по подтверждению выбора FreePool | `dc67fa6981427c3a4affc588765c0b2b6715efb4` |
| Ветка бандла | `refs/heads/test/p2-gui-action-state-20261213` |
| SHA-256 бандла | `ecc3363875e4654d5c26298b4762c36c321ba994eea0779679867ca09254211d` |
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
code=94732d9b08c3dd6e57c7626d482323fdc5cde699
parent=b0c9c5a11a76fa75b7cbf85ac4834b8af208f949
previous=dc67fa6981427c3a4affc588765c0b2b6715efb4
ref=refs/heads/test/p2-gui-action-state-20261213
card=docs/handoff/P2-GUI-ACTION-STATE-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-gui-action-state.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-action-state-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' ecc3363875e4654d5c26298b4762c36c321ba994eea0779679867ca09254211d \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/backend.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-action-state-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-action-state.XXXXXXXX)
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

Перенесите тестовый файл в распаковку родителя и запустите три сценария. Ожидаются три падения на проверке сохранённого ожидания. На кандидате устаревший отсчёт и снимки без поля закрепления сохраняют ожидание. Свежий снимок со снятым перехватом подтверждает отключение. Для автовыбора проверяются явное `pin: null` обычного сервера и `free_pool.pin: ""` для FreePool. Финальный ответ очищает ожидание и выводит сообщение об изменении.

~~~bash
cp -- "$work/candidate/tests/test_vpn_ui_dashboard.py" "$work/parent/tests/test_vpn_ui_dashboard.py"
run_suite BASELINE parent 5m tests/test_vpn_ui_dashboard.py -k gateway_action_confirmation
run_suite CONFIRM candidate 5m tests/test_vpn_ui_dashboard.py -k gateway_action_confirmation
~~~

## C. Регрессии

Выполните группы независимо. CONFIRM входит в DASHBOARD. В SIDEBAR проверьте обычный выбор сервера и подтверждение FreePool. В WINDOW проверьте встроенные страницы и переключение темы. PANEL проверяет форматы состояния и действия с закреплением. Используйте фикстуры, локальный loopback и offscreen.

~~~bash
run_suite DASHBOARD candidate 12m tests/test_vpn_ui_dashboard.py
run_suite SIDEBAR candidate 12m tests/test_vpn_ui_sidebar.py
run_suite WINDOW candidate 15m tests/test_vpn_ui_window.py
run_suite QT candidate 20m tests/test_gui_qt.py
run_suite PANEL candidate 45m tests/test_panel.py
~~~

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-gui-action-state.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, BASELINE, CONFIRM, DASHBOARD, SIDEBAR, WINDOW, QT и PANEL. Сохраните локально логи и JUnit. В отчёт передайте счётчики по группам, первое сообщение при сбое и обезличенный результат сравнения родителя с кандидатом. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
