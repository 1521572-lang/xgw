# ThinkCentre · P1 · сводная приёмка панели на Noble VM · R4

Flash, выполните полный Unit and Qt на принятой Noble VM. В R3 все семь групп JUnit и покрытие получены. Главный экран прошёл 17/17 в отдельном Qt-процессе, SIGSEGV из R2 не повторился. Три проверки применённой конфигурации упали в общем наборе и прошли по три отдельных повтора. В R4 эти сценарии ждут окончания сборки перед сверкой замены после повторного скана, исключения сервера с выходом в домашнюю страну и смены проверочного хоста. [Отчёт R3](https://github.com/1521572-lang/xgw/blob/f43fb0de4b839513cbd72c5ab857079905647c39/docs/reports/2026-12-13T0825Z_p1-noble-panel-integration-r3.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-panel-integration-r4-2026-12-13-d80c0bf0` |
| Кандидат | `d80c0bf051ecf79f8dc9e4e61b3a0d74e14b84f1` |
| Родитель и предок бандла | `471d750e46d471e5df34fc52a8534277efad8586` |
| Кандидат R3 | `56f324bb01844e4a9e4c3a5c2b196452a605dd90` |
| Последняя полная приёмка | `cf73ad6bd87a7b6ef0933c9792ee903c39aa337e` |
| Ветка бандла | `refs/heads/test/p1-noble-panel-integration-r4-20261213` |
| SHA-256 бандла | `681dbcfb020dcc2087ccd424d9b398d324f501a177b228d3053e6a1b804df618` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки и `XGW_ACCEPTED_VM_IMAGE` с абсолютным путём к принятому qcow2. После закрепления перенесите в гостя `source.tar` и контрольную сумму через локальный обмен. Запустите производный диск без сетевого адаптера, например с `-nic none` в QEMU.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите абсолютный путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=d80c0bf051ecf79f8dc9e4e61b3a0d74e14b84f1
parent=471d750e46d471e5df34fc52a8534277efad8586
previous=56f324bb01844e4a9e4c3a5c2b196452a605dd90
baseline=cf73ad6bd87a7b6ef0933c9792ee903c39aa337e
ref=refs/heads/test/p1-noble-panel-integration-r4-20261213
card=docs/handoff/P1-NOBLE-PANEL-INTEGRATION-R4-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p1-noble-panel-integration-r4.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-noble-release.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 681dbcfb020dcc2087ccd424d9b398d324f501a177b228d3053e6a1b804df618 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$baseline" "$code"
git -C "$repo" merge-base --is-ancestor "$previous" "$code"
expected=$(printf '%s\n' tests/test_daemon.py tests/test_tspu.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" diff --quiet "$previous" "$code" -- src android vpn_ui packaging .github third_party config.example.toml pyproject.toml tests/run_unit_ci.sh docs/helpers/release_ci_summary.py
git -C "$repo" archive -o "$pin_dir/source.tar" "$code"
(cd "$pin_dir" && sha256sum source.tar >source.tar.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-integration-r4-test.qcow2"
printf 'IMAGE=PASS\n'
~~~

В госте задайте `XGW_INPUT_DIR` с абсолютным путём к переданным файлам.

~~~bash
set -euo pipefail
umask 077
: "${XGW_INPUT_DIR:?Укажите каталог с source.tar и source.tar.sha256}"
[[ "$XGW_INPUT_DIR" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-release-run.XXXXXXXX)
mkdir "$work/source"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- source.tar.sha256)
tar -xf "$XGW_INPUT_DIR/source.tar" -C "$work/source"
bash "$work/source/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
~~~

## B. Целевые проверки

Задайте абсолютный `TEST_PY` из принятой среды Python 3.12. Выполните пять прогонов шести сценариев в отдельных чистых процессах с coverage, как в общем наборе. Ожидается 30/30 без пропусков. Результаты каждого раунда сохраняйте отдельно.

~~~bash
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
cd "$work/source"
target_rc=0
for round in 1 2 3 4 5; do
    sandbox=$(mktemp -d /tmp/xgw-target.XXXXXXXX)
    mkdir "$sandbox/home" "$sandbox/tmp" "$sandbox/runtime"
    round_rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$sandbox/home" TMPDIR="$sandbox/tmp" \
        XDG_RUNTIME_DIR="$sandbox/runtime" XGW_ROOT="$sandbox/xgw" PYTHONPATH=.:src:tests \
        QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        COVERAGE_FILE="$work/target-$round.coverage" \
        timeout -k 15s 8m "$TEST_PY" -B -P -m coverage run --branch --source=src/xgw,vpn_ui \
        -m pytest -o addopts= -p no:cacheprovider -q --basetemp "$sandbox/pytest" \
        --junitxml="$work/target-$round.xml" \
        tests/test_daemon.py::test_stale_scans_trigger_rescan_before_rotation \
        tests/test_daemon.py::test_server_exiting_at_home_is_replaced_and_not_taken_back \
        tests/test_tspu.py::test_probe_target_state_only_when_every_host_is_down \
        tests/test_daemon.py::test_slow_subscription_poll_runs_outside_the_step \
        tests/test_daemon.py::test_dead_device_server_sends_the_device_through_the_main_one \
        tests/test_daemon.py::test_high_spare_that_answers_again_returns_by_rating \
        >"$work/target-$round.log" 2>&1 || round_rc=$?
    printf 'DAEMON_TARGET ROUND=%s RC=%s\n' "$round" "$round_rc"
    if (( round_rc != 0 )); then
        target_rc=$round_rc
    fi
    rm -rf -- "$sandbox"
done
printf 'DAEMON_TARGET RC=%s\n' "$target_rc"
~~~

В отчёте приведите число выполненных сценариев по каждому раунду. При ошибке сохраните первый nodeid, сообщение и JUnit раунда. Полный Unit and Qt и целевые проверки имеют самостоятельные результаты.

## C. Полный Unit and Qt

Укажите абсолютный `TEST_PY` из принятой среды Python 3.12 с зависимостями `tests/requirements-ci.txt` и PyQt6/QtSvg. Используйте тот же образ и версии ПО, что в R3. По возможности выберите период с меньшей фоновой нагрузкой. Запишите длительность и нагрузку. При наличии полного JUnit с `cf73ad6b` передайте путь в `XGW_BASELINE_JUNIT` для сверки состава и пропусков. Сравните точный состав nodeid с объединённым JUnit R3, если он доступен. Покрытие сравните с результатом R3, 88,33% строк и 82,54% ветвей.

~~~bash
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
cd "$work/source"
bash -n tests/run_unit_ci.sh
unit_rc=0
timeout -k 15s 180m bash tests/run_unit_ci.sh "$TEST_PY" "$work/ci" >"$work/ci.log" 2>&1 || unit_rc=$?
printf 'UNIT_QT RC=%s\n' "$unit_rc"

summary_args=()
if [[ -n "${XGW_BASELINE_JUNIT:-}" ]]; then
    [[ "$XGW_BASELINE_JUNIT" = /* && -f "$XGW_BASELINE_JUNIT" ]]
    summary_args=(--baseline "$XGW_BASELINE_JUNIT")
fi
summary_rc=0
"$TEST_PY" -B -m docs.helpers.release_ci_summary "$work/ci" "${summary_args[@]}" \
    >"$work/release-ci-summary.json" || summary_rc=$?
printf 'CI_REPORTS RC=%s\n' "$summary_rc"
~~~

Критерий PASS — в первом полном прогоне семь групп JUnit, 4 833 случая, ноль падений и сохранённое покрытие строк и ветвей. Группа unit содержит 4 745 случаев, без тестов главного экрана. В шести Qt-группах 88 успешных случаев, включая 17/17 в `junit-test_vpn_ui_dashboard.xml`. Все шесть целевых сценариев должны пройти в составе unit. Ожидается тот же набор из 66 пропусков. Дополнительный пропуск по сравнению с `cf73ad6b` относится к `test_wireguard_only_config_is_accepted_by_sing_box`, который требует живой среды с ядрами. Укажите доступность прежнего JUnit и объясните новые расхождения.

При незавершённой группе сохраните её код возврата, последние завершённые nodeid и первый сбой. Для SIGSEGV сохраните обезличенный стек основного потока и имена модулей расширений, если они записаны. Отметьте, успел ли упавший процесс создать свой JUnit и файл покрытия. Отдельные повторы служат диагностикой. В итогах сохраняйте результат первого полного прогона.

## D. Проверка сводки

После полного PASS выполните два отрицательных контроля на отдельной копии отчётов. Сводка должна отклонить отсутствие JUnit главного экрана и обмен файлами двух Qt-групп при сохранении прежнего объединённого JUnit.

~~~bash
bash -euo pipefail -s -- "$TEST_PY" "$work" <<'EVIDENCE' || printf 'REPORT_GUARDS=FAIL\n'
py=$1
work=$2
copy="$work/report-guards"
cp -R -- "$work/ci" "$copy"
dash="$copy/junit-test_vpn_ui_dashboard.xml"
poll="$copy/junit-test_gui_poll.xml"
mv -- "$dash" "$work/dashboard.xml"
missing_rc=0
"$py" -B -m docs.helpers.release_ci_summary "$copy" >"$work/report-missing.json" || missing_rc=$?
test "$missing_rc" -eq 2
mv -- "$poll" "$dash"
mv -- "$work/dashboard.xml" "$poll"
swapped_rc=0
"$py" -B -m docs.helpers.release_ci_summary "$copy" >"$work/report-swapped.json" || swapped_rc=$?
test "$swapped_rc" -eq 2
printf 'REPORT_GUARDS=PASS\n'
EVIDENCE
~~~

## E. Отчёт

После остановки VM сверьте хеш принятого образа повторно. Опубликуйте `docs/reports/<UTC>_p1-noble-panel-integration-r4.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла, SHA-256 образа и `source.tar`, версии среды, нагрузку и длительность. Запишите исходы PIN, IMAGE, PACKAGES, DAEMON_TARGET, UNIT_QT, CI_REPORTS и REPORT_GUARDS с числами по каждой группе. Если шаг заблокирован, опишите недостающий ресурс и незавершённый остаток.

Для сквозного теста API, Web и Android и двух сборок укажите принятые в R2 и перенесённые в R3 результаты вместе со сверкой исходников из этапа A. В манифест поставки изменённые файлы проверки не входят. Прогон выполняется без sudo. Рабочую установку и принятый образ сохраните в исходном состоянии. Сохраните локально логи и JUnit. После проверки удалите только свои временные копии.
