# ThinkCentre · R-09/R-26 · нативные события ip и nft

Flash проверяет, как нативные `ip` и `nft` доставляют события в NetEvents. В R-26 непривилегированное создание пространства имён было заблокировано. Здесь повторяется тот же нативный сценарий с проверкой R-09, где два удаления в окне записи дают одно пробуждение после закрытия окна. Резервный запуск использует отдельное сетевое пространство, как в автономной проверке R-02. [Отчёт R‑09](https://github.com/1521572-lang/xgw/blob/37e1362113e135f8b825e60502b19d3768852044/docs/reports/2026-12-06T1204Z_r09-network-rule-events.md) · [Отчёт R‑26](https://github.com/1521572-lang/xgw/blob/29817dd5a3741b17e47d39059e3796c0f7428320/docs/reports/2026-12-06T1708Z_r26-monitor-locale.md) · [Изоляция R‑02](https://github.com/1521572-lang/xgw/blob/57a0fb07d4ca768de4b0e244db894632c61f72f7/docs/reports/2026-12-06T033000Z_r02-release-offline-netns.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r09-r26-native-monitors-2026-12-06-fd08328e |
| Кандидат | fd08328e7b65f9a0e193339002e28023e4c3a3e0 |
| Родитель | 8d3ab5896f8171addd7d5c481542c9985ac87158 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r09-r26-native-monitors-20261206 |
| SHA-256 бандла | 4a607989bcc761440cdc9dad18f7f3df0213a923a889446ffc95b8e15f463ea6 |

[Бандл](artifacts/xgw-r09-r26-native-monitors.bundle)

## Закрепление и запуск

Из полного клона задайте `TASK_SHA` коммитом публикации этой карточки и `TEST_PY` абсолютным путём к Python 3.12 с pytest. Начните обычным пользователем. Для нативной фазы разрешён резервный вход через `sudo -n unshare --net` при доступном на стенде sudo. Команды изменения интерфейсов и таблиц выполняются во вложенном сетевом пространстве, созданном тестом. Проверка не требует остановки или перенастройки шлюза.

~~~bash
set -euo pipefail
umask 077
if (( EUID == 0 )); then exit 2; fi
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r09-r26.XXXXXXXX)
task=docs/handoff/R09-R26-NATIVE-MONITORS-THINKCENTRE-2026-12-06.md
artifact=docs/handoff/artifacts/xgw-r09-r26-native-monitors.bundle
candidate=fd08328e7b65f9a0e193339002e28023e4c3a3e0
parent=8d3ab5896f8171addd7d5c481542c9985ac87158
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/r09-r26-native-monitors-20261206
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags https://github.com/1521572-lang/xgw.git \
    refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
test "$(git -C "$repo" log -1 --format=%H "$TASK_SHA" -- "$task")" = "$TASK_SHA"
git -C "$repo" show "$TASK_SHA:$artifact" > "$work/code.bundle"
printf '%s  %s\n' 4a607989bcc761440cdc9dad18f7f3df0213a923a889446ffc95b8e15f463ea6 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
cd "$work/src"

npath=/usr/sbin:/usr/bin:/sbin:/bin
phase="$work/contracts"
mkdir -p "$phase/home" "$phase/tmp"
rc=0
env -i PATH="$npath" LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
    XGW_ROOT="$phase/root" PYTHONPATH="$work/src/src:$work/src/tests" \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 3s 240s "$TEST_PY" -B -m pytest \
    -o addopts= -p no:cacheprovider -q -rs --tb=short --basetemp "$phase/pt" \
    --junitxml "$phase/junit.xml" tests/test_events.py tests/test_net.py \
    --deselect=tests/test_events.py::test_monitor_events_arrive_while_process_runs \
    > "$phase/output.log" 2>&1 || rc=$?
cat "$phase/output.log"
printf 'CONTRACTS_EXIT=%s\n' "$rc"

