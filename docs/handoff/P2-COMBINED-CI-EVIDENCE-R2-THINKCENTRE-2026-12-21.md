# ThinkCentre · P2 · Остановка опроса подписок и полный Unit and Qt · R2

Flash, по [первому отчёту](https://github.com/1521572-lang/xgw/blob/86b4b37910df5969b7b75cda90a45db54a425d11/docs/reports/2026-12-21T0400Z_p2-combined-ci-evidence.md) 120 целевых проверок прошли, а полный прогон дал один отказ в `test_stop_during_a_subscription_poll_ends_it_at_once[off]`. Прежние 2,3408 с включали работу до сигнала и повторное открытие SQLite тестом. Доля этих затрат в отказе неизвестна. Три успешных изолированных повтора не закрывают общий результат.

Изменён только `tests/test_daemon.py`. Используйте реальное монотонное время от `ShutdownTiming.request()` в подмене подписки до возврата `Daemon.run` со всеми фазами очистки. Условие `stop_s < 2` строгое, без округления. Проверки отмены, одного шага, отсутствия следующего запроса, применения, ошибок, событий и изменений инвентаря выполняются до порога. Проконтролируйте, что задержка в очистке по-прежнему приводит к отказу.

**Граница хоста обязательна.** В первом отчёте зафиксировано применение `sudo -n renice` на хосте вопреки ТЗ. Для R2 оставить приоритет QEMU штатным. Нельзя использовать sudo на хосте и менять приоритет или класс планирования. При нехватке ресурса указать конкретный блокер. Не ускорять прогон административными командами. Зафиксировать `HOST_SUDO=SKIPPED` и `PRIORITY_CHANGE=SKIPPED` только если это действительно так. При отступлении описать его и не ставить общий PASS.

Только одноразовая Ubuntu 24.04 VM без сети. На хосте разрешены подготовка тестового клона и дисков, сверка Git, работа с VM и публикация отчёта. Не обращаться к рабочему XGW, панели, настройкам, трафику или systemd хоста. Не выполнять на хосте sudo. Не выполнять слияние, выпуск, пересборку уже принятого архива или установку. `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`. По последней живой сверке `SYSTEMD_RELOAD_PENDING` остаётся открытым.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-combined-ci-evidence-r2-2026-12-21-3b892a6d` |
| Предыдущий отчёт | `86b4b37910df5969b7b75cda90a45db54a425d11` |
| Предыдущее ТЗ | `cb0f00f32bd20fe95044d5d99d779d548ed6a326` |
| Кандидат | `3b892a6d0e6e2cad7d7f4ddc02afac7bcb1f0a7f` |
| Родитель и предок бандла | `7b521154ee2dc5a1167867ce3d754740a95c00cd` |
| Ветка бандла | `refs/heads/codex/subscription-stop-timing-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-combined-ci-evidence-r2.bundle` |
| SHA-256 бандла | `59bb038a2574375c96f8ceda55e7c5c57059f82f1523e3c5bbd599d9ba3e4216` |
| SHA-256 candidate.tar | `34d1a49f7cdfaed04499cdc40ee4d1bd3a59fdaf079866ef8c25bcf0ed716e75` |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ревизия принятого архива и отчёт | `6911124241835b31c2b8ce22f156f4b217a1a977` и `3836f8903b8ca4da3cfe6215b46a39488f50fc0c` |
| SHA-256 принятого архива обновления | `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| SHA-256 базового JUnit | `47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d`, `dfa17b974bcf5385ef2be07eaf055e5df27599fb`, 5 539 случаев |

## A. Закрепление и сравнение поставки

В полном тестовом клоне задайте `TASK_SHA` коммита публикации этой карточки, `XGW_NOBLE_IMAGE` и каталог `XGW_QT_CACHE` с тремя закреплёнными файлами. Используйте тот же кеш Qt и сохранённый базовый JUnit, что в [предыдущем полном прогоне](../reports/2026-12-20T0835Z_p1-release-integration-preflight-r2.md). Проверьте кеш, запись, инвентарь и JUnit до и после. Если сохранился JUnit из первого прогона, передайте и его на диске для дополнительной сверки. Создайте новый оверлей. Образ, кеш, базовый JUnit и все входы неизменяемы.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=3b892a6d0e6e2cad7d7f4ddc02afac7bcb1f0a7f
parent=7b521154ee2dc5a1167867ce3d754740a95c00cd
accepted=6911124241835b31c2b8ce22f156f4b217a1a977
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=86b4b37910df5969b7b75cda90a45db54a425d11
ref=refs/heads/codex/subscription-stop-timing-20261221
card=docs/handoff/P2-COMBINED-CI-EVIDENCE-R2-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-combined-ci-evidence-r2.bundle
pin=$(mktemp -d /var/tmp/xgw-combined-ci.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor cb0f00f32bd20fe95044d5d99d779d548ed6a326 "$report"
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor 3836f8903b8ca4da3cfe6215b46a39488f50fc0c "$task"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T0400Z_p2-combined-ci-evidence.md)" = "$report"
git show cb0f00f32bd20fe95044d5d99d779d548ed6a326:docs/handoff/artifacts/xgw-p2-combined-ci-evidence.bundle | sha256sum | grep -Fx '58fa83a75573168e11fac8c9297ccc2271f9de7ba6a450787ab81c4dcdccc243  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 59bb038a2574375c96f8ceda55e7c5c57059f82f1523e3c5bbd599d9ba3e4216 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' tests/test_daemon.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 34d1a49f7cdfaed04499cdc40ee4d1bd3a59fdaf079866ef8c25bcf0ed716e75 candidate.tar >"$pin/input/sources.sha256"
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
[[ "${XGW_QT_CACHE:?}" = /* ]]
printf '%s  %s\n' \
    5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb unit-qt-base.qcow2 \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 unit-qt-base.json \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt \
    >"$pin/cache.sha256"
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
mkdir "$pin/tools"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" \
    docs/helpers/noble_vm_shutdown.py docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py
(cd "$pin/tools" && env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=. \
    /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$XGW_QT_CACHE" --work "$pin/guest" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
    --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89)
test -f "$pin/guest/trial.qcow2"
~~~

В `TREE.json` ожидаются `ok=true`, 710/710 входов, пустые added/removed/changed **относительно `69111242`**, расхождения 0/4 для принятого архива и 0/9 для общей вершины обеих веток. Сравнение состава с v0.2.0 уже показало девять изменений. Запишите фактические головы обеих веток и при расхождении отметьте `TARGET_HEADS=CHANGED`. Остальные независимые фазы выполните на закреплённых SHA. При нарушении PIN или изоляции не запускайте код.

## B. Проверка границ замера, пять целевых JUnit и полный Unit and Qt

Запустите только `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с загрузки. Передайте каталог `$pin/input` и базовый JUnit через диск `readonly=on`, монтирование `ro,noatime`. Задайте в госте `XGW_INPUT_DIR`, `XGW_BASELINE_JUNIT` и `TEST_PY` из принятого окружения Python 3.12 с PyQt6, pytest и coverage. Запускать обычным пользователем. На полный прогон выделено до пяти часов с учётом времени предыдущей приёмки. Не прерывайте активный прогон из-за интервала опроса отчётов.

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
printf '%s  %s\n' 34d1a49f7cdfaed04499cdc40ee4d1bd3a59fdaf079866ef8c25bcf0ed716e75 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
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
poll=tests/test_daemon.py::test_stop_during_a_subscription_poll_ends_it_at_once
# Контрольные задержки только в отдельных процессах. Время монотонных часов не подменять.
mkdir "$work/controls"
cat >"$work/controls/poll_control.py" <<'PY'
import os
import time

import pytest

from xgw.daemon import Daemon


@pytest.fixture(autouse=True)
def add_delay(monkeypatch):
    stage = os.environ["CONTROL_STAGE"]
    assert stage in {"before", "background"}
    name = "run" if stage == "before" else "_drain_background_on_stop"
    original = getattr(Daemon, name)

    def delayed(self, *args, **kwargs):
        print("POLL_CONTROL", stage, flush=True)
        time.sleep(2.2)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Daemon, name, delayed)
PY
for stage in before background; do
    rc=0
    env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        XGW_ROOT="$work/root-$stage" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=".:src:tests:$work/controls" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        CONTROL_STAGE="$stage" QT_QPA_PLATFORM=offscreen timeout -k 10s 5m \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -p poll_control \
        -q -s --tb=long "${poll}[off]" >"$work/CONTROL-$stage.log" 2>&1 || rc=$?
    printf 'CONTROL_%s RC=%s\n' "$stage" "$rc" | tee -a "$work/rc.log"
done
# Два обычных варианта и три соседних контракта, без плагина с задержками.
run_focus_group POLL -s "$poll" \
    tests/test_daemon.py::test_daemon_stop_records_phases_from_the_first_signal \
    tests/test_daemon.py::test_daemon_stop_waits_for_background_release_before_flushing \
    tests/test_daemon.py::test_daemon_stop_uses_one_deadline_for_pending_workers
for seed in 1 2 3; do
    rc=0
    env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        XGW_ROOT="$work/root-repeat-$seed" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONHASHSEED="$seed" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        COVERAGE_FILE="$work/repeat-$seed.coverage" QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 5m "$TEST_PY" -B -P -m coverage run --branch --source=src/xgw,vpn_ui \
        -m pytest -o addopts= -p no:cacheprovider -q -s --tb=long "$poll" \
        >"$work/REPEAT-$seed.log" 2>&1 || rc=$?
    printf 'REPEAT_%s RC=%s\n' "$seed" "$rc" | tee -a "$work/rc.log"
done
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
    --require-passed "$work/GUI.xml" --require-passed "$work/DASHBOARD.xml" --require-passed "$work/POLL.xml"
summarize_ci DUPLICATE --require-passed "$work/GUI.xml" --require-passed "$work/GUI.xml"
~~~

| Фаза | Критерий |
| --- | --- |
| CONTROL_before | Один маркер `POLL_CONTROL before`. Задержка до входа в исходный `Daemon.run`, `before_stop_s` не меньше 2,2 с, `total_s` больше 2 с, `stop_s` меньше 2 с, RC=0. |
| CONTROL_background | Один маркер `POLL_CONTROL background`, задержка во время завершения фоновых задач. Ожидается **только** отказ `assert 0 <= stop_s < 2`, RC=1, `stop_s` не меньше 2,2 с, `phases_s.background` не меньше 2,2 с. Любая другая ошибка не подтверждает контроль. |
| POLL и REPEAT | 5/5 и 6/6 с coverage соответственно. По строкам `POLL_STOP` отдельно для off и auto приведите диапазоны `before_stop_s`, `stop_s`, `reopen_s` и `total_s`, фазы для самого медленного завершения. Отмена подтверждена, `failed_phases=[]`, каждое `stop_s` строго меньше 2 с. |
| TARGET | 17/17 для помощника сводки. |
| CONTRACT | 98/98, по порядку 5 + 68 + 18 + 1 + 6. |
| GUI и DASHBOARD | 2/2 и 3/3 в разных процессах. В DASHBOARD входят обе темы и список ответивших серверов. |
| UNIT_QT | Все семь групп RC=0, полный JUnit и coverage.xml. Укажите passed, failure, error, skipped по каждой группе, строки и ветви покрытия. Ожидается тот же набор из 5 648 случаев, при сохранении 96 штатных пропусков — 5 552 passed. Проверьте оба варианта опроса и разберите каждое отличие. |
| LEGACY | RC=0, `ok=true`, нет поля `focus`. Девять прежних обязательных регрессий прошли, `baseline_cases=5539`, пустые `missing_tests` и `new_skips`. |
| UNIT_SUMMARY | RC=0, `ok=true`. За вычетом поля `focus` объект совпадает с LEGACY. В `focus` ожидаются `ok=true`, `reports=5`, `cases=125` и пустые `missing_tests`, `focus_not_passed`, `combined_not_passed`. Все пять исходных RC=0, ни одного пропуска. |
| DUPLICATE | При полном валидном прогоне повтор одного файла даёт RC=2, `ok=false`, `error=invalid_or_inconsistent_release_reports`. При отсутствующих данных эта фаза не доказана. |

Все контрольные и обычные запуски фиксируйте раздельно. Не включайте контролируемый отказ и повторные измерения в пять целевых JUnit. При реальном отказе сохраните строку утверждения и разбиение на фазы. Нельзя повышать лимит, исключать сценарий или заменять общий результат отдельным повтором.

При наличии сохранённого `junit.xml` из первого прогона передайте его read-only и сверьте SHA-256 `b1e223ac0b5a524e6b72a9fc2f5337d5d1eb6f0c902a28db20c5872d1c3055cc`. Дополнительно сравните его с текущим через `release_ci_summary --baseline`, ожидаются 5 648 прежних случаев и пустые списки missing_tests, added_tests, new_skips. Если файл недоступен, отметьте `PRIOR_INVENTORY=NOT_AVAILABLE`. Обязательная историческая база из 5 539 случаев остаётся прежней.

Сохраните первый результат независимо от диагностических повторов, ничего не подменяйте. Для каждого неполного этапа укажите причину и код. Если отсутствует требуемый артефакт, не подставляйте другой JUnit. Зафиксируйте SHA-256 итогового и пяти целевых JUnit для дальнейшей сверки. Все XML и логи оставьте локально.

## C. Завершение и отчёт

Сохраните JUnit, логи и код каждой фазы. До и после выключения сверьте входы. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/guest/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
~~~

После проверки диска и хешей удалите созданные временные диски и каталог подготовки. Опубликуйте один обезличенный `docs/reports/<UTC>_p2-combined-ci-evidence-r2.md` в `docs/thinkcentre-updates` при любом исходе. Укажите полные SHA ТЗ, предыдущего отчёта, кандидата, родителя и ревизии архива, SHA-256 бандла, tar, образа, кеша и JUnit. Приведите PIN, TARGET_HEADS, TREE, IMAGE, PACKAGES, OFFLINE_GUEST, результаты таблицы, PRIOR_INVENTORY, HOST_SUDO, PRIORITY_CHANGE, CLEANUP, SHUTDOWN, HOST_RELOAD=SKIPPED и APPLY=SKIPPED. Не публикуйте локальные пути, конфигурации и сырые журналы. Успех этой проверки не снимает блокировку установки на ThinkCentre и не разрешает слияние.
