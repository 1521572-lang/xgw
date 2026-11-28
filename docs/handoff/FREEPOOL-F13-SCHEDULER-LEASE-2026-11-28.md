# ThinkCentre · срок записи каталога в очереди FreePool

Ubuntu 24.04 LTS amd64. Кандидат `2ee47c86f2fa590d61ccfb377060115d52693f07`, контроль `a029af9`. Перестановка одинаковых адресов сохранила состав очереди, но на штатной квоте обе версии дали 4 разных IPv4 и порта. Следующая проверка касается срока отдельных записей. Просроченная запись GitHub без приоритета поиска больше не занимает очередь. Срок определяется на начало планирования по последней публикации этой записи. [Отчёт очереди R50](https://github.com/1521572-lang/xgw/blob/81238afb64f4de93a117e65d030db62418aa0270/docs/reports/2026-11-28T150009Z_freepool-r50-check-order.md)

Flash сама выполняет команды и публикует результат при любом исходе. При отсутствии терминала или sudo запросить доступ и выполнить доступные этапы. Сетевые пробы и установки не требуются. Sudo используется для чтения ограниченного набора файлов. Службы и настройки контролируются до и после. Оба кандидата читают отдельные копии одного снимка. Второй сценарий задаёт время только в тестовом планировщике.

## Команды

Запустить из полного клона XGW обычным пользователем. Если pytest находится в отдельном окружении, задать абсолютный путь `XGW_TEST_PYTHON`. Журналы остаются в `PRIVATE_ARTIFACTS`. Копии конфигурации, кеша и идентификаторов удаляются по завершении блока.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=2ee47c86f2fa590d61ccfb377060115d52693f07
CONTROL=a029af95ffd35319664ecb91b360bd8ff0a6d9a3
HANDOFF=b63493cd317d399aa14c53c9877dddb6e8a021cd
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-f13-scheduler-lease.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '0d1d8d95ddde4bf40d73aca6214d508e73391b39756dc0108d1be74ecf583785' "$D/code.bundle" | sha256sum --check --status -
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]

mkdir "$D/tree" "$D/control" "$D/tmp" "$D/snapshot"
trap 'rm -r -- "$D/snapshot"' EXIT
git -C "$REPO" archive "$CODE" src tests packaging docs/helpers pyproject.toml config.example.toml |
    tar -x -C "$D/tree"
git -C "$REPO" archive "$CONTROL" src | tar -x -C "$D/control"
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
            if name == files[0]:
                raise
            continue
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > 64 * 1024 * 1024:
            raise ValueError(f"unexpected snapshot file: {name}")
        archive.add(path, arcname=name, recursive=False)
PY
    tar --extract --no-same-owner --no-same-permissions -C "$D/snapshot"
}

replay() {
    local engine now
    now=$(date +%s)
    cat >"$D/lease-replay.py" <<'PY'
import json
import sys
from pathlib import Path

from xgw.config import load
from xgw.freepool.pool import FreePool
from xgw.freepool.providers import LIST_PROVIDERS
from xgw.freepool.store import SOURCE_LEASE
from xgw.paths import Paths

paths = Paths(Path(sys.argv[1]))
cfg, _ = load(paths.config_file)
current = int(sys.argv[2])
cases = {}
for label, frozen in (("CURRENT", current), ("AGED", current + SOURCE_LEASE + 1)):
    worker = FreePool(cfg, paths, clock=lambda: frozen)
    fresh_by_id = {
        v.variant_id: fresh
        for provider in cfg.free_pool.providers if provider in LIST_PROVIDERS
        for v, fresh in worker.store.catalog(provider, frozen)
    }
    ready = {"fresh": [], "stale": [], "other": []}
    for variant in worker.next_checks(None):
        key = variant.variant_id
        if variant.provider in LIST_PROVIDERS:
            ready["fresh" if fresh_by_id[key] else "stale"].append(key)
        else:
            ready["other"].append(key)
    cases[label] = ready
print(json.dumps(cases))
PY
    for engine in control tree; do
        mkdir "$D/snapshot/$engine" || return
        cp -a "$D/snapshot/etc" "$D/snapshot/$engine/" || return
        if [[ -d "$D/snapshot/var" ]]; then
            cp -a "$D/snapshot/var" "$D/snapshot/$engine/" || return
        fi
        PYTHONPATH="$D/$engine/src" timeout -k 2 35 "$TEST_PY" -B -P \
            "$D/lease-replay.py" "$D/snapshot/$engine" "$now" \
            >"$D/snapshot/$engine.json" || return
    done
    timeout -k 2 10 "$TEST_PY" -I -B - "$D/snapshot" <<'PY'
import json
import sys
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
before = json.loads((root / "control.json").read_text())
after = json.loads((root / "tree.json").read_text())
for case in ("CURRENT", "AGED"):
    old, new = before[case], after[case]
    assert Counter(old["fresh"]) == Counter(new["fresh"])
    assert old["other"] == new["other"]
    assert Counter(new["stale"]) <= Counter(old["stale"])
    print(f"{case} FRESH={len(new['fresh'])} OTHER={len(new['other'])} "
          f"STALE_BEFORE={len(old['stale'])} STALE_AFTER={len(new['stale'])} "
          f"SKIPPED={len(old['stale']) - len(new['stale'])}")
print("REPLAY_INVARIANTS=MATCH")
PY
}

fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
run COMPILE timeout -k 2 60 "$TEST_PY" -B -P -m compileall -q src/xgw/freepool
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
        run REPLAY replay
        if grep -qx 'REPLAY=0' "$D/status"; then cat "$D/REPLAY.log"; fi
    else
        echo 'REPLAY=NOT_RUN snapshot failed' | tee -a "$D/status"
    fi
    compare HOST_SETTINGS settings | tee -a "$D/status"
else
    echo 'SNAPSHOT=NOT_RUN sudo unavailable' | tee -a "$D/status"
    echo 'REPLAY=NOT_RUN sudo unavailable' | tee -a "$D/status"
    echo 'HOST_SETTINGS=UNKNOWN' | tee -a "$D/status"
fi
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `COMPILE`, `REGRESSIONS` и `SNAPSHOT` проходят. Указать число пройденных и пропущенных тестов, причину первого сбоя и SHA обеих ревизий.
- Сценарии `test_catalog_lease_follows_each_variant_when_an_update_is_incomplete` и `test_list_scheduler_skips_expired_exploration_and_probes_priority_variants` подтверждают границу в 24 часа, сохранение свежей записи в частичном каталоге, возврат после повторной публикации, приоритет срочной, действующей, ручной и восстанавливаемой проверки, а также отсутствие попытки для просроченной фоновой записи.
- `REPLAY_INVARIANTS=MATCH`. Привести агрегаты `CURRENT` и `AGED`. Состав свежих записей и порядок среди других источников совпадают. Ушедшие из очереди записи относятся к просроченным спискам GitHub. При `SKIPPED=0` в сценарии `CURRENT` на текущем снимке выгода не измерена. При `SKIPPED>0` в `AGED` показать число снятых фоновых вариантов в смоделированном старении. Счётчики относятся к планированию. Фактическое время, трафик и состояние текущей очереди демона этим проходом не измеряются.
- `HOST_SETTINGS` и `HOST_FIELDS` совпадают. При `DRIFT` записать класс изменившегося поля и наблюдавшуюся причину, если она известна. В журналы публикации не включать адреса, порты, ключи, идентификаторы, пути, конфигурацию и полные ошибки с приватными значениями.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-f13-scheduler-lease.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool scheduler lease')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
