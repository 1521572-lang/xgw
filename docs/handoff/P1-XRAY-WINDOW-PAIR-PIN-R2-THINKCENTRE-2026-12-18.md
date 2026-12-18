# ThinkCentre · P1 · Повтор проверки конфигураций Xray

Отчёт 01:20 UTC подтвердил TARGET 7/7, RUNTIME 6/6 и свежесть сохранённой пары на момент чтения. PROJECTION остановился на тестовой обёртке, которая не принимала `manifest_sha256`. Обёртка кандидата передаёт этот аргумент настоящему чтению пары и по-прежнему проверяет отказ `INPUTS_CHANGED`, если рабочая копия меняется во время чтения. Повторите контракты в одноразовой Noble VM без сети. `APPLY=SKIPPED`.

[Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/a37009edb8fe1feb744e9b9c7b25f11cfae0035f/docs/reports/2026-12-18T0120Z_p1-xray-window-pair-pin.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-window-pair-pin-r2-2026-12-18-46ef3bb6` |
| Предыдущий отчёт очереди | `a37009edb8fe1feb744e9b9c7b25f11cfae0035f` |
| Первый кандидат для воспроизведения | `89cece96765b7b4f792133a36b4c420b18cfb932` |
| SHA-256 baseline.tar | `f79e8a5c8610f797d6d888f367e0d40b5ca8b604c43f955b380c318fe3537db0` |
| Кандидат | `46ef3bb6042e377847852da49a43e7cd11915f88` |
| Родитель и предок бандла | `9df416704523d87a98b94a64b067d07cadc9b718` |
| Ветка бандла | `refs/heads/codex/xray-window-pair-pin-r2-20261218` |
| SHA-256 бандла | `26a3f008be0fba672603f3851c693c5749ef9eece27d16ebeb7841c27bdbd7fc` |
| SHA-256 candidate.tar | `a301919719883d911effecc82b4a988721d2b0772976931d9e8d65dd6d71f61a` |
| SHA-256 списка изменённых путей | `de29d4b8c433009602335cd4d9bfb4111357772d8f94167f2f065c9e5ae01737` |
| Изменённый файл относительно родителя | `tests/test_xray_restart_sections.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Проверка артефактов и подготовка VM

Задайте `TASK_SHA` из NEXT_STEP и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Смонтируйте диск исходников в госте только для чтения. На него положите `baseline.tar`, `candidate.tar` и `archives.sha256`. Загрузите оверлей с `-nic none`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=46ef3bb6042e377847852da49a43e7cd11915f88
parent=9df416704523d87a98b94a64b067d07cadc9b718
baseline=89cece96765b7b4f792133a36b4c420b18cfb932
ref=refs/heads/codex/xray-window-pair-pin-r2-20261218
card=docs/handoff/P1-XRAY-WINDOW-PAIR-PIN-R2-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-xray-window-pair-pin-r2.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-window-pair-r2.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" cat-file -e "$parent^{commit}" || git -C "$repo" fetch --no-tags origin "$parent"
git -C "$repo" merge-base --is-ancestor 'a37009edb8fe1feb744e9b9c7b25f11cfae0035f' "$task"
git -C "$repo" merge-base --is-ancestor "$baseline" "$parent"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 26a3f008be0fba672603f3851c693c5749ef9eece27d16ebeb7841c27bdbd7fc "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --name-only "$parent" "$code" >"$pin_dir/changed-paths"
test "$(cat "$pin_dir/changed-paths")" = tests/test_xray_restart_sections.py
printf '%s  %s\n' de29d4b8c433009602335cd4d9bfb4111357772d8f94167f2f065c9e5ae01737 "$pin_dir/changed-paths" | sha256sum --strict -c -
test "$(git -C "$repo" diff --name-only "$baseline" "$code" -- . \
    ':(exclude)docs/handoff/NEXT_STEP.md' ':(exclude)docs/plans/ROADMAP.md' \
    ':(exclude)docs/plans/STATUS-INDEX.md')" = tests/test_xray_restart_sections.py
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' \
    f79e8a5c8610f797d6d888f367e0d40b5ca8b604c43f955b380c318fe3537db0 baseline.tar \
    a301919719883d911effecc82b4a988721d2b0772976931d9e8d65dd6d71f61a candidate.tar >"$pin_dir/archives.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- archives.sha256)
git -C "$repo" show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-window-pair-r2.qcow2"
~~~

## B. Воспроизведение и контракты в госте

Укажите абсолютный `TEST_PY` с pytest из принятого образа и `XGW_INPUT_DIR` на диск исходников. Запустите Bash от тестового пользователя. BASELINE воспроизводит один ожидаемый отказ `TypeError`. FIXED проходит этот же тест и подтверждает защиту `INPUTS_CHANGED`. TARGET ожидает 7/7, PROJECTION — 78/78 с одним исключённым прежним нативным тестом. Сверьте обе суммы ещё раз после тестов.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- archives.sha256)
guest_work=$(mktemp -d /var/tmp/xgw-xray-window-pair-r2.XXXXXXXX)
for archive in baseline candidate; do
    mkdir "$guest_work/$archive"
    tar -xf "$XGW_INPUT_DIR/$archive.tar" -C "$guest_work/$archive"
