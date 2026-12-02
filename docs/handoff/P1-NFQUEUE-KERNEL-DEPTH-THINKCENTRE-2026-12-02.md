# ThinkCentre · P1-NFQ-04 и P2-OBS-14 · глубина и восстановление NFQUEUE на loopback

Проверить показания XGW на реальной очереди Linux при отсутствующем обработчике, удержании пакета без решения, переполнении и возобновлении обработки. Измерить время от возобновления чтения уведомлений до доставки двух принятых датаграмм. [Контрактная приёмка глубины](https://github.com/1521572-lang/xgw/blob/ac3a41d070ece07675d8dde5e16d66bd85eae644/docs/reports/2026-12-02T165128Z_p1-nfqueue-pending.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `590ea1cfd87c1469ec2a019f9c5d3138084df823` |
| Родитель | `d400d8e39986ff296c24b5a002eef0243c93012c` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfqueue-kernel-depth-20261202` |
| SHA-256 бандла | `fc681b90efd0fa0b215713b9fd4d9aa942f13f04f1ca173d6ba9fe9470aec0b3` |

[Бандл кандидата](artifacts/xgw-p1-nfqueue-kernel-depth.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Для автоматической очереди потребуется регистрация привилегированной фазы и группы контрактов на ThinkCentre. Привилегированная фаза запускается с корневой копией закреплённого дерева. Помощник проверяет отдельный namespace и наличие только loopback до настройки правила. За весь прогон отправляются четыре короткие датаграммы на loopback. Снимки рабочих служб читаются до и после. Сценарий использует обычные решения NFQUEUE и не измеряет профили TCP/UDP шлюза.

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
card=docs/handoff/P1-NFQUEUE-KERNEL-DEPTH-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-kernel-depth.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' fc681b90efd0fa0b215713b9fd4d9aa942f13f04f1ca173d6ba9fe9470aec0b3 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-kernel-depth-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 590ea1cfd87c1469ec2a019f9c5d3138084df823
test "$PARENT" = d400d8e39986ff296c24b5a002eef0243c93012c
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
    local tool host_ns lab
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
| `CONTRACTS` | Все 145 проверок проходят без пропусков. |
| `KERNEL` | Маркер `NFQUEUE_PENDING_LAB_OK`. Без обработчика глубина неизвестна и датаграмма не доставляется. После подключения глубина 0. Перед первым решением глубина 1 при нулевых потерях. При заполненной двухместной очереди глубина 2 и один сброс. После выдачи решений доставлено две датаграммы, глубина 0, сброс остаётся 1, потери netlink 0. После закрытия показания недоступны. Монитор показывает максимум 2 и одну потерю за три интервала. Указать измеренное время возобновления в мс. |
| `HOST_FIELDS` | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-nfqueue-kernel-depth.md` в ветке `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-KERNEL-DEPTH-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версию ядра, время UTC, исход каждой фазы, числа пройденных и пропущенных проверок, наблюдения каждого сценария и первое расхождение. Недоступную зависимость отметить `BLOCKED_DEPENDENCY`, недоступную операцию записи или чтения — `BLOCKED_ACCESS`. Логи, JUnit, значения полей юнитов и сведения о рабочих интерфейсах оставить у исполнителя. Вернуть ссылку и SHA отчёта.
