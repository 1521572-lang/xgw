# ThinkCentre · P2-OBS-14 · базовый замер задержки NFQUEUE

Измерить доставку коротких UDP-датаграмм с NFQUEUE и по прямому контрольному пути на одном loopback. Снять медиану и p95 времени от отправки до получения при группах по одной и по восемь датаграмм. Отдельно измерить возобновление после ожидания решений для восьми пакетов. [Приёмка окон TCP и UDP](https://github.com/1521572-lang/xgw/blob/89cadac56936b9ce450e784527fb9ec71123fd0c/docs/reports/2026-12-02T172106Z_p1-nfqueue-direction-window.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `4fa1484bdcf8bf4518bf0579b70c5ae9d121e0a0` |
| Родитель | `b1b0ff50f9bc5c2bae14d14345578e675566eeaf` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfqueue-latency-baseline-20261202` |
| SHA-256 бандла | `051ce4c9f340e3c5fef2ed4d80fff4f3097ef401b1a81b32aad42d0f3a1b3be1` |

[Бандл кандидата](artifacts/xgw-p1-nfqueue-latency-baseline.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Для автоматической очереди нужна регистрация привилегированной фазы и группы контрактов. Помощник выполняется из корневой копии закреплённого дерева. До загрузки правила он проверяет отдельное сетевое пространство с одним loopback. Группы фиксированы, во всех режимах отправляются 264 короткие датаграммы суммарно. Замеры включают работу тестового приложения и планировщика. Они служат базой для сравнения профилей под рабочей нагрузкой.

## 1. Закрепить дерево кандидата

Запустить в Bash из имеющегося полного клона XGW. При отказе `PIN` опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-LATENCY-BASELINE-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-latency-baseline.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 051ce4c9f340e3c5fef2ed4d80fff4f3097ef401b1a81b32aad42d0f3a1b3be1 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-latency-baseline-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 4fa1484bdcf8bf4518bf0579b70c5ae9d121e0a0
test "$PARENT" = b1b0ff50f9bc5c2bae14d14345578e675566eeaf
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы

Укажи абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. При отказе `sudo -n` запроси доступ для точной команды в окне или отметь `LATENCY=BLOCKED_ACCESS`. После ошибки любой фазы выполни доступные проверки.

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
snapshot() {
    local slots
    slots=$(systemctl list-units --plain --no-legend --state=active 'xgw-singbox*.service' |
            awk '{print $1}' | sort) || return 1
    systemctl show -p Id -p LoadState -p ActiveState -p SubState -p InvocationID \
        -p ExecMainStartTimestampMonotonic -p NRestarts \
        xgw.service xgw-xray.service $slots
}
host_before=0
snapshot >"$D/before" || host_before=$?
cd "$TREE"
phase() {
    local label=$1 rc=0
    shift
    mkdir -p "$D/$label"/{home,tmp,run}
    chmod 0700 "$D/$label/run"
    env -i PATH=/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8 HOME="$D/$label/home" \
        TMPDIR="$D/$label/tmp" XDG_RUNTIME_DIR="$D/$label/run" \
        XGW_ROOT="$D/$label/xgw" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 10s 5m "$@" >"$D/$label/log" 2>&1 || rc=$?
    printf '%s_RC=%d\n' "$label" "$rc"
}
pytest_run=( "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs )
if "$PY" -B -P -c 'import pytest'; then
    phase CONTRACTS "${pytest_run[@]}" --junitxml="$D/contracts.xml" \
        tests/test_desync_worker.py tests/test_zapret2_panel.py tests/test_desync_monitor_queue.py \
        tests/test_desync_event_socket.py tests/test_cdn_queue_observation.py
else
    echo CONTRACTS=BLOCKED_DEPENDENCY
fi
latency() {
    local tool host_ns lab LC_ALL=C
    export LC_ALL
    for tool in /usr/sbin/ip /usr/sbin/nft /usr/bin/sudo /usr/bin/unshare; do
        if [[ ! -x $tool ]]; then
            echo LATENCY_DEPENDENCY=missing_tool
            return 2
        fi
    done
    if ! /usr/bin/python3 -I -B -c 'import ctypes; ctypes.CDLL("libnetfilter_queue.so.1")'; then
        echo LATENCY_DEPENDENCY=libnetfilter_queue
        return 2
    fi
    host_ns=$(stat -Lc %i /proc/self/ns/net) || return
    lab=$(sudo -n /usr/bin/mktemp -d /run/xgw-worker-diag.XXXXXXXX) || return
    git -C "$D/git" archive "$SHA" src/xgw docs/helpers/worker_queue_check.py |
        sudo -n /usr/bin/tar --no-same-owner --no-same-permissions -xf - -C "$lab" || return
    LC_ALL=C sudo -n /usr/bin/timeout -k 3s 30s \
        /usr/bin/unshare --net --propagation private /usr/bin/python3 -I -B \
        "$lab/docs/helpers/worker_queue_check.py" --out "$lab" --host-netns "$host_ns" --latency-only
}
latency_rc=0
latency >"$D/latency.log" 2>&1 || latency_rc=$?
printf 'LATENCY_RC=%s\n' "$latency_rc"
if grep -q '^LATENCY_DEPENDENCY=' "$D/latency.log"; then
    echo LATENCY=BLOCKED_DEPENDENCY
elif grep -Eq '^sudo: .*password is required|^sudo: .*not allowed|^sudo: .*not in the sudoers|^unshare: .*Operation not permitted' \
        "$D/latency.log"; then
    echo LATENCY=BLOCKED_ACCESS
elif (( latency_rc == 0 )) && grep -Fxq 'NFQUEUE_LATENCY_LAB_OK' "$D/latency.log"; then
    echo LATENCY=PASS
else
    echo LATENCY=FAIL
fi
host_after=0
snapshot >"$D/after" || host_after=$?
if (( host_before || host_after )) || ! grep -q '^LoadState=loaded$' "$D/before" ||
   grep -q '^LoadState=not-found$' "$D/before" "$D/after"; then
    echo HOST_FIELDS=UNAVAILABLE
elif cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DIFFER
fi
~~~

| Фаза | Критерий |
| --- | --- |
| `PIN` | SHA-256, ref, кандидат и родитель совпали. Дерево извлечено из коммита кандидата. |
| `CONTRACTS` | 145 тестов проходят без пропусков. |
| `LATENCY` | Маркер `NFQUEUE_LATENCY_LAB_OK`. Во всех четырёх случаях доставлено 64 из 64 уникальных датаграмм. Записаны p50 и p95 в мс. В двух замерах NFQUEUE дельты сбросов и потерь netlink равны нулю, в прямом контроле эти счётчики недоступны. После паузы доставлено 8 из 8 ожидавших пакетов, глубина вернулась к нулю и счётчики потерь совпали; записано время возобновления. Норматив задержки не задан. |
| `HOST_FIELDS` | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-nfqueue-latency-baseline.md` в ветке `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-LATENCY-BASELINE-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версию ядра, время UTC, исход каждой фазы, числа пройденных и пропущенных проверок, p50, p95, потери, время восстановления и первое расхождение. Недоступную зависимость отметить `BLOCKED_DEPENDENCY`, недоступную операцию записи или чтения — `BLOCKED_ACCESS`. Логи, JUnit, значения полей юнитов и сведения о рабочих интерфейсах оставить у исполнителя. Вернуть ссылку и SHA отчёта.
