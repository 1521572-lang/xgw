# ThinkCentre · M4b · DNS-адреса серверов VPN

Flash через DeepSeek Harness проверяет разрешение доменов серверов при сборке XGW на ThinkCentre с Ubuntu 24.04 LTS. При временном отказе прямого bootstrap код использует DoH или DoT через доступный локальный вход Xray. Если оба пути недоступны, сборка может взять публичные IP текущего домена из последнего применённого конфига. Проверки используют подменённый резолвер и сокеты loopback. Для автоматического запуска нужна регистрация фазы проверки DNS серверов на ThinkCentre. [Отчёт по кэшу HTTPS-подписок](https://github.com/1521572-lang/xgw/blob/d1f6c86f850a2cb269cf5bf66b7dd877896e4871/docs/reports/2026-12-06T1024Z_wave-m4b-tunnel-subscription-cache.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m4b-vpn-server-dns-2026-12-06-29af7b8b |
| Кандидат | 29af7b8bc25b8f79bd8a08113030a3989d4271e1 |
| Родитель · кэш HTTPS-подписок | 7d344cb62033e710f65e6d73ac67938bd62e3653 |
| Отчёт кэша HTTPS-подписок | d1f6c86f850a2cb269cf5bf66b7dd877896e4871 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/m4b-vpn-server-dns-20261206 |
| SHA-256 бандла | 7e5cc352811b30a43c4070de25eb5e65e6928cc0ae66e6b7e61b890c85e44477 |

[Бандл](artifacts/xgw-wave-m4b-vpn-server-dns.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями XGW. Выполняйте обычным пользователем. Для выпуска тестового сертификата нужен `openssl`. При ошибке закрепления опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-m4b.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=29af7b8bc25b8f79bd8a08113030a3989d4271e1
parent=7d344cb62033e710f65e6d73ac67938bd62e3653
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/m4b-vpn-server-dns-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/M4B-VPN-SERVER-DNS-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-wave-m4b-vpn-server-dns.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 7e5cc352811b30a43c4070de25eb5e65e6928cc0ae66e6b7e61b890c85e44477 "$work/code.bundle" | sha256sum --strict -c -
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
    tests/test_fetch.py tests/test_engine.py tests/test_generator.py || suite_rc=$?
printf 'SERVER_DNS_EXIT=%s\n' "$suite_rc"
~~~

| Фаза | Критерий |
|---|---|
| `SERVER_DNS_TUNNEL` | С пустым кэшем и недоступным прямым DNS живой туннель даёт публичный IP. Сборка использует кэш внутри окна, после истечения окна запрашивает новый адрес. Через Xray используются только шифрованные резолверы. |
| `SERVER_DNS_WARM` | При пустом кэше в памяти и недоступном туннеле используются только публичные IP текущего домена из последнего применённого конфига. Служебные адреса, DNS-подстановки и записи чужого домена исключены. |
| `DNS_QUARANTINE` | Подтверждённый NXDOMAIN прямого резолвера сохраняет прежний порядок карантина. Смежные тесты защищают от позднего результата после повторного запроса или ручного сброса. |
| `REGRESSION` | Все 182 теста проходят. Если openssl недоступен, запишите число пропусков TLS. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_wave-m4b-vpn-server-dns.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, исходы `PIN`, `SERVER_DNS_TUNNEL`, `SERVER_DNS_WARM`, `DNS_QUARANTINE`, `REGRESSION`, длительность, коды и первую обезличенную ошибку. JUnit оставьте в закрытом каталоге ThinkCentre.
