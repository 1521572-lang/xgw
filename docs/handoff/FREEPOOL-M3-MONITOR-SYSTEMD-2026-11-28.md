# ThinkCentre · сборщик FreePool M3 под systemd

Ubuntu 24.04 LTS amd64. Кандидат `ac04d8eb0d88ee6a9964b4f27b2e232b96b46495`. Разбор трёх снимков рабочего дневника уже принят. Теперь проверить весь путь сбора: чтение штатной SQLite и статуса из песочницы systemd, запись JSON Lines по расписанию, сбой и восстановление на отдельной базе, запрет старта без готовности, частичный результат при остановке и очистку временных юнитов. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/b4a05f403f4a91e0cda78bcbdefe5b22ffedd7a8/docs/reports/2026-11-28T202629Z_freepool-m3-diary-window.md) · [Бандл](https://github.com/1521572-lang/xgw/blob/7ac0b6d89e012e4a4aeeb8362c2fcf5487067ca2/docs/handoff/artifacts/xgw-freepool-m3-monitor-systemd.bundle)

Flash сама запускает команды и публикует один обезличенный отчёт при любом исходе. Контракты, 12-минутное чтение рабочего дневника и испытания на отдельной базе входят в один проход. Последние два сценария идут параллельно. Рабочий сбор читает состояние, изолированная фаза меняет только временную базу и статус. Если терминал или sudo недоступны, запросить доступ, выполнить доступные фазы и записать точный остаток. Живую смену маршрута и сутки M3 этот прогон не открывает.

## Команды

Запустить из полного клона обычным пользователем. Для pytest в отдельном окружении задать абсолютный `XGW_TEST_PYTHON`. Код лежит в новом приватном каталоге под домашним каталогом, доступном с `ProtectHome=read-only` и `PrivateTmp=yes`. Результаты и команды диагностики не публиковать целиком.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=ac04d8eb0d88ee6a9964b4f27b2e232b96b46495
HANDOFF=7ac0b6d89e012e4a4aeeb8362c2fcf5487067ca2
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-m3-monitor-systemd.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "$HOME/xgw-m3.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '3b5ae05092e5313a2ba74cc9c944788e1a4d6a19ef3235a2eb102b2296ea1b5c' "$D/code.bundle" | sha256sum --check --status -
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]

mkdir "$D/tree" "$D/tmp"
git -C "$REPO" archive "$CODE" src tests packaging docs/helpers vpn_ui third_party pyproject.toml config.example.toml README.md |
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

unit_prefix="xgw-m3-$(basename "$D")"
live_unit="$unit_prefix-live"
fixture_unit="$unit_prefix-fixture"
cancel_unit="$unit_prefix-cancel"
stop_unit() {
    [[ $(systemctl show -p LoadState --value "$1.service" 2>/dev/null) != not-found ]] || return 0
    sudo -n /usr/bin/timeout -k 2 12 /usr/bin/systemctl stop "$1.service"
}
cleanup_units() {
    for unit in "$live_unit" "$fixture_unit" "$cancel_unit"; do
        stop_unit "$unit" >>"$D/cleanup.private.log" 2>&1 || true
    done
}

launch() {
    local unit=$1 root=$2 file=$3 duration=$4 interval=$5
    sudo -n /usr/bin/timeout -k 3 "$((duration + 90))" /usr/bin/systemd-run \
        --unit="$unit" --wait --collect --quiet --property=Type=exec \
        --property="RuntimeMaxSec=$((duration + 40))s" --property=TimeoutStopSec=10s \
        --property=UMask=0077 --property=PrivateTmp=yes --property=PrivateNetwork=yes \
        --property=ProtectSystem=strict --property=ProtectHome=read-only \
        --property=NoNewPrivileges=yes \
        --property="StandardOutput=append:$file" --property="StandardError=append:$file.err" \
        /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin \
        "PYTHONPATH=$PWD/src" "XGW_ROOT=$root" /usr/bin/python3 -B -P \
        -m xgw.freepool.diary_collect --duration-s "$duration" --interval-s "$interval"
}

control() {
    "$TEST_PY" -B -P docs/helpers/freepool_diary_fixture.py "$D/fixture" "$1"
}

await_sample() {
    timeout -k 2 24 "$TEST_PY" -I -B - "$@" <<'PY'
import json
import sys
import time
from pathlib import Path

path, after, reason, presence = sys.argv[1:]
limit = time.monotonic() + 21
while time.monotonic() < limit:
    lines = Path(path).read_bytes().split(b"\n")[:-1]
    for index, line in enumerate(lines, 1):
        if index <= int(after):
            continue
        row = json.loads(line)
        if reason != "*" and row["routing"]["reason"] != reason:
            continue
        if (row["snapshot"] is None) != (presence == "missing"):
            continue
        print(index)
        raise SystemExit(0)
    time.sleep(0.25)
raise SystemExit(3)
PY
}

