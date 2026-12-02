# ThinkCentre · XGW-201 · TLS для подписок напрямую и через CONNECT

Проверить клиент подписок через реальные сокеты и TLS на loopback. Локальный TLS-сервер возвращает тело подписки или HTTP 302 на второй сервер. В одном варианте клиент подключается напрямую, в другом через локальный CONNECT с фиксированным назначением. Оба HTTPS-запроса должны получить тело. В обоих сценариях перенаправления тестовый HTTP-сервер должен получить ноль запросов даже при `allow_http=true`. [Предыдущая приёмка подписок](https://github.com/1521572-lang/xgw/blob/329e29b53052614b02d1c26e4bad11f3f4cf4f99/docs/reports/2026-12-02T153839Z_p1-subscription-https.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `6268166b345cdbc7a655e1b8d6c05b09c8f0a4b0` |
| Родитель | `3e5de3c66c954d4e1d365676af9928efe1e58022` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/subscription-tls-20261202` |
| SHA-256 бандла | `dd4a4c9f03990830d502c31a2d945a1a908e6f9bbbab25e73ab840dbfd44529c` |

[Бандл кандидата](artifacts/xgw-p1-subscription-tls.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Нужны Python 3.12 с pytest и OpenSSL для временного сертификата. Разрешение частного адреса действует только для тестового HTTPS-источника. Фикстура проверяет сертификат с временным доверенным файлом. Проверки используют loopback и тестовые данные, настройки и службы рабочего XGW служат для контрольного чтения. Для автозапуска нужна регистрация групп pytest для TLS подписок.

## 1. Закрепить дерево кандидата

Запустить в Bash из имеющегося полного клона XGW. При отказе PIN опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-subs-https.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-SUBSCRIPTION-TLS-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-subscription-tls.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' dd4a4c9f03990830d502c31a2d945a1a908e6f9bbbab25e73ab840dbfd44529c "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/subscription-tls-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 6268166b345cdbc7a655e1b8d6c05b09c8f0a4b0
test "$PARENT" = 3e5de3c66c954d4e1d365676af9928efe1e58022
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы

Укажи абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. При ошибке отдельной фазы выполни доступные фазы и сохрани их коды.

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
cd "$TREE"
phase() {
    local label=$1 rc=0
    shift
    mkdir -p "$D/$label"/{home,tmp,run}
    chmod 0700 "$D/$label/run"
    env -i PATH=/usr/local/bin:/usr/bin:/bin LC_ALL=C.UTF-8 HOME="$D/$label/home" \
        TMPDIR="$D/$label/tmp" XDG_RUNTIME_DIR="$D/$label/run" \
        XGW_ROOT="$D/$label/xgw" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 5m "$@" >"$D/$label/log" 2>&1 || rc=$?
    printf '%s_RC=%d\n' "$label" "$rc"
}
pytest_run=( "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs )
phase TLS "${pytest_run[@]}" --junitxml="$D/tls.xml" \
    tests/test_fetch.py -k https_subscription_over_loopback
phase REGRESSIONS "${pytest_run[@]}" --junitxml="$D/regressions.xml" \
    tests/test_fetch.py tests/test_subscription_reasons.py -k 'not https_subscription_over_loopback'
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
| TLS | Все четыре сценария прошли без пропусков. HTTPS возвращает правильное тело напрямую и через CONNECT. В туннельных сценариях зарегистрирован один CONNECT к тестовому TLS-серверу. При HTTP-перенаправлении обычный HTTP-сокет не получает запрос, путь и токен отсутствуют в ошибке. |
| REGRESSIONS | Оставшиеся тесты загрузчика и причин ошибок прошли с кодом 0. Привести числа успешных и пропущенных проверок. |
| HOST_FIELDS | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-subscription-tls.md` в `docs/thinkcentre-updates`. Указать ID `P1-SUBSCRIPTION-TLS-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, время UTC, исход каждой фазы и первое расхождение. Привести числа успешных и пропущенных проверок. Недоступную зависимость отметить `BLOCKED_DEPENDENCY`, недоступную операцию записи или чтения — `BLOCKED_ACCESS`. Рабочие журналы, JUnit, значения полей юнитов, URL и заголовки подписок оставить в приватном каталоге. Вернуть ссылку и SHA отчёта.
