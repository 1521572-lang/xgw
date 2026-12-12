# ThinkCentre · P1 · повтор приёмки выпуска на Noble VM

На кандидате `9c46f409` две сборки совпали, пять групп Qt и девять сценариев учёта прошли, шесть JUnit сошлись с общим набором. Unit завершился с двумя падениями на 4 660 случаев, оба узла прошли семь диагностических повторов. В обоих случаях итоговый список участников проверялся сразу после шага, который запросил фоновую сборку. Бюджет ожидания сборки на таком шаге составляет 100 мс. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/a7509dc2d2c0115f27f009cb511e028ed514c508/docs/reports/2026-12-12T1015Z_p1-noble-release.md)

В `cf73ad6b` оба теста дожидаются применения ротации на последнем шаге с помощью `refresh_wait = None`. Сценарий ожидания проверенного запасного, ручной выбор и состав участников проверяются теми же утверждениями. Соседний тест фоновой сборки сохраняет проверку штатного ожидания и применения на основном потоке.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-release-r2-2026-12-12-cf73ad6b` |
| Кандидат | `cf73ad6bd87a7b6ef0933c9792ee903c39aa337e` |
| Первый прогон | `9c46f409ee8b1a5a0d5ebe0a6fa635fc5255bb0d` |
| Родитель и предок бандла | `07fb902ca138031365cd8df505010c4df7f6ac1d` |
| Ссылка внутри бандла | `refs/heads/test/p1-noble-release-r2-20261212` |
| SHA-256 бандла | `45892eddaf5c58f55916df15c319565f11b03e9be18dd8720baded9697be6c1f` |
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
code=cf73ad6bd87a7b6ef0933c9792ee903c39aa337e
parent=07fb902ca138031365cd8df505010c4df7f6ac1d
baseline=032eecd6473dcaf3a8c9f004ced4ea00d466d574
previous=9c46f409ee8b1a5a0d5ebe0a6fa635fc5255bb0d
ref=refs/heads/test/p1-noble-release-r2-20261212
card=docs/handoff/P1-NOBLE-RELEASE-R2-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p1-noble-release-r2.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-noble-release.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 45892eddaf5c58f55916df15c319565f11b03e9be18dd8720baded9697be6c1f \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$baseline" "$code"
git -C "$repo" merge-base --is-ancestor "$previous" "$code"
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = tests/test_daemon.py
git -C "$repo" diff --quiet "$previous" "$code" -- . ':(exclude)docs/**' ':(exclude)tests/test_daemon.py'
git -C "$repo" diff --name-status "$baseline" "$code" -- src/ tests/ packaging/ .github/
git -C "$repo" archive -o "$pin_dir/source.tar" "$code"
(cd "$pin_dir" && sha256sum source.tar >source.tar.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-test.qcow2"
printf 'IMAGE=PASS\n'
~~~

В госте задайте `XGW_INPUT_DIR` с абсолютным путём к переданным файлам. Фазы B, C и D независимы после `PIN`, `IMAGE` и `PACKAGES`. При недоступном инструменте одной фазы выполните доступную фазу и запишите причину блокировки.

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
    mkdir "$work/build-$attempt" "$work/home-$attempt" "$work/tmp-$attempt"
    tar -xf "$source_archive" -C "$work/build-$attempt"
    (
        cd "$work/build-$attempt"
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home-$attempt" TMPDIR="$work/tmp-$attempt" \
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

Для `ARCHIVE=PASS` обе сборки должны завершиться штатно, совпасть по архиву и файлу контрольной суммы. Приведите SHA-256 и версии компилятора, Lua и библиотек из `bundle.json` архива. Сопоставьте общий хеш с первым прогоном `c9c85ea5892ac74b42907dc701f74d9bb552b202b25c196608044a03248f6945`. При расхождении укажите версии инструментов и различия `bundle.json`.

## C. Три целевых прогона

Укажите абсолютный `TEST_PY` из подготовленного тестового окружения. В каждом проходе проверьте оба исправленных сценария, ожидание готовой сборки на основном потоке и отказ ротации с повтором. Эти проверки идут с покрытием, как основной проход.

~~~bash
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
cd "$work/source"
nodes=(
    tests/test_daemon.py::test_first_check_waits_for_a_spare_that_passed_the_scan
    tests/test_daemon.py::test_pin_does_not_stop_replacing_dead_members
    tests/test_daemon.py::test_background_build_keeps_status_and_applies_in_main
    tests/test_daemon.py::test_failed_rotation_keeps_first_failure_until_apply_succeeds
)
for attempt in 1 2 3; do
    mkdir "$work/focused-home-$attempt"
    rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/focused-home-$attempt" \
        XGW_ROOT="$work/root-$attempt" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        COVERAGE_FILE="$work/.coverage-focused-$attempt" \
        timeout -k 10s 12m "$TEST_PY" -B -P -u -m coverage run --branch --source=src/xgw \
        -m pytest -o addopts= -p no:cacheprovider --tb=short -v \
        --junitxml="$work/focused-$attempt.xml" "${nodes[@]}" \
        >"$work/focused-$attempt.log" 2>&1 || rc=$?
    printf 'ROTATION_FOCUSED_%s RC=%s\n' "$attempt" "$rc"
done
~~~

Для `ROTATION_FOCUSED=PASS` нужны пять пройденных случаев в каждом из трёх JUnit. В `PIN` ожидается один изменённый тестовый файл относительно родителя.

## D. Полный Unit and Qt и проверка отчётов

В госте укажите абсолютный `TEST_PY` из принятого тестового окружения с зависимостями `tests/requirements-ci.txt` и PyQt6/QtSvg. Штатный сценарий выделяет отдельный процесс для каждой группы Qt и временный префикс XGW. По возможности используйте окно с меньшей фоновой нагрузкой и запишите нагрузку и длительность unit-группы в отчёте. При наличии сохранённого общего JUnit R6 передайте его абсолютный путь в `XGW_R6_JUNIT`.

~~~bash
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest и coverage}" = /* && -x "$TEST_PY" ]]
cd "$work/source"
unit_rc=0
timeout -k 15s 180m bash tests/run_unit_ci.sh "$TEST_PY" "$work/ci" >"$work/ci.log" 2>&1 || unit_rc=$?
printf 'UNIT_QT RC=%s\n' "$unit_rc"

summary_args=()
if [[ -n "${XGW_R6_JUNIT:-}" ]]; then
    [[ "$XGW_R6_JUNIT" = /* && -f "$XGW_R6_JUNIT" ]]
    summary_args=(--baseline "$XGW_R6_JUNIT")
fi
summary_rc=0
"$TEST_PY" -B -m docs.helpers.release_ci_summary "$work/ci" "${summary_args[@]}" \
    >"$work/release-ci-summary.json" || summary_rc=$?
printf 'CI_REPORTS RC=%s\n' "$summary_rc"
~~~

Сопоставьте количество, исходы и пропуски с R6. Сохраните оба показателя покрытия в числителях и знаменателях. Если JUnit R6 недоступен, сравните опубликованные счётчики и объясните изменение набора по diff, полному списку нового прогона и причинам пропусков из журнала. Ожидаются 4 660 случаев, 4 595 успешных и 65 штатных пропусков. Для PASS все шесть групп, девять сценариев учёта и оба исправленных теста должны пройти. При падении запишите первый исход. При необходимости повторите упавший узел отдельно для диагностики и укажите исход обоих прогонов.

После штатной проверки сделайте копию отчётов и проверьте, что замена имени одного случая без изменения счётчиков отклоняется. Сверка работает по исходам и идентификаторам тестов.

~~~bash
if (( summary_rc == 0 )); then
    cp -a -- "$work/ci" "$work/ci-changed"
    /usr/bin/python3 -I -B - "$work/ci-changed/junit-unit.xml" <<'PY'
import sys
import xml.etree.ElementTree as ET

path = sys.argv[1]
tree = ET.parse(path)
case = next(tree.iter("testcase"))
case.set("name", case.attrib["name"] + "__acceptance_changed")
tree.write(path, encoding="utf-8", xml_declaration=True)
PY
    changed_rc=0
    "$TEST_PY" -B -m docs.helpers.release_ci_summary "$work/ci-changed" \
        >"$work/release-ci-changed.json" || changed_rc=$?
    test "$changed_rc" -eq 2
    printf 'CI_NEGATIVE=PASS\n'
fi
~~~

## E. Отчёт и готовность выпуска

После остановки VM на хосте повторите `sha256sum --strict -c "$pin_dir/accepted-image.sha256"`. Сохраните данные для сводки и удалите временный производный диск.

Опубликуйте один обезличенный `<UTC>_p1-noble-release-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите ID, SHA ТЗ, кандидата, родителя и бандла, SHA-256 принятого образа, версию ОС, ядра, Python, SQLite, pytest, PyQt и Qt, длительность и наблюдаемую нагрузку. Запишите исходы `PIN`, `IMAGE`, `PACKAGES`, `ARCHIVE`, `ROTATION_FOCUSED`, всех `CI_SUITE`, `UNIT_QT`, `CI_REPORTS` и `CI_NEGATIVE`, а также сверку хеша образа после прогона. Архивы, XML и журналы храните локально.

Общий PASS требует обе побайтно одинаковые сборки, прохождение целевых и полного прогонов, совпадение JUnit, подтверждённые сценарии учёта и объяснённые пропуски. При блокировке укажите недостающий ресурс, при отказе — первую ошибку. Решение о слиянии в `main` принимает владелец.
