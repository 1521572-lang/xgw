# ThinkCentre · штатное выключение активного Selective

Задание `P1-NFQUEUE-SELECTIVE-ACTIVE-OFF-THINKCENTRE-2026-12-03`. Частое чтение подтвердило входящие TCP-данные в успешной пробе `hostfakesplit_md5`. Теперь измерьте снятие слушателя NFQUEUE после штатного перехода от свежего `active` к `off`. Если рабочая HTTPS-проба не приведёт к `active`, зафиксируйте блокер и верните исходные настройки. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/8d1593e6268846781171af1b4b6aad0e50cb84e0/docs/reports/2026-12-03T130638Z_p1-nfqueue-selective-fast-egress.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Рабочие фазы требуют согласия владельца на конкретное окно, источник, обе HTTPS-пробы, профиль `hostfakesplit_md5`, чтение таблицы ядра, выполнение одной штатной команды выключения и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-active-off.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-active-off.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-ACTIVE-OFF-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-active-off.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 8317fc470c84ccc228d6e3df3ed63b6bdaf46273bf5450a39ebcb292e7a1bfec "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-active-off-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 1816b7266b048c6b1b51580f881e743207c060bb
test "$(git -C "$D/git" rev-parse "$SHA^")" = 923356d8280aaea1d4f73337a5e09e9147f782c1
git -C "$D/git" diff --exit-code eff172623763099b25565eb1affedb802134ffea "$SHA" \
    -- src packaging third_party vpn_ui config.example.toml
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"

live_base=PASS
for file in zapret2.py watch/zapret2_control.py desync/client.py watch/checks.py net/nft.py; do
    if ! cmp -s -- "$TREE/src/xgw/$file" "/opt/xgw/lib/xgw/$file"; then
        printf 'LIVE_BASE_MISMATCH=%s\n' "$file"
        live_base=UNVERIFIED
    fi
done
printf 'LIVE_BASE=%s\n' "$live_base"
(
    cd "$TREE"
    env PYTHONPATH=src:tests:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 90 "${XGW_TEST_PYTHON:-/usr/bin/python3}" -B -P -m pytest \
        -q -o addopts= -p no:cacheprovider tests/test_selective_off_release.py tests/test_selective_tls_queue.py \
        tests/test_panel.py::test_zapret2_commands_require_session_origin_and_revision
)
~~~

При расхождении рабочей базы, непрошедших контрактах или недоступной сессии выполните доступную часть A и запишите блокер.

## B. Допуск активного профиля и штатное выключение

1. Используйте [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). Сначала сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) процедуру включения и возврата профиля через панель. Выполните одну попытку `hostfakesplit_md5`. До выключения свежая панель должна подтверждать `active`, совпадение политики и профиля, рабочую очередь и успешные HTTPS-пробы. При `fallback` или `pending` без возврата в `active` в пределах окна запишите `RELEASE_B=BLOCKED_ACTIVE`.
2. Задайте локально `XGW_SELECTED_QUEUE` очередью активного профиля. Используйте защищённую копию и функцию чтения `queue_read` из [ТЗ чтения NFQUEUE](https://github.com/1521572-lang/xgw/blob/2db68578096b4f0ffbb0c00f25c6a0dac97f448f/docs/handoff/P1-NFQUEUE-SELECTIVE-QUEUE-READER-THINKCENTRE-2026-12-03.md), подставив дерево и SHA текущего задания. Сначала подтвердите хотя бы одну читаемую строку слушателя. Если точная команда чтения недоступна, укажите `QUEUE_READER=BLOCKED_READ`. Для этого задания корневой сборщик только читает таблицу ядра.
3. Только по разрешению владельца на штатное выключение запустите чтение и выполните один штатный запрос от пользователя сессии панели. Текущий режим, профиль, очередь и ревизия проверяются непосредственно перед запросом. При конфликте, недоступном ответе или наличии сомнения сначала перечитайте состояние через панель. Автоматический повтор не предусмотрен.

~~~bash
queue_read 35 >"$D/queue-off.jsonl" 2>"$D/queue-off.log" &
reader=$!
sleep 2
env PYTHONPATH="$TREE:$TREE/src" timeout -k 3s 25 /usr/bin/python3 -B -P \
    - "$XGW_SELECTED_QUEUE" >"$D/off-receipt.json" <<'PY'
import http.client
import json
import sys

from docs.helpers.selective_off_release import request_off
from xgw.desync.client import Client

try:
    result = request_off(Client(), profile="hostfakesplit_md5", queue=int(sys.argv[1]))
except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException):
    result = {"command": "OUTCOME_UNCONFIRMED"}
print(json.dumps(result, sort_keys=True))
PY
wait "$reader" || echo OFF_COLLECTION=INCOMPLETE
~~~

4. Проверьте свежий `off` и совпадение политики в панели. Затем сопоставьте чтения ядра с отправкой принятой команды. Публикуйте времена относительно отправки команды, длительность ответа панели и состояние после команды. При отсутствующей строке до команды, разрыве выборки, неясном результате панели или завершении сбора до освобождения оставьте `RELEASE_B` неподтверждённым. Отдельно укажите глубину последнего наблюдаемого слушателя, если доступна. `DRAIN`, `COMPARE`, `LATENCY` — `NOT_RUN`.

~~~bash
env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P - "$D" <<'PY'
import json
import sys
from pathlib import Path

from docs.helpers.selective_media_evidence import read_log
from docs.helpers.selective_tls_queue import summarize_release

root = Path(sys.argv[1])
try:
    receipt = json.loads((root / "off-receipt.json").read_text())
    if receipt["command"] != "ACCEPTED":
        result = {"command": receipt["command"], "release": "NOT_OBSERVED"}
    else:
        sent, acknowledged = receipt["submitted_at"], receipt["acknowledged_at"]
        if not 0 <= acknowledged - sent <= 25:
            raise ValueError("invalid_ack")
        rows = read_log(root / "queue-off.jsonl")
        end = min(rows[-1]["queue_end_unix"], sent + 30) if rows else sent
        result = summarize_release(rows, sent - 0.5, end, sent) if end > sent else {
            "release": "NOT_OBSERVED",
        }
        result["command"] = "ACCEPTED"
        result["panel_ack_ms"] = round((acknowledged - sent) * 1000)
except (OSError, ValueError, RecursionError, KeyError, TypeError):
    result = {"command": "OUTCOME_UNCONFIRMED", "release": "NOT_OBSERVED"}
print(json.dumps(result, sort_keys=True))
PY
~~~

Верните исходные режим, профиль, домены и пробы. Проверьте панель, штатный контрольный HTTPS и поля служб. При расхождении укажите его фактическую причину, если она наблюдалась.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-active-off.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `1816b7266b048c6b1b51580f881e743207c060bb`, родителя `923356d8280aaea1d4f73337a5e09e9147f782c1`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `LIVE_CONTROL`, `QUEUE_READER`, `OFF_COMMAND`, `RELEASE_B`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте подтверждение свежего `off`, покрытие и причины пропусков. Публикуйте обезличенные метрики. Журналы, адреса, номера процессов, ключи политик, параметры источника и сессия остаются на ThinkCentre.
