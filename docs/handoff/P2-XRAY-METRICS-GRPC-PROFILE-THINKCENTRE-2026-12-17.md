# ThinkCentre · P2 · Профиль счётчиков Xray с постоянным gRPC-каналом

На прежнем стенде чтение через `/debug/vars` было в 9,5–22,8 раза быстрее запуска
`xray api statsquery` на каждый запрос. Повторите сравнение на том же закреплённом Xray 26.11.9
с генерацией клиента из официального `command.proto`. По одному gRPC-каналу на размер
фикстуры идут все `QueryStats` с `reset=false` и служебные `GetSysStats`.
Измерьте задержку, CPU и аллокации для одного тега и группы из 16 или 128 тегов.
Решение о рабочем пути чтения отложено до отчёта. Пакеты Python в этом ТЗ устанавливаются
в каталог стенда. [Принятый профиль CLI](https://github.com/1521572-lang/xgw/blob/9e62bf9a201a8e484486295a76bf6303fd24d84b/docs/reports/2026-12-16T2105Z_p2-xray-metrics-profile.md) ·
[Xray StatsService](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/app/stats/command/command.proto) ·
[Клиент Python gRPC](https://grpc.github.io/grpc/python/grpc.html#grpc.insecure_channel).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-xray-metrics-grpc-profile-2026-12-17-f0b06d04` |
| Предыдущий отчёт очереди | `9e62bf9a201a8e484486295a76bf6303fd24d84b` |
| Кандидат | `f0b06d044adbd13704729e725160345e7ec869bc` |
| Родитель и предок бандла | `3e7f256e05da7ba008ddf62801341caae2c6e9c9` |
| Ветка бандла | `refs/heads/codex/xray-metrics-grpc-profile-20261217` |
| SHA-256 бандла | `43841ec4ecd62b6f22a877a1f8d5c1ca8cea0e881af51520d294ddcc67a14de0` |
| SHA-256 candidate.tar | `736c705925149d142eadeb18b69546dbac968392f9342c20d0d4955124891244` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки, абсолютный
`XGW_ACCEPTED_VM_IMAGE` и `XGW_ACCEPTED_XRAY` с путём к ранее принятому ELF Xray 26.11.9.
Передайте гостю `candidate.tar`, `sources.sha256`, `stable-xray`, `xray.sha256` и каталог `grpc-input/` на отдельном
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
code=f0b06d044adbd13704729e725160345e7ec869bc
parent=3e7f256e05da7ba008ddf62801341caae2c6e9c9
report=9e62bf9a201a8e484486295a76bf6303fd24d84b
ref=refs/heads/codex/xray-metrics-grpc-profile-20261217
card=docs/handoff/P2-XRAY-METRICS-GRPC-PROFILE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-xray-metrics-grpc-profile.bundle
pin_dir=$(mktemp -d /tmp/xgw-xray-grpc-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 43841ec4ecd62b6f22a877a1f8d5c1ca8cea0e881af51520d294ddcc67a14de0 "$pin_dir/code.bundle" | sha256sum --strict -c -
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
printf '%s  %s\n' 736c705925149d142eadeb18b69546dbac968392f9342c20d0d4955124891244 candidate.tar >"$pin_dir/sources.sha256"
install -m 0700 -- "$xray" "$pin_dir/stable-xray"
printf '%s  %s\n' e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d stable-xray >"$pin_dir/xray.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 xray.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-grpc.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Входы для офлайн-сборки клиента

В том же Bash на хосте скачайте ровно четыре колеса для Python 3.12 linux/amd64 и
официальный protobuf-контракт Xray. Проверка сверяет хеши до передачи гостю.
[grpcio 1.86.1](https://pypi.org/project/grpcio/1.86.1/) ·
[grpcio-tools 1.86.1](https://pypi.org/project/grpcio-tools/1.86.1/) ·
[protobuf 7.37.0](https://pypi.org/project/protobuf/7.37.0/) ·
[typing-extensions 4.16.0](https://pypi.org/project/typing-extensions/4.16.0/).

~~~bash
mkdir -m 700 -- "$pin_dir/grpc-input"
get_input() {
    local url=$1 digest=$2 filename=${1##*/}
    curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --retry 1 --max-time 120 --max-filesize 33554432 --output "$pin_dir/grpc-input/$filename" "$url"
    printf '%s  %s\n' "$digest" "$filename" >>"$pin_dir/grpc-input/inputs.sha256"
}
get_input https://files.pythonhosted.org/packages/58/8e/c1f39eac3738ac4af0a1de015f29cbd2f2de6deeceea26773e3fe3c05060/grpcio-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl \
    9c0c24336610a4a02607336b73ddd12d8751cbff6fb1d6e3ba937ef30a3bffb5
get_input https://files.pythonhosted.org/packages/8d/48/8ca1b97dfdeb3d79edb24700f21429d10de3a1fe19367b2df55a7994d557/grpcio_tools-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl \
    c126390f7a5fce825870eccecb34aa8ab8c09f20d7263e24da43e4ceafc3b66d
get_input https://files.pythonhosted.org/packages/ab/dd/0bc7e56284e996545738a7b59fd96c41ace162f6f542aa6a9ddf6e55f670/protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl \
    b711b8fea9ed92527a2239b1fc22b6f70a05ef1d58ff602d4698e35f10b271c7
get_input https://files.pythonhosted.org/packages/49/d3/b8441a820a491ddfc024b0b0cf0393375b75ea13866d9c66727e54c2fc80/typing_extensions-4.16.0-py3-none-any.whl \
    481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8
get_input https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/app/stats/command/command.proto \
    aadeb6b30e2bd13782896fa7addba101f522ea99438f9511aa4d8f1d62dcf58a
(cd "$pin_dir/grpc-input" && sha256sum --strict -c -- inputs.sha256)
~~~

## C. Профиль и регрессия в Ubuntu 24.04 VM

Задайте `TEST_PY` на Python 3.12 с pytest и pip, `XGW_INPUT_DIR` на диск с входами.
Для профиля используются только Unix-сокеты собственного процесса Xray и loopback.
В `PERSISTENT` один канал открывается до измерительного интервала и закрывается после всех
пачек. Контроль `CLI_COMPAT` повторяет прежний интерфейс помощника.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-metrics-grpc.XXXXXXXX)
inputs="$XGW_INPUT_DIR/grpc-input"
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 xray.sha256)
(cd "$inputs" && sha256sum --strict -c -- inputs.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/tmp" "$work/deps" "$work/stubs"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
install -m 0700 -- "$XGW_INPUT_DIR/stable-xray" "$work/xray"
"$work/xray" version | tee "$work/XRAY.log"

prepare_grpc() (
    set -e
    "$TEST_PY" -B -P -m pip --isolated install --no-index --no-deps --no-cache-dir \
        --target "$work/deps" \
        "$inputs/grpcio-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl" \
        "$inputs/grpcio_tools-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl" \
        "$inputs/protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl" \
        "$inputs/typing_extensions-4.16.0-py3-none-any.whl" || exit $?
    PYTHONPATH="$work/deps" "$TEST_PY" -B -P -m grpc_tools.protoc -I "$inputs" \
        --python_out="$work/stubs" --grpc_python_out="$work/stubs" "$inputs/command.proto" || exit $?
    test -s "$work/stubs/command_pb2.py" && test -s "$work/stubs/command_pb2_grpc.py"
)
cd "$work/candidate"
deps_rc=0
prepare_grpc 2>&1 | tee "$work/GRPC_PREP.log" || deps_rc=$?
printf 'GRPC_PREP RC=%s\n' "$deps_rc"
run() (
    phase=$1 python_path=$2 limit=$3
    shift 3
    rc=0
    timeout -k 15s "$limit" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH="$python_path" QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -u -m "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
if (( deps_rc == 0 )); then
    run PERSISTENT "$work/stubs:$work/deps:.:src:tests" 12m docs.helpers.xray_metrics_profile \
        --xray "$work/xray" --polls 256 --persistent-grpc
else
    printf 'PERSISTENT=BLOCKED reason=grpc_prep_failed\n'
fi
run CLI_COMPAT .:src:tests 10m docs.helpers.xray_metrics_profile --xray "$work/xray" --polls 32
run REGRESSION .:src:tests 45m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$work/REGRESSION.xml" tests/test_metrics.py tests/test_daemon.py tests/test_freepool_traffic.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 xray.sha256)
(cd "$inputs" && sha256sum --strict -c -- inputs.sha256)
~~~

В `PERSISTENT` ожидаются два `GRPC_CHANNEL=PASS` с подтверждением пустого ответа для
отсутствующего тега, два `COUNTER_PARITY=PASS`, восемь `ALLOCATION_BASELINE`,
32 строки `METRICS_PROFILE` с нулевым CPU дочерних CLI и `CLEANUP=PASS`.
В `CLI_COMPAT` ожидаются два совпадения счётчиков, 32 строки профиля с прежними именами
`HTTP_*`/`QUERY_*` и штатная очистка. В `REGRESSION` ожидается код 0.

Для 16 и 128 тегов сопоставьте HTTP и постоянный gRPC в парах «один» и «группа».
Приведите медианы и диапазоны четырёх пачек по каждой паре. Покажите задержку, CPU
клиента и сервера, байты и число аллокаций на запрос. Серия `ALLOCATION_BASELINE`
оценивает накладные расходы служебного `GetSysStats` без опроса счётчиков.
Представьте отдельно сырые данные и разброс этой поправки. Отметьте сравнения
CPU ниже разрешения таймера. Итог указывает выигрыш или его отсутствие на тихом
стенде, а также стоимость дополнительной зависимости перед обсуждением рабочего пути.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-grpc.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-xray-metrics-grpc-profile.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar, образа, Xray, протокола и пакетов.
Укажите результаты `PIN`, `IMAGE`, `PACKAGES`, `GRPC_PREP`, `PERSISTENT`, `CLI_COMPAT`,
`REGRESSION` и `SHUTDOWN`, четыре пары измерений, первую ошибку при её наличии и
`APPLY=SKIPPED` для рабочего шлюза. Сохраните локально логи, JUnit и все строки профиля.
