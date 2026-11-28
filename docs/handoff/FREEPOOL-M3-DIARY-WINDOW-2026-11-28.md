# ThinkCentre · полнота окна дневника FreePool M3

Ubuntu 24.04 LTS amd64. Кандидат `6143cec7877453814f86738d304c9c97be04a57a`. ThinkCentre подтвердил проверку пути HTTPS в 79 контрактах, живая проба LAN ждёт доступа и согласования. Параллельно проверяем расчёт суточного окна: сравнение каждой пары соседних снимков замечает сброс счётчиков, даже если последний снимок уже выше первого. Сводка разделяет суточное покрытие, факт чтения и время назначения. [Отчёт LAN](https://github.com/1521572-lang/xgw/blob/fdbe49b0bfcecdc5eb0b12ed8f44ef3796434298/docs/reports/2026-11-28T201641Z_freepool-m3-lan-proof.md) · [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/4fd784e75a0e625b16636320f4da7630617594bd/docs/handoff/artifacts/xgw-freepool-m3-diary-window.bundle)

Flash сама выполняет технические проверки и публикует один обезличенный отчёт при любом исходе. При отсутствии терминала или sudo запросить доступ. Кандидат запускается из временного дерева. Короткий этап чтения не назначает клиентов, не меняет режим и не открывает суточное окно.

## Импорт, контракты и короткое чтение

Запустить из полного клона обычным пользователем. При отдельном окружении pytest задать абсолютный `XGW_TEST_PYTHON`. `PRIVATE_ARTIFACTS` указывает на закрытые файлы.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=6143cec7877453814f86738d304c9c97be04a57a
HANDOFF=4fd784e75a0e625b16636320f4da7630617594bd
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-m3-diary-window.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '24c9a9e8a5476b457605367cdeb19fc0e7f1c50d6d29bc993c4145d16ef7d30d' "$D/code.bundle" | sha256sum --check --status -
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

collect_short() {
    sudo -n /usr/bin/timeout -k 2 50 /usr/bin/env -i \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin "PYTHONPATH=$PWD/src" XGW_ROOT=/ \
        /usr/bin/python3 -B -P - <<'PY'
import json
import subprocess
import sys
import time

start = time.monotonic()
for index in range(3):
    elapsed = round(time.monotonic() - start, 3)
    result = subprocess.run(
        [sys.executable, "-B", "-P", "-m", "xgw", "pool", "stats",
         "--json", "--readiness", "--days", "3"],
        check=True, capture_output=True, timeout=8,
    )
    snapshot = json.loads(result.stdout)
    readiness = snapshot.pop("readiness")
    reason = readiness["reason"]
    if reason == "status_stale":
        state = "status_stale"
    elif reason in ("status_unavailable", "pool_status_unavailable"):
        state = "status_unavailable"
    else:
        state = "ready" if readiness["ready"] else "not_ready"
    print(json.dumps({"elapsed_s": elapsed, "routing": {"state": state},
                      "snapshot": snapshot}), flush=True)
    if index < 2:
        time.sleep(5)
PY
}

verify_short() {
    "$TEST_PY" -I -B - "$D" <<'PY'
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
data = json.loads((root / "WINDOW.log").read_bytes())
assert data["schema"] == 1
assert data["coverage"] == "incomplete"
assert data["samples"] == 3 and data["missing_snapshots"] == 0
assert data["start_elapsed_s"] <= 1
assert 0 < data["max_gap_s"] <= 15 and data["end_elapsed_s"] < 40
assert data["issues"] == ["short_window"]
assert data["diary"]["days"] and sum(data["routing_states"].values()) == 3
assert set(data["routing_states"]) <= {"ready", "not_ready"}
print("SHORT_WINDOW=PASS")
print(json.dumps({key: data[key] for key in (
    "samples", "max_gap_s", "end_elapsed_s", "routing_states", "coverage", "issues",
)}, sort_keys=True))
PY
}

fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
run CONTRACTS timeout -k 4 180 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool_diary_window.py tests/test_freepool_stats.py
tail -n 10 "$D/CONTRACTS.log"
if sudo -n true 2>/dev/null; then
    settings >"$D/HOST_SETTINGS.before" 2>"$D/HOST_SETTINGS.before.err" ||
        rm -f -- "$D/HOST_SETTINGS.before"
    run COLLECT collect_short
    if grep -qx 'COLLECT=0' "$D/status"; then
        run WINDOW timeout -k 2 10 "$TEST_PY" -B -P \
            -m xgw.freepool.diary_window "$D/COLLECT.log"
        if grep -qx 'WINDOW=1' "$D/status"; then
            run VERIFY verify_short
            if grep -qx 'VERIFY=0' "$D/status"; then cat "$D/VERIFY.log"; fi
        else
            echo 'VERIFY=NOT_RUN unexpected window result' | tee -a "$D/status"
        fi
    else
        echo 'WINDOW=NOT_RUN snapshot read failed' | tee -a "$D/status"
    fi
    compare HOST_SETTINGS settings | tee -a "$D/status"
else
    echo 'SHORT_WINDOW=NOT_RUN sudo unavailable' | tee -a "$D/status"
fi
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `CONTRACTS=0`. Зафиксировать число пройденных тестов. Искусственный ряд покрывает 86 400 секунд и местную полночь, ряд со сбросом между крайними снимками даёт `counter_decreased`, разрывы, отсутствие снимка и смена часов отмечаются отдельно.
- `COLLECT=0`, `WINDOW=1`, `VERIFY=0`, `SHORT_WINDOW=PASS`. Код 1 означает неполное покрытие и ожидается для трёх снимков; маршрут `not_ready` в `observe` допустим. Если проверка не прошла, записать фазу и обезличенную причину. Полные снимки, настройки и журналы оставить на ThinkCentre.
- `HOST_FIELDS=MATCH` и `HOST_SETTINGS=MATCH`. Указать любое расхождение и фактический исход этапа. В отчёт переносить только агрегаты покрытия, счётчики по датам при необходимости, причины и версии.

При согласованном суточном сборе взять приватный `day.jsonl` из [карточки M3](FREEPOOL-M3-DIARY-2026-11-26.md#2-готовность-и-наблюдение). Вместе со сверкой настроек и служб выполнить `PYTHONPATH="$D/tree/src" /usr/bin/python3 -B -P -m xgw.freepool.diary_window "$OBSERVATION_DIR/day.jsonl"`, где `D` указывает на распакованного кандидата из этой карточки, а `OBSERVATION_DIR` — на каталог наблюдения. `coverage=complete` подтверждает техническое покрытие, счётчики включают служебные пробы. Для зачёта M3 отдельно подтвердить пользовательское использование, живой маршрут и восстановление после естественного закрытия, если оно наблюдалось. Этот проход сам по себе их не проверяет.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-m3-diary-window.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool M3 diary window')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
