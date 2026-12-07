# ThinkCentre · M3 R2 · нагрузка Xray и FinalMask в VM

На `7b7727ed` прошли 251 локальный контракт и две проверки Xray. Пробы завершались таймаутом, поскольку серверный `freedom` блокировал адрес iperf3. Повторите замер на `f7d70632`. Серверный стенд разрешает только TCP к `127.0.0.1:5201` и блокирует остальные назначения. Цифры диагностического прогона с локальной правкой приведены в предыдущем отчёте. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/9000fd1d3dcc7d3dd12cceb42b31144cd8c2737e/docs/reports/2026-12-07T2230Z_m3-xray-transport-vm.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `m3-xray-transport-vm-r2-2026-12-08-f7d70632` |
| Кандидат | `f7d70632552b5d82d2c0e3661320f997db0b4f12` |
| Родитель и предок бандла | `f960df285bf024c602ba8fbb601b9b7cb4b96e8f` |
| Ветка бандла | `refs/heads/test/m3-xray-transport-vm-r2-20261208` |
| SHA-256 бандла | `b987235fd8ab30e15b1284ae1c622b1d0a826e73b05e2b671625bca44d88049b` |

## A. Закрепление и локальные контракты

Выполните блоки в одной оболочке Bash в выделенной VM Ubuntu 24.04 amd64 с KVM и systemd. Укажите полный `TASK_SHA` из ссылки на карточку, абсолютный `TEST_PY` с pytest и зависимостями XGW. Для фаз B и C подготовьте `XRAY_ARCHIVE` с абсолютным путём к `Xray-linux-64.zip` версии 26.11.9. Сверка архива выполняется по хешу из кандидата. [Релиз Xray](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9)

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test -d /run/systemd/system
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=f960df285bf024c602ba8fbb601b9b7cb4b96e8f
candidate=f7d70632552b5d82d2c0e3661320f997db0b4f12
card=docs/handoff/M3-XRAY-TRANSPORT-VM-R2-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-m3-xray-transport-vm-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-m3-xray.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' b987235fd8ab30e15b1284ae1c622b1d0a826e73b05e2b671625bca44d88049b \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/m3-xray-transport-vm-r2-20261208
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    PYTHONPATH="$PWD/src" timeout -k 3s 240s "$TEST_PY" -B -m pytest -o addopts= \
    -p no:cacheprovider -q -rs --tb=short --basetemp "$work/contracts" \
    --junitxml "$work/contracts.xml" \
    --deselect=tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting \
    --deselect=tests/test_fragment.py::test_xray_accepts_managed_finalmask_and_xhttp_xmux \
    tests/test_config.py tests/test_fragment.py tests/test_generator.py tests/test_engine.py \
    tests/test_convert.py tests/test_applier.py || contracts_rc=$?
printf 'M3_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## B. Валидация Xray 26.11.9

