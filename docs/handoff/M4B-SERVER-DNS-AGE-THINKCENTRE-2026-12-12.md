# ThinkCentre · M4b · срок хранения DNS-адресов VPN

Flash, выполните один проход с отдельными исходами. [Предыдущие A–C для GUI](https://github.com/1521572-lang/xgw/blob/e998ca12a7a61a68a6bce6e7b325d3b7935479fe/docs/reports/2026-12-12T1830Z_gui-tooltip-window.md) приняты, D остаётся отдельным согласуемым окном. Здесь проверяется только DNS. В рабочей системе не меняйте службы, сеть, настройки, часы, GUI и файлы XGW. При любом результате нужен один обезличенный отчёт.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `m4b-server-dns-age-2026-12-12-4d849da5` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/4d849da5a3296eb1c534759ef4fba8c6892e0999) | `4d849da5a3296eb1c534759ef4fba8c6892e0999` |
| Родитель и предок бандла | `940022c2a60daf8a43fc4f44acb3aeb4b75d8c23` |
| Ветка бандла | `refs/heads/test/m4b-server-dns-age-20261212` |
| SHA-256 бандла | `272d1274d383e662715cf0083bf669accfab16c26e6761301b6d7238724cb68a` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Желательно сразу использовать одноразовую копию VM A2/A10. Если VM недоступна, выполните A–B изолированно без sudo. До C можно перенести закреплённые исходники в VM и повторить там A. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=4d849da5a3296eb1c534759ef4fba8c6892e0999
parent=940022c2a60daf8a43fc4f44acb3aeb4b75d8c23
ref=refs/heads/test/m4b-server-dns-age-20261212
card=docs/handoff/M4B-SERVER-DNS-AGE-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-m4b-server-dns-age.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-m4age.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 272d1274d383e662715cf0083bf669accfab16c26e6761301b6d7238724cb68a "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(src/xgw/daemon.py src/xgw/engine.py src/xgw/store.py tests/stand/test_stand_server_dns.py
       tests/test_daemon.py tests/test_diff.py tests/test_engine.py)
git -C "$repo" diff --name-only "$parent" "$candidate" >"$work/files"
printf '%s\n' "${files[@]}" | cmp - "$work/files"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/parent"
git -C "$repo" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Модульные проверки

Используйте одну версию Ruff и Python для обоих деревьев. Сопоставьте замечания Ruff по пути, правилу и строке кода с учётом сдвигов. Отдельно укажите прежние и новые нарушения. Не исправляйте файлы во время прогона.

~~~bash
for tree in parent source; do
    rc=0
    (cd "$work/$tree" && ruff check --no-cache --output-format=json "${files[@]}") \
        >"$work/$tree-ruff.json" || rc=$?
    printf 'RUFF_%s RC=%s\n' "$tree" "$rc"
done
suite() {
    local name=$1 rc=0
    shift
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        PYTEST_ADDOPTS= PYTHONPATH="$PWD:$PWD/src" XGW_ROOT="$work/root-$name" \
        timeout --kill-after=20s 900s "$TEST_PY" -B -m pytest -o addopts= \
        -p no:cacheprovider -q -rs --tb=short --basetemp "$work/tmp-$name" \
        --junitxml="$work/$name.xml" "$@" >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
    tail -n 10 "$work/$name.log"
}
suite AGE tests/test_engine.py tests/test_daemon.py tests/test_diff.py -k server_dns
suite DNS tests/test_engine.py tests/test_fetch.py tests/test_store.py tests/test_diff.py
suite DAEMON tests/test_daemon.py
~~~

Сверьте JUnit. Для AGE ожидаются 24 случая без пропусков. AGE входит в широкие наборы, не суммируйте повторы. При сбое повторите точный nodeid в исходнике, затем на родителе, если там есть этот тест. Для родителя используйте `(cd "$work/parent" && suite BASELINE '<nodeid>')` с отдельным именем на случай каждого повтора.

- При временном отказе свежий резерв действует в 86 399 с. В 86 400 и 86 401 с подстановки нет. Сверьте обе шкалы времени, причину выбора между памятью и диском, позднее завершение прямого запроса, возврат свежего IP и отсутствие карантина при таймауте.
- Ответ без IPv4 и NXDOMAIN от прямого DNS имеют разные сообщения. Оба запрещают подстановку. Отрицательный ответ через туннель исключает старый IP из памяти без прямого карантина. Отдельно подтвердите фильтрацию служебных адресов.
- Отмена, сброс, смена пути, остановка и позднее получение результата не должны продлевать срок, подменять более свежий адрес или возвращать устаревший IP. Удаление только старого адреса из dns.hosts не должно требовать перезапуска Xray.

## C. Сквозная проверка в отдельной VM

Только в одноразовой Ubuntu 24.04 amd64 с systemd, без установленного шлюза. Нужен проверенный Xray 26.11.9 и его файлы данных. Запишите версию Xray и Go. Отсутствие VM или зависимостей отмечайте BLOCKED, вместе с итогами A–B. Системное время не менять. Сначала используйте точную команду sudo -n по AGENTS.md.

~~~bash
systemd-detect-virt --vm --quiet
test -d /run/systemd/system
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
for tool in ip nft openssl timeout; do
    command -v "$tool" >/dev/null
done
test -x "${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray в VM}"
[[ "$XGW_XRAY_BIN" = /* ]]
test -s "$(dirname "$XGW_XRAY_BIN")/geoip.dat"
test -s "$(dirname "$XGW_XRAY_BIN")/geosite.dat"
"$XGW_XRAY_BIN" version | sed -n '1p'
netns_free() {
    ! ip netns list | awk '{print $1}' | grep -Eq '^xgw-(inet|gw|lan)-'
}
netns_free
netns_tmp=$(mktemp -d /tmp/xd.XXXXXXXX)
vm_rc=0
sudo -n env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "PYTHONPATH=$PWD/src" \
    "XGW_XRAY_BIN=$XGW_XRAY_BIN" timeout --signal=INT --kill-after=90s 600s \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -v -rs --tb=short \
    --basetemp "$netns_tmp/p" --junitxml "$work/vm.xml" \
    tests/stand/test_stand_server_dns.py::test_vpn_server_dns_refreshes_over_tls_and_survives_warm_restart \
    || vm_rc=$?
printf 'VM_BOOTSTRAP RC=%s\n' "$vm_rc"
if netns_free; then
    printf 'CLEANUP=PASS\n'
else
    printf 'CLEANUP=FAIL\n'
fi
~~~

Нужен один выполненный тест без пропуска. Подтвердите новый адрес через тестовый TLS-резолвер, тёплый запуск с кэшем при его отключении и запуск generate после искусственного старения записи в этом же тестовом префиксе. Применённый файл должен остаться побайтно прежним, сгенерированный файл не должен содержать старого IP для этого имени. Отметьте также холодный префикс, DNS_BLOCKED и очистку пространств имён. Сохраните локально причину первого сбоя. Не переносите в отчёт файлы, ключи, адреса, данные сеансов, пути, XML и журналы.

## D. Передача

Опубликуйте `docs/reports/<UTC>_m4b-server-dns-age.md` в ветке `docs/thinkcentre-updates`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, версии ПО, PIN, сравнение Ruff, AGE, DNS, DAEMON, VM_BOOTSTRAP и CLEANUP с числами запусков, пропусков и ошибками. Укажите результаты граничных случаев и отсутствие изменений рабочего шлюза. После сохранения результатов удалите только свои временные файлы и одноразовую копию стенда.
