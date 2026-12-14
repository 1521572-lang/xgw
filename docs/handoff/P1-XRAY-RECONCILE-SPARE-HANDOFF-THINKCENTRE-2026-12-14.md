# ThinkCentre · P1 · Репетиция смены поколения sing-box после согласования Xray

Flash, воспроизведите переход на настоящих Xray и sing-box в одноразовой Noble VM. В стенде один запасной мост, локальный HTTP для проверки моста и локальный эхо-сервер для пользовательского CONNECT. На ThinkCentre сравнение в режиме чтения показало два запасных моста, два запланированных изменения через API и пустой список остаточных причин перезапуска после согласования. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/1a3c9361f518be4de8d1a4e9e3066bbdb1466646/docs/reports/2026-12-14T1317Z_p1-xray-reconcile-auto-rotation.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-reconcile-spare-handoff-2026-12-14-670c21ae` |
| Кандидат | `670c21ae5215c8f45cdb92c4a3972e1c2db3c256` |
| Родитель и предок бандла | `4361e921377ee47281aa80e0efa0421f2e2cfe68` |
| Ветка бандла | `refs/heads/test/p1-xray-reconcile-spare-handoff-20261214` |
| SHA-256 бандла | `42d9685e0bcf21231186afbaf982f2c06d8a05797bb99dae9fe4f65446cd0932` |
| Предыдущий отчёт | `1a3c9361f518be4de8d1a4e9e3066bbdb1466646` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте кандидат, манифест и принятые архивы ядер в одноразовую Noble VM локальным диском. Запустите VM без сетевого адаптера (`-nic none`). Рабочие файлы XGW для этой фазы не требуются.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=670c21ae5215c8f45cdb92c4a3972e1c2db3c256
parent=4361e921377ee47281aa80e0efa0421f2e2cfe68
report=1a3c9361f518be4de8d1a4e9e3066bbdb1466646
ref=refs/heads/test/p1-xray-reconcile-spare-handoff-20261214
card=docs/handoff/P1-XRAY-RECONCILE-SPARE-HANDOFF-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-reconcile-spare-handoff.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-spare-handoff-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 42d9685e0bcf21231186afbaf982f2c06d8a05797bb99dae9fe4f65446cd0932 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = docs/helpers/singbox_loopback_handoff.py
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-spare-handoff.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Проверки в Noble VM

Задайте абсолютный TEST_PY (Python с pytest) и XGW_INPUT_DIR (архив). Ожидаются 35 проверок APPLIER, 92 GENERATIONS и 12 DIFF в отдельных процессах.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-spare-handoff.XXXXXXXX)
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
run_suite APPLIER tests/test_applier.py
run_suite GENERATIONS tests/test_singbox_generations.py
run_suite DIFF tests/test_diff.py
~~~

## C. Переход на настоящих процессах в Noble VM

В той же оболочке задайте абсолютные XGW_XRAY_ARCHIVE (Xray-linux-64.zip, версия 26.11.9) и XGW_SINGBOX_ARCHIVE (sing-box-1.14.7-linux-amd64.tar.gz). Возьмите принятые архивы из этапа A2. При отсутствии архивов зафиксируйте CORE_ASSETS=BLOCKED и сохраните итоги фазы B. [Отчёт A2](https://github.com/1521572-lang/xgw/blob/86bfed67193275cefc7e006bbf636ca0dafb84ad/docs/reports/2026-12-12T1545Z_a2-singbox-live-readiness.md).

CONTROL запускает прежний переход на тех же бинарниках. SPARE_HANDOFF сначала проверяет отказ подготовить новое поколение со старой конфигурацией Xray. Затем Applier перезапускает Xray с Unix-метриками, сохраняет исходные байты, а ручной допуск остаётся закрытым. Автоматический путь проверяет мост на новом процессе sing-box и применяет его через API при том же процессе Xray. Требуются новые CONNECT через green, передача данных в существующем сеансе blue до очистки, снятие blue после перевода временного дедлайна стенда и рабочий green после очистки. Ускоренная очистка проверяет обработку дедлайна, полные пять минут измерялись в отдельном стенде.

~~~bash
set -euo pipefail
umask 077
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo && "$EUID" != 0 ]]
if [[ "${XGW_XRAY_ARCHIVE:-}" != /* || "${XGW_SINGBOX_ARCHIVE:-}" != /* ]]; then
    printf 'CORE_ASSETS=BLOCKED CONTROL=BLOCKED SPARE_HANDOFF=BLOCKED\n'
    exit 0
fi
if ! printf '%s  %s\n' \
    b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 "$XGW_XRAY_ARCHIVE" \
    f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a "$XGW_SINGBOX_ARCHIVE" |
    sha256sum --strict --status -c -; then
    printf 'CORE_ASSETS=BLOCKED CONTROL=BLOCKED SPARE_HANDOFF=BLOCKED\n'
    exit 0
fi
mkdir -m 700 -- "$work/xray" "$work/lab"
"$TEST_PY" -B - "$XGW_XRAY_ARCHIVE" "$work/xray" <<'PY'
from pathlib import Path
import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    root = Path(sys.argv[2])
    for name in ("xray", "geoip.dat", "geosite.dat"):
        (root / name).write_bytes(archive.read(name))
    (root / "xray").chmod(0o700)
PY
tar -xOf "$XGW_SINGBOX_ARCHIVE" -- sing-box-1.14.7-linux-amd64/sing-box >"$work/sing-box"
chmod 0700 "$work/sing-box"
"$work/xray/xray" version
"$work/sing-box" version
printf 'CORE_ASSETS=PASS\n'
run_runtime() {
    local name=$1 rc=0 envdir="$work/$1-env"
    shift
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            XRAY_LOCATION_ASSET="$work/xray" \
            timeout -k 10s 150s "$TEST_PY" -B -P -m docs.helpers.singbox_loopback_handoff \
            "$work/lab/$name" "$work/xray/xray" "$work/sing-box" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_runtime CONTROL
run_runtime SPARE_HANDOFF --spare-reconcile
~~~

В SPARE_HANDOFF ожидаются `SPARE_BASELINE_RESTART_REQUIRED=PASS`, `SPARE_XRAY_RECONCILED=PASS`, `SPARE_GENERATION_API=PASS`, `HANDOFF_GREEN_PATH=PASS`, `HANDOFF_HELD=RETAINED` и `HANDOFF_CLEANUP=PASS`. Если старый сеанс оборвался до очистки, укажите последнюю успешную фазу и фактический признак CLOSED или TIMEOUT.

## D. Отчёт

После выключения VM повторно сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте `docs/reports/<UTC>_p1-xray-reconcile-spare-handoff.md` с SHA карточки, кандидата, родителя и предыдущего отчёта, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, APPLIER, GENERATIONS, DIFF, CORE_ASSETS, CONTROL и SPARE_HANDOFF. Для перехода приведите служебные признаки, сохранение процесса Xray, транспорт метрик, результат старого и нового потока. Рабочий запуск с реальными мостами остаётся в согласованном окне. [ТЗ рабочего окна GUI](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
