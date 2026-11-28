# ThinkCentre · срок публикации записей FreePool по источникам

Ubuntu 24.04 LTS amd64. Кандидат `8e464b4004244e0aa51b12846b890ca6e183d057`. Предыдущий проход подтвердил, что на модели состарившегося каталога планировщик пропустил 737 из 748 просроченных записей. На текущем снимке таких записей в очереди не было. Новый режим `xgw pool sources --leases` показывает число бесплатных записей по сроку публикации, включая сохранённые строки частичного каталога. Команда помогает определить, где возникла просрочка. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/94aac7901860997f7fc7e229c5c92fdf8b226d0c/docs/reports/2026-11-28T152407Z_freepool-f13-scheduler-lease.md)

Flash сама запускает команды. Если терминал или sudo недоступен, запросить доступ и выполнить доступные этапы. CLI кандидата читает закрытую копию текущих каталогов. Штатные службы и настройки сверяются чтением. Сетевые пробы и установка не требуются. Копия каталогов и настроек удаляется после блока.

## Команды

Запустить из полного клона XGW обычным пользователем. При отдельном окружении pytest задать абсолютный путь в `XGW_TEST_PYTHON`. Журналы остаются в `PRIVATE_ARTIFACTS`.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=8e464b4004244e0aa51b12846b890ca6e183d057
HANDOFF=da4ca21151e9c5f8def391522551b7c39934f95b
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-r50-source-leases.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' 'b8464b8d5196237d2f61369b0feb4626d3fb11cbc5800558bde19a14bc987ce8' "$D/code.bundle" | sha256sum --check --status -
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
            if name == files[0]:
                raise
            continue
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > 64 * 1024 * 1024:
            raise ValueError(f"unexpected snapshot file: {name}")
        archive.add(path, arcname=name, recursive=False)
PY
    tar --extract --no-same-owner --no-same-permissions -C "$D/snapshot"
}

cli_sources() {
    local kind
    for kind in legacy_json legacy_text leases_json leases_text; do
        local -a flags=()
        case "$kind" in
            *_json) flags+=(--json) ;;
        esac
        case "$kind" in
            leases_*) flags+=(--leases) ;;
        esac
        XGW_ROOT="$D/snapshot" timeout -k 2 15 "$TEST_PY" -B -P -m xgw \
            pool sources "${flags[@]}" >"$D/snapshot/$kind" || return
    done
    timeout -k 2 10 "$TEST_PY" -I -B - "$D/snapshot" <<'PY'
import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
legacy = json.loads((root / "legacy_json").read_bytes())
expanded = json.loads((root / "leases_json").read_bytes())
text_legacy = (root / "legacy_text").read_text()
text = (root / "leases_text").read_text()
keys = {"id", "status", "retrieved_at", "attempted_at", "variants", "stale"}
assert set(legacy) == set(expanded) == {"mode", "sources"}
assert legacy["mode"] == expanded["mode"] in {"off", "observe", "on"}
assert "свежих записей" not in text_legacy
assert len(legacy["sources"]) == len(expanded["sources"])
readable = 0
for old, row in zip(legacy["sources"], expanded["sources"], strict=True):
    assert set(old) == keys and set(row) == keys | {"leases"}
    assert old["id"] in {"vpngate", "vpnbook", "igareck", "mahdibland"}
    assert all(old[key] == row[key] for key in keys - {"stale"})
    assert type(old["stale"]) is bool and type(row["stale"]) is bool
    counters = row["leases"]
    if row["status"] == "CACHE_INVALID":
        assert counters is None and "сроки публикаций недоступны" in text
        print(row["id"], "LEASES=UNKNOWN")
        continue
    assert set(counters) == {"fresh", "stale"}
    assert all(type(value) is int and value >= 0 for value in counters.values())
    readable += 1
    print(row["id"], f"FRESH={counters['fresh']}", f"STALE={counters['stale']}")
assert len(re.findall(r"свежих записей \d+ · просроченных записей \d+", text)) == readable
print(f"SOURCES={len(expanded['sources'])} LEGACY_FIELDS=MATCH")
PY
}

snapshot_digest() {
    find "$D/snapshot" -type f \( -name '*.json' -o -name '*.toml' \) -print0 |
        sort -z | xargs -0 -r sha256sum
}

fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
run COMPILE timeout -k 2 60 "$TEST_PY" -B -P -m compileall -q src/xgw/freepool src/xgw/cli.py
run REGRESSIONS timeout -k 4 240 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool.py tests/test_freepool_targeted.py tests/test_freepool_traffic.py \
    tests/test_freepool_cancel.py tests/test_freepool_background.py tests/test_freepool_sources.py \
    tests/test_freepool_candidates.py tests/test_freepool_backend.py tests/test_freepool_refresh.py
tail -n 10 "$D/REGRESSIONS.log"

if sudo -n true 2>/dev/null; then
    settings >"$D/HOST_SETTINGS.before" 2>"$D/HOST_SETTINGS.before.err" ||
        rm -f -- "$D/HOST_SETTINGS.before"
    run SNAPSHOT snapshot
    if grep -qx 'SNAPSHOT=0' "$D/status"; then
        snapshot_digest >"$D/SNAPSHOT_FILES.before"
        run CLI_SOURCES cli_sources
        if grep -qx 'CLI_SOURCES=0' "$D/status"; then cat "$D/CLI_SOURCES.log"; fi
        compare SNAPSHOT_FILES snapshot_digest | tee -a "$D/status"
    else
        echo 'CLI_SOURCES=NOT_RUN snapshot failed' | tee -a "$D/status"
    fi
    compare HOST_SETTINGS settings | tee -a "$D/status"
else
    echo 'SNAPSHOT=NOT_RUN sudo unavailable' | tee -a "$D/status"
    echo 'CLI_SOURCES=NOT_RUN sudo unavailable' | tee -a "$D/status"
    echo 'HOST_SETTINGS=UNKNOWN' | tee -a "$D/status"
fi
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `COMPILE` и `REGRESSIONS` проходят. Указать число тестов и пропусков, причину первого сбоя. Контракты должны подтвердить частичный каталог с одной свежей и одной просроченной строкой на границе 24 часов, возвращение строки после повторной публикации, исключение платной записи и `leases=null` при повреждённом кеше.
- `CLI_SOURCES=0` и `LEGACY_FIELDS=MATCH`. Указать по каждому источнику число свежих и просроченных бесплатных записей. Если свежих и просроченных одновременно нет, смешанный сценарий подтверждается контрактом. Значения описывают срок публикации и сами по себе не подтверждают пригодность маршрута.
- `SNAPSHOT_FILES`, `HOST_SETTINGS` и `HOST_FIELDS` совпадают. При `DRIFT` описать класс изменившихся полей. Публиковать только агрегаты, статусы и безопасные причины отказов. Не включать адреса, порты, ключи, имена вариантов, пути и полные журналы.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-r50-source-leases.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool source lease diagnostics')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
