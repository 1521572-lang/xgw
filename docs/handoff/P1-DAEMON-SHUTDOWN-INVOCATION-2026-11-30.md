# ThinkCentre · P1 · журнал остановки конкретного запуска XGW

Проверить `d5044e8610d76177d7f46baa876881e5620feaf6` на ThinkCentre с Ubuntu 24.04 LTS amd64. В R2 полное чтение прошло за 14,909 с при лимите 15 с, окно за сутки — за 2,776 с. Новый фильтр покажет, можно ли быстро выбрать запись одного запуска `xgw.service` и отделить его от следующего. Приёмка включает контракты, чтение рабочего журнала и два запуска временной службы с одним именем. [Отчёт R2](https://github.com/1521572-lang/xgw/blob/9d4f369bc426c4a94745edc6090c177e23997426/docs/reports/p1-daemon-shutdown-logs-r2-2026-11-30-6a671889.md) · [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/686fe87a00886b20a3688cbac82ffa4c324d4535/docs/handoff/artifacts/xgw-p1-daemon-shutdown-invocation.bundle) · [Поля journald](https://www.freedesktop.org/software/systemd/man/255/systemd.journal-fields.html)

DeepSeek самостоятельно запускает все доступные фазы и запрашивает доступ к терминалу при необходимости. Рабочие юниты используются только для чтения свойств и журнала. Приёмка остановки рабочего шлюза проводится в отдельном согласованном окне.

## Допуск задания в очередь

Для первого прогона этого сценария зарегистрируй фиксированную рецептуру `daemon-shutdown-invocation-v1` в существующем исполнителе очереди. Допусти подписанное задание `p1-daemon-shutdown-invocation-2026-11-30-d5044e86` после сверки кандидата, карточки и бандла. Фиксированные фазы указаны ниже. Помощник временных юнитов уже включён в проверенное дерево. Отметка о прежнем ID R2 сохраняется. При блокере очереди зафиксируй причину и выполни доступные фазы исходной технической проверки. Сохрани штатную изоляцию доступа к рабочему журналу и отдельного публикатора.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-shutdown-invocation.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=d5044e8610d76177d7f46baa876881e5620feaf6
ART=686fe87a00886b20a3688cbac82ffa4c324d4535
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-daemon-shutdown-invocation.bundle" >"$D/code.bundle"
printf '%s  %s\n' 'bd6cc127e7099928eff6c5375ca9e185d8df8ec5f7fd4ea583b07cdcf5a27597' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir -p "$D"/{tree,home}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
cd "$D/tree"

host_fields() {
    local unit info
    for unit in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$unit" "$info"
    done
}
before=0
host_fields >"$D/before" && before=1

contracts=0
env HOME="$D/home" XGW_ROOT="$D/test-root" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 18m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
    tests/test_daemon.py tests/test_daemon_main.py tests/test_ops.py tests/test_cli_commands.py tests/test_watchdog_progress_gate.py tests/test_freepool_stats.py \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 14 "$D/contracts.log"
set +e
~~~

## Штатное чтение

Получить действующий `InvocationID` через D-Bus systemd и дважды прочитать журнал относительно него. Первый запрос целиком относится к одному запуску. Второй использует также последние сутки. Сохранить коды, длительность и число записей. Нулевой код с пустым списком допустим. При отсутствии доступа выполнить фазу через предусмотренного локального читателя, который возвращает только агрегаты, либо отметить `LIVE=BLOCKED`.

~~~bash
live=0
env PYTHONPATH="$D/tree/src" timeout -k 5s 55s "$PY" -B -P - <<'PYTHON' || live=$?
import json
import re
import subprocess
import sys
import time

state = subprocess.run(
    ["systemctl", "show", "xgw.service", "--property=InvocationID", "--value"],
    capture_output=True, text=True, timeout=5, check=False,
)
invocation = state.stdout.strip()
if state.returncode or not re.fullmatch("[0-9a-f]{32}", invocation) or invocation == "0" * 32:
    print("LIVE=BLOCKED_INVOCATION_ID")
    raise SystemExit(2)

ok = True
for label, scope in (("LIVE_INVOCATION", []), ("LIVE_INVOCATION_24H", ["--since", "24 hours ago"])):
    start = time.monotonic()
    proc = subprocess.run(
        [sys.executable, "-B", "-P", "-m", "xgw", "logs", "--shutdown", "--json", "-n", "3",
         "--invocation-id", invocation, *scope],
        capture_output=True, timeout=20, check=False,
    )
    spent = time.monotonic() - start
    if proc.returncode:
        print(f"{label} rc={proc.returncode} seconds={spent:.3f}")
        ok = False
        continue
    out = json.loads(proc.stdout)
    assert set(out) == {"records", "skipped"}
    assert len(out["records"]) <= 3 and out["skipped"] >= 0
    print(f"{label} rc=0 seconds={spent:.3f} records={len(out['records'])} skipped={out['skipped']}")
raise SystemExit(0 if ok else 1)
PYTHON
printf 'LIVE_RC=%s\n' "$live"
~~~

## Два запуска под одним юнитом

Исполнитель дважды запускает один временный пользовательский юнит. В каждой активации он записывает синтетический замер и сохраняет собственный `INVOCATION_ID` в приватный файл. В адаптере для стенда заменяется только фильтр штатного юнита на доверенное поле `_SYSTEMD_USER_UNIT`. Сохранение `_SYSTEMD_INVOCATION_ID` и пересечение с периодом проверяются через CLI кандидата и настоящий journald. Запись рабочего шлюза для этого не нужна. Если пользовательский журнал недоступен, используй ту же разрешённую схему чтения, что в R2, или отметь `INVOCATION_FIXTURE=BLOCKED`.

~~~bash
fixture=0
env PYTHONPATH="$D/tree/src" timeout -k 5s 90s "$PY" -B -P \
    docs/helpers/shutdown_invocation_acceptance.py >"$D/invocation-fixture.log" 2>&1 || fixture=$?
printf 'INVOCATION_FIXTURE_RC=%s\n' "$fixture"
tail -n 10 "$D/invocation-fixture.log"

if host_fields >"$D/after" && [[ $before == 1 ]] && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Критерий отчёта |
|---|---|
| PREP | SHA карточки, кандидата и бандла, версии Ubuntu, systemd, Python и pytest. |
| CONTRACTS | Код, passed/failed/skipped и время. Контракт пустой выдачи, диагностики и валидации ID включён. |
| LIVE_INVOCATION | Код, длительность, записи и пропуски у двух штатных запросов. При наличии точных данных сравнить с R2. |
| INVOCATION_FIXTURE | Подтвердить две разные активации с общим именем юнита, их раздельное чтение, неизвестный ID и пересечение с периодом. |
| HOST_FIELDS | Состояния служб и PID до и после совпали. Временный юнит выгружен. |
| QUEUE | Передача результата через штатный публикатор и отсутствие повторной обработки ID. |

## Публикация

При любом исходе опубликуй один обезличенный отчёт в двух файлах `docs/reports/p1-daemon-shutdown-invocation-2026-11-30-d5044e86.md` и `docs/reports/p1-daemon-shutdown-invocation-2026-11-30-d5044e86.json` в ветке `docs/thinkcentre-updates` по действующей схеме очереди. Если публикатор не может отправить файлы, сохрани их и повтори отправку с тем же ID. Сырые записи журнала и идентификаторы запусков рабочего юнита оставь в приватной рабочей области. После публикации проверь наличие пары файлов по SHA коммита GitHub.
