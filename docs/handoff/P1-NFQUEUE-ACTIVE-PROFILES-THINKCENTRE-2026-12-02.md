# ThinkCentre · P2-OBS-14 · активный API и сравнение профилей NFQUEUE

После согласованного обновления XGW установлен кандидат `29b3a5f223474be995aad90dc5e554e20623b728`. Рабочий API прошёл проверку схемы при выключенной очереди. Теперь проверить активные поля и сравнить два профиля на той же поставке. [Отчёт рабочего окна](https://github.com/1521572-lang/xgw/blob/4cee837678d7c49df21ceed5df2bffe6748ea732/docs/reports/2026-12-02T204900Z_p1-nfqueue-live-window.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Использовать [закреплённый бандл](https://github.com/1521572-lang/xgw/blob/418ab89ef3138ebaeda900874c08030e0ca72853/docs/handoff/artifacts/xgw-p1-nfqueue-window-readiness.bundle) с SHA-256 `c8b3b8a0f717d220e37ecef19fd1c224242e10aad451ddad6e321af9e35174de`. Автоматический запуск зависит от регистрации рецептуры. Для работы с активными профилями нужно отдельное согласие владельца на окно, два профиля одного режима, сопоставимую нагрузку и восстановление исходного профиля. Выбор профиля и начало каждого замера подтверждает владелец. Сборщик читает `GET /api/state`.

## Закрепление и подготовка

В полном клоне проверить привязку. При ошибке записать `PIN=FAIL`, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-ACTIVE-PROFILES-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-window-readiness.bundle
git -C "$REPO" show "418ab89ef3138ebaeda900874c08030e0ca72853:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' c8b3b8a0f717d220e37ecef19fd1c224242e10aad451ddad6e321af9e35174de "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-window-readiness-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 29b3a5f223474be995aad90dc5e554e20623b728
test "$PARENT" = 86db5be091af462393e9b3496347e7fc0cdebc02
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

В той же оболочке задать `XGW_TEST_PYTHON`, если Python 3.12 с pytest 8 или новее присутствует в отдельном окружении. Сверить контракты и сохранить снимок полей служб.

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
if "$PY" -B -P -c 'import pytest; assert int(pytest.__version__.split(".")[0]) >= 8'; then
    phase CONTRACTS "${pytest_run[@]}" --junitxml="$D/contracts.xml" \
        tests/test_desync_worker.py tests/test_zapret2_panel.py tests/test_desync_monitor_queue.py \
        tests/test_desync_event_socket.py tests/test_cdn_queue_observation.py
else
    echo CONTRACTS=BLOCKED_DEPENDENCY
fi
~~~

Сверить четыре файла, отвечающие за наблюдение, и сделать авторизованное чтение рабочего API. Для измерений нужны `LIVE_FILES=PASS` и схема полей. Закрытое чтение, расхождение файлов и недоступность панели записать отдельно. `SCHEMA_PRESENT_OFF` — штатный результат при выключенной очереди.

~~~bash
cat >"$D/api.py" <<'PYTHON'
import http.client
import json
import time

from xgw.desync.client import Client, _HTTPFailure
from xgw.desync.monitor_queue import queue_strategy
from xgw.desync.worker import monitor_queue_sample


def preflight(state, now):
    card = state.get("zapret2") if isinstance(state, dict) else None
    if not isinstance(card, dict):
        return "FIELDS_MISSING"
    counters = card.get("counters")
    evidence = card.get("evidence")
    if (not isinstance(counters, dict) or "queue_pending_packets" not in counters
            or not isinstance(evidence, dict) or "queue_loss_sample" not in evidence
            or "strategy" not in card):
        return "FIELDS_MISSING"
    if (card.get("state") == "off" and card.get("fresh") is True
            and card.get("policy_matched") is True):
        if any(value is not None for value in (counters["queue_pending_packets"],
                                              evidence["queue_loss_sample"], card["strategy"])):
            return "FIELDS_INVALID"
        return "SCHEMA_PRESENT_OFF"
    if not queue_strategy(card):
        return "ACTIVE_FIELDS_NOT_OBSERVED"
    sample = monitor_queue_sample(evidence["queue_loss_sample"], now)
    if not sample or not all(key in sample for key in ("pending_packets", "packet_ids")):
        return "ACTIVE_FIELDS_NOT_OBSERVED"
    depth = counters["queue_pending_packets"]
    return ("ACTIVE_FIELDS_PRESENT" if type(depth) is int and depth == sample["pending_packets"]
            else "FIELDS_INVALID")


def main():
    try:
        session = Client()
    except (OSError, ValueError):
        return "BLOCKED_ACCESS"
    try:
        state = session.request("/api/state")
    except _HTTPFailure as exc:
        return "BLOCKED_ACCESS" if exc.status in (401, 403) else "API_UNAVAILABLE"
    except (OSError, http.client.HTTPException):
        return "API_UNAVAILABLE"
    except (ValueError, RecursionError):
        return "FIELDS_INVALID"
    return preflight(state, time.time())


if __name__ == "__main__":
    print(json.dumps({"api_preflight": main()}))
PYTHON
api_check() {
    timeout -k 3s 15s env PYTHONPATH="$TREE/src" "$PY" -B -P "$D/api.py"
}
live_files=PASS
for file in desync/client.py desync/monitor_queue.py desync/worker.py watch/zapret2_control.py; do
    if ! cmp -s -- "$TREE/src/xgw/$file" "/opt/xgw/lib/xgw/$file"; then
        live_files=UNVERIFIED
    fi
done
printf 'LIVE_FILES=%s\n' "$live_files"
api_check
~~~

## Активные выборки

При отсутствии согласования записать `COMPARE=BLOCKED_WINDOW`, `LATENCY=NOT_RUN`. После согласованного выбора A вызвать `api_check`, записать агрегат `API_A`, выполнить `observe A` только при `ACTIVE_FIELDS_PRESENT`. Повторить для B и `API_B`. Если один профиль недоступен, проверить второй по согласованию. Зафиксировать факт сопоставимой нагрузки. После выборок владелец возвращает исходный профиль и подтверждает его состоянием панели.

~~~bash
observe() {
    local label=$1
    local rc=0
    timeout -k 3s 80s env PYTHONPATH="$TREE/src" "$PY" -B -P -m xgw.desync.client monitor \
        --seconds 60 --interval 15 --output "$D/$label.jsonl" >"$D/$label.log" 2>&1 || rc=$?
    printf 'OBSERVE_%s_RC=%s\n' "$label" "$rc"
}
# После подтверждения A и активных полей выполнить observe A.
# После подтверждения B и активных полей выполнить observe B.
~~~

Сопоставить результаты с кодами обоих сборов, фактами согласованной нагрузки и возврата исходного профиля.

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
    if not path.is_file():
        return {"status": "NOT_RUN"}
    try:
        report = analyze(path)
    except (OSError, ValueError):
        return {"status": "INVALID_LOG"}
    queue = report["queue_losses"]
    with path.open(encoding="utf-8") as source:
        rows = [json.loads(line) for line in source]
    result = {"samples": report["samples"], "api_errors": report["api_errors"]}
    if report["api_errors"]:
        state = "API_UNAVAILABLE" if report["samples"] == report["api_errors"] else "PARTIAL"
        return dict(result, status=state)
    if not rows:
        return dict(result, status="NOT_OBSERVED")

    keys = set()
    for row in rows:
        mode, profile = policy_label(row), queue_strategy(row)
        sample = monitor_queue_sample(row.get("queue_loss_sample"), row["at"])
        if not (mode and profile and sample and "pending_packets" in sample
                and "packet_ids" in sample):
            state = "PARTIAL" if queue["samples_with_counters"] else "NOT_OBSERVED"
            return dict(result, status=state)
        keys.add((mode, profile, row["config_key"], sample["epoch"], sample["series"]))
    if len(rows) < 4 or len(keys) != 1 or report["large_or_backward_gaps"]:
        return dict(result, status="PARTIAL")

    mode, profile, *_ = keys.pop()
    delivery = queue.get("netlink_delivery_by_strategy", {}).get(mode, {}).get(profile, {})
    if delivery.get("assigned_ids", 0) <= 0:
        return dict(result, status="NOT_OBSERVED")

    depth = queue["by_strategy"][mode][profile]
    total_seconds = depth["seconds"]
    delivery_seconds = delivery["seconds"]
    if (delivery["intervals"] != len(rows) - 1 or delivery["intervals"] != depth["intervals"]
            or delivery_seconds != total_seconds):
        return dict(result, status="PARTIAL")
    return dict(result, status="PASS", mode=mode, profile=profile, depth=depth, delivery=delivery)


first, second = (window(Path(path)) for path in sys.argv[1:])
statuses = {first["status"], second["status"]}
if statuses == {"PASS"}:
    comparable = first["mode"] == second["mode"] and first["profile"] != second["profile"]
    status = "PASS" if comparable else "PARTIAL"
elif statuses == {"API_UNAVAILABLE"}:
    status = "API_UNAVAILABLE"
elif statuses in ({"NOT_OBSERVED"}, {"NOT_RUN"}):
    status = first["status"]
else:
    status = "PARTIAL"
print(json.dumps({"status": status, "A": first, "B": second}, ensure_ascii=False))
PYTHON
~~~

`COMPARE=PASS` требует двух успешных 60-секундных прогонов с интервалом 15 секунд, не менее четырёх валидных замеров для каждого профиля, непрерывных счётчиков одного поколения, положительного числа выделенных ID, разных профилей одного режима и подтверждённой сопоставимости нагрузки. Вывести для каждого окна длительность измеренных интервалов, выделенные ID, отказы и долю отказов netlink, сбросы при переполнении, максимум глубины и наблюдаемые опустошения. При пропуске счётчиков, смене поколения или неполной выборке записать фактический результат по фазам. Если отдельно измерены p50/p95 сопоставимых запросов, указать метод и значения. Иначе `LATENCY=NOT_RUN`. Интервал между замерами глубины служит границей наблюдаемого опустошения. Фактическое время доставки измеряется отдельно.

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

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-active-profiles.md` в `docs/thinkcentre-updates`. Записать ID `P1-NFQUEUE-ACTIVE-PROFILES-THINKCENTRE-2026-12-02`, SHA задания, кандидата `29b3a5f223474be995aad90dc5e554e20623b728`, родителя и SHA-256 бандла. Указать исходы `PIN`, `CONTRACTS`, `LIVE_FILES`, чтения API до окна и отдельно в A и B, каждого сбора, `COMPARE`, `LATENCY`, `HOST_FIELDS`, `PROFILE_RESTORE`. Для `HOST_FIELDS=DIFFER` привести имена изменённых полей и согласованное действие. Публиковать только агрегаты и обезличенные причины. Сессию, записи API, частные идентификаторы и вывод служб оставить у исполнителя.
