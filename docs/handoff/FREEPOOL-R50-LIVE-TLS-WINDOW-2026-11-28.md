# ThinkCentre · TLS после рабочего обновления FreePool

Ubuntu 24.04 LTS amd64. Рабочий демон обновлён до `08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4`. Кандидат диагностики `87e93312f584bd43959cfd71c49f7638ee8c3c4c` добавляет `xgw pool candidates --checked-since UNIX --tls-timing`. Требуется подтвердить наличие новых замеров времени и TCP-счётчиков в результатах штатного демона после запуска обновлённого кода. Отдельный временный Xray в этом проходе не нужен. [Отчёт рабочего обновления](https://github.com/1521572-lang/xgw/blob/d4d515ddddd9026fb3d59729a8da3fd5c3297c2e/docs/reports/2026-11-28T184916Z_install-code-live-window.md)

Flash сама запускает команды и публикует один обезличенный отчёт при любом исходе. При отсутствии терминала или sudo запросить доступ и выполнить доступные этапы. Рабочий демон, настройки и расписание остаются в прежнем режиме. Кандидат читает закрытую копию реального кеша и не инициирует сетевые пробы. Состояние штатных служб и настройки сверяются чтением.

## Команды

Запустить из полного клона XGW обычным пользователем. Если pytest установлен в отдельном окружении, задать абсолютный путь `XGW_TEST_PYTHON`. `PRIVATE_ARTIFACTS` указывает на закрытые журналы. Копия конфигурации и кеша удаляется после блока.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=87e93312f584bd43959cfd71c49f7638ee8c3c4c
HANDOFF=3cf67f3339edfff71990ecf58aebfbc2556da881
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-r50-live-tls-window.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '454bf6d30d27b4f30d6abb6004039401cd1370f8defb9d9278701f23788f4627' "$D/code.bundle" | sha256sum --check --status -
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]

mkdir "$D/tree" "$D/tmp" "$D/snapshot"
trap 'rm -r -- "$D/snapshot"' EXIT
git -C "$REPO" archive "$CODE" src tests packaging docs/helpers pyproject.toml config.example.toml |
    tar -x -C "$D/tree"
cd "$D/tree"
export PYTHONPATH="$PWD:$PWD/src:$PWD/tests" TMPDIR="$D/tmp" XGW_ROOT="$D/test-root"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS=
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_TEST_FREEPOOL_XRAY PYTHONOPTIMIZE

run() {
    local label=$1 rc=0
    shift
    "$@" >"$D/$label.log" 2>&1 || rc=$?
    printf '%s=%s\n' "$label" "$rc" | tee -a "$D/status"
}

fields() {
    local unit data
    for unit in xgw.service xgw-xray.service xgw-singbox.service \
                xgw-singbox-blue.service xgw-singbox-green.service; do
        data=$(timeout -k 1 4 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ "$data" == *'LoadState=not-found'* ]] || return 1
        [[ "$data" == *'LoadState='* && "$data" == *'ActiveState='* && "$data" == *'MainPID='* ]] ||
            return 1
        printf '%s\n%s\n' "$unit" "$data"
    done
}

settings() {
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/sha256sum /etc/xgw/config.toml /etc/xgw/panel.json
}

compare() {
    local label=$1
    shift
    if [[ -f "$D/$label.before" ]] &&
       "$@" >"$D/$label.after" 2>"$D/$label.after.err"; then
        if cmp -s "$D/$label.before" "$D/$label.after"; then
            printf '%s=MATCH\n' "$label"
        else
            printf '%s=DRIFT\n' "$label"
        fi
    else
        printf '%s=UNKNOWN\n' "$label"
    fi
}

snapshot() {
    sudo -n /usr/bin/timeout -k 2 25 /usr/bin/python3 -I -B - <<'PY' |
import stat
import sys
import tarfile
from pathlib import Path

files = (
    "etc/xgw/config.toml",
    "etc/xgw/panel.json",
    "var/lib/xgw/freepool/candidates.json",
    "var/lib/xgw/freepool/snapshots/igareck.json",
    "var/lib/xgw/freepool/snapshots/mahdibland.json",
    "var/lib/xgw/freepool/snapshots/vpngate.json",
    "var/lib/xgw/freepool/snapshots/vpnbook.json",
)
with tarfile.open(fileobj=sys.stdout.buffer, mode="w|") as archive:
    for name in files:
        path = Path("/") / name
        try:
            metadata = path.lstat()
        except FileNotFoundError:
            if name in (files[0], "var/lib/xgw/freepool/candidates.json"):
                raise
            continue
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > 64 * 1024 * 1024:
            raise ValueError(f"unexpected snapshot file: {name}")
        archive.add(path, arcname=name, recursive=False)
PY
    tar --extract --no-same-owner --no-same-permissions -C "$D/snapshot"
}

