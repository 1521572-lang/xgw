# ThinkCentre · M4b · повтор проверки фонового обновления DNS

На `f3e5f0cb` прошли 292 DNS-контракта. В suite демона 21 отказ
воспроизвёлся на родителе `29af7b8b`, и один новый тест остановился
на попытке присвоить значение вычисляемому `probe_enabled`.
В R2 общая DNS-фикстура закрывает доступ из тестов к системному
HTTP-входу Xray. Тест подменяет источник DNS, когда отдельно
проверяет туннель. Свойство `probe_enabled` в контракте selective
вычисляется из `mode`. [Исходный отчёт](https://github.com/1521572-lang/xgw/blob/191b244407fffdc92515dca086840324060ce005/docs/reports/2026-12-06T1106Z_wave-m4b-vpn-server-dns-refresh.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m4b-vpn-server-dns-refresh-r2-2026-12-06-dff767fb |
| Кандидат | dff767fb7266e27b0d8b4d03b354ba7c7b45cdb0 |
| Родитель · первая проверка фонового DNS | f3e5f0cb5580759ac9b245a61a28b2b87f2e3054 |
| Исходный отчёт | 191b244407fffdc92515dca086840324060ce005 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-m4b-vpn-server-dns-refresh-r2-20261206 |
| SHA-256 бандла | 976e35335b4464db00d7d44906506aabbff1156be947a5bddb2a620f534f7a89 |

[Бандл](artifacts/xgw-wave-m4b-vpn-server-dns-refresh-r2.bundle)

## A. Закрепление

Из полного клона XGW задайте `TASK_SHA` коммитом публикации ТЗ и
`TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями.
Фазы A и B выполняйте от обычного пользователя. При ошибке закрепления
опубликуйте `PIN=FAIL` или `PIN=BLOCKED` и отметьте остальные фазы `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-m4b.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=dff767fb7266e27b0d8b4d03b354ba7c7b45cdb0
parent=f3e5f0cb5580759ac9b245a61a28b2b87f2e3054
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/wave-m4b-vpn-server-dns-refresh-r2-20261206
test "$(id -u)" -ne 0
[[ "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/M4B-VPN-SERVER-DNS-REFRESH-R2-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-wave-m4b-vpn-server-dns-refresh-r2.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 976e35335b4464db00d7d44906506aabbff1156be947a5bddb2a620f534f7a89 "$work/code.bundle" | sha256sum --strict -c -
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

## B. Воспроизведение и регрессия в изоляции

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
run_suite WATCHDOG 180 tests/test_daemon.py -k 'vpn_server_dns or dead_member_is_replaced_after_rotate_after_min'
run_suite DNS 360 tests/test_fetch.py tests/test_store.py tests/test_engine.py \
    tests/test_diag.py tests/test_generator.py tests/test_freepool_wan_epoch.py
run_suite DAEMON 900 tests/test_daemon.py
~~~

| Фаза | Критерий |
|---|---|
| `ISOLATION` | В `test_dead_member_is_replaced_after_rotate_after_min` прежняя замена проходит с запретом обращения к системному HTTP-входу Xray из сборки. |
| `WATCHDOG` | Тест области DNS доходит до всех утверждений, включая живой выход, selective и правило direct. Контракты ротации и отсечения устаревших ответов проходят. |
| `DNS` | Повторите весь DNS-набор исходного ТЗ, включая обычный и авторизованный CONNECT, HTTPS-кэш подписок, тёплый и холодный старт. |
| `DAEMON` | Повторите весь набор демона. Сверьте число отказов с 22 в исходном отчёте. Для каждого оставшегося отказа укажите узел pytest и первую обезличенную причину. |

## C. Сквозная проверка

Выполните фазу C исходного задания при наличии выделенной VM с тестовым
VPN-выходом и TLS-резолвером. При отсутствии стенда сохраните
`VM_BOOTSTRAP=BLOCKED` и укажите причину. [Исходное ТЗ](https://github.com/1521572-lang/xgw/blob/c615a7c2330a6101f2938479089f327236938f98/docs/handoff/M4B-VPN-SERVER-DNS-REFRESH-THINKCENTRE-2026-12-06.md)

## Отчёт

Опубликуйте `docs/reports/<UTC>_wave-m4b-vpn-server-dns-refresh-r2.md` в
`docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и
SHA-256 бандла, ОС, `PIN`, `ISOLATION`, `WATCHDOG`, `DNS`, `DAEMON`,
`VM_BOOTSTRAP`, числа тестов и пропусков, коды и первую обезличенную ошибку.
JUnit и адреса серверов остаются на ThinkCentre.