fixture_events() {
    local file="$D/fixture.jsonl" index=0
    index=$(await_sample "$file" "$index" ready present) || return
    control close || return
    index=$(await_sample "$file" "$index" no_live_exit present) || return

    local gate=0
    env "XGW_ROOT=$D/fixture" "$TEST_PY" -B -P -m xgw.freepool.diary_collect \
        --duration-s 15 --interval-s 5 --require-ready >"$D/gate.jsonl" || gate=$?
    [[ $gate == 3 && $(wc -l <"$D/gate.jsonl") == 1 ]] || return 1
    echo 'READY_GATE=PASS'

    control hide || return
    index=$(await_sample "$file" "$index" no_live_exit missing) || return
    control restore || return
    control stale || return
    index=$(await_sample "$file" "$index" status_stale present) || return
    control close || return
    index=$(await_sample "$file" "$index" no_live_exit present) || return
    control recover || return
    await_sample "$file" "$index" ready present >/dev/null || return
    echo 'FIXTURE_EVENTS=PASS'
}

verify() {
    local phase=$1 rc=0
    "$TEST_PY" -B -P -m xgw.freepool.diary_window "$D/$phase.jsonl" \
        >"$D/$phase.summary.json" || rc=$?
    [[ $rc == 1 ]] || return 1
    "$TEST_PY" -I -B - "$D" "$phase" <<'PY'
import json
import sys
from pathlib import Path

root, phase = Path(sys.argv[1]), sys.argv[2]
data = json.loads((root / f"{phase}.summary.json").read_bytes())
assert data["coverage"] == "incomplete" and data["diary"] is not None
assert data["start_elapsed_s"] <= 1
assert "short_window" in data["issues"]
if phase == "live":
    assert data["samples"] == 13 and 720 <= data["end_elapsed_s"] <= 735
    assert 0 < data["max_gap_s"] <= 75 and not data["missing_snapshots"]
    assert data["issues"] == ["short_window"]
elif phase == "fixture":
    assert set(data["issues"]) == {
        "short_window", "missing_snapshot", "routing_status_unavailable",
    }
    reasons = data["routing_reasons"]
    assert all(reasons[reason] >= 1 for reason in ("ready", "no_live_exit", "status_stale"))
    assert all(count >= 1 for count in data["routing_transitions"].values())
    totals = data["diary"]["totals"]
    assert (totals["active_s"], totals["closed_s"], totals["pool_down"]) == (50, 10, 4096)
else:
    assert 3 <= data["samples"] < 13 and 20 <= data["end_elapsed_s"] < 120
    assert data["missing_snapshots"] == 0

print(f"{phase.upper()}_WINDOW=PASS")
print(json.dumps({key: data[key] for key in (
    "samples", "max_gap_s", "end_elapsed_s", "missing_snapshots", "routing_reasons",
    "routing_transitions", "issues",
)}, sort_keys=True))
PY
}

units_absent() {
    local unit
    for unit in "$live_unit" "$fixture_unit" "$cancel_unit"; do
        [[ $(systemctl show -p LoadState --value "$unit.service" 2>/dev/null) == not-found ]] ||
            return 1
    done
}

run CONTRACTS timeout -k 4 240 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool_diary_collect.py tests/test_freepool_diary_window.py \
    tests/test_freepool_stats.py tests/test_freepool_candidates.py
tail -n 10 "$D/CONTRACTS.log"
run RELEASE_INPUTS timeout -k 4 300 "$TEST_PY" -B -P -m pytest \
    -o addopts= -p no:cacheprovider --color=no -q -rs -rfE --tb=short tests/test_build_release.py
tail -n 10 "$D/RELEASE_INPUTS.log"

if ! sudo -n true 2>/dev/null || ! systemctl show -p Version --value >/dev/null; then
    echo 'SYSTEMD=NOT_RUN sudo or manager unavailable'
    exit 0
fi
fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
settings >"$D/HOST_SETTINGS.before" 2>"$D/HOST_SETTINGS.before.err" || rm -f -- "$D/HOST_SETTINGS.before"
units_absent
trap cleanup_units EXIT
trap 'exit 130' INT TERM
touch "$D/live.jsonl" "$D/live.jsonl.err" "$D/fixture.jsonl" "$D/fixture.jsonl.err" \
    "$D/cancel.jsonl" "$D/cancel.jsonl.err"

