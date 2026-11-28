# ThinkCentre · охват таймаутов FreePool по адресам и протоколам

Ubuntu 24.04 LTS amd64. Кандидат `7ecc9de1683be6936040892c747502c7299fd643`. В последней суточной выборке у Xray было 256 таймаутов на 287 сохранённых проверок, у sing-box — 1 на 17, у SSTP — 0 на 3. Проверить, совпадают ли адреса у разных вариантов и на каких протоколах сосредоточены таймауты. Выполнить расчёт по сохранённому рабочему кешу. [Отчёт о долях по ядрам](https://github.com/1521572-lang/xgw/blob/2f0097f35613315dfd5417ac922e8b794fbbb088/docs/reports/2026-11-28T103123Z_freepool-r50-backend-coverage.md)

В отчёте «адрес» означает IP из каталога или имя, порт и транспорт. Внутри ядра совпавшие адреса учитываются один раз, в том числе между источниками. Сравнение имён выполняется без DNS. Ключи группировки остаются в памяти команды.

Рабочий демон обновлён до `6113fc7`. Найдена схема 1 в свежем статусе, и HTTPS через VPN прошёл. На момент отчёта после запуска ещё не было записей. Окно `SINCE_UPDATE` нужно для проверки первых штатных записей с фазами. [Отчёт рабочего обновления](https://github.com/1521572-lang/xgw/blob/ce4bc5d137ad6b778a13b76bca34006f6e4e1d01/docs/reports/2026-11-28T115046Z_xgw-code-update-6113fc7.md)

Flash сама запускает команды и публикует обезличенный отчёт при любом исходе. Если нет доступа к терминалу или sudo для чтения, запросить его и выполнить доступные этапы. На ThinkCentre кандидат читает рабочий кеш. Контракты используют временный префикс.

## Команды

Из клона XGW выполнить блок. Для pytest можно выбрать интерпретатор через `XGW_TEST_PYTHON`. Команда прочитает время запуска из systemd и добавит `SINCE_UPDATE` после сверки исходников писателя и свежего статуса. Сохранить текущий интервал плановых проверок.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=7ecc9de1683be6936040892c747502c7299fd643
BUNDLE=docs/handoff/artifacts/xgw-freepool-r50-endpoint-coverage.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"
HANDOFF=da9207231eafbcd66d1d33519845758a533898a3
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
printf '%s  %s\n' '0beec9e1cc557506c6ff0e8359443306f4078274a307f34cfc1e8ae68e28617e' "$D/code.bundle" | sha256sum --check --status -
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D/tree" "$D/tmp"
git -C "$REPO" archive "$CODE" src tests packaging docs/helpers pyproject.toml config.example.toml |
    tar -x -C "$D/tree"
cd "$D/tree"
export PYTHONPATH="$PWD:$PWD/src:$PWD/tests" XGW_ROOT="$D/test-root" TMPDIR="$D/tmp"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS=
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_TEST_FREEPOOL_XRAY PYTHONOPTIMIZE

run() {
    local label=$1 rc=0
    shift
    "$@" >"$D/$label.log" 2>&1 || rc=$?
    printf '%s=%s\n' "$label" "$rc" | tee -a "$D/status"
}

host_fields() {
    local unit fields
    for unit in xgw.service xgw-xray.service xgw-singbox.service \
                xgw-singbox-blue.service xgw-singbox-green.service; do
        fields=$(timeout -k 1 4 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ "$fields" == *'LoadState=not-found'* ]] || return 1
        [[ "$fields" == *'LoadState='* && "$fields" == *'ActiveState='* && "$fields" == *'MainPID='* ]] ||
            return 1
        printf '%s\n%s\n' "$unit" "$fields"
    done
}

host_settings() {
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/sha256sum /etc/xgw/config.toml /etc/xgw/panel.json
}

pool_digest() {
    sudo -n /usr/bin/timeout -k 2 20 /usr/bin/python3 -I -B - <<'PY'
from hashlib import file_digest
from pathlib import Path

root = Path("/var/lib/xgw/freepool")
for path in [root / "candidates.json", *sorted((root / "snapshots").glob("*.json"))]:
    try:
        with path.open("rb") as file:
            checksum = file_digest(file, "sha256").hexdigest()
    except FileNotFoundError:
        checksum = "ABSENT"
    print(path.name, checksum)
PY
}

classify() {
    local label=$1
    shift
    if "$@" >"$D/$label.before" 2>"$D/$label.before.err"; then
        return 0
    fi
    return 1
}

compare() {
    local label=$1 before=$2
    shift 2
    if "$@" >"$D/$label.after" 2>"$D/$label.after.err" && [[ $before == 0 ]]; then
        if cmp -s "$D/$label.before" "$D/$label.after"; then
            printf '%s=MATCH\n' "$label"
        else
            printf '%s=DRIFT\n' "$label"
        fi
    else
        printf '%s=UNKNOWN\n' "$label"
    fi
}

candidate() {
    sudo -n /usr/bin/timeout -k 2 35 /usr/bin/env -i \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin "PYTHONPATH=$PWD/src" XGW_ROOT=/ \
        /usr/bin/python3 -B -P -m xgw pool candidates --explain --json "$@"
}

writer_unit() {
    LC_ALL=C TZ=UTC timeout -k 1 5 systemctl show xgw.service \
        -p ActiveState -p MainPID -p InvocationID -p ExecMainStartTimestamp
}

writer_cutoff() {
    local rel stamp start
    grep -qx 'ActiveState=active' "$D/writer.unit.before" || return 1
    grep -Eq '^MainPID=[1-9][0-9]*$' "$D/writer.unit.before" || return 1
    grep -Eq '^InvocationID=[a-f0-9]{32}$' "$D/writer.unit.before" || return 1
    stamp=$(sed -n 's/^ExecMainStartTimestamp=//p' "$D/writer.unit.before")
    [[ -n $stamp ]] || return 1
    start=$(LC_ALL=C date -u -d "$stamp" +%s) || return 1
    [[ $start =~ ^[1-9][0-9]*$ ]] && (( start <= now )) || return 1
    for rel in daemon.py fetch.py watch/checks.py watch/scan.py freepool/models.py \
               freepool/pool.py freepool/probe.py; do
        sudo -n /usr/bin/timeout -k 1 5 /usr/bin/cmp -s \
            "$PWD/src/xgw/$rel" "/opt/xgw/lib/xgw/$rel" || return 1
    done
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/python3 -I -B - "$start" >"$D/writer.context.json" <<'PY' || return 1
import json
import sys
from pathlib import Path

start = int(sys.argv[1])
status = json.loads(Path("/run/xgw/status.json").read_bytes())
pool = status.get("free_pool") or {}
assert status.get("updated", 0) >= start
assert pool.get("computed_at", 0) >= start
assert type(pool.get("check_phase_schema")) is int and pool["check_phase_schema"] == 1
mode = pool.get("mode")
print(json.dumps({
    "mode": mode if mode in ("on", "off", "observe") else "unknown",
    "background_paused": pool.get("background_paused") is True,
}))
PY
    printf '%s\n' "$start"
}

run CONTRACTS timeout -k 4 180 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool_candidates.py tests/test_freepool_sources.py
tail -n 12 "$D/CONTRACTS.log"

fields_before=0
classify HOST_FIELDS host_fields || fields_before=$?
if sudo -n true 2>/dev/null; then
    settings_before=0 pool_before=0
    classify HOST_SETTINGS host_settings || settings_before=$?
    classify POOL_CACHE pool_digest || pool_before=$?
    now=$(date -u +%s)
    since=
    if writer_unit >"$D/writer.unit.before" 2>"$D/writer.unit.err"; then
        since=$(writer_cutoff 2>"$D/writer.status.err") || since=
    fi
    run ORIGINAL candidate
    run ALL_CACHED candidate --checked-since 1
    run LAST_24H candidate --checked-since "$((now - 86400))"
    run LAST_3H candidate --checked-since "$((now - 10800))"
    if [[ -n $since ]]; then
        run SINCE_UPDATE candidate --checked-since "$since"
        if writer_unit >"$D/writer.unit.after" 2>>"$D/writer.unit.err" &&
            cmp -s "$D/writer.unit.before" "$D/writer.unit.after"; then
            echo 'WRITER=PASS' | tee -a "$D/status"
        else
            echo 'WRITER=STATE_CHANGED_OR_UNREADABLE' | tee -a "$D/status"
        fi
    else
        echo 'WRITER=NOT_CONFIRMED' | tee -a "$D/status"
    fi
    compare HOST_SETTINGS "$settings_before" host_settings | tee -a "$D/status"
    compare POOL_CACHE "$pool_before" pool_digest | tee -a "$D/status"
    run VERIFY /usr/bin/python3 -I -B - "$D" <<'PY'
from collections import Counter
from pathlib import Path
import json
import sys

root = Path(sys.argv[1])
status = dict(row.strip().split("=", 1) for row in (root / "status").read_text().splitlines()
              if "=" in row)
totals, coverage = {}, {}
fixed = ("ALL_CACHED", "LAST_24H", "LAST_3H")
names = ("ORIGINAL", *fixed)
if "SINCE_UPDATE" in status:
    names += ("SINCE_UPDATE",)
assert all(status.get(name) == "0" for name in names), "candidate output missing"
for name in names:
    row = json.loads((root / (name + ".log")).read_text())
    if name == "ORIGINAL":
        assert "check_window" not in row
        print(json.dumps({"case": name, "mode": row["mode"], "found": row["found"]}))
        continue
    window = row["check_window"]
    expected_timeouts, expected_known = Counter(), Counter()
    for group in window["timeout_groups"]:
        expected_timeouts[group["backend"]] += group["count"]
        if group["phase"] != "unknown":
            expected_known[group["backend"]] += group["count"]
    backend_rows = window["by_backend"]
    observed = {entry["backend"]: entry for entry in backend_rows}
    assert len(observed) == len(backend_rows)
    assert expected_timeouts.keys() <= observed.keys()
    for backend, entry in observed.items():
        assert entry["timeouts"] == expected_timeouts[backend]
        assert entry["known_phase_timeouts"] == expected_known[backend]
        assert 0 <= entry["known_phase_timeouts"] <= entry["timeouts"] <= entry["checked"]
        assert 0 <= entry["schema_records"] <= entry["checked"]
    for key in ("checked", "timeouts", "schema_records"):
        assert sum(entry[key] for entry in backend_rows) == window[key]

    protocol_checks, protocol_timeouts = Counter(), Counter()
    protocols = set()
    for entry in window["by_protocol"]:
        backend = entry["backend"]
        key = backend, entry["protocol"]
        assert backend in observed and key not in protocols
        protocols.add(key)
        assert 0 <= entry["timeouts"] <= entry["checked"]
        protocol_checks[backend] += entry["checked"]
        protocol_timeouts[backend] += entry["timeouts"]

    endpoint_rows = window["endpoints_by_backend"]
    by_endpoint = {entry["backend"]: entry for entry in endpoint_rows}
    assert len(by_endpoint) == len(endpoint_rows) and by_endpoint.keys() == observed.keys()
    for backend, entry in observed.items():
        assert protocol_checks[backend] == entry["checked"]
        assert protocol_timeouts[backend] == entry["timeouts"]
        endpoint = by_endpoint[backend]
        missing = endpoint["checked_variants_without_endpoint"]
        known = endpoint["checked_endpoints"]
        with_timeout = endpoint["endpoints_with_timeout"]
        assert 0 <= missing <= entry["checked"]
        assert 0 <= endpoint["endpoints_all_timeouts"] <= with_timeout <= known
        assert with_timeout <= entry["timeouts"]
        assert known <= entry["checked"] - missing

    totals[name], coverage[name] = observed, by_endpoint
    if name != "SINCE_UPDATE" or status.get("WRITER") == "PASS":
        print(json.dumps({"case": name, "mode": row["mode"], **window}, ensure_ascii=False))

if status.get("WRITER") == "PASS":
    fresh = totals["SINCE_UPDATE"]
    has_schema = any(entry["schema_records"] > 0 for entry in fresh.values())
    has_phases = any(entry["known_phase_timeouts"] > 0 for entry in fresh.values())
    print("LIVE=" + ("PASS" if has_schema else "WAITING_FOR_ROUTINE_CHECKS"))
    print("TIMEOUT_PHASES=" + ("OBSERVED" if has_phases else "NOT_OBSERVED"))
    print((root / "writer.context.json").read_text().strip())
else:
    print("LIVE=NOT_RUN writer not confirmed for this sample")

if (status.get("POOL_CACHE") == "MATCH" and status.get("HOST_SETTINGS") == "MATCH"
        and all(name in totals for name in fixed)):
    for outer, inner in (("ALL_CACHED", "LAST_24H"), ("LAST_24H", "LAST_3H")):
        for backend, entry in totals[inner].items():
            for key in ("checked", "timeouts", "known_phase_timeouts", "schema_records"):
                assert entry[key] <= totals[outer][backend][key]
            # A wider window can bring in a non-timeout on the same endpoint.
            for key in ("checked_endpoints", "endpoints_with_timeout"):
                assert coverage[inner][backend][key] <= coverage[outer][backend][key]
    print("BACKEND_INVARIANTS=MATCH")
else:
    print("BACKEND_INVARIANTS=NOT_RUN input_drift_or_missing_output")
PY
    if grep -qx 'VERIFY=0' "$D/status"; then cat "$D/VERIFY.log"; fi
else
    echo 'LIVE=NOT_RUN sudo not available' | tee -a "$D/status"
fi
compare HOST_FIELDS "$fields_before" host_fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `CONTRACTS` — количество тестов и первый сбой. Фикстура должна показать совпадение одного адреса между источниками, отдельные порт и транспорт, пропущенный адрес и смешанный исход.
- `ORIGINAL` — прежний JSON без `check_window`. Для `ALL_CACHED`, `LAST_24H` и `LAST_3H` сверить общие суммы, строки по ядрам и протоколам, число адресов с одним или несколькими таймаутами и с таймаутом у каждого сохранённого варианта. Указать число записей без определяемого адреса.
- `VERIFY` — суммы по протоколам должны совпасть с ядром. `BACKEND_INVARIANTS` — при одинаковых снимках число адресов и число адресов с таймаутом вложены между окнами. Число адресов, где все варианты дали таймаут, может уменьшиться на более широком окне, когда туда попадает другой результат.
- `HOST_FIELDS`, `HOST_SETTINGS`, `POOL_CACHE` — опубликовать итог сравнения. При естественном обновлении кеша указать категорию дрейфа без имён файлов и хэшей.
- Указать протоколы с наибольшим числом таймаутов и число отдельных адресов по ядру. Записи относятся к активному каталогу и содержат последний сохранённый результат на вариант. Доли для разных наборов отражают состав выборки.

Сообщить исходы `WRITER`, `LIVE` и `TIMEOUT_PHASES`. Для `LIVE=PASS` нужна хотя бы одна запись схемы 1 с момента текущего запуска. Если записей пока нет, указать состояние паузы и режим пула. При расхождении идентификатора запуска или недоступном статусе сохранить исторические окна, а свежий результат оставить открытым. Известная фаза локализует ожидание со стороны пробы. Она может оставлять точную причину задержки открытой.

## Автоматическая публикация

Если владелец перенёс публикацию в другую существующую ветку, задать её полный ref в `XGW_REPORT_REF`. При недоступности ветки сохранить обезличенный отчёт и передать его владельцу. Повторный прогон для публикации не требуется.

Включить SHA карточки и кандидата, версии Ubuntu, Python и pytest, UTC и исходы фаз. Приватные пути, адреса, порты, PID, данные сокетов, конфиги и полные журналы оставить на ThinkCentre. Задать абсолютный путь к обезличенному Markdown в `REPORT_SRC`. Выполнить из полного клона при любом исходе.

~~~bash
(
  set -euo pipefail
  umask 077
  [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
  ref=${XGW_REPORT_REF:-refs/heads/docs/thinkcentre-updates}
  [[ $ref == refs/heads/* ]]
  git check-ref-format "$ref"
  repo=$(git rev-parse --show-toplevel)
  pub=$(mktemp -d)
  file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-r50-endpoint-coverage.md
  export GIT_INDEX_FILE="$pub/index"
  blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
  local_ref=refs/xgw-report/$(basename "$pub")
  trap 'git -C "$repo" update-ref -d "$local_ref"' EXIT
  for i in 1 2 3; do
    if ! git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"; then
      printf 'PUBLISH_FETCH_FAILED %s; отчёт сохранён в %s\n' "$ref" "$REPORT_SRC" >&2
      exit 1
    fi
    tip=$(git -C "$repo" rev-parse "$local_ref")
    if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
      [[ $prev == "$blob" ]] || exit 1
      printf 'PUBLISHED %s %s\n' "$tip" "$file"
      exit 0
    fi
    git -C "$repo" read-tree "$tip"
    git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
    tree=$(git -C "$repo" write-tree)
    commit=$(git -C "$repo" -c user.name='XGW acceptance' -c user.email='1521572-lang@users.noreply.github.com' commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool timeout coverage by protocol and endpoint')
    if git -C "$repo" push origin "$commit:$ref"; then
      printf 'PUBLISHED %s %s\n' "$commit" "$file"
      exit 0
    fi
  done
  exit 1
)
~~~

При недостатке прав записи запросить доступ и повторить с тем же отчётом. Вернуть ссылку на опубликованный коммит.
