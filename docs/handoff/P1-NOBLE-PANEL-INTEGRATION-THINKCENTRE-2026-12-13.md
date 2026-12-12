# ThinkCentre · P1 · сводная приёмка панели на Noble VM

Flash, выполните сводную приёмку текущего кандидата. С момента последней полной проверки изменились интерфейсы, очереди панели, диагностика и чтение из базы. Журнал принят по [отчёту R2](https://github.com/1521572-lang/xgw/blob/7ac8f510011010829440f85c17cf930946f29b1b/docs/reports/2026-12-12T2348Z_p2-panel-events-read-r2.md). Базовые 4 660 случаев, 4 595 успехов и 65 штатных пропусков зафиксированы в [предыдущей приёмке P1](https://github.com/1521572-lang/xgw/blob/c364c950f03d4c646da7e4e958497b00e0bb31ac/docs/reports/2026-12-12T1250Z_p1-noble-release-r2.md).

Добавлен один сквозной тест на локальных фикстурах. При отказе чтения журнала веб-панель сохраняет доступ к отчёту о трафике и списку FreePool. Подписанная команда телефона передаёт ровно одну заявку на одиночный замер. Восстановившийся журнал показывает сохранённое событие диагностики и одно событие команды.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-panel-integration-2026-12-13-989179ba` |
| Кандидат | `989179baa724b0360a3cc70b2954de91a5dd2802` |
| Родитель и предок бандла | `efb8b4adbfe4a4911b84b1e375e5dadeed23ec20` |
| Последняя полная приёмка | `cf73ad6bd87a7b6ef0933c9792ee903c39aa337e` |
| Принятый журнал R2 | `0a02ca4b18b053c10374d036f83271131be94330` |
| Ветка бандла | `refs/heads/test/p1-noble-panel-integration-20261213` |
| SHA-256 бандла | `f207a9b44e43c95dbb11288a9a4961e25d182802e6d15e0695d2b61f25cde85c` |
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
code=989179baa724b0360a3cc70b2954de91a5dd2802
parent=efb8b4adbfe4a4911b84b1e375e5dadeed23ec20
baseline=cf73ad6bd87a7b6ef0933c9792ee903c39aa337e
previous=0a02ca4b18b053c10374d036f83271131be94330
ref=refs/heads/test/p1-noble-panel-integration-20261213
card=docs/handoff/P1-NOBLE-PANEL-INTEGRATION-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p1-noble-panel-integration.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-noble-release.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' f207a9b44e43c95dbb11288a9a4961e25d182802e6d15e0695d2b61f25cde85c \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$baseline" "$code"
git -C "$repo" merge-base --is-ancestor "$previous" "$code"
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = tests/test_appapi.py
git -C "$repo" diff --quiet "$previous" "$code" -- src android vpn_ui packaging
git -C "$repo" diff --name-status "$baseline" "$code" -- src/ tests/ packaging/ android/ vpn_ui/ .github/
git -C "$repo" archive -o "$pin_dir/source.tar" "$code"
(cd "$pin_dir" && sha256sum source.tar >source.tar.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-integration-test.qcow2"
printf 'IMAGE=PASS\n'
~~~

В госте задайте `XGW_INPUT_DIR` с абсолютным путём к переданным файлам. Фазы B–E независимы после `PIN`, `IMAGE` и `PACKAGES`. При недоступном инструменте одной фазы выполните доступную фазу и запишите причину блокировки.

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

Используйте инструменты из `packaging/README.md` и обычного пользователя. Сборку выполняйте из двух отдельных распаковок того же `source.tar` с различными рабочими каталогами, каталогами назначения и временными каталогами. Сборщик проверяет CLI из распакованного архива.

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

Для `ARCHIVE=PASS` обе сборки должны завершиться штатно. Сравните архивы и файлы контрольных сумм. Укажите общий SHA-256 и сведения об инструментах из bundle.json.

## C. Сквозная проверка API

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

## D. Полный Unit and Qt и проверка отчётов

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

Сведите все шесть групп JUnit и все девять сценариев учёта штатным помощником. Сравните список тестов, причины пропусков и дроби покрытия строк и ветвей с cf73ad6b. Новые тесты и переименованные параметры объясните по diff и nodeid. При недоступном старом JUnit укажите опубликованные числа и ограничение сравнения. При падении запишите точный nodeid и первое сообщение. Допустим отдельный повтор для диагностики с отдельным JUnit.

## E. Web и Android на фикстурах

Из распаковки проверенного source.tar выполните `node --test tests/test_panel_reads_web.cjs`. Используйте Node с node:test. Если Node есть только на хосте, распакуйте архив в отдельный временный каталог обычного пользователя и выполните там. Эти тесты используют заглушки браузера и не обращаются к телефону или внешней сети. Ожидается 39/39, включая очередь, диагностику и журнал в Web и Android.

## F. Отчёт

После остановки VM сверьте хеш принятого образа повторно. Опубликуйте `docs/reports/<UTC>_p1-noble-panel-integration.md` в `docs/thinkcentre-updates`. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с SHA-256 бандла, SHA-256 образа и архива исходников, версии ПО и длительность. Запишите исходы PIN, IMAGE, PACKAGES, ARCHIVE, PANEL_INTEGRATION, UNIT_QT, CI_REPORTS и WEB, число проверок и пропусков. При блокировке фазы укажите недостающий ресурс, выполненные фазы и остаток.

Рабочая установка и слияние в main требуют отдельного решения владельца. Сохраните исходные отчёты и сборки локально. После проверки удалите только свои временные копии.
