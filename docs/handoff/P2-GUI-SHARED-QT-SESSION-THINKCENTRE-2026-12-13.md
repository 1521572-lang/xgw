# ThinkCentre · P2 · Общая сессия Qt для тестов GUI

Flash, сравните общий прогон Qt на прежних фикстурах и на одном `QApplication` для всех Qt-модулей тестовой сессии. В прошлой проверке DASHBOARD прошёл отдельно, а COMBINED останавливался около 75%. В одном журнале авария пришлась на установку темы при создании окна. Новый прогон должен показать последний начатый сценарий и подтвердить, помогает ли общий жизненный цикл Qt. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/ec960555d9f01ca5c7dd1ca8f2b003f0fc6ae411/docs/reports/2026-12-13T2018Z_p2-gui-dashboard-qt-fixtures.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-shared-qt-session-2026-12-13-1f09e02b` |
| Кандидат | `1f09e02bf8de43a21349798dc380f04b07fedb78` |
| Родитель и предок бандла | `36a2d47cd81ff15b116526b7a4365828f43cecdd` |
| Кандидат из предыдущего отчёта | `531c3b0ccac5355367cdcacd44990e04c85bc107` |
| Ветка бандла | `refs/heads/test/p2-gui-shared-qt-session-20261213` |
| SHA-256 бандла | `8b166811d0ed5af236fa2d5d874165c637c95121b417e71698891d981a24c834` |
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
code=1f09e02bf8de43a21349798dc380f04b07fedb78
parent=36a2d47cd81ff15b116526b7a4365828f43cecdd
previous=531c3b0ccac5355367cdcacd44990e04c85bc107
ref=refs/heads/test/p2-gui-shared-qt-session-20261213
card=docs/handoff/P2-GUI-SHARED-QT-SESSION-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-gui-shared-qt-session.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-shared-qt-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 8b166811d0ed5af236fa2d5d874165c637c95121b417e71698891d981a24c834 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github
expected=$(printf '%s\n' tests/conftest.py tests/test_gui_poll.py tests/test_gui_qt.py \
    tests/test_vpn_ui_dashboard.py tests/test_vpn_ui_map_visibility.py \
    tests/test_vpn_ui_sidebar.py tests/test_vpn_ui_window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-shared-qt-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-shared-qt.XXXXXXXX)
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
            -vv --tb=short -o faulthandler_timeout=90 --basetemp "$envdir/pytest" --junitxml="$work/$suite.xml" "$@"
    ) >"$work/$suite.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$suite" "$rc"
}
~~~

## B. Общая сессия Qt

Выполните последовательно общий прогон родителя и два прогона кандидата с тем же списком модулей и порядком, что в предыдущем отчёте. Запишите нагрузку стенда и гостя на старте и после каждого процесса. Ожидается одинаковый состав случаев. Фиксируйте отдельно нативное падение, тайм-аут, отсутствие JUnit и ошибку тестового утверждения. В случае падения или зависания сохраните точное имя последнего начатого теста и верхушку обезличенного стека. Первая строка счётчика прогресса для этого недостаточна.

~~~bash
ulimit -c 0
combined=(
    tests/test_gui_qt.py tests/test_vpn_ui_dashboard.py tests/test_vpn_ui_sidebar.py
    tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py
)
run_suite COMBINED_PARENT parent 15m "${combined[@]}"
run_suite COMBINED_1 candidate 15m "${combined[@]}"
run_suite COMBINED_2 candidate 15m "${combined[@]}"
~~~

## C. Контроль независимых модулей

На кандидате проверьте DASHBOARD в новом процессе и планировщик опроса Qt. Особый сценарий пересоздания темы в `test_vpn_ui_window.py` по-прежнему запускается в своём дочернем процессе внутри COMBINED. Если COMBINED кандидата оборвётся, повторите последний начатый тест отдельно на обеих ревизиях. Укажите точный nodeid и исход каждого изолированного прогона.

~~~bash
run_suite DASHBOARD candidate 12m tests/test_vpn_ui_dashboard.py
run_suite POLL candidate 8m tests/test_gui_poll.py
~~~

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-gui-shared-qt-session.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, три исхода COMBINED, DASHBOARD и POLL. Сохраните локально логи и JUnit. Успешные повторы на обеих ревизиях подтверждают работоспособность прогона в данной среде. Причина предыдущего сбоя в этом случае остаётся неизвестной. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
