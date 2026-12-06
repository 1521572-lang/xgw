# ThinkCentre · M4b · кэш адресов HTTPS-подписок

Flash через DeepSeek Harness проверяет кэш адресов HTTPS-подписок на ThinkCentre с Ubuntu 24.04 LTS. При штатном обновлении через Xray адрес из CONNECT сохраняется после проверки сертификата по имени и успешного разбора подписки. При новом запуске прямой запрос может использовать этот адрес, когда DNS недоступен. Все сетевые соединения задания используют тестовые серверы на loopback.

Для автоматического запуска нужна регистрация фазы проверки кэша на ThinkCentre. Кэш доменов серверов VPN относится к следующему этапу. [Отчёт диагностики M4b](https://github.com/1521572-lang/xgw/blob/54648dac0a2579559ac58b26e5dcbd6a1f6671ae/docs/reports/2026-12-06T1012Z_wave-m4b-bootstrap-dns-diag.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m4b-tunnel-subscription-cache-2026-12-06-7d344cb6 |
| Кандидат | 7d344cb62033e710f65e6d73ac67938bd62e3653 |
| Родитель · диагностика M4b | 9182877f7830f1921770b72228658dffe7fcbc46 |
| Отчёт диагностики M4b | 54648dac0a2579559ac58b26e5dcbd6a1f6671ae |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/m4b-tunnel-subscription-cache-20261206 |
| SHA-256 бандла | d8ab0664ad44a50ba947b37c46e84865434552ce47cee1a7c89697b65d51cc7c |

[Бандл](artifacts/xgw-wave-m4b-tunnel-subscription-cache.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями XGW. Выполняйте обычным пользователем. Для выпуска тестового сертификата нужен `openssl`. При ошибке закрепления опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-m4b.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=7d344cb62033e710f65e6d73ac67938bd62e3653
parent=9182877f7830f1921770b72228658dffe7fcbc46
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/m4b-tunnel-subscription-cache-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/M4B-TUNNEL-SUBSCRIPTION-CACHE-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-wave-m4b-tunnel-subscription-cache.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' d8ab0664ad44a50ba947b37c46e84865434552ce47cee1a7c89697b65d51cc7c "$work/code.bundle" | sha256sum --strict -c -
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
suite_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 180s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -q -rs --tb=short --basetemp "$work/pt" --junitxml "$work/tests.xml" \
    tests/test_fetch.py tests/test_engine.py tests/test_store.py || suite_rc=$?
printf 'CACHE_EXIT=%s\n' "$suite_rc"
~~~

| Фаза | Критерий |
|---|---|
| `TLS_CONNECT` | При HTTPS явный IP из CONNECT возвращается после успешного TLS. Чужой сертификат отклоняется. У HTTP-ответа подтверждённого IP для кэша нет. |
| `CACHE_REUSE` | Первое обновление с пустым кэшем сохраняет подтверждённый IP. Новый экземпляр читает запись с диска и передаёт её прямой загрузке. Существующий контракт прямой загрузки при недоступном DNS проходит. |
| `REGRESSION` | Все 159 тестов проходят. При недоступном openssl укажите пропущенные сценарии TLS в `TLS_CONNECT` и их число. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_wave-m4b-tunnel-subscription-cache.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, исходы `PIN`, `TLS_CONNECT`, `CACHE_REUSE` и `REGRESSION`, длительность, коды и первую обезличенную ошибку. JUnit оставьте в закрытом каталоге ThinkCentre.
