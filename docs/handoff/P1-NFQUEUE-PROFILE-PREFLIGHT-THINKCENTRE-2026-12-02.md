# ThinkCentre · P2-OBS-14 · готовность API к замерам NFQUEUE

Выполнить один авторизованный запрос чтения `GET /api/state` на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи с существующей сессией панели. Проверить, передаёт ли рабочая версия API поля, нужные для сравнения двух профилей. Используется тот же кандидат и [закреплённый бандл](https://github.com/1521572-lang/xgw/blob/dc446fff412f85717ced3c42dae1f24cdec1f407/docs/handoff/artifacts/xgw-p1-nfqueue-profile-delivery.bundle). Для автоматической очереди нужна регистрация этой рецептуры. [Результат предыдущего прогона](https://github.com/1521572-lang/xgw/blob/dc446fff412f85717ced3c42dae1f24cdec1f407/docs/reports/2026-12-02T191410Z_p1-nfqueue-profile-window.md)

## Закрепление

Выполнить из полного клона XGW. При отказе `PIN` отметить `API_PREFLIGHT=NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-PROFILE-PREFLIGHT-THINKCENTRE-2026-12-02.md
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

## Проверка API

Подставить абсолютный путь к Python 3.12 в `XGW_TEST_PYTHON`, если он отличается от `/usr/bin/python3`. Сохранить результат в приватном каталоге.

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
PYTHONPATH="$TREE/src" timeout -k 3s 15s "$PY" -B -P - >"$D/preflight.json" <<'PYTHON'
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
~~~

| Маркер | Что подтверждено |
| --- | --- |
| `SCHEMA_PRESENT_OFF` | При выключенном Engine рабочий API отдаёт ожидаемые поля с пустыми значениями. Для проверки заполненных полей нужен активный профиль. |
| `ACTIVE_FIELDS_PRESENT` | В свежем ответе подтверждены профиль, текущая глубина и счётчик ID. Этой выборки достаточно для проверки полей. Для метрик требуются отдельные интервалы. |
| `ACTIVE_FIELDS_NOT_OBSERVED` | Поля присутствуют, но активной подтверждённой выборки с полным набором показаний нет. |
| `FIELDS_MISSING` / `FIELDS_INVALID` | В ответе отсутствует ожидаемая структура или получены несогласованные значения. |
| `BLOCKED_ACCESS` / `API_UNAVAILABLE` | Нет доступной авторизованной сессии, либо сам API недоступен. При таймауте команды указать `API_UNAVAILABLE`. |

Сравнение A/B остаётся по [исходному ТЗ](https://github.com/1521572-lang/xgw/blob/dc446fff412f85717ced3c42dae1f24cdec1f407/docs/handoff/P1-NFQUEUE-PROFILE-WINDOW-THINKCENTRE-2026-12-02.md) после явного согласования окна, режима, двух профилей и сопоставимой нагрузки. При отсутствии окна указать `COMPARE=BLOCKED_WINDOW` и `LATENCY=NOT_RUN`. Текущая проверка только читает API. Выключенное состояние остаётся штатным результатом.

## Отчёт

При любом исходе опубликовать Markdown `docs/reports/<UTC>_p1-nfqueue-profile-preflight.md` в `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-PROFILE-PREFLIGHT-THINKCENTRE-2026-12-02`, SHA задания, кандидата `f761785cdce0cdc9d3fbfa7efc36d9b4c66546d8` и SHA-256 бандла `ac0188cad95533d9b31f9a2523ee3ff6694ef22c162dec1e21a3c7a86ab68054`. Для этого задания публикуются результат `PIN`, маркер `API_PREFLIGHT` и состояния сравнения и задержки. Записи API, данные сессии, IP и пути каталога остаются у исполнителя.
