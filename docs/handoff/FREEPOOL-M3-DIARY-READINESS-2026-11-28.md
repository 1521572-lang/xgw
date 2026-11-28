# ThinkCentre · дневник и готовность FreePool M3

Ubuntu 24.04 LTS amd64. Кандидат `bb386b049996111b58ef108f9bf09ed6451b2347`, штатный демон на момент последнего отчёта — `08f21e2`. В R50 штатный демон сохранил 69 проверок, включая 55 TLS-таймаутов с полными замерами времени и TCP. Дальше проверяем условия суточного наблюдения M3. Кандидат делит шаг дневника на границе местных суток по тому же календарю, что и учёт байтов. `xgw pool stats --json --readiness` добавляет агрегированную проверку фактического маршрута по свежему статусу. [Отчёт R50](https://github.com/1521572-lang/xgw/blob/30b90d10e4e196ae997026e38cc87abfa61c6182/docs/reports/2026-11-28T194316Z_freepool-r50-live-tls-window.md)

Flash сама запускает команды и публикует один обезличенный отчёт при любом исходе. При отсутствии терминала или sudo запросить доступ и выполнить доступные этапы. Контракт полуночи выполняется на тестовой SQLite с управляемыми метками времени. Исходный дневник и рабочий статус читаются отдельным процессом. Кандидат на шлюз не устанавливается, настройки пула и системное время не меняются. Суточное наблюдение требует отдельного согласованного окна и подтверждённой обычной активности через уже назначенный маршрут.

## Команды

Запустить из полного клона XGW обычным пользователем. При отдельном окружении pytest задать `XGW_TEST_PYTHON`. `PRIVATE_ARTIFACTS` указывает на закрытые журналы.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=bb386b049996111b58ef108f9bf09ed6451b2347
HANDOFF=b37618ced1750738080803d7bf9b171c4bf703ce
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-m3-diary-readiness.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' 'c9d0dd6c18f2865f33a942845939296795d87137212e7acaca7e0dc17018cc83' "$D/code.bundle" | sha256sum --check --status -
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]

mkdir "$D/tree" "$D/tmp"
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

diary() {
    sudo -n /usr/bin/timeout -k 2 20 /usr/bin/env -i \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin "PYTHONPATH=$PWD/src" XGW_ROOT=/ \
        /usr/bin/python3 -B -P -m xgw pool stats --json --days 3 "$@"
}

evaluate() {
    local offset
    offset=$(date +%z) || return 1
    timeout -k 2 10 "$TEST_PY" -I -B - "$D" "$offset" <<'PY'
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
plain = json.loads((root / "DIARY.log").read_bytes())
expanded = json.loads((root / "READINESS.log").read_bytes())
ready = expanded.pop("readiness")
for snapshot in (plain, expanded):
    assert set(snapshot) == {"schema", "observed_at_unix", "days"}
    assert snapshot["schema"] == 1 and len(snapshot["days"]) == 3
    days = [row["day"] for row in snapshot["days"]]
    assert days == sorted(set(days))
    assert all(type(row["pool_up"]) is int and type(row["pool_down"]) is int
               for row in snapshot["days"])
assert set(ready) == {"ready", "reason", "mode", "scope", "assigned_devices", "live_exits"}
assert type(ready["ready"]) is bool
assert ready["ready"] == (ready["reason"] == "ready")
assert ready["reason"] in {
    "ready", "status_unavailable", "status_stale", "pool_status_unavailable", "pool_off",
    "traffic_unassigned", "capture_unready", "xray_unready", "no_live_exit",
}
assert ready["mode"] in ("unknown", "off", "observe", "on")
assert ready["scope"] in ("none", "house", "devices")
assert all(type(ready[key]) is int and ready[key] >= 0
           for key in ("assigned_devices", "live_exits"))
print(f"DIARY_SCHEMA=MATCH DAYS=3 HOST_UTC_OFFSET={sys.argv[2]}")
print(json.dumps(ready, sort_keys=True))
print("M3_ROUTE=" + ("READY" if ready["ready"] else "BLOCKED"))
PY
}

fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
run CONTRACTS timeout -k 4 180 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no tests/test_freepool_stats.py
tail -n 10 "$D/CONTRACTS.log"
if sudo -n true 2>/dev/null; then
    settings >"$D/HOST_SETTINGS.before" 2>"$D/HOST_SETTINGS.before.err" ||
        rm -f -- "$D/HOST_SETTINGS.before"
    run DIARY diary
    run READINESS diary --readiness
    if grep -qx 'DIARY=0' "$D/status" && grep -qx 'READINESS=0' "$D/status"; then
        run EVALUATE evaluate
        if grep -qx 'EVALUATE=0' "$D/status"; then cat "$D/EVALUATE.log"; fi
    else
        echo 'EVALUATE=NOT_RUN diary read failed' | tee -a "$D/status"
    fi
    compare HOST_SETTINGS settings | tee -a "$D/status"
else
    echo 'M3_ROUTE=NOT_RUN sudo unavailable' | tee -a "$D/status"
fi
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `CONTRACTS=0`. Подтвердить в тестовой базе разделение одного 12-секундного шага на 5 секунд до полуночи и 7 после, отдельно для времени закрытия и взвешенной скорости. Зафиксировать число тестов, пропуски и первый отказ. Старые строки SQLite сохраняют свою структуру.
- `DIARY=0`, `READINESS=0`, `EVALUATE=0` и `DIARY_SCHEMA=MATCH`. Записать агрегаты маршрута и результат `M3_ROUTE`. `BLOCKED` с установленной причиной является допустимым диагностическим результатом.
- `HOST_SETTINGS=MATCH`, `HOST_FIELDS=MATCH`. Любое расхождение описать обезличенно. Указать отдельно, что суточное наблюдение этой карточкой ещё не запускалось. Для начала суток нужны `READY`, согласование и подтверждение обычной активности пользователя. Байты дневника могут включать служебные пробы.
- Публиковать агрегаты, версии, UTC, SHA и безопасные причины. PID, ключи, адреса устройств, теги выходов, хэши настроек и полные журналы остаются на ThinkCentre.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-m3-diary-readiness.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool M3 readiness')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
