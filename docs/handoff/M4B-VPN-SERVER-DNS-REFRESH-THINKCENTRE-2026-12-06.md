# ThinkCentre · M4b · фоновое освежение DNS-адресов серверов VPN

При рабочем VPN демон освежает адреса доменов из применённого конфига,
у которых уже есть публичные IPv4 в `dns.hosts`. DoH и DoT используют
служебный HTTP-вход с авторизацией и правилом на живой VPN-выход.
Проверяется по одному имени за минуту, по кругу. При сбое прямого
bootstrap DNS сборка может взять публичные адреса из кэша до 24 часов.
[Отчёт по восстановлению DNS при сборке](https://github.com/1521572-lang/xgw/blob/ec4ea8348102798a7f1a3eee4467b5f0f669c2d3/docs/reports/2026-12-06T1038Z_wave-m4b-vpn-server-dns.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m4b-vpn-server-dns-refresh-2026-12-06-f3e5f0cb |
| Кандидат | f3e5f0cb5580759ac9b245a61a28b2b87f2e3054 |
| Родитель · восстановление DNS при сборке | 29af7b8bc25b8f79bd8a08113030a3989d4271e1 |
| Отчёт по восстановлению DNS при сборке | ec4ea8348102798a7f1a3eee4467b5f0f669c2d3 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-m4b-vpn-server-dns-refresh-20261206 |
| SHA-256 бандла | 5a3eb25405686729371925efa8bf08a5c798401f24ebce6f6b51a7255c7cd854 |

[Бандл](artifacts/xgw-wave-m4b-vpn-server-dns-refresh.bundle)

## A. Закрепление

Из полного клона XGW задайте `TASK_SHA` коммитом публикации ТЗ и
`TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями.
Фазы A и B выполняйте от обычного пользователя на ThinkCentre.
При ошибке закрепления опубликуйте `PIN=FAIL` или `PIN=BLOCKED` и
отметьте остальные фазы `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-m4b.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=f3e5f0cb5580759ac9b245a61a28b2b87f2e3054
parent=29af7b8bc25b8f79bd8a08113030a3989d4271e1
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/wave-m4b-vpn-server-dns-refresh-20261206
test "$(id -u)" -ne 0
[[ "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/M4B-VPN-SERVER-DNS-REFRESH-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-wave-m4b-vpn-server-dns-refresh.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 5a3eb25405686729371925efa8bf08a5c798401f24ebce6f6b51a7255c7cd854 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
cd "$work/src"
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src/tests"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$TASK_SHA" "$candidate" "$work"
~~~

## B. Контракты и регрессия в изоляции

~~~bash
cd "$work/src"
run_suite() {
    local name=$1
    local seconds=$2
    shift 2
    local rc=0
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 3s "${seconds}s" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
        -v -rs --tb=short --basetemp "$work/pt-$name" --junitxml "$work/$name.xml" "$@" || rc=$?
    printf '%s_EXIT=%s\n' "$name" "$rc"
}
run_suite DNS 360 tests/test_fetch.py tests/test_store.py tests/test_engine.py \
    tests/test_diag.py tests/test_generator.py tests/test_freepool_wan_epoch.py
run_suite DAEMON 900 tests/test_daemon.py
~~~

| Фаза | Критерий |
|---|---|
| `TUNNEL_DNS` | CONNECT пользуется авторизацией probe-входа. DoH сверяет ID ответа и останавливается на перенаправлении. Если доступен следующий DoT, он идёт по тому же входу. UDP и немаркированное прямое подключение не используются. |
| `WATCHDOG` | Доступны только домены применённых узлов с публичными IP и только при подтверждённом живом выходе. Подтвердить ротацию, работу вместе с selective, отсутствие записи из потока, игнорирование устаревшего ответа после смены настроек, ручного сброса и потери рабочего пути. |
| `WARM_COLD` | При таймауте прямого DNS тёплая сборка читает IP с диска и ставит его в `dns.hosts`. Холодная сборка и просроченный кэш не подставляют IP. Свежий прямой ответ и прямой NXDOMAIN имеют приоритет. Неудачный ответ через VPN не удаляет кэш и не меняет карантин. |
| `REGRESSION` | Прежний кэш подписок, конфигурации Xray, диагностика DNS/WAN, фоновые проверки WAN и watchdog проходят. Укажите результаты фаз DNS и DAEMON отдельно. |

## C. Сквозная проверка в выделенной VM

Используйте отдельную Ubuntu VM с тестовым VPN-выходом и TLS-резолвером.
Первым проходом подтвердите адрес из DoH либо DoT через служебный probe-вход.
Зафиксируйте факт обновления `cache/vpn-server-dns.json` и тот же IP в
`dns.hosts` после перезапуска при недоступности прямого DNS и опроса через туннель.
Выберите ответ, отличный от адреса в заранее применённом конфиге.
Повторите в свежем тестовом префиксе без кэша и применённой конфигурации.
Сверьте, что сборка не подставляет адрес, пока оба пути DNS недоступны. Проверьте прежний результат `DNS_BLOCKED`
при доступном WAN. Запишите итог `VM_BOOTSTRAP`, при отсутствии выделенной
VM и тестового выхода — `BLOCKED`.

## Отчёт

Опубликуйте `docs/reports/<UTC>_wave-m4b-vpn-server-dns-refresh.md` в
`docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и
SHA-256 бандла, ОС, `PIN`, `TUNNEL_DNS`, `WATCHDOG`, `WARM_COLD`,
`REGRESSION`, `VM_BOOTSTRAP` и первую обезличенную ошибку или блокер.
JUnit, адреса серверов и пароль probe-входа остаются на ThinkCentre.
