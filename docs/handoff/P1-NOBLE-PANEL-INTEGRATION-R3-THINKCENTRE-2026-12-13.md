# ThinkCentre · P1 · сводная приёмка панели на Noble VM · R3

Flash, выполните полный Unit and Qt на принятой Noble VM. В R2 три исправленных теста демона прошли 15/15, прежние Qt-группы — 71/71, сквозной сценарий панели и телефона — 1/1, Web и Android — 39/39. Две сборки архива на ThinkCentre совпали с первым проходом. Общий unit-процесс завершился с SIGSEGV на `test_section_help_is_in_tooltips_only[566-dark]`. Все четыре варианта этого теста прошли 12/12 в отдельных повторах, модуль главного экрана прошёл 17/17 отдельно. Полный JUnit и покрытие R2 отсутствуют. [Отчёт R2](https://github.com/1521572-lang/xgw/blob/6b6eb4b3571d5dc45ec3d3f2c1dcc4945d756e92/docs/reports/2026-12-13T0538Z_p1-noble-panel-integration-r2.md).

В R3 главный экран и подсказки проверяются в собственном Qt-процессе, как остальные пять модулей Qt. Общая сводка требует по одному JUnit для каждой группы, проверяет принадлежность тестов и сверяет сумму с объединённым отчётом. Изоляция устраняет подтверждённое смешение групп. Причина SIGSEGV остаётся открытой до проверки.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-panel-integration-r3-2026-12-13-56f324bb` |
| Кандидат | `56f324bb01844e4a9e4c3a5c2b196452a605dd90` |
| Родитель и предок бандла | `106043ee0ecfbb5c8231ebcb16fd599e3c93f174` |
| Кандидат R2 | `fb306e873639fbb8aa88158e5f3073dffb39b03e` |
| Последняя полная приёмка | `cf73ad6bd87a7b6ef0933c9792ee903c39aa337e` |
| Ветка бандла | `refs/heads/test/p1-noble-panel-integration-r3-20261213` |
| SHA-256 бандла | `b25bc273a9469c08530a3175c42c4dfcee2fed219f74f9a3a10aa5ec8dec5f24` |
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
code=56f324bb01844e4a9e4c3a5c2b196452a605dd90
parent=106043ee0ecfbb5c8231ebcb16fd599e3c93f174
previous=fb306e873639fbb8aa88158e5f3073dffb39b03e
baseline=cf73ad6bd87a7b6ef0933c9792ee903c39aa337e
ref=refs/heads/test/p1-noble-panel-integration-r3-20261213
card=docs/handoff/P1-NOBLE-PANEL-INTEGRATION-R3-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p1-noble-panel-integration-r3.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-noble-release.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' b25bc273a9469c08530a3175c42c4dfcee2fed219f74f9a3a10aa5ec8dec5f24 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$baseline" "$code"
git -C "$repo" merge-base --is-ancestor "$previous" "$code"
expected=$(printf '%s\n' docs/helpers/release_ci_summary.py tests/run_unit_ci.sh)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" diff --quiet "$previous" "$code" -- src android vpn_ui packaging .github third_party config.example.toml pyproject.toml
git -C "$repo" archive -o "$pin_dir/source.tar" "$code"
(cd "$pin_dir" && sha256sum source.tar >source.tar.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-integration-r3-test.qcow2"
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

## B. Полный Unit and Qt

Укажите абсолютный `TEST_PY` из принятой среды Python 3.12 с зависимостями `tests/requirements-ci.txt` и PyQt6/QtSvg. Используйте тот же образ и версии ПО, что в R2. По возможности выберите период с меньшей фоновой нагрузкой. Запишите длительность и нагрузку. При наличии полного JUnit с `cf73ad6b` передайте путь в `XGW_BASELINE_JUNIT` для сверки состава и пропусков. Если сохранился объединённый JUnit R1, дополнительно сравните с ним точный состав nodeid. Покрытие сравните с числами R1 из отчёта, 88,31% строк и 82,52% ветвей.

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

Критерий PASS — в первом полном прогоне семь групп JUnit, 4 833 случая, ноль падений и сохранённое покрытие строк и ветвей. Группа unit содержит 4 745 случаев, без тестов главного экрана. В шести Qt-группах 88 успешных случаев, включая 17/17 в `junit-test_vpn_ui_dashboard.xml`. Три исправленных теста демона должны пройти в составе unit. Сверьте 66 пропусков с R1 и при возможности укажите причины отличия от 65 пропусков на `cf73ad6b`. В итогах отметьте доступность прежнего JUnit.

При незавершённой группе сохраните её код возврата, последние завершённые nodeid и первый сбой. Для SIGSEGV сохраните обезличенный стек основного потока и имена модулей расширений, если они записаны. Отметьте, успел ли упавший процесс создать свой JUnit и файл покрытия. Отдельные повторы служат диагностикой. В итогах сохраняйте результат первого полного прогона.

## C. Проверка сводки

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

## D. Отчёт

После остановки VM сверьте хеш принятого образа повторно. Опубликуйте `docs/reports/<UTC>_p1-noble-panel-integration-r3.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла, SHA-256 образа и `source.tar`, версии среды, нагрузку и длительность. Запишите исходы PIN, IMAGE, PACKAGES, UNIT_QT, CI_REPORTS и REPORT_GUARDS с числами по каждой группе. Если шаг заблокирован, опишите недостающий ресурс и незавершённый остаток.

Для сквозного теста API, Web и Android и двух сборок укажите результаты R2 и проверку совпадения исходников из этапа A. В манифест поставки изменённые файлы проверки не входят. Прогон выполняется без sudo. Рабочую установку и принятый образ сохраните в исходном состоянии. Сохраните локально логи и JUnit. После проверки удалите только свои временные копии.
