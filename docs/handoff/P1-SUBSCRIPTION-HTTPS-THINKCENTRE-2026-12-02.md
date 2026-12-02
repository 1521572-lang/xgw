# ThinkCentre · XGW-201 · HTTPS для подписок

Проверить прямой и проксированный пути загрузки на локальных фикстурах. При отсутствии разрешения HTTP запрос не доходит до соединения. Разрешение действует только для исходного адреса подписки. HTTPS → HTTP и HTTP → HTTP другого источника должны отклоняться. Старый набор остаётся в работе при отказе. Локальная подписка `file://` по-прежнему читается из конфигурации. [Предыдущая приёмка Xray](https://github.com/1521572-lang/xgw/blob/48870c3db0e263e376f6106f53cbd4adeaf24f64/docs/reports/2026-12-02T145541Z_p1-xray-archive-limits.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `3e5de3c66c954d4e1d365676af9928efe1e58022` |
| Родитель | `34da65d81211a85d62ceb1acaba839b43332febf` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/subscription-https-20261202` |
| SHA-256 бандла | `407301b7754a99b7f6c28ce76343748df93336ff2b62360bd3d3a98943e35826` |

[Бандл кандидата](artifacts/xgw-p1-subscription-https.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Контракты используют временные префиксы, тестовые адреса, локальные сокеты и подставной транспорт. Фаза Qt использует PyQt6 в режиме offscreen. Работающий XGW используется для контрольного чтения. Для автозапуска нужна регистрация групп pytest для подписок и Qt.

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
card=docs/handoff/P1-SUBSCRIPTION-HTTPS-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-subscription-https.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 407301b7754a99b7f6c28ce76343748df93336ff2b62360bd3d3a98943e35826 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/subscription-https-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 3e5de3c66c954d4e1d365676af9928efe1e58022
test "$PARENT" = 34da65d81211a85d62ceb1acaba839b43332febf
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы

Укажи абсолютный путь к Python 3.12 с pytest и PyQt6 в `XGW_TEST_PYTHON`. Контрактам TLS нужен `openssl`, фазе PANEL_JS — Node.js. При отказе отдельной фазы выполни доступные фазы и сохрани их коды.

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
phase CONTRACTS "${pytest_run[@]}" --junitxml="$D/contracts.xml" tests/test_config.py \
    tests/test_fetch.py tests/test_managed.py tests/test_panel.py \
    tests/test_subscription_reasons.py tests/test_engine.py
phase GUI_MODEL "${pytest_run[@]}" --junitxml="$D/gui-model.xml" tests/test_gui_listing.py
phase QT "${pytest_run[@]}" --junitxml="$D/qt.xml" tests/test_gui_qt.py -k subscription
if command -v node >/dev/null; then
    phase PANEL_JS "$(command -v node)" --check src/xgw/ui/app.js
else
    echo PANEL_JS=BLOCKED_DEPENDENCY
fi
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
| CONTRACTS | 299 тестов без пропусков. Подтверждены отказ HTTP до соединения на обоих путях, согласие для прежнего источника, запрет передачи согласия на другой источник, блокировка понижения HTTPS, чтение локального файла, сохранение кэша и отсутствие токенов в новых сообщениях. |
| GUI_MODEL | 8 тестов модели без пропусков. |
| QT | Два теста подписок прошли без пропусков. Отмена подтверждения HTTP оставляет форму и не отправляет запрос. Явное согласие отправляет `allow_http=true`. |
| PANEL_JS | `node --check` завершился кодом 0. |
| HOST_FIELDS | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-subscription-https.md` в `docs/thinkcentre-updates`. Указать ID `P1-SUBSCRIPTION-HTTPS-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, время UTC, исход каждой фазы и первое расхождение. Привести числа успешных и пропущенных проверок. Недоступную зависимость отметить `BLOCKED_DEPENDENCY`, недоступную операцию записи или чтения — `BLOCKED_ACCESS`. Рабочие журналы, JUnit, значения полей юнитов, URL и заголовки подписок оставить в приватном каталоге. Вернуть ссылку и SHA отчёта.
