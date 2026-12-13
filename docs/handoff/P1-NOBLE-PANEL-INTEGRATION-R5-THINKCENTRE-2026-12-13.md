# ThinkCentre · P1 · сводная приёмка панели на Noble VM · R5

Flash, выполните полный Unit and Qt на принятой Noble VM. В R4 целевые сценарии прошли 30/30, Qt — 88/88, семь JUnit и покрытие получены. В общем наборе упали проверки применения обновлённой подписки и события об отклонённой конфигурации. Оба случая прошли по три отдельных повтора. [Отчёт R4](https://github.com/1521572-lang/xgw/blob/099df229c14ca847831f2821cb9b34cb36a35e0e/docs/reports/2026-12-13T1119Z_p1-noble-panel-integration-r4.md).

В R5 сценарии подписки и сборки сверяют результат после завершения фоновой операции. Принятый конфиг после отказа применения должен сохранить исходные байты. Целевой набор включает также контроли, где опрос или сборка остаются в фоне до явного освобождения потока.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-panel-integration-r5-2026-12-13-aa8e90d1` |
| Кандидат | `aa8e90d137e92682ade229674aef755a6793c519` |
| Родитель и предок бандла | `d598ab34b28591253e3d945ba3dd52133ed24e20` |
| Кандидат R4 | `d80c0bf051ecf79f8dc9e4e61b3a0d74e14b84f1` |
| Последняя полная приёмка | `cf73ad6bd87a7b6ef0933c9792ee903c39aa337e` |
| Ветка бандла | `refs/heads/test/p1-noble-panel-integration-r5-20261213` |
| SHA-256 бандла | `8e2702b3cb4ddd07f2eb8913c351e860e584287f47976646c904cdcd914e58a4` |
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
code=aa8e90d137e92682ade229674aef755a6793c519
parent=d598ab34b28591253e3d945ba3dd52133ed24e20
previous=d80c0bf051ecf79f8dc9e4e61b3a0d74e14b84f1
baseline=cf73ad6bd87a7b6ef0933c9792ee903c39aa337e
ref=refs/heads/test/p1-noble-panel-integration-r5-20261213
card=docs/handoff/P1-NOBLE-PANEL-INTEGRATION-R5-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p1-noble-panel-integration-r5.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-noble-release.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 8e2702b3cb4ddd07f2eb8913c351e860e584287f47976646c904cdcd914e58a4 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$baseline" "$code"
git -C "$repo" merge-base --is-ancestor "$previous" "$code"
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = tests/test_daemon.py
git -C "$repo" diff --quiet "$previous" "$code" -- src android vpn_ui packaging .github third_party config.example.toml pyproject.toml tests/run_unit_ci.sh docs/helpers/release_ci_summary.py
git -C "$repo" archive -o "$pin_dir/source.tar" "$code"
(cd "$pin_dir" && sha256sum source.tar >source.tar.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-integration-r5-test.qcow2"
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

Задайте абсолютный `TEST_PY` из принятой среды Python 3.12. Выполните три прогона 17 случаев в отдельных чистых процессах с coverage, как в общем наборе. Ожидается 51/51 без пропусков. Сохраните результаты каждого раунда отдельно.

~~~bash
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
cd "$work/source"
target_rc=0
for round in 1 2 3; do
    sandbox=$(mktemp -d /tmp/xgw-target.XXXXXXXX)
    mkdir "$sandbox/home" "$sandbox/tmp" "$sandbox/runtime"
    round_rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$sandbox/home" TMPDIR="$sandbox/tmp" \
        XDG_RUNTIME_DIR="$sandbox/runtime" XGW_ROOT="$sandbox/xgw" PYTHONPATH=.:src:tests \
        QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        COVERAGE_FILE="$work/target-$round.coverage" \
        timeout -k 15s 10m "$TEST_PY" -B -P -m coverage run --branch --source=src/xgw,vpn_ui \
        -m pytest -o addopts= -p no:cacheprovider -q --basetemp "$sandbox/pytest" \
        --junitxml="$work/target-$round.xml" \
        tests/test_daemon.py::test_subscription_change_is_applied_on_refresh \
        tests/test_daemon.py::test_rejected_config_raises_event \
        tests/test_daemon.py::test_incomplete_subscription_is_not_applied \
        tests/test_daemon.py::test_refresh_request_is_served_on_the_next_tick \
        tests/test_daemon.py::test_refresh_waits_through_a_tick_that_applies_a_config \
        tests/test_daemon.py::test_settings_change_during_a_subscription_poll \
        tests/test_daemon.py::test_queued_server_request_waits_for_the_vpn_path \
        tests/test_daemon.py::test_new_subscription_is_fetched_at_once \
        tests/test_daemon.py::test_subscription_errors_reach_the_status \
        tests/test_daemon.py::test_subscription_failure_is_notified_only_when_it_lasts \
        tests/test_daemon.py::test_background_build_error_keeps_working_config \
        tests/test_daemon.py::test_slow_subscription_poll_runs_outside_the_step \
        tests/test_daemon.py::test_refresh_waits_for_the_previous_completed_poll_to_be_applied \
        tests/test_daemon.py::test_manual_refresh_survives_a_source_change_during_a_subscription_poll \
        tests/test_daemon.py::test_background_build_keeps_status_and_applies_in_main \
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

Укажите абсолютный `TEST_PY` из принятой среды Python 3.12 с зависимостями `tests/requirements-ci.txt` и PyQt6/QtSvg. Используйте тот же образ и версии ПО, что в R4. По возможности выберите период с меньшей фоновой нагрузкой. Запишите длительность и нагрузку. При наличии полного JUnit с `cf73ad6b` передайте путь в `XGW_BASELINE_JUNIT` для сверки состава и пропусков. Сравните точный состав nodeid с объединённым JUnit R4, если он доступен. Покрытие сравните с результатом R4, 88,34% строк и 82,55% ветвей.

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

Критерий PASS — в первом полном прогоне семь групп JUnit, 4 833 случая, ноль падений и сохранённое покрытие строк и ветвей. Группа unit содержит 4 745 случаев, без тестов главного экрана. В шести Qt-группах 88 успешных случаев, включая 17/17 в `junit-test_vpn_ui_dashboard.xml`. Все 17 целевых случаев должны пройти в составе unit. Ожидается тот же набор из 66 пропусков. Дополнительный пропуск по сравнению с `cf73ad6b` относится к `test_wireguard_only_config_is_accepted_by_sing_box`, который требует живой среды с ядрами. Укажите доступность прежнего JUnit и объясните новые расхождения.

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

После остановки VM сверьте хеш принятого образа повторно. Опубликуйте `docs/reports/<UTC>_p1-noble-panel-integration-r5.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла, SHA-256 образа и `source.tar`, версии среды, нагрузку и длительность. Запишите исходы PIN, IMAGE, PACKAGES, DAEMON_TARGET, UNIT_QT, CI_REPORTS и REPORT_GUARDS с числами по каждой группе. Если шаг заблокирован, опишите недостающий ресурс и незавершённый остаток.

Для сквозного теста API, Web и Android и двух сборок укажите принятые в R2 и перенесённые в R4 результаты вместе со сверкой исходников из этапа A. В манифест поставки изменённые файлы проверки не входят. Прогон выполняется без sudo. Рабочую установку и принятый образ сохраните в исходном состоянии. Сохраните локально логи и JUnit. После проверки удалите только свои временные копии.
