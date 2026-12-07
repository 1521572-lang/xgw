# ThinkCentre · M4a · повтор парного замера CAKE

На `ca501461` калибровка при HTB 40 Мбит/с дала 23,6–26,4 Мбит/с и шесть парных проходов остались невыполненными. В новой ревизии помощник проверяет профили 40, 20 и 10 Мбит/с по убыванию. Для каждого нужны три калибровки в пределах 75–105% от заданного ограничения и отношение минимума к максимуму не ниже 0,90. CAKE получает 95% медианы первого подходящего профиля. Выбранный профиль фиксируется на три пары. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/ea34fd73d5a4cf5441f34b4e2261b3712b9ce50f/docs/reports/2026-12-07T1228Z_wave-m4a-cake-wan-bench.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-wave-m4a-cake-adaptive-wan-2026-12-07-0f3e652d` |
| Кандидат | `0f3e652de5d9ca1a94e88df3a37e7e374abac3db` |
| Родитель и предок бандла | `2b810b6976d4de314b5ee5c72c0913bc1412e6f8` |
| Ветка бандла | `refs/heads/test/m4a-cake-adaptive-wan-20261207` |
| SHA-256 бандла | `f73b45ba09bca6f2fabfc580380a0e4f4ce787f27d38abb63695f1de1a03ba84` |

## Закрепление и контракты

Выполните в одной оболочке Bash в выделенной Ubuntu 24.04 amd64 с KVM и systemd. `TASK_SHA` возьмите из ссылки на карточку, `TEST_PY` укажите абсолютным путём к Python с pytest. Локальные контракты проверяют выбор меньшего профиля и остановку при отсутствии стабильного профиля.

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
parent=2b810b6976d4de314b5ee5c72c0913bc1412e6f8
candidate=0f3e652de5d9ca1a94e88df3a37e7e374abac3db
card=docs/handoff/M4A-CAKE-ADAPTIVE-WAN-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-m4a-cake.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-m4a-cake-adaptive-wan.bundle" >"$work/code.bundle"
printf '%s  %s\n' f73b45ba09bca6f2fabfc580380a0e4f4ce787f27d38abb63695f1de1a03ba84 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/m4a-cake-adaptive-wan-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
local_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --basetemp "$work/contracts-pytest" --junitxml "$work/contracts.xml" \
    tests/test_m4a_cake_bench.py || local_rc=$?
printf 'CALIBRATION_CONTRACTS_RC=%s\n' "$local_rc"
~~~

## Измерение

Нужны iproute2, iputils-ping, iperf3, Python 3 и доступные в ядре VM дисциплины CAKE, HTB и fq_codel. Пакеты устанавливайте только в выделенной VM. Сохраните все записи калибровки из `cake.stderr`. Для `BENCH_CAKE=PASS` нужны шесть проходов в трёх парах, `baseline_stable=true`, восстановленная очередь и чистые пространства имён. Если один из проходов fq_codel отличается по полосе более чем на 15% от медианы калибровки, отразите дрейф и сохраните сырые измерения. При отсутствии стабильного профиля укажите `BENCH_CAKE=BLOCKED` со всеми калибровочными значениями.

~~~bash
for tool in ip tc ss ping iperf3; do
    command -v "$tool" >/dev/null
done
sudo -n true
cake_rc=0
sudo -n timeout --signal=INT --kill-after=60s 360s /usr/bin/python3 \
    docs/helpers/m4a_cake_bench.py >"$work/cake.json" 2>"$work/cake.stderr" || cake_rc=$?
printf 'BENCH_CAKE_RC=%s\n' "$cake_rc"
if ip netns list | awk '{print $1}' | grep -Eq '^xgw-cake-'; then
    printf 'CLEANUP=FAIL\n'
else
    printf 'CLEANUP=PASS\n'
fi
~~~

Опубликуйте `<UTC>_wave-m4a-cake-adaptive-wan.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA карточки, кандидата, родителя и бандла, исходы `PIN`, `CALIBRATION_CONTRACTS`, `BENCH_CAKE` и `CLEANUP`, версии ядра и iperf3, выбранный профиль и результаты шести проходов. Применимость вывода ограничена синтетической топологией. Сырые JSON и журнал оставьте в закрытом каталоге VM.
