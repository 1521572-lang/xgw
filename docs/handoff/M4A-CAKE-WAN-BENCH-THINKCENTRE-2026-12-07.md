# ThinkCentre · M4a · сравнение fq_codel и CAKE на синтетическом WAN

Записи лимитов QUIC, перезагрузка и откат приняты в VM на `0041a0c1`. Для отдельной фазы CAKE помощник создаёт внутри VM три сетевых пространства имён с синтетическим трафиком и ограничением HTB в 40 Мбит/с. Первым TCP-прогоном измеряется фактическая пропускная способность, CAKE получает 95% от измерения. В точке отправки `fq_codel` сравнивается с политикой `CAKE diffserv4 nat` с ограничением полосы. Все пакеты остаются на виртуальных интерфейсах стенда. [Отчёт VM](https://github.com/1521572-lang/xgw/blob/e68a2d0a206133ae48f29d24b9d8bc155e5582a3/docs/reports/2026-12-07T1155Z_wave-m4a-quic-vm-kernel.md) · [Руководство tc-cake](https://man7.org/linux/man-pages/man8/tc-cake.8.html)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-wave-m4a-cake-wan-bench-2026-12-07-ca501461` |
| Кандидат | `ca501461bd6be60d1d110dab36d870545688b1b0` |
| Родитель и предок бандла | `babcfa63f51bf206e9626fc68ae0b0f7ec7acb15` |
| Ветка бандла | `refs/heads/test/m4a-cake-wan-bench-20261207` |
| SHA-256 бандла | `d5130f447acb68a4877d5b52f8b0c8136350824f6b4040c6337d515ffa15e85f` |

## Закрепление

Выполните в одной оболочке Bash в выделенной Ubuntu 24.04 amd64 с KVM и systemd. `TASK_SHA` возьмите из ссылки на карточку.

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
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=babcfa63f51bf206e9626fc68ae0b0f7ec7acb15
candidate=ca501461bd6be60d1d110dab36d870545688b1b0
card=docs/handoff/M4A-CAKE-WAN-BENCH-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-m4a-cake.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-m4a-cake-wan-bench.bundle" >"$work/code.bundle"
printf '%s  %s\n' d5130f447acb68a4877d5b52f8b0c8136350824f6b4040c6337d515ffa15e85f \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/m4a-cake-wan-bench-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
~~~

## Измерение

Нужны iproute2, iputils-ping, iperf3, Python 3 и доступные в ядре VM дисциплины CAKE, HTB и fq_codel. Пакеты устанавливайте только в выделенной VM. Помощник чередует порядок трёх пар, использует по четыре TCP-потока и снимает RTT без нагрузки и во время нагрузки. Вывод содержит измеренную полосу, медиану и p95 RTT, потери ICMP, ретрансляции TCP, CPU VM, снимок восстановленной очереди и статус очистки. При недоступной дисциплине или другой предпосылке зафиксируйте `BENCH_CAKE=BLOCKED` с конкретной причиной. [Параметры iperf3](https://software.es.net/iperf/invoking.html)

~~~bash
for tool in ip tc ss ping iperf3; do
    command -v "$tool" >/dev/null
done
sudo -n true
cake_rc=0
sudo -n timeout --signal=INT --kill-after=60s 240s /usr/bin/python3 \
    docs/helpers/m4a_cake_bench.py >"$work/cake.json" 2>"$work/cake.stderr" || cake_rc=$?
printf 'BENCH_CAKE_RC=%s\n' "$cake_rc"
if ip netns list | awk '{print $1}' | grep -Eq '^xgw-cake-'; then
    printf 'CLEANUP=FAIL\n'
else
    printf 'CLEANUP=PASS\n'
fi
~~~

Опубликуйте `<UTC>_wave-m4a-cake-wan-bench.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA карточки, кандидата, родителя и бандла, исходы `PIN`, `BENCH_CAKE` и `CLEANUP`, версию ядра и iperf3, фактическое ограничение и результаты всех шести проходов. Применимость вывода ограничена синтетической топологией и заданными условиями. Сырые JSON и журнал оставьте в закрытом каталоге VM.
