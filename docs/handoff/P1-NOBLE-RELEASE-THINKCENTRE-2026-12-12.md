# ThinkCentre · P1 · текущий выпуск на обновлённой Noble VM

Flash выполняет полный раздельный Unit and Qt и две сборки Linux-архива из одного снимка. Гость загружается из производного диска принятой VM. Исходный qcow2 проверяется по хешу и используется как основа для последующих приёмок. [Приёмка обновлённой VM](https://github.com/1521572-lang/xgw/blob/7e35ea96530764af9a04cecc7b09e8cbd4fa348b/docs/reports/2026-12-12T0720Z_p0-a2-a10-vm-refresh.md)

Последний полный R6 на `032eecd6` дал 4 592 случая, из них 4 527 прошли и 65 пропущены. С тех пор изменены 10 модулей XGW и 7 файлов тестов. `release_ci_summary.py` сверяет поимённо шесть групп JUnit с общим набором и проверяет прохождение ключевых сценариев учёта. [Отчёт R6](https://github.com/1521572-lang/xgw/blob/02108f6514db954420aa184c7b40bb833fe5475c/docs/reports/2026-12-11T1935Z_p1-proton-integration-r6.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-release-2026-12-12-9c46f409` |
| Кандидат | `9c46f409ee8b1a5a0d5ebe0a6fa635fc5255bb0d` |
| Родитель и предок бандла | `5d42dc255b21a9b180ebb568ebc3ad969eb22d02` |
| Ссылка внутри бандла | `refs/heads/test/p1-noble-release-20261212` |
| SHA-256 бандла | `7cd569cddf666e8094455fac717e02c37b8499585e729b6518fa4469640d8066` |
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
code=9c46f409ee8b1a5a0d5ebe0a6fa635fc5255bb0d
parent=5d42dc255b21a9b180ebb568ebc3ad969eb22d02
baseline=032eecd6473dcaf3a8c9f004ced4ea00d466d574
ref=refs/heads/test/p1-noble-release-20261212
card=docs/handoff/P1-NOBLE-RELEASE-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p1-noble-release.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-noble-release.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 7cd569cddf666e8094455fac717e02c37b8499585e729b6518fa4469640d8066 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$baseline" "$code"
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

В госте задайте `XGW_INPUT_DIR` с абсолютным путём к переданным файлам. Фазы B и C независимы после `PIN`, `IMAGE` и `PACKAGES`. При недоступном инструменте одной фазы выполните доступную фазу и запишите причину блокировки.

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

Для `ARCHIVE=PASS` обе сборки должны завершиться штатно, совпасть по архиву и файлу контрольной суммы. Приведите SHA-256 и версии компилятора, Lua и библиотек из `bundle.json` архива. Исторический хеш прежнего снимка R6 приведён отдельно в его отчёте.

## C. Полный Unit and Qt и проверка отчётов

В госте укажите абсолютный `TEST_PY` из принятого тестового окружения с зависимостями `tests/requirements-ci.txt` и PyQt6/QtSvg. Штатный сценарий выделяет отдельный процесс для каждой группы Qt и временный префикс XGW. При наличии сохранённого общего JUnit R6 передайте его абсолютный путь в `XGW_R6_JUNIT`.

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

Сопоставьте количество, исходы и пропуски с R6. Сохраните оба показателя покрытия в числителях и знаменателях. Если JUnit R6 недоступен, сравните опубликованные счётчики и объясните изменение набора по diff, полному списку нового прогона и причинам пропусков из журнала. Для PASS все шесть групп и девять именованных сценариев учёта должны пройти. При падении запишите первый исход. При необходимости повторите упавший узел отдельно для диагностики и укажите исход обоих прогонов.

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

## D. Отчёт и готовность выпуска

После остановки VM на хосте повторите `sha256sum --strict -c "$pin_dir/accepted-image.sha256"`. Сохраните данные для сводки и удалите временный производный диск.

Опубликуйте один обезличенный `<UTC>_p1-noble-release.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите ID, SHA ТЗ, кандидата, родителя и бандла, SHA-256 принятого образа, версию ОС, ядра, Python, SQLite, pytest, PyQt и Qt. Запишите исходы `PIN`, `IMAGE`, `PACKAGES`, `ARCHIVE`, всех `CI_SUITE`, `UNIT_QT`, `CI_REPORTS` и `CI_NEGATIVE`, а также сверку хеша образа после прогона. Архивы, XML и журналы храните локально.

Общий PASS требует обе побайтно одинаковые сборки, прохождение Unit and Qt, совпадение JUnit, подтверждённые сценарии учёта и объяснённые пропуски. При блокировке укажите недостающий ресурс, при отказе — первую ошибку. Решение о слиянии в `main` принимает владелец.