phase="$work/native"
mkdir -p "$phase/home" "$phase/tmp"
for bin in /usr/bin/unshare /usr/bin/nsenter /usr/sbin/ip /usr/sbin/nft; do
    if [[ ! -x "$bin" ]]; then printf 'NATIVE=BLOCKED (%s unavailable)\n' "$bin"; exit 0; fi
done
/usr/sbin/ip -Version
/usr/sbin/nft --version
/usr/bin/busctl --version | sed -n '1p'
host_ns=$(readlink /proc/self/ns/net)
gate='
set -euo pipefail
host_ns=$1
shift
[[ "$(readlink /proc/self/ns/net)" != "$host_ns" ]]
interfaces=$(/usr/sbin/ip -o link show | awk -F ": " "{print \$2}")
routes4=$(/usr/sbin/ip -4 route show default)
routes6=$(/usr/sbin/ip -6 route show default)
tables=$(/usr/sbin/nft list tables)
[[ "$interfaces" = lo && -z "$routes4" && -z "$routes6" && -z "$tables" ]]
/usr/bin/unshare --net -- /usr/bin/true
if (( $# )); then exec "$@"; fi
'
userns=(/usr/bin/unshare --user --map-root-user --net --)
privnet=(sudo -n /usr/bin/unshare --net --)
probe=(/usr/bin/env -i PATH="$npath" LANG=C.UTF-8 /usr/bin/bash -c "$gate" bash "$host_ns")
if timeout -k 2s 10s "${userns[@]}" "${probe[@]}" > "$phase/userns.log" 2>&1; then
    runner=("${userns[@]}")
    printf 'ISOLATION=USERNS\n'
elif timeout -k 2s 10s "${privnet[@]}" "${probe[@]}" > "$phase/privnet.log" 2>&1; then
    runner=("${privnet[@]}")
    cat "$phase/userns.log"
    printf 'ISOLATION=PRIVNET\n'
else
    cat "$phase/userns.log" "$phase/privnet.log"
    printf 'NATIVE=BLOCKED (isolated namespace or privileges unavailable)\n'
    exit 0
fi

rc=0
"${runner[@]}" "${probe[@]}" /usr/bin/timeout -k 3s 90s \
    /usr/bin/env -i PATH="$npath" LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
    XGW_ROOT="$phase/root" PYTHONPATH="$work/src/src:$work/src/tests" \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$TEST_PY" -B -m pytest \
    -o addopts= -p no:cacheprovider -q -rs -s --tb=short --basetemp "$phase/pt" \
    tests/test_events.py::test_monitor_events_arrive_while_process_runs \
    > "$phase/output.log" 2>&1 || rc=$?
cat "$phase/output.log"
printf 'NATIVE_EXIT=%s\n' "$rc"
if (( rc == 0 )) && grep -Fxq 'rules_wakes: during_write=0 after_write=1' "$phase/output.log"; then
    printf 'NATIVE=PASS\n'
else
    printf 'NATIVE=FAIL\n'
fi
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Подтверждены коммит ТЗ, SHA-256 бандла, кандидат и его родитель. При ошибке остальные фазы `NOT_RUN`. |
| `CONTRACTS` | Проходят прежние проверки разбора и локали, включая фикстуру `busctl`, и контракты сетевых правил. |
| `NATIVE` | Во вложенном сетевом пространстве шесть событий доходят в течение секунды при работающих мониторах. Сетевой callback срабатывает внутри окна записи. Удаление цепочки и таблицы даёт ноль вызовов `rules` внутри окна и один после него. При недоступной изоляции или привилегиях укажите `BLOCKED` с причиной. |

## Отчёт

Опубликуйте один обезличенный `docs/reports/<UTC>_r09-r26-native-monitors.md` в ветке `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версии Python и утилит, способ изоляции, исходы фаз, соблюдение порога доставки, счётчики и первую обезличенную ошибку. В примерах замените MAC-адреса и числовые идентификаторы, сохранив структуру вывода. Подтвердите завершение теста и мониторов после прогона. JUnit контрактов и рабочие логи сохраните на ThinkCentre в закрытом каталоге.
