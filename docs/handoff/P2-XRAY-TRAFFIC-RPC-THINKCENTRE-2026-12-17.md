# ThinkCentre · P2 · Опциональное чтение свежих счётчиков Xray через gRPC

Проверьте `watchdog.traffic_metrics_grpc` в Ubuntu 24.04 VM. Режим по умолчанию использует
HTTP и не требует новых пакетов. При явном включении XGW выполняет `QueryStats(reset=false)`
для свежего счётчика отдельного выхода по штатному Unix-сокету Xray. Повторные запросы
используют один канал, при смене сокета канал закрывается. При недоступности gRPC XGW читает
совместимые HTTP-метрики, в том числе с loopback-порта прежнего конфига. Опрос `observatory`
и счётчики регулярного шага остаются на HTTP. Включение на рабочем шлюзе в это задание
не входит. [Отчёт по постоянному gRPC-каналу](https://github.com/1521572-lang/xgw/blob/0e6abbcf4e938a5673bbc46d6dcea8725a5d3dba/docs/reports/2026-12-16T2140Z_p2-xray-metrics-grpc-profile.md) ·
[Контракт Xray](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/app/stats/command/command.proto).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-xray-traffic-rpc-2026-12-17-90656983` |
| Предыдущий отчёт очереди | `0e6abbcf4e938a5673bbc46d6dcea8725a5d3dba` |
| Кандидат | `9065698366b71f9914a1b41a8b520f2571f081cf` |
| Родитель и предок бандла | `2a556347b224872a267b881536817c2d904186c6` |
| Ветка бандла | `refs/heads/codex/xray-traffic-rpc-20261217` |
| SHA-256 бандла | `9b7891dee0200d0cf2539061c0e918f35670f9b63a23de18dec244fd777c6bb5` |
| SHA-256 candidate.tar | `e8484d1eeb1b7eff6d64e675b4d96b6463000b4d2ec6dfea82d9ece7c73656bf` |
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
code=9065698366b71f9914a1b41a8b520f2571f081cf
parent=2a556347b224872a267b881536817c2d904186c6
report=0e6abbcf4e938a5673bbc46d6dcea8725a5d3dba
ref=refs/heads/codex/xray-traffic-rpc-20261217
card=docs/handoff/P2-XRAY-TRAFFIC-RPC-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-xray-traffic-rpc.bundle
pin_dir=$(mktemp -d /tmp/xgw-xray-traffic-rpc-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 9b7891dee0200d0cf2539061c0e918f35670f9b63a23de18dec244fd777c6bb5 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' config.example.toml packaging/release-files.txt pyproject.toml \
    src/xgw/cli.py src/xgw/config.py src/xgw/daemon.py src/xgw/xraycore/traffic_rpc.py \
    tests/test_daemon.py tests/test_xray_traffic_rpc.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' e8484d1eeb1b7eff6d64e675b4d96b6463000b4d2ec6dfea82d9ece7c73656bf candidate.tar >"$pin_dir/sources.sha256"
install -m 0700 -- "$xray" "$pin_dir/stable-xray"
printf '%s  %s\n' e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d stable-xray >"$pin_dir/xray.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 xray.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-traffic-rpc.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Входы для офлайн-сборки клиента

В том же Bash на хосте скачайте ровно четыре колеса для Python 3.12 linux/amd64 и
официальный protobuf-контракт Xray. Можно повторно использовать те же входы из предыдущего прогона
после сверки закреплённых хешей. Компилятор используется только для контрольного сравнения
описания протокола.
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

## C. Контракты и реальный Xray в VM

Задайте `TEST_PY` на Python 3.12 с pytest и pip, `XGW_INPUT_DIR` на диск с входами.
Вся проверка работает от обычной учётной записи в госте без сетевого адаптера.
Пакеты устанавливаются в частный каталог этой проверки, эталонный клиент для `WIRE`
генерируется из прикреплённого protobuf. Режим по умолчанию проверяется из базового
окружения.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-traffic-rpc.XXXXXXXX)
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
    "$TEST_PY" -B -P -m pip --isolated install --no-index --no-deps --no-cache-dir \
        --target "$work/deps" \
        "$inputs/grpcio-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl" \
        "$inputs/grpcio_tools-1.86.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl" \
        "$inputs/protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl" \
        "$inputs/typing_extensions-4.16.0-py3-none-any.whl" || exit $?
    PYTHONPATH="$work/deps" "$TEST_PY" -B -P -m grpc_tools.protoc -I "$inputs" \
        --python_out="$work/stubs" "$inputs/command.proto" || exit $?
    test -s "$work/stubs/command_pb2.py"
)
cd "$work/candidate"
deps_rc=0
prepare_grpc 2>&1 | tee "$work/GRPC_PREP.log" || deps_rc=$?
printf 'GRPC_PREP RC=%s\n' "$deps_rc"

suite() (
    phase=$1 python_path=$2 runtime_xray=$3 limit=$4
    shift 4
    rc=0
    timeout -k 15s "$limit" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH="$python_path" XGW_TRAFFIC_RPC_XRAY="$runtime_xray" \
        QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
suite TARGET .:src:tests "" 5m tests/test_xray_traffic_rpc.py tests/test_daemon.py \
    -k 'test_xray_traffic_rpc and not test_real_grpc or fresh_traffic'
suite REGRESSION .:src:tests "" 45m tests/test_metrics.py tests/test_daemon.py \
    tests/test_freepool_traffic.py tests/test_config.py tests/test_ops.py tests/test_build_release.py
if (( deps_rc == 0 )); then
    wire_rc=0
    PYTHONPATH="$work/stubs:$work/deps:src" "$TEST_PY" -B -P - <<'PYTHON' \
        2>&1 | tee "$work/WIRE.log" || wire_rc=$?
import command_pb2
from xgw.xraycore.traffic_rpc import _message_types

request, reply = _message_types()
kwargs = {"pattern": "outbound>>>proxy-001>>>traffic>>>", "reset": False}
assert request(**kwargs).SerializeToString() == command_pb2.QueryStatsRequest(**kwargs).SerializeToString()
wire = command_pb2.QueryStatsResponse(stat=[
    command_pb2.Stat(name=kwargs["pattern"] + "uplink", value=0),
    command_pb2.Stat(name=kwargs["pattern"] + "downlink", value=2**40),
]).SerializeToString()
assert [(row.name, row.value) for row in reply.FromString(wire).stat] == [
    (kwargs["pattern"] + "uplink", 0), (kwargs["pattern"] + "downlink", 2**40),
]
assert not reply.FromString(command_pb2.QueryStatsResponse().SerializeToString()).stat
print("WIRE=PASS")
PYTHON
    printf 'WIRE RC=%s\n' "$wire_rc"
    suite NATIVE "$work/deps:.:src:tests" "$work/xray" 5m \
        tests/test_xray_traffic_rpc.py::test_real_grpc_preserves_counters_and_reopens_after_restart
else
    printf 'WIRE=BLOCKED NATIVE=BLOCKED reason=grpc_prep_failed\n'
fi
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 xray.sha256)
(cd "$inputs" && sha256sum --strict -c -- inputs.sha256)
~~~

`TARGET` должен дать 10 пройденных проверок без пропусков. Подтвердите повторное использование
канала, замену сокета, ограниченную паузу после ошибки, HTTP при недоступности gRPC, отказ при
неподтверждённом применении и закрытие канала при выходе или перечитывании настроек.
`REGRESSION` должен завершиться с кодом 0. Приведите число проверок и причины пропусков.
Контракты сборки проверяют наличие нового модуля в исходной поставке и импорт XGW без
сторонних пакетов. `WIRE` подтверждает совместимость байтов со сгенерированным из официального
protobuf описанием. `NATIVE` ожидает 1/1 без пропусков. Подтвердите совпадение обоих счётчиков
с HTTP, отсутствие сброса при повторе, пустой ответ для отсутствующего тега и замену канала
после остановки и запуска отдельного Xray. Включение опции и смена пакетов на рабочем шлюзе
в фазах не предусмотрены.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-traffic-rpc.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-xray-traffic-rpc.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar, образа, Xray, протокола и пакетов.
Укажите результаты `PIN`, `IMAGE`, `PACKAGES`, `GRPC_PREP`, `WIRE`, `TARGET`, `NATIVE`,
`REGRESSION`, `SHUTDOWN`, первую ошибку при её наличии и `APPLY=SKIPPED` для рабочего шлюза.
Сохраните локально логи и JUnit.
