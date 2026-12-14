# ThinkCentre · P2 · Очистка окон Proton GUI в общей сессии Qt

Flash, проверьте завершение общей сессии Qt после явного уничтожения окон, мостов и клиентов, созданных тестами Proton GUI. Предыдущий общий прогон превышал 12 минут даже после сокращения числа применений таблицы стилей. Отдельные группы тогда прошли. Новый тест проверяет, что простое закрытие сохраняет объект и что очистка уничтожает только переданные ей объекты. Результат общего прогона нужно установить на ThinkCentre. [Отчёт по однократному применению темы](https://github.com/1521572-lang/xgw/blob/1de37595b33087066c96c082fd9801afdf18cb05/docs/reports/2026-12-13T2227Z_p2-gui-single-stylesheet.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-qt-object-cleanup-2026-12-14-c0239e9a` |
| Кандидат | `c0239e9a761a0ab08a36c3a2b90296bc60f7d59b` |
| Родитель и предок бандла | `e526f27eb1c8ccbe913cb5d0194c4e69a1adc2f2` |
| Ветка бандла | `refs/heads/test/p2-gui-qt-object-cleanup-20261214` |
| SHA-256 бандла | `e19c596582ad1111c7e023feec8eb8606ae7866458d1ccee02addf9238cbc33f` |
| Последний отчёт очереди | `f4ea26523727fa9362f01fcfd44a007f72d310cd` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте оба архива и манифест локальным диском в одноразовую Noble VM без сетевого адаптера (`-nic none`).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=c0239e9a761a0ab08a36c3a2b90296bc60f7d59b
parent=e526f27eb1c8ccbe913cb5d0194c4e69a1adc2f2
report=f4ea26523727fa9362f01fcfd44a007f72d310cd
ref=refs/heads/test/p2-gui-qt-object-cleanup-20261214
card=docs/handoff/P2-GUI-QT-OBJECT-CLEANUP-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p2-gui-qt-object-cleanup.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-qt-cleanup-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' e19c596582ad1111c7e023feec8eb8606ae7866458d1ccee02addf9238cbc33f "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/conftest.py tests/test_vpn_ui_dashboard.py \
    tests/test_vpn_ui_map_visibility.py tests/test_vpn_ui_sidebar.py tests/test_vpn_ui_window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-qt-cleanup.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Отдельные модули и общая сессия Qt

Задайте абсолютный TEST_PY (Python с pytest, PyQt6 и QtSvg) и XGW_INPUT_DIR (архивы). Отдельно ожидаются WINDOW 8/8, DASHBOARD 23/23, SIDEBAR 18/18, MAP 1/1 и BUILTIN 47/47. WINDOW включает новый тест жизненного цикла. Проведите один общий прогон родителя и два прогона кандидата последовательно. В CANDIDATE_REVERSE модули запущены в обратном порядке. Успех в общем процессе требует завершения pytest и полного JUnit. При тайм-ауте или падении опубликуйте последний начатый nodeid, код выхода, наличие JUnit и верхушку обезличенного стека. Сохраните также результаты всех отдельных групп.

~~~bash
set -euo pipefail
umask 077
ulimit -c 0
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-qt-cleanup.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for revision in parent candidate; do
    mkdir -m 700 -- "$work/$revision"
    tar -xf "$XGW_INPUT_DIR/$revision.tar" -C "$work/$revision"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
"$TEST_PY" -B -c 'from PyQt6.QtCore import QT_VERSION_STR, PYQT_VERSION_STR; from PyQt6 import QtSvg; print(PYQT_VERSION_STR, QT_VERSION_STR)'
run_suite() {
    local name=$1 tree=$2 budget=$3 rc=0 envdir="$work/$1-env"
    shift 3
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/$tree" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            PYTHONFAULTHANDLER=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 15s "$budget" "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -vv --tb=short -o faulthandler_timeout=90 --basetemp "$envdir/pytest" \
            --junitxml="$work/$name.xml" "$@") >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite WINDOW candidate 8m tests/test_vpn_ui_window.py
run_suite DASHBOARD candidate 12m tests/test_vpn_ui_dashboard.py
run_suite SIDEBAR candidate 8m tests/test_vpn_ui_sidebar.py
run_suite MAP candidate 5m tests/test_vpn_ui_map_visibility.py
run_suite BUILTIN candidate 12m tests/test_gui_qt.py
combined=(tests/test_gui_qt.py tests/test_vpn_ui_dashboard.py tests/test_vpn_ui_sidebar.py
          tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py)
run_suite COMBINED_PARENT parent 12m "${combined[@]}"
run_suite COMBINED_CANDIDATE candidate 12m "${combined[@]}"
run_suite CANDIDATE_REVERSE candidate 12m \
    "${combined[4]}" "${combined[3]}" "${combined[2]}" "${combined[1]}" "${combined[0]}"
~~~

## C. Отчёт

После выключения VM повторно сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте `docs/reports/<UTC>_p2-gui-qt-object-cleanup.md` с SHA карточки, кандидата, родителя и предыдущего отчёта, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, версии Qt и итоги всех отдельных и общих прогонов. Для общего процесса укажите порядок, время, число завершённых проверок и последнее место при сбое. Выпускная проверка Qt по-прежнему использует отдельные процессы. Рабочий запуск Xray остаётся в согласованном окне. [Принятая проверка HTTPS](https://github.com/1521572-lang/xgw/blob/f4ea26523727fa9362f01fcfd44a007f72d310cd/docs/reports/2026-12-14T1459Z_p1-xray-reconcile-live-window-preflight.md).
