# ThinkCentre · P0 · влияние стороннего правила на выбор IPv4-маршрута

На ThinkCentre диагностика уже разобрала снимок штатных правил и не нашла сторонних кандидатов. Здесь проверяется её связь с результатом поиска IPv4-маршрута в ядре Linux. Пять сценариев используют пустое сетевое пространство имён и синтетические адреса. В рабочем пространстве имён выполняются только чтения. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/efb3b7e87dd407ab47bb4786d80c11b30a5d6a86/docs/reports/2026-11-29T174031Z_p0-routing-diagnostics.md)

DeepSeek самостоятельно запускает фазы на ThinkCentre с Ubuntu 24.04 LTS amd64 и запрашивает доступ к терминалу при необходимости. Если фаза ограничена правами, выполни оставшиеся проверки. Для автоматического исполнения требуется регистрация фазы сетевого пространства имён. Пока выполни карточку в сеансе исполнителя. Обмен с устройством физической LAN и IPv6 WAN остаются отдельными критериями.

## Подготовка

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-routing-fib.XXXXXXXX)
HELPER=bab63efadb458d372bdba5499cce24316a0791a4
ART=5a9a4539ffc0bcef57b59c9ad0dbc72300449246
APP=cb3a23785c8312582641643d6c24d79b4a5e7629
BUNDLE_HEAD=6d64537c76cde464486fbfbe9e962141d3d125d5
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
git -C "$REPO" fetch --no-tags origin "$HELPER" "$ART"
git -C "$REPO" show "$HELPER:docs/helpers/routing_fib_acceptance.py" >"$D/routing-fib.py"
printf '%s  %s\n' '44a93870062f49bd9ac0e179397401319346daed8ebc515fd6934a7388103ddd' "$D/routing-fib.py" | sha256sum -c -
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-daemon-post-install-audit.bundle" >"$D/code.bundle"
printf '%s  %s\n' '301f3f20506c386be422ee208defa4ab3f218a8ee56589c3223ba10da79810a3' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$BUNDLE_HEAD" ]]
git -C "$REPO" merge-base --is-ancestor "$APP" "$BUNDLE_HEAD"
mkdir "$D/tree" "$D/tmp"
git -C "$REPO" archive "$APP" src tests docs/helpers pyproject.toml | tar -xf - -C "$D/tree"

snapshot() {
    timeout 5s /usr/sbin/ip -4 -j rule show &&
    timeout 5s /usr/bin/systemctl show xgw.service xgw-xray.service -p Id -p ActiveState -p MainPID
}
before=0
snapshot >"$D/before" || before=$?
PARENT_NETNS=$(readlink /proc/self/ns/net)
printf 'PREP=PASS\nPRIVATE_ARTIFACTS=%s\n' "$D"
set +e
~~~

## Проверки

~~~bash
(
    cd "$D/tree" || exit 2
    env PYTHONPATH=.:src:tests XGW_ROOT="$D/test-root" TMPDIR="$D/tmp" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 3s 180s "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q --tb=short tests/test_net.py tests/test_diag.py -k 'iprule or route_conflict'
) >"$D/contracts.log" 2>&1
printf 'CONTRACTS_RC=%s\n' "$?"

timeout -k 2s 90s /usr/bin/unshare --user --map-root-user --net -- \
    /usr/bin/env "PYTHONPATH=$D/tree/src" /usr/bin/python3 -B -P "$D/routing-fib.py" \
    --parent-netns "$PARENT_NETNS" >"$D/fib.log" 2>&1
printf 'FIB_RC=%s\n' "$?"
~~~

Если запускающее `unshare` сообщает о запрете пользовательского пространства имён, запроси доступ к следующей точной команде. Используй её только при наличии разрешения для временного приватного сетевого пространства. Остальные ошибки первого запуска фиксируй с названием шага.

~~~bash
timeout -k 2s 90s sudo -n /usr/bin/unshare --net -- \
    /usr/bin/env "PYTHONPATH=$D/tree/src" /usr/bin/python3 -B -P "$D/routing-fib.py" \
    --parent-netns "$PARENT_NETNS" >"$D/fib-root.log" 2>&1
printf 'FIB_ROOT_RC=%s\n' "$?"
~~~

После завершения сравни исходный снимок с рабочим состоянием.

~~~bash
after=0
snapshot >"$D/after" || after=$?
if [[ $before != 0 || $after != 0 ]]; then
    printf 'HOST_FIELDS=BLOCKED\n'
elif cmp -s "$D/before" "$D/after"; then
    printf 'HOST_FIELDS=MATCH\n'
else
    printf 'HOST_FIELDS=DIFF\n'
fi
~~~

| Сценарий | Кандидаты диагностики | Цель / контроль |
| --- | ---: | --- |
| `BASELINE` | 0 | `OWN / OWN` |
| `EQUAL_OWN_FIRST` | 1 | `OWN / OWN` |
| `EQUAL_FOREIGN_FIRST` | 1 | `FOREIGN / OWN` |
| `RESOLVED_GOTO` | 1 | `FOREIGN / OWN` |
| `UNRESOLVED_GOTO` | 0 | `OWN / OWN` |

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-routing-fib.md` в ветке `docs/thinkcentre-updates`. Укажи SHA карточки, помощника и кандидата, версии Ubuntu, ядра и iproute2, коды, число тестов, результаты всех пяти случаев и `HOST_FIELDS`. При блокировке укажи конкретную причину. Проверка подтверждает результат `ip route get fibmatch` в изоляции. Вывод о пользовательском трафике рабочего LAN требует отдельного наблюдения. Рабочие маршруты, PID и приватные журналы остаются на ThinkCentre.
