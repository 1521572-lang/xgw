# ThinkCentre · P1 · сводная приёмка панели на Noble VM · R2

Flash, выполните повторную сводную приёмку. В [первом проходе](https://github.com/1521572-lang/xgw/blob/1586dc9d67cc17c4e4f78c4b1f97fd52083ae815/docs/reports/2026-12-13T0246Z_p1-noble-panel-integration.md) на `989179ba` прошли 4 764 случая, три теста демона упали, 66 пропущены. Каждая из трёх ошибок исчезла в трёх отдельных повторах. Пять групп Qt, сценарий панели и телефона, 39 проверок Web и Android и две сборки архива на хосте прошли. Полная принятая база `cf73ad6b` содержит 4 660 случаев, 4 595 успехов и 65 пропусков. [Отчёт полной приёмки P1](https://github.com/1521572-lang/xgw/blob/c364c950f03d4c646da7e4e958497b00e0bb31ac/docs/reports/2026-12-12T1250Z_p1-noble-release-r2.md).

R2 меняет три теста в `tests/test_daemon.py`. Фоновый опрос проверяется по состоянию одного задания до и после его отпускания. Сценарии переключения маршрута устройства и возврата запасного по рейтингу сверяют применённый конфиг после завершения сборки.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-panel-integration-r2-2026-12-13-fb306e87` |
| Кандидат | `fb306e873639fbb8aa88158e5f3073dffb39b03e` |
| Родитель и предок бандла | `9ad8f108ded87537e39975f5b5be315b7d2da9ab` |
| Последняя полная приёмка | `cf73ad6bd87a7b6ef0933c9792ee903c39aa337e` |
| Кандидат первого прохода | `989179baa724b0360a3cc70b2954de91a5dd2802` |
| Ветка бандла | `refs/heads/test/p1-noble-panel-integration-r2-20261213` |
| SHA-256 бандла | `5fc3868c37303da774f2ffb4b110b05ae4c1e5cbd093b64974d8cc0d4e4e742c` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки и `XGW_ACCEPTED_VM_IMAGE` с абсолютным путём к принятому qcow2. После закрепления перенесите в гостя `source.tar` и его контрольную сумму через используемый на стенде локальный обмен. Запустите производный диск без сетевого адаптера, например с `-nic none` в QEMU.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите абсолютный путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=fb306e873639fbb8aa88158e5f3073dffb39b03e
parent=9ad8f108ded87537e39975f5b5be315b7d2da9ab
baseline=cf73ad6bd87a7b6ef0933c9792ee903c39aa337e
previous=989179baa724b0360a3cc70b2954de91a5dd2802
ref=refs/heads/test/p1-noble-panel-integration-r2-20261213
card=docs/handoff/P1-NOBLE-PANEL-INTEGRATION-R2-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p1-noble-panel-integration-r2.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-noble-release.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 5fc3868c37303da774f2ffb4b110b05ae4c1e5cbd093b64974d8cc0d4e4e742c \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$baseline" "$code"
git -C "$repo" merge-base --is-ancestor "$previous" "$code"
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = tests/test_daemon.py
git -C "$repo" diff --quiet "$previous" "$code" -- src android vpn_ui packaging .github third_party config.example.toml
git -C "$repo" diff --name-status "$baseline" "$code" -- src/ tests/ packaging/ android/ vpn_ui/ .github/
git -C "$repo" archive -o "$pin_dir/source.tar" "$code"
(cd "$pin_dir" && sha256sum source.tar >source.tar.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-integration-r2-test.qcow2"
printf 'IMAGE=PASS\n'
~~~

В госте задайте `XGW_INPUT_DIR` с абсолютным путём к переданным файлам. Фазы B–F независимы после `PIN`, `IMAGE` и `PACKAGES`. Целевые повторы C удобно выполнить перед полным прогоном E. При недоступном инструменте одной фазы выполните доступные фазы и запишите причину блокировки.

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

## B. Две сборки Linux-архива

Используйте инструменты из `packaging/README.md` и обычного пользователя. Сборку выполняйте из двух отдельных распаковок того же `source.tar` с различными рабочими каталогами, каталогами назначения и временными каталогами. Сборщик проверяет CLI из распакованного архива. Если в принятом гостевом образе по-прежнему отсутствуют зависимости, выполните тот же блок на ThinkCentre обычным пользователем с новым `work=$(mktemp -d /var/tmp/xgw-release-build.XXXXXXXX)` и `XGW_INPUT_DIR` на проверенный `source.tar` из фазы A. Укажите среду сборки и недостающие зависимости. Образ и системные пакеты сохраняйте в исходном состоянии.

~~~bash
bash -euo pipefail -s -- "$work" "$XGW_INPUT_DIR/source.tar" <<'BUILD' || printf 'ARCHIVE=FAIL\n'
work=$1
source_archive=$2
archive=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
for attempt in a b; do
    mkdir "$work/build-$attempt" "$work/tmp-$attempt"
    tar -xf "$source_archive" -C "$work/build-$attempt"
    (
        cd "$work/build-$attempt"
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 TMPDIR="$work/tmp-$attempt" \
            timeout -k 10s 12m /usr/bin/python3 -I -B packaging/build_release.py \
            --output "$work/dist-$attempt"
    ) >"$work/build-$attempt.log" 2>&1
    (cd "$work/dist-$attempt" && sha256sum --strict -c -- "$archive.sha256")
done
cmp -- "$work/dist-a/$archive" "$work/dist-b/$archive"
cmp -- "$work/dist-a/$archive.sha256" "$work/dist-b/$archive.sha256"
printf 'ARCHIVE=PASS\n'
cat "$work/dist-a/$archive.sha256"
BUILD
~~~

Для `ARCHIVE=PASS` обе сборки должны завершиться штатно. Сравните архивы и файлы контрольных сумм. Укажите общий SHA-256 и сведения об инструментах из `bundle.json`. На инструментах первого прохода ожидается `ce9eb6691b3895a0b84d84c916fb36a5adcf139716e6e6fe8e4dbe31c17f4f66`. Объясните расхождение, если хеш изменится.

## C. Целевые повторы трёх тестов демона

В госте задайте `TEST_PY` из принятой среды Python 3.12. Выполните пять прогонов по три сценария в новых процессах с отдельным временным окружением. Используйте coverage с ветвями, как в полном наборе. Ожидается 15/15, без пропусков.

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
        timeout -k 15s 5m "$TEST_PY" -B -P -m coverage run --branch --source=src/xgw,vpn_ui \
        -m pytest -o addopts= -p no:cacheprovider -q --basetemp "$sandbox/pytest" \
        --junitxml="$work/target-$round.xml" \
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

В отчёте приведите число выполненных сценариев по каждому раунду. При ошибке сохраните первый nodeid, сообщение и JUnit раунда. Запишите исходы повторов отдельно от исхода полного набора.

## D. Сквозная проверка API

В госте задайте `TEST_PY` из принятой среды Python 3.12. Используется только loopback и подменённый демон. Фаза независима от сборки.

~~~bash
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
cd "$work/source"
export QT_QPA_PLATFORM=offscreen
check_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS= PYTHONPATH="$PWD:$PWD/src" \
    XGW_ROOT="$work/integration-root" XDG_CONFIG_HOME="$work/integration-config" \
    timeout -k 15s 120s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q \
    --basetemp "$work/integration-pytest" --junitxml="$work/integration.xml" \
    tests/test_appapi.py::test_panel_and_phone_keep_working_during_journal_recovery \
    >"$work/integration.log" 2>&1 || check_rc=$?
printf 'PANEL_INTEGRATION RC=%s\n' "$check_rc"
~~~

В зачёт идёт один выполненный тест. Сверьте обе части чтения в момент сбоя, постановку по отпечатку, отсутствие ложных отказов чтения трафика и FreePool, появление обоих событий после исправления доступа к журналу и отсутствие повторной заявки.

## E. Полный Unit and Qt и проверка отчётов

В госте укажите абсолютный `TEST_PY` из принятого тестового окружения с зависимостями `tests/requirements-ci.txt` и PyQt6/QtSvg. Штатный сценарий выделяет отдельный процесс для каждой группы Qt и временный префикс XGW. По возможности используйте окно с меньшей фоновой нагрузкой и запишите нагрузку и длительность unit-группы в отчёте. При наличии сохранённого общего JUnit приёмки на cf73ad6b передайте его абсолютный путь в `XGW_BASELINE_JUNIT`.

~~~bash
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
cd "$work/source"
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

Сведите все шесть групп JUnit и все девять сценариев учёта штатным помощником. Сравните список тестов, причины пропусков и дроби покрытия строк и ветвей с cf73ad6b. Новые тесты и переименованные параметры объясните по diff и nodeid. Ожидается тот же состав, что в первом проходе R1, 4 833 случая, и отсутствие падений. Для 66 пропусков укажите причины и поясните разницу с 65 у `cf73ad6b`, если обе сводки JUnit доступны. В сравнении учтите замену `test_server_dns_uses_applied_public_address_after_restart` на `test_server_dns_does_not_repin_undated_applied_address_after_restart`. При недоступном старом JUnit укажите опубликованные числа и ограничение сравнения. При падении запишите точный nodeid и первое сообщение. Отдельный повтор допускается для диагностики и сохраняет исход полного прохода.

## F. Web и Android на фикстурах

Из распаковки проверенного source.tar выполните `node --test tests/test_panel_reads_web.cjs`. Используйте Node с node:test. Если Node есть только на хосте, распакуйте архив в отдельный временный каталог обычного пользователя и выполните там. Эти тесты используют заглушки браузера и не обращаются к телефону или внешней сети. Ожидается 39/39, включая очередь, диагностику и журнал в Web и Android.

## G. Отчёт

После остановки VM сверьте хеш принятого образа повторно. Опубликуйте `docs/reports/<UTC>_p1-noble-panel-integration-r2.md` в `docs/thinkcentre-updates`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла, SHA-256 образа и архива исходников, версии ПО и длительность. Запишите исходы PIN, IMAGE, PACKAGES, ARCHIVE, DAEMON_TARGET, PANEL_INTEGRATION, UNIT_QT, CI_REPORTS и WEB, число проверок и пропусков. При блокировке фазы укажите недостающий ресурс, выполненные фазы и остаток.

Рабочая установка и слияние в main требуют отдельного решения владельца. Сохраните исходные отчёты и сборки локально. После проверки удалите только свои временные копии.