launch "$live_unit" / "$D/live.jsonl" 720 60 >"$D/live.unit.log" 2>&1 &
live_pid=$!
run FIXTURE_INIT control init
if grep -qx 'FIXTURE_INIT=0' "$D/status"; then
    launch "$fixture_unit" "$D/fixture" "$D/fixture.jsonl" 180 10 >"$D/fixture.unit.log" 2>&1 &
    fixture_pid=$!
    run FIXTURE_CHANGES fixture_events
    if ! grep -qx 'FIXTURE_CHANGES=0' "$D/status"; then
        stop_unit "$fixture_unit" >"$D/fixture.stop.log" 2>&1 || true
    fi
    rc=0
    wait "$fixture_pid" || rc=$?
    printf 'FIXTURE_UNIT=%s\n' "$rc" | tee -a "$D/status"
    if [[ $rc == 0 ]] && grep -qx 'FIXTURE_CHANGES=0' "$D/status"; then
        run VERIFY_FIXTURE verify fixture
        cat "$D/FIXTURE_CHANGES.log" "$D/VERIFY_FIXTURE.log"

        launch "$cancel_unit" "$D/fixture" "$D/cancel.jsonl" 120 10 >"$D/cancel.unit.log" 2>&1 &
        cancel_pid=$!
        if await_sample "$D/cancel.jsonl" 2 '*' present >"$D/cancel.sync"; then
            run CANCEL_STOP stop_unit "$cancel_unit"
            if grep -qx 'CANCEL_STOP=0' "$D/status"; then
                run VERIFY_CANCEL verify cancel
                cat "$D/VERIFY_CANCEL.log"
            fi
        else
            echo 'CANCEL_SYNC=FAIL'
            stop_unit "$cancel_unit" >"$D/cancel.stop.log" 2>&1 || true
        fi
        rc=0
        wait "$cancel_pid" || rc=$?
        printf 'CANCEL_UNIT=%s\n' "$rc"
    fi
fi

rc=0
wait "$live_pid" || rc=$?
printf 'LIVE_UNIT=%s\n' "$rc" | tee -a "$D/status"
if [[ $rc == 0 ]]; then
    run VERIFY_LIVE verify live
    cat "$D/VERIFY_LIVE.log"
fi
for delay in 1 1 1 1 1; do
    if units_absent; then break; fi
    sleep "$delay"
done
if units_absent; then echo 'TEMP_UNITS=ABSENT'; else echo 'TEMP_UNITS=LEFTOVER'; fi
compare HOST_SETTINGS settings | tee -a "$D/status"
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Критерии и следующий суточный запуск

- `CONTRACTS=0` и `RELEASE_INPUTS=0`. Указать число тестов и первый отказ каждой группы. Источник сборщика входит в манифест; готовый дистрибутив в этом прогоне не собирается.
- `LIVE_UNIT=0`, `LIVE_WINDOW=PASS`. Указать фактическую длительность, число снимков, максимальный разрыв, причины состояния маршрута. При `observe` без клиентов допустим `traffic_unassigned`. Это проверка чтения продакшн-данных из реальной песочницы systemd.
- `FIXTURE_EVENTS=PASS`, `READY_GATE=PASS`, `FIXTURE_UNIT=0`, `FIXTURE_WINDOW=PASS`. Зафиксировать наблюдаемое закрытие, недоступность базы SQLite, устаревший статус, восстановление и итоговые дельты. Сравнение роста и состояние маршрута берутся из разных полей.
- `CANCEL_STOP=0`, `CANCEL_WINDOW=PASS`, `TEMP_UNITS=ABSENT`. Для остановки отдельного юнита указать число сохранившихся снимков и фактический код ожидания юнита. `HOST_SETTINGS=MATCH` и `HOST_FIELDS=MATCH` проверяются после всей серии. Сохранить первое расхождение и обезличенный признак очистки.
- Опубликовать исход каждой группы, даже если более ранняя группа упала. В итог не включать исходные записи статуса, PID, теги, пути рабочего профиля, хэши настроек, идентификаторы клиентов и журналы целиком.

После приёмки и отдельного согласования суток заменить встроенный сборщик из [карточки суточного наблюдения](FREEPOOL-M3-DIARY-2026-11-26.md#2-готовность-и-наблюдение) командой `python3 -B -P -m xgw.freepool.diary_collect --duration-s 86400 --interval-s 900 --require-ready` из закреплённого дерева. Использовать приватный `day.jsonl`, установленный предел процесса 25 ч и прежнюю сверку шлюза. `--require-ready` возвращает 3 после исходного снимка, если готовность или дневник недоступны. Для зачёта отдельно нужны реальные пользовательские сеансы и подтверждённый путь. Этап LAN остаётся в [отдельном согласованном окне](FREEPOOL-M3-LAN-PROOF-2026-11-28.md#b-согласованная-проба-одного-клиента).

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-m3-monitor-systemd.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool M3 monitor under systemd')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
