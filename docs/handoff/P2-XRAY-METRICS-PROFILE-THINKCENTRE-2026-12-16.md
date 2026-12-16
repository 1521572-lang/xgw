# ThinkCentre · P2 · Профиль чтения счётчиков Xray

Сравните штатное чтение `/debug/vars` и `StatsService.QueryStats` через команду
`xray api statsquery` на одном закреплённом Xray 26.11.9. Проверка касается свежего
чтения outbound-счётчиков для одного тега и для группы. Запросы выполняются с
`-reset=false`, а перед замером обе стороны должны вернуть одинаковые ненулевые
`uplink` и `downlink` для каждого тега. Соберите время, CPU и аллокации сервера,
учитывая запуск CLI в цене чтения. Отдельный штатный опрос состояния участников
по `observatory` остаётся на `/debug/vars`.
[Код HTTP-метрик](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/app/metrics/metrics.go) ·
[Контракт StatsService](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/app/stats/command/command.proto) ·
[CLI statsquery](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/main/commands/all/api/stats_query.go).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-xray-metrics-profile-2026-12-16-c370d62b` |
| Предыдущий отчёт очереди | `9cde32f3980b75b3f9ec69232f3d65d6cfa72760` |
| Кандидат | `c370d62ba985489ff2201ca9d7d4128088d9bdb0` |
| Родитель и предок бандла | `d509398bb7d945e1629cb3d0f2d240b864f37bdf` |
| Ветка бандла | `refs/heads/codex/xray-metrics-profile-20261216` |
| SHA-256 бандла | `ffd7c154f3d510c39489cd9fad16634fe4b822848d6525d47cd707a0a5d81b9c` |
| SHA-256 candidate.tar | `5815ef7eb9d4cf7d39a24adce9b6133eff5d389736f2e75a32481dce9e35ee25` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки, абсолютный
`XGW_ACCEPTED_VM_IMAGE` и `XGW_ACCEPTED_XRAY` с путём к ранее принятому ELF Xray 26.11.9.
Передайте гостю `candidate.tar`, `sources.sha256`, `stable-xray` и `xray.sha256` на отдельном
диске только для чтения. Запустите копию VM без сетевого адаптера и ведите последовательный
журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
xray=${XGW_ACCEPTED_XRAY:?Укажите стабильный ELF Xray из отчёта}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" &&
   "$xray" = /* && -f "$xray" && "$EUID" != 0 ]]
code=c370d62ba985489ff2201ca9d7d4128088d9bdb0
parent=d509398bb7d945e1629cb3d0f2d240b864f37bdf
report=9cde32f3980b75b3f9ec69232f3d65d6cfa72760
ref=refs/heads/codex/xray-metrics-profile-20261216
card=docs/handoff/P2-XRAY-METRICS-PROFILE-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p2-xray-metrics-profile.bundle
pin_dir=$(mktemp -d /tmp/xgw-xray-metrics-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' ffd7c154f3d510c39489cd9fad16634fe4b822848d6525d47cd707a0a5d81b9c "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_metrics_profile.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 5815ef7eb9d4cf7d39a24adce9b6133eff5d389736f2e75a32481dce9e35ee25 candidate.tar >"$pin_dir/sources.sha256"
install -m 0700 -- "$xray" "$pin_dir/stable-xray"
printf '%s  %s\n' e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d stable-xray >"$pin_dir/xray.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 xray.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-metrics.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Профиль и регрессия в Ubuntu 24.04 VM

Задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest, `XGW_INPUT_DIR` на диск
с файлами. Работайте в госте от обычной учётной записи. Помощник поднимает один процесс
Xray на размер фикстуры, с приватными Unix-сокетами метрик и API. Трафик для всех тегов
идёт через локальный HTTP-вход к одному HTTP-серверу на loopback. После начального
заполнения счётчиков пользовательского трафика в измерительном окне нет.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-metrics-profile.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 xray.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/tmp"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
install -m 0700 -- "$XGW_INPUT_DIR/stable-xray" "$work/xray"
"$work/xray" version | tee "$work/XRAY.log"
cd "$work/candidate"

run() (
    phase=$1 limit=$2
    shift 2
    rc=0
    timeout -k 15s "$limit" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -u -m "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
run PROFILE 12m docs.helpers.xray_metrics_profile --xray "$work/xray"
run REGRESSION 45m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$work/REGRESSION.xml" tests/test_metrics.py tests/test_daemon.py \
    tests/test_freepool_traffic.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 xray.sha256)
~~~

`PROFILE=PASS` при двух `COUNTER_PARITY=PASS`, 32 строках `METRICS_PROFILE`, 128 запросах
на строку и `CLEANUP=PASS`. Соберите медианы четырёх пачек по каждой комбинации, а также
минимум и максимум пачек. Укажите медиану задержки запроса, CPU Xray, CPU Python и дочерних CLI,
`TotalAlloc` и `Mallocs` Xray. Приведите CPU и аллокации на один запрос делением на число
запросов в пачке. Учитывайте разрешение серверного CPU в тиках и расходы двух одинаковых
снимков `memstats` вокруг серии. Отметьте несопоставимые или слишком короткие замеры.
[Определения счётчиков Go](https://pkg.go.dev/runtime#MemStats).

Сравните `HTTP_GROUP` с `QUERY_GROUP`, а `HTTP_ONE` с `QUERY_ONE`, отдельно для 16 и
128 тегов. Результат относится к доставляемому CLI и к свежим счётчикам на тихом стенде.
Для устойчивого вывода покажите разброс. Оцените, оправдан ли следующий эксперимент с
постоянным gRPC-соединением. Решение о рабочем пути чтения требует отчёта. В `REGRESSION`
ожидается код 0. Приведите число проверок, причины пропусков и первую ошибку, если она есть.

## C. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-metrics.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-xray-metrics-profile.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar, образа и Xray. Укажите итоги
`PIN`, `IMAGE`, `PACKAGES`, `PROFILE`, `REGRESSION`, `SHUTDOWN`, четыре пары измерений и
версию Xray. Для рабочего шлюза укажите `APPLY=SKIPPED`. Сохраните локально логи, JUnit
и исходные строки `METRICS_PROFILE`.