done
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 source=$2
    shift 2
    local rc=0
    (
        cd "$guest_work/$source"
        timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
            -ra --tb=short --junitxml="$guest_work/$phase.xml" "$@"
    ) 2>&1 | tee "$guest_work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
    return "$rc"
}
case_id=tests/test_xray_restart_sections.py::test_verify_window_result_detects_config_replaced_during_read
baseline_rc=0
run_tests BASELINE baseline "$case_id" || baseline_rc=$?
baseline_status=FAIL
if [[ "$baseline_rc" -eq 1 ]] &&
    grep -Fq "unexpected keyword argument 'manifest_sha256'" "$guest_work/BASELINE.log"; then
    baseline_status=PASS
fi
printf 'BASELINE_EXPECTED_FAILURE=%s\n' "$baseline_status"
fixed_rc=0
target_rc=0
projection_rc=0
run_tests FIXED candidate "$case_id" || fixed_rc=$?
run_tests TARGET candidate tests/test_xray_restart_sections.py \
    -k 'validate_rehearsal or window_verification_binds_to_pair' || target_rc=$?
run_tests PROJECTION candidate tests/test_xray_restart_sections.py \
    -k 'not test_xray_check_accepts' || projection_rc=$?
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- archives.sha256)
[[ "$baseline_status" = PASS && "$fixed_rc" -eq 0 && "$target_rc" -eq 0 && "$projection_rc" -eq 0 ]]
~~~

`RUNTIME=REUSED` и `HOST_VERIFY=REUSED` относятся к отчёту 01:20 UTC. Сверка в фазе PIN подтверждает неизменность функций и нативного рабочего сценария. Свежесть пары относится ко времени предыдущего чтения. Повтор выполняется целиком в VM.

## C. Выключение VM и отчёт

Выключите гостя одним `sudo -n systemctl poweroff`. Перед проверкой на хосте задайте фактические `QEMU_RC` и абсолютный `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-window-pair-r2.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-xray-window-pair-pin-r2.md` для любого исхода. Укажите SHA ТЗ, первого отчёта, кандидата, родителя и бандла, результаты `PIN`, `IMAGE`, `BASELINE`, `FIXED`, `TARGET`, `PROJECTION`, `RUNTIME`, `HOST_VERIFY`, `SHUTDOWN` и `APPLY=SKIPPED`. Приведите счётчики проверок и первую причину отказа. Удалите временные артефакты после сохранения обезличенного результата. Рабочее окно Xray требует отдельного согласования владельцем.
