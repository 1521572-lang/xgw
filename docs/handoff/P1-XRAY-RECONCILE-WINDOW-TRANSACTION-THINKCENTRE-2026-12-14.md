# ThinkCentre · P1 · Репетиция применения Xray с проверкой трафика и откатом

Flash, проверьте применение приватной пары с настоящим процессом Xray в одноразовой Noble VM. Помощник повторно сверяет пару перед записью под общей блокировкой XGW. До запуска требуется рабочая проба через существующий Xray. Если после перезапуска проба не проходит, помощник восстанавливает исходный файл и проверяет трафик повторно. В предыдущем проходе 172 проверки прошли, а свежий комплект ThinkCentre получил `state=verified`. [Отчёт по комплекту](https://github.com/1521572-lang/xgw/blob/45c3d04f8ebc4a80c696aba521991d06090cdfce/docs/reports/2026-12-14T1409Z_p1-xray-reconcile-window-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-reconcile-window-transaction-2026-12-14-53cb1ad6` |
| Кандидат | `53cb1ad635b173217acaf363e0a45f86d7978e15` |
| Родитель и предок бандла | `cd4a6d1a791d2a5144e174ac6026a70386d9837b` |
| Ветка бандла | `refs/heads/test/p1-xray-reconcile-window-transaction-20261214` |
| SHA-256 бандла | `a7a30a06184f5da9771e500554af8703cbd447a814145050de3d12680b0f7ca1` |
| Предыдущий отчёт | `45c3d04f8ebc4a80c696aba521991d06090cdfce` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте кандидат, манифест и уже проверенные файлы Xray локальным диском в одноразовую Noble VM без сетевого адаптера (`-nic none`). В этой фазе используются синтетические настройки с loopback-адресами.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=53cb1ad635b173217acaf363e0a45f86d7978e15
parent=cd4a6d1a791d2a5144e174ac6026a70386d9837b
report=45c3d04f8ebc4a80c696aba521991d06090cdfce
ref=refs/heads/test/p1-xray-reconcile-window-transaction-20261214
card=docs/handoff/P1-XRAY-RECONCILE-WINDOW-TRANSACTION-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-reconcile-window-transaction.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-window-transaction-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a7a30a06184f5da9771e500554af8703cbd447a814145050de3d12680b0f7ca1 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py \
    src/xgw/apply/applier.py tests/test_api_integration.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-window-transaction.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Модель и реальные процессы в Noble VM

Задайте абсолютный TEST_PY (Python с pytest) и XGW_INPUT_DIR (архив). Ожидаются 33 проверки PROJECTION, 92 GENERATIONS, 35 APPLIER и 12 DIFF в отдельных процессах. Для RUNTIME укажите абсолютные XGW_XRAY_BIN и XRAY_LOCATION_ASSET. Нужен прежний Xray 26.11.9 с проверенными файлами данных.

В RUNTIME ожидаются пять выполненных сценариев без пропусков. Подтвердите успешную смену TCP на Unix и явный возврат, автоматический откат при отказе пробы после перезапуска, отдельный отказ пробы после отката, отказ начать смену при неработающей исходной пробе и отказ при смене байтов после первой пробы. Стенд открывает настоящий локальный CONNECT. Для отрицательных сценариев результат пробы принудительно отклоняется после подтверждения транспорта на стенде. Сверьте исходные байты, старый процесс в сценариях до записи и транспорт метрик на каждом этапе.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-window-transaction.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
run_suite() {
    local name=$1 rc=0 envdir="$work/$1-env"
    shift
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            XGW_XRAY_BIN="${xray_bin:-}" XRAY_LOCATION_ASSET="${xray_assets:-}" \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 25m "$TEST_PY" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -q --junitxml="$work/$name.xml" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'
run_suite GENERATIONS tests/test_singbox_generations.py
run_suite APPLIER tests/test_applier.py
run_suite DIFF tests/test_diff.py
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
    run_suite RUNTIME tests/test_api_integration.py::test_xray_metrics_migration_restart_and_rollback
else
    printf 'XRAY_ASSETS=BLOCKED RUNTIME=BLOCKED\n'
fi
~~~

## C. Отчёт

После выключения VM повторно сверьте SHA-256 исходного диска по accepted-image.sha256. Опубликуйте `docs/reports/<UTC>_p1-xray-reconcile-window-transaction.md` с SHA карточки, кандидата, родителя и предыдущего отчёта, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, PROJECTION, GENERATIONS, APPLIER, DIFF, XRAY_ASSETS и RUNTIME. Для каждого сценария RUNTIME укажите результат, последовательность транспорта метрик, результат проверки байтов и причину сбоя. Рабочий запуск выполняется в отдельном согласованном окне со свежей сверкой и местной консолью. Прежняя приватная пара после сверки удалена, для рабочего окна понадобится новый экспорт. Установка GUI относится к своему окну. [ТЗ рабочего окна GUI](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
