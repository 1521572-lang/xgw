# ThinkCentre · P2 · Устойчивость тестов главного экрана Qt

Flash, сравните стабильность pytest на родителе и кандидате после разового `SIGSEGV` в отдельном проходе CONFIRM. Код шлюза совпадает на обоих SHA. Кандидат использует один QApplication в модуле, освобождает окно и связанные объекты после каждого сценария и проверяет подтверждение действий через мост GUI без создания всего окна. [Отчёт с разовым сбоем Qt](https://github.com/1521572-lang/xgw/blob/444b7701bba12a6de761850ae9dba851f1340e57/docs/reports/2026-12-13T1756Z_p2-gui-action-state.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-dashboard-qt-fixtures-2026-12-13-531c3b0c` |
| Кандидат | `531c3b0ccac5355367cdcacd44990e04c85bc107` |
| Родитель и предок бандла | `248319a3845b28062fb7ec2879f892e07388f31b` |
| Кандидат из предыдущего отчёта | `94732d9b08c3dd6e57c7626d482323fdc5cde699` |
| Ветка бандла | `refs/heads/test/p2-gui-dashboard-qt-fixtures-20261213` |
| SHA-256 бандла | `e14a1d4c9a10e9fbeeca0f8c120539d60023478ea240181f2104e0a7390d747b` |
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
code=531c3b0ccac5355367cdcacd44990e04c85bc107
parent=248319a3845b28062fb7ec2879f892e07388f31b
previous=94732d9b08c3dd6e57c7626d482323fdc5cde699
ref=refs/heads/test/p2-gui-dashboard-qt-fixtures-20261213
card=docs/handoff/P2-GUI-DASHBOARD-QT-FIXTURES-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-gui-dashboard-qt-fixtures.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-dashboard-qt-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' e14a1d4c9a10e9fbeeca0f8c120539d60023478ea240181f2104e0a7390d747b \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-dashboard-qt-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-dashboard-qt.XXXXXXXX)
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
            PYTHONFAULTHANDLER=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 15s "$budget" "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -q --tb=short --basetemp "$envdir/pytest" --junitxml="$work/$suite.xml" "$@"
    ) >"$work/$suite.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$suite" "$rc"
}
~~~

## B. Повторы CONFIRM

Выполните шесть пар в порядке «родитель, кандидат». Используйте архивы целиком, каждый прогон в отдельном процессе. В каждом нормальном проходе ожидается 3/3. Запишите исход каждого процесса и отдельно отметьте отсутствие JUnit. Повторяемость сбоя на родителе и результат кандидата укажите раздельно. Если сбой не повторится ни в одном варианте, отметьте, что причина исходного SIGSEGV осталась не подтверждена.

~~~bash
ulimit -c 0
for attempt in {1..6}; do
    run_suite "CONFIRM_PARENT_$attempt" parent 5m \
        tests/test_vpn_ui_dashboard.py -k gateway_action_confirmation
    run_suite "CONFIRM_CANDIDATE_$attempt" candidate 5m \
        tests/test_vpn_ui_dashboard.py -k gateway_action_confirmation
done
~~~

## C. Регрессии

Выполните два полных прохода DASHBOARD на кандидате и один контроль на родителе, затем COMBINED в одном pytest-процессе. Сравните набор и количество сценариев обеих ревизий. В COMBINED проверьте смену темы, подсказки, встроенные страницы и боковую панель. При падении COMBINED запустите тот же набор на родителе и сохраните первый сбой.

~~~bash
run_suite DASHBOARD_PARENT parent 12m tests/test_vpn_ui_dashboard.py
run_suite DASHBOARD_1 candidate 12m tests/test_vpn_ui_dashboard.py
run_suite DASHBOARD_2 candidate 12m tests/test_vpn_ui_dashboard.py
run_suite COMBINED candidate 35m tests/test_gui_qt.py tests/test_vpn_ui_dashboard.py \
    tests/test_vpn_ui_sidebar.py tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py
~~~

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-gui-dashboard-qt-fixtures.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, двенадцать исходов CONFIRM, три исхода DASHBOARD и COMBINED. Отдельно укажите любой `SIGSEGV`, фазу, код процесса, наличие JUnit и верхушку обезличенного стека. Сохраните локально логи. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
