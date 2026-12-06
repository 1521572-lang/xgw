# ThinkCentre · M4b · диагностика bootstrap DNS и WAN

Flash через DeepSeek Harness проверяет диагностику bootstrap DNS в изолированных тестах на ThinkCentre с Ubuntu 24.04 LTS. При отказе резолверов `xgw diag` сверяет прямой TCP-доступ по настроенным IP-целям watchdog. Успешная отдельная проба даёт `DNS_BLOCKED`, отсутствие ответов установленных IP-целей даёт `WAN_DOWN`, а отсутствие данных о прямом пути — `DNS_WAN_UNKNOWN`.

Поддержка автоматического запуска требует регистрации фазы M4b на ThinkCentre. Холодный и тёплый старт с туннельным обновлением адресов входят в следующий этап M4b. [Отчёт повтора M4a](https://github.com/1521572-lang/xgw/blob/d87f48cf5acecad61fa00619fe736b65302d57a9/docs/reports/2026-12-06T0950Z_wave-m4a-regression-budget.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m4b-bootstrap-dns-diag-2026-12-06-9182877f |
| Кандидат | 9182877f7830f1921770b72228658dffe7fcbc46 |
| Родитель · M4a | 43a3c422c5cb00cbb5b26cecdc79d495e9362014 |
| Отчёт повтора M4a | d87f48cf5acecad61fa00619fe736b65302d57a9 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/m4b-bootstrap-dns-diag-20261206 |
| SHA-256 бандла | 2b472d6333855fac34fb9a3f47a2fea8c95048b57f615291e7fb4cc022c84f8f |

[Бандл](artifacts/xgw-wave-m4b-bootstrap-dns-diag.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями XGW. Выполняйте обычным пользователем. При ошибке закрепления опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-m4b.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=9182877f7830f1921770b72228658dffe7fcbc46
parent=43a3c422c5cb00cbb5b26cecdc79d495e9362014
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/m4b-bootstrap-dns-diag-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/M4B-BOOTSTRAP-DNS-DIAG-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-wave-m4b-bootstrap-dns-diag.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 2b472d6333855fac34fb9a3f47a2fea8c95048b57f615291e7fb4cc022c84f8f "$work/code.bundle" | sha256sum --strict -c -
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
    tests/test_diag.py tests/test_fetch.py || suite_rc=$?
printf 'DIAG_EXIT=%s\n' "$suite_rc"
~~~

В `DNS_WAN_DIAG` проверьте три исхода, сохранение метки маршрутизации, пропуск имён в независимой WAN-пробе и отсутствие немаркированной пробы при включённом локальном перехвате. В `DNS_REPLY` подтвердите, что NXDOMAIN означает ответ резолвера. В `REGRESSION` запишите счётчики всего набора. Пробы WAN и резолвера для этих условий подменены фикстурами, сокетные тесты используют loopback.

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_wave-m4b-bootstrap-dns-diag.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, исходы `PIN`, `DNS_WAN_DIAG`, `DNS_REPLY` и `REGRESSION`, длительность, коды и первую обезличенную ошибку. JUnit оставьте в закрытом каталоге ThinkCentre.