writer_unit() {
    LC_ALL=C TZ=UTC timeout -k 1 5 systemctl show xgw.service \
        -p ActiveState -p MainPID -p InvocationID -p ExecMainStartTimestamp
}

writer() {
    local stamp start rel min_start
    writer_unit >"$D/WRITER.before" || return 1
    grep -qx 'ActiveState=active' "$D/WRITER.before" || return 1
    grep -Eq '^MainPID=[1-9][0-9]*$' "$D/WRITER.before" || return 1
    grep -Eq '^InvocationID=[0-9a-f]{32}$' "$D/WRITER.before" || return 1
    stamp=$(sed -n 's/^ExecMainStartTimestamp=//p' "$D/WRITER.before")
    [[ -n $stamp ]] || return 1
    start=$(LC_ALL=C date -u -d "$stamp" +%s) || return 1
    min_start=$(date -u -d '2026-11-28T18:48:30Z' +%s) || return 1
    (( start >= min_start && start <= $(date -u +%s) )) || return 1
    for rel in daemon.py fetch.py watch/checks.py watch/scan.py freepool/models.py \
               freepool/pool.py freepool/probe.py; do
        timeout -k 1 5 cmp -s "src/xgw/$rel" "/opt/xgw/lib/xgw/$rel" || return 1
        (( $(stat -c %Y "/opt/xgw/lib/xgw/$rel") <= start )) || return 1
    done
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/python3 -I -B - "$start" \
        >"$D/WRITER.context" <<'PY' || return 1
import json
import sys
import time
from pathlib import Path

start = int(sys.argv[1])
status = json.loads(Path("/run/xgw/status.json").read_bytes())
pool = status.get("free_pool") or {}
assert status.get("daemon") is True and start <= status["updated"] <= time.time()
assert time.time() - status["updated"] <= 180
assert start <= pool["computed_at"] <= status["updated"]
assert type(pool["check_phase_schema"]) is int and pool["check_phase_schema"] == 1
assert pool["mode"] in ("off", "on", "observe")
print(f"POOL_MODE={pool['mode']} PAUSED={pool.get('background_paused') is True}")
PY
    printf '%s\n' "$start" >"$D/WINDOW.start"
}

candidate() {
    XGW_ROOT="$D/snapshot" timeout -k 2 25 "$TEST_PY" -B -P -m xgw pool candidates "$@"
}

tls_window() {
    local start
    start=$(cat "$D/WINDOW.start") || return 1
    candidate --checked-since "$start" --json >"$D/WINDOW.original" || return 1
    candidate --checked-since "$start" --tls-timing --json >"$D/WINDOW.tls" || return 1
    candidate --checked-since "$start" --tls-timing >"$D/WINDOW.txt" || return 1
    timeout -k 2 10 "$TEST_PY" -I -B - "$D" <<'PY'
import json
import sys
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
plain = json.loads((root / "WINDOW.original").read_bytes())
expanded = json.loads((root / "WINDOW.tls").read_bytes())
window = expanded["check_window"]
rows = window.pop("tls_timeouts")
assert expanded == plain
tls_counts = Counter()
for row in window["timeout_groups"]:
    if row["phase"] == "tls":
        tls_counts[row["backend"]] += row["count"]
assert len(rows) == len(tls_counts)
assert {row["backend"]: row["timeouts"] for row in rows} == tls_counts
for row in rows:
    assert row["backend"] in ("xray", "sing-box", "sstp")
    assert row["timeouts"] == row["timing_records"] + row["missing_timing"] + row["invalid_timing"]
    assert sum(row["limits"].values()) == row["timing_records"]
    assert row["tcp_observed"] <= row["timing_records"] - row["limits"].get("before_handshake", 0)
    assert row["tcp_sent_no_receive"] + row["tcp_received"] <= row["tcp_observed"]
    for values in row["milliseconds"].values():
        assert 0 <= values["min"] <= values["median"] <= values["max"]
print("LEGACY_FIELDS=MATCH")
print(f"CHECKED={window['checked']} SCHEMA_RECORDS={window['schema_records']} "
      f"TIMEOUTS={window['timeouts']} TLS_TIMEOUTS={sum(tls_counts.values())}")
for row in rows:
    print(json.dumps(row, sort_keys=True))
timing = sum(row["timing_records"] for row in rows)
invalid = sum(row["invalid_timing"] for row in rows)
socket = sum(row["tcp_observed"] for row in rows)
if not window["checked"]:
    result = "WAITING_FOR_ROUTINE_CHECKS"
elif not tls_counts:
    result = "NO_TLS_SAMPLE"
elif invalid:
    result = "INVALID_TIMING_PRESENT"
elif not timing:
    result = "NO_TIMING"
else:
    result = "PASS"
print(f"LIVE_TLS={result}")
print("LIVE_TCP=" + ("PASS" if socket else "NO_SOCKET_SAMPLE"))
PY
}

fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
run CONTRACTS timeout -k 4 180 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool_candidates.py tests/test_freepool_sources.py tests/test_checks.py
tail -n 10 "$D/CONTRACTS.log"

if sudo -n true 2>/dev/null; then
    settings >"$D/HOST_SETTINGS.before" 2>"$D/HOST_SETTINGS.before.err" ||
        rm -f -- "$D/HOST_SETTINGS.before"
    run WRITER writer
    run SNAPSHOT snapshot
    if grep -qx 'SNAPSHOT=0' "$D/status" && grep -qx 'WRITER=0' "$D/status"; then
        run WINDOW tls_window
        writer_unit >"$D/WRITER.after" 2>"$D/WRITER.after.err" ||
            rm -f -- "$D/WRITER.after"
        if cmp -s "$D/WRITER.before" "$D/WRITER.after"; then
            echo 'WRITER_CONTINUITY=MATCH' | tee -a "$D/status"
            cat "$D/WRITER.context"
            if grep -qx 'WINDOW=0' "$D/status"; then cat "$D/WINDOW.log"; fi
        else
            echo 'WRITER_CONTINUITY=DRIFT_OR_UNKNOWN' | tee -a "$D/status"
        fi
    else
        echo 'WINDOW=NOT_RUN no writer or cache confirmation' | tee -a "$D/status"
    fi
    compare HOST_SETTINGS settings | tee -a "$D/status"
else
    echo 'WINDOW=NOT_RUN sudo unavailable' | tee -a "$D/status"
fi
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `CONTRACTS` — число тестов, пропуски и причина первого отказа. Подтвердить сохранение прежнего JSON, фильтрацию по времени, разделение старых и некорректных записей и обработку отсутствующих TCP-счётчиков.
- Для вывода о рабочем писателе нужны `WRITER=0`, `WRITER_CONTINUITY=MATCH` и `WINDOW=0`. Привести UTC запуска, режим пула, число сохранённых последних проверок вариантов, записи схемы и таймауты TLS. Привязка к запуску исключает записи до обновления.
- `LIVE_TLS=PASS` означает наличие валидных замеров в окне. Привести лимиты, интервалы и медианы, число пропущенных и некорректных замеров по ядрам. `LIVE_TCP=PASS` означает, что рабочий путь сохранил хотя бы одну пару TCP-счётчиков. Ноль полученных байтов учитывается отдельно от отсутствующих счётчиков. Счётчики относятся к локальному TLS-клиенту и прокси после CONNECT. Место внешнего отказа остаётся открытым.
- Если записей ещё нет, зафиксировать `WAITING_FOR_ROUTINE_CHECKS`. При отсутствии таймаутов TLS или TCP-сэмплов оставить соответствующий исход, не форсировать проверки и не менять расписание.
- `HOST_SETTINGS` и `HOST_FIELDS` должны совпасть. Публиковать только агрегаты, UTC, версии, SHA и безопасные причины. PID, хэши настроек, приватный кеш, адреса и журналы оставить на ThinkCentre.

## Автоматическая публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python и pytest, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-r50-live-tls-window.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool TLS window after update')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
