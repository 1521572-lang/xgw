# ThinkCentre · M1/D4 · UDP GRO на маршруте Hysteria 2

Сравните UDP внутри туннеля Hysteria 2 в отдельной VM. Контрольный прогон обычного UDP проверяет общий помощник после выделения настройки флагов и очистки. В предыдущем отчёте на 50 и 150 Мбит/с сопоставимы все четыре пары, на 300 Мбит/с две из четырёх. [Отчёт UDP](https://github.com/1521572-lang/xgw/blob/42ce6ed4b0e99b260b24b7870cb3620e584b05a2/docs/reports/2026-12-07T2100Z_m1-udp-gro-vm.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `m1-hysteria2-gro-vm-2026-12-08-1624dd4d` |
| Кандидат | `1624dd4dd50db50fdd5d20f368fe16563414eeb1` |
| Родитель и предок бандла | `4ed9cee04317d75fa5791c25803d1a6b71220087` |
| Ветка бандла | `refs/heads/test/m1-hysteria2-gro-vm-20261208` |
| SHA-256 бандла | `c56d2751ae8c6ff8ed1babe372b897672300ea0bb8f4a8d3ba981c4675a4ba90` |

## A. Закрепление и локальные контракты

Выполните блоки в одной оболочке Bash в выделенной VM Ubuntu 24.04 amd64 с KVM и systemd. Укажите полный `TASK_SHA` из ссылки на карточку и абсолютный `TEST_PY` с pytest. Для туннеля укажите абсолютный `SINGBOX_ARCHIVE` с Linux amd64 архивом sing-box 1.14.7. Подойдёт архив из прогона M2 со сверкой по хешу из кандидата. [Отчёт M2](https://github.com/1521572-lang/xgw/blob/452809104d8678d68e70ed0f54ddc00a1beff588/docs/reports/2026-12-06T0742Z_wave-m2-hysteria2-import.md) · [Релиз sing-box](https://github.com/SagerNet/sing-box/releases/tag/v1.14.7)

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
parent=4ed9cee04317d75fa5791c25803d1a6b71220087
candidate=1624dd4dd50db50fdd5d20f368fe16563414eeb1
card=docs/handoff/M1-HYSTERIA2-GRO-VM-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-m1-hysteria2-gro-vm.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-m1-hy2-gro.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' c56d2751ae8c6ff8ed1babe372b897672300ea0bb8f4a8d3ba981c4675a4ba90 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/m1-hysteria2-gro-vm-20261208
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
    tests/test_diag.py tests/test_nfqws2.py tests/test_convert.py tests/test_parsers.py \
    tests/test_singbox.py || contracts_rc=$?
printf 'M1_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## B. Контрольная пересылка UDP

Нужны `iproute2`, `ethtool` и `iperf3` с полями `end.sum_sent` и `end.sum_received` для UDP. Они есть в iperf3 3.16. Запишите версию ядра, число vCPU, нагрузку хоста, если доступна, и версии инструментов. Обычный UDP повторяет по четыре чередующиеся пары на 50, 150 и 300 Мбит/с, полезная нагрузка 1200 байт. Критерий повторного прогона включает восстановление флагов и очистку, а сопоставимость пар оценивается по фактической скорости отправителя. [Формат iperf3 3.16](https://github.com/esnet/iperf/blob/3.16/src/iperf_api.c)

~~~bash
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
for tool in ip ss sysctl ethtool iperf3 unshare timeout; do
    command -v "$tool" >/dev/null
done
uname -r
nproc
iperf3 --version | sed -n '1p'
ethtool --version
ip netns list >"$work/netns-before.txt"
udp_rc=0
sudo -n env LC_ALL=C "PYTHONPATH=$PWD/src:$PWD/docs/helpers" \
    timeout --signal=INT --kill-after=20s 360s unshare --net --mount --propagation private -- \
    /usr/bin/python3 -P -B docs/helpers/m1_udp_gro_vm.py \
    >"$work/udp-gro.json" 2>"$work/udp-gro.log" || udp_rc=$?
printf 'BENCH_UDP RC=%s\n' "$udp_rc"
cat "$work/udp-gro.log"
ip netns list >"$work/netns-after-udp.txt"
diff -u "$work/netns-before.txt" "$work/netns-after-udp.txt"
~~~

## C. Hysteria 2

В трёх новых пространствах имён sing-box на стороне клиента принимает TCP-контроль и UDP iperf3 на локальном порту. Данные идут через QUIC, а iperf3-сервер слушает только loopback на стороне сервера. Для TLS создаётся временный сертификат стенда с доверенной копией у клиента. Начальный прогон должен подтвердить получение UDP до сравнения флагов. [Поля direct](https://sing-box.sagernet.org/configuration/inbound/direct/) · [Вход Hysteria 2](https://sing-box.sagernet.org/configuration/inbound/hysteria2/) · [Выход Hysteria 2](https://sing-box.sagernet.org/configuration/outbound/hysteria2/) · [TLS](https://sing-box.sagernet.org/configuration/shared/tls/)

На каждой из скоростей 10, 30 и 50 Мбит/с сравните четыре пары по 6 секунд, полезная нагрузка 1000 байт. Меняется только `rx-udp-gro-forwarding` на входе маршрутизатора. Общий GRO включён, `rx-gro-list` выключен, фактические флаги сверяются перед каждой пробой. Скорости выбраны с учётом потерь предыдущего замера и дополнительных затрат на туннель. Измеряется профиль BBR sing-box по умолчанию. [Параметры Hysteria 2](https://sing-box.sagernet.org/configuration/outbound/hysteria2/#up_mbps-down_mbps)

~~~bash
command -v openssl >/dev/null
archive=${SINGBOX_ARCHIVE:?Укажите абсолютный путь к архиву sing-box 1.14.7 Linux amd64}
[[ "$archive" = /* ]]
printf '%s  %s\n' f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a \
    "$archive" | sha256sum --strict -c -
singbox="$work/sing-box"
tar -xOzf "$archive" sing-box-1.14.7-linux-amd64/sing-box >"$singbox"
chmod 0700 "$singbox"
"$singbox" version
hy2_rc=0
sudo -n env LC_ALL=C "PYTHONPATH=$PWD/src:$PWD/docs/helpers" \
    timeout --signal=INT --kill-after=20s 360s unshare --net --mount --propagation private -- \
    /usr/bin/python3 -P -B docs/helpers/m1_hysteria2_gro_vm.py --sing-box "$singbox" \
    >"$work/hy2-gro.json" 2>"$work/hy2-gro.log" || hy2_rc=$?
printf 'BENCH_HY2 RC=%s\n' "$hy2_rc"
cat "$work/hy2-gro.log"
ip netns list >"$work/netns-after-hy2.txt"
diff -u "$work/netns-before.txt" "$work/netns-after-hy2.txt"
~~~

## Отчёт

Для обеих пересылок приведите число сопоставимых пар на каждой скорости и медианы фактических скорости отправителя и получения, потерь, джиттера и загрузки всей VM для каждого состояния по этим парам. Допуск для каждого отправителя и разницы отправителей в паре составляет 10% от задания. При менее чем трёх сопоставимых парах для скорости поставьте `INCONCLUSIVE`. Отдельно укажите приём UDP в начальном прогоне туннеля. Для успешного туннельного замера нужны `CORE_CONFIG=PASS`, `TUNNEL_UDP=PASS`, все 12 пар, `PROCESSES_STOPPED=PASS`, `FLAGS_RESTORED=PASS` и `CLEANUP=PASS`.

Опубликуйте один обезличенный `<UTC>_m1-hysteria2-gro-vm.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `M1_CONTRACTS`, `BENCH_UDP`, `BENCH_HY2`, проверки восстановления и первую ошибку. При недоступной зависимости укажите `BLOCKED` для её фазы и выполните доступные фазы. Сохраните JUnit, JSON и журналы в закрытом каталоге VM. Сравнение относится к синтетическому маршруту veth с Hysteria 2. Проверки Tailscale и физического WAN остаются отдельными этапами.
