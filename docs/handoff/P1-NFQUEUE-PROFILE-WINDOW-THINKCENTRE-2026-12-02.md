# ThinkCentre · P2-OBS-14 · сопоставление активных профилей NFQUEUE

В согласованном окне собрать два отдельных журнала по 60 секунд с интервалом 15 секунд. Использовать текущую авторизованную сессию панели и два утверждённых профиля одного режима. Владелец шлюза определяет профиль и момент начала каждого измерения, а также сопоставимую нагрузку. Монитор выполняет только чтение `GET /api/state`. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/7a32203e5db7bceac995843ef16adc1222633df9/docs/reports/2026-12-02T183936Z_p1-nfqueue-profile-delivery.md)

Кандидат `f761785cdce0cdc9d3fbfa7efc36d9b4c66546d8`, родитель `3c25543f30c3402528d5ae0178cefce59f015411`. Повторно используется [закреплённый бандл](https://github.com/1521572-lang/xgw/blob/7a32203e5db7bceac995843ef16adc1222633df9/docs/handoff/artifacts/xgw-p1-nfqueue-profile-delivery.bundle) с SHA-256 `ac0188cad95533d9b31f9a2523ee3ff6694ef22c162dec1e21a3c7a86ab68054`. Для автоматической очереди требуется регистрация рецептуры и явный допуск окна. ТЗ рассчитано на ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS.

## Закрепление и контракты

Выполнить из полного клона. При ошибке закрепления опубликовать результат `PIN=FAIL` и оставить остальные фазы `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-PROFILE-WINDOW-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-profile-delivery.bundle
git -C "$REPO" show "d4f72c68169ed9744390cbb59e3bd2c70effe1d2:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' ac0188cad95533d9b31f9a2523ee3ff6694ef22c162dec1e21a3c7a86ab68054 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-profile-delivery-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = f761785cdce0cdc9d3fbfa7efc36d9b4c66546d8
test "$PARENT" = 3c25543f30c3402528d5ae0178cefce59f015411
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

Указать абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. Выполнить контракты и сохранить контрольный снимок служб перед наблюдением.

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
~~~

## Сравнение

Без согласованного окна отметить `COMPARE=BLOCKED_WINDOW` и перейти к финальному контрольному снимку. Если версия работающего API не передаёт поля глубины, профиля и счётчиков, указать `NOT_OBSERVED`. Рабочую версию и выбор профиля определяет владелец в согласованном окне. При отказе первого сбора продолжить доступные чтения и указать код каждого сбора и причину. Использовать отдельные журналы для A и B.

~~~bash
observe() {
    local label=$1
    local rc=0
    timeout -k 3s 80s env PYTHONPATH="$TREE/src" "$PY" -B -P -m xgw.desync.client monitor \
        --seconds 60 --interval 15 --output "$D/$label.jsonl" >"$D/$label.log" 2>&1 || rc=$?
    printf 'OBSERVE_%s_RC=%s\n' "$label" "$rc"
}
# Выполнять отдельно, когда владелец подтверждает текущий профиль и начало выборки.
observe A
# После подтверждения второго профиля и сопоставимой нагрузки.
observe B
~~~

При наличии обоих журналов выполнить сравнение. Код ниже печатает только агрегаты.

~~~bash
PYTHONPATH="$TREE/src" "$PY" -B -P - "$D/A.jsonl" "$D/B.jsonl" <<'PYTHON'
import json
import sys
from pathlib import Path

from xgw.desync.client import analyze
from xgw.desync.monitor_policy import policy_label
from xgw.desync.monitor_queue import queue_strategy
from xgw.desync.worker import monitor_queue_sample


def window(path):
    report = analyze(path)
    queue = report["queue_losses"]
    with path.open(encoding="utf-8") as source:
        rows = [json.loads(line) for line in source]
    result = {"samples": report["samples"], "api_errors": report["api_errors"]}
    if report["api_errors"]:
        state = "BLOCKED_ACCESS" if report["samples"] == report["api_errors"] else "PARTIAL"
        return dict(result, status=state)
    if len(rows) < 2:
        return dict(result, status="NOT_OBSERVED")

    keys = set()
    for row in rows:
        mode, profile = policy_label(row), queue_strategy(row)
        sample = monitor_queue_sample(row.get("queue_loss_sample"), row["at"])
        if not (mode and profile and sample):
            state = "PARTIAL" if queue["samples_with_counters"] else "NOT_OBSERVED"
            return dict(result, status=state)
        keys.add((mode, profile, row["config_key"], sample["epoch"], sample["series"]))
    if len(keys) != 1 or report["large_or_backward_gaps"]:
        return dict(result, status="PARTIAL")

    mode, profile, *_ = keys.pop()
    delivery = queue.get("netlink_delivery_by_strategy", {}).get(mode, {}).get(profile, {})
    if delivery.get("assigned_ids", 0) <= 0:
        return dict(result, status="NOT_OBSERVED")

    depth = queue["by_strategy"][mode][profile]
    total_seconds = depth["seconds"]
    delivery_seconds = delivery["seconds"]
    if delivery["intervals"] != depth["intervals"] or delivery_seconds != total_seconds:
        return dict(result, status="PARTIAL")
    return dict(result, status="PASS", mode=mode, profile=profile, depth=depth, delivery=delivery)


first, second = (window(Path(path)) for path in sys.argv[1:])
statuses = {first["status"], second["status"]}
if statuses == {"PASS"}:
    comparable = first["mode"] == second["mode"] and first["profile"] != second["profile"]
    status = "PASS" if comparable else "PARTIAL"
elif statuses == {"BLOCKED_ACCESS"}:
    status = "BLOCKED_ACCESS"
elif statuses == {"NOT_OBSERVED"}:
    status = "NOT_OBSERVED"
else:
    status = "PARTIAL"
print(json.dumps({"status": status, "A": first, "B": second}, ensure_ascii=False))
PYTHON
~~~

`COMPARE=PASS` означает, что есть два непрерывных окна разных подтверждённых профилей одного режима с положительным объёмом NFQUEUE. Указать для каждого окна длительность измеренных интервалов, выделенные ID, отказы и долю отказов netlink, сбросы при переполнении, максимум глубины и наблюдаемые опустошения. Сопоставить результаты с объёмом трафика. Если владелец отдельно записал p50 и p95 сопоставимых запросов, указать метод и эти агрегаты. Если задержка не измерялась, указать `LATENCY=NOT_RUN`. Интервал между замерами глубины отражает частоту наблюдения опустошений. Для фактического времени восстановления нужна отдельная измеренная доставка.

## Контроль служб и отчёт

~~~bash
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

Владелец может штатно переключить профили в этом окне, поэтому при `HOST_FIELDS=DIFFER` указать только изменённые имена полей и согласованное действие, которое их объясняет. Необъяснённое расхождение отметить отдельно. При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-nfqueue-profile-window.md` в ветке `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-PROFILE-WINDOW-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла. Привести исход каждого этапа, числа пройденных и пропущенных тестов и агрегаты сравнения. Логи, записи выборки, значения полей юнитов и сведения о рабочих интерфейсах оставить у исполнителя.
