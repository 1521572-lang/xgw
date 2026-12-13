# ThinkCentre · P2 · WAN и заявки панели при смене демона

Flash, проверьте `GET /api/state` на локальном стенде при замене демона во время чтения выбора Xray. Счётчики WAN, занятость и причины ожидания берутся у экземпляра демона, с которого началось чтение. Следующее чтение использует новый экземпляр и его WAN. Если демона нет, панель очищает признак занятости и выдаёт пустой отсчёт, когда WAN выбирался автоматически. [Отчёт по карточке zapret2](https://github.com/1521572-lang/xgw/blob/b3388cf44bb8aa07f561dcdd1089d600ac7331ec/docs/reports/2026-12-13T1603Z_p2-zapret2-overview-config.md).

Для проверки используйте подменённый демон и временный каталог счётчиков. Формат `wan_sample`, расчёт на Qt и настройки панели проверяются существующим набором. Живой WAN остаётся для проверки GUI в согласованное окно.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-wan-daemon-state-2026-12-13-5bb9d86e` |
| Кандидат | `5bb9d86ee19fd1199fe4e764018508a8643d102a` |
| Родитель и предок бандла | `e24ce4d5eea36b3d62b2cdc103f9a152a6f2b75f` |
| Принятый кандидат карточки zapret2 | `35f635efb1ea4ff81d4df29c08d89cb40be772de` |
| Ветка бандла | `refs/heads/test/p2-panel-wan-daemon-state-20261213` |
| SHA-256 бандла | `487377e50c124fa8b17fe1e857118a4ff85c13878dcffe8a023c787ae6f2999e` |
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
code=5bb9d86ee19fd1199fe4e764018508a8643d102a
parent=e24ce4d5eea36b3d62b2cdc103f9a152a6f2b75f
previous=35f635efb1ea4ff81d4df29c08d89cb40be772de
ref=refs/heads/test/p2-panel-wan-daemon-state-20261213
card=docs/handoff/P2-PANEL-WAN-DAEMON-STATE-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-panel-wan-daemon-state.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-wan-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 487377e50c124fa8b17fe1e857118a4ff85c13878dcffe8a023c787ae6f2999e \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github
expected=$(printf '%s\n' src/xgw/watch/panel.py tests/test_panel.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-wan-daemon-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-wan.XXXXXXXX)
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

Перенесите только новый тестовый файл в распаковку родителя и запустите два случая смены демона. Ожидаются два отказа по занятости в первом ответе. На кандидате пройдут эти же случаи и проверка недопустимых счётчиков. Первый ответ содержит занятость, причину ожидания и `wan0` прежнего демона. Следующий показывает свободную очередь и `wan1` при замене либо пустой отсчёт при недоступности демона.

~~~bash
cp -- "$work/candidate/tests/test_panel.py" "$work/parent/tests/test_panel.py"
run_suite BASELINE parent 5m \
    tests/test_panel.py::test_state_uses_one_daemon_for_wan_and_busy_during_reload
run_suite READ candidate 5m \
    tests/test_panel.py::test_state_uses_one_daemon_for_wan_and_busy_during_reload \
    tests/test_panel.py::test_wan_sample_uses_known_interface_and_rejects_bad_counters
~~~

## C. Регрессии

Выполните группы независимо. READ входит в PANEL. В DASHBOARD проверьте смену интерфейса и восстановление графика после паузы. В PHONE допускается прежний штатный пропуск живого Xray. В WEB ожидаются 39 проверок обычной панели и 13 проверок карточки zapret2.

~~~bash
run_suite PANEL candidate 45m tests/test_panel.py
run_suite ZAPRET2 candidate 20m tests/test_zapret2_panel.py
run_suite PHONE candidate 20m tests/test_appapi.py
run_suite QT candidate 20m tests/test_gui_qt.py
run_suite DASHBOARD candidate 12m tests/test_vpn_ui_dashboard.py

web_rc=0
(cd "$work/candidate" && timeout -k 10s 5m node --test \
    tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs) \
    >"$work/WEB.log" 2>&1 || web_rc=$?
printf 'WEB RC=%s\n' "$web_rc"
~~~

При отсутствии Node в госте выполните эти файлы из проверенного `candidate.tar` в отдельной временной распаковке ThinkCentre обычным пользователем. Укажите среду и версию Node.

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-panel-wan-daemon-state.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, BASELINE, READ, PANEL, ZAPRET2, PHONE, QT, DASHBOARD и WEB. Сохраните локально логи и JUnit. В отчёт передайте счётчики по группам, первое сообщение при сбое и обезличенный результат сравнения родителя с кандидатом. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
