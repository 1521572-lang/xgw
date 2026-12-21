# ThinkCentre · P2 · Полный прогон YouTube с VPN, FreePool и проверки systemd

Flash, проверьте общую ревизию после [приёмки systemd](https://github.com/1521572-lang/xgw/blob/fb0441b5b56e5cb35b7d5501fcaa44318bdff6ea/docs/reports/2026-12-21T0025Z_p1-systemd-readiness-recheck.md). У старого базового JUnit нет новых сценариев. С помощью `--require-passed` сверьте точные имена и параметры случаев из четырёх свежих JUnit с результатом полного Unit and Qt. Сохраните совместимость прежней сводки и проверку исторического JUnit.

Только одноразовая Ubuntu 24.04 VM без сети. На хосте разрешены подготовка тестового клона и дисков, сверка Git, работа с VM и публикация отчёта. Не обращаться к рабочему XGW, панели, настройкам, трафику или systemd хоста. Не выполнять на хосте sudo. Не выполнять слияние, выпуск, пересборку уже принятого архива или установку. `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`. По последней живой сверке `SYSTEMD_RELOAD_PENDING` остаётся открытым.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-combined-ci-evidence-2026-12-21-7b521154` |
| Предыдущий отчёт | `fb0441b5b56e5cb35b7d5501fcaa44318bdff6ea` |
| Предыдущее ТЗ | `1caf101f5e2f176431e7c8a00bf237cab31faf4d` |
| Кандидат | `7b521154ee2dc5a1167867ce3d754740a95c00cd` |
| Родитель и предок бандла | `01ff4be903de2e0a05e79898e46d8bd4ffba8fdc` |
| Ветка бандла | `refs/heads/codex/combined-ci-evidence-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-combined-ci-evidence.bundle` |
| SHA-256 бандла | `58fa83a75573168e11fac8c9297ccc2271f9de7ba6a450787ab81c4dcdccc243` |
| SHA-256 candidate.tar | `aeb48aea551adc4756d7942766032428b5e0651477bade11cd364a917631e509` |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ревизия принятого архива и отчёт | `6911124241835b31c2b8ce22f156f4b217a1a977` и `3836f8903b8ca4da3cfe6215b46a39488f50fc0c` |
| SHA-256 принятого архива обновления | `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| SHA-256 базового JUnit | `47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d`, `dfa17b974bcf5385ef2be07eaf055e5df27599fb`, 5 539 случаев |

## A. Закрепление и сравнение поставки

В полном тестовом клоне задайте `TASK_SHA` коммита публикации этой карточки и `XGW_NOBLE_IMAGE`. Используйте тот же кеш Qt и сохранённый базовый JUnit, что в [предыдущем полном прогоне](../reports/2026-12-20T0835Z_p1-release-integration-preflight-r2.md). Проверьте кеш, запись, инвентарь и JUnit до и после. Создайте новый оверлей. Образ, кеш, базовый JUnit и все входы неизменяемы.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=7b521154ee2dc5a1167867ce3d754740a95c00cd
parent=01ff4be903de2e0a05e79898e46d8bd4ffba8fdc
accepted=6911124241835b31c2b8ce22f156f4b217a1a977
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=fb0441b5b56e5cb35b7d5501fcaa44318bdff6ea
ref=refs/heads/codex/combined-ci-evidence-20261221
card=docs/handoff/P2-COMBINED-CI-EVIDENCE-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-combined-ci-evidence.bundle
pin=$(mktemp -d /var/tmp/xgw-combined-ci.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor 1caf101f5e2f176431e7c8a00bf237cab31faf4d "$report"
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor 3836f8903b8ca4da3cfe6215b46a39488f50fc0c "$task"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T0025Z_p1-systemd-readiness-recheck.md)" = "$report"
git show 1caf101f5e2f176431e7c8a00bf237cab31faf4d:docs/handoff/artifacts/xgw-p1-systemd-readiness-recheck.bundle | sha256sum | grep -Fx 'cae245687af727e4666e0a66bf56a03d58eaca559167421103ff97c864d849cc  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 58fa83a75573168e11fac8c9297ccc2271f9de7ba6a450787ab81c4dcdccc243 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/release_ci_summary.py tests/test_release_ci_summary.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' aeb48aea551adc4756d7942766032428b5e0651477bade11cd364a917631e509 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
    | tee "$pin/target-heads.txt"
tar -xOf "$pin/input/candidate.tar" docs/helpers/release_integration_preflight.py >"$pin/tree.py"
tree_rc=0
/usr/bin/python3 -I -B "$pin/tree.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$accepted" --candidate "$code" --target "$target" \
    >"$pin/TREE.json" || tree_rc=$?
printf 'PIN=PASS TREE_RC=%s\n' "$tree_rc"
tar -xOf "$pin/input/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$XGW_NOBLE_IMAGE" "$pin/system.qcow2"
~~~

В `TREE.json` ожидаются `ok=true`, 710/710 входов, пустые added/removed/changed **относительно `69111242`**, расхождения 0/3 для принятого архива и 0/8 для общей вершины обеих веток. Сравнение состава с v0.2.0 уже показало девять изменений. Запишите фактические головы обеих веток и при расхождении отметьте `TARGET_HEADS=CHANGED`. Остальные независимые фазы выполните на закреплённых SHA. При нарушении PIN или изоляции не запускайте код.

## B. Четыре целевых JUnit и полный Unit and Qt

Запустите VM с `-nic none` и последовательным журналом с загрузки. Передайте каталог `$pin/input` и базовый JUnit через диск `readonly=on`, монтирование `ro,noatime`. Задайте в госте `XGW_INPUT_DIR`, `XGW_BASELINE_JUNIT` и `TEST_PY` из принятого окружения Python 3.12 с PyQt6, pytest и coverage. Запускать обычным пользователем. На полный прогон выделено до пяти часов с учётом времени предыдущей приёмки. Не прерывайте активный прогон из-за интервала опроса отчётов.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
[[ "${XGW_BASELINE_JUNIT:?}" = /* && -r "$XGW_BASELINE_JUNIT" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
for input in "$XGW_INPUT_DIR" "$XGW_BASELINE_JUNIT"; do
    [[ "$(findmnt -n -o OPTIONS --target "$input")" =~ (^|,)ro(,|$) ]]
done
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' aeb48aea551adc4756d7942766032428b5e0651477bade11cd364a917631e509 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
printf '%s  %s\n' 47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d \
    "$XGW_BASELINE_JUNIT" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-ci.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"

run_focus_group() {
    local label=$1 rc=0
    shift
    env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        XGW_ROOT="$work/root-$label" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 20m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q --tb=short --junitxml="$work/$label.xml" "$@" >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
run_focus_group TARGET tests/test_release_ci_summary.py
run_focus_group CONTRACT tests/test_release_integration_preflight.py \
    tests/test_release_archive_gui.py tests/test_release_systemd_recheck.py \
    tests/test_zapret2.py::test_selected_route_scope_and_priorities \
    tests/test_zapret2_panel.py::test_youtube_scope_names_only_the_configured_domain_set
run_focus_group GUI tests/test_gui_qt.py::test_zapret2_primary_keeps_vpn_and_separates_gateway_actions \
    tests/test_gui_qt.py::test_zapret2_youtube_presets_only_edit_the_draft
run_focus_group DASHBOARD tests/test_vpn_ui_dashboard.py::test_pool_sidebar_defaults_to_fresh_replies \
    tests/test_vpn_ui_dashboard.py::test_preview_renders_zapret2_on_open_and_refresh

ci_rc=0
XGW_CI_QT_TIMEOUT=30m timeout -k 30s 300m bash tests/run_unit_ci.sh "$TEST_PY" "$work/unit-qt" \
    >"$work/UNIT-QT.log" 2>&1 || ci_rc=$?
printf 'UNIT_QT RC=%s\n' "$ci_rc" | tee -a "$work/rc.log"
summarize_ci() {
    local label=$1 rc=0
    shift
    PYTHONPATH=.:src:tests "$TEST_PY" -B -P -m docs.helpers.release_ci_summary \
        "$work/unit-qt" --baseline "$XGW_BASELINE_JUNIT" "$@" \
        >"$work/$label.json" 2>"$work/$label.err" || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
summarize_ci LEGACY
summarize_ci UNIT_SUMMARY --require-passed "$work/TARGET.xml" --require-passed "$work/CONTRACT.xml" \
    --require-passed "$work/GUI.xml" --require-passed "$work/DASHBOARD.xml"
summarize_ci DUPLICATE --require-passed "$work/GUI.xml" --require-passed "$work/GUI.xml"
~~~

| Фаза | Критерий |
| --- | --- |
| TARGET | 17/17, включая 11 новых сценариев. Замена параметра или модуля не должна скрывать пропавший случай. Сбой целевой проверки, пропуск в любом прогоне, повреждение и дублирование JUnit отвергаются. |
| CONTRACT | 98/98, по порядку 5 + 68 + 18 + 1 + 6. |
| GUI и DASHBOARD | 2/2 и 3/3 в разных процессах. В DASHBOARD входят обе темы и список ответивших серверов. |
| UNIT_QT | Все семь групп RC=0, полный JUnit и coverage.xml. Укажите passed, failure, error, skipped по каждой группе, строки и ветви покрытия. Разберите отличия от 5 504 passed и 96 skipped прошлого полного прогона. |
| LEGACY | RC=0, `ok=true`, нет поля `focus`. Девять прежних обязательных регрессий прошли, `baseline_cases=5539`, пустые `missing_tests` и `new_skips`. |
| UNIT_SUMMARY | RC=0, `ok=true`. За вычетом поля `focus` объект совпадает с LEGACY. В `focus` ожидаются `ok=true`, `reports=4`, `cases=120` и пустые `missing_tests`, `focus_not_passed`, `combined_not_passed`. Все четыре исходных RC=0, ни одного пропуска. |
| DUPLICATE | При полном валидном прогоне повтор одного файла даёт RC=2, `ok=false`, `error=invalid_or_inconsistent_release_reports`. При отсутствующих данных эта фаза не доказана. |

Сохраните первый результат независимо от диагностических повторов, ничего не подменяйте. Для каждого неполного этапа укажите причину и код. Если отсутствует требуемый артефакт, не подставляйте другой JUnit. Зафиксируйте SHA-256 итогового и четырёх целевых JUnit для дальнейшей сверки. Все XML и логи оставьте локально.

## C. Завершение и отчёт

Сохраните JUnit, логи и код каждой фазы. До и после выключения сверьте входы. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/system.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
~~~

После проверки диска и хешей удалите созданные временные диски и каталог подготовки. Опубликуйте один обезличенный `docs/reports/<UTC>_p2-combined-ci-evidence.md` в `docs/thinkcentre-updates` при любом исходе. Укажите полные SHA ТЗ, предыдущего отчёта, кандидата, родителя и ревизии архива, SHA-256 бандла, tar, образа, кеша и JUnit. Приведите PIN, TARGET_HEADS, TREE, IMAGE, PACKAGES, OFFLINE_GUEST, результаты таблицы, CLEANUP, SHUTDOWN, HOST_RELOAD=SKIPPED и APPLY=SKIPPED. Не публикуйте локальные пути, конфигурации и сырые журналы. Успех этой проверки не снимает блокировку установки на ThinkCentre и не разрешает слияние.
