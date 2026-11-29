# ThinkCentre · защитный барьер при остановке Xray на LAN-стенде

Проверить `c2c4baa0154620d6f14ac9e5d8a69af6fa0527dd` на Ubuntu 24.04 LTS amd64. Новый сценарий измеряет прямые TCP SYN на принимающем интерфейсе изолированного WAN. Проверяется защищённый клиент до отказа, во время остановки стендового Xray и после возврата. Клиент с разрешённым прямым выходом служит контрольной пробой счётчика. Замеряется время отказа запроса и восстановления. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/1a35b3a4851625318496ca7df1f095c088abfdcd/docs/handoff/artifacts/xgw-p0-lan-outage-barrier.bundle)

Проверка в одном проходе. Flash сама выполняет команды, при необходимости запрашивает доступ к терминалу или пароль и публикует один обезличенный отчёт. Сначала выполнить непривилегированные контракты, затем два LAN-сценария в отдельном systemd-юните с собственной сетью и временным `/run`. Использовать копию установленного Xray. Среда стенда и временные процессы отделены от рабочих служб. Принятый полный набор с покрытием повторять после изменения общего контракта. [Последний зелёный прогон](https://github.com/1521572-lang/xgw/blob/deb9e187d329f899275b19511da0ddbeefb21987/docs/reports/2026-11-29T092704Z_unit-ci-ubuntu2404-r2.md)

## Подготовка

Выполнить команды в одной оболочке Bash из полного клона обычным пользователем на ThinkCentre. Доступ к GitHub и установленному Xray нужен для подготовки. Каталог D хранит приватные журналы и копию стенда.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-audit.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=c2c4baa0154620d6f14ac9e5d8a69af6fa0527dd
ART=1a35b3a4851625318496ca7df1f095c088abfdcd
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p0-lan-outage-barrier.bundle" >"$D/code.bundle"
printf '%s  %s\n' 'b15b5064e94eaf979ca6b65c927c13c8a2380b93b5a415281283d10356fd01cb' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D"/{tree,tmp}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
fields() {
    local svc info
    for svc in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$svc" -p LoadState -p ActiveState -p MainPID) ||
            [[ "$info" == *LoadState=not-found* ]] || return 1
        [[ "$info" == *LoadState=* && "$info" == *ActiveState=* && "$info" == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$svc" "$info"
    done
}
fields >"$D/before" || echo HOST_BEFORE=UNKNOWN
~~~

## Контракты и изолированный LAN

~~~bash
V="$D/env/bin/python"
env_ok=0
if /usr/bin/python3 -m venv "$D/env" &&
    timeout -k 5 240 "$V" -m pip install --disable-pip-version-check 'pytest==8.4.2' &&
    "$V" -c 'import pytest; assert pytest.__version__ == "8.4.2"'; then
    env_ok=1
    echo PREP=PASS
else
    echo PREP=BLOCKED_PYTEST
fi
if (( env_ok )); then
    rc=0
    (
        cd "$D/tree"
        env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME="$D" TMPDIR="$D/tmp" \
            PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            timeout -k 5 180 "$V" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -q -rs --tb=short --junitxml="$D/contracts.xml" \
        tests/test_net.py::test_guard_is_independent_of_capture_tables_and_routing \
        tests/test_net.py::test_restore_guard_repairs_only_barrier_and_respects_policy \
        tests/test_net.py::test_restore_guard_does_not_certify_competing_write \
        tests/test_net.py::test_failed_atomic_reload_retains_previous_guard \
        tests/test_nft.py::test_guard_never_approves_flows_and_only_scopes_managed_ingress \
        tests/test_nft.py::test_guard_failure_never_falls_back_to_unguarded_capture \
        tests/test_diag.py::test_independent_barrier_diagnostic \
        tests/test_daemon.py::test_fail_closed_keeps_capture_while_xray_is_down
    ) >"$D/contracts.log" 2>&1 || rc=$?
    printf 'CONTRACTS_RC=%s\n' "$rc"
    tail -n 12 "$D/contracts.log"
fi

XRAY=${XGW_TEST_XRAY:-/opt/xgw/xray/xray}
core_ok=0
if [[ $XRAY == /* && -r $XRAY && -x $XRAY ]]; then
    XRAY=$(readlink -e -- "$XRAY")
    mkdir "$D/core"
    install -m 0700 -- "$XRAY" "$D/core/xray"
    for asset in geoip.dat geosite.dat; do
        if [[ -r $(dirname -- "$XRAY")/$asset ]]; then
            install -m 0600 -- "$(dirname -- "$XRAY")/$asset" "$D/core/$asset"
        fi
    done
    if timeout 10 "$D/core/xray" version >"$D/xray-version.txt"; then
        head -n 1 "$D/xray-version.txt"
        core_ok=1
    fi
fi

cat >"$D/lab.sh" <<'LAB'
set -euo pipefail
umask 077
cd /tmp/xgw-audit/tree
[[ $EUID == 0 ]]
/usr/bin/python3 -I -B - <<'PY'
import os
import json
import subprocess

assert os.readlink("/proc/self/ns/net") != os.readlink("/proc/1/ns/net")
assert os.path.ismount("/run")
output = subprocess.check_output(["ip", "-j", "link", "show"], text=True, timeout=5)
assert [row["ifname"] for row in json.loads(output)] == ["lo"]
print("ISOLATION=PASS", flush=True)
PY
mkdir -p -m 0755 /run/netns
temporary=$(mktemp -d /tmp/xgwlan.XXXXXXXX)
trap 'rm -rf -- "$temporary"' EXIT
export TMPDIR="$temporary" XGW_ROOT="$temporary/root"
export XGW_XRAY_BIN=/tmp/xgw-audit/core/xray
export PYTHONPATH=.:src:tests:tests/stand PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
rc=0
/tmp/xgw-audit/env/bin/python -B -P -m pytest -o addopts= -p no:cacheprovider \
    --basetemp="$temporary/p" -q -rs -s --tb=short --junitxml=/tmp/xgw-audit/lan.xml \
    tests/stand/test_stand_lan.py::test_lan_outage_keeps_protected_tcp_off_the_wan \
    tests/stand/test_stand_lan.py::test_fail_closed_then_disable_gives_direct_internet || rc=$?
if [[ -f /tmp/xgw-audit/lan.xml ]]; then
    chmod 0644 /tmp/xgw-audit/lan.xml
fi
if [[ $(ip netns list) != "" ]]; then
    echo LAB_NETNS=LEFTOVER
    exit 4
fi
echo LAB_NETNS=CLEAN
exit "$rc"
LAB

bash -n "$D/lab.sh"
ip netns list | LC_ALL=C sort >"$D/netns.before"
if (( env_ok && core_ok )); then
    unit="xgw-lan-guard-$(basename "$D" | cut -d. -f2)"
    unit_args=(--quiet --wait --pipe --collect --unit="$unit"
        --property=RuntimeMaxSec=8min --property=PrivateNetwork=yes --property=PrivateTmp=yes
        --property=PrivateDevices=yes --property=NoNewPrivileges=yes
        --property=ProtectHome=tmpfs --property=ProtectSystem=strict
        --property=TemporaryFileSystem=/run:mode=0755
        --property='InaccessiblePaths=-/etc/xgw -/var/lib/xgw -/opt/xgw'
        --property="BindPaths=$D:/tmp/xgw-audit" --property=ReadWritePaths=/tmp/xgw-audit
        --working-directory=/tmp/xgw-audit/tree /usr/bin/env -i
        PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME=/tmp/xgw-audit
        /bin/bash /tmp/xgw-audit/lab.sh
    )
    rc=0
    LC_ALL=C sudo -n systemd-run "${unit_args[@]}" >"$D/lan.log" 2>&1 || rc=$?
    if (( rc != 0 )) && grep -q '^sudo: a password is required$' "$D/lan.log"; then
        echo LAN=BLOCKED_SUDO_PASSWORD
    else
        printf 'LAN_RC=%s\n' "$rc"
        tail -n 28 "$D/lan.log"
    fi
else
    echo LAN=BLOCKED_ENV_OR_XRAY
fi
~~~

При `LAN=BLOCKED_SUDO_PASSWORD` запросить пароль в окне. Если доступ получен, один раз выполнить `sudo systemd-run "${unit_args[@]}" >"$D/lan.log" 2>&1` и записать код выхода. После запуска сверить состояние хоста.

~~~bash
if fields >"$D/after" && [[ -s $D/before ]] && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
ip netns list | LC_ALL=C sort >"$D/netns.after"
if cmp -s "$D/netns.before" "$D/netns.after"; then
    echo HOST_NETNS=MATCH
else
    echo HOST_NETNS=DRIFT
fi
if [[ -n ${unit:-} ]]; then
    if systemctl is-active --quiet "$unit.service"; then echo UNIT_ACTIVE; else echo UNIT_INACTIVE; fi
fi
~~~

## Критерии и отчёт

- Контракты — 10 прошедших. LAN — два прошедших по JUnit, `ISOLATION=PASS`, `LAB_NETNS=CLEAN`. Пропуск либо отсутствие установленного Xray указать как отдельный исход. Если настройка настоящего ядра не принята стендом, привести версию и первый обезличенный отказ.
- В `WAN_CONTROL` число `protected_syns` равно нулю. `allowed_syns_before_outage` и `allowed_syns_during_outage` больше нуля. Защищённый запрос проходит через Xray до сбоя и после его возврата. Привести `blocked_request_s` и `proxy_restore_s` как фактические замеры. Падение проверки нельзя трактовать по одному времени ответа клиента.
- Сверить `HOST_FIELDS`, `HOST_NETNS` и завершение юнита. Указать SHA кандидата, SHA-256 бандла, версии и исход каждой фазы. Публиковать только агрегаты и первый обезличенный отказ. Другие конфликты маршрутизации учитываются отдельным критерием в дорожной карте.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p0-lan-outage-barrier.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P0 LAN outage barrier')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
