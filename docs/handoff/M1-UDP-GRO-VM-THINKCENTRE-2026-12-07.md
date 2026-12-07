# ThinkCentre · M1/D4 · парный замер UDP GRO в VM

Чтение флагов `ethtool` принято на `472740a0`. Сравнить обычную пересылку UDP на синтетическом маршрутизаторе между двумя узлами в отдельной VM. [Отчёт диагностики](https://github.com/1521572-lang/xgw/blob/07e094be3ef04874aeb829481e57133785a9611e/docs/reports/2026-12-06T0722Z_wave-m1-udp-gro-diag.md) · [GRO в Linux](https://www.kernel.org/doc/html/latest/networking/segmentation-offloads.html#generic-receive-offload)

| Поле | Закреплённое значение |
|---|---|
| ID | `m1-udp-gro-vm-2026-12-07-a0f1e20a` |
| Кандидат | `a0f1e20a75646c1d0ac0fe633a206974368851b2` |
| Родитель и предок бандла | `0c339db299127504327b747ed9932cc0fd7c766d` |
| Ветка бандла | `refs/heads/test/m1-udp-gro-vm-20261207` |
| SHA-256 бандла | `b5941a674e01cd3661818b122093f8083808e0e12099a78fcb2a8fe96a6edb5d` |

## Закрепление и локальные контракты

Выполните оба блока в одной оболочке Bash в выделенной VM Ubuntu 24.04 amd64 с KVM и systemd. Укажите полный `TASK_SHA` из ссылки на карточку и абсолютный `TEST_PY` с pytest.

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
parent=0c339db299127504327b747ed9932cc0fd7c766d
candidate=a0f1e20a75646c1d0ac0fe633a206974368851b2
card=docs/handoff/M1-UDP-GRO-VM-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-m1-gro.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-m1-udp-gro-vm.bundle" >"$work/code.bundle"
printf '%s  %s\n' b5941a674e01cd3661818b122093f8083808e0e12099a78fcb2a8fe96a6edb5d \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/m1-udp-gro-vm-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs --tb=short \
    --basetemp "$work/contracts" --junitxml "$work/contracts.xml" \
    tests/test_diag.py tests/test_nfqws2.py || contracts_rc=$?
printf 'M1_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## Синтетическая пересылка UDP

Нужны `iproute2`, `ethtool` и `iperf3` с полями `end.sum_sent` и `end.sum_received` для UDP, которые есть в выпуске 3.16. Топология из трёх пространств имён использует только два сегмента veth и адреса документации. Сравнение меняет на входе маршрутизатора только `rx-udp-gro-forwarding`. Общий GRO остаётся включённым, `rx-gro-list` выключен, оба значения сверяются перед каждой пробой. [Отчёт формата iperf3 3.16](https://github.com/esnet/iperf/blob/3.16/src/iperf_api.c) · [Параметры iperf3](https://software.es.net/iperf/invoking.html)

Для 50, 150 и 300 Мбит/с предусмотрены четыре пары по 6 секунд на каждое состояние, UDP-пакеты по 1200 байт. Порядок состояний меняется в каждой следующей паре. Пара сопоставима, если скорость отправителя в обоих прогонах отклоняется от задания максимум на 10% и разница между ними укладывается в те же 10% от задания. Дайте медианы скорости получения, потерь, джиттера и загрузки всей VM для каждого состояния по сопоставимым парам. При менее чем трёх сопоставимых парах для скорости отметьте `INCONCLUSIVE` на этой скорости. Загрузка CPU включает обе стороны и маршрутизатор.

~~~bash
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
for tool in ip ss sysctl ethtool iperf3 unshare timeout; do
    command -v "$tool" >/dev/null
done
uname -r
iperf3 --version | sed -n '1p'
ethtool --version
bench_rc=0
sudo -n env LC_ALL=C "PYTHONPATH=$PWD/src:$PWD/docs/helpers" \
    timeout --signal=INT --kill-after=20s 360s unshare --net --mount --propagation private -- \
    /usr/bin/python3 -P -B docs/helpers/m1_udp_gro_vm.py \
    >"$work/udp-gro.json" 2>"$work/udp-gro.log" || bench_rc=$?
printf 'BENCH_UDP RC=%s\n' "$bench_rc"
cat "$work/udp-gro.log"
~~~

Для `BENCH_UDP=PASS` нужны завершённые пары, проверка фактических флагов, `FLAGS_RESTORED=PASS` и `CLEANUP=PASS`. При `M1_FLAGS=BLOCKED` зафиксируйте фактические флаги и причину отказа. Замеры Tailscale, Hysteria 2 и физического WAN остаются отдельными этапами.

Опубликуйте `<UTC>_m1-udp-gro-vm.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `M1_CONTRACTS`, `BENCH_UDP`, восстановления флагов и очистки, число сопоставимых пар на каждой скорости и первую ошибку. Не переносите вывод о производительности на физический WAN по результату veth.
