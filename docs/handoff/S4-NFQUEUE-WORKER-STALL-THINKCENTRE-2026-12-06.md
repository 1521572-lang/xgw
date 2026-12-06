# ThinkCentre · S4 · обнаружение зависшего обработчика очереди

Кандидат обнаруживает два последовательных окна от 10 секунд с
ненулевой глубиной очереди и без признаков вынесенных вердиктов.
Engine, Selective и Standalone должны подтвердить остановку своего
обработчика перед повторным запуском. Задержка повторного запуска
берётся из `zapret2.retry_seconds`. Событие `queue_stalled` должно
появиться один раз для наблюдаемого сокета и поколения.
[План волны S](https://github.com/1521572-lang/xgw/blob/74fbe1006e5bf48890b6be7c7f81ff2d428d2656/docs/handoff/AUDIT-WAVE-S-IMPROVEMENTS-2026-12-06.md) · [Счётчики в Linux v7.0](https://github.com/torvalds/linux/blob/v7.0/net/netfilter/nfnetlink_queue.c#L904-L961)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-s4-worker-stall-2026-12-06-0d0c59d5 |
| Кандидат | 0d0c59d5a5300b3135c26c4aceca171693736e43 |
| Родитель · принятый S3 | 2678f3003f63d8ed5390e080fb7bb6bcf9768ef0 |
| Отчёт S3 | 56088b23eb804cdc16949aa34c7ced711a9f8420 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-s4-worker-stall-20261206 |
| SHA-256 бандла | 69d2ebfb3caca058fd4f9bb85de8ec08a8d92343efb4ccf3f56b8fb2e76eac1e |

[Бандл](artifacts/xgw-wave-s4-worker-stall.bundle)

## A. Закрепление

Начните из полного клона на Ubuntu 24.04 amd64. Укажите `TASK_SHA`
из постоянной ссылки на ТЗ и `TEST_PY` как абсолютный путь к
Python 3.12 с pytest и зависимостями XGW. Фазы A и B выполняет
обычный пользователь.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=2678f3003f63d8ed5390e080fb7bb6bcf9768ef0
candidate=0d0c59d5a5300b3135c26c4aceca171693736e43
ref=refs/heads/test/wave-s4-worker-stall-20261206
card=docs/handoff/S4-NFQUEUE-WORKER-STALL-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-s4.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" merge-base --is-ancestor "$task" FETCH_HEAD
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-s4-worker-stall.bundle" >"$work/code.bundle"
printf '%s  %s\n' 69d2ebfb3caca058fd4f9bb85de8ec08a8d92343efb4ccf3f56b8fb2e76eac1e \
    "$work/code.bundle" | sha256sum --strict -c -
if ! git -C "$repo" cat-file -e "$base^{commit}"; then
    git -C "$repo" fetch --no-tags "$remote" "$base"
fi
git clone --quiet --shared --no-checkout "$repo" "$work/src"
git -C "$work/src" bundle verify "$work/code.bundle"
git -C "$work/src" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/src" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/src" rev-parse "$candidate^")" = "$parent"
git -C "$work/src" switch --detach "$candidate"
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Контракты обработчика и панели

~~~bash
cd "$work/src"
contracts_rc=0
env -u XGW_XRAY_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 180s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt" --junitxml "$work/contracts.xml" \
    tests/test_desync_worker.py tests/test_desync_event_socket.py tests/test_nfqws2.py \
    tests/test_zapret2.py tests/test_desync_standalone.py tests/test_zapret2_panel.py \
    tests/test_daemon.py::test_standalone_tick_closes_direct_route_until_xray_and_worker_recover \
    tests/test_daemon.py::test_nfqws2_survives_reload_and_closes_on_shutdown \
    tests/test_daemon.py::test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death \
    || contracts_rc=$?
printf 'CONTRACTS_EXIT=%s\n' "$contracts_rc"
if command -v node >/dev/null; then
    web_rc=0
    timeout -k 3s 60s node --test tests/test_zapret2_web_refresh.cjs || web_rc=$?
    printf 'WEB_EXIT=%s\n' "$web_rc"
