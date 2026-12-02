# ThinkCentre · P1-NFQ-04 · окна исходящих пакетов TCP и UDP

Проверить окна Engine после перехода на счётчик исходящего направления conntrack. Для каждого протокола сравнить короткие и длинные ответы на отдельных двусторонних потоках. Сверить число исходящих и ответных пакетов по отдельным контрольным счётчикам. [Приёмка глубины и восстановления NFQUEUE](https://github.com/1521572-lang/xgw/blob/1a8cd1dd695f56df9703ee303d08d833c6c0bd31/docs/reports/2026-12-02T170536Z_p1-nfqueue-kernel-depth.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `b1b0ff50f9bc5c2bae14d14345578e675566eeaf` |
| Родитель | `590ea1cfd87c1469ec2a019f9c5d3138084df823` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfqueue-direction-window-20261202` |
| SHA-256 бандла | `7f31e852d07436c82113fd79d166e05d68e8237be6bb9848480f63aa9e258070` |

[Бандл кандидата](artifacts/xgw-p1-nfqueue-direction-window.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Для автоматической очереди нужна регистрация привилегированной фазы и группы контрактов. Стенд использует два отдельных сетевых пространства и временную пару veth. Стенд загружает правила, сгенерированные XGW, и считает совпадения при отсутствии обработчика NFQUEUE. Успешная доставка при этом проверяет штатный режим обхода пустой очереди. Счётчики рабочих служб только читаются.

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
card=docs/handoff/P1-NFQUEUE-DIRECTION-WINDOW-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-direction-window.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 7f31e852d07436c82113fd79d166e05d68e8237be6bb9848480f63aa9e258070 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-direction-window-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = b1b0ff50f9bc5c2bae14d14345578e675566eeaf
test "$PARENT" = 590ea1cfd87c1469ec2a019f9c5d3138084df823
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы

Укажи абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. При отказе `sudo -n` запроси доступ для точной команды в окне или отметь `WINDOW=BLOCKED_ACCESS`. После ошибки любой фазы выполни доступные проверки.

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
    phase CONTRACTS "${pytest_run[@]}" --junitxml="$D/contracts.xml" tests/test_nfqws2.py tests/test_nft.py
else
    echo CONTRACTS=BLOCKED_DEPENDENCY
fi
window() {
    local tool host_ns lab LC_ALL=C
    export LC_ALL
    for tool in /usr/sbin/ip /usr/sbin/nft /usr/sbin/ethtool /usr/bin/nsenter /usr/bin/unshare; do
        if [[ ! -x $tool ]]; then
            echo WINDOW_DEPENDENCY=missing_tool
            return 2
        fi
    done
    host_ns=$(stat -Lc %i /proc/self/ns/net) || return
    lab=$(sudo -n /usr/bin/mktemp -d /run/xgw-nfqueue-window.XXXXXXXX) || return
    git -C "$D/git" archive "$SHA" src/xgw docs/helpers/audit_kernel_lab.py |
        sudo -n /usr/bin/tar --no-same-owner --no-same-permissions -xf - -C "$lab" || return
    sudo -n /usr/bin/install -m 0600 "$lab/docs/helpers/audit_kernel_lab.py" "$lab/audit_kernel_lab.py" ||
        return
    sudo -n /usr/bin/timeout -k 3s 30s /usr/bin/unshare --net --pid --fork --mount-proc \
        --kill-child --propagation private /usr/bin/python3 -I -B "$lab/audit_kernel_lab.py" \
        engine-window "$host_ns"
}
window_rc=0
window >"$D/window.log" 2>&1 || window_rc=$?
printf 'WINDOW_RC=%s\n' "$window_rc"
if grep -q '^WINDOW_DEPENDENCY=' "$D/window.log"; then
    echo WINDOW=BLOCKED_DEPENDENCY
elif grep -Eq '^sudo: .*password is required|^sudo: .*not allowed|^sudo: .*not in the sudoers|^unshare: .*Operation not permitted' \
        "$D/window.log"; then
    echo WINDOW=BLOCKED_ACCESS
elif (( window_rc == 0 )); then
    echo WINDOW=PASS
else
    echo WINDOW=FAIL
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
| `CONTRACTS` | 148 тестов проходят без пропусков. Указать число подтестов, если установленный pytest их показывает. |
| `WINDOW` | Все четыре сценария доставили ответы и дали 8 совпадений TCP или 4 совпадения UDP. Исходящих пакетов больше окна. Для длинного ответа контрольный счётчик ответных пакетов больше, чем для короткого. В трёх проверках барьера ни один немаркированный исходящий пакет не прошёл к тестовому узлу: в исходном состоянии, после удаления таблицы перехвата и после её восстановления. Маркированный контроль после восстановления доставлен. |
| `HOST_FIELDS` | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-nfqueue-direction-window.md` в ветке `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-DIRECTION-WINDOW-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версию ядра, время UTC, исход каждой фазы, числа пройденных и пропущенных проверок, счётчики каждого сценария и первое расхождение. Недоступную зависимость отметить `BLOCKED_DEPENDENCY`, недоступную операцию записи или чтения — `BLOCKED_ACCESS`. Логи, JUnit, значения полей юнитов и сведения о рабочих интерфейсах оставить у исполнителя. Вернуть ссылку и SHA отчёта.
