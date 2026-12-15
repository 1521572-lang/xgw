# ThinkCentre · P1 · Подтверждение метрик после рабочего окна Xray

Flash, проверьте `--verify-window-result` с `--expect-window-state baseline|candidate` и `--verify-window-metrics`. Команда должна сверить файл с ожидаемой стороной пары и подтвердить ответ метрик на локальном транспорте из этого файла. В ответе остаются состояние, тип транспорта и отметка `metrics=confirmed`. Проверьте прежний режим без запроса метрик и выполните применение и откат только в одноразовой VM. [Приёмка побайтовой сверки](https://github.com/1521572-lang/xgw/blob/61988eba6ebd3f450940473862eb9c57227f6f08/docs/reports/2026-12-15T0907Z_p1-xray-window-result.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-window-metrics-2026-12-15-cd729de3` |
| Последний отчёт очереди | `61988eba6ebd3f450940473862eb9c57227f6f08` |
| Кандидат диагностики | `cd729de3988aaa949a7fe635115f1ab28e413530` |
| Родитель и предок бандла | `ef3fc9b919003242f8e2e85bf27a710f0402f34b` |
| Ветка бандла | `refs/heads/test/p1-xray-window-metrics-20261215` |
| SHA-256 бандла | `172567697d3df41656cc3b7da23d283596e86a98601dde32c2a3c7fbc3d75899` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита этой карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `candidate.tar.sha256` и ранее принятый комплект Xray локальным диском в одноразовую Ubuntu 24.04 VM. Для гостя сохраните последовательный журнал с начала запуска.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$image" = /* && -f "$image" ]]
code=cd729de3988aaa949a7fe635115f1ab28e413530
parent=ef3fc9b919003242f8e2e85bf27a710f0402f34b
report=61988eba6ebd3f450940473862eb9c57227f6f08
ref=refs/heads/test/p1-xray-window-metrics-20261215
card=docs/handoff/P1-XRAY-WINDOW-METRICS-THINKCENTRE-2026-12-15.md
artifact=docs/handoff/artifacts/xgw-p1-xray-window-metrics.bundle
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-metrics.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$shutdown"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$file")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 172567697d3df41656cc3b7da23d283596e86a98601dde32c2a3c7fbc3d75899 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py tests/test_api_integration.py \
    tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-window-metrics.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Модель и реальный процесс в VM

Запускайте проверки от обычного пользователя без сетевого адаптера. В `METRICS` ожидаются 11 случаев. Они проверяют выбор TCP и Unix, несовпадение ожидаемого файла до сетевого запроса, ошибку транспорта и некорректный ответ, смену файла во время запроса и правила аргументов CLI. `PROJECTION` проверяет 58 сценариев, включая прежний режим побайтовой сверки без запроса метрик. `RUNTIME` повторяет шесть сценариев на принятом Xray. В успешном сценарии исходный файл без запущенного процесса должен дать `WINDOW_METRICS_UNCONFIRMED`. После применения ожидаются `candidate`, `unix` и `metrics=confirmed`. После возврата ожидаются `baseline`, `tcp` и `metrics=confirmed`. Повторите требования к локальному HTTPS из прежнего задания.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-window-metrics.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/root"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
run_suite() (
    phase=$1
    shift
    cd "$work/candidate"
    timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" XGW_ROOT="$work/root" PYTHONPATH=.:src:tests \
        XGW_XRAY_BIN="${xray_bin:-}" XRAY_LOCATION_ASSET="${xray_assets:-}" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$TEST_PY" -B -P -m pytest -ra \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
run_suite METRICS tests/test_xray_restart_sections.py -k verify_window_metrics || printf 'METRICS RC=%s\n' "$?"
run_suite PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts' \
    || printf 'PROJECTION RC=%s\n' "$?"
if [[ "${XGW_XRAY_BIN:-}" = /* && -x "$XGW_XRAY_BIN" && "${XRAY_LOCATION_ASSET:-}" = /* ]] &&
    printf '%s  %s\n' \
        e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d "$XGW_XRAY_BIN" \
        283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4 "$XRAY_LOCATION_ASSET/geoip.dat" \
        daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7 "$XRAY_LOCATION_ASSET/geosite.dat" |
    sha256sum --strict --status -c -; then
    xray_bin=$XGW_XRAY_BIN
    xray_assets=$XRAY_LOCATION_ASSET
    "$xray_bin" version
    printf 'XRAY_ASSETS=PASS\n'
    run_suite RUNTIME \
        tests/test_api_integration.py::test_xray_metrics_migration_restart_and_rollback \
        tests/test_api_integration.py::test_window_https_uses_applied_xray_ingress \
        || printf 'RUNTIME RC=%s\n' "$?"
else
    printf 'XRAY_ASSETS=BLOCKED RUNTIME=BLOCKED\n'
fi
~~~

## C. Завершение гостя и отчёт

Сохраните логи и JUnit. В гостевой консоли отправьте один `sudo -n systemctl poweroff`. Дождитесь QEMU тем же Bash, который его запустил. Если гость не завершился за 120 секунд, зафиксируйте тайм-аут и сохраните журнал до очистки. Укажите фактические коды QEMU и проверки диска. Выполните блок на хосте после завершения гостя. Значения `QEMU_RC` и `XGW_SERIAL_LOG` относятся к этому запуску.

~~~bash
[[ "${QEMU_RC:?Укажите фактический код QEMU}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?Укажите последовательный журнал}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-window-metrics.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-xray-window-metrics.md` с SHA ТЗ, кандидата, родителя и бандла, итогами `PIN`, `IMAGE`, `PACKAGES`, `METRICS`, `PROJECTION`, `XRAY_ASSETS`, `RUNTIME` и `SHUTDOWN`. Укажите коды отказов при другом файле, недоступных метриках и дрейфе конфигурации, а также ответы для Unix после применения и TCP после отката. Сохраните локально логи и пары конфигураций. Рабочий шлюз вне проверки.
