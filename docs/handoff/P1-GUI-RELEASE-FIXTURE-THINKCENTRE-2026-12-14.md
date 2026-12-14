# ThinkCentre · P1 · Репетиция поставки актуального GUI

Flash, подготовьте новый архив GUI и проверьте его установку и возврат в одноразовом префиксе. Помощник читает четыре искусственных WAN-отсчёта и сверяет три значения скорости с графиком установленного окна. Согласованное окно установки на рабочий шлюз остаётся отдельным этапом. [Отчёт по полному прогону Unit and Qt](https://github.com/1521572-lang/xgw/blob/0ea00972c3a3d724cb9bcad8574af04e716b6c0e/docs/reports/2026-12-14T0043Z_p2-ci-qt-timeout.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-release-fixture-2026-12-14-d5026fb9` |
| Кандидат | `d5026fb925b52c9f11c6c9590cfd45a9f559ad9e` |
| Родитель и предок бандла | `2a06acbe97c22d431d40ed494bdaabbd34467d3e` |
| Принятый кандидат полного прогона | `fce147bb0eedb5fd643d094c5b5723e7e3691d86` |
| Исходник установленной ревизии для репетиции | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Ветка бандла | `refs/heads/test/p1-gui-release-fixture-20261214` |
| SHA-256 бандла | `d05afe4d4d763c26833ead7be1aff5ff6e814f4c49da9f97d918d0353ed64933` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки и `XGW_ACCEPTED_VM_IMAGE` с абсолютным путём к принятому qcow2. После закрепления перенесите в гостя три архива и `sources.sha256`. Запустите производный диск без сетевого адаптера, например с `-nic none`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=d5026fb925b52c9f11c6c9590cfd45a9f559ad9e
parent=2a06acbe97c22d431d40ed494bdaabbd34467d3e
previous=fce147bb0eedb5fd643d094c5b5723e7e3691d86
ref=refs/heads/test/p1-gui-release-fixture-20261214
card=docs/handoff/P1-GUI-RELEASE-FIXTURE-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-release-fixture.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-release-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' d05afe4d4d763c26833ead7be1aff5ff6e814f4c49da9f97d918d0353ed64933 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github docs/helpers
expected=$(printf '%s\n' docs/helpers/gui_dashboard_prefix.py docs/helpers/gui_dashboard_session.py src/xgw/watch/panel.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "1914cda32d140b71616a1557dafd83abffc46d3e"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar installed-base.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-release-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-gui-release.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent installed-base; do
    mkdir "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
~~~

## B. График в установленном окне

Запустите обновлённый помощник из дерева кандидата с `--source` по очереди на коде родителя и кандидата. BASELINE воспроизводит `TypeError` для пропущенного аргумента `daemon` и возвращает 1. В FIXTURE ожидаются `WAN_FIXTURE=PASS`, четыре отсчёта и три интервала, затем `RESTORE=PASS`. Без рабочей области уведомлений `TRAY=BLOCKED` даёт итоговый 77 при успешном графике и возврате.

~~~bash
prefix_trial() {
    local label=$1 source=$2 rc=0
    (cd "$work/candidate" && timeout -k 15s 8m "$TEST_PY" -B \
        -m docs.helpers.gui_dashboard_prefix "$work/installed-base" \
        --fixture-wan --source "$source") >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc"
    return "$rc"
}

baseline_rc=0
prefix_trial BASELINE "$work/parent" || baseline_rc=$?
test "$baseline_rc" -eq 1
grep -Fq 'TypeError:' "$work/BASELINE.log"
grep -Fq 'WAN_FIXTURE=FAIL' "$work/BASELINE.log"
grep -Fxq 'RESTORE=PASS' "$work/BASELINE.log"

fixture_rc=0
prefix_trial FIXTURE "$work/candidate" || fixture_rc=$?
test "$fixture_rc" -eq 77
grep -Fxq 'WAN_FIXTURE=PASS RC=0' "$work/FIXTURE.log"
grep -Fxq 'COUNTERS=4 INTERVALS=3 ACTIVITY=YES' "$work/FIXTURE.log"
grep -Fxq 'RESTORE=PASS' "$work/FIXTURE.log"
~~~

В госте выполните отдельные группы pytest. Последний модуль подменяет системные вызовы и проверяет контракт сохранения и возврата файлов.

~~~bash
run_suite() {
    local name=$1 rc=0 envdir="$work/$1-env"
    shift
    mkdir -p -- "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/xgw"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/xgw" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 15s 15m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -q --tb=short --basetemp "$envdir/pytest" --junitxml="$work/$name.xml" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite WAN_HTTP tests/test_panel.py -k wan
run_suite DASHBOARD tests/test_vpn_ui_dashboard.py
run_suite WINDOW tests/test_vpn_ui_window.py
run_suite PACKAGING tests/test_build_release.py
run_suite ROLLBACK_CONTRACTS tests/test_proton_code_live.py
~~~

## C. Две сборки и проверка распакованного архива

Соберите два Linux-архива из закреплённого `candidate.tar` на Ubuntu 24.04 amd64 с подготовленными зависимостями сборки. Если в госте их нет, используйте обычного пользователя на ThinkCentre в двух временных каталогах. Не требуется добавлять пакеты в рабочую ОС. Сверьте обе контрольные суммы и байты. Перенесите готовый архив и контрольную сумму в гостя для проверки. При недоступной сборочной среде запишите BUILD=BLOCKED с причиной и сохраните результаты B.

~~~bash
"$TEST_PY" -B "$work/candidate/packaging/build_release.py" --output "$work/dist-a"
"$TEST_PY" -B "$work/candidate/packaging/build_release.py" --output "$work/dist-b"
archives=("$work"/dist-a/xgw-*-linux-*-zapret2.tar.gz)
test "${#archives[@]}" -eq 1
archive=${archives[0]}
name=${archive##*/}
(cd "$work/dist-a" && sha256sum --strict -c -- "$name.sha256")
(cd "$work/dist-b" && sha256sum --strict -c -- "$name.sha256")
cmp -- "$archive" "$work/dist-b/$name"
mkdir -- "$work/unpacked"
tar --extract --gzip --no-same-owner --directory "$work/unpacked" --file "$archive"
packed_rc=0
prefix_trial PACKED "$work/unpacked/xgw" || packed_rc=$?
test "$packed_rc" -eq 77
grep -Fxq 'WAN_FIXTURE=PASS RC=0' "$work/PACKED.log"
grep -Fxq 'RESTORE=PASS' "$work/PACKED.log"
~~~

Проверьте точный возврат с файлового архива временной установки `1914cda3` из `installed-base.tar`. Ожидаются `CODE_INSTALL=PASS` и `EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK`.

~~~bash
old_prefix="$work/installed-prefix"
mkdir -m 700 -- "$old_prefix"
(
    cd "$work/candidate"
    "$TEST_PY" -B - "$work/installed-base" "$old_prefix" "$work/base-payload.tar" <<'PY'
import os
import subprocess
import sys
from pathlib import Path

from docs.helpers.gui_dashboard_prefix import stage
from docs.helpers.proton_code_rehearsal import BACKUP_PATHS, UNIT

source, prefix, backup = map(Path, sys.argv[1:])
stage(source, prefix, {**os.environ, "XGW_ROOT": str(prefix)})
unit = prefix / UNIT
unit.parent.mkdir(parents=True, exist_ok=True)
unit.write_bytes((source / "packaging/xgw.service").read_bytes())
subprocess.run(
    ["/usr/bin/tar", "--create", "--format=pax", "--numeric-owner", "--directory", str(prefix),
     "--file", str(backup), "--", *(path.as_posix() for path in BACKUP_PATHS)],
    check=True, timeout=30,
)
PY
    timeout -k 15s 8m "$TEST_PY" -B -m docs.helpers.proton_code_rehearsal \
        --backup "$work/base-payload.tar" --source "$work/unpacked/xgw" --output "$work"
) | tee "$work/rollback.log"
grep -Fxq 'EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK' "$work/rollback.log"
~~~

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p1-gui-release-fixture.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и базовой ревизии, ветку и SHA-256 бандла, SHA-256 образа и трёх исходных архивов. Запишите PIN, IMAGE, PACKAGES, BASELINE, FIXTURE, pytest по группам, BUILD, PACKED и EXACT_ROLLBACK. При сборке сохраните обе суммы, название архива и версии инструментов. Загрузки логов, архивов рабочих данных, установки на шлюз и запуска рабочих служб для этого ТЗ не требуется.
