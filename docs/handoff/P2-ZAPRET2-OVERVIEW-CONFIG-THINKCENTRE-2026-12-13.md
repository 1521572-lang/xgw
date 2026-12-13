# ThinkCentre · P2 · согласованность карточки zapret2

Flash, проверьте `GET /api/zapret2/overview` на локальном стенде при замене конфигурации во время чтения режима перехвата. Карточка использует настройки, лимит проб и признак доступности демона, взятые в начале чтения. Следующий ответ отражает изменившиеся параметры. Права сессии, поля карточки и журнала сохраняются. [Отчёт по согласованности списка серверов](https://github.com/1521572-lang/xgw/blob/40ecb45196442df1dcd5b518d6c1b03e4588d5ee/docs/reports/2026-12-13T1538Z_p2-panel-server-state-config-r2.md).

В этом задании перечитывание настроек и отсутствие демона моделируются фикстурами. Проверьте прежний Web, Qt и обычную панель. Проверки используют сохранённые снимки и локальный HTTP.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-zapret2-overview-config-2026-12-13-35f635ef` |
| Кандидат | `35f635efb1ea4ff81d4df29c08d89cb40be772de` |
| Родитель и предок бандла | `c8b32874f9be8cc2af9c4d805cc8335d27e2e0a5` |
| Принятый кандидат списка серверов | `3386b88c4624c88481f1ea0ed0ca2518d075287d` |
| Ветка бандла | `refs/heads/test/p2-zapret2-overview-config-20261213` |
| SHA-256 бандла | `d4d9d0ce680e28064c8e08c45efd1fb971e7f571c99a0aa9bd4900438489d76f` |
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
code=35f635efb1ea4ff81d4df29c08d89cb40be772de
parent=c8b32874f9be8cc2af9c4d805cc8335d27e2e0a5
previous=3386b88c4624c88481f1ea0ed0ca2518d075287d
ref=refs/heads/test/p2-zapret2-overview-config-20261213
card=docs/handoff/P2-ZAPRET2-OVERVIEW-CONFIG-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-zapret2-overview-config.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-overview-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' d4d9d0ce680e28064c8e08c45efd1fb971e7f571c99a0aa9bd4900438489d76f \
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
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-zapret2-overview-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-overview.XXXXXXXX)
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

Перенесите только новый тестовый файл в распаковку родителя. Ожидается один отказ по свежести или лимиту в первом ответе. На кандидате первый запрос должен вернуть прежнюю ревизию, лимит 5 МиБ и свежий снимок. Следующий запрос показывает новую ревизию, лимит 12 МиБ и снятый признак свежести при отсутствии демона. Сверьте байты сохранённого снимка до и после чтений.

~~~bash
cp -- "$work/candidate/tests/test_panel.py" "$work/parent/tests/test_panel.py"
run_suite BASELINE parent 5m \
    tests/test_panel.py::test_zapret2_overview_uses_one_config_during_reload
run_suite READ candidate 5m \
    tests/test_panel.py::test_zapret2_overview_uses_one_config_during_reload
~~~

## C. Регрессии

Выполните группы независимо. READ входит в PANEL. Проверьте прежние карточки, ограничение видимых строк журнала, совпадение бюджета с обычной панелью и повтор чтения в Web. При пропуске или отсутствии инструмента укажите причину. Используйте локальные данные.

~~~bash
run_suite PANEL candidate 45m tests/test_panel.py
run_suite ZAPRET2 candidate 20m tests/test_zapret2_panel.py
run_suite QT candidate 20m tests/test_gui_qt.py
run_suite DASHBOARD candidate 12m tests/test_vpn_ui_dashboard.py

web_rc=0
(cd "$work/candidate" && timeout -k 10s 5m node --test \
    tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs) \
    >"$work/WEB.log" 2>&1 || web_rc=$?
printf 'WEB RC=%s\n' "$web_rc"
~~~

В WEB ожидаются 39 проверок обычной панели и 13 проверок карточки zapret2. При отсутствии Node в госте выполните эти файлы из проверенного `candidate.tar` в отдельной временной распаковке ThinkCentre обычным пользователем. Укажите среду и версию Node.

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-zapret2-overview-config.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, BASELINE, READ, PANEL, ZAPRET2, QT, DASHBOARD и WEB. Сохраните локально логи и JUnit. В отчёт передайте счётчики по группам, первое сообщение при сбое и обезличенный результат сравнения родителя с кандидатом. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
