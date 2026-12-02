# ThinkCentre · P2-OBS-14 · наблюдаемые опустошения NFQUEUE

Проверить переход глубины из положительной в ноль в непрерывной серии одного подтверждённого профиля. `observed_drains` — число замеченных переходов. `max_drain_sample_gap_s` — наибольшая разница между временем двух замеров такого перехода. Эти поля описывают наблюдения с текущей частотой выборки. Время доставки измеряется отдельно на стенде. [Приёмка сводки по профилям](https://github.com/1521572-lang/xgw/blob/1121d6d23ebd73f915a88a07a3c0304786986a2c/docs/reports/2026-12-02T174654Z_p1-nfqueue-profile-metrics.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `a58987541fd9eb5597b535b40ed7fee57f8695d8` |
| Родитель | `abce57c8e89c432c355cc1f1ae41ea31ce3601f2` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfqueue-drain-observation-20261202` |
| SHA-256 бандла | `efa6fba0e8426fdacf936cf82c58568217166ab34ce00e50c74827fbd4b9a0d3` |

[Бандл кандидата](artifacts/xgw-p1-nfqueue-drain-observation.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Для автоматической очереди нужна регистрация привилегированного стенда, группы контрактов и фазы чтения панели. Стенд использует временный loopback в отдельном сетевом пространстве. Для `OBSERVE` использовать существующую авторизованную сессию панели обычного пользователя. Монитор читает локальный `GET /api/state` 60 секунд с интервалом 15 секунд и записывает обезличенную сводку. Изменения рабочего профиля и активные замеры задержки под рабочей нагрузкой требуют согласованного окна.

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
card=docs/handoff/P1-NFQUEUE-DRAIN-OBSERVATION-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-drain-observation.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' efa6fba0e8426fdacf936cf82c58568217166ab34ce00e50c74827fbd4b9a0d3 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-drain-observation-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = a58987541fd9eb5597b535b40ed7fee57f8695d8
test "$PARENT" = abce57c8e89c432c355cc1f1ae41ea31ce3601f2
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
observe_rc=0
PYTHONPATH="$TREE/src" timeout -k 3s 75s "$PY" -B -P -m xgw.desync.client monitor \
    --seconds 60 --interval 15 --output "$D/observed.jsonl" >"$D/observe.log" 2>&1 || observe_rc=$?
printf 'OBSERVE_RC=%s\n' "$observe_rc"
if (( observe_rc == 124 || observe_rc == 137 )); then
    echo OBSERVE=PARTIAL
elif (( observe_rc == 2 )); then
    echo OBSERVE=BLOCKED_ACCESS
elif (( observe_rc != 0 )); then
    echo OBSERVE=FAIL
elif PYTHONPATH="$TREE/src" "$PY" -B -P -m xgw.desync.client analyze "$D/observed.jsonl" \
        >"$D/observed-summary.json" 2>"$D/analyze.log"; then
    "$PY" -I -B - "$D/observed-summary.json" <<'PYTHON'
import json
import sys
from pathlib import Path

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
summary = report["queue_losses"]
profiles = summary.get("by_strategy", {})
if report["api_errors"] == report["samples"]:
    status = "BLOCKED_ACCESS"
elif report["api_errors"]:
    status = "PARTIAL"
elif not profiles:
    status = "NOT_OBSERVED"
else:
    status = "PASS"
print("OBSERVE=" + status)
print(json.dumps({"samples": report["samples"], "api_errors": report["api_errors"],
                  "samples_with_counters": summary["samples_with_counters"],
                  "by_strategy": profiles}, ensure_ascii=False))
PYTHON
else
    echo OBSERVE=FAIL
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
| `CONTRACTS` | Все 164 теста проходят без пропусков. Подтверждены два наблюдаемых перехода и наибольший интервал выборки. При смене профиля, ревизии, владельца, отсутствии поля или несогласованных временах переход не учитывается. |
| `KERNEL` | Маркер `NFQUEUE_PENDING_LAB_OK`. Две ожидавшие датаграммы доставлены, глубина вернулась к нулю, прежняя сводка показывает максимум 2 и дельту потерь 1. При фиксированной тестовой метке профиля зарегистрирован один переход с положительным интервалом выборки. |
| `OBSERVE` | `PASS` при получении метрик подтверждённого профиля. Отсутствие заметного опустошения допустимо. Если активной подтверждённой очереди или поля в API нет, указать `NOT_OBSERVED`. При недоступной сессии указать `BLOCKED_ACCESS`, при части успешных чтений или таймауте — `PARTIAL`. |
| `HOST_FIELDS` | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-nfqueue-drain-observation.md` в ветке `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-DRAIN-OBSERVATION-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версию ядра, время UTC, исход каждой фазы, числа пройденных и пропущенных проверок, наблюдения стенда и первое расхождение. Для `OBSERVE` опубликовать только числа замеров и ошибок, разрешённые имена профилей, агрегаты потерь, глубины и опустошений. Недоступную зависимость отметить `BLOCKED_DEPENDENCY`, недоступную операцию записи или чтения — `BLOCKED_ACCESS`. Логи, записи выборки, JUnit, значения полей юнитов и сведения о рабочих интерфейсах оставить у исполнителя. Вернуть ссылку и SHA отчёта.
