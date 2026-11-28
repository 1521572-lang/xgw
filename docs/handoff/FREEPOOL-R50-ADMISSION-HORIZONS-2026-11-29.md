# ThinkCentre · сроки допуска и восстановление очереди FreePool

Ubuntu 24.04 LTS amd64. Кандидат `0f924eec96572dfd16bcc89052c5cee50466ec39`. Сборщик M3 принят под systemd. Следующий независимый этап R50 проверяет, сколько выходов из уже допускаемых сохранят пригодность к началу согласованного окна без новых проверок, и восстанавливается ли очередь после невалидной даты проверки. Это оценка срока сохранённых подтверждений. Фактический HTTPS, живость выхода и сутки M3 учитываются отдельно. [Отчёт сборщика M3](https://github.com/1521572-lang/xgw/blob/b25a49d2da1cb55bbeba2986b4c84209143232f3/docs/reports/2026-11-28T205151Z_freepool-m3-monitor-systemd.md) · [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/87aef116ea16fbda5a98eb62bb0c19aed04f8e70/docs/handoff/artifacts/xgw-freepool-r50-admission-horizons.bundle)

Flash сама выполняет команды и публикует один обезличенный отчёт при любом исходе. За один проход проверить контракты допуска, каталога, очереди и панели, затем снять четыре агрегированных среза рабочего кеша в течение 15 минут. Оба этапа используют одну ревизию. Снимки выполняются без новых сетевых проб, смены настроек и перезапуска. Если терминал или sudo недоступны, запросить доступ и завершить доступные группы. Живой LAN-пилот выполнять только в уже согласованном окне по [ранее опубликованному ТЗ](FREEPOOL-M3-LAN-PROOF-2026-11-28.md#b-согласованная-проба-одного-клиента).

## Команды

Запустить из полного клона обычным пользователем. При отдельном окружении pytest задать абсолютный `XGW_TEST_PYTHON`. `PRIVATE_ARTIFACTS` указывает на закрытые журналы. Копия кеша удаляется после каждого чтения.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=0f924eec96572dfd16bcc89052c5cee50466ec39
HANDOFF=87aef116ea16fbda5a98eb62bb0c19aed04f8e70
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-r50-admission-horizons.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' 'f14e434689c3f8d463280a0b018f96c7eaa19c8b2d4c837d1e250572d023910f' "$D/code.bundle" | sha256sum --check --status -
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

snapshot() {
    local target=$1
    sudo -n /usr/bin/timeout -k 2 20 /usr/bin/python3 -I -B - <<'PY' |
import os
import stat
import sys
import tarfile
from pathlib import Path

cache = "var/lib/xgw/freepool"
required = ("etc/xgw/config.toml", f"{cache}/candidates.json")
optional = ("etc/xgw/panel.json", "run/xgw/status.json",
            *(f"{cache}/snapshots/{source}.json" for source in
              ("igareck", "mahdibland", "vpngate", "vpnbook")))
total = 0
with tarfile.open(fileobj=sys.stdout.buffer, mode="w|") as archive:
    for name in (*required, *optional):
        try:
            fd = os.open(Path("/") / name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            if name in required:
                raise
            continue
        with os.fdopen(fd, "rb") as file:
            meta = os.fstat(file.fileno())
            total += meta.st_size
            if not stat.S_ISREG(meta.st_mode) or total > 64 * 1024 * 1024:
                raise ValueError("unexpected cache file")
            info = tarfile.TarInfo(name)
            info.size = meta.st_size
            info.mode = 0o600
            archive.addfile(info, file)
PY
    tar --extract --no-same-owner --no-same-permissions -C "$target"
}

audit_sample() (
    local target rc=0
    target=$(mktemp -d "$D/cache.XXXXXXXX") || return 1
    trap 'rm -r -- "$target"' EXIT
    snapshot "$target" || return 1
    local -a candidate=(env "XGW_ROOT=$target" timeout -k 2 20 "$TEST_PY" -B -P
                        -m xgw pool candidates --json)
    local -a horizons=(--horizon-minutes 5 --horizon-minutes 15 --horizon-minutes 30
                       --horizon-minutes 60 --horizon-minutes 181)
    "${candidate[@]}" >"$target/baseline.json" || return 1
    "${candidate[@]}" "${horizons[@]}" --pilot >"$target/expanded.json" || return 1
    "${candidate[@]}" "${horizons[@]}" --region EU >"$target/strict.json" || return 1
    timeout -k 2 15 "$TEST_PY" -I -B - "$target" "$1" <<'PY' || rc=$?
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
stats = {kind: json.loads((root / f"{kind}.json").read_bytes())
         for kind in ("baseline", "expanded", "strict")}
allowed = {"stale_check", "catalog_stale", "credentials_expired", "region_evidence_expired"}
base = stats["baseline"]
current = stats["expanded"]
strict = stats["strict"]
pilot = current.pop("pilot")
forecast = current.pop("admission_horizons")
strict_forecast = strict.pop("admission_horizons")
assert current.keys() == base.keys()
assert current["found"] == base["found"]
assert current["mode"] == base["mode"] and current["region_policy"] == base["region_policy"]
assert current["regions"] == base["regions"]
assert strict["region_policy"] == "strict" and strict["regions"] == ["EU"]
assert current["eligible"] == pilot["cached_eligible"]
assert pilot["reason"] in {
    "ready_for_device", "no_cached_candidate", "status_unavailable", "status_stale",
    "pool_status_unavailable", "observe_required", "pool_route_present",
    "lan_unconfigured", "standalone_active", "capture_unready", "xray_unready",
}
assert pilot["ready_for_device"] == (pilot["reason"] == "ready_for_device")
for row, projection in ((current, forecast), (strict, strict_forecast)):
    assert type(row["found"]) is int and type(row["eligible"]) is int
    assert 0 <= row["eligible"] <= row["found"]
    assert sum(row["by_reason"].values()) == row["found"]
    assert [entry["minutes"] for entry in projection] == [5, 15, 30, 60, 181]
    previous = row["eligible"]
    for entry in projection:
        losses = entry["lost_by_reason"]
        assert set(losses) <= allowed
        assert all(type(count) is int and count > 0 for count in losses.values())
        assert type(entry["eligible"]) is int and 0 <= entry["eligible"] <= previous
        assert entry["eligible"] + sum(losses.values()) == row["eligible"]
        previous = entry["eligible"]
    assert projection[-1]["eligible"] == 0
drift = base["eligible"] != current["eligible"] or base["by_reason"] != current["by_reason"]
print(json.dumps({"elapsed_s": int(sys.argv[2]), "found": current["found"],
                  "configured_eligible": current["eligible"], "configured": forecast,
                  "strict_eu_eligible": strict["eligible"], "strict_eu": strict_forecast,
                  "pilot": pilot["reason"], "read_boundary_changed": drift}, sort_keys=True))
PY
    return "$rc"
)

series() {
    local start=$SECONDS tick rc
    local failed=0
    for tick in 0 300 600 900; do
        local wait=$((start + tick - SECONDS))
        if (( wait > 0 )); then sleep "$wait"; fi
        rc=0
        audit_sample "$((SECONDS - start))" >"$D/cache-$tick.log" 2>&1 || rc=$?
        printf 'CACHE_%s=%s\n' "$tick" "$rc"
        if [[ $rc == 0 ]]; then
            cat "$D/cache-$tick.log"
        else
            failed=1
        fi
    done
    return "$failed"
}

run CONTRACTS timeout -k 4 300 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool_candidates.py tests/test_freepool_traffic.py tests/test_freepool.py \
    tests/test_freepool_sources.py tests/test_freepool_refresh.py \
    tests/test_freepool_backend.py tests/test_freepool_cancel.py tests/test_freepool_stats.py
tail -n 14 "$D/CONTRACTS.log"
fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
if sudo -n true 2>/dev/null; then
    settings >"$D/HOST_SETTINGS.before" 2>"$D/HOST_SETTINGS.before.err" ||
        rm -f -- "$D/HOST_SETTINGS.before"
    run CACHE_SERIES series
    cat "$D/CACHE_SERIES.log"
    compare HOST_SETTINGS settings | tee -a "$D/status"
else
    echo 'CACHE_SERIES=NOT_RUN sudo unavailable' | tee -a "$D/status"
fi
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `CONTRACTS=0`. Отдельно назвать число тестов и пропуски. В контрактах должны быть проверены срок строки из частичного каталога, граница срока учётных данных, срок страны выхода и давность пробы. Для пяти невалидных дат должны пройти отказ допуска, постановка на немедленную перепроверку, сохранение ручного выбора и допуск после свежей пробы.
- `CACHE_SERIES=0`, четыре успешных среза за 15 минут. Для каждой политики указать текущее число, прогноз на 5, 15, 30, 60 и 181 минуту и причины потерь. Случай нулевого исходного допуска записать отдельно как отсутствие кандидатов в конкретном срезе. Это технический результат среза, а устойчивость положительного допуска в нём не измерена.
- В каждом срезе прогноз должен убывать или сохраняться, а итог с причинами обязан сходиться. Каждый срез берёт новую копию рабочего кеша, поэтому текущий допуск между срезами может измениться в обе стороны. При `read_boundary_changed=true` основное и расширенное чтение пришлись на разные границы срока внутри одного снимка. Отметить это отдельно и приводить прогноз рядом с его собственным текущим числом.
- `HOST_SETTINGS=MATCH` и `HOST_FIELDS=MATCH`. Сохранять логи и закрытые данные только на ThinkCentre. Публиковать только агрегаты, длительности, коды причин и версии. Если фаза не прошла, указать первое расхождение обезличенно. Сутки M3 сохраняют прежнее условие допуска. [Условия M3](FREEPOOL-M3-DIARY-2026-11-26.md#2-готовность-и-наблюдение)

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-r50-admission-horizons.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre R50 admission horizons')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
