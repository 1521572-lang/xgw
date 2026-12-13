# ThinkCentre · P2 · Применение темы GUI за один проход

Flash, проверьте применение темы Proton GUI. Окно передаёт основную таблицу стилей и правила XGW в Qt одним вызовом при открытии и при каждой смене темы. В предыдущем отчёте `apply_theme` попадал в стек зависшего общего прогона на обеих ревизиях. Сравнение покажет, влияет ли сокращение числа глобальных изменений на COMBINED. [Отчёт по общей фикстуре Qt](https://github.com/1521572-lang/xgw/blob/1803c4c36d140d512b6982db0206bca1db0faec4/docs/reports/2026-12-13T2127Z_p2-gui-shared-qt-session.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-single-stylesheet-2026-12-14-d90d8703` |
| Кандидат | `d90d87031fded74f47f4a04243775586ef50b7da` |
| Родитель и предок бандла | `bc9539639a9be70bfead0880c5e12da46a3a6afe` |
| Кандидат из предыдущего отчёта | `1f09e02bf8de43a21349798dc380f04b07fedb78` |
| Ветка бандла | `refs/heads/test/p2-gui-single-stylesheet-20261214` |
| SHA-256 бандла | `97023136f77da809f915daaa1fa688d260b722d4ed2017bbfe2e8ec0f16ff8e4` |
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
code=d90d87031fded74f47f4a04243775586ef50b7da
parent=bc9539639a9be70bfead0880c5e12da46a3a6afe
previous=1f09e02bf8de43a21349798dc380f04b07fedb78
ref=refs/heads/test/p2-gui-single-stylesheet-20261214
card=docs/handoff/P2-GUI-SINGLE-STYLESHEET-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p2-gui-single-stylesheet.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-one-stylesheet-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 97023136f77da809f915daaa1fa688d260b722d4ed2017bbfe2e8ec0f16ff8e4 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github
expected=$(printf '%s\n' tests/test_vpn_ui_window.py vpn_ui/views/main_window.py vpn_ui/xgw/window.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-one-stylesheet-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-one-stylesheet.XXXXXXXX)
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

## B. Число применений темы и отдельные группы

Выполните WINDOW, DASHBOARD, SIDEBAR и QT отдельными процессами. WINDOW проверяет однократное применение полного набора правил при открытии окна и переключении тёмной и светлой темы. Прогон BASELINE использует только новый файл теста поверх родителя. Ожидается одно падение на `assert len(stylesheets) == 1` с двумя вызовами вместо одного.

~~~bash
ulimit -c 0
run_suite WINDOW candidate 8m tests/test_vpn_ui_window.py
run_suite DASHBOARD candidate 12m tests/test_vpn_ui_dashboard.py
run_suite SIDEBAR candidate 8m tests/test_vpn_ui_sidebar.py
run_suite QT candidate 12m tests/test_gui_qt.py

cp -- "$work/parent/tests/test_vpn_ui_window.py" "$work/window-parent.py"
cp -- "$work/candidate/tests/test_vpn_ui_window.py" "$work/parent/tests/test_vpn_ui_window.py"
run_suite BASELINE parent 5m \
    tests/test_vpn_ui_window.py::test_embedded_sections_open_inside_main_window_and_sync_theme
mv -- "$work/window-parent.py" "$work/parent/tests/test_vpn_ui_window.py"
~~~

## C. Диагностика COMBINED

Выполните один общий прогон родителя и два прогона кандидата последовательно. Для этой фазы оба архива используют собственные тестовые файлы. Сравните перечень сценариев и завершение pytest. Сохраните последний начатый nodeid, код выхода, наличие JUnit и завершение `apply_theme` либо верхушку обезличенного стека. Укажите нагрузку стенда и гостя. При сбое в отдельном модуле передайте этот исход независимо от COMBINED. Публикация отчёта нужна при любом результате COMBINED.

~~~bash
combined=(
    tests/test_gui_qt.py tests/test_vpn_ui_dashboard.py tests/test_vpn_ui_sidebar.py
    tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py
)
run_suite COMBINED_PARENT parent 12m "${combined[@]}"
run_suite COMBINED_1 candidate 12m "${combined[@]}"
run_suite COMBINED_2 candidate 12m "${combined[@]}"
~~~

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-gui-single-stylesheet.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, WINDOW, DASHBOARD, SIDEBAR, QT, BASELINE и три исхода COMBINED. Отразите темы, полноту стилей и число вызовов отдельно от результата общего прогона. Сохраните локально логи и JUnit. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
