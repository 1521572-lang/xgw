# ThinkCentre · P1 · журнал остановок · диагностика и поиск по периоду

DeepSeek проверяет `6a67188938475a140d3b5c5474ab58eb2184c380` на ThinkCentre с Ubuntu 24.04 LTS amd64. В предыдущем проходе 347 контрактов и фикстуры journald дали ожидаемые результаты. Чтение журнала рабочей службы вернуло общую ошибку, которая возникает при исключении вызова `journalctl`. Пустой результат с кодом 1 и пустым stderr уже обрабатывался отдельно. Цель R2 — измерить точный вызов, проверить диагностику и окно `--since`, завершить первый подтверждённый проход подписанной очереди. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/aef1c8c667333d8c86d03442cca273fcbed44ce0/docs/reports/2026-11-29T225510Z_p1-daemon-shutdown-logs.md) · [Бандл R2](https://github.com/1521572-lang/xgw/blob/2fbd41490ed1b443628dde8e9e0d9ffe7ee5660e/docs/handoff/artifacts/xgw-p1-daemon-shutdown-logs-r2.bundle) · [Настройка очереди](https://github.com/1521572-lang/xgw/blob/docs/thinkcentre-updates/docs/handoff/DEEPSEEK-HARNESS-THINKCENTRE-BOOTSTRAP-2026-11-30.md)

Рабочие службы используются для чтения. Пиши исход каждого этапа отдельно и выполняй все доступные фазы. Запроси терминал, если он недоступен. Если очередь ещё не настроена, выполни установку из связанного задания. Прежний ручной прогон уже опубликован, для следующей проверки используй ID `p1-daemon-shutdown-logs-r2-2026-11-30-6a671889`.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-shutdown-logs-r2.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=6a67188938475a140d3b5c5474ab58eb2184c380
ART=2fbd41490ed1b443628dde8e9e0d9ffe7ee5660e
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-daemon-shutdown-logs-r2.bundle" >"$D/code.bundle"
printf '%s  %s\n' '36ed9ba4107f2b6db2a5ce4bad2847824e43b51f5fec889f9f2cbd968981c6b0' "$D/code.bundle" | sha256sum -c -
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

## Рабочий журнал · повтор и измерение

Все вызовы только на чтение. Длинный запрос читает тот же `_SYSTEMD_UNIT=xgw.service`, что и CLI. Цель — получить длительность, код или тип исключения от точной команды, использованной в первом отчёте. Для длинного прямого запроса установлен предел 40 с. Запуски CLI сохраняют штатный предел 15 с. Если у выделенного пользователя нет доступа к рабочему журналу, используй разрешённую фазу чтения из задания настройки либо отметь `LIVE=BLOCKED` и продолжи. Сырые stdout/stderr рабочей службы остаются приватными.

~~~bash
live=0
env PYTHONPATH="$D/tree/src" timeout -k 5s 110s "$PY" -B -P - <<'PYTHON' || live=$?
import json
import os
import subprocess
import sys
import time

from xgw import logs

ENV = {**os.environ, "LC_ALL": "C"}


def measure(label, argv, limit):
    start = time.monotonic()
    try:
        proc = subprocess.run(argv, capture_output=True, timeout=limit, env=ENV)
    except subprocess.TimeoutExpired:
        print(f"{label} event=timeout seconds={time.monotonic() - start:.3f}", flush=True)
        return None
    except OSError as exc:
        print(f"{label} event={type(exc).__name__} errno={exc.errno}", flush=True)
        return None
    valid_utf8 = True
    try:
        proc.stdout.decode("utf-8")
        proc.stderr.decode("utf-8")
    except UnicodeDecodeError:
        valid_utf8 = False
    print(f"{label} event=exit rc={proc.returncode} seconds={time.monotonic() - start:.3f} "
          f"stdout_lines={len(proc.stdout.splitlines())} stderr_bytes={len(proc.stderr)} "
          f"utf8={valid_utf8}", flush=True)
    return proc


def cli(label, *args):
    proc = measure(label, [sys.executable, "-B", "-P", "-m", "xgw", "logs", "--shutdown",
                           "--json", "-n", "3", *args], 20)
    if proc is None:
        return False
    if proc.returncode:
        err = proc.stderr.decode("utf-8", errors="replace")
        markers = {
            "превысил": "timeout",
            "не найден в PATH": "not_found",
            "errno=": "spawn_error",
            "некорректный UTF-8": "encoding",
            "код journalctl": "journal_error",
        }
        kind = next((code for text, code in markers.items() if text in err), "unknown")
        print(f"{label} error_class={kind}")
        return False
    summary = json.loads(proc.stdout)
    assert set(summary) == {"records", "skipped"}
    assert len(summary["records"]) <= 3 and summary["skipped"] >= 0
    allowed = {"at_utc", "result", "total_s", "phases_s", "failed_phases"}
    assert all(set(entry) == allowed for entry in summary["records"])
    print(f"{label} records={len(summary['records'])} skipped={summary['skipped']}")
    return True


measure("UNIT_CONTROL", ["journalctl", "--no-pager", "-u", "xgw.service", "-n", "1"], 5)
measure("DIRECT_FULL", logs.shutdown_journal_args(3), 40)
measure("DIRECT_WINDOW", logs.shutdown_journal_args(3, since="24 hours ago"), 15)
cli("CLI_FULL")
raise SystemExit(0 if cli("CLI_WINDOW", "--since", "24 hours ago") else 1)
PYTHON
printf 'LIVE_WINDOW_RC=%s\n' "$live"
~~~

Ожидаемый итог `CLI_WINDOW` — JSON с найденными строками или пустым массивом и нулевым кодом. Если полный запрос превышает лимит, `CLI_FULL` должен указать тайм-аут. Совпадение класса ошибки и результата прямого вызова зафиксируй отдельно. Если сбой не воспроизвёлся, укажи это вместе с измеренным временем. Не утверждай, что предыдущий сбой был вызван тайм-аутом, когда точная команда не подтвердила гипотезу.

## Проверка с настоящим journald

Два временных пользовательских юнита пишут синтетические сообщения в journald. Проверка направляет запрос кандидата в первый юнит точным матчем `_SYSTEMD_USER_UNIT`. Штатный журнал проверяется отдельно. Рабочую службу для этих фаз не останавливать. Если нет пользовательского менеджера или журнала, указать отказавшее действие и продолжить с `HOST_FIELDS` и публикацией.

~~~bash
set +e
(
    set -euo pipefail
    unit="xgw-journal-probe-${D##*.}"
    decoy="$unit-decoy"
    cleanup() {
        systemctl --user stop "$unit.service" "$decoy.service" >/dev/null 2>&1 || true
        systemctl --user reset-failed "$unit.service" "$decoy.service" >/dev/null 2>&1 || true
    }
    trap cleanup EXIT
    systemctl --user show --property=Version >"$D/user-manager.txt"
    cat >"$D/emit.py" <<'PYTHON'
import json
import sys
import time


def emit(result, total_s, phases_s, **fields):
    record = dict(result=result, total_s=total_s, phases_s=phases_s, **fields)
    print(f"synthetic: shutdown={json.dumps(record)}", flush=True)
    time.sleep(0.05)


if sys.argv[1] == "decoy":
    emit("complete", 99, {"store": 0}, failed_phases=[])
else:
    print("synthetic: no shutdown record", flush=True)
    emit("complete", 0.31, {"store": 0.01})
    print("synthetic: shutdown={broken marker-do-not-print", flush=True)
    time.sleep(0.05)
    emit("complete", 1.758, {"finish_tick": 0.42}, failed_phases=[])
    emit("error", 1.745, {"retire_desync": 0.1, "diary": 0.05},
         failed_phases=["retire_desync", "diary"], extra="marker-do-not-print")
PYTHON
    for name in "$unit:lab" "$decoy:decoy"; do
        timeout 25s systemd-run --user --quiet --wait --unit "${name%:*}" \
            --property=StandardOutput=journal --property=StandardError=journal \
            "$PY" -I -B "$D/emit.py" "${name#*:}"
    done
    env PYTHONPATH="$D/tree/src" timeout 40s "$PY" -B -P - "$unit.service" "$decoy.service" <<'PYTHON'
import contextlib
import io
import json
import subprocess
import sys
import time

from xgw import cli, logs

unit, decoy = sys.argv[1:]
production_args = logs.shutdown_journal_args
assert production_args(2)[-1] == "_SYSTEMD_UNIT=xgw.service"


def command(lines, name, since=None):
    return [*production_args(lines, since=since)[:-1], f"_SYSTEMD_USER_UNIT={name}"]


for _ in range(20):
    matches = [subprocess.run(command(10, name), text=True, capture_output=True, timeout=10)
               for name in (unit, decoy)]
    if [(proc.returncode, len(proc.stdout.splitlines())) for proc in matches] == [(0, 4), (0, 1)]:
        break
    time.sleep(0.2)
else:
    raise SystemExit("JOURNAL_FIXTURE_UNAVAILABLE: expected 4 matching rows and 1 decoy row")


def query(name, *flags):
    logs.shutdown_journal_args = lambda lines, *, since=None: command(lines, name, since)
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = cli.main(["logs", "--shutdown", *flags])
    assert rc == 0, (name, rc, err.getvalue())
    assert "marker-do-not-print" not in out.getvalue() + err.getvalue()
    return out.getvalue(), err.getvalue()


recent = json.loads(query(unit, "--json", "-n", "2")[0])
assert recent["skipped"] == 0
newest, completed = recent["records"]
assert newest["failed_phases"] == ["retire_desync", "diary"]
assert newest["result"] == "error" and newest["total_s"] == 1.745
assert newest["phases_s"] == {"diary": 0.05, "retire_desync": 0.1}
assert completed["result"] == "complete" and completed["failed_phases"] == []
assert completed["total_s"] == 1.758
assert newest["at_utc"] >= completed["at_utc"]
assert newest["at_utc"].endswith("Z")

all_rows = json.loads(query(unit, "--json", "-n", "10")[0])
assert all_rows["skipped"] == 1 and len(all_rows["records"]) == 3
legacy = all_rows["records"][-1]
assert legacy["result"] == "complete" and legacy["failed_phases"] is None
assert legacy["total_s"] == 0.31
out, err = query(unit, "-n", "10")
assert "Сбои в фазах retire_desync, diary" in out and "1.745 с" in out
assert "Пропущено неподходящих записей: 1" in err
assert json.loads(query(unit + "-absent.service", "--json")[0]) == {"records": [], "skipped": 0}
assert json.loads(query(unit, "--json", "--since", "24 hours ago")[0]) == all_rows
assert json.loads(query(unit, "--json", "--since", "tomorrow")[0]) == {"records": [], "skipped": 0}
assert json.loads(query(decoy, "--json")[0])["records"][0]["total_s"] == 99
print("JOURNAL_FIXTURE=PASS RECENT=2 RECORDS=3 SKIPPED=1 DECOY_EXCLUDED=PASS")
print("LEGACY=PASS HUMAN=PASS JSON=PASS EMPTY=PASS SINCE=PASS")
PYTHON
)
fixture=$?
set -e
printf 'JOURNAL_FIXTURE_RC=%s\n' "$fixture"

if host_fields >"$D/after" && [[ $before == 1 ]] && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

Сверить пользовательские юниты по двум именам из команды и отметить отсутствие активных временных процессов.

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA карточки, кандидата и бандла, версии Ubuntu, Python, systemd и pytest. |
| CONTRACTS | Код, длительность, passed/failed/skipped, первая обезличенная причина при падении. |
| LIVE | Код, длительность, число строк и наличие кодируемого вывода для контрольного, полного и ограниченного запросов. Класс ошибки CLI, число записей или блокер доступа. Сырые данные не публиковать. |
| JOURNAL_FIXTURE | Лимит, порядок, список ошибок, совместимость со старой записью, оба формата, пустая выдача, пропуск повреждённой строки и исключение записи соседнего юнита. Подтвердить, что последние 24 часа содержат записи, а будущий период пуст. |
| HOST_FIELDS | Совпадение состояний штатных служб, отсутствие активных временных процессов. |

## Публикация

DeepSeek публикует Markdown и JSON одним коммитом в `docs/thinkcentre-updates` по схеме задания настройки очереди. Используй `docs/reports/p1-daemon-shutdown-logs-r2-2026-11-30-6a671889.md` и соседний `.json`. Включи статус настройки, проверки подписи, повтора обработки и отправки, а также итоги фаз R2. Если настройка очереди заблокирована, опубликуй все доступные результаты и укажи конкретный блокер. Сохраняй полный локальный журнал отдельно. После публикации прочитай с GitHub оба файла по SHA коммита.
