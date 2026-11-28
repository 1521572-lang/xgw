# ThinkCentre · порядок фоновых проверок FreePool

Ubuntu 24.04 LTS amd64. Кандидат `a029af95ffd35319664ecb91b360bd8ff0a6d9a3`. На случайной выборке полная проба отказала у всех 24 вариантов. Модель раннего фильтра выиграла 132 213 мс, а выборка без успешных проб не позволяет оценить пропуск рабочего варианта. Откладываем правило раннего отказа. Новая очередь внутри той же группы регионального приоритета ставит разные IPv4 и порты Xray/TCP из списков GitHub перед повторными вариантами тех же адресов. Квоты, сроки повторов и сетевые пробы прежние. [Отчёт выборки](https://github.com/1521572-lang/xgw/blob/284137e0a8ffe4d2cff8f6b3a4870b7810e643a0/docs/reports/2026-11-28T141813Z_freepool-r50-catalog-tcp.md)

Flash сама запускает готовые команды. При отсутствии терминала или sudo запросить доступ, выполнить доступные фазы и сообщить фактический исход. Сравнение очередей выполняется на закрытой копии данных. Штатное приложение не обновляется. Команды не запускают сетевые пробы Xray, перехват трафика или действия над службами. Sudo используется для чтения ограниченного набора файлов.

## Команды

Запустить из полного клона XGW обычным пользователем. Если pytest в отдельном окружении, передать абсолютный путь через `XGW_TEST_PYTHON`. Журналы остаются в каталоге `PRIVATE_ARTIFACTS`. Приватный снимок с конфигурацией удаляется при завершении блока.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=a029af95ffd35319664ecb91b360bd8ff0a6d9a3
HANDOFF=b73241aa7b0357c7dc8678f8af62e0671c929c9f
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-r50-check-order.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '7c0e9d91fb92209117520dc2b3bbb9f1527e537526b2eebdcee4ea6103dee3d3' "$D/code.bundle" | sha256sum --check --status -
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
    timeout -k 2 35 "$TEST_PY" -B -P - "$D/snapshot" <<'PY'
import sys
import time
from collections import Counter
from pathlib import Path

from xgw.config import load
from xgw.freepool.models import Backend
from xgw.freepool.pool import FreePool
from xgw.freepool.providers import LIST_PROVIDERS
from xgw.paths import Paths

paths = Paths(root=Path(sys.argv[1]))
cfg, warnings = load(paths.config_file)
now = time.time()
worker = FreePool(cfg, paths, clock=lambda: now)
old = worker.next_checks(None, spread_exploration=False)
new = worker.next_checks(None)
assert Counter(v.variant_id for v in old) == Counter(v.variant_id for v in new)
print("READY_SET=MATCH")
quota = cfg.free_pool.list_checks_per_step
old_lists = [v for v in old if v.provider in LIST_PROVIDERS]
new_lists = [v for v in new if v.provider in LIST_PROVIDERS]
print(f"CONFIG_WARNINGS={len(warnings)} READY_TOTAL={len(old)} READY_LIST={len(old_lists)}")
print(f"CONFIGURED_LIST_QUOTA={quota}")

def metric(items, limit):
    pairs = [
        (v.address, v.port) for v in items[:limit]
        if v.backend == Backend.XRAY and v.transport == "tcp" and v.address and not v.host
    ]
    return len(pairs), len(set(pairs))

all_tcp, all_distinct = metric(old_lists, len(old_lists))
print(f"READY_LITERAL_TCP={all_tcp} READY_DISTINCT_ENDPOINTS={all_distinct}")
for limit in sorted({quota, 2, 4, 8, 16}):
    old_count, old_distinct = metric(old_lists, limit)
    new_count, new_distinct = metric(new_lists, limit)
    assert new_distinct >= old_distinct
    print(f"LIMIT={limit} OLD_TCP={old_count} NEW_TCP={new_count} "
          f"OLD_DISTINCT={old_distinct} NEW_DISTINCT={new_distinct} "
          f"DELTA={new_distinct - old_distinct}")
PY
}

fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
run COMPILE timeout -k 2 60 "$TEST_PY" -B -P -m compileall -q src/xgw/freepool
run REGRESSIONS timeout -k 4 240 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool.py tests/test_freepool_targeted.py tests/test_freepool_traffic.py \
    tests/test_freepool_cancel.py tests/test_freepool_background.py tests/test_freepool_sources.py \
    tests/test_freepool_candidates.py tests/test_freepool_backend.py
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

- `COMPILE` и `REGRESSIONS` проходят. Указать число тестов, пропуски и причину первого отказа. Отдельно отметить оба сценария `test_list_exploration_`: разные источники с одним IPv4 и портом, другой порт, отложенный вариант на следующем шаге, остаток квоты, приоритеты срочного, действующего, ручного и восстанавливаемого варианта, приоритет региона.
- `REPLAY` завершается с `READY_SET=MATCH`. Указать размер очереди, количество адресов и портов в старой и новой очередях на штатной квоте и при лимитах 2, 4, 8 и 16. Значение `DELTA=0` означает отсутствие измеренного прироста на данном срезе. При нулевой квоте или пустой готовой очереди эффект на живой конфигурации остаётся открытым. Скопированные настройки и возраст проб учитываются. Порядок рассмотрения здесь моделируется без реального расхода сетевого бюджета и без текущих флагов срочности, ручного запроса и участников демона. Эти ветки покрываются контрактами.
- `HOST_FIELDS` и `HOST_SETTINGS` совпадают. При `DRIFT` указать класс изменившегося поля и наблюдавшуюся причину, если она известна. Не публиковать приватные значения, адреса, порты, ключи, пути, имена вариантов и полные журналы.
- Достаточно одного сравнения на одном снимке. При техническом блокере указать недоступную фазу. Выигрыш во времени и доля рабочих серверов в этом задании не измеряются.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-r50-check-order.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool queue comparison')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
