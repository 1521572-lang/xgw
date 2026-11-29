# ThinkCentre · P0 · диагностика сторонних правил маршрутизации

Проверить `e3c00e01eaf7f2531a036a915fd9208284a8dc87` на ThinkCentre с Ubuntu 24.04 LTS. Диагностика учитывает сторонние lookup с равным приоритетом, разрешённые переходы goto за проверяемую границу и неполные результаты чтения. На реальном шлюзе выполняется только чтение. Путь пакета через стороннее правило остаётся отдельной проверкой. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/0127acdcf64de1f0c320b569db666085a7445b04/docs/handoff/artifacts/xgw-p0-routing-diagnostics.bundle) · [Порядок правил iproute2](https://man7.org/linux/man-pages/man8/ip-rule.8.html)

Flash сама выполняет все доступные фазы и публикует обезличенный Markdown-отчёт при любом исходе. Запросить доступ к терминалу при необходимости. Единственная возможная команда с sudo читает из настроек два номера таблиц. Сначала выполнить её через sudo -n. Если для этой команды требуется пароль, запросить его в окне. Тесты используют подставной вывод ip. Рабочие правила, сеть, установку и службы не менять.

## Подготовка, контракты и снимок

Выполнять из полного клона в Bash. Нужны системный Python 3.12, pytest и iproute2. Если pytest установлен в отдельной среде, заранее задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-rule-diag.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=e3c00e01eaf7f2531a036a915fd9208284a8dc87
ART=0127acdcf64de1f0c320b569db666085a7445b04
PREV=6cdf684cfce2b024c52a6bcc62acd7842c591f31
COMMON=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p0-routing-diagnostics.bundle" >"$D/code.bundle"
printf '%s  %s\n' '846e70758ddfe1b06f9cb83a7d423e4b4c19c6532d3c07cdc860c4d9ae2c5ef8' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$COMMON^{commit}" || git -C "$REPO" fetch --no-tags origin "$COMMON"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
[[ $(git -C "$REPO" rev-parse "$CODE^") == "$PREV" ]]
mkdir "$D"/{tree,previous,home}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
git -C "$REPO" archive "$PREV" src | tar -xf - -C "$D/previous"

host_fields() {
    local svc info
    for svc in xgw.service xgw-panel-read.service xgw-xray.service xgw-singbox.service \
               xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$svc" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$svc" "$info"
    done
}
before=0
host_fields >"$D/before" && before=1
ip -Version
snapshot() {
    local family
    for family in 4 6; do
        if ! timeout 8 ip "-$family" -j rule show >"$D/$1-$family.json" 2>"$D/$1-$family.log"; then
            echo "$1 IPv$family=UNREADABLE"
        fi
    done
}
snapshot before

contracts=0
(
    cd "$D/tree"
    env HOME="$D/home" XGW_ROOT="$D/test-root" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 10s 16m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
        tests/test_net.py tests/test_diag.py tests/test_netcheck.py tests/test_tailscale.py \
        tests/test_tailscale_t2.py tests/test_install.py
) >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 18 "$D/contracts.log"
~~~

## Сравнение диагностики на снимке

Для сопоставления нужен один и тот же JSON правил для обеих ревизий. Из рабочего конфига взять только два номера таблиц. Файлы с полными правилами и журнал чтения оставить в приватном каталоге.

~~~bash
read_tables='import tomllib
with open("/etc/xgw/config.toml", "rb") as stream:
    capture = tomllib.load(stream).get("capture", {})
tables = (capture.get("route_table", 100), capture.get("tun_route_table", 101))
assert all(type(item) is int and item > 0 for item in tables)
print(*tables)'
table_rc=0
if [[ -r /etc/xgw/config.toml ]]; then
    "$PY" -I -B -c "$read_tables" >"$D/tables" 2>"$D/tables.log" || table_rc=$?
elif [[ ${XGW_INTERACTIVE_SUDO:-0} == 1 ]]; then
    LC_ALL=C sudo "$PY" -I -B -c "$read_tables" >"$D/tables" 2>"$D/tables.log" || table_rc=$?
else
    LC_ALL=C sudo -n "$PY" -I -B -c "$read_tables" >"$D/tables" 2>"$D/tables.log" || table_rc=$?
fi
printf 'READ_TABLES_RC=%s\n' "$table_rc"

if (( table_rc == 0 )); then
    for tree in previous tree; do
        scan_rc=0
        "$PY" -I -B - "$D" "$tree" <<'PYTHON' || scan_rc=$?
import json
import sys
from pathlib import Path

root, revision = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(root / revision / "src"))
from xgw.net import cmd, iprule

tables = tuple(map(int, (root / "tables").read_text(encoding="ascii").split()))
for family in (4, 6):
    path = root / f"before-{family}.json"
    snapshot = path.read_text(encoding="utf-8")
    if not snapshot.strip():
        print(revision, f"IPv{family}", "UNREADABLE")
        continue
    expected = ["ip", *(["-6"] if family == 6 else []), "-j", "rule", "show"]

    def runner(argv):
        assert list(argv) == expected, "unexpected command"
        return snapshot

    try:
        rules = iprule.early(runner, family, tables)
        print(revision, f"IPv{family}", "READ_OK", json.dumps({"candidates": len(rules)}))
    except cmd.CommandError:
        print(revision, f"IPv{family}", "UNKNOWN")
PYTHON
        printf '%s_SNAPSHOT_RC=%s\n' "$tree" "$scan_rc"
    done
else
    echo LIVE_CLASSIFICATION=BLOCKED_CONFIG_ACCESS
fi
snapshot after
for family in 4 6; do
    if [[ -s $D/before-$family.json && -s $D/after-$family.json ]] &&
       cmp -s "$D/before-$family.json" "$D/after-$family.json"; then
        printf 'IPv%s_RULES=MATCH\n' "$family"
    else
        printf 'IPv%s_RULES=DRIFT_OR_UNKNOWN\n' "$family"
    fi
done
if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

Если после sudo -n требуется пароль и доступ подтверждён, задать XGW_INTERACTIVE_SUDO=1 и повторить только блок сравнения. Пароль вводить в запросе sudo. IPv6-снимок показывает только формат и список правил ядра. Через WAN IPv6 на этой машине отсутствует.

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA карты, кандидата и бандла, Ubuntu, Python, pytest, iproute2. |
| CONTRACTS | Код выхода, длительность и числа passed/failed/skipped. Отдельно указать равный приоритет, разрешённый goto, ошибочный JSON и одновременное предупреждение с частичным отказом чтения. |
| LIVE_CLASSIFICATION | Для прежней и новой версии по каждому доступному семейству указать READ_OK или UNKNOWN и число кандидатов. Совпадение нулей допустимо. Связь кандидата с маршрутом конкретного пакета из снимка не выводить. |
| HOST_FIELDS | Совпадение снимков правил и состояния служб. Если источники недоступны, указать какой этап завершился с ошибкой. |

При любом исходе опубликовать один отчёт. Оставить на машине полные правила, IP, имена интерфейсов, номера рабочих таблиц, PID, XML и сырые журналы. Для публикации достаточно агрегатов и обезличенной первой ошибки.

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python, pytest и iproute2, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p0-routing-diagnostics.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P0 routing diagnostics')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
