# ThinkCentre · XGW-202 · маршрут DNS при смене WAN и остановке Xray

Проверить DNS защищённого клиента на изолированном шлюзе. Сначала запросы проходят через Xray на IPv4-only и dual-stack. Затем маршруты стенда переключаются на вторую WAN-пару, тестовый Xray останавливается и запускается заново. Счётчики на удалённом конце отличают трафик через Xray от UDP-запросов напрямую. Для клиента с явно разрешённым прямым выходом проверяется доступность прямого резолвера во время остановки. [Отчёт о предыдущей фазе A/AAAA](https://github.com/1521572-lang/xgw/blob/9299db5c5ffe28d1edb45d5909fe6117f1d51e62/docs/reports/2026-12-02T133804Z_p2-dns-query-strategy.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `cfaf24b960a99cc3a0613fd36bfef1c229b2cd8d` |
| Родитель | `f7e231fc8cff3e38c94da238faba976667414e5d` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/dns-wan-route-20261202` |
| SHA-256 бандла | `20fb6cf2ca9a171a0af18bebaa192d1516b5a8721997ef316dc10e36a07ca24a` |

[Бандл кандидата](artifacts/xgw-p2-dns-wan-route.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS amd64. Xray 26.10.21 запускается из закреплённого архива во временных сетевых пространствах. Сетевые интерфейсы, маршруты и nftables стенда находятся внутри этих пространств. Для фазы DNS_ROUTE требуются `sudo`, `ip` и `nft`. Рабочий шлюз используется для чтения снимков служб. Для автозапуска нужна регистрация рецептуры изолированного привилегированного стенда на ThinkCentre.

## 1. Закрепить дерево кандидата

Запустить в Bash из имеющегося полного клона XGW. При отказе PIN опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgwdns.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
card=docs/handoff/P2-DNS-WAN-ROUTE-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H FETCH_HEAD -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p2-dns-wan-route.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 20fb6cf2ca9a171a0af18bebaa192d1516b5a8721997ef316dc10e36a07ca24a "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/dns-wan-route-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = cfaf24b960a99cc3a0613fd36bfef1c229b2cd8d
test "$PARENT" = f7e231fc8cff3e38c94da238faba976667414e5d
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы в одном сеансе

Укажи абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. При наличии локального ZIP укажи путь в `XGW_XRAY_26_10_21_ZIP`. При отказе одной фазы выполни остальные доступные фазы и сохрани их коды.

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
snapshot() {
    local slots
    slots=$(systemctl list-units --plain --no-legend --state=active 'xgw-singbox*.service' |
            awk '{print $1}' | sort) || return 1
    systemctl show -p Id -p LoadState -p ActiveState -p SubState -p InvocationID \
        -p ExecMainStartTimestampMonotonic -p NRestarts \
        xgw.service xgw-xray.service $slots
}
host_before=0
snapshot >"$D/before" || host_before=$?

phase() {
    local label=$1 checkout=$2 limit=$3 rc=0
    shift 3
    mkdir -p "$D/$label"/{home,tmp,run}
    (
        cd "$checkout"
        env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$D/$label/home" \
            TMPDIR="$D/$label/tmp" XDG_RUNTIME_DIR="$D/$label/run" XGW_ROOT="$D/$label/xgw" \
            PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 10s "$limit" "$@"
    ) >"$D/$label/log" 2>&1 || rc=$?
    printf '%s_RC=%d\n' "$label" "$rc"
    printf '%s\n' "$rc" >"$D/$label/return-code"
}
pytest_run=( "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs )
phase CONTRACTS "$TREE" 8m "${pytest_run[@]}" --junitxml="$D/contracts.xml" \
    tests/test_config.py tests/test_generator.py

stand_dns() {
    local archive="$D/Xray-linux-64.zip" assets="$D/xray" rc=0
    if ! command -v ip >/dev/null || ! command -v nft >/dev/null ||
       ! command -v sudo >/dev/null; then
        echo DNS_ROUTE=BLOCKED_DEPENDENCY
        return
    fi
    if [[ -n "${XGW_XRAY_26_10_21_ZIP:-}" ]]; then
        cp -- "$XGW_XRAY_26_10_21_ZIP" "$archive" || { echo DNS_ROUTE=BLOCKED_ACCESS; return; }
    elif ! command -v curl >/dev/null ||
         ! curl --fail --location --silent --show-error --max-time 120 \
             'https://github.com/XTLS/Xray-core/releases/download/v26.10.21/Xray-linux-64.zip' \
             --output "$archive"; then
        echo DNS_ROUTE=BLOCKED_DEPENDENCY
        return
    fi
    if ! printf '%s  %s\n' \
        0eec3ed4163c273d8c8bf821f7d219e257921cf584aa3fb970715e458e631978 \
        "$archive" | sha256sum -c -; then
        echo DNS_ROUTE=FAIL_ARCHIVE_PIN
        return
    fi
    if ! "$PY" -B -P - "$archive" "$assets" <<'PY'
from pathlib import Path
import sys
import zipfile

archive, assets = map(Path, sys.argv[1:])
assets.mkdir(mode=0o700)
with zipfile.ZipFile(archive) as source:
    for name in ("xray", "geoip.dat", "geosite.dat"):
        (assets / name).write_bytes(source.read(name))
(assets / "xray").chmod(0o700)
PY
    then
        echo DNS_ROUTE=BLOCKED_ACCESS
        return
    fi
    "$assets/xray" version >"$D/xray-version" || { echo DNS_ROUTE=BLOCKED_DEPENDENCY; return; }
    head -n 1 "$D/xray-version"
    (
        cd "$TREE"
        LC_ALL=C sudo -n -- /usr/bin/timeout -k 15s 6m /usr/bin/env -i \
            PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$D" TMPDIR="$D" \
            PYTHONPATH=.:src:tests:tests/stand PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            XRAY_LOCATION_ASSET="$assets" XGW_XRAY_BIN="$assets/xray" \
            "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs -s \
            --basetemp="$D/stand" --junitxml="$D/dns-route.xml" tests/stand/test_stand_dns_route.py
    ) >"$D/dns-route.log" 2>&1 || rc=$?
    printf 'DNS_ROUTE_RC=%d\n' "$rc"
    if grep -Eq '^sudo: .*password is required|^sudo: .*not allowed|^sudo: .*not in the sudoers' \
            "$D/dns-route.log"; then
        echo DNS_ROUTE=BLOCKED_ACCESS
    elif (( rc == 0 )) &&
         grep -Fxq 'DNS_ROUTE=ipv4-only PASS' "$D/dns-route.log" &&
         grep -Fxq 'DNS_ROUTE=dual-stack PASS' "$D/dns-route.log"; then
        echo DNS_ROUTE=PASS
    else
        echo DNS_ROUTE=FAIL
    fi
}
stand_dns
host_after=0
snapshot >"$D/after" || host_after=$?
if (( host_before || host_after )) || ! grep -q '^LoadState=loaded$' "$D/before" ||
   grep -q '^LoadState=not-found$' "$D/before" "$D/after"; then
    echo HOST_FIELDS=UNAVAILABLE
elif cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DIFFER
fi
~~~

| Фаза | Критерий PASS |
| --- | --- |
| CONTRACTS | Тесты загрузки и генератора завершились кодом 0. Привести количество успешных и пропущенных тестов. |
| DNS_ROUTE | Код 0 и оба маркера `DNS_ROUTE=… PASS`, пропусков 0. В IPv4-only запрос AAAA возвращает пустой ответ. В dual-stack проходят A и AAAA. Счётчик транспорта подтверждает вторую WAN-пару. При остановке Xray у защищённого клиента нет ответа и дельты DNS на WAN равны нулю. Прямой контроль получает ответ через вторую пару. После запуска защищённые запросы снова проходят через Xray. |
| HOST_FIELDS | MATCH по снимкам до и после. При DIFFER указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать UNAVAILABLE. |

## 3. Опубликовать результат

При любом исходе опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-dns-wan-route.md` в `docs/thinkcentre-updates`. Указать ID задания `P2-DNS-WAN-ROUTE-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версию Xray, окно UTC, исходы всех фаз и первое расхождение. При недоступной записи, привилегиях или зависимостях отметить `BLOCKED_ACCESS` либо `BLOCKED_DEPENDENCY` для соответствующих фаз. Сырые журналы, JUnit и значения полей юнитов остаются в приватном каталоге. Вернуть ссылку и SHA отчёта.
