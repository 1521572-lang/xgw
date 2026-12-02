# ThinkCentre · XGW-202 · ответы A и AAAA на закреплённых версиях Xray

Для `dns.queryStrategy` Xray 26.10.21 и 26.11.9 обрабатывают прежние `PreferIPv4` и `AsIs` как `UseIP`. Кандидат явно записывает `UseIP` для двух семейств, сохраняет `UseIPv4` для IPv4 и принимает прежние значения TOML. Проверить генератор, ответы и типы запросов к тестовому резолверу. Родитель принят на ThinkCentre в проверке Qt-трея. [Парсер Xray 26.10.21](https://github.com/XTLS/Xray-core/blob/v26.10.21/infra/conf/dns.go) · [Отчёт по родителю](https://github.com/1521572-lang/xgw/blob/c3e6314c9716ab93dc6a6991710c3b4287915d03/docs/reports/2026-12-02T131859Z_p2-tray-rpc.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `f7e231fc8cff3e38c94da238faba976667414e5d` |
| Родитель | `cbc3ba67d0a163a801be5bf7b5aa25e9db03df0a` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/dns-query-strategy-20261202` |
| SHA-256 бандла | `70b79ed5aaca09000458891558e9d9aac5fd049c29efafe69bba532084074d46` |

[Бандл кандидата](artifacts/xgw-p2-dns-query-strategy.bundle)

DeepSeek Harness запускает приёмку вручную на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном каталоге. Процессы Xray и тестовый резолвер слушают loopback на временных портах. Штатные службы используются для чтения снимков. Для автозапуска нужна регистрация рецептуры с проверкой двух закреплённых выпусков Xray. Маршрут DNS при смене WAN и остановке рабочего ядра остаётся отдельной фазой.

## 1. Закрепить дерево кандидата

Запустить в Bash из имеющегося полного клона XGW. При отказе PIN опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-dns-strategy.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
card=docs/handoff/P2-DNS-QUERY-STRATEGY-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H FETCH_HEAD -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p2-dns-query-strategy.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 70b79ed5aaca09000458891558e9d9aac5fd049c29efafe69bba532084074d46 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/dns-query-strategy-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = f7e231fc8cff3e38c94da238faba976667414e5d
test "$PARENT" = cbc3ba67d0a163a801be5bf7b5aa25e9db03df0a
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы в одном сеансе

Укажи абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. При наличии локальных ZIP укажи пути в `XGW_XRAY_26_10_21_ZIP` и `XGW_XRAY_26_11_9_ZIP`. При отказе одной фазы выполни остальные доступные фазы и сохрани их коды.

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

xray_dns() {
    local label=$1 version=$2 digest=$3 local_archive=$4
    local archive="$D/$label.zip" binary="$D/xray-$version"
    if [[ -n "$local_archive" ]]; then
        cp -- "$local_archive" "$archive" || { echo "${label}=BLOCKED_ACCESS"; return; }
    elif ! command -v curl >/dev/null ||
         ! curl --fail --location --silent --show-error --max-time 120 \
             "https://github.com/XTLS/Xray-core/releases/download/v$version/Xray-linux-64.zip" \
             --output "$archive"; then
        echo "${label}=BLOCKED_DEPENDENCY"
        return
    fi
    if ! printf '%s  %s\n' "$digest" "$archive" | sha256sum -c -; then
        echo "${label}=FAIL_ARCHIVE_PIN"
        return
    fi
    if ! "$PY" -B -P - "$archive" "$binary" <<'PY'
from pathlib import Path
import sys
import zipfile

archive, binary = map(Path, sys.argv[1:])
with zipfile.ZipFile(archive) as source:
    binary.write_bytes(source.read("xray"))
binary.chmod(0o700)
PY
    then
        echo "${label}=BLOCKED_ACCESS"
        return
    fi
    phase "$label" "$TREE" 4m env "XGW_XRAY_BIN=$binary" "${pytest_run[@]}" \
        --junitxml="$D/$label.xml" -k test_xray_dns_query_strategy_on_loopback \
        tests/test_api_integration.py
}
xray_dns XRAY_26_10_21 26.10.21 \
    0eec3ed4163c273d8c8bf821f7d219e257921cf584aa3fb970715e458e631978 \
    "${XGW_XRAY_26_10_21_ZIP:-}"
xray_dns XRAY_26_11_9 26.11.9 \
    b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 \
    "${XGW_XRAY_26_11_9_ZIP:-}"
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
| CONTRACTS | Тесты загрузки и генератора завершились кодом 0. Прежние значения TOML читаются без предупреждения и файл сохраняет исходные байты. Генератор записывает `UseIPv4` или `UseIP`, а `routing.domainStrategy` сохраняет прежнее значение. |
| XRAY_26_10_21 / XRAY_26_11_9 | Для каждого выпуска совпадает SHA-256 архива и проходят 6 из 6 сценариев. По IPv4-only запрос AAAA не имеет записей и не поступает тестовому резолверу. В двухсемейном режиме клиент получает A и AAAA и оба типа видны резолверу. Явные `UseIPv4` и `UseIP` действуют независимо от флага перехвата IPv6. Прежние `PreferIPv4` и `AsIs` дают ответы для обоих семейств. |
| HOST_FIELDS | MATCH по снимкам до и после. При DIFFER указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать UNAVAILABLE. |

## 3. Опубликовать результат

При любом исходе опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-dns-query-strategy.md` в `docs/thinkcentre-updates`. Указать ID задания `P2-DNS-QUERY-STRATEGY-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версии Xray, окно UTC, исход каждой фазы и первое расхождение. При недоступной записи или зависимостях отметить `BLOCKED_ACCESS` или `BLOCKED_DEPENDENCY` для соответствующих фаз. Сырые журналы, JUnit и значения полей юнитов остаются в приватном каталоге. Вернуть ссылку и SHA отчёта.
