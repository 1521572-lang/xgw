# ThinkCentre · P2 · Диагностика зависших Qt-тестов в CI

Flash, проверьте штатный `tests/run_unit_ci.sh` после изменения порядка групп и ограничения времени Qt. В прошлом отчёте четыре отдельные группы прошли, а объединённые процессы завершились тайм-аутом. Штатный запуск теперь начинает с отдельных модулей Qt. Если одна группа зависнет, через заданный предел она завершится с ошибкой, следующие группы продолжат работу и сохранят свои JUnit. [Отчёт по однократному применению темы](https://github.com/1521572-lang/xgw/blob/1de37595b33087066c96c082fd9801afdf18cb05/docs/reports/2026-12-13T2227Z_p2-gui-single-stylesheet.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-ci-qt-timeout-2026-12-14-fce147bb` |
| Кандидат | `fce147bb0eedb5fd643d094c5b5723e7e3691d86` |
| Родитель и предок бандла | `129e77088a9cc7aa605ac5821a85989e15e2dcaf` |
| Принятый кандидат по применению темы | `d90d87031fded74f47f4a04243775586ef50b7da` |
| Ветка бандла | `refs/heads/test/p2-ci-qt-timeout-20261214` |
| SHA-256 бандла | `75c02091207fe1528b2c1b0d0ec679980184811bcfd7fe9c1cf86c7b4ba2922c` |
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
code=fce147bb0eedb5fd643d094c5b5723e7e3691d86
parent=129e77088a9cc7aa605ac5821a85989e15e2dcaf
previous=d90d87031fded74f47f4a04243775586ef50b7da
ref=refs/heads/test/p2-ci-qt-timeout-20261214
card=docs/handoff/P2-CI-QT-TIMEOUT-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p2-ci-qt-timeout.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-ci-qt-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 75c02091207fe1528b2c1b0d0ec679980184811bcfd7fe9c1cf86c7b4ba2922c \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github
expected=$(printf '%s\n' tests/run_unit_ci.sh)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-ci-qt-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-ci-qt.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent; do
    mkdir "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
~~~

## B. Управляемая остановка Qt-группы

Ниже имитатор заменяет только Python, вызываемый скриптом. Он читает реальный перечень групп, задерживает процесс `test_gui_qt`, оставляет минимальные отметки для остальных групп. На родителе ожидаются запуск UNIT первым и собственный код 3 имитатора. На кандидате GUI начинается первым, группа `test_gui_qt` ограничена двумя секундами и возвращает 124, а следующие Qt-группы и UNIT сохраняют свои JUnit. Итоговый JUnit и сводное покрытие отсутствуют в обоих неполных запусках.

~~~bash
cat >"$work/ci-python-stub" <<'PY'
#!/usr/bin/python3
import os
import sys
import time
from pathlib import Path

args = sys.argv[1:]
if "-c" in args:
    from docs.helpers.release_ci_summary import QT_SUITES
    print(*QT_SUITES, sep="\n")
    raise SystemExit(0)

group = next((arg.removeprefix("junit_suite_name=") for arg in args
              if arg.startswith("junit_suite_name=")), None)
if group is None:
    if args[-1] == "-":
        sys.stdin.read()
        raise SystemExit(0)
    raise SystemExit("unexpected CI command")
if group == "test_gui_qt":
    time.sleep(6)
    raise SystemExit(3)

junit = next(arg.removeprefix("--junitxml=") for arg in args if arg.startswith("--junitxml="))
Path(junit).write_text("<testsuite/>", encoding="utf-8")
Path(os.environ["COVERAGE_FILE"]).write_text("stub", encoding="utf-8")
PY
chmod 700 "$work/ci-python-stub"

for tree in parent candidate; do
    rc=0
    XGW_CI_QT_TIMEOUT=2s timeout -k 5s 45s bash "$work/$tree/tests/run_unit_ci.sh" \
        "$work/ci-python-stub" "$work/stub-$tree" >"$work/stub-$tree.log" 2>&1 || rc=$?
    printf 'STUB_%s RC=%s\n' "$tree" "$rc"
    mapfile -t outcomes < <(grep '^CI_SUITE=' "$work/stub-$tree.log")
    test "${#outcomes[@]}" -eq 7
    if [[ $tree == parent ]]; then
        test "$rc" -eq 3
        test "${outcomes[0]}" = 'CI_SUITE=unit RC=0'
        grep -Fxq 'CI_SUITE=test_gui_qt RC=3' "$work/stub-$tree.log"
    else
        test "$rc" -eq 124
        test "${outcomes[0]}" = 'CI_SUITE=test_gui_poll RC=0'
        test "${outcomes[6]}" = 'CI_SUITE=unit RC=0'
        grep -Fxq 'CI_SUITE=test_gui_qt RC=124' "$work/stub-$tree.log"
    fi
    test ! -e "$work/stub-$tree/junit-test_gui_qt.xml"
    test ! -e "$work/stub-$tree/junit.xml"
    test ! -e "$work/stub-$tree/coverage.xml"
    for suite in unit test_gui_poll test_vpn_ui_window test_vpn_ui_map_visibility \
        test_vpn_ui_sidebar test_vpn_ui_dashboard; do
        test -s "$work/stub-$tree/junit-$suite.xml"
    done
done
bad_rc=0
XGW_CI_QT_TIMEOUT=0s bash "$work/candidate/tests/run_unit_ci.sh" \
    "$work/ci-python-stub" "$work/stub-invalid" || bad_rc=$?
test "$bad_rc" -eq 2
test ! -e "$work/stub-invalid"
printf 'STUB=PASS\n'
~~~

## C. Штатный успешный запуск

Запустите полный набор кандидата с нагрузкой и зависимостями принятого гостя. Предыдущий UNIT на ThinkCentre занял около двух часов. Сверьте семь отдельных JUnit, объединённый JUnit и XML покрытия тем же проверяющим модулем, который используется в выпускной приёмке. Если прогон не завершится, запишите точный исход и наличие индивидуальных файлов. Итог неполного прогона фиксируется отдельно от STUB.

~~~bash
real_rc=0
env -u XGW_CI_QT_TIMEOUT timeout -k 30s 4h bash "$work/candidate/tests/run_unit_ci.sh" \
    "$TEST_PY" "$work/results" >"$work/ci.log" 2>&1 || real_rc=$?
printf 'CI RC=%s\n' "$real_rc"
if (( real_rc == 0 )); then
    (cd "$work/candidate" && "$TEST_PY" -B -m docs.helpers.release_ci_summary "$work/results") \
        | tee "$work/summary.json"
fi
~~~

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-ci-qt-timeout.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, STUB_PARENT, STUB_CANDIDATE, STUB_INVALID, CI и SUMMARY. Укажите порядок групп, исход остановленной группы, результаты продолжившихся групп и статус выпускной сводки. Логи и JUnit сохраните локально. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
