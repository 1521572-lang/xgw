# ThinkCentre · R‑06/R‑07 · доступность NFQUEUE в VM

Сравните два одинаковых правила очереди с флагом `bypass` и без него. В предыдущем стенде глубина, счётчики потерь и восстановление подтверждены для обычного правила. Отдельный стенд S4 подтвердил обнаружение остановившегося обработчика и доставку после смены поколения. [Отчёт глубины очереди](https://github.com/1521572-lang/xgw/blob/1a8cd1dd695f56df9703ee303d08d833c6c0bd31/docs/reports/2026-12-02T170536Z_p1-nfqueue-kernel-depth.md) · [Отчёт S4](https://github.com/1521572-lang/xgw/blob/9829f74eede1f53115e78d5b20d278bfa8f7aa17/docs/reports/2026-12-06T0706Z_wave-s4-worker-stall.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `r06-r07-nfqueue-bypass-vm-2026-12-08-61b5b8cd` |
| Кандидат | `61b5b8cdb3dd46360afc3cac4594027287a4c2ac` |
| Родитель и предок бандла | `fd4536f6f551bff2b8648c0a820c3ca7f93be48f` |
| Ветка бандла | `refs/heads/test/r06-r07-nfqueue-bypass-vm-20261208` |
| SHA-256 бандла | `1931a1e1b621746f608d911e34099b8099277f4f7405419019b7144a23dc3931` |

## A. Закрепление и локальные контракты

Выполните блоки в одной оболочке Bash в выделенной VM Ubuntu 24.04 amd64 с KVM и systemd. Укажите полный `TASK_SHA` из ссылки на карточку и абсолютный `TEST_PY` с pytest и зависимостями XGW.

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
parent=fd4536f6f551bff2b8648c0a820c3ca7f93be48f
candidate=61b5b8cdb3dd46360afc3cac4594027287a4c2ac
card=docs/handoff/R06-R07-NFQUEUE-BYPASS-VM-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-r06-r07-nfqueue-bypass-vm.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r06-r07-nfqueue.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 1931a1e1b621746f608d911e34099b8099277f4f7405419019b7144a23dc3931 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r06-r07-nfqueue-bypass-vm-20261208
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    PYTHONPATH="$PWD/src" timeout -k 3s 180s "$TEST_PY" -B -m pytest -o addopts= \
    -p no:cacheprovider -q -rs --tb=short --basetemp "$work/contracts" \
    --junitxml "$work/contracts.xml" tests/test_desync_worker.py tests/test_zapret2_panel.py \
    tests/test_desync_monitor_queue.py tests/test_desync_event_socket.py \
    tests/test_cdn_queue_observation.py tests/test_nft.py || contracts_rc=$?
printf 'CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## B. Изолированная очередь ядра

Нужны `iproute2`, `nftables`, `unshare` и `libnetfilter_queue.so.1` из пакета `libnetfilter-queue1`. Каждый запуск получает отдельные сетевое, mount и PID-пространства имён. Правило совпадает только с UDP на одном порту loopback. У двухместной очереди сравниваются отсутствие владельца, удержание пакета до решения, переполнение, выдача решений и повтор после закрытия. Приостановка дочернего обработчика в третьей фазе проверяет обнаружение зависания и восстановление на следующем поколении. [nftables](https://wiki.nftables.org/wiki-nftables/index.php/Queueing_to_userspace) · [Код ядра Linux 6.8](https://github.com/torvalds/linux/blob/v6.8/net/netfilter/nfnetlink_queue.c)

~~~bash
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
test -x /usr/sbin/ip
test -x /usr/sbin/nft
command -v unshare >/dev/null
uname -r
/usr/sbin/nft --version
vm_netns=$(stat -Lc %i /proc/self/ns/net)
native_phase() (
    set -euo pipefail
    case "$1" in
        --pending-only|--pending-bypass-only|--stall-only) ;;
        *) exit 2 ;;
    esac
    staging=$(sudo -n mktemp -d /run/xgw-worker-diag.XXXXXXXX)
    [[ "$staging" =~ ^/run/xgw-worker-diag\.[A-Za-z0-9]+$ ]]
    cleanup() {
        local rc=$?
        sudo -n rm -r -- "$staging" || exit 1
        test ! -e "$staging" || exit 1
        printf 'STAGING_CLEANUP=PASS\n'
        exit "$rc"
    }
    trap cleanup EXIT
    git -C "$work/git" archive "$candidate" src/xgw |
        sudo -n tar --no-same-owner --no-same-permissions -xf - -C "$staging" || exit $?
    sudo -n /usr/bin/timeout -k 4s 55s /usr/bin/unshare \
        --net --mount --pid --fork --kill-child=KILL --mount-proc \
        /usr/bin/python3 -I -B - --out "$staging" --host-netns "$vm_netns" "$1" \
        <docs/helpers/worker_queue_check.py || exit $?
)
for entry in PENDING:--pending-only BYPASS:--pending-bypass-only STALL:--stall-only; do
    phase=${entry%%:*}
    option=${entry#*:}
    rc=0
    native_phase "$option" >"$work/$phase.log" 2>&1 || rc=$?
    cat "$work/$phase.log"
    printf '%s RC=%s\n' "$phase" "$rc"
done
~~~

| Фаза | Критерий |
|---|---|
| `PENDING` | `NFQUEUE_PENDING_LAB_OK`. Без владельца и после закрытия доставка 0, глубина недоступна. До вердикта доставки нет, глубина 1 и потери 0. При переполнении глубина 2, один сброс и потери netlink 0. После вердиктов доставлены два ожидаемых пакета и глубина 0. |
| `BYPASS` | `NFQUEUE_PENDING_BYPASS_LAB_OK`. Без владельца и после закрытия доставлена одна контрольная дейтаграмма в каждой пробе. При удержании и переполнении ожидаются те же глубина, потери и доставка после вердиктов, что у обычного правила. |
| `STALL` | `NFQUEUE_STALL_LAB_OK`. Один сигнал в журнале после двух окон, глубина 5 при нулевых потерях, следующее поколение доставляет контрольную дейтаграмму. |
| `CLEANUP` | `STAGING_CLEANUP=PASS` в каждой фазе. Помощник удалил таблицу, освободил очередь и завершил дочерний обработчик в фазе STALL. |

Опубликуйте один обезличенный `<UTC>_r06-r07-nfqueue-bypass-vm.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, ОС, версию ядра, исходы `PIN`, `CONTRACTS`, `PENDING`, `BYPASS`, `STALL`, `CLEANUP` и первую ошибку. Для каждого правила приведите доставку, глубину, сбросы и время опорожнения. Для STALL укажите длительность зависания и смену поколения. При недоступной зависимости отметьте конкретный блокер и выполните доступные фазы. Замер относится к локальной очереди в VM. Журналы и JUnit сохраните в закрытом каталоге VM.
