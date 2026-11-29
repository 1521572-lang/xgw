# ThinkCentre · P1 · журнал остановок демона

Проверить `cc87e667506180ee4501c5a8e8f9775f248969b4` на ThinkCentre с Ubuntu 24.04 LTS amd64. Один проход охватывает регрессии, чтение штатного журнала и два временных пользовательских юнита для проверки отбора, обоих форматов, старых строк и защиты от вывода произвольных полей. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/23c3c2d93248782cfa8757a498915475b81265c6/docs/handoff/artifacts/xgw-p1-daemon-shutdown-logs.bundle) · [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/adfc78935ac4edd11f303d3687ba3fea33ba34a3/docs/reports/2026-11-29T222136Z_p1-daemon-shutdown-failures.md)

Flash выполняет команды самостоятельно и запрашивает доступ к терминалу при необходимости. Рабочие службы используются только для чтения журнала и контрольных полей. Все фазы ведутся в одном приватном каталоге. При любом исходе Flash публикует один обезличенный отчёт.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-shutdown-logs.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=cc87e667506180ee4501c5a8e8f9775f248969b4
ART=23c3c2d93248782cfa8757a498915475b81265c6
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-daemon-shutdown-logs.bundle" >"$D/code.bundle"
printf '%s  %s\n' '3e24c82d01574bd04eb175d3bd37075bdbb7ee6d83234b730a1e36eeb19157de' "$D/code.bundle" | sha256sum -c -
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

## Чтение рабочего журнала

Запустить из извлечённого дерева кандидата. Прочитать до трёх записей штатного `xgw.service`, вернуть только число записей и счётчик пропуска. При отказе запроса проверить приватный stderr. Если причина в правах, повторить точную команду через `sudo -n`. При запросе пароля Flash запрашивает его в окне. Пустая выдача при доступном журнале допустима.

~~~bash
(
    set -euo pipefail
    query=(env PYTHONPATH="$D/tree/src" "$PY" -B -P -m xgw logs --shutdown --json -n 3)
    live=0
    timeout 20s "${query[@]}" >"$D/live.json" 2>"$D/live.err" || live=$?
    printf 'LIVE_RC=%s\n' "$live"
    if [[ $live == 0 ]]; then
        "$PY" -I -B - "$D/live.json" <<'PYTHON'
import json
from pathlib import Path
import sys

row = json.loads(Path(sys.argv[1]).read_text())
assert set(row) == {"records", "skipped"}
assert type(row["skipped"]) is int and row["skipped"] >= 0
assert len(row["records"]) <= 3
for entry in row["records"]:
    assert set(entry) == {"at_utc", "result", "total_s", "phases_s", "failed_phases"}
print(f"LIVE_RECORDS={len(row['records'])} LIVE_SKIPPED={row['skipped']}")
PYTHON
    fi
)
~~~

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


def command(lines, name):
    return [*production_args(lines)[:-1], f"_SYSTEMD_USER_UNIT={name}"]


for _ in range(20):
    matches = [subprocess.run(command(10, name), text=True, capture_output=True, timeout=10)
               for name in (unit, decoy)]
    if [(proc.returncode, len(proc.stdout.splitlines())) for proc in matches] == [(0, 4), (0, 1)]:
        break
    time.sleep(0.2)
else:
    raise SystemExit("JOURNAL_FIXTURE_UNAVAILABLE: expected 4 matching rows and 1 decoy row")


def query(name, *flags):
    logs.shutdown_journal_args = lambda lines: command(lines, name)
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
assert json.loads(query(decoy, "--json")[0])["records"][0]["total_s"] == 99
print("JOURNAL_FIXTURE=PASS RECENT=2 RECORDS=3 SKIPPED=1 DECOY_EXCLUDED=PASS")
print("LEGACY=PASS HUMAN=PASS JSON=PASS EMPTY=PASS")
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
| LIVE | Код выхода штатного запроса, число записей и пропусков либо причина отсутствия доступа. Сырые записи не публиковать. |
| JOURNAL_FIXTURE | Лимит, порядок, список ошибок, совместимость со старой записью, оба формата, пустая выдача, пропуск повреждённой строки и исключение записи соседнего юнита. |
| HOST_FIELDS | Совпадение состояний штатных служб, отсутствие активных временных процессов. |

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python, pytest и GitHub CLI, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-daemon-shutdown-logs.md
    export GIT_INDEX_FILE="$pub/index"
    local_ref=refs/xgw-report/$(basename "$pub")
    cleanup() {
        git -C "$repo" update-ref -d "$local_ref"
        rm -f -- "$GIT_INDEX_FILE"
        rmdir -- "$pub"
    }
    trap cleanup EXIT
    blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
    for i in 1 2 3; do
        git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"
        tip=$(git -C "$repo" rev-parse "$local_ref")
        if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
            [[ $prev == "$blob" ]] || exit 1
            printf 'PUBLISHED %s %s\n' "$tip" "$file"
            exit 0
        fi
        git -C "$repo" read-tree "$tip"
        git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
        tree=$(git -C "$repo" write-tree)
        commit=$(git -C "$repo" -c user.name='XGW acceptance' \
            -c user.email='1521572-lang@users.noreply.github.com' \
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 daemon shutdown journal validation')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