~~~bash
archive=${XRAY_ARCHIVE:?Укажите абсолютный путь к архиву Xray 26.11.9 Linux amd64}
[[ "$archive" = /* ]]
printf '%s  %s\n' b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 \
    "$archive" | sha256sum --strict -c -
mkdir "$work/xray"
unzip -q "$archive" xray geoip.dat geosite.dat -d "$work/xray"
xray="$work/xray/xray"
chmod 0700 "$xray"
version=$("$xray" version)
printf '%s\n' "$version"
test "$(awk 'NR == 1 {print $2}' <<<"$version")" = 26.11.9
xray_rc=0
env XGW_XRAY_BIN="$xray" PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    timeout -k 3s 90s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -q -rs --tb=short --basetemp "$work/contracts-xray" --junitxml "$work/xray.xml" \
    tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting \
    tests/test_fragment.py::test_xray_accepts_managed_finalmask_and_xhttp_xmux || xray_rc=$?
printf 'XRAY_CONTRACTS RC=%s\n' "$xray_rc"
~~~

## C. Парный замер в VM

Три сетевых пространства имён образуют маршрут через два сегмента veth. Xray обслуживает одну синтетическую VLESS-сессию на поток, XHTTP `stream-one` поверх TLS и HTTP/2. Для обоих профилей используется один параметр XMUX `maxConcurrency=1`. Перед замером Xray должен принять серверную и обе клиентские конфигурации. Сервер iperf3 доступен только на loopback серверного пространства имён. TLS проверяется по временному сертификату. [XHTTP в закреплённом Xray](https://github.com/XTLS/Xray-core/blob/v26.11.9/transport/internet/splithttp/dialer.go) · [FinalMask в закреплённом Xray](https://github.com/XTLS/Xray-core/blob/v26.11.9/infra/conf/transport_finalmask.go)

Запустите три пары, чередуя порядок профилей. Для каждой пробы запускается новый клиентский процесс Xray, затем четыре TCP-потока iperf3 по 10 Мбит/с в течение восьми секунд. Стенд считает CPU каждого процесса Xray в пользовательском режиме и в ядре, время прогона, объём принятых данных, скорости и повторные передачи, которые сообщает iperf3. Сопоставимость требует, чтобы скорость отправки, объём получения и время передачи отклонялись от задания и друг от друга в паре максимум на 10% от задания. Код также сверяет MTU и полный вывод `ethtool -k` до и после. [Параметры iperf3](https://software.es.net/iperf/invoking.html)

~~~bash
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
for tool in ip ss sysctl ethtool iperf3 openssl unshare timeout; do
    command -v "$tool" >/dev/null
done
PYTHONPATH="$PWD/src:$PWD/docs/helpers" /usr/bin/python3 -P -B - <<'PY_CONFIG'
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from m3_xray_transport_vm import write_configs

with TemporaryDirectory() as directory:
    _, server, _ = write_configs(Path(directory))
    assert json.loads(server.read_text())["outbounds"] == [{
        "protocol": "freedom",
        "settings": {"finalRules": [
            {"action": "allow", "network": "tcp", "ip": ["127.0.0.1"], "port": "5201"},
            {"action": "block"},
        ]},
    }]
print("FIXTURE_ROUTE=PASS")
PY_CONFIG
uname -r
nproc
ethtool --version
iperf3 --version | sed -n '1p'
ip netns list >"$work/netns-before.txt"
bench_rc=0
sudo -n env LC_ALL=C "PYTHONPATH=$PWD/src:$PWD/docs/helpers" \
    timeout --signal=INT --kill-after=20s 240s unshare --net --mount --propagation private -- \
    /usr/bin/python3 -P -B docs/helpers/m3_xray_transport_vm.py --xray "$xray" \
    >"$work/transport.json" 2>"$work/transport.log" || bench_rc=$?
printf 'BENCH_VM RC=%s\n' "$bench_rc"
cat "$work/transport.log"
ip netns list >"$work/netns-after.txt"
diff -u "$work/netns-before.txt" "$work/netns-after.txt"
~~~

## Отчёт

Для `BENCH_VM=PASS` нужны три завершённые пары без ошибок соединения, `FIXTURE_ROUTE=PASS`, `CORE_CONFIG=PASS`, `PROCESSES_STOPPED=PASS`, `LINK_STATE=PASS`, `CLEANUP=PASS` и совпадение списков пространств имён. Если сопоставимых пар меньше трёх, отметьте сравнение ресурсов `INCONCLUSIVE` отдельно от результата прогона. По сопоставимым парам укажите медианы CPU клиента и сервера в секундах, CPU на МиБ для каждого процесса, времени, скорости, байтов и повторных передач. Укажите нагрузку хоста, если она доступна, и значения MTU и GRO/GSO/TSO на проверенных интерфейсах. Этот этап оценивает CPU и доставку при фиксированной нагрузке в VM. Отдельная приёмка на физическом WAN остаётся открытой.

Опубликуйте один обезличенный `<UTC>_m3-xray-transport-vm-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, исходы трёх фаз, число тестов и пропусков, первую ошибку или конкретную причину `BLOCKED`. При недоступной зависимости выполните доступные фазы. JUnit, JSON и журналы сохраните в закрытом каталоге VM.