else
    printf 'WEB_BLOCKED node_not_available\n'
fi
~~~

| Фаза | Критерий |
|---|---|
| `DETECTOR` | Пустая очередь, продвижение вердиктов, сброс счётчика, пропажа данных и новый сокет сбрасывают наблюдение. Тихое зависание и рост глубины обнаруживаются после двух полных окон. |
| `RECOVERY` | Подставной systemd оставляет зависший юнит активным до подтверждённого stop. Для Engine, Selective и Standalone подтверждаются stop, освобождение слота, пауза и следующее поколение. При неподтверждённом stop Engine не запускает замену. |
| `JOURNAL` | Один `queue_stalled` с глубиной и длительностью проходит через курсор версии 1. Снимок здоровых счётчиков убирается. |
| `WEB` | Панель показывает причину, глубину и длительность. |

## C. Изолированная очередь ядра

Стенд запускает дочерний обработчик и UDP loopback в новых сетевом
и PID-пространствах. Пауза применяется к дочернему процессу внутри
стенда. Замена возобновляет доставку на прежней очереди. Живой
ядровой прогон подтверждает счётчики и замену процесса, а фазу
systemd проверяет подставной исполнитель из B. Выполните C при
любом результате B. Если недоступны namespace, sudo или
`libnetfilter_queue.so.1`, укажите конкретный блокер лаборатории.

~~~bash
cd "$work/src"
snapshot() {
    sudo -n /usr/bin/timeout -k 3s 60s /usr/bin/python3 -I -B - snapshot \
        <docs/helpers/audit_host_observe.py
}
native_phase() (
    set -euo pipefail
    local_dir=$(sudo -n mktemp -d /run/xgw-worker-diag.XXXXXXXX) || exit $?
    [[ "$local_dir" = /run/xgw-worker-diag.* ]] || exit 1
    trap 'rc=$?; sudo -n rm -r -- "$local_dir" || exit 1; exit "$rc"' EXIT
    git archive "$candidate" src/xgw |
        sudo -n tar --no-same-owner --no-same-permissions -xf - -C "$local_dir" || exit $?
    host_netns=$(stat -Lc %i /proc/self/ns/net) || exit $?
    sudo -n /usr/bin/timeout -k 3s 50s /usr/bin/unshare \
        --net --mount --pid --fork --kill-child=KILL --mount-proc \
        /usr/bin/python3 -I -B - --out "$local_dir" --host-netns "$host_netns" --stall-only \
        <docs/helpers/worker_queue_check.py
)
if snapshot >"$work/fib.before" &&
        sudo -n sha256sum /etc/xgw/config.toml /etc/xgw/panel.json >"$work/settings.before"; then
    native_rc=0
    native_phase >"$work/native.out" 2>"$work/native.err" || native_rc=$?
    cat "$work/native.out"
    printf 'NATIVE_EXIT=%s\n' "$native_rc"
    if snapshot >"$work/fib.after" && cmp -s "$work/fib.before" "$work/fib.after" &&
            sudo -n sha256sum --check --status "$work/settings.before"; then
        printf 'GATEWAY_UNCHANGED\n'
    else
        printf 'GATEWAY_COMPARISON_FAILED\n'
    fi
else
    printf 'NATIVE_BLOCKED gateway_baseline_unavailable\n'
fi
~~~

Ожидается `NFQUEUE_STALL_LAB_OK`. В отчёт перенесите глубину,
длительность, два поколения и доставку контрольной дейтаграммы.
Измерение основано на наблюдаемых полях ядра. При fail-open
некоторые ошибки доставки не отражаются в счётчике netlink, поэтому
отчёт ограничен проверенными сценариями.

## Отчёт

Опубликуйте `docs/reports/<UTC>_wave-s4-worker-stall.md` в
`docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата и
родителя, SHA-256 бандла, ОС, ядро и результаты `PIN`, `DETECTOR`,
`RECOVERY`, `JOURNAL`, `WEB`, `NATIVE` и `GATEWAY`.
Укажите число тестов, пропуски и первую обезличенную ошибку.
Оставьте JUnit и снимки шлюза в закрытом каталоге ThinkCentre.
