# ThinkCentre · P1 · Репетиция запуска и отката Xray в VM

Flash, проверьте фактический перезапуск Xray при переходе метрик с TCP на Unix-сокет. На каждом этапе новый локальный CONNECT должен передать данные через ядро. Проверьте явный откат через Applier и автоматический откат при отказе запуска. В предыдущем проходе ядро приняло оба реальных файла в режиме `run -test`, а побайтный возврат был проверен отдельно во временном каталоге. В этой репетиции используются синтетические настройки с loopback-адресами. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/2f421736d714d73762492add275c3d92934a3fda/docs/reports/2026-12-14T1209Z_p1-xray-reconcile-bundle.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-reconcile-runtime-2026-12-14-6183d1b8` |
| Кандидат | `6183d1b82324b596f6430e0dcfd1709b336b92f4` |
| Родитель и предок бандла | `0026a4429c371b84c215c38842cb7abe94343823` |
| Ветка бандла | `refs/heads/test/p1-xray-reconcile-runtime-20261214` |
| SHA-256 бандла | `d1ce7f18ac182d0410f17817e84ba7dc1ee78de46e3b6c38421b3879d51287ad` |
| Предыдущий отчёт | `2f421736d714d73762492add275c3d92934a3fda` |
| Принятый GUI, отдельный выпуск | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| ТЗ рабочего окна GUI | `016b08edf62320307e23fe0510636bed10fe8609` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте оба tar и sources.sha256 в VM локально. Запустите одноразовый qcow2 без сетевого адаптера (`-nic none`). Рабочие службы в репетиции не участвуют.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=6183d1b82324b596f6430e0dcfd1709b336b92f4
parent=0026a4429c371b84c215c38842cb7abe94343823
report=2f421736d714d73762492add275c3d92934a3fda
ref=refs/heads/test/p1-xray-reconcile-runtime-20261214
card=docs/handoff/P1-XRAY-RECONCILE-RUNTIME-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-reconcile-runtime.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-runtime-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' d1ce7f18ac182d0410f17817e84ba7dc1ee78de46e3b6c38421b3879d51287ad "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' src/xgw/apply/applier.py tests/test_api_integration.py tests/test_applier.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-runtime.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Проверки в Noble VM

Задайте абсолютные TEST_PY (Python с pytest), XGW_INPUT_DIR (архивы), XGW_XRAY_BIN и XRAY_LOCATION_ASSET. Нужен прежний Xray 26.11.9 с проверенными файлами данных. Если комплект ядра недоступен, выполните проверки без бинарника и укажите `RUNTIME=BLOCKED`.

Для `PARENT` ожидается один упавший узел на побайтовом сравнении исходного CRLF. Код утилиты берётся из родительского коммита, из кандидата берётся обновлённый тест. В `APPLIER` и `DIFF` ожидается отсутствие падений. Для `RUNTIME` требуется одна выполненная проверка без пропуска. Она проверяет исходный TCP, Unix после `apply`, снова TCP после `rollback`, локальный CONNECT с передачей данных во всех трёх состояниях, точные исходные байты после отката и отсутствие `api_dirty_file` после подтверждения ядра.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-runtime.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for revision in parent candidate; do
    mkdir -m 700 -- "$work/$revision"
    tar -xf "$XGW_INPUT_DIR/$revision.tar" -C "$work/$revision"
done
install -m 0600 "$work/candidate/tests/test_applier.py" "$work/parent/tests/test_applier.py"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
run_suite() {
    local name=$1 tree=$2 rc=0 envdir="$work/$1-env"
    shift 2
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/$tree" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            XGW_XRAY_BIN="${xray_bin:-}" XRAY_LOCATION_ASSET="${xray_assets:-}" \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 25m "$TEST_PY" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -q --junitxml="$work/$name.xml" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite PARENT parent tests/test_applier.py::test_rollback_to_last_good_when_new_config_does_not_start
run_suite APPLIER candidate tests/test_applier.py
run_suite DIFF candidate tests/test_diff.py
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
    run_suite RUNTIME candidate tests/test_api_integration.py::test_xray_metrics_migration_restart_and_rollback
else
    printf 'XRAY_ASSETS=BLOCKED RUNTIME=BLOCKED\n'
fi
~~~

## C. Отчёт

После штатного выключения VM повторно сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте `docs/reports/<UTC>_p1-xray-reconcile-runtime.md` с SHA карточки, кандидата, родителя и предыдущего отчёта, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, PARENT, APPLIER, DIFF, XRAY_ASSETS и RUNTIME. Для RUNTIME укажите транспорт метрик по этапам, результат CONNECT, результат сравнения исходных байтов и состояние признака незавершённого применения. Публикуйте счётчики проверок и обезличенную причину любого сбоя или пропуска. Итог относится к loopback в Noble VM. Проверка рабочего запуска с реальной конфигурацией остаётся отдельной фазой. [ТЗ рабочего окна GUI](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
