# ThinkCentre · P1 · Репетиция согласования входов перехвата Xray

Flash, проверьте остаточное расхождение входов перехвата. На ThinkCentre репетиция согласовала метрики и встроенные выходы в памяти, но сохранила расхождение `основные inbounds`. Новый режим показывает, какие известные входы и поля различаются, и репетирует перенос параметров `sniffing` только у одинаковых слушателей. При отличии порта, интерфейса, состава, протокола или иных полей план сохраняет рабочий вход. [Отчёт по статическим секциям](https://github.com/1521572-lang/xgw/blob/f471e4de52409fb74c0b2f28866fda055a2e4a2b/docs/reports/2026-12-14T1122Z_p1-xray-static-reconcile.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-capture-reconcile-2026-12-14-06277209` |
| Кандидат | `06277209d109c4a7722e6b4a774700470c497a57` |
| Родитель и предок бандла | `2ab1e4e348aa5f3bf0c1ca94935fe5781b78e56a` |
| Ветка бандла | `refs/heads/test/p1-xray-capture-reconcile-20261214` |
| SHA-256 бандла | `cea74cc84cec322a81371ecf2d2d022ed4112c345b500719ffae2062cc33c77b` |
| Принятый GUI, отдельный выпуск | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| ТЗ рабочего окна GUI | `016b08edf62320307e23fe0510636bed10fe8609` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

Из клона с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте candidate.tar и candidate.tar.sha256 в VM. Загрузите одноразовый qcow2 без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=06277209d109c4a7722e6b4a774700470c497a57
parent=2ab1e4e348aa5f3bf0c1ca94935fe5781b78e56a
ref=refs/heads/test/p1-xray-capture-reconcile-20261214
card=docs/handoff/P1-XRAY-CAPTURE-RECONCILE-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-capture-reconcile.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-capture-reconcile-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' cea74cc84cec322a81371ecf2d2d022ed4112c345b500719ffae2062cc33c77b "$pin_dir/code.bundle" | sha256sum --strict -c -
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
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-capture-reconcile.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Изолированная репетиция

Укажите TEST_PY как абсолютный путь к Python с pytest, а XGW_INPUT_DIR — к входным файлам. Ожидаются PROJECTION 10/10, GENERATIONS 91/91 и DIFF 12/12. Проверьте прежние флаги, перенос только `sniffing`, остаток при изменённом порте и исключение имён произвольных входов из вывода. Если доступен принятый бинарник Xray, перенесите его и его штатные geoip.dat и geosite.dat в VM с проверенными SHA-256. Укажите абсолютные XGW_XRAY_BIN и XRAY_LOCATION_ASSET. Группа XRAY_CHECK проверяет синтетический подготовленный конфиг через `xray run -test`. При недоступности принятого бинарника отметьте XRAY_CHECK=BLOCKED. Проверки в VM выполняются обычным пользователем. Завершите VM штатным выключением и после остановки снимите артефакты.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-capture-reconcile.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
run_suite() {
    local name=$1 rc=0 envdir="$work/$1-env"
    local -a kernel_env=()
    shift
    if [[ "$name" == XRAY_CHECK ]]; then
        kernel_env=("XGW_XRAY_BIN=$XGW_XRAY_BIN" "XRAY_LOCATION_ASSET=$XRAY_LOCATION_ASSET")
    fi
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "${kernel_env[@]}" \
            timeout -k 15s 25m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q \
            --junitxml="$work/$name.xml" "$@") >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'
run_suite GENERATIONS tests/test_singbox_generations.py
run_suite DIFF tests/test_diff.py
if [[ "${XGW_XRAY_BIN:-}" = /* && -x "$XGW_XRAY_BIN" && "${XRAY_LOCATION_ASSET:-}" = /* \
      && -f "$XRAY_LOCATION_ASSET/geoip.dat" && -f "$XRAY_LOCATION_ASSET/geosite.dat" ]]; then
    run_suite XRAY_CHECK tests/test_xray_restart_sections.py::test_xray_check_accepts_staged_capture_sniffing
else
    printf 'XRAY_CHECK=BLOCKED\n'
fi
~~~

## C. Чтение на ThinkCentre

Из сверенной распаковки выполните `PYTHONPATH=.:src python3 -B -P -m docs.helpers.xray_restart_sections --capture-sniffing`. Если конфиги доступны только root, используйте разрешённый точный запуск `sudo -n /usr/bin/env PYTHONPATH="$PWD:$PWD/src" /usr/bin/python3 -B -P -m docs.helpers.xray_restart_sections --capture-sniffing`. При INPUTS_CHANGED один раз повторите чтение после очередного шага. В отчёт допустимы только названия известных входов и полей, флаги и остаточные секции.

Состояние `sniffing_staged` означает, что перенесены только параметры распознавания в памяти. Для применения подготовленной конфигурации потребуется отдельная приёмка и согласованное окно. Если план `blocked`, зафиксируйте фактический остаток, не меняя параметры перехвата.

## D. Отчёт

После остановки VM сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте docs/reports/<UTC>_p1-xray-capture-reconcile.md с SHA карточки, кандидата, родителя и ТЗ рабочего окна GUI, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, PROJECTION, GENERATIONS, DIFF, XRAY_CHECK и HOST_CAPTURE. Для проверки реальным ядром укажите версию бинарника, результаты сверки его SHA-256 и данных GeoIP/GeoSite. Рабочий шлюз для этого задания используется только для чтения. [ТЗ рабочего окна GUI](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
