# ThinkCentre · P2-OBS-14 · глубина и потери NFQUEUE по профилям

Проверить, что монитор связывает глубину и приращения потерь с подтверждённым активным профилем. Сводка `by_strategy` должна разделять профили внутри режима и сохранять только интервалы, где профиль, ревизия и серия владельца совпадают. Сводка `by_policy` продолжает учитывать те же интервалы режима, что до правки. [Базовый замер задержки](https://github.com/1521572-lang/xgw/blob/4830fa920e6e8968d49c70940eb6dd34f0bac1ad/docs/reports/2026-12-02T173321Z_p1-nfqueue-latency-baseline.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `abce57c8e89c432c355cc1f1ae41ea31ce3601f2` |
| Родитель | `4fa1484bdcf8bf4518bf0579b70c5ae9d121e0a0` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfqueue-profile-metrics-20261202` |
| SHA-256 бандла | `dce8707b6aaad593a86cec0ea159321a18756d9d47fd98ac59e95d005e9f4909` |

[Бандл кандидата](artifacts/xgw-p1-nfqueue-profile-metrics.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Для автоматической очереди нужна регистрация привилегированной фазы и группы контрактов. Контракты пользуются синтетическими снимками и журналами. Привилегированная фаза повторяет принятый сценарий с четырьмя короткими UDP-датаграммами на одном loopback в отдельном сетевом пространстве. Замеры рабочих профилей требуют согласованного окна.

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
card=docs/handoff/P1-NFQUEUE-PROFILE-METRICS-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-profile-metrics.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' dce8707b6aaad593a86cec0ea159321a18756d9d47fd98ac59e95d005e9f4909 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-profile-metrics-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = abce57c8e89c432c355cc1f1ae41ea31ce3601f2
test "$PARENT" = 4fa1484bdcf8bf4518bf0579b70c5ae9d121e0a0
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы

Укажи абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. При отказе `sudo -n` запроси доступ для точной команды в окне или отметь `KERNEL=BLOCKED_ACCESS`. После ошибки любой фазы выполни доступные проверки.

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
kernel() {
    local tool host_ns lab LC_ALL=C
    export LC_ALL
    for tool in /usr/sbin/ip /usr/sbin/nft /usr/bin/sudo /usr/bin/unshare; do
        if [[ ! -x $tool ]]; then
            echo KERNEL_DEPENDENCY=missing_tool
            return 2
        fi
    done
    if ! /usr/bin/python3 -I -B -c 'import ctypes; ctypes.CDLL("libnetfilter_queue.so.1")'; then
        echo KERNEL_DEPENDENCY=libnetfilter_queue
        return 2
    fi
    host_ns=$(stat -Lc %i /proc/self/ns/net) || return
    lab=$(sudo -n /usr/bin/mktemp -d /run/xgw-worker-diag.XXXXXXXX) || return
    git -C "$D/git" archive "$SHA" src/xgw docs/helpers/worker_queue_check.py |
        sudo -n /usr/bin/tar --no-same-owner --no-same-permissions -xf - -C "$lab" || return
    LC_ALL=C sudo -n /usr/bin/timeout -k 3s 30s \
        /usr/bin/unshare --net --propagation private /usr/bin/python3 -I -B \
        "$lab/docs/helpers/worker_queue_check.py" --out "$lab" --host-netns "$host_ns" --pending-only
}
kernel_rc=0
kernel >"$D/kernel.log" 2>&1 || kernel_rc=$?
printf 'KERNEL_RC=%s\n' "$kernel_rc"
if grep -q '^KERNEL_DEPENDENCY=' "$D/kernel.log"; then
    echo KERNEL=BLOCKED_DEPENDENCY
elif grep -Eq '^sudo: .*password is required|^sudo: .*not allowed|^sudo: .*not in the sudoers|^unshare: .*Operation not permitted' \
        "$D/kernel.log"; then
    echo KERNEL=BLOCKED_ACCESS
elif (( kernel_rc == 0 )) && grep -Fxq 'NFQUEUE_PENDING_LAB_OK' "$D/kernel.log"; then
    echo KERNEL=PASS
else
    echo KERNEL=FAIL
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
| `CONTRACTS` | Все 154 теста проходят без пропусков. Подтверждены отдельные сводки профилей и неизменная сумма по режиму, исключение дельт через переключение профиля, смену ревизии или серию владельца. Старый журнал читается. Неподтверждённое, просроченное или недоступное измерение и имена вне списка не дают профильной записи. |
| `KERNEL` | Маркер `NFQUEUE_PENDING_LAB_OK`. На реальной очереди глубина 0 → 1 → 2 → 0, один сброс, две датаграммы после возобновления и недоступные счётчики при отсутствии владельца. Прежняя сводка показывает максимум 2 и дельту потерь 1 за три интервала. |
| `HOST_FIELDS` | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-nfqueue-profile-metrics.md` в ветке `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-PROFILE-METRICS-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версию ядра, время UTC, исход каждой фазы, числа пройденных и пропущенных проверок, наблюдения стенда и первое расхождение. Недоступную зависимость отметить `BLOCKED_DEPENDENCY`, недоступную операцию записи или чтения — `BLOCKED_ACCESS`. Логи, JUnit, значения полей юнитов и сведения о рабочих интерфейсах оставить у исполнителя. Вернуть ссылку и SHA отчёта.
