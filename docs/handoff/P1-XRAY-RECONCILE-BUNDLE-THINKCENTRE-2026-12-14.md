# ThinkCentre · P1 · Проверка реального комплекта Xray и отката

Flash, подготовьте приватную пару конфигураций из одного чтения рабочего Xray. Прежняя конфигурация сохраняется побайтно. Кандидат согласует метрики, существующие встроенные выходы и `sniffing` у совпадающих слушателей. В одноразовой Noble VM проверьте оба файла ядром Xray и восстановите исходный файл во временном каталоге. Предыдущий проход проверил ядром синтетический конфиг и подтвердил план на рабочем снимке. [Отчёт о входах перехвата](https://github.com/1521572-lang/xgw/blob/ad08a3833c72f33357311946447ed082577b3456/docs/reports/2026-12-14T1141Z_p1-xray-capture-reconcile.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-reconcile-bundle-2026-12-14-8e0a525b` |
| Кандидат | `8e0a525b83471bce29a4c01e4ea0be0ad6267d9d` |
| Родитель и предок бандла | `2ae4062f9bd1bb046b6d4c6a41ee392a8a6b2433` |
| Ветка бандла | `refs/heads/test/p1-xray-reconcile-bundle-20261214` |
| SHA-256 бандла | `533d3046d9d7438ddb6d809640b1be0c700c7a21a72283008f10dee2206c0a1f` |
| Принятый GUI, отдельный выпуск | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| ТЗ рабочего окна GUI | `016b08edf62320307e23fe0510636bed10fe8609` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

Из клона с доступом к GitHub укажите полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте candidate.tar и candidate.tar.sha256 в VM. Загрузите одноразовый qcow2 без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=8e0a525b83471bce29a4c01e4ea0be0ad6267d9d
parent=2ae4062f9bd1bb046b6d4c6a41ee392a8a6b2433
ref=refs/heads/test/p1-xray-reconcile-bundle-20261214
card=docs/handoff/P1-XRAY-RECONCILE-BUNDLE-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-reconcile-bundle.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-reconcile-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 533d3046d9d7438ddb6d809640b1be0c700c7a21a72283008f10dee2206c0a1f "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-reconcile.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Контракты в Noble VM

Укажите TEST_PY как абсолютный путь к Python с pytest, а XGW_INPUT_DIR — к входным файлам. Ожидаются 12 проверок PROJECTION, 91 GENERATIONS и 12 DIFF в отдельных процессах. Группа PROJECTION включает точное сохранение исходных байтов, режимы 0700/0600, отказ для уже существующей папки и отсутствие файлов при заблокированном плане.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-reconcile.XXXXXXXX)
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
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 25m "$TEST_PY" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -q --junitxml="$work/$name.xml" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'
run_suite GENERATIONS tests/test_singbox_generations.py
run_suite DIFF tests/test_diff.py
~~~

## C. Приватная пара с ThinkCentre

Из свежей сверенной распаковки подготовьте пару и проверьте совпадение исходной копии с рабочим файлом. При недоступных правах отметьте HOST_EXPORT=BLOCKED. При INPUTS_CHANGED повторите один раз с новой выходной папкой. При уже согласованной конфигурации сохраните итог REHEARSAL_UNCHANGED. Передавайте пару только локально через приватный диск обмена одноразовой VM. Оба конфига, манифест и вывод ядра могут содержать рабочие сведения и остаются на ThinkCentre.

~~~bash
set -euo pipefail
umask 077
private=$(sudo -n mktemp -d /var/tmp/xgw-xray-reconcile-private.XXXXXXXX)
sudo -n /usr/bin/env PYTHONPATH="$PWD:$PWD/src" /usr/bin/python3 -B -P \
    -m docs.helpers.xray_restart_sections --export-rehearsal "$private/pair"
sudo -n cmp -s -- /etc/xgw/xray/config.json "$private/pair/baseline.json"
printf 'HOST_EXPORT=PASS BASELINE_BYTES=MATCH\n'
~~~

## D. Два конфига и точный возврат в VM

В отдельной оболочке обычного пользователя задайте абсолютные XGW_PAIR, XGW_XRAY_BIN и XRAY_LOCATION_ASSET. Пара в VM принадлежит этому пользователю и хранится в каталоге 0700 с файлами 0600. Используйте принятые бинарник Xray 26.11.9 и данные из предыдущего отчёта. Команда `run -test` получает точные файлы, включая конфигурацию TUN. Если ей требуются права на TUN, повторите только проверку синтаксиса внутри одноразовой VM с правами root и укажите это в отчёте. При любом отказе сохраните локальный журнал и опубликуйте код фазы. Отдельно подтвердите побайтный возврат во временном каталоге. Рабочие службы в репетиции не участвуют.

~~~bash
set -euo pipefail
umask 077
[[ "${XGW_PAIR:?}" = /* && "${XGW_XRAY_BIN:?}" = /* && "${XRAY_LOCATION_ASSET:?}" = /* ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
test "$(stat -c '%a' "$XGW_PAIR")" = 700
for file in baseline.json candidate.json configs.sha256; do
    test "$(stat -c '%a' "$XGW_PAIR/$file")" = 600
done
(cd "$XGW_PAIR" && sha256sum --strict --status -c -- configs.sha256)
printf '%s  %s\n' \
    e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d "$XGW_XRAY_BIN" \
    283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4 "$XRAY_LOCATION_ASSET/geoip.dat" \
    daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7 "$XRAY_LOCATION_ASSET/geosite.dat" |
    sha256sum --strict --status -c -
printf 'PAIR=PASS XRAY_ASSETS=PASS\n'
lab=$(mktemp -d /tmp/xgw-xray-reconcile-rehearsal.XXXXXXXX)
kernel_check() {
    local name=$1 rc=0
    shift
    XRAY_LOCATION_ASSET="$XRAY_LOCATION_ASSET" timeout -k 5s 60s \
        "$XGW_XRAY_BIN" run -test -c "$1" >"$lab/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
kernel_check XRAY_BASELINE "$XGW_PAIR/baseline.json"
kernel_check XRAY_CANDIDATE "$XGW_PAIR/candidate.json"
install -m 0600 -- "$XGW_PAIR/baseline.json" "$lab/config.json"
install -m 0600 -- "$XGW_PAIR/candidate.json" "$lab/config.next"
mv -T -- "$lab/config.next" "$lab/config.json"
cmp -s -- "$lab/config.json" "$XGW_PAIR/candidate.json"
install -m 0600 -- "$XGW_PAIR/baseline.json" "$lab/config.next"
mv -T -- "$lab/config.next" "$lab/config.json"
cmp -s -- "$lab/config.json" "$XGW_PAIR/baseline.json"
printf 'FILE_ROLLBACK=PASS\n'
~~~

## E. Отчёт

После штатного выключения VM сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте docs/reports/<UTC>_p1-xray-reconcile-bundle.md с SHA карточки, кандидата, родителя и ТЗ рабочего окна GUI, веткой и SHA-256 бандла исходников. Отметьте PIN, IMAGE, PACKAGES, PROJECTION, GENERATIONS, DIFF, HOST_EXPORT, PAIR, XRAY_ASSETS, XRAY_BASELINE, XRAY_CANDIDATE и FILE_ROLLBACK. В отчёт идут результаты проверок, фиксированные названия полей и причины пропусков. Подтверждение рабочего перезапуска и пользовательского пути относится к согласованному окну. [ТЗ рабочего окна GUI](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
